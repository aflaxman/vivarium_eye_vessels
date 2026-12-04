"""Compact lines of one block (test, k) from results.json, for the running log. Numbers only; no PyTorch."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
doc = json.loads((root / "results.json").read_text())
test, k = sys.argv[1], int(sys.argv[2])
b = doc["tests"][test]
short = {"nullcurves": "null", "kreitner": "earlier", "scratch": "scratch"}
n = lambda i: short.get(i, i)  # noqa: E731
print(f"  {test}, k = {k} ({b['primary']}; {doc['jobs_with_a_record']} of {doc['jobs_planned']} jobs have a record):")
for r in b["scores"]:
    if r["k"] == k:
        marks = (f" *{r['at_end_of_grid']}" if r["at_end_of_grid"] else "") + (f" ^c{r['ceilings']}" if r["ceilings"] else "") + (
            f" ^0{r['runs_with_a_picture_on_which_nothing_is_marked']}" if r["runs_with_a_picture_on_which_nothing_is_marked"] else "")
        print(f"    {n(r['init']):22s} {r['mean']:.3f} +- {r['sd']:.3f} ({' / '.join(f'{x:.3f}' for x in r['per_draw'])}) thr {'/'.join(str(t) for t in r['thresholds'])}{marks}")
for kind in ("to_scratch", "pairs"):
    for r in b[kind]:
        if r["k"] == k:
            print(f"    {n(r['a'])} - {n(r['b'])}: {r['mean']:+.3f} +- {r['sd']:.3f} ({' / '.join(f'{x:+.3f}' for x in r['per_draw'])}) -> {r['reading']}" + (f" [{r['why']}]" if r["why"] else ""))
for f in b["flags"]:
    if f"k = {k}," in f:
        print("    FLAG " + f)
