"""Build every circuit from source and run every self-test: python check.py   (about a minute)"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bench")
probs = sorted(p for p in os.listdir(B) if p[0] == "p" and os.path.isdir(os.path.join(B, p)))

def run(args):
    r = subprocess.run([sys.executable, *args], cwd=B, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()

for p in probs:
    code, out = run([f"{p}/gen.py"])
    if code: sys.exit(f"{p}/gen.py failed\n{out}")
n = sum(len(os.listdir(os.path.join(B, p, "duts"))) for p in probs)
print(f"{len(probs)} problems, {n} circuits built")
jobs = [["-c", "import grade; grade.screen_selftest()"], ["report.py", "--selftest"], ["solve.py", "--selftest"], *[["grade.py", "--selftest", p[:3]] for p in probs]]
with ThreadPoolExecutor(os.cpu_count()) as ex: res = list(ex.map(run, jobs))
for (code, out), j in zip(res, jobs): print(out if not code else f"FAILED {' '.join(j)}\n{out}")
bad = sum(bool(c) for c, _ in res)
print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
