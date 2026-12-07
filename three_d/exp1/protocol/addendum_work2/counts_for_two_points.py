"""Counts for two points of the draft of addendum 2. No method is scored and no network
is loaded: the truth of a field and the tail label of a scan are counted, nothing else.

    python counts_for_two_points.py       # writes counts_for_two_points.json beside itself

1. The voxels below the line of the rate e of reading S3 (addendum 1, A.9): voxels with
   the tail label and no class voxel, and voxels with neither, in the whole volume (the
   L marks) and inside the mask of the protocol's 3.4 (the U marks). Class voxels that
   the scan could not show are class voxels and are in neither part.
2. K2 without the largest vessel (protocol, 3.6), in two readings: the pixels made again
   from the voxels that are left (as built), and the pixels of the first form less every
   pixel whose A-scan holds a voxel of a largest run.

Fields and scans: the files of ``harness/cache_few`` for eyes 6001 and 6006 (simulated
prototype networks; instrument seeds 600100 and 600600; version 2's forms). No test eye.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import ndimage

CACHE = Path(__file__).resolve().parents[2] / "harness" / "cache_few"
SHAPE = (16, 304, 304)
ALL_26 = np.ones((3, 3, 3), dtype=bool)
SCANS = (("held", 6006, 0), ("random", 6006, 0), ("random", 6001, 0))


def tail_label(family: str, field: int, q: int) -> np.ndarray:
    with np.load(CACHE / "volumes" / family / f"field{field}_q{q}.npz") as held:
        bits = np.unpackbits(held["tail_bits"])[: int(np.prod(SHAPE))]
    return bits.reshape(SHAPE).astype(bool)


def parts_of_e(truth: dict[str, np.ndarray], tail: np.ndarray) -> dict[str, int]:
    no_class = truth["klass"] == 0
    under = truth["under"].astype(bool)
    return {
        "tail_and_no_class_voxel": int((tail & no_class).sum()),
        "neither": int((~tail & no_class).sum()),
        "tail_and_no_class_voxel_inside_the_mask": int((tail & no_class & under).sum()),
        "neither_inside_the_mask": int((~tail & no_class & under).sum()),
        "voxels_inside_the_mask": int(under.sum()),
    }


def k2_of(k: np.ndarray) -> np.ndarray:
    kinds = (k == 1).any(axis=0) + 2 * (k == 2).any(axis=0)
    return np.where(kinds == 3, 0, kinds)


def two_readings(k: np.ndarray) -> dict[str, int]:
    first = k2_of(k)
    fewer = k.copy()
    of_largest = np.zeros(k.shape, dtype=bool)
    for kind in (1, 2):
        labels, count = ndimage.label(k == kind, structure=ALL_26)
        sizes = np.bincount(labels.ravel(), minlength=count + 1)[1:]
        if len(sizes):
            largest = labels == int(np.argmax(sizes)) + 1
            fewer[largest] = 0
            of_largest |= largest
    made_again = k2_of(fewer)
    left_out = np.where(of_largest.any(axis=0), 0, first)
    only_made_again = (made_again > 0) & (left_out == 0)
    return {
        "pixels_first_form_artery": int((first == 1).sum()),
        "pixels_first_form_vein": int((first == 2).sum()),
        "pixels_made_again_artery": int((made_again == 1).sum()),
        "pixels_made_again_vein": int((made_again == 2).sum()),
        "pixels_left_out_artery": int((left_out == 1).sum()),
        "pixels_left_out_vein": int((left_out == 2).sum()),
        "counted_by_made_again_only": int(only_made_again.sum()),
        "of_these_not_counted_in_the_first_form": int((only_made_again & (first == 0)).sum()),
        "counted_by_left_out_only": int(((left_out > 0) & (made_again == 0)).sum()),
    }


def main() -> None:
    found: dict[str, dict] = {"parts_of_e": {}, "k2_without_the_largest": {}}
    for family, field, q in SCANS:
        with np.load(CACHE / "truth" / f"field{field}.npz") as held:
            truth = {name: held[name] for name in ("klass", "under", "k")}
        found["parts_of_e"][f"eye {field}, {family}, scan {q}"] = parts_of_e(
            truth, tail_label(family, field, q)
        )
        found["k2_without_the_largest"][f"eye {field}"] = two_readings(truth["k"])
    Path(__file__).with_suffix(".json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main()
