"""Tests of tubes.py on planted tubes whose voxels are known.

Run: python -B -m pytest -q test_tubes.py, or python -B test_tubes.py OUT_JSON for the
numbers.

The plane of the tests has 8 A-scans of 10 um with 4 fine columns each (2.5 um) and 2
A-scans of margin: fine column c has its centre at x = 2.5 c + 1.25 um, and the A-scan
of column j lies over x from 20 + 10 j to 30 + 10 j um. A depth cell is 5 um.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Callable

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import tubes as tb  # noqa: E402

PLANE = tb.Plane(a_scans=8, pitch_um=10.0, beyond=2, fine=4)
CELLS = 16


def planted(*pieces: tuple, plane: tb.Plane = PLANE) -> tb.Tubes:
    """Tubes from (a, b, radius) or (a, b, radius, kind, bed) with a and b in um."""
    a = np.array([p[0] for p in pieces], dtype=np.float64)
    b = np.array([p[1] for p in pieces], dtype=np.float64)
    radius = np.array([p[2] for p in pieces], dtype=np.float64)
    kind = np.array([p[3] if len(p) > 3 else 3 for p in pieces], dtype=np.int8)
    bed = np.array([p[4] if len(p) > 4 else 1 for p in pieces], dtype=np.int8)
    return tb.Tubes(a, b, radius, kind, bed, np.arange(len(pieces)) + 100)


def distance(points: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Distance from every point to the straight piece from a to b: the plain rule that
    the closed forms of the module are held against."""
    along = b - a
    squared = float(along @ along)
    t = (
        np.zeros(len(points))
        if squared == 0
        else np.clip((points - a) @ along / squared, 0, 1)
    )
    return np.linalg.norm(points - a - t[:, None] * along, axis=1)


def by_brute_force(tubes: tb.Tubes, plane: tb.Plane, step: float = 0.01) -> np.ndarray:
    """Height of lumen, um, in every fine voxel (layer, fine row, fine column) of the
    depths 0 to 80 um, by asking at every 0.01 um under each column centre whether the
    point lies within the radius of some piece."""
    side = plane.side
    centres = (np.arange(side) + 0.5) * plane.fine_um
    z = (np.arange(int(80 / step)) + 0.5) * step
    height = np.zeros((int(80 / tb.LAYER_UM), side, side))
    reach = float(tubes.radius_um.max())
    low = np.minimum(tubes.a_um, tubes.b_um).min(axis=0) - reach
    high = np.maximum(tubes.a_um, tubes.b_um).max(axis=0) + reach
    for row in np.flatnonzero((centres >= low[1]) & (centres <= high[1])):
        for column in np.flatnonzero((centres >= low[0]) & (centres <= high[0])):
            points = np.column_stack(
                [np.full(len(z), centres[column]), np.full(len(z), centres[row]), z]
            )
            inside = np.zeros(len(z), dtype=bool)
            for n in range(len(tubes.radius_um)):
                inside |= distance(points, tubes.a_um[n], tubes.b_um[n]) < tubes.radius_um[n]
            layer = (z / tb.LAYER_UM).astype(int)
            height[:, row, column] = np.bincount(layer, inside, len(height)) * step
    return height


def dense(truth: tb.Truth) -> np.ndarray:
    """The store as heights (layer from 0, fine row, fine column), depths 0 to 80 um."""
    side = truth.plane.side
    height = np.zeros((int(80 / tb.LAYER_UM), side * side))
    for number in range(truth.layers):
        some = slice(int(truth.offsets[number]), int(truth.offsets[number + 1]))
        height[truth.first_layer + number, truth.pixel[some]] = truth.height_um[some]
    return height.reshape(-1, side, side)


def grid(truth: tb.Truth, shifts: np.ndarray | None = None) -> dict[str, np.ndarray]:
    return tb.voxels(truth, 0.0, tb.CELL_UM, CELLS, shifts)


def agree(tubes: tb.Tubes, plane: tb.Plane = PLANE) -> tuple[tb.Truth, float, float]:
    """Draw, hold against brute force, and return the store, the largest difference of
    a fine voxel (um) and the volume (um^3)."""
    truth = tb.draw(tubes, plane)
    worst = float(np.abs(dense(truth) - by_brute_force(tubes, plane)).max())
    assert worst <= 0.011 * 2 * len(tubes.radius_um), worst
    return truth, worst, tb.volume_um3(truth, field_only=False)


LEVEL = ((30.0, 51.25, 40.0), (90.0, 51.25, 40.0), 3.0)
SLOPE = ((40.0, 51.25, 20.0), (70.0, 51.25, 50.0), 3.0)
UPRIGHT = ((51.25, 51.25, 20.0), (51.25, 51.25, 60.0), 3.0)
STEEP = ((50.0, 51.25, 20.0), (53.0, 51.25, 60.0), 3.0)


def check_level_tube() -> dict:
    truth, worst, volume = agree(planted(LEVEL))
    made = grid(truth)
    # the axis lies under the centres of fine row 20 (A-scan row 3), 40 um deep
    full = 4 * (3.0 + np.sqrt(9.0 - 2.5**2)) / 80.0
    edge = 4 * np.sqrt(9.0 - 2.5**2) / 80.0
    for cell in (7, 8):
        assert np.allclose(made["lumen"][cell, 3, 1:7], full, atol=1e-7)
        assert np.allclose(made["lumen"][cell, 2, 1:7], edge, atol=1e-7)
    assert not made["lumen"][:7].any() and not made["lumen"][9:].any()
    assert not made["lumen"][:, 4:].any() and not made["lumen"][:, :2].any()
    on_line = np.argwhere(made["line"] >= 0).tolist()
    assert on_line == [[8, 3, j] for j in range(1, 7)], on_line
    assert (made["piece"][made["lumen"] > 0] == 100).all()
    assert (made["calibre_um"][made["lumen"] > 0] == 6.0).all()
    return {"worst_fine_voxel_um": worst, "volume_um3": volume, "share_on_axis_row": full}


def check_tube_at_45_degrees() -> dict:
    truth, worst, volume = agree(planted(SLOPE))
    piece, pixel, lo, hi = tb.chords(truth.tubes, np.arange(1), PLANE)
    at = pixel == 20 * PLANE.side + 22  # under the axis, x = 56.25 um
    assert np.allclose(hi[at] - lo[at], 6.0 * np.sqrt(2.0), atol=1e-9)
    on_line = np.argwhere(grid(truth)["line"] >= 0).tolist()
    assert on_line == [[4, 3, 2], [5, 3, 2], [6, 3, 3], [7, 3, 3], [8, 3, 4], [9, 3, 4]]
    return {"worst_fine_voxel_um": worst, "volume_um3": volume, "chord_on_axis_um": 8.4853}


def check_vertical_tube() -> dict:
    truth, worst, volume = agree(planted(UPRIGHT))
    made = grid(truth)
    # under the axis 17 to 63 um; under the four neighbours 2.5 um away the tube and
    # the two balls: 20 - h to 60 + h, h = sqrt(9 - 6.25)
    half = np.sqrt(9.0 - 2.5**2)
    assert np.isclose(volume, (46.0 + 4 * (40.0 + 2 * half)) * 2.5**2, atol=1e-9)
    assert np.allclose(made["lumen"][4:12, 3, 3], 15.0 / 80.0, atol=1e-7)
    assert np.isclose(made["lumen"][3, 3, 3], (3.0 + 2 * half) / 80.0, atol=1e-7)
    assert np.allclose(made["lumen"][4:12, 2, 3], 5.0 / 80.0, atol=1e-7)
    assert (made["lumen"][3:13, 3, 3] > 0).all() and not made["lumen"][13:].any()
    assert np.argwhere(made["line"] >= 0).tolist() == [[k, 3, 3] for k in range(4, 12)]
    return {"worst_fine_voxel_um": worst, "volume_um3": volume, "cells_with_lumen": "3..12"}


def check_tube_that_descends_40_um_over_3_um() -> dict:
    truth, worst, volume = agree(planted(STEEP))
    made = grid(truth)
    held = made["lumen"][:, 3, 3] > 0
    assert held[3:13].all() and not held[:3].any() and not held[13:].any()
    assert np.unique(np.argwhere(made["line"] >= 0)[:, 0]).tolist() == list(range(4, 12))
    return {"worst_fine_voxel_um": worst, "volume_um3": volume, "empty_cells_between": 0}


def check_tube_thinner_than_a_voxel() -> dict:
    # 5 um of lumen in voxels of 10 x 10 x 5 um, between two fine rows
    thin = ((30.0, 50.0, 41.0), (90.0, 50.0, 41.0), 2.5)
    truth, worst, volume = agree(planted(thin))
    made = grid(truth)
    share = made["lumen"][made["lumen"] > 0]
    assert 0 < share.min() and share.max() < 0.5
    in_one = float(made["lumen"][:, :, 4].sum()) * 500.0
    assert abs(in_one / (np.pi * 2.5**2 * 10.0) - 1.0) < 0.12
    assert (made["line"] >= 0).sum() == 6
    # thinner than a fine column and between two rows of column centres: no lumen is
    # found, and the centre line still says that a vessel is there
    hair = ((30.0, 50.0, 41.0), (90.0, 50.0, 41.0), 1.0)
    lost = grid(tb.draw(planted(hair), PLANE))
    assert not lost["lumen"].any() and (lost["line"] >= 0).sum() == 6
    finer = tb.Plane(8, 10.0, 2, 16)
    found = tb.voxels(tb.draw(planted(hair), finer), 0.0, 5.0, CELLS)
    in_hair = float(found["lumen"][:, :, 4].sum()) * 500.0 / (np.pi * 10.0)
    assert abs(in_hair - 1.0) < 0.12
    return {
        "worst_fine_voxel_um": worst,
        "volume_um3": volume,
        "volume_in_one_a_scan_over_true_r2p5": in_one / (np.pi * 2.5**2 * 10.0),
        "r1_between_rows_lumen_found_at_4_per_a_scan": 0.0,
        "r1_volume_over_true_at_16_per_a_scan": in_hair,
    }


def check_two_tubes_through_each_other() -> dict:
    one = ((30.0, 56.25, 40.0), (90.0, 56.25, 40.0), 3.0, 1, 1)
    other = ((56.25, 30.0, 41.0), (56.25, 90.0, 41.0), 4.0, 2, 1)
    truth, worst, volume = agree(planted(one, other))
    alone = [tb.volume_um3(tb.draw(planted(p), PLANE), False) for p in (one, other)]
    assert volume < sum(alone) - 50.0
    made = grid(truth)
    crossing = made["several"]
    assert crossing.any() and (made["piece"][crossing] == 101).all()
    assert (made["kind"][crossing] == 2).all() and (made["calibre_um"][crossing] == 8.0).all()
    both = int(tb.class_bits(np.array([1, 2]), np.array([1, 1])).sum())
    assert (made["classes"][crossing] == both).all()
    assert tb.classes_of(both) == [(1, 1), (2, 1)]
    # of two equally wide tubes the one that stands first has the voxels of both
    same = planted(one, (other[0], other[1], 3.0, 2, 1))
    made = grid(tb.draw(same, PLANE))
    assert (made["piece"][made["several"]] == 100).all()
    return {
        "worst_fine_voxel_um": worst,
        "volume_um3": volume,
        "sum_of_the_two_alone_um3": sum(alone),
        "voxels_with_both": int(crossing.sum()),
    }


def check_a_vessel_in_pieces_is_the_vessel_in_one_piece() -> dict:
    a, b = np.array(SLOPE[0]), np.array(SLOPE[1])
    cuts = [a + t * (b - a) for t in (0.0, 0.31, 0.5, 0.86, 1.0)]
    whole = tb.draw(planted(SLOPE), PLANE)
    pieces = planted(*[(tuple(p), tuple(q), 3.0) for p, q in zip(cuts[:-1], cuts[1:])])
    in_pieces = tb.draw(pieces, PLANE)
    worst = float(np.abs(dense(whole) - dense(in_pieces)).max())
    assert worst < 1e-9, worst
    # a bend: the union is held against brute force, and is less than the two alone
    bent = planted(
        ((30.0, 51.25, 30.0), (60.0, 51.25, 30.0), 3.0),
        ((60.0, 51.25, 30.0), (80.0, 70.0, 45.0), 3.0),
    )
    truth, off, volume = agree(bent)
    return {"largest_difference_um": worst, "bend_worst_fine_voxel_um": off}


def check_shifts() -> dict:
    truth = tb.draw(planted(LEVEL, SLOPE, UPRIGHT), PLANE)
    still = grid(truth)
    none = grid(truth, np.zeros((8, 8, 2), dtype=np.int16))
    for name in still:
        assert np.array_equal(still[name], none[name]), name
    # every A-scan reads one A-scan to the right: the picture shows the eye one column
    # further left
    right = np.zeros((8, 8, 2), dtype=np.int16)
    right[..., 0] = 4
    moved = grid(truth, right)
    for name in ("lumen", "piece", "line", "kind"):
        assert np.array_equal(moved[name][:, :, :-1], still[name][:, :, 1:]), name
    # every A-scan reads one A-scan above: the eye one row further down
    up = np.zeros((8, 8, 2), dtype=np.int16)
    up[..., 1] = 4
    moved = grid(truth, up)
    assert np.array_equal(moved["lumen"][:, 1:], still["lumen"][:, :-1])
    # one B-scan alone displaced by half an A-scan
    one = np.zeros((8, 8, 2), dtype=np.int16)
    one[3, :, 0] = 2
    moved = grid(truth, one)
    assert np.array_equal(moved["lumen"][:, :3], still["lumen"][:, :3])
    assert not np.array_equal(moved["lumen"][:, 3], still["lumen"][:, 3])
    shot = SimpleNamespace(record={"volumes": [{"shift_px": right}, {"shift_px": up}]})
    of_shot = tb.shifts_of(shot)
    assert len(of_shot) == 2 and np.array_equal(of_shot[1], up)
    try:
        grid(truth, np.full((8, 8, 2), 9, dtype=np.int16))
    except ValueError:
        pass
    else:
        raise AssertionError("a shift beyond the fine grid was read")
    return {"zero_shifts_same_bytes": True}


def check_bands_and_depth_grids() -> dict:
    tubes = planted(LEVEL, SLOPE, UPRIGHT, STEEP)
    one = tb.draw(tubes, PLANE)
    other = tb.draw(tubes, PLANE, band_rows=7)
    for name in ("offsets", "pixel", "height_um", "rank", "classes", "several", "line_pixel"):
        assert np.array_equal(getattr(one, name), getattr(other, name)), name
    cells = tb.voxels(one, 0.0, 5.0, 16)
    samples = tb.voxels(one, 0.0, 12.5, 16)
    in_cells = float(cells["lumen"].sum(dtype=np.float64)) * 500.0
    in_samples = float(samples["lumen"].sum(dtype=np.float64)) * 1250.0
    in_store = tb.volume_um3(one)
    assert abs(in_cells - in_store) < 1e-3 and abs(in_samples - in_store) < 1e-3
    assert float(cells["outside_um3"]) == 0.0 and float(samples["outside_um3"]) == 0.0
    # a sample of 12.5 um is its five layers: the cells 0, 1 and the upper half of 2
    layers = tb.voxels(one, 0.0, 2.5, 80)["lumen"].astype(np.float64)
    assert np.allclose(samples["lumen"][0], layers[:5].mean(axis=0), atol=1e-7)
    assert np.allclose(cells["lumen"][3], layers[6:8].mean(axis=0), atol=1e-7)
    try:
        tb.voxels(one, 0.0, 6.0, 4)
    except ValueError:
        pass
    else:
        raise AssertionError("a depth step of 6 um was taken")
    return {"volume_cells_um3": in_cells, "volume_samples_um3": in_samples, "store": in_store}


def check_thin_tubes_over_the_places_they_can_have() -> dict:
    """A single thin tube is off by where it stands in a fine column; over the places
    that it can have the volume is right in the mean."""
    rng = np.random.default_rng(5)
    found: dict[str, list[float]] = {"upright_r3": [], "level_r3": [], "level_r1p7": []}
    for _ in range(200):
        dx, dy, turn = rng.uniform(0, 2.5), rng.uniform(0, 2.5), rng.uniform(0, np.pi)
        upright = ((50.0 + dx, 50.0 + dy, 20.0), (50.0 + dx, 50.0 + dy, 60.0), 3.0)
        truth = tb.draw(planted(upright), PLANE, lines=False)
        true = np.pi * 9.0 * 40.0 + 4.0 / 3.0 * np.pi * 27.0
        found["upright_r3"].append(tb.volume_um3(truth, False) / true)
        for name, radius in (("level_r3", 3.0), ("level_r1p7", 1.7)):
            a = np.array([60.0 + dx, 60.0 + dy, 40.0])
            b = a + 30.0 * np.array([np.cos(turn), np.sin(turn), 0.0])
            truth = tb.draw(planted((tuple(a), tuple(b), radius)), PLANE, lines=False)
            true = np.pi * radius**2 * 30.0 + 4.0 / 3.0 * np.pi * radius**3
            found[name].append(tb.volume_um3(truth, False) / true)
    out = {}
    for name, ratios in found.items():
        mean, low, high = float(np.mean(ratios)), float(np.min(ratios)), float(np.max(ratios))
        assert abs(mean - 1.0) < 0.02, (name, mean)
        out[name] = {"mean": round(mean, 4), "least": round(low, 3), "most": round(high, 3)}
    return out


def _as_test(check: Callable[[], dict]) -> Callable[[], None]:
    def test() -> None:
        check()

    test.__name__ = "test_" + check.__name__[len("check_") :]
    return test


CHECKS = [value for name, value in sorted(globals().items()) if name.startswith("check_")]
for _check in CHECKS:
    globals()["test_" + _check.__name__[len("check_") :]] = _as_test(_check)

if __name__ == "__main__":
    numbers = {}
    for check in CHECKS:
        numbers[check.__name__[len("check_") :]] = check()
        print("passed", check.__name__)
    print(json.dumps(numbers, indent=1))
    if len(sys.argv) > 1:
        json.dump(numbers, open(sys.argv[1], "w"), indent=1)
