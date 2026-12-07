"""The truth on the experiment's grid as each volume of one moving scan read it, for one
simulated network: time, what the displaced A-scans change, and the projection of the
truth against the instrument's 2D lumen label read through the same shifts.

Usage: through_a_scan.py PREFIX PRESET SEED OUT_JSON
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import faults  # noqa: E402
import tubes as tb  # noqa: E402
from vivarium_eye_vessels.octa import acquire, randomise  # noqa: E402

prefix, preset, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
made, _, _ = faults.read(prefix, preset)
t, plane = tb.of_scene(made)
truth = tb.draw(t, plane)
cover = tb.en_face(made)
shot = acquire.acquire(made, seed, randomise.Acquisition(motion=3.0))
start = time.time()
still = tb.experiment_grid(truth, made)
found: dict = {
    "network": prefix.rsplit("/", 1)[-1],
    "preset": preset,
    "seed_of_the_scan": seed,
    "motion": 3.0,
    "seconds_still": round(time.time() - start, 2),
    "volumes": [],
}


def dice(one: np.ndarray, other: np.ndarray) -> float:
    return float(2 * (one & other).sum() / (one.sum() + other.sum()))


for number, shifts in enumerate(tb.shifts_of(shot)):
    start = time.time()
    moved = tb.experiment_grid(truth, made, shifts)
    seconds = round(time.time() - start, 2)
    displaced = (shifts != 0).any(axis=-1)
    same_where_still = all(
        np.array_equal(moved[name][:, ~displaced], still[name][:, ~displaced])
        for name in ("lumen", "piece", "kind", "bed", "line", "layer", "classes", "several")
    )
    label = tb.slab_label([tb.slab_cover(cover, made, "all", shifts)]) > 0
    # the model grid holds every cell of the scene, so its projection is the whole lumen
    whole = tb.model_grid(truth, made, shifts)["lumen"].max(axis=0) > 0
    whole_still = tb.model_grid(truth, made)["lumen"].max(axis=0) > 0
    found["volumes"].append(
        {
            "volume": number,
            "a_scans_displaced": int(displaced.sum()),
            "largest_shift_fine_pixels": int(np.abs(shifts).max()),
            "seconds_through_shifts": seconds,
            "same_as_still_at_a_scans_without_shift": bool(same_where_still),
            "displaced_a_scans_whose_column_differs_from_still": int(
                (moved["lumen"][:, displaced] != still["lumen"][:, displaced])
                .any(axis=0)
                .sum()
            ),
            "dice_of_projected_truth_and_2d_label_read_through_the_shifts": round(
                dice(whole, label), 4
            ),
            "dice_of_projected_truth_not_shifted_and_that_label": round(
                dice(whole_still, label), 4
            ),
            "dice_at_displaced_a_scans_shifted": round(
                dice(whole[displaced], label[displaced]), 4
            ),
            "dice_at_displaced_a_scans_not_shifted": round(
                dice(whole_still[displaced], label[displaced]), 4
            ),
        }
    )
print(json.dumps(found, indent=1))
json.dump(found, open(out, "w"), indent=1)
