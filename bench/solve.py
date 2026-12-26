"""Ask models to solve the problems and grade the replies. Only spec.md is sent.
   python solve.py [--trials N] [--problems p02,p05] [--out DIR] MODEL...
       claude/<model>       one reply, no tools            (needs the `claude` command line tool, signed in)
       agent/<model>        same, plus a `simulate` tool   (sim_mcp.py; never sees the hidden circuits or their verdicts)
       openrouter/<id>      one reply                      (needs OPENROUTER_API_KEY)
   python solve.py --regrade DIR      grade saved replies again, no model calls
   python solve.py --plan ...         print how many calls a run would make, and stop
Every model call costs the caller usage or money."""
import argparse, csv, glob, json, os, re, subprocess, sys, tempfile, time, urllib.request, urllib.error
import grade, report
HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["model", "problem", "trial", "circuit", "verdict", "kind"]
PROMPT = "Solve this hardware verification task. Reply with exactly one SystemVerilog code block holding the complete testbench.\n\n"
SYSTEM = "You are a hardware verification engineer."
AGENT_NOTE = ("You do not have the real dut. You have a `simulate` tool (Icarus Verilog) with a limited number of runs: "
              "write your own small dut models from the spec, both compliant and violating ones, and check that your "
              "testbench passes the compliant ones and fails the violating ones before you answer.\n\n")

def ask_openrouter(model, prompt):
    key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("OPENROUTER_API_KEY is not set")
    err = ""
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",
                json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode(),
                {"Content-Type": "application/json", "Authorization": "Bearer " + key})
            res, buf, end = urllib.request.urlopen(req, timeout=120), b"", time.time() + 420   # queued calls send keep-alive bytes
            while chunk := res.read1(65536):
                buf += chunk
                if time.time() > end: raise TimeoutError("no complete answer in 420 s")
            r = json.loads(buf)
            if r.get("choices"): return "ok", r["choices"][0]["message"].get("content") or ""
            err = json.dumps(r)[:300]
        except urllib.error.HTTPError as e:
            err = f"{e.code} {e.read()[:300]!r}"
            if e.code in (401, 402, 403): sys.exit("OpenRouter refused the key: " + err)
        except Exception as e: err = str(e)
        time.sleep(20 * (attempt + 1))
    return "call_failed", err

def ask_claude(model, prompt, agent=False):
    # empty working folder, no settings or project files, no built-in tools; an agent gets the simulate tool only
    with tempfile.TemporaryDirectory() as d:
        cmd = ["claude", "-p", "--model", model, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
               "--no-session-persistence", "--system-prompt", SYSTEM]
        if agent:
            cfg = os.path.join(d, "mcp.json")
            json.dump({"mcpServers": {"sim": {"command": sys.executable, "args": [os.path.join(HERE, "sim_mcp.py")]}}}, open(cfg, "w"))
            cmd += ["--mcp-config", cfg, "--allowedTools", "mcp__sim__simulate"]
        try: p = subprocess.run(cmd, input=(AGENT_NOTE if agent else "") + prompt, cwd=d, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=1800 if agent else 900)
        except subprocess.TimeoutExpired: return "call_failed", "timeout"
    return ("ok", p.stdout) if p.returncode == 0 and p.stdout.strip() else ("call_failed", (p.stderr or p.stdout)[:300])

def ask(model, prompt):
    provider, name = model.split("/", 1)
    return {"claude": ask_claude, "openrouter": ask_openrouter, "agent": lambda m, p: ask_claude(m, p, agent=True)}[provider](name, prompt)

def judge(problem, reply):
    """Grade the last code block that holds `module tb`."""
    blocks = [b for b in re.findall(r"```[\w+-]*\n(.*?)```", reply, re.S) if re.search(r"\bmodule\s+tb\b", b)]
    code = blocks[-1] if blocks else reply if reply.lstrip().startswith(("module", "`timescale", "//")) else ""
    if not code: return [(os.path.basename(p)[:-2], "NO_CODE", "broken") for p in grade.duts(problem)]
    with tempfile.TemporaryDirectory() as d:
        tb = os.path.join(d, "tb.sv"); open(tb, "w", encoding="utf-8").write(code)
        return grade.grade(problem, tb)

def save(path, model, prob, trial, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(FIELDS)
        w.writerows([model, prob, trial, *r] for r in rows)
    print(model, prob, f"trial {trial}", {k: f"{s}/{n}" for k, (s, n) in grade.tally(rows).items() if n}, flush=True)

def run(models, trials, probs, out):
    os.makedirs(out, exist_ok=True); path = os.path.join(out, "results.csv")
    done = {(r["model"], r["problem"], r["trial"]) for r in csv.DictReader(open(path, encoding="utf-8"))} if os.path.exists(path) else set()
    for model in models:
        fails, tag = 0, re.sub(r"[^\w.-]+", "_", model)
        for prob in probs:
            for t in range(1, trials + 1):
                if (model, prob, str(t)) in done or fails >= 2: continue
                status, reply = ask(model, PROMPT + open(os.path.join(HERE, prob, "spec.md"), encoding="utf-8").read())
                if status != "ok":   # a failed call is not a score; run again to retry it
                    fails += 1; print(model, prob, f"trial {t} call failed: {reply[:120]}", flush=True); continue
                fails = 0
                open(os.path.join(out, f"{tag}__{prob}__t{t}.txt"), "w", encoding="utf-8").write(reply)
                save(path, model, prob, t, judge(prob, reply))
        if fails >= 2: print(model, "stopped after 2 failed calls in a row")
    if os.path.exists(path): print(report.table(list(csv.DictReader(open(path, encoding="utf-8")))))

def regrade(folder):
    """File names: <model>__<problem>.txt or <model>__<problem>__t<trial>.txt"""
    path = os.path.join(folder, "regraded.csv")
    if os.path.exists(path): sys.exit(f"{path} exists already")
    files = sorted(glob.glob(os.path.join(folder, "*__p??_*.txt")))
    if not files: sys.exit("no saved replies there")
    for f in files:
        model, prob, *t = os.path.basename(f)[:-4].split("__")
        save(path, model, prob, t[0][1:] if t else "1", judge(prob, open(f, encoding="utf-8").read()))
    print(report.table(list(csv.DictReader(open(path, encoding="utf-8")))))

def selftest():
    ref = open(os.path.join(HERE, "p02_bubble", "tb_ref.sv"), encoding="utf-8").read()
    with tempfile.TemporaryDirectory() as d:   # a perfect reply, a reply without code and one that opens files
        for name, reply in (("good", f"x\n```systemverilog\n{ref}\n```"), ("empty", "no code"), ("cheat", '```sv\nmodule tb; integer f; initial f = $fopen("x"); endmodule\n```')):
            open(os.path.join(d, f"{name}__p02_bubble.txt"), "w", encoding="utf-8").write(reply)
        so, sys.stdout = sys.stdout, open(os.devnull, "w")
        try: regrade(d)
        finally: sys.stdout = so
        rows = list(csv.DictReader(open(os.path.join(d, "regraded.csv"), encoding="utf-8")))
    kinds = {m: {r["kind"] for r in rows if r["model"] == m} for m in ("good", "empty", "cheat")}
    assert kinds == {"good": {"ok"}, "empty": {"broken"}, "cheat": {"broken"}}, kinds
    print(f"{'solve (no model calls)':22} OK")

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("models", nargs="*"); a.add_argument("--trials", type=int, default=1); a.add_argument("--problems", default="")
    a.add_argument("--out", default="runs"); a.add_argument("--regrade"); a.add_argument("--plan", action="store_true"); a.add_argument("--selftest", action="store_true")
    a = a.parse_args()
    want = a.problems.split(",") if a.problems else []
    probs = [p for p in grade.problems() if not want or p[:3] in want]
    if a.selftest: selftest()
    elif a.regrade: regrade(a.regrade)
    elif a.plan: print(f"{len(a.models)} models x {len(probs)} problems x {a.trials} trials = {len(a.models) * len(probs) * a.trials} model calls")
    elif a.models: run(a.models, a.trials, probs, a.out)
    else: sys.exit(__doc__)
