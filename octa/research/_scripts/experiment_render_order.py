"""Section 5.3: why thin rows in layer 0 change a fundus drawing that draws none of them.

The stand-in capillary rows of experiment_tables.py (one row per perfused channel below
q_min, in layer 0, as arteries and veins) are far below what a labeller sees, and the
drawing still changes. This script puts a size on that: against the change that another
labeller seed makes on the unchanged table, and with the random rules of the labeller
switched off (drift of the visibility threshold, wobble of the edges, wander of the
stroke, the rule of the rim).

Usage: experiment_render_order.py [SEED]; writes cache/experiment_render_order.json
"""

from __future__ import annotations

import json
import sys

import common as c
from experiment_tables import with_channels
from vivarium_eye_vessels.vnv import observation

FRAMES = ("07_h", "12_h")
LABELLER_SEED = 5
QUIET = dict(
    vis_sigma=0.0,
    edge_jitter_px=0.0,
    edge_slow_px=0.0,
    wander_px=0.0,
    rim_stop_thin=0.0,
    rim_stop_wide=0.0,
)


def main() -> None:
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
    state, nodes = c.load(seed)
    extended = with_channels(state, nodes, layer=0)
    record: dict = {
        "seed": seed,
        "labeller_seed": LABELLER_SEED,
        "rows_as_made": int(len(nodes)),
        "rows_with_channels": int(len(extended)),
        "rules_switched_off": sorted(QUIET),
        "frames": {},
    }
    for frame in FRAMES:
        as_made = observation.render(nodes, frame, seed=LABELLER_SEED)["all"]
        other_seed = observation.render(nodes, frame, seed=LABELLER_SEED + 1)["all"]
        with_rows = observation.render(extended, frame, seed=LABELLER_SEED)["all"]
        quiet_as_made = observation.render(nodes, frame, seed=LABELLER_SEED, params=QUIET)["all"]
        quiet_with_rows = observation.render(
            extended, frame, seed=LABELLER_SEED, params=QUIET
        )["all"]
        record["frames"][frame] = {
            "shape": list(as_made.shape),
            "vessel_pixels": int(as_made.sum()),
            "pixels_that_differ_with_another_labeller_seed": int((as_made != other_seed).sum()),
            "pixels_that_differ_with_channels_in_layer_0": int((as_made != with_rows).sum()),
            "vessel_pixels_with_random_rules_off": int(quiet_as_made.sum()),
            "pixels_that_differ_with_channels_in_layer_0_random_rules_off": int(
                (quiet_as_made != quiet_with_rows).sum()
            ),
        }
        print(frame, record["frames"][frame], flush=True)
    with open(c.CACHE / "experiment_render_order.json", "w") as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()
