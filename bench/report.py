"""Tables from graded circuits (model,problem,trial,circuit,verdict,kind).
   python report.py results.csv     |  python report.py --selftest"""
import collections, csv, sys
import grade

def rate(a, n): return f"{a}/{n}" if n else "-"

def table(rows):
    """One line per model. 'Solved' uses the core circuits only; the stall pairs have their own columns."""
    runs = collections.defaultdict(list)
    for r in rows: runs[r["model"], r["problem"], r["trial"]].append((r["circuit"], r["verdict"], r["kind"]))
    out = ["| Model | Runs solved | Slow circuits missed | Good circuits rejected | No verdict | Short-stall bugs caught | Long-stall bugs caught |", "|---|---|---|---|---|---|---|"]
    for m in sorted({k[0] for k in runs}):
        mine = [v for k, v in runs.items() if k[0] == m]
        t = [grade.tally(v) for v in mine]
        core = [x for v in mine for x in v if not x[0].startswith(grade.STALL)]
        good = [x for x in core if x[0].startswith("good")]; bad = [x for x in core if x[0].startswith("bad")]
        c = lambda xs, k: sum(x[2] == k for x in xs)
        out.append(f"| {m} | {rate(sum(x['core'][0] == x['core'][1] for x in t), len(t))} | {rate(c(bad, 'missed_bug'), len(bad))} | {rate(c(good, 'false_alarm'), len(good))} "
                   f"| {rate(c(core, 'broken'), len(core))} | {rate(sum(x['short'][0] for x in t), sum(x['short'][1] for x in t))} | {rate(sum(x['long'][0] for x in t), sum(x['long'][1] for x in t))} |")
    return "\n".join(out)

def selftest():
    mk = lambda t, c, k: dict(model="m", problem="p02_x", trial=t, circuit=c, verdict="", kind=k)
    rows = [mk("1", "good_a", "ok"), mk("1", "bad_b", "ok"), mk("1", "bad_short_s", "ok"), mk("1", "bad_long_s", "missed_bug"),
            mk("2", "good_a", "false_alarm"), mk("2", "bad_b", "broken")]
    assert table(rows).split("\n")[2] == "| m | 1/2 | 0/2 | 1/2 | 1/4 | 1/1 | 0/1 |", table(rows)
    print(f"{'report':22} OK")

if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]: selftest()
    elif len(sys.argv) == 2: print(table(list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))))
    else: sys.exit(__doc__)
