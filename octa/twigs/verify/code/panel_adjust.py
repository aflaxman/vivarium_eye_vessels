"""Do the scores of the simulated tiles follow the EYE (wide vessels near the zone, which both raters named
first) rather than the rule? Scores of the two raters averaged per tile; tree counts from panel_eyes.json."""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
eyes = json.loads((HERE / "work" / "panel_eyes.json").read_text())
raters = [{r["tile"]: r for r in json.loads(p.read_text())} for p in sorted((HERE.parent / "ratings").glob("rater_*.json"))]
tiles = sorted(eyes)
y = {q: np.array([np.mean([r[t][q] for r in raters]) for t in tiles]) for q in ("p_real", "vessels", "bed")}
near = np.array([eyes[t]["ge20_0.45"] + eyes[t]["ge20_0.6"] for t in tiles], float)
near45 = np.array([eyes[t]["ge20_0.45"] for t in tiles], float)
lob = np.array([eyes[t]["design"] == "lobules" for t in tiles], float)
A = np.array([eyes[t]["group"] == "rule A" for t in tiles], float)
B = np.array([eyes[t]["group"] == "rule B" for t in tiles], float)
print("rows of 20 um and more that cross 0.45 mm plus those that cross 0.60 mm, per eye, by group:", {g: float(np.mean([near[i] for i, t in enumerate(tiles) if eyes[t]["group"] == g])) for g in ("T0", "rule A", "rule B")})
for q in ("vessels", "p_real"):
    r = np.corrcoef(near, y[q])[0, 1]
    r45 = np.corrcoef(near45, y[q])[0, 1]
    X0 = np.c_[np.ones(len(tiles)), lob, A, B]
    X1 = np.c_[X0, near]
    b0, *_ = np.linalg.lstsq(X0, y[q], rcond=None)
    b1, *_ = np.linalg.lstsq(X1, y[q], rcond=None)
    res1 = y[q] - X1 @ b1
    se = np.sqrt(res1 @ res1 / (len(tiles) - X1.shape[1]) * np.diag(np.linalg.inv(X1.T @ X1)))
    print(f"{q}: correlation with the wide rows near the zone {r:+.2f} (with those on 0.45 mm alone {r45:+.2f}); rule A - T0 {b0[2]:+.2f} without and {b1[2]:+.2f} +- {se[2]:.2f} with the eye in the model; rule B - T0 {b0[3]:+.2f} without and {b1[3]:+.2f} +- {se[3]:.2f} with it; per wide row near the zone {b1[4]:+.2f} +- {se[4]:.2f}")
