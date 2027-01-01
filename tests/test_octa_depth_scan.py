"""The noisy scan in depth of a truth volume: its rule stated a second time on planted
vessels, its grain and stripes, and the files of its command.

A planted volume has the grid of a truth and lumen in chosen voxels. Nothing is downloaded.
"""

from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml
from click.testing import CliRunner
from octa_helpers import eye_in_depth, flat_layer_grid

from vivarium_eye_vessels.octa import depth_scan, truth
from vivarium_eye_vessels.retina import bed_params, interchange, layers

STEP_UM = (5.0, 6.0, 6.0)
CELLS, ROWS, COLUMNS = 60, 24, 60
SHARP = {"beam_um": 0.0, "axial_um": 0.0}


def grid() -> dict[str, np.ndarray]:
    return flat_layer_grid({"centre": [0.0, 0.0], "side": 1.0, "margin": 0.2})


def planted(*vessels: tuple[int, int]) -> dict[str, np.ndarray]:
    """Vessels along the rows at column 30, each (first cell, cells) filled with lumen."""
    lumen = np.zeros((CELLS, ROWS, COLUMNS), np.uint16)
    for first, cells in vessels:
        lumen[first : first + cells, :, 30] = truth.UNITS
    step = np.array([STEP_UM[0], -STEP_UM[1], STEP_UM[2]]) / 1000.0
    origin = np.array([0.0025, 0.069, -0.177])
    return {"lumen": lumen, "origin_mm": origin, "step_mm": step}


def tissue_by_hand() -> np.ndarray:
    """The reflectance at the middle of every cell of the planted volume."""
    zone = float(grid()["z_ez"].flat[0] - grid()["z_ilm"].flat[0]) * 1000.0
    depth = np.arange(CELLS) * 5.0 + 2.5
    share = np.minimum(depth / zone, 0.875)
    tissue = np.interp(share, (np.arange(18) + 0.5) / 20, depth_scan.TISSUE)
    lines = np.interp(depth - zone, np.arange(-26, 39, 2), depth_scan.LINES)
    return np.where(depth - zone >= -26, np.maximum(tissue, lines), tissue)


def test_two_thin_lines_lie_about_the_ellipsoid_zone() -> None:
    """The tissue at 16 um above the zone and that at 10 um below it are the peaks of two
    lines, the second more than a hundred times as bright as the tissue above both; the
    zone moves them with it, and what lies 26 um above it knows nothing of them."""
    zone = float(grid()["z_ez"].flat[0] - grid()["z_ilm"].flat[0]) * 1000.0
    column = {
        "lumen": np.zeros((700, 4, 4), np.uint16),
        "origin_mm": np.array([0.0, 0.0, 0.0]),
        "step_mm": np.array([0.0005, -0.006, 0.006]),
    }
    p = depth_scan.PARAMS
    power, _ = depth_scan.expected(column, grid(), np.ones(4), SHARP)
    tissue = (power[:, 0, 0] - p["floor"]) / (2 * p["leak"])
    from_zone = np.arange(700) * 0.5 - zone
    for low, high, peak, light in ((-26, -6, -16, 12.7), (0, 18, 10, 1708.4)):
        inside = (from_zone >= low) & (from_zone <= high)
        assert from_zone[inside][tissue[inside].argmax()] == pytest.approx(peak, abs=0.5)
        assert tissue[inside].max() == pytest.approx(light, rel=0.05)
    above = tissue[(from_zone > -40) & (from_zone < -26)]
    assert above.max() < depth_scan.TISSUE[-1] * 1.3
    assert tissue.max() > 100 * above.max()


def test_what_is_expected_under_a_vessel_is_the_stated_rule() -> None:
    """Without a beam the A-scan of a vessel holds the numbers of the rule, computed here
    cell by cell; an A-scan beside it holds still tissue alone."""
    arrays = planted((8, 6))
    p = depth_scan.PARAMS
    power, copy = depth_scan.expected(arrays, grid(), np.full(ROWS, 1.0), SHARP)
    moved = p["leak"] * 2 * tissue_by_hand()
    np.testing.assert_allclose(power[:, 5, 10], p["floor"] + moved, rtol=1e-5)
    still = p["floor"] + moved * np.exp(-30.0 / p["shadow_um"])
    assert not copy[:, 5, 10].any()
    for cell in range(14, CELLS):
        near = sum(5.0 * np.exp(-5.0 * (cell - k) / p["near_reach_um"]) for k in range(8, 14))
        weight = p["far"] * (1 - np.exp(-30.0 / p["far_um"]))
        weight += p["near"] * (1 - np.exp(-((near / p["near_um"]) ** 1.5)))
        expected = 2 * tissue_by_hand()[cell] * weight
        assert copy[cell, 5, 30] == pytest.approx(expected, rel=1e-4)
        assert power[cell, 5, 30] == pytest.approx(still[cell] + expected, rel=1e-4)
    inside = p["capillary"] + p["wide"] * (1 - np.exp(-((30.0 / p["wide_um"]) ** 2)))
    lit = np.exp(-10.0 / p["shadow_um"]) * (moved[10] + inside)
    assert power[10, 5, 30] == pytest.approx(p["floor"] + lit, rel=1e-4)
    assert not copy[:8, 5, 30].any()


def test_a_copy_is_as_bright_as_the_tissue_on_which_it_falls() -> None:
    """Far below a vessel the copy goes up and down with the reflectance."""
    _, copy = depth_scan.expected(
        planted((8, 6)), grid(), np.ones(ROWS), {**SHARP, "near": 0}
    )
    below = copy[20:, 5, 30]
    np.testing.assert_allclose(
        below / below[0], (t := tissue_by_hand()[20:]) / t[0], rtol=1e-4
    )


def test_a_wide_vessel_is_brighter_and_leaves_more_below() -> None:
    thin, thick = (
        depth_scan.expected(planted((8, cells)), grid(), np.ones(ROWS)) for cells in (1, 8)
    )
    assert thick[0][:, 5, 30].max() > 1.5 * thin[0][:, 5, 30].max()
    assert (thick[1][20:, 5, 30] > 2 * thin[1][20:, 5, 30]).all()


def test_a_capillary_under_a_wide_vessel_lies_in_its_shadow() -> None:
    """Its light is the light above it times exp(-lumen / shadow_um); 0 is no shadow."""
    bare = {**SHARP, "near": 0, "far": 0, "leak": 0, "floor": 0}
    alone, under = (
        depth_scan.expected(planted(*v), grid(), np.ones(ROWS), bare)[0][30, 5, 30]
        for v in (((30, 1),), ((8, 6), (30, 1)))
    )
    assert under / alone == pytest.approx(np.exp(-30.0 / 33.0), rel=1e-4)
    none = depth_scan.expected(
        planted((8, 6), (30, 1)), grid(), np.ones(ROWS), {**bare, "shadow_um": 0}
    )[0]
    assert none[30, 5, 30] == pytest.approx(alone, rel=1e-4)


def test_a_beam_moves_no_flow_and_takes_none() -> None:
    """The beam spreads the flow of a vessel over its neighbours and keeps its sum."""
    quiet = {"near": 0, "far": 0, "leak": 0, "floor": 0}
    blurred, _ = depth_scan.expected(planted((25, 4)), grid(), np.ones(ROWS), quiet)
    sharp, _ = depth_scan.expected(
        planted((25, 4)), grid(), np.ones(ROWS), {**quiet, **SHARP}
    )
    assert blurred.sum() == pytest.approx(sharp.sum(), rel=1e-3)
    assert blurred[26, 5, 29] > 0 == sharp[26, 5, 29]


def test_a_scan_has_the_mean_that_is_expected_and_a_seed_is_one_scan() -> None:
    arrays = planted((8, 6))
    made = [depth_scan.scan(arrays, grid(), seed) for seed in (3, 3, 4)]
    for name in ("flow", "copy", "stripes"):
        assert np.array_equal(made[0][name], made[1][name])
        assert not np.array_equal(made[0][name], made[2][name])
    calm = {"stripe_sd": 0.0}
    many = np.mean([depth_scan.scan(arrays, grid(), s, calm)["flow"] for s in range(40)], 0)
    power, _ = depth_scan.expected(arrays, grid(), np.ones(ROWS), calm)
    assert many.mean() == pytest.approx(power.mean(), rel=0.03)


def test_the_stripes_are_of_whole_rows_and_of_still_tissue() -> None:
    arrays = planted()
    made = depth_scan.scan(arrays, grid(), 5, {"stripe_sd": 1.5})
    level = np.log(made["flow"][:4].mean((0, 2)))
    assert np.corrcoef(level, np.log(made["stripes"]))[0, 1] > 0.9


@pytest.mark.parametrize(
    "params, says",
    [
        ({"colour": 1}, "no parameter 'colour'"),
        ({"leak": -0.1}, "'leak'"),
        ({"leak": float("nan")}, "'leak'"),
        ({"near": "1"}, "'near'"),
        ({"grain_um": 3.0}, "'grain_um'"),
        ({"far_um": 0}, "'far_um'"),
    ],
)
def test_a_parameter_that_is_none_is_refused_by_name(
    params: dict[str, Any], says: str
) -> None:
    with pytest.raises(ValueError, match=says):
        depth_scan.scan(planted(), grid(), 1, params)


def test_the_second_device_has_its_own_tissue_and_shows_something_where_nothing_flows() -> (
    None
):
    """Beside a vessel a cube of the second device holds its background alone, cell by cell;
    under a vessel the two terms of a copy on its own tissue come on top."""
    arrays = planted((8, 6))
    p = depth_scan.PLEX_PARAMS
    power, copy = depth_scan.expected(arrays, grid(), np.ones(ROWS), SHARP, "plex")
    zone = float(grid()["z_ez"].flat[0] - grid()["z_ilm"].flat[0]) * 1000.0
    share = (np.arange(CELLS) * 5.0 + 2.5) / zone
    nothing = np.interp(share, np.arange(0.0375, 1, 0.05), depth_scan.PLEX_BACKGROUND)
    tissue = np.interp(share, np.arange(0.0125, 1, 0.025), depth_scan.PLEX_TISSUE)
    np.testing.assert_allclose(power[:, 5, 10], nothing, rtol=1e-4)
    for cell in (14, 20, 40):
        near = sum(5.0 * np.exp(-5.0 * (cell - k) / p["near_reach_um"]) for k in range(8, 14))
        weight = p["far"] * (1 - np.exp(-30.0 / p["far_um"]))
        weight += p["near"] * (1 - np.exp(-((near / p["near_um"]) ** 1.5)))
        assert copy[cell, 5, 30] == pytest.approx(2 * tissue[cell] * weight, rel=1e-4)
        assert power[cell, 5, 30] == pytest.approx(
            nothing[cell] + copy[cell, 5, 30], rel=1e-4
        )


def test_a_rougher_speckle_keeps_the_mean_and_varies_more() -> None:
    rough, plain = (
        np.stack(
            [
                depth_scan.scan(
                    planted(), grid(), s, {"stripe_sd": 0.0, "grain_power": power}
                )["flow"][:30]
                for s in range(40)
            ]
        )
        for power in (1.5, 1.0)
    )
    assert rough.mean() == pytest.approx(plain.mean(), rel=0.05)
    assert rough.std(0).mean() > 1.2 * plain.std(0).mean()


def test_a_scan_that_is_smoothed_from_row_to_row_has_rows_that_are_alike() -> None:
    def alike(rows_um: float) -> float:
        calm = {"stripe_sd": 0.0, "smooth_rows_um": rows_um}
        flow = np.log(depth_scan.scan(planted(), grid(), 6, calm)["flow"][:20])
        flow -= flow.mean((1, 2), keepdims=True)
        return float(np.corrcoef(flow[:, 1:].ravel(), flow[:, :-1].ravel())[0, 1])

    assert abs(alike(0.0)) < 0.1
    assert alike(7.0) > 0.5


def test_beds_move_to_the_depths_of_the_device_with_their_labels() -> None:
    """A vessel at the share .39 of the way to the ellipsoid zone comes to .44, the label with
    the lumen; what lies at the surface and the arrays that are no volume stay."""
    zone = float(grid()["z_ez"].flat[0] - grid()["z_ilm"].flat[0]) * 1000.0
    built, device = depth_scan.PLEX_DEPTHS
    cell = round(0.39 * zone / 5.0 - 0.5)
    arrays = planted((cell - 1, 3))
    arrays["kind"] = (arrays["lumen"] > 0).astype(np.uint8)
    moved = depth_scan.at_the_depths_of_the_device(arrays, grid())
    depth = np.arange(CELLS) * 5.0 + 2.5
    for name in ("lumen", "kind"):
        assert moved[name].dtype == arrays[name].dtype
        column = moved[name][:, 5, 30].astype(float)
        middle = np.sum(depth * column) / column.sum() / zone
        meant = np.interp((cell * 5.0 + 2.5) / zone, built, device)
        assert middle == pytest.approx(meant, abs=3.0 / zone)
        assert meant - 0.39 > 0.04
    assert np.array_equal(moved["step_mm"], arrays["step_mm"])
    surface = planted((0, 1))
    at_rest = depth_scan.at_the_depths_of_the_device(surface, grid())["lumen"]
    assert at_rest[0, 5, 30] > 0.8 * truth.UNITS


def test_a_device_that_is_not_known_is_refused_by_name() -> None:
    with pytest.raises(ValueError, match="'cirrus'"):
        depth_scan.scan(planted(), grid(), 1, device="cirrus")


def test_the_devices_have_the_same_parameters_and_numbers_of_their_own() -> None:
    first, second = depth_scan.DEVICES.values()
    assert list(depth_scan.DEVICES) == ["research", "plex"]
    assert set(first) == set(second)
    assert all(np.shape(first[name]) == np.shape(second[name]) for name in first)
    assert depth_scan.parameters({"far": 1.0}, "plex") == {**second, "far": 1.0}


def test_the_command_writes_scans_of_the_second_device(tmp_path: Path) -> None:
    """The labels are those of the moved truth, and the README says which device it is."""
    eye = eye_in_depth()
    (tmp_path / "networks").mkdir()
    interchange.save(tmp_path / "networks" / "eye_7", *eye)
    asked = [str(tmp_path / "networks"), str(tmp_path / "scans"), "--a-scans", "64"]
    result = CliRunner().invoke(depth_scan.main, [*asked, "--device", "plex"])
    assert result.exit_code == 0, result.output
    text = (tmp_path / "scans" / "README.md").read_text(encoding="utf-8")
    assert "PLEX Elite 9000" in text and "CC BY 4.0" in text and "1040 nm" not in text
    field = eye[2]["field"]
    drawn = truth.volume(*eye, tuple(field["centre"]), field["side"], 64)
    moved = depth_scan.at_the_depths_of_the_device(drawn, eye[3])
    with np.load(tmp_path / "scans" / "eye_7_scan0.npz") as held:
        assert np.array_equal(held["vessel"], moved["vessel"])
        assert not np.array_equal(held["vessel"], drawn["vessel"])


@pytest.mark.parametrize("seed", [-1, 1.0, True, "1"])
def test_a_seed_that_is_no_whole_number_is_refused(seed: Any) -> None:
    with pytest.raises(ValueError, match="seed"):
        depth_scan.scan(planted(), grid(), seed)


def test_the_command_writes_a_scan_and_its_labels_for_every_network(tmp_path: Path) -> None:
    """The files hold the arrays that the README lists, the labels are those of the truth on
    the same grid, and a directory that holds something is left alone."""
    eye = eye_in_depth()
    tables = eye
    networks, out = tmp_path / "networks", tmp_path / "scans"
    networks.mkdir()
    interchange.save(networks / "eye_7", *tables)
    asked = [str(networks), str(out), "--scans", "2", "--seed", "4", "--a-scans", "100"]
    result = CliRunner().invoke(depth_scan.main, asked)
    assert result.exit_code == 0, result.output
    assert sorted(path.name for path in out.iterdir()) == [
        "README.md",
        "eye_7_scan4.npz",
        "eye_7_scan5.npz",
    ]
    text = (out / "README.md").read_text(encoding="utf-8")
    field = eye[2]["field"]
    drawn = truth.volume(*tables, tuple(field["centre"]), field["side"], 100)
    with np.load(out / "eye_7_scan4.npz") as held:
        assert set(held.files) == set(depth_scan.ARRAYS)
        assert all(f"| `{name}` |" in text for name in held.files)
        for name in ("vessel", "kind", "bed", "origin_mm", "step_mm"):
            assert np.array_equal(held[name], drawn[name])
        np.testing.assert_allclose(
            held["lumen"] / 255, drawn["lumen"] / truth.UNITS, atol=0.003
        )
        assert held["flow"].shape == held["copy"].shape == drawn["lumen"].shape
        assert np.isfinite(held["flow"]).all() and held["flow"].min() >= 0
    again = CliRunner().invoke(depth_scan.main, asked)
    assert again.exit_code != 0 and "not empty" in again.output
    empty = CliRunner().invoke(depth_scan.main, [str(tmp_path), str(tmp_path / "o")])
    assert empty.exit_code != 0 and "holds no network" in empty.output


def test_the_numbers_of_an_eye_in_depth_are_those_of_the_readme_and_change_the_eye() -> None:
    """The lines of YAML in README.rst are the numbers of the module; the models of the layers
    and of the beds take them, and each is another than the package has."""
    text = (Path(__file__).parents[1] / "README.rst").read_text(encoding="utf-8")
    block = text.split("eye that was read so::\n", 1)[1].split("\n::\n", 1)[0]
    assert yaml.safe_load(block) == depth_scan.IN_DEPTH
    in_force = {
        "layers": layers.parameters(
            {**layers.SIDE_TREE_LAYERS, **depth_scan.IN_DEPTH["layers"]}
        ),
        "capillaries": bed_params.parameters(depth_scan.IN_DEPTH["capillaries"]),
    }
    # what a data set takes where nothing is said: its deepest bed is an eye's own
    of_the_package = {
        "layers": layers.LAYER_PARAMS,
        "capillaries": {**bed_params.PARAMS, "deep_eyes_differ": 1},
    }
    for section, numbers in depth_scan.IN_DEPTH.items():
        for name, value in numbers.items():
            assert np.array_equal(in_force[section][name], value), name
            assert not np.array_equal(of_the_package[section][name], value), name
