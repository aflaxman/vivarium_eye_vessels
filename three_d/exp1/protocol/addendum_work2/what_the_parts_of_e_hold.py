"""What the two parts of the rate e of reading S3 hold (addendum 1, A.9), for the draft of
addendum 2. No method is scored and no network is loaded.

    python what_the_parts_of_e_hold.py    # writes what_the_parts_of_e_hold.json beside itself

For the voxels with the tail label and no class voxel, and for the voxels with neither,
in the whole volume and inside the mask of the protocol's 3.4: how many there are, how
many have a class voxel among their 26 neighbours, how many hold any lumen, and how
they spread over the 16 samples. Eye 6006 (simulated prototype network), scan 0
(instrument seed 600600), families held and random, the files of ``harness/cache_few``
(version 2's forms). No test eye.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import ndimage

CACHE = Path(__file__).resolve().parents[2] / "harness" / "cache_few"
SHAPE = (16, 304, 304)
ALL_26 = np.ones((3, 3, 3), dtype=bool)


def tail_label(family: str, field: int, q: int) -> np.ndarray:
    with np.load(CACHE / "volumes" / family / f"field{field}_q{q}.npz") as held:
        bits = np.unpackbits(held["tail_bits"])[: int(np.prod(SHAPE))]
    return bits.reshape(SHAPE).astype(bool)


def described(chosen: np.ndarray, beside: np.ndarray, lumen: np.ndarray) -> dict:
    count = int(chosen.sum())
    return {
        "voxels": count,
        "with_a_class_voxel_among_26_neighbours": int((chosen & beside).sum()),
        "share_beside_a_class_voxel": round(
            float((chosen & beside).sum()) / max(count, 1), 4
        ),
        "share_with_any_lumen": round(float((chosen & (lumen > 0)).sum()) / max(count, 1), 4),
        "by_sample": [int(v) for v in chosen.sum(axis=(1, 2))],
    }


def main() -> None:
    with np.load(CACHE / "truth" / "field6006.npz") as held:
        klass, under, lumen = held["klass"], held["under"].astype(bool), held["lumen"]
    of_class = klass > 0
    beside = ndimage.binary_dilation(of_class, structure=ALL_26)
    found: dict[str, dict] = {}
    for family in ("held", "random"):
        tail = tail_label(family, 6006, 0)
        found[f"eye 6006, {family}, scan 0"] = {
            "tail_and_no_class_voxel": described(tail & ~of_class, beside, lumen),
            "neither": described(~tail & ~of_class, beside, lumen),
            "tail_and_no_class_voxel_inside_the_mask": described(
                tail & ~of_class & under, beside, lumen
            ),
            "neither_inside_the_mask": described(~tail & ~of_class & under, beside, lumen),
        }
    Path(__file__).with_suffix(".json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main()
