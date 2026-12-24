"""Group by group, the mean over eyes of the numbers of named settings of the deep layer against the prints: python deep_groups.py FOLDER NAME NAME... [full:GROUP]"""
import json, sys
from pathlib import Path
import numpy as np
from deep_fit import rms, targets
m, sd, groups = targets(); f = Path(sys.argv[1]); names = [a for a in sys.argv[2:] if not a.startswith("full:")]; full = [a[5:] for a in sys.argv[2:] if a.startswith("full:")]; got = {n: [json.loads(p.read_text())["numbers"] for p in sorted(f.glob(f"{n}_*.json"))] for n in names}
print(f"{'':14s}" + "".join(f"{n[:9]:>16s}" for n in names) + "    (mean over eyes of each eye's distance, and distance of the mean eye)")
for g in groups:
    print(f"{g:14s}" + "".join(f"{np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for v in got[n]]):8.2f}{rms((np.nanmean([v[g] for v in got[n]], 0) - m[g]) / sd[g]):8.2f}" for n in names))
print(f"{'mean':14s}" + "".join(f"{np.mean([np.mean([rms((np.array(v[g]) - m[g]) / sd[g]) for v in got[n]]) for g in groups]):8.2f}{np.mean([rms((np.nanmean([v[g] for v in got[n]], 0) - m[g]) / sd[g]) for g in groups]):8.2f}" for n in names), [len(got[n]) for n in names])
np.set_printoptions(linewidth=200, suppress=True)
for g in full:
    print(g, "prints", np.round(m[g], 3), "sd", np.round(sd[g], 3)); [print("   ", n, np.round(np.nanmean([v[g] for v in got[n]], 0), 3)) for n in names]
