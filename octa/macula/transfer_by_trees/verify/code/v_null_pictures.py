"""How far are the pictures of a null set (the trees of U, another draw of the bed and of the noise) from the builder's U
pictures of the same eye, beside S and B*? Correlation of grey values and Dice of the labels; 96 pictures.

    /opt/vev/bin/python -I verify/code/v_null_pictures.py [null2|null3]  ->  verify/work/v_<base>_pictures.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
BASE = sys.argv[1] if len(sys.argv) > 1 else "null2"
OFFSET = {"null2": 1000, "null3": 2000}[BASE]
N, B = STAGE / "verify" / "work" / BASE / "sets" / "U", STAGE / "build" / "sets"
grey = lambda p: np.asarray(Image.open(p).convert("L")).astype(float)  # noqa: E731
yy, xx = np.indices((304, 304))
R = np.hypot(yy - 151.5, xx - 151.5) * 3.0 / 304.0
out = {}
for recipe, lab in (("g1lumen_units_inner", "large"), ("g1_units_svc", "all"), ("g1_units_dvc", "thin")):
    names = sorted(p.stem for p in (B / "U" / recipe / "images").glob("*.png"))
    rows = {k: {"corr": [], "corr_outside_0.6": [], "dice": []} for k in ("null", "S", "Bs")}
    for n in names:
        eye, acq = int(n[1:5]), n.split("_")[1]
        u, lu = grey(B / "U" / recipe / "images" / f"{n}.png"), grey(B / "U" / recipe / "labels" / lab / f"{n}.png") > 127
        others = {"null": (N / recipe, f"e{eye + OFFSET}_{acq}"), "S": (B / "S" / recipe, n), "Bs": (B / "Bs" / recipe, n)}
        for k, (folder, name) in others.items():
            x, lx = grey(folder / "images" / f"{name}.png"), grey(folder / "labels" / lab / f"{name}.png") > 127
            rows[k]["corr"].append(float(np.corrcoef(u.ravel(), x.ravel())[0, 1]))
            rows[k]["corr_outside_0.6"].append(float(np.corrcoef(u[R >= 0.6], x[R >= 0.6])[0, 1]))
            rows[k]["dice"].append(float(2.0 * (lu & lx).sum() / max(lu.sum() + lx.sum(), 1)))
    out[recipe] = {k: {q: float(np.mean(v)) for q, v in r.items()} for k, r in rows.items()}
    print(recipe, lab, {k: {q: round(x, 3) for q, x in r.items()} for k, r in out[recipe].items()})
(STAGE / "verify" / "work" / f"v_{BASE}_pictures.json").write_text(json.dumps(out, indent=1))
