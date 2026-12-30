"""upper_rows_79.py NINE.json : the rows of the superficial table of 7.9, published (as printed), the bed of 28 December and now, with the means and how many of the nine lie below and above the printed range"""
import json, sys
import numpy as np
S = "SCRATCH/"
new = json.load(open(sys.argv[1])); old = json.load(open(S + "agents/up_rows/nine_W3.json"))["rows"]; rows = json.load(open(S + "agents/up_rows/scripts/rows_of_the_table.json"))
for r in rows:
    k, d = str(r["row"]), r["digits"]
    if not r["key"]:
        print(f"{k:>2s} {r['words'][:80]:80s} | pub {r['published_printed']:14s} | not measured"); continue
    v = np.array([new[e]["rows"][k] for e in new]); w = np.array(list(old[k]["values"].values())); a, b = r["published"]; q = np.round(v, d)
    f = lambda x: f"{x.min():.{d}f} to {x.max():.{d}f}"
    print(f"{k:>2s} {r['words'][:80]:80s} | pub {r['published_printed']:14s} | 28 Dec {f(w):14s} ({w.mean():.{d+1}f}) | now {f(v):14s} ({v.mean():.{d+1}f}) | below {(q < a).sum()} above {(q > b).sum()} | rose in {(v > w).sum()}")
