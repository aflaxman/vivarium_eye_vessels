"""Planted cases of the draft's tests, computed from the words of R3.3, R3.4, R3.5 and R1.4
alone (no code of the scratch form is read here). Numbers go to planted_own.json."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

Piece = tuple[tuple[float, float, float], tuple[float, float, float], float]


def chord(piece: Piece, qx: np.ndarray, qy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """R3.3 as written: top and bottom of the lumen of one piece on sample lines, um."""
    (ax, ay, az), (bx, by, bz), r = piece
    dx, dy, dz = bx - ax, by - ay, bz - az
    long = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = (dx / long, dy / long, dz / long) if long > 0 else (0.0, 0.0, 0.0)
    lo = np.full(qx.shape, np.inf)
    hi = np.full(qx.shape, -np.inf)
    wx, wy = qx - ax, qy - ay
    ww = wx * wx + wy * wy
    for (cx, cy, cz) in ((ax, ay, az), (bx, by, bz)):
        vx, vy = qx - cx, qy - cy
        s = r * r - (vx * vx + vy * vy)
        inside = s >= 0
        half = np.sqrt(np.where(inside, s, 0.0))
        lo = np.where(inside, np.minimum(lo, cz - half), lo)
        hi = np.where(inside, np.maximum(hi, cz + half), hi)
    f = ux * ux + uy * uy
    if f > 1e-12 and long > 0:
        c = wx * ux + wy * uy
        d = f * r * r - (f * ww - c * c)
        inside = d >= 0
        root = np.sqrt(np.where(inside, d, 0.0))
        enter, leave = (c * uz - root) / f, (c * uz + root) / f
        if abs(uz) > 1e-12:
            first, second = (0.0 - c) / uz, (long - c) / uz
            enter = np.maximum(enter, np.minimum(first, second))
            leave = np.minimum(leave, np.maximum(first, second))
        else:
            inside &= (c >= 0) & (c <= long)
        inside &= leave > enter
        lo = np.where(inside, np.minimum(lo, az + enter), lo)
        hi = np.where(inside, np.maximum(hi, az + leave), hi)
    return lo, hi


def lines_of(a_scans: int, pitch: float, lines: int) -> tuple[np.ndarray, np.ndarray]:
    centres = (np.arange(a_scans * lines) + 0.5) * (pitch / lines)
    qx, qy = np.meshgrid(centres, centres)  # [row, column]
    return qx, qy


def units(
    pieces: list[Piece], a_scans: int, pitch: float, lines: int, cells: int, top_um: float = 0.0
) -> dict[str, np.ndarray]:
    """R3.4 and R3.5 as written: whole units per voxel, the widest piece, who has lumen."""
    steps = 256 if lines == 4 else 64 if lines == 8 else None
    scale = steps if steps is not None else 256
    qx, qy = lines_of(a_scans, pitch, lines)
    side = a_scans * lines
    cell_steps = int(round(5.0 * scale))
    top = int(round(top_um * scale))
    lumen = np.zeros((cells, side, side), dtype=np.int64)
    widest = np.full((cells, side, side), -1, dtype=np.int64)
    has = np.zeros((len(pieces), cells, side, side), dtype=bool)
    spans = []
    for piece in pieces:
        lo, hi = chord(piece, qx, qy)
        some = hi > lo
        lo_s = np.where(some, np.floor(np.where(some, lo, 0.0) * scale + 0.5), 0).astype(np.int64)
        hi_s = np.where(some, np.floor(np.where(some, hi, 0.0) * scale + 0.5), 0).astype(np.int64)
        spans.append((lo_s, hi_s, some & (hi_s > lo_s)))
    order = sorted(range(len(pieces)), key=lambda n: (-pieces[n][2], n))
    for c in range(cells):
        first, last = top + c * cell_steps, top + (c + 1) * cell_steps
        covered: list[tuple[np.ndarray, np.ndarray]] = []
        for n, (lo_s, hi_s, some) in enumerate(spans):
            a = np.clip(lo_s, first, last)
            b = np.clip(hi_s, first, last)
            inside = some & (b > a)
            has[n, c] = inside
            covered.append((np.where(inside, a, 0), np.where(inside, b, 0)))
        # the union on each line, by sweeping the at most len(pieces) intervals
        total = np.zeros((side, side), dtype=np.int64)
        if len(pieces) == 1:
            total = covered[0][1] - covered[0][0]
        elif len(pieces) == 2:
            (a1, b1), (a2, b2) = covered
            both = np.clip(np.minimum(b1, b2) - np.maximum(a1, a2), 0, None)
            both = np.where(has[0, c] & has[1, c], both, 0)
            total = (b1 - a1) + (b2 - a2) - both
        else:
            raise ValueError("one or two pieces here")
        lumen[c] = total
        for n in reversed(order):
            widest[c] = np.where(has[n, c], n, widest[c])
    block = (cells, a_scans, lines, a_scans, lines)
    per_voxel = lumen.reshape(block).sum(axis=(2, 4))
    piece_voxel = np.full((cells, a_scans, a_scans), -1, dtype=np.int64)
    for n in reversed(order):
        any_line = has[n].reshape(block).any(axis=(2, 4))
        piece_voxel = np.where(any_line, n, piece_voxel)
    return {"lines": lumen, "voxels": per_voxel, "piece": piece_voxel, "has": has}


def capsule_um3(length: float, r: float) -> float:
    return math.pi * r * r * length + 4.0 / 3.0 * math.pi * r**3


def main() -> None:
    out: dict[str, object] = {}
    rng = np.random.default_rng(1)
    per_unit = (10.0 / 4) ** 2 / 256.0

    # 1. a tube along the beam: nodes at 20 and 60 um, radius 5 um (the draft names no tube)
    cases = {}
    for name, (x, y) in {"on a line": (36.25, 41.25), "between lines": (35.0, 40.0)}.items():
        made = units([((x, y, 20.0), (x, y, 60.0), 5.0)], 8, 10.0, 4, 16)
        cells = np.flatnonzero(made["voxels"].sum(axis=(1, 2)) > 0)
        cases[name] = {
            "cells_with_lumen": [int(cells[0]), int(cells[-1])],
            "none_empty_between": bool(len(cells) == cells[-1] - cells[0] + 1),
            "volume_over_true": float(made["voxels"].sum() * per_unit / capsule_um3(40.0, 5.0)),
            "sum_voxels_equals_sum_lines": bool(made["voxels"].sum() == made["lines"].sum()),
        }
    out["along_the_beam_20_to_60_um_radius_5"] = cases

    # R3.9, along the beam and level along the rows: 60 um long, at random places
    table = {}
    for diameter in (6.0, 12.0, 40.0):
        r = diameter / 2
        along, level = [], []
        for _ in range(2000):
            x, y = rng.uniform(60.0, 70.0, 2)
            made = units([((x, y, 30.0), (x, y, 90.0), r)], 13, 10.0, 4, 30)
            along.append(float(made["voxels"].sum() * per_unit / capsule_um3(60.0, r)))
        for _ in range(2000):
            x, y = rng.uniform(40.0, 50.0), rng.uniform(60.0, 70.0)
            z = rng.uniform(60.0, 65.0)
            made = units([((x, y, z), (x + 60.0, y, z), r)], 15, 10.0, 4, 30)
            level.append(float(made["voxels"].sum() * per_unit / capsule_um3(60.0, r)))
        table[f"{diameter:g} um"] = {
            "along_the_beam_least_greatest_2000_places": [min(along), max(along)],
            "along_the_beam_share_of_places_off_by_more_than_0.10": float(
                np.mean(np.abs(np.array(along) - 1) > 0.10)
            ),
            "along_the_beam_ranges_of_ten_draws_of_24": [
                [min(along[n : n + 24]), max(along[n : n + 24])] for n in range(0, 240, 24)
            ],
            "level_along_rows_least_greatest_2000_places": [min(level), max(level)],
        }
    out["R3_9_pitch_10um_4x4"] = table

    # 2. a tube at 45 degrees against "is this point within the radius?" every 0.01 um
    piece = ((22.3, 36.1, 20.0), (52.3, 36.1, 50.0), 4.0)
    qx, qy = lines_of(8, 10.0, 4)
    lo, hi = chord(piece, qx, qy)
    z = np.arange(0.0, 80.0, 0.01)
    (ax, ay, az), (bx, by, bz), r = piece
    worst = 0.0
    hit = 0
    for row, column in zip(*np.nonzero(hi > lo)):
        px, py = qx[row, column], qy[row, column]
        t = ((px - ax) * (bx - ax) + (py - ay) * (by - ay) + (z - az) * (bz - az)) / (
            (bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2
        )
        t = np.clip(t, 0.0, 1.0)
        d2 = (px - ax - t * (bx - ax)) ** 2 + (py - ay - t * (by - ay)) ** 2 + (
            z - az - t * (bz - az)
        ) ** 2
        inside = np.flatnonzero(d2 <= r * r)
        if len(inside):
            hit += 1
            worst = max(worst, abs(z[inside[0]] - lo[row, column]), abs(z[inside[-1]] - hi[row, column]))
    made = units([piece], 8, 10.0, 4, 16)
    cells = np.flatnonzero(made["voxels"].sum(axis=(1, 2)) > 0)
    level = units([((22.3, 36.1, 35.0), (52.3, 36.1, 35.0), 4.0)], 8, 10.0, 4, 16)
    level_cells = np.flatnonzero(level["voxels"].sum(axis=(1, 2)) > 0)
    out["at_45_degrees"] = {
        "lines_with_a_chord": int((hi > lo).sum()),
        "lines_checked_point_by_point": hit,
        "worst_end_against_points_every_0.01_um": float(worst),
        "cells_with_lumen": [int(cells[0]), int(cells[-1])],
        "cells_of_the_level_tube_at_its_mean_depth": [int(level_cells[0]), int(level_cells[-1])],
        "volume_over_true": float(
            made["voxels"].sum() * per_unit / capsule_um3(math.sqrt(1800.0), 4.0)
        ),
    }

    # 3. two tubes that cross, lumens through each other and apart
    crossing = {}
    for name, depth in {"through each other": 34.0, "apart": 45.0}.items():
        wide = ((10.0, 41.3, 30.0), (70.0, 41.3, 30.0), 6.0)
        thin = ((38.7, 10.0, depth), (38.7, 70.0, depth), 3.0)
        both = units([wide, thin], 8, 10.0, 4, 16)
        one = units([wide], 8, 10.0, 4, 16)
        two = units([thin], 8, 10.0, 4, 16)
        in_both_lines = (
            one["lines"] + two["lines"] - both["lines"]
        )  # what inclusion and exclusion leaves
        shared = both["has"][0].reshape(16, 8, 4, 8, 4).any(axis=(2, 4)) & both["has"][1].reshape(
            16, 8, 4, 8, 4
        ).any(axis=(2, 4))
        crossing[name] = {
            "units_both": int(both["voxels"].sum()),
            "units_wide": int(one["voxels"].sum()),
            "units_thin": int(two["voxels"].sum()),
            "units_in_both": int(in_both_lines.sum()),
            "units_in_both_never_negative": bool((in_both_lines >= 0).all()),
            "voxels_with_both": int(shared.sum()),
            "the_wider_has_every_shared_voxel": bool((both["piece"][shared] == 0).all()),
            "voxels_of_the_thin_piece_alone": int(((both["piece"] == 1)).sum()),
        }
    out["two_that_cross"] = crossing

    # 4. the shoulder where the radius changes: (2 pi / 3) (R1^2 - R2^2)^1.5
    r1, r2 = 6.0, 3.0
    lines = 40
    qx, qy = lines_of(8, 10.0, lines)
    lo1, hi1 = chord(((10.0, 40.0, 30.0), (40.0, 40.0, 30.0), r1), qx, qy)
    lo2, hi2 = chord(((40.0, 40.0, 30.0), (70.0, 40.0, 30.0), r2), qx, qy)
    beyond = qx > 40.0
    h1 = np.where((hi1 > lo1) & beyond, hi1 - lo1, 0.0)
    h2 = np.where((hi2 > lo2) & beyond, hi2 - lo2, 0.0)
    union = np.maximum(h1, h2)  # concentric about one axis: the union is the longer chord
    area = (10.0 / lines) ** 2
    out["shoulder"] = {
        "by_fine_lines_um3": float((union - h2).sum() * area),
        "by_the_form_of_R3_1_um3": 2.0 * math.pi / 3.0 * (r1 * r1 - r2 * r2) ** 1.5,
    }

    # 5. the two lines of R1.4 against the half-open box, places on faces
    a_scans, pitch_mm = 8, 0.01
    cx, cy = 0.3, -0.2
    half = a_scans * pitch_mm / 2
    faces = {}
    for eye, (ox, sx) in {
        "right": (cx - half + pitch_mm / 2, pitch_mm),
        "left": (cx + half - pitch_mm / 2, -pitch_mm),
    }.items():
        origin = np.array([-0.0175, cy + half - pitch_mm / 2, ox])
        step = np.array([0.005, -pitch_mm, sx])
        depth_wrong = 0
        for cell in range(-4, 60):
            d_mm = cell * 5 / 1000.0
            k = math.floor((d_mm - origin[0]) / step[0] + 0.5)
            depth_wrong += k != cell + 4
        # a place on the face between two columns and between two rows, in um arithmetic
        x_face = cx - half + 3 * pitch_mm  # between columns 2 and 3 of a right eye
        y_face = cy + half - 3 * pitch_mm  # between rows 2 and 3
        j = math.floor((x_face - origin[2]) / step[2] + 0.5)
        i = math.floor((y_face - origin[1]) / step[1] + 0.5)
        faces[eye] = {
            "depths_on_a_cell_border_put_in_the_cell_above_of_64": int(depth_wrong),
            "column_given_to_x_on_the_face_between_right_eye_columns_2_and_3": int(j),
            "row_given_to_y_on_the_face_between_rows_2_and_3": int(i),
        }
    out["faces_by_the_lines_of_R1_4"] = faces

    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
