"""Three findings of the readers made again by plain arithmetic: places on faces under
the README's index line, the sample lines inside a lumen along the beam, and the centre
line where an axis passes through an edge of a voxel. No instrument and no eye."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import floor, pi
from pathlib import Path

import numpy as np

FIRST_CELL, CELLS = -4, 64


def faces_of_depth() -> dict[str, object]:
    """The second line of R1.4 on every face between two depth cells of the standard axis."""
    origin, step = (FIRST_CELL + 0.5) * 0.005, 0.005
    wrong = []
    for face in range(FIRST_CELL + 1, FIRST_CELL + CELLS):
        depth_mm = face * 5 / 1000.0
        by_line = int(np.floor((depth_mm - origin) / step + 0.5))
        by_rule = int(np.floor(depth_mm * 1000.0 / 5.0)) - FIRST_CELL
        if by_line != by_rule:
            wrong.append({"depth_mm": depth_mm, "by_line": by_line, "by_rule": by_rule})
    return {"faces": CELLS - 1, "put_into_the_cell_above": len(wrong), "which": wrong}


def faces_of_columns(a_scans: int, field_mm: float, centre: float) -> int:
    """Column faces of a right eye that the line gives to the column before."""
    pitch = field_mm / a_scans
    origin = centre - field_mm / 2.0 + 0.5 * pitch
    wrong = 0
    for face in range(1, a_scans):
        x = centre - field_mm / 2.0 + face * pitch
        wrong += int(np.floor((x - origin) / pitch + 0.5)) != face
    return wrong


def lines_inside(diameter_um: float, apart_um: float, grid: int = 400) -> dict[str, object]:
    """The sample lines inside a lumen along the beam, over every place of its axis
    between the lines: least and greatest count, and what they are of the true area."""
    radius = diameter_um / 2.0
    reach = int(np.ceil(radius / apart_um)) + 1
    at = (np.arange(-reach, reach + 1) + 0.5) * apart_um
    lx, ly = np.meshgrid(at, at)
    offsets = (np.arange(grid) + 0.5) / grid * apart_um
    counts = np.empty((grid, grid), dtype=np.int64)
    for n, cx in enumerate(offsets):
        dx = lx[None] - cx
        dy = ly[None] - offsets[:, None, None]
        counts[n] = (dx * dx + dy * dy <= radius * radius).sum(axis=(1, 2))
    least, most = int(counts.min()), int(counts.max())
    unit = apart_um * apart_um / (pi * radius * radius)
    return {
        "diameter_um": diameter_um,
        "lines_apart_um": apart_um,
        "least_lines": least,
        "most_lines": most,
        "least_of_the_area": round(least * unit, 3),
        "most_of_the_area": round(most * unit, 3),
        "share_of_places_with_no_line": round(float((counts == 0).mean()), 4),
    }


def centre_line(a_um: tuple[float, float], b_um: tuple[float, float], fine: float) -> dict:
    """The fine pixels that the scratch arithmetic marks for one level axis, against the
    pixels that the exact line between the same two ends passes with a length above 0."""
    a = np.array(a_um) / fine
    b = np.array(b_um) / fine
    crossing = [0.0, 1.0]
    for axis in range(2):
        low, high = min(a[axis], b[axis]), max(a[axis], b[axis])
        first = int(np.floor(low)) + 1
        for face in range(first, int(np.ceil(high))):
            crossing.append(float((face - a[axis]) / (b[axis] - a[axis])))
    t = np.sort(np.array(crossing))
    same = t[1:] > t[:-1]
    middle = 0.5 * (t[:-1][same] + t[1:][same])
    marked = {tuple(int(v) for v in np.floor(a + m * (b - a))) for m in middle}
    exact_a = [Fraction(v) / Fraction(fine) for v in a_um]
    exact_b = [Fraction(v) / Fraction(fine) for v in b_um]
    exact = {Fraction(0), Fraction(1)}
    for axis in range(2):
        low, high = min(exact_a[axis], exact_b[axis]), max(exact_a[axis], exact_b[axis])
        for face in range(floor(low) + 1, floor(high) + 1):
            if low < face < high:
                exact.add((face - exact_a[axis]) / (exact_b[axis] - exact_a[axis]))
    ordered = sorted(exact)
    passed = set()
    for before, after in zip(ordered[:-1], ordered[1:]):
        mid = (before + after) / 2
        passed.add(tuple(floor(exact_a[k] + mid * (exact_b[k] - exact_a[k])) for k in range(2)))
    return {
        "from_um": a_um,
        "to_um": b_um,
        "marked": len(marked),
        "passed": len(passed),
        "marked_and_not_passed": len(marked - passed),
        "passed_and_not_marked": len(passed - marked),
    }


def main() -> None:
    out: dict[str, object] = {"faces_of_depth": faces_of_depth()}
    out["column_faces_given_to_the_column_before"] = {
        f"{a} A-scans over {f} mm, centre {c}": faces_of_columns(a, f, c)
        for a, f, c in ((300, 3.0, 0.0), (304, 3.0, 0.0), (320, 3.0, 0.0), (400, 6.0, 0.0),
                        (500, 6.0, 0.0), (300, 3.0, 0.3))
    }
    patterns = {
        "10 um, 4 lines": 10.0 / 4, "3000/304 um, 4 lines": 3000 / 304 / 4,
        "9.375 um, 4 lines": 9.375 / 4, "12 um, 8 lines": 12.0 / 8,
        "15 um, 8 lines": 15.0 / 8, "18.75 um, 8 lines": 18.75 / 8,
        "18.75 um, 4 lines": 18.75 / 4,
    }
    out["lines_inside_a_lumen_along_the_beam"] = {
        name: [lines_inside(d, apart) for d in (4.0, 6.0, 8.0, 12.0, 40.0)]
        for name, apart in patterns.items()
    }
    out["centre_line_through_edges"] = [
        centre_line((-1.0, -3.0), (15.0, 45.0), 2.5),
        centre_line((-1.0, -5.0), (15.0, 75.0), 2.5),
        centre_line((-1.0, -7.0), (11.0, 77.0), 2.5),
        centre_line((-2.0, -3.0), (30.0, 45.0), 2.5),
        centre_line((-1.3, -3.1), (15.2, 44.9), 2.5),
    ]
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out["faces_of_depth"]))
    print(json.dumps(out["column_faces_given_to_the_column_before"]))
    for name, rows in out["lines_inside_a_lumen_along_the_beam"].items():
        print(name, [(r["diameter_um"], r["least_lines"], r["most_lines"], r["least_of_the_area"], r["most_of_the_area"], r["share_of_places_with_no_line"]) for r in rows])
    for row in out["centre_line_through_edges"]:
        print(row)


if __name__ == "__main__":
    main()
