"""Scratch (reader of the protocol): can the row 'all' of L move by the margin while the
capillary row does not? A favourable signal (the blurred true lumen share, no speckle, tail or
noise), the best threshold of eye 6006, and two helpers that know the truth: one takes away the
false marks beside wide vessels only, the other the false marks beside capillaries only.
Simulated eyes; no random draw, so no seed. Usage: attack_rows.py OUT_JSON
"""

import json
import sys

import numpy as np
from scipy import ndimage

HERE = sys.argv[0].rsplit("/", 1)[0]
SIGMA = (18.0 / 2.3548 / 12.5, 0.62, 0.62)


def load(eye: int) -> dict[str, np.ndarray]:
    d = dict(np.load(f"{HERE}/truth_eye{eye}.npz"))
    d["cls"] = (d["share"] >= 0.5) | (d["axis_um"] > 0)
    d["cap"] = d["cls"] & (d["holder_kind"] == 3)
    d["wide"] = d["cls"] & (d["holder_kind"] != 3)
    d["signal"] = ndimage.gaussian_filter(d["share"].astype(np.float64), SIGMA)
    return d


def dice(mark: np.ndarray, truth: np.ndarray) -> float:
    return float(2.0 * (mark & truth).sum() / max(int(mark.sum()) + int(truth.sum()), 1))


def rows(mark: np.ndarray, d: dict) -> dict:
    return {
        "all": round(dice(mark, d["cls"]), 4),
        "wide": round(dice(mark & ~d["cap"], d["wide"]), 4),
        "capillary": round(dice(mark & ~d["wide"], d["cap"]), 4),
    }


d6 = load(6006)
levels = np.unique(np.quantile(d6["signal"], np.linspace(0.5, 0.995, 40)))
cut = float(max(levels, key=lambda v: dice(d6["signal"] >= v, d6["cls"])))
found: dict = {"script": "protocol/attack/attack_rows.py", "level_from_eye_6006": cut}
box = np.ones((3, 3, 3), dtype=bool)
for eye in (6006, 6007, 6008):
    d = d6 if eye == 6006 else load(eye)
    mark = d["signal"] >= cut
    false = mark & ~d["cls"]
    near_wide = ndimage.binary_dilation(d["wide"], box)
    near_cap = ndimage.binary_dilation(d["cap"], box)
    found[f"eye{eye}"] = {
        "threshold": rows(mark, d),
        "false_marks": int(false.sum()),
        "false_marks_beside_a_wide_voxel": int((false & near_wide).sum()),
        "false_marks_beside_capillary_voxels_only": int((false & near_cap & ~near_wide).sum()),
        "false_marks_beside_no_lumen_voxel": int((false & ~near_cap & ~near_wide).sum()),
        "without_the_false_marks_beside_wide_vessels": rows(mark & ~(false & near_wide), d),
        "without_the_false_marks_beside_capillaries_only": rows(
            mark & ~(false & near_cap & ~near_wide), d
        ),
        "every_wide_voxel_found_and_no_false_mark_beside_wide": rows(
            (mark & ~(false & near_wide)) | d["wide"], d
        ),
    }
json.dump(found, open(sys.argv[1], "w"), indent=1)
print(json.dumps(found, indent=1))
