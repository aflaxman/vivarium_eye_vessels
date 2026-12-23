"""The runs of a design by how near their numbers lie to those of the prints.

    python rank_runs.py FOLDER [HOW_MANY]
"""
import json, sys
from pathlib import Path
import numpy as np
P = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port/targets.json")
d = json.loads(P.read_text())
groups = [g for g in d["groups"] if g != "zone"]
mean, sd = d["mean"], d["sd"]
rows = []
for p in Path(sys.argv[1]).glob("*.json"):
    if "settings" in p.name: continue
    r = json.loads(p.read_text())
    of = {}
    for g in [g for g in groups if g in r["numbers"]]:
        z = (np.array(r["numbers"][g], float) - np.array(mean[g])) / np.array(sd[g])
        z = z[np.isfinite(z)]
        of[g] = float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
    rows.append((np.mean(list(of.values())), r["k"], r["eye"], of))
rows.sort(key=lambda q: q[0])
many = int(sys.argv[2]) if len(sys.argv) > 2 else 8
print(len(rows), "runs; mean over all", round(float(np.mean([q[0] for q in rows])), 2))
print(f"{'k':>4s} {'eye':>5s} {'all':>5s} " + " ".join(f"{g[:9]:>9s}" for g in groups))
for q in rows[:many] + rows[-2:]:
    print(f"{q[1]:4d} {q[2]:>5s} {q[0]:5.2f} " + " ".join(f"{q[3].get(g, float('nan')):9.2f}" for g in groups))
by = {}
for q in rows: by.setdefault(q[2], []).append(q[0])
print({e: round(float(np.mean(v)), 2) for e, v in sorted(by.items())})
