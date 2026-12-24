"""Means of the runs of a search so far beside the prints: python so_far.py FOLDER [GROUP ...]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from numbers14 import targets_14
m, d, groups = targets_14()
runs = [json.loads(p.read_text()) for p in sorted(Path(sys.argv[1]).glob("*_?.json"))]
want = sys.argv[2:] or groups
rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
print(len(runs), "pictures of", len({r["k"] for r in runs}), "nets")
for g in groups:
    y = np.array([r["numbers"][g] for r in runs if g in r["numbers"]], float); z = (np.nanmean(y, 0) - m[g]) / d[g]
    print(f"{g:14s} rms of the mean {rms(z):5.2f}   mean of the rms {np.mean([rms((v - m[g]) / d[g]) for v in y]):5.2f}")
    if g in want and sys.argv[2:]:
        print("   prints", np.round(m[g], 3), "\n   sd    ", np.round(d[g], 3), "\n   ours  ", np.round(np.nanmean(y, 0), 3))
