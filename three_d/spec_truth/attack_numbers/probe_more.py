"""Two more probes of the draft specification of the truth volume. Simulated things only.

Usage: probe_more.py alone TUBES_NPZ A_SCANS PITCH_UM OUT_JSON
       probe_more.py corner OUT_JSON

alone   the stand-in for a 6 mm field (copies of a 3 mm field): every kind and bed drawn by
        itself in bands, as the row of a scene needs it; seconds
corner  the centre line of the scratch module on planted lines that pass exactly through
        edges of the fine voxels, against the same rule in exact fractions
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction
from math import floor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_numbers as pn  # noqa: E402

tb, pr = pn.tb, pn.pr


def alone(tubes_npz: str, scans: int, pitch: float) -> dict[str, Any]:
    held = np.load(tubes_npz)
    side_um = float(held["side_um"])
    fine = 4 if pitch <= 10.0 else 8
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
    groups = {f"kind{k}": tubes.kind == k for k in (1, 2, 3)}
    groups.update({f"bed{b}": tubes.bed == b for b in range(5)})
    groups["arteries_and_veins"] = tubes.kind < 3
    found: dict[str, Any] = {
        "tubes": tubes_npz.rsplit("/", 1)[-1],
        "pieces": int(len(tubes.radius_um)),
        "a_scans": scans,
        "pitch_um": pitch,
        "lines_to_an_a_scan_side": fine,
        "groups": {},
    }
    start_all = time.time()
    for name, chosen in groups.items():
        start = time.time()
        got = pn.in_bands(tubes, plane, pn.FIRST_CELL, pn.CELLS, chosen=chosen, labels=False)
        found["groups"][name] = {
            "pieces": int(chosen.sum()),
            "units": int(got["units"].sum()),
            "seconds": round(time.time() - start, 1),
        }
    found["seconds_nine_draws"] = round(time.time() - start_all, 1)
    found["peak_mb_of_the_process"] = pn.peak_mb()
    return found


def corner() -> dict[str, Any]:
    plane = tb.Plane(40, 10.0, 2, 4)
    scale = [Fraction(2.5)] * 3
    found: dict[str, Any] = {"fine_um": plane.fine_um, "layer_um": tb.LAYER_UM, "lines": []}
    for slope in (2.0, 3.0, 5.0, 7.0, 1.5, 0.75):
        a = np.array([[0.25, 0.25 * slope, 1.25]])
        b = np.array([[30.25, 30.25 * slope, 1.25]])
        tubes = tb.Tubes(a, b, np.array([3.0]), np.array([3], np.int8), np.array([1], np.int8), np.array([0]))
        key, _ = tb._line_voxels(tubes, np.arange(1), plane, tb.ranks(tubes))
        columns = plane.side * plane.side
        row, column = np.divmod(key % columns, plane.side)
        layer = key // columns - tb._BASE
        marked = set(zip(column.tolist(), row.tolist(), layer.tolist()))
        first = [Fraction(float(v)) for v in a[0]]
        last = [Fraction(float(v)) for v in b[0]]
        cuts = {Fraction(0), Fraction(1)}
        for axis in range(3):
            low, high = sorted((first[axis] / scale[axis], last[axis] / scale[axis]))
            face = floor(low) + 1
            while face < high:
                cuts.add((face * scale[axis] - first[axis]) / (last[axis] - first[axis]))
                face += 1
        ordered = sorted(cuts)
        exact = set()
        for one, two in zip(ordered[:-1], ordered[1:]):
            middle = (one + two) / 2
            place = [first[n] + middle * (last[n] - first[n]) for n in range(3)]
            exact.add(tuple(floor(place[n] / scale[n]) for n in range(3)))
        found["lines"].append(
            {
                "from_um": a[0].tolist(),
                "to_um": b[0].tolist(),
                "voxels_marked": len(marked),
                "voxels_by_exact_fractions": len(exact),
                "marked_and_not_passed": sorted(marked - exact),
                "passed_and_not_marked": sorted(exact - marked),
            }
        )
    return found


if __name__ == "__main__":
    if sys.argv[1] == "alone":
        result, out = alone(sys.argv[2], int(sys.argv[3]), float(sys.argv[4])), sys.argv[5]
    else:
        result, out = corner(), sys.argv[2]
    result["script"] = f"attack_numbers/probe_more.py {sys.argv[1]}"
    result["made_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
