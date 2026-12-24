"""What check14.py found: python tell_check.py FOLDER [NAME ...]: rms by group, the mean over the eyes"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from numbers14 import targets_14
T_MEAN, T_SD, GROUPS = targets_14(); rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2))); runs = {}
for p in sorted(Path(sys.argv[1]).glob("*.json")):
    r = json.loads(p.read_text()); runs.setdefault(r["name"], {})[r["eye"]] = r["numbers"]
names = sys.argv[2:] or list(runs); print("eyes", {n: sorted(runs[n]) for n in names}); G = [g for g in GROUPS]; tot = {n: [] for n in names}
for g in G:
    m, sd = np.array(T_MEAN[g], float), np.array(T_SD[g], float); row = []
    for n in names:
        each = [np.array(v[g], float) for v in runs[n].values()]; mean = np.nanmean(each, axis=0); row.append((rms((mean - m) / sd), float(np.mean([rms(np.nan_to_num((q - m) / sd)) for q in each])))); tot[n].append(row[-1])
    print(f"{g:14s}" + "   ".join(f"{a:5.2f} {b:5.2f}" for a, b in row))
print(f"{'mean':14s}" + "   ".join(f"{np.mean([a for a, _ in tot[n]]):5.2f} {np.mean([b for _, b in tot[n]]):5.2f}" for n in names), "  (first: of the mean over the eyes; second: the mean over single eyes)")
