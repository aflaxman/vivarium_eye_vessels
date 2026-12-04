"""S against B*: are the pictures of the two changed kinds of trees alike each other where they are unlike U?
Correlation of the grey values of the same eye and acquisition, per recipe and region; all 96 pictures.
    /opt/vev/bin/python -I verify/code/v_same_pictures2.py  ->  verify/work/v_same_pictures2.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
SETS = STAGE / "build" / "sets"
yy, xx = np.indices((304, 304))
R = np.hypot(yy - 151.5, xx - 151.5) * 3.0 / 304.0
REGIONS = {"whole": np.ones((304, 304), bool), "inside_0.6_mm": R < 0.6, "ring_0.6_to_1.4_mm": (R >= 0.6) & (R <= 1.4), "outside_1.4_mm": R > 1.4}
grey = lambda p: np.asarray(Image.open(p).convert("L")).astype(float)  # noqa: E731
out = {}
for recipe, lab in (("g1lumen_units_inner", "large"), ("g1_units_svc", "all"), ("g1_units_dvc", "thin")):
    names = sorted(p.stem for p in (SETS / "U" / recipe / "images").glob("*.png"))
    row = {}
    for a, b in (("U", "S"), ("U", "Bs"), ("S", "Bs")):
        c = {k: [] for k in REGIONS}
        d = []
        for n in names:
            x, y = grey(SETS / a / recipe / "images" / f"{n}.png"), grey(SETS / b / recipe / "images" / f"{n}.png")
            for k, m in REGIONS.items():
                c[k].append(float(np.corrcoef(x[m], y[m])[0, 1]))
            la, lb = grey(SETS / a / recipe / "labels" / lab / f"{n}.png") > 127, grey(SETS / b / recipe / "labels" / lab / f"{n}.png") > 127
            d.append(2.0 * (la & lb).sum() / max(la.sum() + lb.sum(), 1))
        row[f"{a}_against_{b}"] = {"picture_correlation": {k: float(np.mean(v)) for k, v in c.items()}, "label_dice": float(np.mean(d))}
        print(recipe, a, b, {k: round(float(np.mean(v)), 3) for k, v in c.items()}, "label dice", round(float(np.mean(d)), 3))
    out[recipe] = row
(STAGE / "verify" / "work" / "v_same_pictures2.json").write_text(json.dumps(out, indent=1))
