"""Tests of the tube fields of arm N on a small table that is written out by hand."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("vivarium_eye_vessels.octa", reason="needs the instrument's Python")
import tube_fields  # noqa: E402


def small_table() -> pd.DataFrame:
    rows = [
        # eye, kind, bed, calibre, depth a, depth b, length, length in the field
        (1, 3, 1, 6.0, 50.0, 50.0, 20.0, 20.0),  # level capillary
        (1, 3, 2, 7.0, 80.0, 86.0, 20.0, 20.0),  # 17.5 degrees
        (2, 3, 4, 6.5, 100.0, 115.0, 20.0, 10.0),  # 48.6 degrees
        (2, 3, 4, 6.5, 100.0, 120.0, 20.0, 20.0),  # along the beam
        (1, 1, 1, 30.0, 40.0, 41.0, 20.0, 20.0),  # level artery
        (2, 2, 1, 40.0, 60.0, 66.0, 20.0, 20.0),  # vein, 17.5 degrees
        (2, 3, 3, 6.0, 250.0, 250.0, 20.0, 20.0),  # level, below the 16 samples
    ]
    return pd.DataFrame(rows, columns=list(tube_fields.TABLE_COLUMNS))


def test_slopes_and_groups() -> None:
    table = small_table()
    slope = tube_fields.slope_deg(table)
    assert slope[0] == 0.0 and slope[3] == pytest.approx(90.0)
    assert slope[1] == pytest.approx(np.degrees(np.arcsin(0.3)))
    assert tube_fields.group_of(table).tolist() == [0, 1, 2, 3, 4, 5, 0]
    target = tube_fields.targets(table)
    # two fields: the mean of the summed length in the field
    assert target.tolist() == [20.0, 10.0, 5.0, 10.0, 10.0, 10.0, 0.0, 0.0]


def test_the_length_over_the_field() -> None:
    a = np.array([[0.0, 0.0], [1.4, 0.0], [1.6, 0.0], [-1.6, 0.0], [0.0, 1.45]])
    b = np.array([[0.1, 0.0], [1.6, 0.0], [1.7, 0.0], [1.6, 0.0], [0.0, 1.55]])
    length = np.array([100.0, 200.0, 100.0, 3200.0, 100.0])
    found = tube_fields.length_inside_um(a, b, length)
    assert found == pytest.approx([100.0, 100.0, 0.0, 3000.0, 50.0])


@pytest.mark.parametrize("row", range(6))
def test_a_tube_keeps_the_slope_of_its_row_and_stays_in_the_samples(row: int) -> None:
    table = small_table()
    slope = tube_fields.slope_deg(table)
    rng = np.random.default_rng([row, 1])
    for _ in range(200):
        made = tube_fields.tube(rng, table.iloc[row], slope[row])
        assert made is not None
        depth, plane = made["depth_um"], made["xy_mm"]
        assert depth.min() >= -1e-9 and depth.max() <= 200.0 + 1e-9
        assert abs(depth[-1] - depth[0]) <= 50.0 + 1e-9
        middle = 0.5 * (table.depth_a_um[row] + table.depth_b_um[row])
        assert 0.5 * (depth[0] + depth[-1]) == pytest.approx(middle)
        steps = np.hypot(*(np.diff(plane, axis=0) * 1000.0).T)
        rise = np.abs(np.diff(depth))
        assert np.degrees(np.arctan2(rise, steps)) == pytest.approx(slope[row], abs=1e-6)
        assert np.hypot(steps, rise) == pytest.approx(made["piece_um"])
        length = made["piece_um"].sum()
        assert length <= 600.0 + 1e-9
        if slope[row] == 0:
            assert length >= 30.0 and (made["piece_um"] == 10.0).all()
        assert np.abs(plane[0]).max() <= 1.9


def test_a_row_outside_the_samples_gives_no_tube() -> None:
    table = small_table()
    rng = np.random.default_rng(3)
    assert tube_fields.tube(rng, table.iloc[6], 0.0) is None


def test_a_field_reaches_its_targets_and_is_made_again_from_its_seed(tmp_path: Path) -> None:
    table = tube_fields.write_table(small_table(), tmp_path / "table.csv.gz")
    first_bytes = (tmp_path / "table.csv.gz").read_bytes()
    tube_fields.write_table(small_table(), tmp_path / "table.csv.gz")
    assert (tmp_path / "table.csv.gz").read_bytes() == first_bytes
    target = tube_fields.targets(table) * 400.0
    planes = dict(zip(tube_fields.SURFACES, (23.0, 71.0, 113.0, 150.0, 180.0, 311.0, 331.0)))
    nodes, segments, meta, layers, counts = tube_fields.make_field(
        7001, table, target, planes
    )
    again = tube_fields.make_field(7001, table, target, planes)
    other = tube_fields.make_field(7002, table, target, planes)
    assert nodes.equals(again[0]) and segments.equals(again[1])
    assert not nodes.equals(other[0])
    made, asked = np.array(counts["made_mm"]), np.array(counts["target_mm"])
    filled = asked > 0
    assert (made[filled] >= asked[filled]).all() and (
        made[filled] <= asked[filled] + 0.6
    ).all()
    assert (made[~filled] == 0).all()
    assert set(segments["kind"]) == {1, 2, 3} and meta["seed"] == 7001
    assert (segments["b"] - segments["a"] == 1).all()
    assert layers["z_ilm"].max() == 0.0 and layers["z_ipl_inl"].min() == pytest.approx(0.113)
    assert float(np.ptp(layers["z_opl_onl"])) == 0.0
    # a tube is of one kind and one calibre: pieces that share a node are alike
    joined = segments["a"].to_numpy()[1:] == segments["b"].to_numpy()[:-1]
    assert (
        segments["radius"].to_numpy()[1:][joined]
        == segments["radius"].to_numpy()[:-1][joined]
    ).all()
