"""python cut_groups.py FOLDER KEY KEY ... [full:GROUP]   (KEY: amount_cut; mean over eyes)"""
import json, sys
from pathlib import Path
import numpy as np
from fit16 import targets_15
from fit14_parts import rms
m, sd, groups = targets_15(); groups = [g for g in groups if g != "zone"]; f = Path(sys.argv[1]); keys = [a for a in sys.argv[2:] if not a.startswith("full:")]; full = [a[5:] for a in sys.argv[2:] if a.startswith("full:")]; got = {k: [json.loads(p.read_text())["numbers"] for p in sorted(f.glob(f"{k}_*.json"))] for k in keys}
print(f"{'':14s}" + "".join(f"{k:>12s}" for k in keys))
for g in groups:
    print(f"{g:14s}" + "".join(f"{np.nanmean([rms((np.array(v[g], float) - m[g]) / sd[g]) for v in got[k]]):12.2f}" for k in keys))
print(f"{'mean':14s}" + "".join(f"{np.nanmean([[rms((np.array(v[g], float) - m[g]) / sd[g]) for g in groups] for v in got[k]]):12.2f}" for k in keys))
np.set_printoptions(linewidth=200, suppress=True)
for g in full:
    print(g, "prints", np.round(m[g], 3)); [print("   ", k, np.round(np.nanmean([np.array(v[g], float) for v in got[k]], 0), 3)) for k in keys]
