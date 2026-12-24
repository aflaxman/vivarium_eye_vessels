"""Named settings on several eyes against the prints, group by group: python check_groups.py FOLDER NAME NAME ... [eyes=2002,2005] [full:GROUP]"""
import json, sys
from pathlib import Path
import numpy as np
from fit18 import targets_15
from fit14_parts import rms
m, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]; f = Path(sys.argv[1]); a = sys.argv[2:]; names = [n for n in a if ":" not in n and "=" not in n]; full = [n[5:] for n in a if n.startswith("full:")]; only = next((n[5:].split(",") for n in a if n.startswith("eyes=")), None); got = {}
for n in names:
    got[n] = {}
    for p in sorted(f.glob(f"{n}_*.json")):
        q = json.loads(p.read_text())
        if q.get("name", n) == n and (only is None or str(q["eye"]) in only):
            got[n][str(q["eye"])] = q["numbers"]
eyes = sorted(set.intersection(*[set(v) for v in got.values()])); print("eyes", eyes); w = max(10, *(len(n) for n in names)) + 2
print(f"{'':14s}" + "".join(f"{n:>{2 * w}s}" for n in names) + "      (each eye, the mean eye)"); tot = {n: ([], []) for n in names}
for g in groups:
    row = ""
    for n in names:
        if any(g not in got[n][e] for e in eyes):
            row += f"{'-':>{w}s}{'-':>{w}s}"; continue
        x = float(np.nanmean([rms((np.array(got[n][e][g], float) - m[g]) / sd[g]) for e in eyes])); y = rms((np.nanmean([np.array(got[n][e][g], float) for e in eyes], 0) - m[g]) / sd[g]); tot[n][0].append(x); tot[n][1].append(y); row += f"{x:{w}.2f}{y:{w}.2f}"
    print(f"{g:14s}{row}")
print(f"{'mean':14s}" + "".join(f"{np.nanmean(tot[n][0]):{w}.2f}{np.nanmean(tot[n][1]):{w}.2f}" for n in names)); np.set_printoptions(linewidth=210, suppress=True)
for g in full:
    print(g, "prints", np.round(m[g], 3)); [print(f"   {n:10s}", np.round(np.nanmean([np.array(got[n][e][g], float) for e in eyes], 0), 3)) for n in names]
