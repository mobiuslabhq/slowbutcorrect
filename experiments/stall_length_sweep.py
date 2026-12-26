"""How long a stall do the saved replies really try? No model calls, about 2 minutes.
Every bad_long_* circuit is rebuilt so that it wakes after N stalled cycles instead of 40, and the saved replies grade it.
Two replies did not grade as written; here, and only here, each gets a one-line repair so that its stimulus can be measured."""
import csv, glob, os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "bench"))
import grade
REPLIES = os.path.join(ROOT, "results", "stall_replies_2026-12-26")
LENGTHS = (40, 80, 160, 320, 640, 1280, 2560)
REPAIR = {"p02_bubble__t3": ('if ($test$plusargs("verbose")) ', "if (0) "), "p10_crossbar__t3": ("d\u043e_unused", "do_unused")}

with tempfile.TemporaryDirectory() as d:
    jobs = []
    for f in sorted(glob.glob(os.path.join(REPLIES, "*.txt"))):
        _, prob, trial = os.path.basename(f)[:-4].split("__")
        text, tb = open(f, encoding="utf-8").read(), os.path.join(d, f"{prob}_{trial}.sv")
        if fix := REPAIR.get(f"{prob}__{trial}"):
            assert text.count(fix[0]) == 1; text = text.replace(*fix)
        open(tb, "w", encoding="utf-8").write(text)
        for dut in grade.duts(prob):
            bug = os.path.basename(dut)[:-2]
            if not bug.startswith("bad_long_"): continue
            src = open(dut).read(); assert src.count("reg [7:0] stall_n") == 1 and len(re.findall(r"stall_n [!=]= 40\b", src)) == 2
            for n in LENGTHS:
                out = os.path.join(d, f"{prob}_{bug}_{n}.v")
                open(out, "w").write(re.sub(r"(stall_n [!=]= )40\b", rf"\g<1>{n}", src.replace("reg [7:0] stall_n", "reg [15:0] stall_n")))
                jobs.append((prob, trial[1:], bug[9:], n, tb, out))
    with ThreadPoolExecutor(os.cpu_count()) as ex: got = list(ex.map(lambda j: grade.simulate(j[4:])[0], jobs))
rows = [(*j[:4], v) for j, v in zip(jobs, got)]
with open(os.path.join(ROOT, "results", "stall_length_sweep_2026-12-26.csv"), "w", newline="") as f:
    csv.writer(f).writerows([("problem", "trial", "bug", "stall_cycles", "verdict"), *rows])
for n in LENGTHS:
    v = [r[4] for r in rows if r[3] == n]
    print(f"wakes after {n:5} stalled cycles: caught {v.count('FAIL')} of {len(v)}, missed {v.count('PASS')}, no verdict {len(v) - v.count('FAIL') - v.count('PASS')}")
