"""After the reading, deciding nothing: how much of what arm R loses hangs on its threshold. The best threshold is looked up on the test
scans themselves, so this is the most that a threshold could give, not a score that anybody could reach without the answers."""
import sys, json
from pathlib import Path
T = Path("SCRATCH/t3d"); sys.path.insert(0, str(T / "code"))
import numpy as np
from evaluate import curves
cut = json.loads((T / "scores/thresholds.json").read_text()); out = {}
for region in ("under", "under wide", "all"):
    for arm in ("random", "held"):
        own, best, where, p, r = [], [], [], [], []
        for s in range(201, 207):
            n = f"{arm}_s{s}"; c = curves("test_held", n, region).mean(axis=(0, 1))
            k = int(c.argmax()); own.append(c[cut[n] - 1]); best.append(c[k]); where.append(k + 1)
            p.append(curves("test_held", n, region, "precision").mean(axis=(0, 1))[k]); r.append(curves("test_held", n, region, "recall").mean(axis=(0, 1))[k])
        out[f"{region}, {arm}"] = {"at its threshold": float(np.mean(own)), "at the best one of the test scans": float(np.mean(best)), "thresholds": where, "precision there": float(np.mean(p)), "recall there": float(np.mean(r))}
    c = curves("test_held", "best method without learning", region).mean(axis=(0, 1)); k = int(c.argmax())
    out[f"{region}, without learning"] = {"at its threshold": float(c[144 - 1]), "at the best one of the test scans": float(c[k]), "thresholds": [k + 1]}
print(json.dumps(out, indent=1)); Path("threshold.json").write_text(json.dumps(out, indent=1))
