"""What `shown`, as R5.1 of the draft defines it, says in a band of B-scans that a blink
took. The little eye of the instrument's own test helpers (a planted field of 1 mm, no eye
of the model), preset plex_3mm on a pattern of 100 A-scans of 10 um, one volume."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, sys.argv[1])  # the tests of the instrument's branch, for octa_helpers

import octa_helpers as helpers  # noqa: E402

from vivarium_eye_vessels.octa import acquire  # noqa: E402
from vivarium_eye_vessels.octa.presets import preset  # noqa: E402
from vivarium_eye_vessels.octa.randomise import Acquisition  # noqa: E402
from vivarium_eye_vessels.octa.scene import build_scene  # noqa: E402


def shown(scene: object, shot: acquire.Shot) -> np.ndarray:
    """R5.1: signal without noise above 0 and looks seen above 0, in at least one volume."""
    made = None
    for number, volume in enumerate(shot.record["volumes"]):
        read = acquire.cells_at_a_scans(
            scene, shot.record["beam_um"], number, np.asarray(volume["shift_px"])
        )
        above = np.zeros(read.signal.shape[1:])
        one = np.zeros(read.signal.shape, dtype=bool)
        for k in range(len(read.cells)):
            seen = acquire.looks_seen(
                read.lumen[k], read.looks[k], above, scene.preset.looks_max
            )
            one[k] = (read.signal[k] > 0) & (seen > 0)
            above = above + read.lumen[k].astype(np.float64) * read.looks[k]
        made = one if made is None else made | one
    return made


def main() -> None:
    device = preset("plex_3mm", **helpers.PATTERN)
    scene = build_scene(*helpers.little_eye(), helpers.FLAT, device)
    out = {"preset": "plex_3mm on 100 A-scans of 10 um", "volumes": device.volumes, "scans": []}
    for seed in range(2026, 2032):
        shot = acquire.acquire(
            scene, seed, Acquisition(background=0.0, tails=0.0, motion=0.0, blinks=1)
        )
        blink = np.asarray(shot.record["blink"], dtype=bool)
        mask = shown(scene, shot)
        clean = {name: np.asarray(picture) for name, picture in shot.clean.items()}
        linear = {name: np.asarray(picture) for name, picture in shot.linear.items()}
        rows = np.flatnonzero(blink.all(axis=1))
        if not len(rows):
            rows = np.flatnonzero(blink.all(axis=0))
            blink, mask = blink.T, mask.transpose(0, 2, 1)
            linear = {name: picture.T for name, picture in linear.items()}
            clean = {name: picture.T for name, picture in clean.items()}
        middle = int(rows[len(rows) // 2])
        out["scans"].append(
            {
                "seed": seed,
                "a_scans_that_a_blink_took": int(blink.sum()),
                "voxels_shown_by_R5_1_in_the_band_of_the_blink": int(mask[:, blink].sum()),
                "voxels_shown_by_R5_1_elsewhere": int(mask[:, ~blink].sum()),
                "largest_value_of_the_picture_before_display_in_the_band": {
                    name: float(picture[blink].max()) for name, picture in linear.items()
                },
                "largest_value_of_the_picture_before_display_elsewhere": {
                    name: float(picture[~blink].max()) for name, picture in linear.items()
                },
                "b_scans_of_the_band": [int(rows[0]), int(rows[-1])],
                "largest_value_of_the_picture_before_display_on_the_middle_b_scan": {
                    name: float(picture[middle].max()) for name, picture in linear.items()
                },
                "voxels_shown_by_R5_1_on_the_middle_b_scan": int(mask[:, middle].sum()),
                "largest_clean_of_the_shot_in_the_band": {
                    name: float(picture[blink].max()) for name, picture in clean.items()
                },
            }
        )
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
