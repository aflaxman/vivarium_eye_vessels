"""How far each published picture stands from the others by the groups of the fit: python prints_loo.py"""
import sys, json, os
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_q"); sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
import numpy as np
from PIL import Image
from search15 import about_the_middle, numbers14
from measure_runs import more_of
from fit33 import targets_33
from fit14_parts import rms
from larger_of_runs import PR
from outline import G
m, sd, groups = targets_33(); got = {}
for n, f in PR.items():
    pic = np.asarray(Image.open(f).convert("L")); got[n] = {**numbers14(pic, "loo"), "cells about": about_the_middle(pic), **more_of(G(f))}
json.dump(got, open("/dev/shm/look2/prints_numbers33.json", "w")); names = list(got); print(f"{'group':15s}" + "".join(f"{n:>8s}" for n in names)); tot = {n: [] for n in names}
for g in groups:
    row = f"{g:15s}"
    for n in names:
        rest = np.nanmean([np.array(got[k][g], float) for k in names if k != n], 0); d = rms((np.array(got[n][g], float) - rest) / sd[g]); tot[n].append(d); row += f"{d:8.2f}"
    print(row)
print(f"{'mean':15s}" + "".join(f"{np.nanmean(tot[n]):8.2f}" for n in names), " all", round(float(np.nanmean([v for q in tot.values() for v in q])), 2))
