"""The centres of two searches side by side, group by group, over the same eyes: python two_centres.py FOLDER_A FOLDER_B [full:GROUP]"""
import json, sys
from pathlib import Path
import numpy as np
from fit16 import targets_15
from fit14_parts import rms
m, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]; full = [a[5:] for a in sys.argv[3:]]; got = []
for f in (Path(a) for a in sys.argv[1:3]):
    t = json.loads((f / "threads.json").read_text()); r = {}
    for k in range(8):
        if (f / f"{k}_0.json").exists() and f"{k}_0" in t:
            q = json.loads((f / f"{k}_0.json").read_text()); r[q["eye"]] = {**q["numbers"], "threads about": t[f"{k}_0"][4:]}
    got.append(r)
eyes = sorted(set(got[0]) & set(got[1])); print("eyes", eyes); np.set_printoptions(linewidth=200, suppress=True); a, b = [], []
for g in groups:
    x = [[rms((np.array(r[e][g], float) - m[g]) / sd[g]) for e in eyes] for r in got]; o = [rms((np.nanmean([np.array(r[e][g], float) for e in eyes], 0) - m[g]) / sd[g]) for r in got]; a.append(np.nanmean(x[0])); b.append(np.nanmean(x[1])); print(f"{g:14s} each eye {a[-1]:5.2f} -> {b[-1]:5.2f}   the mean eye {o[0]:5.2f} -> {o[1]:5.2f}")
print(f"{'mean':14s} each eye {np.nanmean(a):5.2f} -> {np.nanmean(b):5.2f}")
for g in full:
    print(g, "prints", np.round(m[g], 3)); [print("   ", np.round(np.nanmean([np.array(r[e][g], float) for e in eyes], 0), 3)) for r in got]
