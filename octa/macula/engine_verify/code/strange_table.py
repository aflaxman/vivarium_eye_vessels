"""Table of work/strange/*.json: unchanged against best variant, mean (SD between eyes) over the fourteen
eyes of the default plexus, the paired difference and in how many eyes it falls or rises.
-> work/strange_table.md"""
import json

import numpy as np

from common import WORK

EYES = ["6001", "6002", "6003", "6004", "6005", "6006", "6007", "6008", "7009", "7008", "103", "2001", "11", "0"]
R = {e: json.loads((WORK / "strange" / f"{e}.json").read_text()) for e in EYES}
keys = list(R[EYES[0]]["base"])
lines = [
    "# What might look strange, as numbers: unchanged eye against best variant, fourteen eyes",
    "",
    "| quantity | unchanged, mean (SD) | best, mean (SD) | best - unchanged, mean (SD of the differences) | falls / rises | over its standard error |",
    "|---|---|---|---|---|---|",
]
out = {}
for k in keys:
    a = np.array([R[e]["base"][k] for e in EYES], float)
    b = np.array([R[e]["best"][k] for e in EYES], float)
    d = b - a
    se = d.std(ddof=1) / np.sqrt(len(d))
    out[k] = dict(base=a.mean(), base_sd=a.std(ddof=1), best=b.mean(), best_sd=b.std(ddof=1), diff=d.mean(), diff_sd=d.std(ddof=1), falls=int((d < 0).sum()), rises=int((d > 0).sum()))
    lines.append(f"| {k} | {a.mean():.3f} ({a.std(ddof=1):.3f}) | {b.mean():.3f} ({b.std(ddof=1):.3f}) | {d.mean():+.3f} ({d.std(ddof=1):.3f}) | {(d < 0).sum()} / {(d > 0).sum()} | {d.mean() / se if se > 0 else float('nan'):+.1f} |")
(WORK / "strange_table.md").write_text("\n".join(lines) + "\n")
(WORK / "strange_table.json").write_text(json.dumps(out, indent=1))
print("\n".join(lines))
