"""The first finding of the build reader, made again with other seeds, and its mend.

`shown` by the draft's R5.1 against `shown` with the blinks of each volume taken out.
The little eye of the instrument's test helpers; presets without a notice only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, sys.argv[1])

import octa_helpers as helpers  # noqa: E402

from vivarium_eye_vessels.octa import acquire  # noqa: E402
from vivarium_eye_vessels.octa.presets import PRESETS, preset  # noqa: E402
from vivarium_eye_vessels.octa.randomise import Acquisition  # noqa: E402
from vivarium_eye_vessels.octa.scene import build_scene  # noqa: E402


def read_of_volume(scene: object, shot: acquire.Shot, number: int) -> np.ndarray:
    """Where the A-scans of one volume read flow: signal above 0 and looks seen above 0."""
    volume = shot.record["volumes"][number]
    read = acquire.cells_at_a_scans(
        scene, shot.record["beam_um"], number, np.asarray(volume["shift_px"])
    )
    above = np.zeros(read.signal.shape[1:])
    one = np.zeros(read.signal.shape, dtype=bool)
    for k in range(len(read.cells)):
        seen = acquire.looks_seen(read.lumen[k], read.looks[k], above, scene.preset.looks_max)
        one[k] = (read.signal[k] > 0) & (seen > 0)
        above = above + read.lumen[k].astype(np.float64) * read.looks[k]
    return one


def blink_of_volume(shot: acquire.Shot, number: int, shape: tuple[int, int]) -> np.ndarray:
    """The A-scans whose B-scan a blink took in one volume, from the bands of the record."""
    lines = np.zeros(shape[0], dtype=bool)
    for band in shot.record["volumes"][number]["blinks"]:
        first = int(band["first"]) if "first" in band else int(band["line"])
        lines[first : first + int(band["lines"])] = True
    along_rows = np.broadcast_to(lines[:, None], shape)
    return along_rows if number == 0 else along_rows.T


def main() -> None:
    out: dict[str, object] = {
        "volumes_by_preset": {name: int(PRESETS[name].volumes) for name in sorted(PRESETS)},
        "scans": [],
    }
    for name in ("plex_3mm", sys.argv[3]):
        device = preset(name, **helpers.PATTERN)
        scene = build_scene(*helpers.little_eye(), helpers.FLAT, device)
        for seed in range(3001, 3005):
            shot = acquire.acquire(
                scene, seed, Acquisition(background=0.0, tails=0.0, motion=0.0, blinks=1)
            )
            taken = np.asarray(shot.record["blink"], dtype=bool)
            volumes = len(shot.record["volumes"])
            as_drafted = None
            mended = None
            keys = sorted(shot.record["volumes"][0]["blinks"][0])
            for number in range(volumes):
                one = read_of_volume(scene, shot, number)
                gone = blink_of_volume(shot, number, taken.shape)
                as_drafted = one if as_drafted is None else as_drafted | one
                kept = one & ~gone[None]
                mended = kept if mended is None else mended | kept
            first_volume = blink_of_volume(shot, 0, taken.shape)
            linear = {key: np.asarray(picture) for key, picture in shot.linear.items()}
            rows = np.flatnonzero(first_volume.all(axis=1))
            middle = int(rows[len(rows) // 2])
            out["scans"].append(
                {
                    "preset": name,
                    "volumes": volumes,
                    "seed": seed,
                    "keys_of_a_blink_in_the_record": keys,
                    "the_label_blink_is_the_band_of_volume_0": bool(
                        np.array_equal(taken, first_volume)
                    ),
                    "a_scans_in_the_band": int(first_volume.sum()),
                    "shown_as_drafted_in_the_band": int(as_drafted[:, first_volume].sum()),
                    "shown_mended_in_the_band": int(mended[:, first_volume].sum()),
                    "shown_as_drafted_elsewhere": int(as_drafted[:, ~first_volume].sum()),
                    "shown_mended_elsewhere": int(mended[:, ~first_volume].sum()),
                    "largest_picture_before_display_on_the_middle_b_scan": float(
                        max(picture[middle].max() for picture in linear.values())
                    ),
                }
            )
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
