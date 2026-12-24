"""Where a folder's pictures stand in named groups: python why33.py FOLDER GROUP,GROUP   (mean of the pictures beside the prints, in sd)"""
import sys, json, os
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from fit33 import targets_33, load
np.set_printoptions(linewidth=220, suppress=True, precision=3)
m, sd, groups = targets_33(); runs = load(sys.argv[1].split(",")); print(len(runs), "pictures")
for g in (sys.argv[2].split(",") if len(sys.argv) > 2 else groups):
    v = np.array([np.array(r["numbers"][g], float) for r in runs if g in r["numbers"]]); a = np.nanmean(v, 0); print(f"{g:14s} prints", np.round(m[g], 3)); print(f"{'':14s} ours  ", np.round(a, 3)); print(f"{'':14s} in sd ", np.round((a - m[g]) / sd[g], 1))
