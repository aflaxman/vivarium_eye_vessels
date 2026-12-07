"""Do the rows 'wide' and 'capillary' of L tell the classes apart once a false mark belongs
to one row by the rule of the protocol, section 3.6 (beside a wide class voxel: the wide row;
else the row of the nearest class voxel within two voxels; else both)? The probe of the reader of
the protocol (protocol/attack/attack_rows.py) is run again with the old rows and the new.

A favourable signal: the true lumen share, blurred (18 um in depth, 0.62 pixel in the plane),
no speckle, tail or noise; the level is the best threshold of eye 6006. The arrays are those
of the reader's counting probe (protocol/attack/truth_eye600N.npz: sampled tubes, holder by
kind), not the truth raster. Simulated eyes; no random draw, so no seed.

Usage: rows_by_nearest.py OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

ATTACK = Path(__file__).resolve().parents[1] / "attack"
SIGMA = (18.0 / 2.3548 / 12.5, 0.62, 0.62)
REACH = 2.0


def load(eye: int) -> dict[str, np.ndarray]:
    d = dict(np.load(ATTACK / f"truth_eye{eye}.npz"))
    d["cls"] = (d["share"] >= 0.5) | (d["axis_um"] > 0)
    d["cap"] = d["cls"] & (d["holder_kind"] == 3)
    d["wide"] = d["cls"] & (d["holder_kind"] != 3)
    d["signal"] = ndimage.gaussian_filter(d["share"].astype(np.float64), SIGMA)
    d["to_wide"] = ndimage.distance_transform_edt(~d["wide"])
    d["to_cap"] = ndimage.distance_transform_edt(~d["cap"])
    return d


def dice(mark: np.ndarray, truth: np.ndarray) -> float:
    return float(2.0 * (mark & truth).sum() / max(int(mark.sum()) + int(truth.sum()), 1))


def old_rows(mark: np.ndarray, d: dict[str, np.ndarray]) -> dict[str, float]:
    return {
        "all": round(dice(mark, d["cls"]), 4),
        "wide": round(dice(mark & ~d["cap"], d["wide"]), 4),
        "capillary": round(dice(mark & ~d["wide"], d["cap"]), 4),
    }


def new_rows(
    mark: np.ndarray, d: dict[str, np.ndarray], wide_first: bool = True
) -> dict[str, float]:
    """The rows of the protocol (``wide_first``), or the reader's form: the row of the
    nearest class voxel alone."""
    false = mark & ~d["cls"]
    far = np.minimum(d["to_wide"], d["to_cap"]) > REACH
    # a wide class voxel among the 26 neighbours
    beside_wide = (d["to_wide"] < 2.0) if wide_first else np.zeros(mark.shape, dtype=bool)
    of_wide = false & (beside_wide | far | (d["to_wide"] <= d["to_cap"]))
    of_cap = false & ~beside_wide & (far | (d["to_cap"] <= d["to_wide"]))
    out = {"all": round(dice(mark, d["cls"]), 4)}
    for name, truth, wrong in (("wide", d["wide"], of_wide), ("capillary", d["cap"], of_cap)):
        hit = int((mark & truth).sum())
        out[name] = round(2.0 * hit / max(hit + int(truth.sum()) + int(wrong.sum()), 1), 4)
        out[f"recall_{name}"] = round(hit / max(int(truth.sum()), 1), 4)
        out[f"false_marks_of_{name}"] = int(wrong.sum())
    out["false_marks"] = int(false.sum())
    out["false_marks_of_both"] = int((of_wide & of_cap).sum())
    return out


d6 = load(6006)
levels = np.unique(np.quantile(d6["signal"], np.linspace(0.5, 0.995, 40)))
cut = float(max(levels, key=lambda v: dice(d6["signal"] >= v, d6["cls"])))
found: dict = {"script": "protocol/answer/rows_by_nearest.py", "level_from_eye_6006": cut}
box = np.ones((3, 3, 3), dtype=bool)
for eye in (6006, 6007, 6008):
    d = d6 if eye == 6006 else load(eye)
    mark = d["signal"] >= cut
    false = mark & ~d["cls"]
    beside_wide = false & ndimage.binary_dilation(d["wide"], box)
    found[f"eye{eye}"] = {
        "old_rows": old_rows(mark, d),
        "old_rows_without_the_false_marks_beside_wide_vessels": old_rows(mark & ~beside_wide, d),
        "nearest_only": new_rows(mark, d, wide_first=False),
        "nearest_only_without_the_false_marks_beside_wide_vessels": new_rows(
            mark & ~beside_wide, d, wide_first=False
        ),
        "new_rows": new_rows(mark, d),
        "new_rows_without_the_false_marks_beside_wide_vessels": new_rows(mark & ~beside_wide, d),
    }
json.dump(found, open(sys.argv[1], "w"), indent=1)
print(json.dumps(found, indent=1))
