import json, sys
from pathlib import Path
T = Path("SCRATCH/t3d"); sys.path.insert(0, str(T / "code"))
import numpy as np
from evaluate import at, curves
cut = json.loads((T / "scores/thresholds.json").read_text())
eyes = json.loads((T / "data/test_eyes.json").read_text())["eyes"]
R = np.array([at("test_held", f"random_s{s}", cut[f"random_s{s}"]) for s in range(201, 207)])
H = np.array([at("test_held", f"held_s{s}", cut[f"held_s{s}"]) for s in range(201, 207)])
W = at("test_held", "best method without learning", 144)
d = R.mean(axis=0) - W
order = np.argsort(d); print("difference by eye", np.round(np.sort(d), 3))
i = int(order[len(order) // 2]); print("eye index", i, eyes[i], "difference", round(float(d[i]), 4), "random", round(float(R.mean(0)[i]), 3), "held", round(float(H.mean(0)[i]), 3), "without", round(float(W[i]), 3))
for n, a in (("random", R), ("held", H)):
    m = a.mean(axis=1); o = np.argsort(m); print(n, np.round(m, 4), "middle seed", 201 + int(o[len(o) // 2]), cut[f"{n}_s{201 + int(o[len(o) // 2])}"])
