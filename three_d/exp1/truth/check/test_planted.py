"""Planted tubes for tubes.py whose voxels are known by hand or by a rule of another kind.

Run: python -B -m pytest -q -p no:cacheprovider test_planted.py

The plane: 10 A-scans of 8 um, 4 fine columns each (2 um), 3 A-scans of margin. Fine column
c has its centre at 2 c + 1 um; the A-scan of column j lies over x from 24 + 8 j to
32 + 8 j um, and the same along y for the rows.

The rule that the module is held against (``chord``) uses none of its closed forms: along
the beam under a column centre the squared distance to a straight piece is convex in
depth, so its lowest place is found by cutting the stretch in three, and the two depths at
which it equals the radius by halving. Chords of several pieces are merged in a plain loop.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tubes as tb  # noqa: E402

PLANE = tb.Plane(a_scans=10, pitch_um=8.0, beyond=3, fine=4)
ROOT5 = float(np.sqrt(5.0))
SMALL = 1e-9

Piece = tuple


def planted(*pieces: Piece) -> tb.Tubes:
    """Tubes from (a, b, radius) or (a, b, radius, kind, bed)."""
    a = np.array([p[0] for p in pieces], dtype=np.float64)
    b = np.array([p[1] for p in pieces], dtype=np.float64)
    radius = np.array([p[2] for p in pieces], dtype=np.float64)
    kind = np.array([p[3] if len(p) > 3 else 3 for p in pieces], dtype=np.int8)
    bed = np.array([p[4] if len(p) > 4 else 2 for p in pieces], dtype=np.int8)
    return tb.Tubes(a, b, radius, kind, bed, 500 + 7 * np.arange(len(pieces)))


def chord(
    qx: np.ndarray, qy: np.ndarray, a: np.ndarray, b: np.ndarray, r: float
) -> tuple[np.ndarray, np.ndarray]:
    """Top and bottom of the lumen of one piece under each place (NaN: none)."""
    along = b - a
    squared = float(along @ along)

    def far(z: np.ndarray) -> np.ndarray:
        p = np.stack([qx, qy, z], axis=1) - a
        t = np.zeros(len(qx)) if squared == 0 else np.clip(p @ along / squared, 0.0, 1.0)
        off = p - t[:, None] * along
        return (off * off).sum(axis=1)

    above = np.full(len(qx), min(a[2], b[2]) - r - 1.0)
    below = np.full(len(qx), max(a[2], b[2]) + r + 1.0)
    low, high = above.copy(), below.copy()
    for _ in range(160):
        one, two = low + (high - low) / 3.0, high - (high - low) / 3.0
        left = far(one) < far(two)
        high, low = np.where(left, two, high), np.where(left, low, one)
    nearest = 0.5 * (low + high)
    inside = far(nearest) < r * r

    def edge(out: np.ndarray, within: np.ndarray) -> np.ndarray:
        for _ in range(100):
            middle = 0.5 * (out + within)
            held = far(middle) < r * r
            within, out = np.where(held, middle, within), np.where(held, out, middle)
        return 0.5 * (out + within)

    top, bottom = edge(above, nearest), edge(below, nearest)
    return np.where(inside, top, np.nan), np.where(inside, bottom, np.nan)


def chords_by_column(tubes: tb.Tubes, plane: tb.Plane) -> dict[tuple[int, int], list]:
    """For every fine column (row, column) the chords (top, bottom, piece) under it."""
    centres = (np.arange(plane.side) + 0.5) * plane.fine_um
    rows, columns = np.meshgrid(np.arange(plane.side), np.arange(plane.side), indexing="ij")
    rows, columns = rows.ravel(), columns.ravel()
    found: dict[tuple[int, int], list] = {}
    for n in range(len(tubes.radius_um)):
        r = float(tubes.radius_um[n])
        if r <= 0:
            continue
        top, bottom = chord(centres[columns], centres[rows], tubes.a_um[n], tubes.b_um[n], r)
        for at in np.flatnonzero(np.isfinite(top) & (bottom - top > SMALL)):
            found.setdefault((int(rows[at]), int(columns[at])), []).append(
                (float(top[at]), float(bottom[at]), n)
            )
    return found


def union(stretches: list) -> list[tuple[float, float]]:
    made: list[tuple[float, float]] = []
    for top, bottom, _ in sorted(stretches):
        if made and top <= made[-1][1]:
            made[-1] = (made[-1][0], max(made[-1][1], bottom))
        else:
            made.append((top, bottom))
    return made


def by_rule(
    tubes: tb.Tubes, plane: tb.Plane, first_um: float, step_um: float, count: int
) -> dict[str, np.ndarray]:
    """Share, piece (number in tubes), several and classes of every voxel by the rule."""
    scans, f, low = plane.a_scans, plane.fine, plane.margin
    height = np.zeros((count, scans, scans))
    holders: dict[tuple[int, int, int], set[int]] = {}
    outside = 0.0
    for (row, column), stretches in chords_by_column(tubes, plane).items():
        i, j = (row - low) // f, (column - low) // f
        if not (0 <= i < scans and 0 <= j < scans):
            continue
        whole = sum(bottom - top for top, bottom in union(stretches))
        inside = 0.0
        for k in range(count):
            above, below = first_um + k * step_um, first_um + (k + 1) * step_um
            for top, bottom in union(stretches):
                part = max(0.0, min(bottom, below) - max(top, above))
                height[k, i, j] += part
                inside += part
            for top, bottom, n in stretches:
                if min(bottom, below) - max(top, above) > SMALL:
                    holders.setdefault((k, i, j), set()).add(n)
        outside += whole - inside
    piece = np.full((count, scans, scans), -1)
    several = np.zeros((count, scans, scans), dtype=bool)
    classes = np.zeros((count, scans, scans), dtype=np.int64)
    for at, some in holders.items():
        widest = max(some, key=lambda n: (tubes.radius_um[n], -n))
        piece[at] = widest
        several[at] = len(some) > 1
        for n in some:
            classes[at] |= 1 << ((int(tubes.kind[n]) - 1) * 5 + int(tubes.bed[n]))
    return {
        "lumen": height / (f * f * step_um),
        "piece": piece,
        "several": several,
        "classes": classes,
        "outside_um3": outside * plane.fine_um**2,
    }


def line_by_samples(
    tubes: tb.Tubes, plane: tb.Plane, first_um: float, step_um: float, count: int
) -> np.ndarray:
    """The widest piece whose axis passes each voxel, by 200,000 places along every axis."""
    scans, low_um = plane.a_scans, plane.margin * plane.fine_um
    line = np.full((count, scans, scans), -1)
    t = (np.arange(200000) + 0.5) / 200000
    for n in np.lexsort((-np.arange(len(tubes.radius_um)), tubes.radius_um)):
        at = tubes.a_um[n] + t[:, None] * (tubes.b_um[n] - tubes.a_um[n])
        j = np.floor((at[:, 0] - low_um) / plane.pitch_um).astype(int)
        i = np.floor((at[:, 1] - low_um) / plane.pitch_um).astype(int)
        k = np.floor((at[:, 2] - first_um) / step_um).astype(int)
        ok = (i >= 0) & (i < scans) & (j >= 0) & (j < scans) & (k >= 0) & (k < count)
        line[k[ok], i[ok], j[ok]] = n
    return line


def held(
    tubes: tb.Tubes,
    first_um: float = 0.0,
    step_um: float = 5.0,
    count: int = 16,
    plane: tb.Plane = PLANE,
) -> tuple[dict[str, np.ndarray], tb.Truth]:
    """Draw, lay on a grid and hold every array against the rule. Returns the grid."""
    truth = tb.draw(tubes, plane)
    made = tb.voxels(truth, first_um, step_um, count)
    rule = by_rule(tubes, plane, first_um, step_um, count)
    worst = float(np.abs(made["lumen"].astype(np.float64) - rule["lumen"]).max())
    assert worst < 2e-7, worst
    sure = rule["piece"] >= 0
    rows = np.where(sure, tubes.row[np.where(sure, rule["piece"], 0)], -1)
    assert np.array_equal(made["piece"][sure], rows[sure])
    assert (made["lumen"][~sure] < 1e-9).all()
    assert np.array_equal(made["several"][sure], rule["several"][sure])
    assert np.array_equal(made["classes"][sure].astype(np.int64), rule["classes"][sure])
    of = np.where(sure, rule["piece"], 0)
    assert np.array_equal(made["kind"][sure], tubes.kind[of][sure])
    assert np.array_equal(made["bed"][sure], tubes.bed[of][sure])
    assert np.allclose(made["calibre_um"][sure], 2.0 * tubes.radius_um[of][sure], rtol=1e-6)
    assert abs(float(made["outside_um3"]) - rule["outside_um3"]) < 1e-6
    line = line_by_samples(tubes, plane, first_um, step_um, count)
    on = line >= 0
    assert np.array_equal(made["line"] >= 0, on)
    assert np.array_equal(made["line"][on], tubes.row[line[on]])
    return made, truth


def where(array: np.ndarray) -> list[list[int]]:
    return np.argwhere(array).tolist()


# ---------------------------------------------------------------------------------------
def test_level_tube_along_x() -> None:
    made, truth = held(planted(((40.0, 51.0, 21.0), (88.0, 51.0, 21.0), 3.0, 1, 1)))
    # rows of centres at y = 49, 51, 53 lie 2, 0, 2 um beside the axis: chords of
    # 2 sqrt 5, 6 and 2 sqrt 5 um about 21 um. Cell 3 (15 to 20) holds 2 sqrt 5 of them,
    # cell 4 (20 to 25) holds 6 + 2 sqrt 5; times 4 fine columns, over 16 x 5 um.
    assert np.allclose(made["lumen"][3, 3, 2:8], ROOT5 / 10.0, atol=1e-7)
    assert np.allclose(made["lumen"][4, 3, 2:8], (6.0 + 2.0 * ROOT5) / 20.0, atol=1e-7)
    assert not made["lumen"][:3].any() and not made["lumen"][5:].any()
    assert not made["lumen"][:, :3].any() and not made["lumen"][:, 4:].any()
    assert where(made["line"] >= 0) == [[4, 3, j] for j in range(2, 8)]
    lumen = made["lumen"] > 0
    assert (made["piece"][lumen] == 500).all() and (made["kind"][lumen] == 1).all()
    assert (made["bed"][lumen] == 1).all() and (made["calibre_um"][lumen] == 6.0).all()
    assert (made["piece"][~lumen] == -1).all() and (made["kind"][~lumen] == 0).all()
    assert (made["bed"][~lumen] == -1).all() and (made["calibre_um"][~lumen] == 0).all()
    # a sample of 12.5 um from 12.5 to 25 um holds all of it
    coarse = tb.voxels(truth, 0.0, 12.5, 4)
    assert np.allclose(coarse["lumen"][1, 3, 2:8], (6.0 + 4.0 * ROOT5) / 50.0, atol=1e-7)
    assert not coarse["lumen"][[0, 2, 3]].any()


def test_level_tube_along_a_diagonal() -> None:
    made, _ = held(planted(((40.0, 40.0, 31.0), (80.0, 80.0, 31.0), 3.0)))
    # in A-scan (3, 3) the 16 centres lie 0 (4 of them), sqrt 2 (6) and 2 sqrt 2 (4) um
    # beside the axis; two are beyond the radius. Chords 6, 2 sqrt 7 and 2 um about 31.
    root7 = float(np.sqrt(7.0))
    upper = 4 * 2.0 + 6 * (root7 - 1.0)
    lower = 4 * 4.0 + 6 * (root7 + 1.0) + 4 * 2.0
    assert np.isclose(made["lumen"][5, 3, 3], upper / 80.0, atol=1e-7)
    assert np.isclose(made["lumen"][6, 3, 3], lower / 80.0, atol=1e-7)
    assert where(made["line"] >= 0) == [[6, j, j] for j in range(2, 7)]


def test_vertical_tube() -> None:
    made, truth = held(planted(((53.0, 51.0, 22.0), (53.0, 51.0, 47.0), 3.0)))
    # under the axis 19 to 50 um; four centres 2 um away: 22 - sqrt 5 to 47 + sqrt 5;
    # four centres 2 sqrt 2 um away: 21 to 48. All nine lie in A-scan (3, 3).
    assert np.isclose(made["lumen"][3, 3, 3], (1.0 + 4.0 * (ROOT5 - 2.0)) / 80.0, atol=1e-7)
    assert np.isclose(made["lumen"][4, 3, 3], 41.0 / 80.0, atol=1e-7)
    assert np.allclose(made["lumen"][5:9, 3, 3], 45.0 / 80.0, atol=1e-7)
    assert np.isclose(made["lumen"][9, 3, 3], (17.0 + 4.0 * (ROOT5 + 2.0)) / 80.0, atol=1e-7)
    assert where(made["lumen"] > 0) == [[k, 3, 3] for k in range(3, 10)]
    assert where(made["line"] >= 0) == [[k, 3, 3] for k in range(4, 10)]
    volume = (31.0 + 4.0 * (25.0 + 2.0 * ROOT5) + 4.0 * 27.0) * 4.0
    assert np.isclose(tb.volume_um3(truth), volume, atol=1e-9)


def test_tube_at_45_degrees() -> None:
    tubes = planted(((41.0, 51.0, 12.0), (71.0, 51.0, 42.0), 3.0))
    made, truth = held(tubes)
    # under the axis at x = 55 the chord is 6 sqrt 2 um about 26 um
    piece, pixel, lo, hi = tb.chords(tubes, np.arange(1), PLANE)
    at = pixel == 25 * PLANE.side + 27
    assert at.sum() == 1
    assert np.isclose(lo[at][0], 26.0 - 3.0 * np.sqrt(2.0), atol=1e-10)
    assert np.isclose(hi[at][0], 26.0 + 3.0 * np.sqrt(2.0), atol=1e-10)
    # one row of centres beside it (2 um): sqrt 5 x sqrt 2 either way
    at = pixel == 24 * PLANE.side + 27
    assert np.isclose(hi[at][0] - lo[at][0], 2.0 * np.sqrt(10.0), atol=1e-10)
    # the axis passes these voxels (cell, row, column), found by hand from the borders
    passed = [[2, 3, 2], [3, 3, 2], [3, 3, 3], [4, 3, 3], [5, 3, 3], [5, 3, 4], [6, 3, 4]]
    passed += [[7, 3, 5], [8, 3, 5]]
    assert where(made["line"] >= 0) == passed


def test_thin_tube_along_a_voxel_border() -> None:
    # 3 um of lumen on the border of the A-scan rows 3 and 4 (y = 56) and of the cells 3
    # and 4 (20 um). Centres at y = 55 and 57 lie 1 um beside it: chords of sqrt 5 um,
    # half above 20 um and half below. Four voxels share the lumen evenly.
    made, truth = held(planted(((40.0, 56.0, 20.0), (88.0, 56.0, 20.0), 1.5)))
    for cell in (3, 4):
        for row in (3, 4):
            assert np.allclose(made["lumen"][cell, row, 2:8], ROOT5 / 40.0, atol=1e-7)
    assert where(made["lumen"] > 0) == [
        [cell, row, j] for cell in (3, 4) for row in (3, 4) for j in range(1, 9)
    ]
    # the centre line belongs to one of the four: the voxel that begins at the border
    assert where(made["line"] >= 0) == [[4, 4, j] for j in range(2, 8)]
    # thinner than a fine column and between two rows of centres: no lumen, a centre line
    hair = tb.voxels(
        tb.draw(planted(((40.0, 56.0, 20.0), (88.0, 56.0, 20.0), 0.9)), PLANE), 0.0, 5.0, 16
    )
    assert not hair["lumen"].any() and (hair["piece"] == -1).all()
    assert where(hair["line"] >= 0) == [[4, 4, j] for j in range(2, 8)]


def test_short_piece_inside_one_voxel() -> None:
    tubes = planted(((40.5, 42.5, 21.0), (41.5, 43.5, 22.0), 1.5))
    made, truth = held(tubes)
    # one centre (41, 43) lies under it: lumen from 21 - sqrt 1.75 to 22 + sqrt 1.75 um
    reach = float(np.sqrt(1.75))
    assert truth.counts["chords"] == 1
    assert np.isclose(made["lumen"][3, 2, 2], (reach - 1.0) / 80.0, atol=1e-7)
    assert np.isclose(made["lumen"][4, 2, 2], (reach + 2.0) / 80.0, atol=1e-7)
    assert where(made["lumen"] > 0) == [[3, 2, 2], [4, 2, 2]]
    assert where(made["line"] >= 0) == [[4, 2, 2]]
    # a piece without length is a ball, and still has one centre-line voxel
    ball, _ = held(planted(((45.0, 51.0, 31.0), (45.0, 51.0, 31.0), 2.5)))
    # under the centre 28.5 to 33.5 um; under four centres 2 um away 29.5 to 32.5 um
    assert np.isclose(ball["lumen"][5, 3, 2], (1.5 + 4 * 0.5) / 80.0, atol=1e-7)
    assert np.isclose(ball["lumen"][6, 3, 2], (3.5 + 4 * 2.5) / 80.0, atol=1e-7)
    assert where(ball["line"] >= 0) == [[6, 3, 2]]
    # two nodes 5 nm apart
    near, _ = held(planted(((45.0, 51.0, 31.0), (45.003, 51.004, 31.0), 2.5)))
    assert np.abs(near["lumen"] - ball["lumen"]).max() < 2e-4
    assert where(near["line"] >= 0) == [[6, 3, 2]]


def test_two_pieces_that_meet_under_a_sharp_angle() -> None:
    one = ((40.0, 51.0, 31.0), (72.0, 51.0, 31.0), 2.5)
    other = ((72.0, 51.0, 31.0), (44.0, 57.0, 34.0), 2.5)
    both = planted(one, other)
    made, truth = held(both)
    alone = [tb.volume_um3(tb.draw(planted(p), PLANE), False) for p in (one, other)]
    together = tb.volume_um3(truth, False)
    assert together < sum(alone) - 100.0
    assert max(alone) < together
    # of two equally wide pieces the first in the table has what both hold
    assert (made["piece"][made["several"]] == 500).all()
    assert (made["piece"] == 507).any()
    # the other way round in the table: the same lumen, and the first again
    turned = planted(other, one)
    again = tb.voxels(tb.draw(turned, PLANE), 0.0, 5.0, 16)
    assert np.array_equal(again["lumen"], made["lumen"])
    assert (again["piece"][again["several"]] == 500).all()
    # a right angle and a full turn back on itself
    held(planted(one, ((72.0, 51.0, 31.0), (72.0, 51.0, 12.0), 2.5)))
    back, _ = held(planted(one, ((72.0, 51.0, 31.0), (50.0, 51.0, 31.0), 2.5)))
    whole = tb.voxels(tb.draw(planted(one), PLANE), 0.0, 5.0, 16)
    assert np.array_equal(back["lumen"], whole["lumen"])


def test_two_tubes_through_each_other() -> None:
    artery = ((40.0, 51.0, 31.0), (88.0, 51.0, 31.0), 4.0, 1, 1)
    vein = ((63.0, 28.0, 33.0), (63.0, 80.0, 33.0), 3.0, 2, 3)
    made, truth = held(planted(vein, artery))
    shared = made["several"] & (made["classes"] == (1 << 1) + (1 << 8))
    assert shared.sum() >= 2
    assert (made["piece"][shared] == 507).all() and (made["kind"][shared] == 1).all()
    assert (made["bed"][shared] == 1).all() and (made["calibre_um"][shared] == 8.0).all()
    assert tb.classes_of((1 << 1) + (1 << 8)) == [(1, 1), (2, 3)]
    alone = [tb.volume_um3(tb.draw(planted(p), PLANE), False) for p in (artery, vein)]
    assert tb.volume_um3(truth, False) < sum(alone) - 100.0
    # the centre lines cross 2 um apart in depth, inside one voxel: the wider has it
    assert made["line"][6, 3, 4] == 507


def test_piece_that_leaves_the_field() -> None:
    # from inside the field (which ends at x = 104) through the margin and beyond the
    # fine grid (which ends at x = 128)
    tubes = planted(((90.0, 51.0, 31.0), (150.0, 51.0, 31.0), 3.0))
    made, truth = held(tubes)
    assert np.isclose(made["lumen"][5, 3, 9], ROOT5 / 10.0, atol=1e-7)
    assert np.isclose(made["lumen"][6, 3, 9], (6.0 + 2.0 * ROOT5) / 20.0, atol=1e-7)
    # the A-scan from 88 to 96 um holds the rounded end: centres at x = 89 lie 1 um
    # before the node
    root8 = float(np.sqrt(8.0))
    upper = (root8 - 1.0) + 2.0 * 1.0 + 3 * 2.0 * (ROOT5 - 1.0) + 3 * 2.0
    lower = (root8 + 1.0) + 2.0 * 3.0 + 3 * 2.0 * (ROOT5 + 1.0) + 3 * 4.0
    assert np.isclose(made["lumen"][5, 3, 8], upper / 80.0, atol=1e-7)
    assert np.isclose(made["lumen"][6, 3, 8], lower / 80.0, atol=1e-7)
    assert where(made["lumen"] > 0) == [[k, 3, j] for k in (5, 6) for j in (8, 9)]
    assert where(made["line"] >= 0) == [[6, 3, 8], [6, 3, 9]]
    # nothing is folded over to the other side of the grid
    row, column = np.divmod(truth.pixel.astype(np.int64), PLANE.side)
    assert column.min() == 44 and column.max() == PLANE.side - 1
    assert set(row.tolist()) == {24, 25, 26}
    assert tb.volume_um3(truth, True) < tb.volume_um3(truth, False)
    assert np.isclose(tb.length_in_field_um(tubes, PLANE)[0], 14.0)
    assert np.isclose(tb.tube_volume_um3(tubes, PLANE)[0], np.pi * 9.0 * 14.0)
    # the lumen over the field is what the grid holds
    on_grid = float(made["lumen"].sum(dtype=np.float64)) * 8.0 * 8.0 * 5.0
    assert np.isclose(on_grid, tb.volume_um3(truth, True), rtol=1e-6)
    # a piece wholly beside the fine grid, and one above its corner: nothing, no error
    gone = tb.draw(planted(((140.0, 51.0, 31.0), (190.0, 51.0, 31.0), 3.0)), PLANE)
    assert gone.counts["fine_voxels_with_lumen"] == 0
    assert gone.counts["fine_voxels_on_a_centre_line"] == 0
    assert not tb.voxels(gone, 0.0, 5.0, 16)["lumen"].any()
    corner, _ = held(planted(((-20.0, -9.0, 31.0), (30.0, 30.0, 31.0), 3.0)))
    assert where(corner["lumen"] > 0) == [[k, 0, 0] for k in (5, 6)]


def test_piece_above_the_inner_surface() -> None:
    tubes = planted(((40.0, 51.0, -4.0), (88.0, 51.0, -4.0), 3.0))
    made, truth = held(tubes, first_um=-10.0, count=6)
    # lumen from -7 to -1 um: the cells from -10 and from -5 um hold it as cells 3 and 4
    # hold the level tube 25 um further down
    assert np.allclose(made["lumen"][0, 3, 2:8], ROOT5 / 10.0, atol=1e-7)
    assert np.allclose(made["lumen"][1, 3, 2:8], (6.0 + 2.0 * ROOT5) / 20.0, atol=1e-7)
    assert not made["lumen"][2:].any()
    assert where(made["line"] >= 0) == [[1, 3, j] for j in range(2, 8)]
    assert truth.first_layer == -3
    # a grid that begins at the surface holds none of it and says how much is outside
    below, _ = held(tubes, first_um=0.0, step_um=12.5, count=16)
    assert not below["lumen"].any() and (below["line"] == -1).all()
    assert np.isclose(float(below["outside_um3"]), tb.volume_um3(truth, True), rtol=1e-12)
    # a lumen from -2 to 4 um: the first sample holds what lies below the surface
    part, through = held(planted(((40.0, 51.0, 1.0), (88.0, 51.0, 1.0), 3.0)), 0.0, 12.5, 16)
    assert np.allclose(
        part["lumen"][0, 3, 2:8], (4.0 + 2.0 * (ROOT5 + 1.0)) / 50.0, atol=1e-7
    )
    in_grid = float(part["lumen"].sum(dtype=np.float64)) * 8.0 * 8.0 * 12.5
    assert np.isclose(in_grid + float(part["outside_um3"]), tb.volume_um3(through), rtol=1e-6)
    assert float(part["outside_um3"]) > 0.3 * in_grid


def test_piece_of_0p2_um_or_less_is_drawn_here_and_not_by_the_instrument() -> None:
    """What the module does today with a lumen that the instrument's raster leaves out
    (radius of raster.THINNEST_UM = 0.2 um or less). It is a difference between the truth
    and every picture, not a rule that anyone decided."""
    from vivarium_eye_vessels.octa import raster

    under = ((40.0, 51.0, 31.0), (88.0, 51.0, 31.0), 0.2)
    made, _ = held(planted(under))
    assert np.allclose(made["lumen"][6, 3, 2:8], 4 * 0.4 / 80.0, atol=1e-7)
    assert not made["lumen"][:6].any() and not made["lumen"][7:].any()
    assert (made["piece"][6, 3, 2:8] == 500).all()
    assert where(made["line"] >= 0) == [[6, 3, j] for j in range(2, 8)]
    none = tb.voxels(tb.draw(planted((under[0], under[1], 0.0)), PLANE), 0.0, 5.0, 16)
    assert not none["lumen"].any() and (none["line"] >= 0).sum() == 6
    start = np.array([[40.0, 51.0]]) / PLANE.fine_um
    end = np.array([[88.0, 51.0]]) / PLANE.fine_um
    depth = np.array([[31.0, 31.0]])
    shape = (PLANE.side, PLANE.side)
    for radius, drawn in ((raster.THINNEST_UM, False), (0.21, True), (3.0, True)):
        cells = raster.occupancy(
            start, end, depth, np.array([radius]), shape, PLANE.fine_um, 0, 16
        )
        assert bool(np.asarray(cells.cover).any()) is drawn, radius


def test_layers_and_shifts() -> None:
    def boundary(name: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return {"ILM": 0.0 * x, "A": 10.0 + 100.0 * x, "B": 22.5 + 0.0 * x}[name]

    x_mm, y_mm = np.array([0.0, 0.1]), np.array([0.5, 0.4, 0.3])
    centres = np.array([-2.5, 2.5, 12.5, 22.5])
    layer = tb.layer_of(boundary, x_mm, y_mm, centres, ("ILM", "A", "B"))
    assert layer.shape == (4, 3, 2)
    # at x = 0 surface A lies 10 um deep, at x = 0.1 mm 20 um; a centre on a surface is
    # below it
    assert layer[:, 0, 0].tolist() == [0, 1, 2, 3] and layer[:, 2, 1].tolist() == [0, 1, 1, 3]
    # a shift of 4 fine pixels of 25 um along x reads the surfaces 0.1 mm to the right
    shifts = np.zeros((3, 2, 2), dtype=np.int16)
    shifts[:, 0, 0] = 4
    moved = tb.layer_of(boundary, x_mm, y_mm, centres, ("ILM", "A", "B"), shifts, 25.0)
    assert np.array_equal(moved[:, :, 0], layer[:, :, 1])
    # the tubes through a shift: sx to the right, sy above
    tubes = planted(
        ((40.0, 51.0, 21.0), (88.0, 51.0, 21.0), 3.0),
        ((53.0, 71.0, 22.0), (53.0, 71.0, 47.0), 3.0),
    )
    truth = tb.draw(tubes, PLANE)
    still = tb.voxels(truth, 0.0, 5.0, 16)
    shifts = np.zeros((10, 10, 2), dtype=np.int16)
    shifts[..., 0], shifts[..., 1] = 8, 4
    moved = tb.voxels(truth, 0.0, 5.0, 16, shifts)
    for name in ("lumen", "piece", "kind", "bed", "calibre_um", "line", "classes", "several"):
        assert np.array_equal(moved[name][:, 1:, :-2], still[name][:, :-1, 2:]), name
