"""The surfaces of a retina as the OCTA instrument reads them, and the bounds of a slab.

The layer grid of these tests is made by hand, in the form of the layer file of a
network: eleven surfaces in mm as float32 on a grid of 20 um, with a pit in which the
inner layers thin to nearly nothing and a place where the inner surface rises above the
layer model. What the surfaces have to return is computed here a second time from the
arrays, with code of the tests' own. Four tests use more: three make their grid from the
layer model of the package, as a build of the package makes the layer grid of a network,
and one reads the layer files of two test eyes from the cache directory, where they
are, and holds numbers that were measured on them with other code.
"""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pytest
from octa_helpers import with_tissue_between

from vivarium_eye_vessels.octa.presets import PRESETS, Noise, SlabRule
from vivarium_eye_vessels.octa.surfaces import (
    SURFACES,
    Surfaces,
    flat,
    from_layer_grid,
    slab_bounds,
)
from vivarium_eye_vessels.retina import interchange, layers, plexus
from vivarium_eye_vessels.vnv import reference_data

# Name of a surface and the array of the layer file that holds it, from the inside.
ARRAYS = {
    "ILM": "z_ilm",
    "NFL_GCL": "z_nfl_gcl",
    "GCL_IPL": "z_gcl_ipl",
    "IPL_INL": "z_ipl_inl",
    "INL_OPL": "z_inl_opl",
    "OPL_ONL": "z_opl_onl",
    "HFL_ONL": "z_hfl_onl",
    "ELM": "z_elm",
    "EZ": "z_ez",
    "RPE": "z_rpe",
    "BM": "z_bm",
}
NEEDED = ["z_ilm", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe", "z_bm"]
NOT_NEEDED = ["z_nfl_gcl", "z_gcl_ipl", "z_hfl_onl", "z_elm", "z_ez"]
# A flat retina, um: the cut on which networks without a layer file are rendered.
FLAT_UM = {
    "ILM": 0.0,
    "NFL_GCL": 30.0,
    "GCL_IPL": 62.0,
    "IPL_INL": 111.0,
    "INL_OPL": 130.0,
    "OPL_ONL": 181.0,
    "HFL_ONL": 230.0,
    "ELM": 270.0,
    "EZ": 290.0,
    "RPE": 310.0,
    "BM": 330.0,
}
STEP = 0.02


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway, because the
    tests of the simulation are collected with these; this file run alone is no other."""
    with np.errstate(all="raise"):
        yield


def hand_made_grid() -> Dict[str, np.ndarray]:
    """A layer grid of 13 x 9 points about the origin, as the layer file of a network
    has it: the inner layers thin to a twentieth in a pit of 30 um about the origin,
    every surface wobbles a little, and the inner surface rises 8 um above the layer
    model at one place."""
    x = -0.12 + STEP * np.arange(13)
    y = -0.08 + STEP * np.arange(9)
    xx, yy = np.meshgrid(x, y)
    thinned = 0.05 + 0.95 * np.clip((np.hypot(xx, yy) - 0.03) / 0.07, 0.0, 1.0)
    grid: Dict[str, np.ndarray] = {"x": x, "y": y}
    for number, (name, array) in enumerate(ARRAYS.items()):
        wobble = 0.4 * np.sin(40.0 * xx + number) * np.cos(55.0 * yy - number)
        if name == "ILM":
            depth_um = -8.0 * np.exp(-((xx - 0.06) ** 2 + (yy - 0.02) ** 2) / 0.02**2)
        elif FLAT_UM[name] <= FLAT_UM["OPL_ONL"]:
            depth_um = FLAT_UM[name] * thinned + wobble
        else:
            outer = FLAT_UM[name] - FLAT_UM["OPL_ONL"]
            depth_um = FLAT_UM["OPL_ONL"] * thinned + outer + wobble
        # Far from the place where the inner surface rises, its height is too small for
        # a 32-bit number and becomes nothing, also where numpy is set to raise for that,
        # as it is in a process that has imported Vivarium.
        with np.errstate(under="ignore"):
            grid[array] = (depth_um / 1000.0).astype(np.float32)
    return grid


def in_um(grid: Dict[str, np.ndarray], array: str) -> np.ndarray:
    """An array of a layer grid as the depths that the surfaces have to return."""
    return 1000.0 * grid[array].astype(np.float64)


def bilinear(grid: Dict[str, np.ndarray], array: str, x: float, y: float) -> float:
    """A surface of a layer grid at one place, um: along x between the two grid points
    on either side, on the two grid lines below and above the place, then along y."""
    rows = [np.interp(x, grid["x"], row) for row in in_um(grid, array)]
    return float(np.interp(y, grid["y"], rows))


def places_inside(grid: Dict[str, np.ndarray], count: int) -> Tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(7)
    x = rng.uniform(grid["x"][0], grid["x"][-1], count)
    y = rng.uniform(grid["y"][0], grid["y"][-1], count)
    return x, y


# ----------------------------------------------------------------------------
# the names
# ----------------------------------------------------------------------------
def test_the_surfaces_are_those_of_a_layer_file_and_the_two_of_the_zeiss_rule() -> None:
    assert SURFACES == (*ARRAYS, "ZEISS_OPL", "ZEISS_IPL")
    # the layer file of a network holds the first eleven, in this order
    assert tuple(ARRAYS.values()) == interchange.SURFACES
    assert tuple(f"z_{name.lower()}" for name in SURFACES[:11]) == interchange.SURFACES
    assert sorted(NEEDED + NOT_NEEDED) == sorted(interchange.SURFACES)


# ----------------------------------------------------------------------------
# a layer grid
# ----------------------------------------------------------------------------
def test_at_the_grid_points_a_surface_has_the_depth_of_the_file() -> None:
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    xx, yy = np.meshgrid(grid["x"], grid["y"])

    for name, array in ARRAYS.items():
        depth = made.boundary(name, xx, yy)
        assert depth.dtype == np.float64 and depth.shape == (9, 13)
        assert np.array_equal(depth, in_um(grid, array)), name
        # the same with coordinates that broadcast, and one place at a time
        assert np.array_equal(made.boundary(name, grid["x"], grid["y"][:, None]), depth)
        for row, column in ((0, 0), (8, 12), (0, 12), (8, 0), (4, 6), (3, 11)):
            single = made.boundary(name, grid["x"][column], grid["y"][row])
            assert isinstance(single, np.ndarray) and single.shape == ()
            assert float(single) == in_um(grid, array)[row, column]
    assert made.boundary("ILM", xx, yy).min() == pytest.approx(-8.0, abs=0.01)

    # to the last digit, also where neighbouring depths differ by orders of magnitude
    rng = np.random.default_rng(5)
    for array in ("z_ilm", "z_rpe"):
        grid[array] = -(10.0 ** rng.uniform(-12.0, -2.0, (9, 13))).astype(np.float32)
    made = from_layer_grid(grid)
    assert np.array_equal(made.boundary("ILM", xx, yy), in_um(grid, "z_ilm"))
    assert np.array_equal(made.boundary("RPE", xx, yy), in_um(grid, "z_rpe"))


def test_between_the_grid_points_a_surface_is_bilinear() -> None:
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    x, y = places_inside(grid, 400)

    for name, array in ARRAYS.items():
        expected = [bilinear(grid, array, *place) for place in zip(x, y)]
        assert made.boundary(name, x, y) == pytest.approx(expected, abs=1e-9), name

    # in the middle of a grid cell the mean of its four corners, on a grid line the
    # mean of the two points beside the place
    depth = in_um(grid, "z_ipl_inl")
    middle_x = 0.5 * (grid["x"][:-1] + grid["x"][1:])
    middle_y = 0.5 * (grid["y"][:-1] + grid["y"][1:])
    corners = depth[:-1, :-1] + depth[:-1, 1:] + depth[1:, :-1] + depth[1:, 1:]
    in_cells = made.boundary("IPL_INL", middle_x, middle_y[:, None])
    on_lines = made.boundary("IPL_INL", middle_x, grid["y"][:, None])
    assert in_cells == pytest.approx(corners / 4.0, abs=1e-9)
    assert on_lines == pytest.approx(0.5 * (depth[:, :-1] + depth[:, 1:]), abs=1e-9)
    # which is not what the surface of the test is there
    assert np.abs(in_cells - made.boundary("IPL_INL", middle_x[:1], middle_y[:1])).max() > 1.0


def test_a_surface_that_is_a_plane_is_returned_as_the_plane() -> None:
    grid = hand_made_grid()
    xx, yy = np.meshgrid(grid["x"], grid["y"])
    grid["z_rpe"] = (0.31 + 0.2 * xx - 0.1 * yy).astype(np.float32)
    x, y = places_inside(grid, 300)

    depth = from_layer_grid(grid).boundary("RPE", x, y)

    # to the rounding of a number of the type float32 in mm
    assert depth == pytest.approx(310.0 + 200.0 * x - 100.0 * y, abs=1e-4)


@pytest.mark.parametrize("array", NEEDED)
def test_a_grid_without_an_array_that_the_instrument_needs_is_refused_by_name(
    array: str,
) -> None:
    grid = hand_made_grid()
    del grid[array]

    with pytest.raises(ValueError, match=rf"The layer grid lacks \['{array}'\]") as refusal:
        from_layer_grid(grid)

    # and the message says what is read
    for needed in ("x", "y", *NEEDED):
        assert repr(needed) in str(refusal.value)


def test_a_layer_file_of_before_the_inner_surface_is_refused() -> None:
    old = hand_made_grid()
    for array in ("z_ilm", "z_bm", "z_hfl_onl", "z_elm", "z_ez"):
        del old[array]

    with pytest.raises(ValueError, match=r"lacks \['z_ilm', 'z_bm'\].*Bruch's membrane"):
        from_layer_grid(old)

    for axis in ("x", "y"):
        without = hand_made_grid()
        del without[axis]
        with pytest.raises(ValueError, match=rf"The layer grid lacks \['{axis}'\]"):
            from_layer_grid(without)
    for no_grid in (None, [], "eye_layers.npz", np.zeros((3, 3))):
        with pytest.raises(ValueError, match="A layer grid is a dict of arrays"):
            from_layer_grid(no_grid)


def test_the_surfaces_that_the_instrument_does_not_read_may_be_missing() -> None:
    grid = hand_made_grid()
    for array in NOT_NEEDED:
        del grid[array]
    grid["z_another"] = np.zeros((9, 13), dtype=np.float32)
    grid["note"] = np.array("of the maker")

    made = from_layer_grid(grid)

    assert made.describe()["surfaces"] == [
        "ILM",
        "IPL_INL",
        "INL_OPL",
        "OPL_ONL",
        "RPE",
        "BM",
        "ZEISS_OPL",
        "ZEISS_IPL",
    ]
    at_a_grid_point = made.boundary("OPL_ONL", grid["x"][11], grid["y"][7])
    assert float(at_a_grid_point) == in_um(grid, "z_opl_onl")[7, 11]
    for name in ("NFL_GCL", "GCL_IPL", "HFL_ONL", "ELM", "EZ"):
        with pytest.raises(ValueError, match=f"These surfaces have no '{name}'; they have"):
            made.boundary(name, 0.0, 0.0)


def test_a_surface_that_is_not_finite_somewhere_is_refused() -> None:
    for array in ("z_ilm", "z_opl_onl", "z_ez"):
        for value in (np.nan, np.inf, -np.inf):
            grid = hand_made_grid()
            grid[array][2, 5] = value
            grid[array][8, 0] = value
            with pytest.raises(
                ValueError, match=f"'{array}' of the layer grid is not finite at 2 of its 117"
            ):
                from_layer_grid(grid)
    grid = hand_made_grid()
    grid["x"][3] = np.nan
    with pytest.raises(
        ValueError, match="'x' of the layer grid is not finite at 1 of its 13"
    ):
        from_layer_grid(grid)


def test_a_grid_whose_arrays_do_not_fit_is_refused() -> None:
    def refused(message: str, **changed: Any) -> None:
        grid = {**hand_made_grid(), **changed}
        with pytest.raises(ValueError, match=message):
            from_layer_grid(grid)

    grid = hand_made_grid()
    # a surface of another shape than the grid
    refused(
        r"'z_rpe' of the layer grid has the shape \(13, 9\); a surface has the shape "
        r"\(9, 13\)",
        z_rpe=grid["z_rpe"].T,
    )
    refused("'z_ilm' of the layer grid has the shape", z_ilm=grid["z_ilm"][:, :-1])
    refused("'z_bm' of the layer grid has the shape", z_bm=grid["z_bm"].ravel())
    refused("'z_ez' of the layer grid has the shape", z_ez=grid["z_ez"][1:])
    # coordinates that do not rise
    refused("'x' of the layer grid.* each greater than the one before", x=grid["x"][::-1])
    refused("'y' of the layer grid", y=np.repeat(grid["y"][:1], 9))
    refused("'x' of the layer grid", x=np.array([0.0]), **{a: grid[a][:, :1] for a in NEEDED})
    refused("'y' of the layer grid, of the shape", y=np.stack([grid["y"], grid["y"]]))
    # what is no array of numbers
    refused("'z_ilm' of the layer grid is of the type", z_ilm=grid["z_ilm"].astype(str))
    refused("'z_rpe' of the layer grid is of the type bool", z_rpe=grid["z_rpe"] > 0)
    refused("'x' of the layer grid is of the type", x=np.array(list("abcdefghijklm")))
    refused("'z_bm' of the layer grid is of the type", z_bm=None)


def test_whole_numbers_and_other_floats_are_read_as_well() -> None:
    grid = hand_made_grid()
    grid["z_ilm"] = np.zeros((9, 13), dtype=np.int16)
    grid["z_bm"] = grid["z_bm"].astype(np.float64)
    grid["x"] = [float(value) for value in grid["x"]]

    made = from_layer_grid(grid)

    assert np.array_equal(made.boundary("ILM", 0.03, 0.01), 0.0)
    assert float(made.boundary("BM", grid["x"][8], grid["y"][3])) == in_um(grid, "z_bm")[3, 8]


def test_a_layer_file_is_read_as_numpy_opens_it(tmp_path: Path) -> None:
    grid = hand_made_grid()
    np.savez_compressed(tmp_path / "eye_layers.npz", **grid)

    with np.load(tmp_path / "eye_layers.npz", allow_pickle=False) as arrays:
        made = from_layer_grid(arrays)

    # the surfaces hold the depths, not the file
    assert made.describe() == from_layer_grid(grid).describe()
    x, y = places_inside(grid, 20)
    assert np.array_equal(
        made.boundary("INL_OPL", x, y), from_layer_grid(grid).boundary("INL_OPL", x, y)
    )


def test_a_place_outside_the_grid_has_no_depth() -> None:
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    left, right, low, high = grid["x"][0], grid["x"][-1], grid["y"][0], grid["y"][-1]

    with pytest.raises(
        ValueError, match="1 of 1 places lie outside it, the first at x = 0.5"
    ):
        made.boundary("IPL_INL", 0.5, 0.0)
    with pytest.raises(ValueError, match=r"from y = -0.08 to 0.08\d* mm; 2 of 3 places"):
        made.boundary("IPL_INL", [0.0, 0.0, 0.0], [-0.0801, 0.0, 0.09])
    with pytest.raises(ValueError, match="lie outside it"):
        made.boundary("ZEISS_IPL", left - 0.001, 0.0)
    for nowhere in (np.nan, np.inf, -np.inf):
        with pytest.raises(ValueError, match="lie outside it"):
            made.boundary("ILM", nowhere, 0.0)
        with pytest.raises(ValueError, match="lie outside it"):
            made.boundary("ILM", 0.0, nowhere)

    # the edge belongs to the grid, and so does what rounding makes of a place on it
    on_the_edge = made.boundary("RPE", [left, right, left, right], [low, low, high, high])
    corners = in_um(grid, "z_rpe")[[0, 0, 8, 8], [0, 12, 0, 12]]
    assert np.array_equal(on_the_edge, corners)
    just_outside = made.boundary(
        "RPE", [left - 1e-9, right + 1e-9, left, right], [low, low - 1e-9, high + 1e-9, high]
    )
    assert np.array_equal(just_outside, corners)


def test_the_surfaces_keep_a_copy_and_leave_what_they_are_given_alone() -> None:
    grid = hand_made_grid()
    before = {array: values.copy() for array, values in grid.items()}
    made = from_layer_grid(grid)
    x, y = places_inside(grid, 50)
    first = {name: made.boundary(name, x, y) for name in SURFACES}
    description = made.describe()

    for array, values in grid.items():
        assert np.array_equal(values, before[array]) and values.dtype == before[array].dtype
        assert values.flags.writeable
    # neither a change to the arrays nor one to a result reaches the surfaces
    for array in ARRAYS.values():
        grid[array] += 0.05
    grid["x"] += 1.0
    for depth in first.values():
        depth += 1000.0
    for name in SURFACES:
        assert np.array_equal(made.boundary(name, x, y) + 1000.0, first[name]), name
    assert made.describe() == description


# ----------------------------------------------------------------------------
# flat surfaces
# ----------------------------------------------------------------------------
def test_flat_surfaces_have_their_constants_at_every_place() -> None:
    made = flat(FLAT_UM)
    xx, yy = np.meshgrid(np.linspace(-9.0, 9.0, 7), np.linspace(-3.0, 30.0, 5))

    for name, depth_um in FLAT_UM.items():
        depth = made.boundary(name, xx, yy)
        assert depth.shape == (5, 7) and depth.dtype == np.float64
        assert np.array_equal(depth, np.full((5, 7), depth_um))
        single = made.boundary(name, 1e6, -1e6)
        assert isinstance(single, np.ndarray) and single.shape == () and single == depth_um
        assert made.boundary(name, np.zeros(3), 0.0).shape == (3,)
        assert made.boundary(name, np.zeros((2, 1)), np.zeros(3)).shape == (2, 3)
    # a result is the caller's own
    made.boundary("RPE", xx, yy)[:] = 0.0
    assert np.array_equal(made.boundary("RPE", xx, yy), np.full((5, 7), 310.0))


def test_flat_surfaces_have_the_surfaces_that_they_are_given() -> None:
    made = flat({"OPL_ONL": 181, "ILM": np.float32(-2.5), "IPL_INL": np.int64(111)})

    assert made.describe()["surfaces"] == ["ILM", "IPL_INL", "OPL_ONL"]
    assert float(made.boundary("ILM", 0.0, 0.0)) == -2.5
    assert float(made.boundary("IPL_INL", 0.0, 0.0)) == 111.0
    for name in ("RPE", "BM", "NFL_GCL"):
        with pytest.raises(ValueError, match=f"These surfaces have no '{name}'; they have"):
            made.boundary(name, 0.0, 0.0)
    for name, needed in (("ZEISS_OPL", "'RPE'"), ("ZEISS_IPL", "'ILM' and 'RPE'")):
        with pytest.raises(
            ValueError, match=f"have no '{name}', which follows from {needed}; they have"
        ):
            made.boundary(name, 0.0, 0.0)
    # the outer plexiform surface of the Zeiss rule follows from the pigment epithelium
    # alone, and the inner plexiform one is counted from the inner surface: without an
    # inner surface there is none
    outer_alone = flat({"RPE": 310.0})
    assert outer_alone.describe()["surfaces"] == ["RPE", "ZEISS_OPL"]
    assert float(outer_alone.boundary("ZEISS_OPL", 0.0, 0.0)) == 200.0
    with pytest.raises(
        ValueError,
        match=r"have no 'ZEISS_IPL', which follows from 'ILM' and 'RPE'; they have: "
        r"\['RPE', 'ZEISS_OPL'\]",
    ):
        outer_alone.boundary("ZEISS_IPL", 0.0, 0.0)
    both = flat({"RPE": 310.0, "ILM": 0.0})
    assert both.describe()["surfaces"] == ["ILM", "RPE", "ZEISS_OPL", "ZEISS_IPL"]


@pytest.mark.parametrize(
    "depths, message",
    [
        ({"ILM": 0.0, "IPL": 111.0}, r"cannot be given \['IPL'\]; a depth is given for"),
        ({"ilm": 0.0}, r"cannot be given \['ilm'\]"),
        ({"z_ilm": 0.0}, r"cannot be given \['z_ilm'\]"),
        ({"RPE": 310.0, "ZEISS_OPL": 200.0}, r"\['ZEISS_OPL'\] follow from 'RPE'"),
        (
            {"ZEISS_IPL": 140.0},
            r"cannot be given \['ZEISS_IPL'\].*\['ZEISS_IPL'\] follow from 'ILM' and 'RPE'",
        ),
        (
            {"ZEISS_IPL": 140.0, "ZEISS_OPL": 200.0},
            r"\['ZEISS_IPL', 'ZEISS_OPL'\] follow from 'ILM' and 'RPE' and are not given",
        ),
        ({0: 0.0}, r"cannot be given \[0\]"),
        ({"ILM": "0"}, "depth of the surface 'ILM' is a finite number of um; got '0'"),
        ({"ILM": None}, "depth of the surface 'ILM' is a finite number of um; got None"),
        ({"ILM": True}, "depth of the surface 'ILM' is a finite number of um; got True"),
        ({"ILM": 0.0, "RPE": np.nan}, "depth of the surface 'RPE' is a finite number"),
        ({"BM": np.inf}, "depth of the surface 'BM' is a finite number of um; got inf"),
        ({"BM": [330.0]}, "depth of the surface 'BM' is a finite number"),
        ({"BM": np.array([330.0, 331.0])}, "depth of the surface 'BM' is a finite number"),
        ({}, "Flat surfaces are made of a dict"),
        (None, "Flat surfaces are made of a dict"),
        (181.0, "Flat surfaces are made of a dict"),
        ([("ILM", 0.0)], "Flat surfaces are made of a dict"),
    ],
)
def test_flat_refuses_what_is_no_depth_of_a_surface(depths: Any, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        flat(depths)


@pytest.mark.parametrize(
    "name", ["IPL", "ipl_inl", "z_ilm", "ILM ", "", None, 3, ("ILM", 0.0)]
)
def test_a_name_that_is_no_surface_is_refused(name: Any) -> None:
    for made in (flat(FLAT_UM), from_layer_grid(hand_made_grid())):
        with pytest.raises(
            ValueError, match="Unknown surface .*surfaces.SURFACES has"
        ) as refusal:
            made.boundary(name, 0.0, 0.0)
        assert repr(name) in str(refusal.value)
        for known in SURFACES:
            assert repr(known) in str(refusal.value)


# ----------------------------------------------------------------------------
# the surfaces of the Zeiss rule, and the bounds of a slab
# ----------------------------------------------------------------------------
def test_the_two_surfaces_of_the_zeiss_rule_follow_from_two_surfaces_of_the_file() -> None:
    """The outer plexiform surface of the rule lies 110 um above the surface fitted to
    the pigment epithelium, and the inner plexiform one below the inner surface by 0.7
    of the thickness from the inner surface to the outer plexiform one."""
    grid = hand_made_grid()
    x, y = places_inside(grid, 200)

    for made in (from_layer_grid(grid), flat(FLAT_UM), flat({"RPE": 287.5, "ILM": -12.5})):
        inner = made.boundary("ILM", x, y)
        rpe = made.boundary("RPE", x, y)
        zeiss_opl = made.boundary("ZEISS_OPL", x, y)
        zeiss_ipl = made.boundary("ZEISS_IPL", x, y)
        assert np.array_equal(zeiss_opl, rpe - 110.0)
        assert np.array_equal(zeiss_ipl, inner + 0.7 * (zeiss_opl - inner))
        assert zeiss_ipl.shape == rpe.shape == (200,)
    assert float(flat(FLAT_UM).boundary("ZEISS_OPL", 0.0, 0.0)) == 200.0
    assert float(flat(FLAT_UM).boundary("ZEISS_IPL", 0.0, 0.0)) == pytest.approx(140.0)


def test_the_share_of_the_zeiss_rule_is_counted_from_the_inner_surface() -> None:
    """Where the inner surface does not lie at depth 0, the cut between the superficial
    and the deep slab of a PLEX Elite preset is not 0.7 of the depth of the outer
    plexiform surface of the rule: it parts the tissue between the inner surface and that
    surface 7 to 3, wherever the inner surface lies."""
    # worked out by hand: the inner surface 20 um above the layer model and the surface
    # of the pigment epithelium at 310 um put the outer plexiform surface at 200 um, 220
    # um below the inner surface, and the cut 154 um below the inner surface
    lifted = flat({"ILM": -20.0, "RPE": 310.0})
    assert float(lifted.boundary("ZEISS_OPL", 0.0, 0.0)) == 200.0
    assert float(lifted.boundary("ZEISS_IPL", 0.0, 0.0)) == pytest.approx(134.0, abs=1e-9)
    for name in ("plex_3mm", "plex_6mm"):
        slabs = PRESETS[name].slabs
        top, cut = (float(bound) for bound in slab_bounds(lifted, slabs["superficial"], 0, 0))
        again, bottom = (float(bound) for bound in slab_bounds(lifted, slabs["deep"], 0, 0))
        assert (top, bottom) == (-20.0, 200.0) and cut == again
        assert cut - top == pytest.approx(154.0, abs=1e-9)
        assert bottom - cut == pytest.approx(66.0, abs=1e-9)
        # the noise zones of the preset are cut where its slabs are
        assert (
            PRESETS[name].noise[0].bottom == PRESETS[name].noise[1].top == ("ZEISS_IPL", 0.0)
        )
    # 0.7 of the depth of the outer plexiform surface, which the cut is where the inner
    # surface lies at 0, is 6 um deeper here: three tenths of the 20 um
    assert 0.7 * 200.0 - float(lifted.boundary("ZEISS_IPL", 0.0, 0.0)) == pytest.approx(6.0)

    # on a layer grid: at the grid point of the hand-made grid where the inner surface
    # rises most above the layer model, and at every place between its points
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    highest = np.unravel_index(np.argmin(grid["z_ilm"]), grid["z_ilm"].shape)
    at = (grid["x"][highest[1]], grid["y"][highest[0]])
    inner = in_um(grid, "z_ilm")[highest]
    outer = in_um(grid, "z_rpe")[highest] - 110.0
    assert inner < -7.0
    assert float(made.boundary("ZEISS_IPL", *at)) == inner + 0.7 * (outer - inner)
    assert float(made.boundary("ZEISS_IPL", *at)) < 0.7 * outer - 2.0
    x, y = places_inside(grid, 500)
    inner, outer = made.boundary("ILM", x, y), made.boundary("ZEISS_OPL", x, y)
    cut = made.boundary("ZEISS_IPL", x, y)
    assert np.allclose(cut - inner, 0.7 * (outer - inner), rtol=0, atol=1e-9)
    # at the places where the inner surface is lifted the cut lies higher than 0.7 of
    # the depth of the outer plexiform surface, by three tenths of the lift, and at the
    # others it is that number
    assert np.allclose(0.7 * outer - cut, -0.3 * inner, rtol=0, atol=1e-9)
    lifted_here = inner < -0.01
    assert 0 < lifted_here.sum() < 500
    assert (cut[lifted_here] < 0.7 * outer[lifted_here]).all()


@pytest.mark.parametrize("name", list(PRESETS))
def test_the_bottom_of_a_slab_lies_at_or_below_its_top_everywhere(name: str) -> None:
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    xx, yy = np.meshgrid(grid["x"], grid["y"])
    x, y = places_inside(grid, 500)

    for slab, rule in PRESETS[name].slabs.items():
        top, bottom = slab_bounds(made, rule, x, y)
        assert top.shape == bottom.shape == (500,)
        assert (bottom >= top).all(), slab
        # by the rule, but for the places where the rule would turn the slab over
        ruled_top = made.boundary(rule.top[0], x, y) + rule.top[1]
        ruled_bottom = made.boundary(rule.bottom[0], x, y) + rule.bottom[1]
        assert np.array_equal(top, ruled_top)
        assert np.array_equal(bottom, np.where(ruled_bottom < ruled_top, top, ruled_bottom))

        on_grid_top, on_grid_bottom = slab_bounds(made, rule, xx, yy)
        assert on_grid_top.shape == on_grid_bottom.shape == (9, 13)
        assert (on_grid_bottom >= on_grid_top).all()

    if not name.startswith("plex"):
        # in the pit of this grid the cut of AngioVue lies above the inner surface: the
        # superficial slab has no thickness there, and the deep one begins above it
        pit = (grid["x"][6], grid["y"][4])
        inner_surface = in_um(grid, "z_ilm")[4, 6]
        cut = in_um(grid, "z_ipl_inl")[4, 6] - 9.0
        assert cut < inner_surface
        top, bottom = slab_bounds(made, PRESETS[name].slabs["superficial"], *pit)
        assert top == bottom == inner_surface
        top, bottom = slab_bounds(made, PRESETS[name].slabs["deep"], *pit)
        assert top == cut and bottom == in_um(grid, "z_opl_onl")[4, 6] + 9.0
        top, bottom = slab_bounds(made, PRESETS[name].slabs["superficial"], x, y)
        assert 0 < (bottom == top).sum() < 500


def test_where_a_rule_would_turn_a_slab_over_the_slab_has_no_thickness() -> None:
    # a retina so thin that every cut lies above the surface that it is counted from
    thin = flat({"ILM": 0.0, "IPL_INL": 5.0, "INL_OPL": 6.0, "OPL_ONL": 8.0, "RPE": 100.0})

    def bounds(name: str, slab: str) -> Tuple[float, float]:
        top, bottom = slab_bounds(thin, PRESETS[name].slabs[slab], 0.3, -0.2)
        return float(top), float(bottom)

    for name in ("angiovue_3mm", "angiovue_6mm_hd", "triton_3mm", "triton_6mm"):
        assert bounds(name, "superficial") == (0.0, 0.0)
        assert bounds(name, "deep") == (-4.0, 17.0)
        assert bounds(name, "all") == (0.0, 17.0)
    for name in ("plex_3mm", "plex_6mm"):
        # the two surfaces of the Zeiss rule lie at -10 and at -7 um
        assert bounds(name, "superficial") == (0.0, 0.0)
        top, bottom = bounds(name, "deep")
        assert top == bottom == pytest.approx(-7.0)
        assert bounds(name, "all") == (0.0, 0.0)
        assert bounds(name, "retina") == (0.0, 100.0)


@pytest.mark.parametrize("name", list(PRESETS))
def test_a_slab_from_the_inner_surface_begins_at_the_inner_surface_of_the_file(
    name: str,
) -> None:
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    xx, yy = np.meshgrid(grid["x"], grid["y"])
    from_the_top = [
        slab for slab, rule in PRESETS[name].slabs.items() if rule.top[0] == "ILM"
    ]

    assert from_the_top == [slab for slab in PRESETS[name].slabs if slab != "deep"]
    for slab in from_the_top:
        top, _ = slab_bounds(made, PRESETS[name].slabs[slab], xx, yy)
        assert np.array_equal(top, in_um(grid, "z_ilm"))
        # which is not the inner limiting membrane of the layer model everywhere
        assert top.min() < -7.0 and top.max() == pytest.approx(0.0, abs=1e-6)


def test_the_cuts_of_the_six_presets_in_a_flat_retina() -> None:
    made = flat(FLAT_UM)

    def bounds(rule: SlabRule) -> Tuple[float, float]:
        top, bottom = slab_bounds(made, rule, np.zeros(3), np.zeros(3))
        assert np.ptp(top) == 0.0 and np.ptp(bottom) == 0.0
        return float(top[0]), float(bottom[0])

    for name in ("angiovue_3mm", "angiovue_6mm_hd", "triton_3mm", "triton_6mm"):
        slabs = PRESETS[name].slabs
        assert bounds(slabs["superficial"]) == (0.0, 102.0)
        assert bounds(slabs["deep"]) == (102.0, 190.0)
        assert bounds(slabs["all"]) == (0.0, 190.0)
    for name in ("plex_3mm", "plex_6mm"):
        slabs = PRESETS[name].slabs
        assert bounds(slabs["superficial"]) == pytest.approx((0.0, 140.0))
        assert bounds(slabs["deep"]) == pytest.approx((140.0, 200.0))
        assert bounds(slabs["all"]) == (0.0, 200.0)
        assert bounds(slabs["retina"]) == (0.0, 310.0)
        assert bounds(slabs["superficial"])[1] == bounds(slabs["deep"])[0]
    # the two slabs into which the deep complex of AngioVue can be split
    assert bounds(SlabRule(("IPL_INL", -9.0), ("INL_OPL", 6.0), True, 1.25)) == (102.0, 136.0)
    assert bounds(SlabRule(("INL_OPL", 6.0), ("OPL_ONL", 9.0), True, 1.25)) == (136.0, 190.0)
    # and the published cut of Topcon, which no preset uses
    topcon = SlabRule(("ILM", 2.6), ("IPL_INL", 15.6), False, 1.0)
    assert bounds(topcon) == pytest.approx((2.6, 126.6))


@pytest.mark.parametrize("name", list(PRESETS))
def test_a_noise_zone_has_the_bounds_of_its_slab(name: str) -> None:
    """The inner zone lies where the superficial slab does and the outer one where the deep
    slab does, also in the preset whose deep slab begins elsewhere than the superficial one
    ends: there the outer zone begins at another depth than the inner one ends."""
    grid = hand_made_grid()
    made = from_layer_grid(grid)
    x, y = places_inside(grid, 100)
    slabs = PRESETS[name].slabs

    bounds = []
    for zone, slab in zip(PRESETS[name].noise, ("superficial", "deep")):
        assert isinstance(zone, Noise)
        bounds.append(slab_bounds(made, zone, x, y))
        for of_zone, of_slab in zip(bounds[-1], slab_bounds(made, slabs[slab], x, y)):
            assert np.array_equal(of_zone, of_slab)
    # a zone that would end above its beginning ends there
    (top, end), (begins, _) = bounds
    assert np.array_equal(end, np.maximum(begins, top)) == (name != "plex_3mm_matched")


def test_two_slabs_with_a_border_each_leave_the_tissue_between_them() -> None:
    """A slab is cut by its own two bounds, whatever the other slabs of its preset are. Where
    one begins below the bottom of another the tissue between them is in neither. In the
    middle of a fovea without inner layers the border of the one lies above the inner
    surface, and that slab has no thickness, while the other begins where its rule puts it:
    everything above it is between the two. In the layers of an eye of the package the deep
    slab of such a preset begins below the superficial one at every place of a field."""
    device = with_tissue_between(PRESETS["plex_3mm"])

    def bounds(made: Surfaces) -> List[float]:
        slabs = [device.slabs[slab] for slab in ("superficial", "deep", "all", "retina")]
        return [
            round(float(bound), 6)
            for rule in slabs
            for bound in slab_bounds(made, rule, 0, 0)
        ]

    assert bounds(flat(FLAT_UM)) == [0.0, 81.0, 130.0, 200.0, 0.0, 200.0, 0.0, 310.0]
    in_the_middle = flat({**FLAT_UM, "IPL_INL": 8.0, "INL_OPL": 10.0, "RPE": 210.0})
    assert bounds(in_the_middle) == [0.0, 0.0, 60.0, 100.0, 0.0, 100.0, 0.0, 210.0]

    _, grid = grid_of_the_layer_model(11)
    xx, yy = np.meshgrid(grid["x"], grid["y"])
    made = from_layer_grid(grid)
    top, end = slab_bounds(made, device.slabs["superficial"], xx, yy)
    beginning, bottom = slab_bounds(made, device.slabs["deep"], xx, yy)
    thin = end == top
    assert (beginning > end).all() and (bottom > beginning).all() and thin.any()
    assert np.hypot(xx, yy)[thin].max() < 0.3


def test_a_slab_between_surfaces_that_are_not_there_is_refused() -> None:
    only_inner = flat({"ILM": 0.0, "IPL_INL": 111.0, "OPL_ONL": 181.0})

    top, bottom = slab_bounds(only_inner, PRESETS["angiovue_3mm"].slabs["deep"], 0.0, 0.0)
    assert (float(top), float(bottom)) == (102.0, 190.0)
    with pytest.raises(
        ValueError, match="have no 'ZEISS_IPL', which follows from 'ILM' and 'RPE'; they"
    ):
        slab_bounds(only_inner, PRESETS["plex_3mm"].slabs["superficial"], 0.0, 0.0)
    with pytest.raises(
        ValueError, match="have no 'ZEISS_OPL', which follows from 'RPE'; they"
    ):
        slab_bounds(only_inner, PRESETS["plex_3mm"].slabs["all"], 0.0, 0.0)
    with pytest.raises(ValueError, match="These surfaces have no 'RPE'"):
        slab_bounds(only_inner, PRESETS["plex_3mm"].slabs["retina"], 0.0, 0.0)


# ----------------------------------------------------------------------------
# the description
# ----------------------------------------------------------------------------
def test_surfaces_describe_themselves_in_plain_values() -> None:
    grid = hand_made_grid()
    on_grid = from_layer_grid(grid).describe()
    level = flat(FLAT_UM).describe()

    for description in (on_grid, level):
        assert json.loads(json.dumps(description, allow_nan=False)) == description
        assert list(description) == ["kind", "surfaces", "depths_um", "grid", "digest"]
        assert description["surfaces"] == list(SURFACES)
        assert list(description["depths_um"]) == list(SURFACES)
        assert re_hex(description["digest"])
    assert on_grid["kind"] == "layer grid" and level["kind"] == "flat"
    assert level["grid"] is None
    assert on_grid["grid"] == {
        "x_mm": [float(grid["x"][0]), float(grid["x"][-1])],
        "y_mm": [float(grid["y"][0]), float(grid["y"][-1])],
        "points": [9, 13],
    }
    for name, array in ARRAYS.items():
        depth = in_um(grid, array)
        assert on_grid["depths_um"][name] == [depth.min(), depth.max()]
        assert level["depths_um"][name] == [FLAT_UM[name], FLAT_UM[name]]
    rpe = in_um(grid, "z_rpe")
    assert on_grid["depths_um"]["ZEISS_OPL"] == [rpe.min() - 110.0, rpe.max() - 110.0]
    assert level["depths_um"]["ZEISS_IPL"] == pytest.approx([140.0, 140.0])


def re_hex(digest: str) -> bool:
    return len(digest) == 64 and set(digest) <= set("0123456789abcdef")


def test_equal_surfaces_have_one_digest_and_others_another() -> None:
    grid = hand_made_grid()
    digests = {from_layer_grid(grid).describe()["digest"]}

    assert from_layer_grid(hand_made_grid()).describe()["digest"] in digests
    assert flat(dict(reversed(FLAT_UM.items()))).describe() == flat(FLAT_UM).describe()

    for array in ("z_ilm", "z_ez", "z_bm"):
        changed = hand_made_grid()
        changed[array][4, 4] += np.float32(1e-6)
        digests.add(from_layer_grid(changed).describe()["digest"])
    moved = hand_made_grid()
    moved["x"] = moved["x"] + 0.02
    digests.add(from_layer_grid(moved).describe()["digest"])
    fewer = hand_made_grid()
    del fewer["z_elm"]
    digests.add(from_layer_grid(fewer).describe()["digest"])
    digests.add(flat(FLAT_UM).describe()["digest"])
    digests.add(flat({**FLAT_UM, "EZ": 291.0}).describe()["digest"])
    digests.add(flat({name: FLAT_UM[name] for name in ("ILM", "RPE")}).describe()["digest"])
    # the same depths under other names are other surfaces
    digests.add(flat({"ILM": FLAT_UM["ILM"], "BM": FLAT_UM["RPE"]}).describe()["digest"])
    renamed = hand_made_grid()
    renamed["z_elm"], renamed["z_ez"] = renamed["z_ez"], renamed["z_elm"]
    digests.add(from_layer_grid(renamed).describe()["digest"])

    # the grid itself, three with one depth changed, one moved, one with a surface
    # less, one with two surfaces exchanged, and four flat ones
    assert len(digests) == 11
    assert isinstance(from_layer_grid(grid), Surfaces) and isinstance(flat(FLAT_UM), Surfaces)


# ----------------------------------------------------------------------------
# the layer model of the package, and the layer files of two test eyes
# ----------------------------------------------------------------------------
def grid_of_the_layer_model(seed: int) -> Tuple[layers.Layers, Dict[str, np.ndarray]]:
    """The layer model of an eye, and its surfaces over field and margin of a scan of 3
    mm at the fovea in steps of 20 um, as a build of the package makes the layer grid of
    a network: the boundaries of the layer model as 32-bit numbers, and the inner
    surface at 0 at every point."""
    model = layers.Layers(seed, plexus.eye_anatomy(seed), plexus.parameters())
    x = y = np.round(-1.9 + STEP * np.arange(191), 6)
    xx, yy = np.meshgrid(x, y)
    grid: Dict[str, np.ndarray] = {"x": x, "y": y, "z_ilm": np.zeros(xx.shape, np.float32)}
    for array, depth_mm in model.boundaries(xx, yy).items():
        grid[array] = depth_mm.astype(np.float32)
    assert list(grid) == list(interchange.GRID_ARRAYS)
    return model, grid


@pytest.mark.parametrize("seed", [1, 11])
def test_where_the_inner_surface_lies_at_0_the_cut_of_the_zeiss_rule_is_what_it_was(
    seed: int,
) -> None:
    """The inner plexiform surface of the Zeiss rule is counted from the inner surface.
    The layer grid of a field that the package builds has its inner surface at depth 0
    at every point, and there the surface is, to the last bit, the 0.7 of the depth of
    the outer plexiform surface that it was while the share was counted from depth 0:
    at the points of the grid and between them, and with it the bounds of every slab
    and of every noise zone of the three PLEX Elite presets, of which one cuts by a border
    of the layers as well."""
    _, grid = grid_of_the_layer_model(seed)
    assert not grid["z_ilm"].any()
    made = from_layer_grid(grid)
    xx, yy = np.meshgrid(grid["x"], grid["y"])
    px, py = np.random.default_rng(seed).uniform(-1.9, 1.9, (2, 20_000))

    for x, y in ((xx, yy), (px, py)):
        inner = made.boundary("ILM", x, y)
        assert inner.tobytes() == np.zeros(inner.shape).tobytes()
        outer = made.boundary("ZEISS_OPL", x, y)
        as_it_was = 0.7 * outer
        assert made.boundary("ZEISS_IPL", x, y).tobytes() == as_it_was.tobytes()
        for name in ("plex_3mm", "plex_6mm", "plex_3mm_matched"):
            rules = {**PRESETS[name].slabs, **dict(enumerate(PRESETS[name].noise))}
            assert len(rules) == 6
            for rule in rules.values():
                depths = {"ILM": inner, "ZEISS_IPL": as_it_was, "ZEISS_OPL": outer}
                depths.update({one: made.boundary(one, x, y) for one in ("RPE", "IPL_INL")})
                (upper, upper_offset), (lower, lower_offset) = rule.top, rule.bottom
                top = depths[upper] + upper_offset
                bottom = np.maximum(depths[lower] + lower_offset, top)
                bounds = slab_bounds(made, rule, x, y)
                assert bounds[0].tobytes() == top.tobytes()
                assert bounds[1].tobytes() == bottom.tobytes()
    # a slab of this rule has a thickness wherever the outer plexiform surface of the
    # rule lies below the inner surface, which in this field is everywhere
    assert (made.boundary("ZEISS_OPL", xx, yy) > 0.0).all()


def test_the_surfaces_of_an_eye_of_the_layer_model_on_the_grid_of_a_layer_file() -> None:
    model, grid = grid_of_the_layer_model(1)

    made = from_layer_grid(grid)

    # between the points of such a grid a surface of the model is a plane to 0.5 um
    rng = np.random.default_rng(3)
    px, py = rng.uniform(-1.9, 1.9, (2, 2000))
    for name, array in ARRAYS.items():
        if name != "ILM":
            exact = 1000.0 * model.boundaries(px, py)[array]
            assert made.boundary(name, px, py) == pytest.approx(exact, abs=0.5), name
    # at the centre of the pit of this eye the superficial slab of AngioVue has no
    # thickness, and outside the pit it is the nerve fibre, the ganglion cell and
    # the inner plexiform layer less 9 um
    superficial = PRESETS["angiovue_3mm"].slabs["superficial"]
    assert 1000.0 * model.boundaries(0.0, 0.0)["z_ipl_inl"] < 9.0
    top, bottom = slab_bounds(made, superficial, 0.0, 0.0)
    assert top == bottom == 0.0
    top, bottom = slab_bounds(made, superficial, px, py)
    inner_plexiform = 1000.0 * model.boundaries(px, py)["z_ipl_inl"]
    assert np.array_equal(top, np.zeros(2000))
    assert bottom == pytest.approx(np.maximum(inner_plexiform - 9.0, 0.0), abs=0.5)
    outside_the_pit = np.hypot(px, py) > 1.0
    assert (bottom - top)[outside_the_pit].min() > 60.0
    # the cut of the Zeiss rule, from the surface that the model gives a device: 0.7 of
    # the way down from the inner surface, which lies at 0 in this grid
    zeiss_cut = 0.7 * (1000.0 * model.boundaries(px, py)["z_rpe"] - 110.0)
    assert made.boundary("ZEISS_IPL", px, py) == pytest.approx(zeiss_cut, abs=0.5)


def cached_layer_grid(eye: str) -> Dict[str, np.ndarray]:
    """The layer file of a test eye from the cache directory, with its surfaces as
    they are; the test is skipped where the file is not cached."""
    path = reference_data.get_cache_dir() / "octa_gate" / f"{eye}_layers.npz"
    if not path.is_file():
        pytest.skip(f"not cached: {path}")
    with np.load(path, allow_pickle=False) as arrays:
        return {name: arrays[name] for name in arrays.files}


@pytest.mark.parametrize(
    "eye, inner_zone_um, zeiss_cut_um, inl_opl_um",
    [("2001_fovea3mm", (29, 58), 121, 98), ("57_fovea3mm", (15, 42), 101, 77)],
)
def test_the_slabs_of_two_test_eyes_on_their_own_layer_files(
    eye: str, inner_zone_um: Tuple[int, int], zeiss_cut_um: int, inl_opl_um: int
) -> None:
    grid = cached_layer_grid(eye)

    # a layer file of before the format had an inner surface and Bruch's membrane
    with pytest.raises(ValueError, match=r"The layer grid lacks \['z_ilm', 'z_bm'\]"):
        from_layer_grid(grid)

    # completed as such a file is completed: its z_rpe is Bruch's membrane, and the
    # surface of a device lies a quarter of 80 um, at the fovea of 89 um, above it
    xx, yy = np.meshgrid(grid["x"], grid["y"])
    above_um = 0.25 * (80.0 + 9.0 * np.exp(-((np.hypot(xx, yy) / 0.5) ** 2)))
    bruch = grid["z_rpe"]
    grid["z_ilm"] = np.zeros_like(bruch)
    grid["z_bm"] = bruch
    grid["z_rpe"] = (bruch.astype(np.float64) - above_um / 1000.0).astype(np.float32)
    made = from_layer_grid(grid)

    def on_the_circle(radius_mm: float) -> Tuple[np.ndarray, np.ndarray]:
        angle = np.linspace(0.0, 2.0 * np.pi, 720, endpoint=False)
        return radius_mm * np.cos(angle), radius_mm * np.sin(angle)

    def thickness(radius_mm: float) -> float:
        superficial = PRESETS["angiovue_3mm"].noise[0]
        top, bottom = slab_bounds(made, superficial, *on_the_circle(radius_mm))
        return float((bottom - top).mean())

    # the inner zone of AngioVue is thin near the fovea and has its 102 um at 1 mm
    assert thickness(0.3) == pytest.approx(inner_zone_um[0], abs=0.6)
    assert thickness(0.5) == pytest.approx(inner_zone_um[1], abs=0.6)
    assert thickness(1.0) == pytest.approx(102.0, abs=1.5)
    # at 0.5 mm the cut of the Zeiss rule lies below the deep bed
    cut = made.boundary("ZEISS_IPL", *on_the_circle(0.5)).mean()
    inl_opl = made.boundary("INL_OPL", *on_the_circle(0.5)).mean()
    assert cut == pytest.approx(zeiss_cut_um, abs=0.6)
    assert inl_opl == pytest.approx(inl_opl_um, abs=0.6)
    assert cut > inl_opl + 20.0
    for name in ("HFL_ONL", "ELM", "EZ"):
        with pytest.raises(ValueError, match=f"These surfaces have no '{name}'"):
            made.boundary(name, 0.0, 0.0)
