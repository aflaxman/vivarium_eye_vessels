"""Is the low correlation between the pictures of the kinds of trees a small shift of the same capillaries, or another
bed? (1) the best correlation over shifts of up to 3 px; (2) the share of the thin-line label of U (superficial and deep
sets) that has a line of the other set within 2 px, beside two noise draws of U (same bed) and beside another eye
(another bed altogether). First acquisition of each of the 24 eyes; the ring outside 0.6 mm only for (1).

    /opt/vev/bin/python -I verify/code/v_same_pictures3.py  ->  verify/work/v_same_pictures3.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
SETS = STAGE / "build" / "sets"
yy, xx = np.indices((304, 304))
R = np.hypot(yy - 151.5, xx - 151.5) * 3.0 / 304.0
OUTER = (R >= 0.6) & (np.abs(yy - 151.5) < 140) & (np.abs(xx - 151.5) < 140)
grey = lambda p: np.asarray(Image.open(p).convert("L")).astype(float)  # noqa: E731


def best_shift(a: np.ndarray, b: np.ndarray) -> float:
    best = -1.0
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            c = np.roll(np.roll(b, dy, 0), dx, 1)
            best = max(best, float(np.corrcoef(a[OUTER], c[OUTER])[0, 1]))
    return best


def within(a: np.ndarray, b: np.ndarray, tol: float = 2.0) -> float:
    if not a.any() or not b.any():
        return float("nan")
    return float((ndi.distance_transform_edt(~b)[a] <= tol).mean())


out = {}
for recipe in ("g1_units_svc", "g1_units_dvc"):
    rows = {k: {"best_correlation_over_shifts": [], "share_of_U_thin_lines_within_2px": []} for k in ("S", "Bs", "U_other_noise", "U_another_eye")}
    for eye in range(6501, 6525):
        u = SETS / "U" / recipe
        a, la = grey(u / "images" / f"e{eye}_a0.png"), grey(u / "labels" / "thin" / f"e{eye}_a0.png") > 127
        other_eye = eye + 2 if eye + 2 <= 6524 else eye - 2
        pairs = {"S": (SETS / "S" / recipe, f"e{eye}_a0"), "Bs": (SETS / "Bs" / recipe, f"e{eye}_a0"), "U_other_noise": (u, f"e{eye}_a1"), "U_another_eye": (u, f"e{other_eye}_a0")}
        for k, (folder, name) in pairs.items():
            b, lb = grey(folder / "images" / f"{name}.png"), grey(folder / "labels" / "thin" / f"{name}.png") > 127
            rows[k]["best_correlation_over_shifts"].append(best_shift(a, b))
            rows[k]["share_of_U_thin_lines_within_2px"].append(within(la, lb))
    out[recipe] = {k: {q: float(np.nanmean(v)) for q, v in r.items()} for k, r in rows.items()}
    print(recipe, {k: {q: round(x, 3) for q, x in r.items()} for k, r in out[recipe].items()})
(STAGE / "verify" / "work" / "v_same_pictures3.json").write_text(json.dumps(out, indent=1))
