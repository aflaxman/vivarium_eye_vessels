"""The counts of counts_by_the_raster.py over the eight eyes: least, mean, greatest, and
the class count of the truth raster beside that of the first counting probe.

Usage: summarise_counts.py OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
EYES = (6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008)
TRAIN = (6001, 6002, 6003, 6004, 6005)


def numbers(found: Any, path: str = "") -> dict[str, float]:
    out: dict[str, float] = {}
    if isinstance(found, dict):
        for key, value in found.items():
            out.update(numbers(value, f"{path}/{key}"))
    elif isinstance(found, list):
        for n, value in enumerate(found):
            out.update(numbers(value, f"{path}[{n}]"))
    elif isinstance(found, (int, float)) and not isinstance(found, bool):
        out[path] = float(found)
    return out


eyes = {eye: json.load(open(HERE / f"counts_eye{eye}.json")) for eye in EYES}
flat = {eye: numbers(found) for eye, found in eyes.items()}
probe = json.load(open(HERE.parent / "probes" / "positive_class_summary.json"))["per_eye_half_or_axis"]
summary: dict[str, Any] = {
    "script": "protocol/answer/summarise_counts.py",
    "eyes": list(EYES),
    "least_mean_greatest": {},
    "per_eye": {},
    "mean_of_training_eyes": {},
}
for key in flat[EYES[0]]:
    if key in ("/eye",) or "seconds" in key:
        continue
    values = np.array([flat[eye].get(key, np.nan) for eye in EYES])
    summary["least_mean_greatest"][key] = [
        round(float(v), 4) for v in (np.nanmin(values), np.nanmean(values), np.nanmax(values))
    ]
    summary["per_eye"][key] = [round(float(v), 4) for v in values]
    if key.startswith("/surfaces") or key.startswith("/length_in_field") or key == "/by_share/any lumen":
        summary["mean_of_training_eyes"][key] = round(
            float(np.mean([flat[eye][key] for eye in TRAIN])), 4
        )
summary["class_voxels_raster_over_probe"] = {
    str(eye): [
        int(eyes[eye]["class"]["all"]),
        int(probe[str(eye)]["voxels"]),
        round(eyes[eye]["class"]["all"] / probe[str(eye)]["voxels"], 4),
    ]
    for eye in EYES
}
json.dump(summary, open(sys.argv[1], "w"), indent=1)
