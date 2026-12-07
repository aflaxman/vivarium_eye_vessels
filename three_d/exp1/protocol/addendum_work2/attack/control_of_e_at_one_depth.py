"""Is a voxel without a tail, away from every vessel, a fair control for a voxel with a tail
at the same depth? The held scan 0 of simulated eye 6006 (instrument seed 600600) is made
again by the maker; counted by sample, among the voxels away from every vessel (no class
voxel within 2 voxels; truth of ``harness/cache_few``): the mean noise in V (cut at zero)
where the tail label is 1 and where it is 0, the mean tail in V, and how many voxels with
the tail label have a tail below one grey level. No method is scored.

    control_of_e_at_one_depth.py OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import corner_c1_c2c as probe
from corner_c1_c2c import volumes

FIELD, Q = 6006, 0


def main(out: str) -> None:
    eye = volumes.open_eye(probe.prefix_of(FIELD), FIELD)
    made = volumes.scan(eye, "held", Q, with_chain=False)
    with np.load(probe.EXP / "harness" / "cache_few" / "truth" / f"field{FIELD}.npz") as held:
        klass = held["klass"]
    with np.load(
        probe.EXP / "harness" / "cache_few" / "volumes" / "held" / f"field{FIELD}_q{Q}.npz"
    ) as held:
        same_bytes = bool((held["volume"] == made.volume).all())
    away = ndimage.distance_transform_edt(klass == 0) > 2.0
    first, second = made.tail_label & away, ~made.tail_label & away
    noise = np.maximum(made.noise.astype(np.float64), 0.0)
    grey = eye.table["constants"]["white_v"] / eye.table["constants"]["byte_levels"]

    def mean(values: np.ndarray, chosen: np.ndarray) -> list[float | None]:
        return [
            round(float(values[s][chosen[s]].mean()), 5) if chosen[s].sum() >= 500 else None
            for s in range(16)
        ]

    faint = first & (made.tail < grey)
    found = {
        "script": "protocol/addendum_work2/attack/control_of_e_at_one_depth.py",
        "eye": FIELD,
        "q": Q,
        "family": "held",
        "instrument_seed": made.physics["instrument_seed"],
        "generator_seed": made.physics["generator_seed"],
        "the_volume_made_here_has_the_bytes_of_the_cached_one": same_bytes,
        "one_grey_level_v": round(float(grey), 5),
        "first_part_voxels": int(first.sum()),
        "second_part_voxels": int(second.sum()),
        "mean_noise_v_first_part_by_sample": mean(noise, first),
        "mean_noise_v_second_part_by_sample": mean(noise, second),
        "mean_tail_v_first_part_by_sample": mean(made.tail.astype(np.float64), first),
        "first_part_voxels_with_a_tail_below_one_grey_level": int(faint.sum()),
        "share_of_first_part_with_a_tail_below_one_grey_level": round(
            float(faint.sum() / first.sum()), 4
        ),
        "the_same_by_sample": [int(v) for v in faint.sum(axis=(1, 2))],
    }
    Path(out).write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
