"""Drawing in bands that are dropped: the working memory and the time of the chords and
their union, band by band, on the stand-in for a 6 mm field. Nothing is laid on a grid.

Usage: probe_bands.py TUBES_NPZ A_SCANS PITCH_UM FINE BAND_ROWS OUT_JSON
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

import numpy as np

sys.path.insert(0, sys.argv[0].rsplit("/", 1)[0])
import probe_rule as pr  # noqa: E402

tb = pr.tb


def bands(tubes_npz: str, scans: int, pitch: float, fine: int, band: int) -> dict[str, Any]:
    held = np.load(tubes_npz)
    side_um = float(held["side_um"])
    plane = tb.Plane(scans, pitch, tb.A_SCANS_BEYOND, fine)
    low = plane.margin * plane.fine_um
    copies = int(round(scans * pitch / side_um))
    moves = [np.array([low + i * side_um, low + j * side_um, 0.0]) for i in range(copies) for j in range(copies)]
    tubes = tb.Tubes(
        np.concatenate([held["a_um"] + move for move in moves]),
        np.concatenate([held["b_um"] + move for move in moves]),
        np.concatenate([held["radius_um"]] * len(moves)),
        np.concatenate([held["kind"]] * len(moves)),
        np.concatenate([held["bed"]] * len(moves)),
        np.arange(len(held["radius_um"]) * len(moves)),
    )
    pr.UNIT = 256.0 * 16 / (fine * fine)
    pr.ROUND["on"] = True
    count = len(tubes.radius_um)
    use = np.arange(count)
    rank_of = tb.ranks(tubes)
    bit_by_rank = tb.class_bits(tubes.kind, tubes.bed)[np.argsort(rank_of)]
    columns = plane.side * plane.side
    found: dict[str, Any] = {
        "tubes": tubes_npz.rsplit("/", 1)[-1],
        "pieces": count,
        "a_scans": scans,
        "pitch_um": pitch,
        "lines_to_an_a_scan_side": fine,
        "step_um": 1.0 / pr.UNIT,
        "fine_rows_in_a_band": band,
        "bands": 0,
        "peak_mb_before": pr.peak_mb(),
    }
    units = fine_voxels = chords = 0
    most = 0
    start = time.time()
    for row in range(0, plane.side, band):
        piece, pixel, lo, hi = tb.chords(tubes, use, plane, (row, min(row + band, plane.side)))
        if not len(piece):
            continue
        key, height, _, _, _, _ = tb._lumen_voxels(
            piece, pixel, lo, hi, rank_of, bit_by_rank, columns
        )
        steps = np.rint(height * pr.UNIT).astype(np.int64)
        assert np.array_equal(steps / pr.UNIT, height)
        units += int(steps.sum())
        fine_voxels += len(key)
        chords += len(piece)
        most = max(most, len(key))
        found["bands"] += 1
    found["seconds"] = round(time.time() - start, 1)
    found["peak_mb_of_the_process"] = pr.peak_mb()
    found["chords"] = chords
    found["fine_voxels_with_lumen"] = fine_voxels
    found["most_fine_voxels_in_a_band"] = most
    found["steps_of_lumen_on_all_lines"] = units
    found["lumen_mm3"] = units / pr.UNIT * plane.fine_um**2 * 1e-9
    return found


if __name__ == "__main__":
    result = bands(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]))
    result["script"] = "design_rule/probe_bands.py"
    result["made_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    json.dump(result, open(sys.argv[6], "w"), indent=1)
    print(json.dumps(result, indent=1))
