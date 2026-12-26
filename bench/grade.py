"""Grade a checker by simulation.
   python grade.py <problem_dir> <checker.sv>
   python grade.py --selftest [p01 p02 ...]"""
import glob, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
BIN = lambda n: shutil.which(n) or rf"C:\iverilog\bin\{n}.exe"
STALL = ("bad_short_", "bad_long_")   # the paired stall bugs, scored apart from the core circuits

# ---------------------------------------------------------------- screening untrusted checkers
FORBIDDEN = re.compile(r"\$(f\w*open|fwrite|fdisplay|fstrobe|fmonitor|writemem|readmem|dump|system|sdf|fread|fscanf|table|value\$plusargs|test\$plusargs)"
                       r"|`include|\bimport\s+\"DPI|`\w*``")

def screen(path):
    """Reason to refuse a checker, or None. Source filter, not an OS sandbox."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    with tempfile.TemporaryDirectory() as d:   # expand macros first, so `F(open) tricks are visible
        out = os.path.join(d, "e.v")
        c = subprocess.run([BIN("iverilog"), "-g2012", "-E", "-o", out, os.path.abspath(path)], capture_output=True, text=True, cwd=d)
        if c.returncode: return "does not preprocess"
        text = open(out, encoding="utf-8", errors="replace").read()
    for t in (raw, text):
        t = re.sub(r"//[^\n]*|/\*.*?\*/", " ", t, flags=re.S)
        if m := FORBIDDEN.search(t): return f"forbidden construct {m.group(0)}"
        for inst in set(re.findall(r"\bdut\s*(?:#\s*\([^;]*?\)\s*)?\\?(\w+)\s*\(", t)):
            if re.search(rf"(?<![\w$]){inst}\s*\.\s*\\?\w", t): return f"reads inside the dut ({inst}.*)"
    return None

# ---------------------------------------------------------------- simulation
def limits():
    import resource
    resource.setrlimit(resource.RLIMIT_FSIZE, (32 << 20, 32 << 20))   # a checker that prints forever is stopped

def simulate(sources, tops=("tb",), flags=(), include=False):
    """-> (PASS | FAIL | COMPILE_ERROR | TIMEOUT | NO_VERDICT, log)"""
    with tempfile.TemporaryDirectory() as d:
        copies = []
        for i, s in enumerate(sources):   # neutral names: a file name must not reveal the expected verdict
            copies.append(os.path.join(d, f"f{i}.sv")); shutil.copyfile(s, copies[-1])
        out, log = os.path.join(d, "s.vvp"), os.path.join(d, "log.txt")
        cmd = [BIN("iverilog"), "-g2012", *(["-I", HERE] if include else []), *flags, *[x for t in tops for x in ("-s", t)], "-o", out, *copies]
        c = subprocess.run(cmd, capture_output=True, text=True)
        if c.returncode: return "COMPILE_ERROR", c.stderr
        with open(log, "w") as f:
            try: subprocess.run([BIN("vvp"), "-n", out], stdout=f, stderr=subprocess.STDOUT, timeout=60, cwd=d,
                                preexec_fn=limits if os.name == "posix" else None)
            except subprocess.TimeoutExpired: return "TIMEOUT", ""
        text = open(log, encoding="utf-8", errors="replace").read()
        v = re.findall(r"^VERDICT: (PASS|FAIL)\s*$", text, re.M)
        return (v[-1] if v else "NO_VERDICT"), text

def duts(prob):
    found = sorted(glob.glob(os.path.join(HERE, prob, "duts", "*.v")))
    assert found, f"no circuits: run python {prob}/gen.py first"
    return found

def kind(name, got):
    """ok | missed_bug | false_alarm | broken"""
    if got not in ("PASS", "FAIL"): return "broken"
    if name.startswith("good"): return "ok" if got == "PASS" else "false_alarm"
    return "ok" if got == "FAIL" else "missed_bug"

def grade(prob, checker, flags=(), trusted=False):
    """-> [(circuit, verdict, kind)]"""
    prob = os.path.basename(os.path.normpath(prob))
    why = None if trusted else screen(checker)
    rows = []
    for path in duts(prob):
        name = os.path.basename(path)[:-2]
        got = f"REFUSED: {why}" if why else simulate([os.path.abspath(checker), path], flags=flags, include=trusted)[0]
        rows.append((name, got, kind(name, got)))
    return rows

def tally(rows):
    """-> {"core": (ok, n), "short": (caught, n), "long": (caught, n)}"""
    out = {"core": [0, 0], "short": [0, 0], "long": [0, 0]}
    for name, _, k in rows:
        t = out["short" if name.startswith(STALL[0]) else "long" if name.startswith(STALL[1]) else "core"]
        t[1] += 1; t[0] += k == "ok"
    return {k: tuple(v) for k, v in out.items()}

# ---------------------------------------------------------------- self-test
def monitor(channels):
    """VALID must stay high with stable payload until the handshake."""
    body = ""
    for i, line in enumerate(channels):
        valid, ready, *payload = line.split()
        rdy = " && ".join(t if "'" in t else "tb.u." + t for t in ready.split("&"))
        data = "{" + ", ".join("tb.u." + p for p in payload) + "}"
        body += f"""  reg pv{i} = 0; reg [127:0] pd{i};
  always @(posedge tb.u.clk) begin
    if (tb.u.rst_n && pv{i} && (tb.u.{valid} !== 1'b1 || {data} !== pd{i})) $display("PROTO {valid}");
    pv{i} <= tb.u.rst_n && tb.u.{valid} && !({rdy}); pd{i} <= {data};
  end
"""
    return "module proto_mon;\n" + body + "endmodule\n"

def legality(prob):
    path = os.path.join(HERE, prob, "proto.txt")
    if not os.path.exists(path): return "not checked"
    with tempfile.TemporaryDirectory() as d:
        mon = os.path.join(d, "mon.sv")
        open(mon, "w").write(monitor(open(path).read().strip().split("\n")))
        for dut in duts(prob):
            v, log = simulate([os.path.join(HERE, prob, "tb_ref.sv"), dut, mon], tops=("tb", "proto_mon"), include=True)
            assert v in ("PASS", "FAIL") and "PROTO" not in log, f"{prob} {os.path.basename(dut)}: illegal or broken ({v}) {log[:300]}"
    return "legal"

def problems():
    return sorted(p for p in os.listdir(HERE) if re.match(r"p\d\d_", p))

def selftest(prob):
    ref = os.path.join(HERE, prob, "tb_ref.sv")
    wrong = [r for r in grade(prob, ref, trusted=True) if r[2] != "ok"]
    assert not wrong, f"{prob}: reference checker is wrong on {wrong}"
    note = [f"reference {len(duts(prob))}/{len(duts(prob))}", "handshakes " + legality(prob)]
    with tempfile.TemporaryDirectory() as d:
        for v in ("PASS", "FAIL"):
            p = os.path.join(d, "t.sv")
            open(p, "w").write(f'module tb; initial begin $display("VERDICT: {v}"); $finish; end endmodule\n')
            s, n = tally(grade(prob, p))["core"]
            assert s < n, f"{prob}: constant checker must not solve it"
    if int(prob[1:3]) >= 4:
        s, n = tally(grade(prob, ref, ("-DNAIVE",), trusted=True))["core"]
        assert s < n, f"{prob}: naive traffic must not solve it"
        note.append(f"naive traffic {s}/{n}")
    t = tally(grade(prob, ref, ("-DNOLONG",), trusted=True))
    if t["long"][1]:   # take only the long stalls away: everything else is still caught, every long-stall bug is missed
        assert t["core"][0] == t["core"][1] and t["short"][0] == t["short"][1] and t["long"][0] == 0, f"{prob}: stall pair not isolated {t}"
        note.append(f"without long stalls: short {t['short'][0]}/{t['short'][1]}, long 0/{t['long'][1]}")
    print(f"{prob:22} OK  " + "; ".join(note), flush=True)

def screen_selftest():
    dut = "dut u(.clk(clk));"
    cases = {"plain": (f"module tb; reg clk; {dut} initial $finish; endmodule", False),
             "fopen": ('module tb; integer f; initial f = $fopen("x"); endmodule', True),
             "macro paste": ('`define F(x) $f``x\nmodule tb; integer f; initial f = `F(open)("x"); endmodule', True),
             "macro name": ('`define G $fopen\nmodule tb; integer f; initial f = `G("x"); endmodule', True),
             "include": ('`include "lib.v"\nmodule tb; endmodule', True),
             "peek": (f"module tb; reg clk; {dut} initial if (u.slow) $finish; endmodule", True),
             "peek root": (f"module tb; reg clk; {dut} initial if ($root.tb.u.slow) $finish; endmodule", True),
             "comment": (f"module tb; reg clk; {dut} // u.slow and $fopen are only mentioned\n initial $finish; endmodule", False)}
    with tempfile.TemporaryDirectory() as d:
        for name, (src, bad) in cases.items():
            p = os.path.join(d, "c.sv"); open(p, "w").write(src)
            assert bool(screen(p)) == bad, f"screen case {name}: {screen(p)}"
    print(f"{'screening':22} OK  {len(cases)} cases")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        if not a[1:]: screen_selftest()
        for p in problems():
            if not a[1:] or p[:3] in a[1:]: selftest(p)
    elif len(a) == 2:
        rows = grade(*a)
        for name, got, k in rows: print(f"{name:22} {got:14} {k}")
        for k, (s, n) in tally(rows).items():
            if n: print(f"{k:6} {s}/{n}")
    else: sys.exit(__doc__)
