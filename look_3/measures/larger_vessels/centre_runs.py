"""The runs of a search at its centre, one for every eye: python centre_runs.py FOLDER EYES_COUNT [GROUP,GROUP full]"""
import sys
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from fit33 import targets_33, load
from fit14_parts import rms
np.set_printoptions(linewidth=200, suppress=True, precision=3); m, sd, groups = targets_33(); runs = [r for r in load([sys.argv[1]]) if r["k"] < int(sys.argv[2])]; print(len(runs), "eyes:", " ".join(r["eye"] for r in runs)); a, b = [], []
for g in groups:
    v = [np.array(r["numbers"].get(g, [np.nan] * len(m[g])), float) for r in runs]; one, mean = float(np.nanmean([rms((q - m[g]) / sd[g]) for q in v])), rms((np.nanmean(v, 0) - m[g]) / sd[g]); a.append(one); b.append(mean); print(f"{g:15s}{one:8.2f}{mean:8.2f}")
print(f"{'mean':15s}{np.nanmean(a):8.2f}{np.nanmean(b):8.2f}")
for g in (sys.argv[3].split(",") if len(sys.argv) > 3 else []): x = np.nanmean([np.array(r["numbers"][g], float) for r in runs], 0); print(g, "\n   prints", np.round(m[g], 3), "\n   ours  ", np.round(x, 3), "\n   in sd ", np.round((x - m[g]) / sd[g], 1))
