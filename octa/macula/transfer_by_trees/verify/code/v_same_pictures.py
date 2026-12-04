"""How alike are the pictures and labels of the three kinds of trees of the same eye and acquisition (same noise seed)?
From the builder's sets (simulated pictures only), all 96 pictures: the correlation of the grey values and the Dice of
the labels, U against S and U against B*, in the whole picture, within 0.6 mm of the fovea, in the ring of 0.6 to 1.4 mm
and outside 1.4 mm (the fovea is the middle of a simulated picture). And for comparison U against U of ANOTHER
acquisition of the same eye (other noise, same everything else) and U against U of another eye.

    /opt/vev/bin/python -I verify/code/v_same_pictures.py  ->  verify/work/v_same_pictures.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

STAGE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees")
SETS = STAGE / "build" / "sets"
RECIPES = {"g1lumen_units_inner": ["large"], "g1_units_svc": ["all"], "g1s_units_svc": ["thick", "thin"], "g1_units_dvc": ["thin"]}
yy, xx = np.indices((304, 304))
R = np.hypot(yy - 151.5, xx - 151.5) * 3.0 / 304.0
REGIONS = {"whole": np.ones((304, 304), bool), "inside_0.6_mm": R < 0.6, "ring_0.6_to_1.4_mm": (R >= 0.6) & (R <= 1.4), "outside_1.4_mm": R > 1.4}


def grey(p: Path) -> np.ndarray:
    return np.asarray(Image.open(p).convert("L")).astype(float)


def corr(a: np.ndarray, b: np.ndarray, m: np.ndarray) -> float:
    return float(np.corrcoef(a[m], b[m])[0, 1])


def dice(a: np.ndarray, b: np.ndarray, m: np.ndarray) -> float:
    a, b = a[m], b[m]
    den = a.sum() + b.sum()
    return float(2.0 * (a & b).sum() / den) if den else 1.0


def main() -> None:
    out = {}
    for recipe, labels in RECIPES.items():
        names = sorted(p.stem for p in (SETS / "U" / recipe / "images").glob("*.png"))
        row: dict = {}
        for other in ("S", "Bs"):
            c = {k: [] for k in REGIONS}
            d = {lab: {k: [] for k in REGIONS} for lab in labels}
            for n in names:
                a, b = grey(SETS / "U" / recipe / "images" / f"{n}.png"), grey(SETS / other / recipe / "images" / f"{n}.png")
                for k, m in REGIONS.items():
                    c[k].append(corr(a, b, m))
                for lab in labels:
                    la, lb = grey(SETS / "U" / recipe / "labels" / lab / f"{n}.png") > 127, grey(SETS / other / recipe / "labels" / lab / f"{n}.png") > 127
                    for k, m in REGIONS.items():
                        d[lab][k].append(dice(la, lb, m))
            row[f"U_against_{other}"] = {"picture_correlation": {k: float(np.mean(v)) for k, v in c.items()}, "label_dice": {lab: {k: float(np.mean(v)) for k, v in d[lab].items()} for lab in labels}}
        # U against U: another acquisition of the same eye; another eye
        c1, c2 = {k: [] for k in REGIONS}, {k: [] for k in REGIONS}
        d1 = {lab: {k: [] for k in REGIONS} for lab in labels}
        for n in names:
            if not n.endswith("_a0"):
                continue
            eye = n.split("_")[0]
            a, b = grey(SETS / "U" / recipe / "images" / f"{n}.png"), grey(SETS / "U" / recipe / "images" / f"{eye}_a1.png")
            nxt = f"e{int(eye[1:]) + 2 if int(eye[1:]) + 2 <= 6524 else 6501 + int(eye[1:]) % 2}_a0"  # an eye of the same handedness
            z = grey(SETS / "U" / recipe / "images" / f"{nxt}.png")
            for k, m in REGIONS.items():
                c1[k].append(corr(a, b, m))
                c2[k].append(corr(a, z, m))
            for lab in labels:
                la, lb = grey(SETS / "U" / recipe / "labels" / lab / f"{n}.png") > 127, grey(SETS / "U" / recipe / "labels" / lab / f"{eye}_a1.png") > 127
                for k, m in REGIONS.items():
                    d1[lab][k].append(dice(la, lb, m))
        row["U_against_U_other_noise_same_eye"] = {"picture_correlation": {k: float(np.mean(v)) for k, v in c1.items()}, "label_dice": {lab: {k: float(np.mean(v)) for k, v in d1[lab].items()} for lab in labels}}
        row["U_against_U_another_eye"] = {"picture_correlation": {k: float(np.mean(v)) for k, v in c2.items()}}
        out[recipe] = row
        print(recipe)
        for k, v in row.items():
            print("  ", k, "pictures", {a: round(b, 3) for a, b in v["picture_correlation"].items()}, "labels", {lab: {a: round(b, 3) for a, b in q.items()} for lab, q in v.get("label_dice", {}).items()})
    (STAGE / "verify" / "work" / "v_same_pictures.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
