"""off_rows.py FILE.npz VERSION [GROUPS,.. [N]] : the rows of one version (flick.py, dark_bands.py, more_rows.py) that lie farthest from the saved scans, group by group: how many spreads off, its value, the mean and the spread of the saved scans. /opt/vml -W ignore -B."""
import sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
import fit18
f, ver = sys.argv[1:3]; groups = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "all" else None; N = int(sys.argv[4]) if len(sys.argv) > 4 else 12
vs, names, V = fit18.joined(f); i = vs.index(ver)
z = [np.load(q, allow_pickle=True) for q in (fit18.SAVED, fit18.DARK, fit18.MORE)]; ref = {}
for q in z:
    for n, m, s in zip(q["names"], q["mean"], q["spread"]): ref[str(n)] = (float(m), float(s))
rows = {}
for n, v in zip(names, V[i]):
    g, log, least = fit18.group_of(n)
    if g is None or n not in ref: continue
    m, s = ref[n]
    if log: d = (np.log(max(v, 1e-9)) - np.log(max(m, 1e-9))) / max(s / max(m, 1e-9), least)
    else: d = (v - m) / max(s, least if least > 0 else -least * abs(m), 1e-9)
    rows.setdefault(g, []).append((d, n, v, m, s))
for g, r in rows.items():
    if groups and g not in groups: continue
    if g == "all" and not groups: continue
    r.sort(key=lambda t: -abs(t[0])); print(f"{g}  rms {np.sqrt(np.mean([min(abs(t[0]), 8) ** 2 for t in r])):.2f}  of {len(r)}")
    for d, n, v, m, s in r[:N]: print(f"   {d:+6.1f}  {n:44s} {v:9.4f}   saved {m:9.4f} ({s:.4f})")
