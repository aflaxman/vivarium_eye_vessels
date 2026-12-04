"""Prints one block of results.json compactly (a reading aid for the log; computes nothing)."""
import json
import sys
from pathlib import Path

d = json.loads((Path(__file__).resolve().parent.parent / "results.json").read_text())
test, k = sys.argv[1], int(sys.argv[2])
b = [x for x in d["blocks"] if x["test"] == test and x["k"] == k][0]


def tr(xs, s=False):
    return " / ".join(("%+.3f" if s else "%.3f") % x for x in xs)


print(d["written_utc"], d["jobs_with_a_record"], "records")
for r in b["reproduced"]:
    print("base", r["init"], r["draw"], "identical" if r["identical"] else r)
for r in b["scores"]:
    print("%-6s %-18s %.4f +- %.4f (%s) fit %s loss %s thr %s steps %d lr %g%s" % (r["who"], r["init"], r["mean"], r["sd"], tr(r["per_draw"]), tr(r["fit"]), tr(r["loss_last"]),
                                                                              "/".join(str(t) for t in r["thresholds"]), r["steps"], r["lr"], " END-OF-GRID %d" % r["at_end_of_grid"] if r["at_end_of_grid"] else ""))
print()
for r in b["to_scratch"]:
    if r["draws"]:
        print("%-14s %-18s %+.4f +- %.4f (%s) -> %s [%s] | fit %+.4f (%s) lower-every %s | loss %+.4f higher-every %s" % (r["variant"], r["a"], r["mean"], r["sd"], tr(r["per_draw"], 1), r["reading"], r["why"],
              r["fit_mean"], tr(r["fit_per_draw"], 1), r["fit_lower_in_every_draw"], r["loss_mean"], r["loss_higher_in_every_draw"]))
print()
for e in b["effects"]:
    if e["draws"]:
        print("effect %-5s %-18s minus %s: %+.4f +- %.4f (%s) -> %s %s | fit %+.4f loss %+.4f" % (e["variant"], e["init"], "first" if e["between_experiments"] else "base", e["mean"], e["sd"], tr(e["per_draw"], 1), e["reading"], e["why"],
              e["fit_mean"], e["loss_mean"]))
print()
for p in b["pairs"]:
    if p["draws"] and p["variant"] != "first":
        print("pair %-5s %s - %s: %+.4f +- %.4f (%s) -> %s %s" % (p["variant"], p["a"], p["b"], p["mean"], p["sd"], tr(p["per_draw"], 1), p["reading"], p["why"]))
print()
for s in b["statements"]:
    for v, x in s["variants"].items():
        print(s["init"], v, x["reading"], "|", x["statement"])
print(b["flags"])
if b.get("handicap"):
    print(b["handicap"]["verdict"])
