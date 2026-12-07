"""The two parts of the rate e of reading S3 with the voxels beside vessels taken out, for
the draft of addendum 2. No method is scored and no network is loaded.

    python parts_of_e_away_from_vessels.py   # writes parts_of_e_away_from_vessels.json

A voxel is away from every vessel when no class voxel lies within 2 voxels of it (each
side of a voxel counted as 1, Euclidean: the distance of line 3 of the row rule of the
protocol's 3.6). Counted: the voxels with the tail label and the voxels without it among
those, in the whole volume and inside the mask of 3.4, and by sample. Eyes 6001 and 6006
(simulated prototype networks), scan 0 (instrument seeds 600100 and 600600), the files
of ``harness/cache_few`` (version 2's forms). No test eye.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import ndimage

CACHE = Path(__file__).resolve().parents[2] / "harness" / "cache_few"
SHAPE = (16, 304, 304)
SCANS = (("held", 6006, 0), ("random", 6006, 0), ("random", 6001, 0))


def tail_label(family: str, field: int, q: int) -> np.ndarray:
    with np.load(CACHE / "volumes" / family / f"field{field}_q{q}.npz") as held:
        bits = np.unpackbits(held["tail_bits"])[: int(np.prod(SHAPE))]
    return bits.reshape(SHAPE).astype(bool)


def counted(chosen: np.ndarray) -> dict:
    return {
        "voxels": int(chosen.sum()),
        "by_sample": [int(v) for v in chosen.sum(axis=(1, 2))],
    }


def main() -> None:
    found: dict[str, dict] = {}
    for family, field, q in SCANS:
        with np.load(CACHE / "truth" / f"field{field}.npz") as held:
            klass, under = held["klass"], held["under"].astype(bool)
        away = ndimage.distance_transform_edt(klass == 0) > 2.0
        tail = tail_label(family, field, q)
        found[f"eye {field}, {family}, scan {q}"] = {
            "voxels_away_from_every_vessel": int(away.sum()),
            "of_them_inside_the_mask": int((away & under).sum()),
            "tail_and_away": counted(tail & away),
            "no_tail_and_away": counted(~tail & away),
            "tail_and_away_inside_the_mask": counted(tail & away & under),
            "no_tail_and_away_inside_the_mask": counted(~tail & away & under),
        }
    Path(__file__).with_suffix(".json").write_text(json.dumps(found, indent=1) + "\n")
    for scan, parts in found.items():
        print(scan, parts["voxels_away_from_every_vessel"], parts["of_them_inside_the_mask"])
        for name in list(parts)[2:]:
            print("  ", name, parts[name]["voxels"], parts[name]["by_sample"])


if __name__ == "__main__":
    main()
