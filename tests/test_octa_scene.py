"""The scene of the OCTA instrument: what is refused, the grids and the depth axis, the
cells, the slabs, the flow weights, counts and notes, what a scene keeps, the roles of
the exchange format, and networks from before the exchange format had a version.

The networks of these tests are made by ``octa_helpers``, which the tests of the
acquisition share: straight level vessels, as the tables and the description that the
instrument reads, in a field of 1 mm that a small pattern of 100 A-scans a side takes;
and a mesh of capillaries with three wide vessels in a field of 3 mm. What a scene has
to hold is worked out a second time with code of the tests' own: places by the formulas
of the grids, the cells by one call of the raster for all cells at once, the cells of a
slab by comparing the centre of every cell with its bounds, the lumen of a slab from
the cells. A role of a piece is never a number of these tests: what makes a network is
run with each of two tables of roles in the place of the format's own, and has to write
the roles of that table.

A scene is the first of three steps: it is acquired, and labels are made of it. What
the later steps decide about an input (a seed, a slab, a setting of an acquisition),
and that a vessel is in a picture or a label, is tested with them; here the same is
shown as far as the scene goes.

Nothing is downloaded. The tests that read a network from outside the package look for
it in the cache directory and are skipped where it is absent.
"""

import copy
import dataclasses
import json
import math
import subprocess
import sys
import tracemalloc
from collections.abc import Callable, Iterator
from typing import Any

import numpy as np
import pandas as pd
import pytest
from octa_helpers import (
    ARTERY,
    CACHED,
    CAPILLARY,
    FLAT,
    GREY_PATCHES,
    MANY_SHARES,
    ROLE_TABLES,
    VEIN,
    WITHOUT_SUMS,
    Tables,
    arrays_of,
    cached,
    dense_network,
    fingerprint,
    gate_network,
    little_eye,
    network,
    roles,
    tables_of_roles,
    vessel,
    with_roles,
    with_tissue_between,
)
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE

from vivarium_eye_vessels.octa import raster, scene, uneven
from vivarium_eye_vessels.octa.presets import PRESETS, Preset, SlabRule, preset
from vivarium_eye_vessels.octa.scene import (
    FLAT_DEPTHS_UM,
    Scene,
    border_um,
    build_scene,
    check_network,
    flow_weight,
    legacy_network,
)
from vivarium_eye_vessels.octa.surfaces import flat, from_layer_grid, slab_bounds
from vivarium_eye_vessels.retina import interchange

# The step of the layer grids of these tests, mm.
GRID_STEP = 0.02
MB = 2**20
# How many roles a piece can have, by the list of the exchange format: a role is a place
# in that list, and no test holds one as a number.
ROLES = len(interchange.ROLES)


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway, because the
    tests of the simulation are collected with these; this file run alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# networks, presets and layer grids of the tests
# ----------------------------------------------------------------------------
def small(name: str = "triton_3mm", **changes: Any) -> Preset:
    """A preset with a small pattern: 100 A-scans in each of 100 B-scans over 1 mm, so
    that A-scans are 10 um apart and a fine pixel is 2.5 um."""
    pattern = {"field_mm": 1.0, "a_scans": 100, "b_scans": 100, "export_pixels": 100}
    return preset(name, **{**pattern, **changes})


def unchecked(device: Preset, **values: Any) -> Preset:
    """A copy of a preset with fields that its record has not checked, which is how a
    value that the record refuses can still stand in a preset: the record is frozen, and
    freezing is not checking."""
    made = copy.copy(device)
    for name, value in values.items():
        object.__setattr__(made, name, value)
    return made


def layer_grid(
    meta: dict[str, Any], bulge_um: float = 8.0, tilt_um_per_mm: float = 12.0
) -> dict[str, np.ndarray]:
    """A layer grid over field and margin of a network, as its layer file has it: depths
    in mm as 32-bit numbers on a grid of 20 um. The inner layers thin to a twentieth in
    a pit about the origin, every surface below the inner one sinks towards positive x,
    and the inner surface rises ``bulge_um`` above the layer model about (0.2, -0.1)."""
    half = meta["field"]["side"] / 2 + meta["field"]["margin"]
    steps = math.ceil(round(2 * half / GRID_STEP, 6))
    grid: dict[str, np.ndarray] = {}
    for axis, centre in zip("xy", meta["field"]["centre"]):
        grid[axis] = centre - half + GRID_STEP * np.arange(steps + 1)
    x, y = np.meshgrid(grid["x"], grid["y"])
    thinned = 0.05 + 0.95 * np.clip((np.hypot(x, y) - 0.05) / 0.25, 0.0, 1.0)
    inner_bottom = FLAT_DEPTHS_UM["OPL_ONL"]
    for name, array in zip(FLAT_DEPTHS_UM, interchange.SURFACES):
        if name == "ILM":
            with np.errstate(under="ignore"):
                depth_um = -bulge_um * np.exp(-((x - 0.2) ** 2 + (y + 0.1) ** 2) / 0.05**2)
        elif FLAT_DEPTHS_UM[name] <= inner_bottom:
            depth_um = FLAT_DEPTHS_UM[name] * thinned + tilt_um_per_mm * (x + half)
        else:
            outer = FLAT_DEPTHS_UM[name] - inner_bottom
            depth_um = inner_bottom * thinned + outer + tilt_um_per_mm * (x + half)
        with np.errstate(under="ignore"):
            grid[array] = (depth_um / 1000.0).astype(np.float32)
    return grid


def assert_same_scene(one: Scene, other: Scene) -> None:
    """Two scenes hold the same grids, arrays, counts and notes."""
    assert one.grid == other.grid
    first, second = arrays_of(one), arrays_of(other)
    assert list(first) == list(second)
    for name, array in first.items():
        assert array.dtype == second[name].dtype, name
        assert np.array_equal(array, second[name], equal_nan=array.dtype.kind == "f"), name
    assert dict(one.counts) == dict(other.counts)
    assert one.notes == other.notes and one.legacy == other.legacy
    assert one.cell_free_layer_um == other.cell_free_layer_um


def cells_at_once(made: Scene, looks_rule: str | None = None) -> raster.Occupancy:
    """The cells of a scene by one call of the raster for all its cells, with the pieces
    of the scene; the looks by the rule of its preset, or by the rule that is named."""
    pieces = made.pieces
    weighted = bool((pieces.weight != 1.0).any())
    return raster.occupancy(
        pieces.start,
        pieces.end,
        pieces.depth_um,
        pieces.drawn_um,
        made.grid.shape,
        made.grid.fine_um,
        made.grid.k_top,
        made.grid.cells,
        pieces.weight if weighted else None,
        looks_rule=made.preset.looks_rule if looks_rule is None else looks_rule,
    )


def a_scan_places(made: Scene) -> tuple[np.ndarray, np.ndarray]:
    """x and y of the centre of every A-scan of the field of a scene, by the formulas:
    column j at cx - field / 2 + (j + 0.5) p and row i at cy + field / 2 - (i + 0.5) p."""
    device, (cx, cy) = made.preset, made.grid.centre_mm
    pitch_mm = device.field_mm / device.a_scans
    number = np.arange(device.a_scans) + 0.5
    x = cx - device.field_mm / 2 + number * pitch_mm
    y = cy + device.field_mm / 2 - number * pitch_mm
    return np.meshgrid(x, y)


@pytest.fixture(scope="module")
def eye() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    return little_eye()


@pytest.fixture(scope="module")
def scene_of_eye(eye: tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]) -> Scene:
    """The little eye under flat surfaces, for the small pattern of the Triton preset."""
    return build_scene(*eye, FLAT, small())


@pytest.fixture(scope="module")
def gate() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    return gate_network()


# ----------------------------------------------------------------------------
# what is refused, and where
# ----------------------------------------------------------------------------
def a_tenth(count: int) -> np.ndarray:
    """Every tenth row or so of a table, the same rows every time."""
    return np.random.default_rng(5).random(count) < 0.1


def with_column(segments: pd.DataFrame, column: str, change: Callable[[Any], Any]) -> Any:
    """The segments with one column changed on a tenth of the rows."""
    values = segments[column].to_numpy().copy()
    rows = a_tenth(len(values))
    values[rows] = change(values[rows])
    changed = segments.copy()
    changed[column] = values
    return changed


def node_without_a_place(tables: Tables) -> Tables:
    nodes, segments, meta = tables
    nodes = nodes.copy()
    nodes.loc[int(segments["a"].iloc[0]), "x"] = np.nan
    return nodes, segments, meta


def depths_in_um(tables: Tables) -> Tables:
    nodes, segments, meta = tables
    nodes = nodes.copy()
    nodes["depth"] = nodes["depth"] * 1000.0
    return nodes, segments, meta


# The inputs that check_network decides, each as a change of a network that is accepted,
# with what the message has to name.
REFUSED_BY_CHECK_NETWORK: dict[str, tuple[Callable[[Tables], Tables], str]] = {
    "segment table without rows": (
        lambda t: (t[0], t[1].iloc[:0], t[2]),
        r"segment table has no rows",
    ),
    "one node with x = NaN": (node_without_a_place, r"Node \d+ has x = nan"),
    "radius 0 on a tenth of the segments": (
        lambda t: (t[0], with_column(t[1], "radius", lambda v: 0.0 * v), t[2]),
        r"Segment \d+ has the radius 0\.0; .* \(\d+ such segments\)",
    ),
    "negative radius on a tenth": (
        lambda t: (t[0], with_column(t[1], "radius", lambda v: -v), t[2]),
        r"Segment \d+ has the radius -0\.0",
    ),
    "signed speed (negative on a tenth)": (
        lambda t: (t[0], with_column(t[1], "speed", lambda v: -v), t[2]),
        r"Segment \d+ has the speed -\d.* absolute value",
    ),
    "kind 7 on a tenth": (
        lambda t: (t[0], with_column(t[1], "kind", lambda v: 0 * v + 7), t[2]),
        r"Segment \d+ has the kind 7; .*1 \(artery\), 2 \(vein\) or 3 \(capillary\)",
    ),
    "bed 9 on a tenth": (
        lambda t: (t[0], with_column(t[1], "bed", lambda v: 0 * v + 9), t[2]),
        r"Segment \d+ has the bed 9; ",
    ),
    "no speed column": (
        lambda t: (t[0], t[1].drop(columns=["speed"]), t[2]),
        r"segments lack the columns \['speed'\]",
    ),
    "no bed column": (
        lambda t: (t[0], t[1].drop(columns=["bed"]), t[2]),
        r"segments lack the columns \['bed'\]",
    ),
    "depth in micrometres": (
        depths_in_um,
        r"Node \d+ has the depth \d+\.\d+; .*-0\.3 to 1\.5 mm\. A table in um\?",
    ),
}


def test_a_network_that_the_instrument_reads_gives_a_scene(eye: Tables) -> None:
    """The baseline of the cases below: it is accepted as it is, and a scene is built."""
    assert check_network(*eye) is None

    made = build_scene(*eye, FLAT, small())

    assert isinstance(made, Scene) and not made.legacy
    assert made.counts["segments_in_field"] > 3000
    assert made.occupied.any() and made.cell(11).cover.any()
    assert "Scene(preset='triton_3mm'" in repr(made) and len(repr(made)) < 200


def test_there_are_ten_cases_that_check_network_decides() -> None:
    assert len(REFUSED_BY_CHECK_NETWORK) == 10


@pytest.mark.parametrize("case", list(REFUSED_BY_CHECK_NETWORK))
def test_check_network_refuses_what_it_cannot_read_and_names_the_entry(
    eye: Tables, case: str
) -> None:
    change, message = REFUSED_BY_CHECK_NETWORK[case]
    before = fingerprint(*eye)
    nodes, segments, meta = change(eye)

    with pytest.raises(ValueError, match=message):
        check_network(nodes, segments, meta)
    # a scene is not built of it either, and it is refused there for the same reason
    with pytest.raises(ValueError, match=message):
        build_scene(nodes, segments, meta, FLAT, small())
    assert fingerprint(*eye) == before


def large_network(segments: int = 400_000) -> Tables:
    """Tables of the size of a 6 mm network, with values that the instrument reads."""
    rng = np.random.default_rng(3)
    nodes = pd.DataFrame(
        {
            "x": rng.uniform(-3.4, 3.4, 2 * segments),
            "y": rng.uniform(-3.4, 3.4, 2 * segments),
            "depth": rng.uniform(0.01, 0.2, 2 * segments),
        }
    )
    pieces = pd.DataFrame(
        {
            "a": np.arange(0, 2 * segments, 2),
            "b": np.arange(1, 2 * segments, 2),
            "radius": rng.uniform(0.002, 0.04, segments),
            "kind": rng.integers(1, 4, segments).astype(np.int8),
            "bed": rng.integers(0, 5, segments).astype(np.int8),
            "role": rng.integers(0, ROLES, segments).astype(np.int8),
            "speed": rng.uniform(0.1, 9.0, segments),
            "strand": np.arange(segments),
            "tree_segment": np.full(segments, -1),
        }
    )
    meta = {
        "format_version": 1,
        "seed": 3,
        "field": {"centre": [0.0, 0.0], "side": 6.0, "margin": 0.4},
        "anat": {"fovea": [0.0, 0.0]},
        "avascular_zone": {"outline_mm": None},
    }
    return nodes, pieces, meta


def test_check_network_decides_before_memory_is_taken() -> None:
    """On tables of 400,000 segments and 800,000 nodes every case is decided with less
    than 50 MB, and so is a network that is accepted."""
    tables = large_network()
    cases = {name: change for name, (change, _) in REFUSED_BY_CHECK_NETWORK.items()}
    peaks = {}
    for name, change in {"accepted": lambda t: t, **cases}.items():
        nodes, segments, meta = change(tables)
        refused = False
        tracemalloc.start()
        try:
            check_network(nodes, segments, meta)
        except ValueError:
            refused = True
        finally:
            peaks[name] = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
        assert refused == (name != "accepted"), name

    assert len(peaks) == 11
    assert max(peaks.values()) < 50 * MB, peaks
    # and what it takes is a few times the rows, not the tables
    assert max(peaks.values()) < 12 * MB, peaks


def test_a_field_outside_the_network_is_refused_when_the_scene_is_built(eye: Tables) -> None:
    check_network(*eye)

    with pytest.raises(ValueError, match=r"about \(30\.0, 30\.0\) reaches, with its border"):
        build_scene(*eye, FLAT, small(), centre=(30.0, 30.0))


# ----------------------------------------------------------------------------
# the description, the tables and the arguments, entry by entry
# ----------------------------------------------------------------------------
def described(eye: Tables, **changes: Any) -> dict[str, Any]:
    """The description of the little eye with keys replaced; ``...`` removes one."""
    meta = {**eye[2], **changes}
    return {key: value for key, value in meta.items() if value is not ...}


@pytest.mark.parametrize(
    "changes, message",
    [
        ({"format_version": ...}, r"description of the network lacks \['format_version'\]"),
        ({"seed": ..., "anat": ...}, r"lacks \['seed', 'anat'\]"),
        ({"avascular_zone": ...}, r"lacks \['avascular_zone'\].*legacy_network"),
        ({"field": ...}, r"lacks \['field'\]"),
        ({"format_version": 2}, r"'format_version' of the description is 2"),
        ({"format_version": True}, r"'format_version' of the description is True"),
        ({"format_version": "1"}, r"'format_version' of the description is '1'"),
        ({"field": {"centre": [0.0, 0.0], "side": 1.0}}, r"'field' .* keys \['centre', "),
        ({"field": [0.0, 0.0, 1.0, 0.4]}, r"'field' of the description is a dict"),
        (
            {"field": {"centre": [0.0], "side": 1.0, "margin": 0.4}},
            r"'centre' of the field of the description is \[0\.0\]",
        ),
        (
            {"field": {"centre": [0.0, math.nan], "side": 1.0, "margin": 0.4}},
            r"'centre' of the field",
        ),
        (
            {"field": {"centre": [0.0, 0.0], "side": 0.0, "margin": 0.4}},
            r"'side' of the field of the description is 0\.0; .* above 0",
        ),
        (
            {"field": {"centre": [0.0, 0.0], "side": 1.0, "margin": -0.1}},
            r"'margin' of the field of the description is -0\.1",
        ),
        (
            {"field": {"centre": [0.0, 0.0], "side": "1", "margin": 0.4}},
            r"'side' of the field of the description is '1'",
        ),
        ({"avascular_zone": {}}, r"'avascular_zone' .* key 'outline_mm'"),
        (
            {"avascular_zone": {"outline_mm": [[0.0, 0.0], [1.0, 0.0]]}},
            r"'outline_mm' .*three",
        ),
        ({"avascular_zone": {"outline_mm": "a ring"}}, r"'outline_mm' of the avascular zone"),
        ({"anat": [0.0, 0.0]}, r"'anat' of the description is a dict of landmarks"),
        ({"flow": 0.9}, r"'flow' of the description is a dict"),
        ({"flow": None}, r"'flow' of the description is a dict; got None"),
        ({"flow": {"cell_free_layer_um": -0.5}}, r"'cell_free_layer_um' .* got -0\.5"),
        ({"flow": {"cell_free_layer_um": "thin"}}, r"'cell_free_layer_um' .* got 'thin'"),
        ({"roles": "kept vessel"}, r"'roles' of the description is the list"),
        ({"roles": []}, r"'roles' of the description is the list"),
    ],
)
def test_a_description_that_cannot_be_read_is_refused_by_its_entry(
    eye: Tables, changes: dict[str, Any], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        check_network(eye[0], eye[1], described(eye, **changes))


def test_what_is_no_table_and_no_description_is_refused(eye: Tables) -> None:
    nodes, segments, meta = eye

    with pytest.raises(ValueError, match=r"description of a network \(meta\) is a dict"):
        check_network(nodes, segments, [meta])  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="The nodes of a network are a pandas DataFrame"):
        check_network(nodes.to_numpy(), segments, meta)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="The segments of a network are a pandas DataFrame"):
        check_network(nodes, None, meta)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match=r"nodes lack the columns \['y', 'depth'\]"):
        check_network(nodes[["x", "pressure"]], segments, meta)


def changed(table: pd.DataFrame, column: str, row: int, value: Any) -> pd.DataFrame:
    """A table with one value replaced."""
    table = table.copy()
    values = table[column].to_numpy().copy()
    if isinstance(value, float) and values.dtype.kind in "iu":
        values = values.astype(float)
    values[row] = value
    table[column] = values
    return table


@pytest.mark.parametrize(
    "table, column, value, message",
    [
        ("nodes", "y", math.inf, r"Node 17 has y = inf; .* finite numbers of mm"),
        ("nodes", "depth", math.nan, r"Node 17 has depth = nan"),
        ("nodes", "depth", -0.31, r"Node 17 has the depth -0\.31; "),
        ("nodes", "depth", 1.6, r"Node 17 has the depth 1\.6; "),
        ("segments", "radius", math.nan, r"Segment 17 has the radius nan"),
        ("segments", "radius", math.inf, r"Segment 17 has the radius inf"),
        ("segments", "radius", 0.21, r"Segment 17 has the radius 0\.21; .*0\.4 mm\. A table"),
        ("segments", "a", -1, r"Segment 17 has a = -1; the node table has \d+ rows"),
        ("segments", "b", 10**7, r"Segment 17 has b = 10000000; "),
        ("segments", "kind", 0, r"Segment 17 has the kind 0; "),
        ("segments", "kind", 2.5, r"Segment 17 has the kind 2\.5; "),
        ("segments", "bed", -1, r"Segment 17 has the bed -1; "),
        ("segments", "bed", 5, r"Segment 17 has the bed 5; "),
        (
            "segments",
            "role",
            ROLES,
            rf"Segment 17 has the role {ROLES}; .* 0 to {ROLES - 1}",
        ),
        ("segments", "role", -1, r"Segment 17 has the role -1; "),
        ("segments", "speed", math.inf, r"Segment 17 has the speed inf; "),
        ("segments", "speed", -1e-9, r"Segment 17 has the speed -1e-09; "),
        (
            "segments",
            "strand",
            0.5,
            r"Column 'strand' of the segments is of the type float64",
        ),
        ("segments", "tree_segment", 2.0, r"Column 'tree_segment' .* whole numbers"),
        ("segments", "a", 3.0, r"Column 'a' of the segments is of the type float64"),
    ],
)
def test_a_value_that_cannot_be_read_is_refused_with_its_row(
    eye: Tables, table: str, column: str, value: Any, message: str
) -> None:
    nodes, segments, meta = eye
    if table == "nodes":
        nodes = changed(nodes, column, 17, value)
    else:
        segments = changed(segments, column, 17, value)

    with pytest.raises(ValueError, match=message):
        check_network(nodes, segments, meta)


def test_values_of_another_kind_than_numbers_are_refused_by_their_column(eye: Tables) -> None:
    nodes, segments, meta = eye
    as_text = nodes.copy()
    as_text["x"] = as_text["x"].astype(str)
    yes_or_no = segments.copy()
    yes_or_no["radius"] = yes_or_no["radius"] > 0.004
    named = segments.copy()
    named["kind"] = np.where(named["kind"] == CAPILLARY, "capillary", "vessel")

    with pytest.raises(ValueError, match="Column 'x' of the nodes is of the type"):
        check_network(as_text, segments, meta)
    with pytest.raises(
        ValueError, match="Column 'radius' of the segments is of the type bool"
    ):
        check_network(nodes, yes_or_no, meta)
    with pytest.raises(ValueError, match="Column 'kind' of the segments is of the type"):
        check_network(nodes, named, meta)


def test_the_id_of_a_node_is_the_number_of_its_row(eye: Tables) -> None:
    nodes, segments, meta = eye
    used = np.zeros(len(nodes), dtype=bool)
    used[segments["a"]] = used[segments["b"]] = True
    assert not used.all()

    # a node table from which rows were taken keeps the ids of the rest: its index does
    # not number its rows any more, and the ends of the segments would name other nodes
    with pytest.raises(ValueError, match="index of the nodes does not number their rows"):
        check_network(nodes[used], segments, meta)
    # the name and the type of the index do not matter
    renumbered = nodes.reset_index(drop=True)
    renumbered.index = renumbered.index.astype(np.int32)
    check_network(renumbered, segments, meta)
    # the last node is the row before the number of the rows
    check_network(nodes, changed(segments, "b", 0, len(nodes) - 1), meta)
    with pytest.raises(
        ValueError, match=f"Segment 0 has b = {len(nodes)}; the node table has"
    ):
        check_network(nodes, changed(segments, "b", 0, len(nodes)), meta)


def test_what_the_instrument_does_not_read_is_ignored(
    eye: Tables, scene_of_eye: Scene
) -> None:
    """Columns and keys that it does not know change nothing; a description may come
    without the flow, the traits and the roles."""
    nodes, segments, meta = eye
    assert {"flow", "pathway"} <= set(segments.columns) and "pressure" in nodes.columns
    more_nodes = nodes.assign(colour="red", tree_node=-1)
    more_segments = segments.assign(unit=np.arange(len(segments)), note="a piece", kind_7=7)
    more_meta = {**meta, "pathways": [{"key": 1}], "what": "a test", "legacy": False}

    assert_same_scene(
        build_scene(more_nodes, more_segments, more_meta, FLAT, small()), scene_of_eye
    )

    less_segments = segments.drop(columns=["flow", "pathway"])
    less_nodes = nodes[["x", "y", "depth"]]
    less_meta = described(eye, traits=..., roles=...)
    assert_same_scene(
        build_scene(less_nodes, less_segments, less_meta, FLAT, small()), scene_of_eye
    )
    # without the flow of the description the layer without cells is assumed, and a
    # scene says so
    assumed = build_scene(nodes, segments, described(eye, flow=...), FLAT, small())
    assert assumed.cell_free_layer_um == scene.CELL_FREE_LAYER_UM == 0.9
    assert [note for note in assumed.notes if "cell_free_layer_um" in note]
    assert not [note for note in scene_of_eye.notes if "cell_free_layer_um" in note]
    assert_same_scene(dataclasses.replace(assumed, notes=scene_of_eye.notes), scene_of_eye)


def test_a_kind_a_bed_or_a_role_that_is_not_known_is_refused(eye: Tables) -> None:
    nodes, segments, meta = eye
    for column, unknown in (("kind", 4), ("bed", 7), ("role", ROLES)):
        with pytest.raises(ValueError, match=f"Segment 5 has the {column} {unknown}; "):
            check_network(nodes, changed(segments, column, 5, unknown), meta)
    # a role is a place in the roles of the description; without them, in those of the
    # exchange format
    last = changed(segments, "role", 5, ROLES - 1)
    check_network(nodes, last, meta)
    check_network(nodes, last, described(eye, roles=...))
    with pytest.raises(
        ValueError, match=f"Segment 5 has the role {ROLES - 1}; .* 0 to {ROLES - 3}"
    ):
        check_network(nodes, last, described(eye, roles=interchange.ROLES[:-2]))


@pytest.mark.parametrize(
    "arguments, message",
    [
        ({"preset": "triton_3mm"}, "A scene is built for a Preset"),
        ({"preset": None}, "A scene is built for a Preset"),
        ({"surfaces": None}, "surfaces of a scene are those of surfaces.from_layer_grid"),
        ({"surfaces": dict(FLAT_DEPTHS_UM)}, "surfaces of a scene are those of"),
        ({"centre": (0.0,)}, r"centre of a field is x and y in mm; got \(0\.0,\)"),
        ({"centre": "fovea"}, "centre of a field is x and y in mm; got 'fovea'"),
        ({"centre": (0.0, math.inf)}, "centre of a field is x and y in mm"),
    ],
)
def test_arguments_that_cannot_be_used_are_refused(
    eye: Tables, arguments: dict[str, Any], message: str
) -> None:
    given = {"surfaces": FLAT, "preset": small(), "centre": None, **arguments}

    with pytest.raises(ValueError, match=message):
        build_scene(*eye, **given)


def test_a_pattern_that_is_not_square_is_refused(eye: Tables) -> None:
    with pytest.raises(ValueError, match="100 A-scans in each of 80 B-scans.*square"):
        build_scene(*eye, FLAT, small(b_scans=80))


@pytest.mark.parametrize(
    "changes, said",
    [
        ({"a_scans": 0, "b_scans": 0}, "Field 'a_scans' of the preset 'triton_3mm' is 0; "),
        ({"field_mm": 0.0}, "Field 'field_mm' of the preset 'triton_3mm' is 0.0; "),
        ({"field_mm": -3.0}, "Field 'field_mm' of the preset 'triton_3mm' is -3.0; "),
        ({"beam_fwhm_um": -8.6}, "Field 'beam_fwhm_um' of the preset 'triton_3mm' is -8.6; "),
        (
            {"scatter_inset_um": -1.0},
            "Field 'scatter_inset_um' of the preset 'triton_3mm' is -1.0; ",
        ),
        (
            {"scatter_inset_um": -1e6},
            "Field 'scatter_inset_um' of the preset 'triton_3mm' is -1000000.0; ",
        ),
    ],
)
def test_a_preset_that_cannot_be_laid_out_is_refused_by_the_field_that_is_wrong(
    eye: Tables, changes: dict[str, Any], said: str
) -> None:
    """One field is named, with its value, and no other: a message that lists the rule
    of every field does not say which of them was broken. An inset of the lumen below 0
    is refused by the record of a preset as well, so the scene is given a preset that no
    record has checked. Without the refusal of the scene an inset of -1 um would widen
    every lumen by 2 um without a word, and one of -1 m would ask for a depth axis that
    no machine holds: the small one comes first, so that it is the one that fails."""
    if "scatter_inset_um" in changes:
        with pytest.raises(ValueError, match="'scatter_inset_um' of a Preset takes a number"):
            small(**changes)
        device = unchecked(small(), **changes)
    else:
        device = small(**changes)

    with pytest.raises(ValueError) as refusal:
        build_scene(*eye, FLAT, device)

    message = str(refusal.value)
    assert message.startswith(said) and "a scene takes" in message
    others = {"a_scans", "field_mm", "beam_fwhm_um", "scatter_inset_um"} - set(changes)
    assert not [name for name in others if name in message]
    # an inset of the lumen below 0 is refused as what it is, and not as a table that is
    # not in mm, which is what the depth axis would have made of it
    assert "not in mm" not in message


def test_surfaces_that_lack_a_surface_of_the_preset_are_refused_by_the_slab(
    eye: Tables,
) -> None:
    inner = flat({name: FLAT_DEPTHS_UM[name] for name in ("ILM", "IPL_INL", "OPL_ONL")})
    build_scene(*eye, inner, small("angiovue_3mm"))

    with pytest.raises(
        ValueError, match="slab 'superficial' of the preset 'plex_3mm'.*'RPE'"
    ):
        build_scene(*eye, inner, small("plex_3mm"))
    no_bottom = flat({"ILM": 0.0, "IPL_INL": 111.0})
    with pytest.raises(ValueError, match="slab 'deep' of the preset 'triton_3mm'.*'OPL_ONL'"):
        build_scene(*eye, no_bottom, small())
    # a layer grid that does not reach as far as the fine grid of the scene
    nodes, segments, meta = eye
    short = {**meta, "field": {**meta["field"], "margin": 0.04}}
    with pytest.raises(ValueError, match="cannot be cut from these surfaces.*lie outside it"):
        build_scene(nodes, segments, meta, from_layer_grid(layer_grid(short)), small())


# ----------------------------------------------------------------------------
# the border: a field has to lie in its network
# ----------------------------------------------------------------------------
def test_the_border_of_the_presets() -> None:
    """Eight A-scans and three sigmas of the beam: 86 to 161 um with the beam of a
    device, 8.6 um. The two presets that were made for the vessels with side trees have a beam
    of their own, and their border by the same rule."""
    in_um = {
        name: round(border_um(device))
        for name, device in PRESETS.items()
        if name not in ("plex_3mm_matched", "plex_3mm_export")
    }

    assert in_um == {
        "angiovue_3mm": 90,
        "angiovue_6mm_hd": 131,
        "triton_3mm": 86,
        "triton_6mm": 161,
        "plex_3mm": 91,
        "plex_6mm": 107,
    }
    for device in PRESETS.values():
        pitch_um = 1000.0 * device.field_mm / device.a_scans
        beam_um = 8.6 if device.name in in_um else device.beam_fwhm_um
        assert border_um(device) == pytest.approx(8 * pitch_um + 3 * beam_um / 2.3548)
        # the fine grid of a scene ends eight A-scans beyond the field, inside the border
        assert 8 * pitch_um < border_um(device) < 1000.0 * 0.4
    wider = preset("angiovue_3mm", beam_fwhm_um=17.2)
    assert border_um(wider) - border_um(PRESETS["angiovue_3mm"]) == pytest.approx(
        10.96, abs=0.01
    )


@pytest.mark.parametrize("name", list(PRESETS))
def test_a_field_lies_in_its_network_with_its_border_or_is_refused(name: str) -> None:
    device = PRESETS[name]
    vessels = [vessel((0.0, 0.1), 3.0, 30.0, 50.0, kind=ARTERY)]
    nodes, segments, meta = network(vessels, side=device.field_mm, margin=0.4)
    slack = 0.4 - border_um(device) / 1000.0
    assert 0.2 < slack < 0.32

    inside = build_scene(nodes, segments, meta, FLAT, device, centre=(slack - 1e-7, 0.0))
    assert inside.grid.centre_mm == (slack - 1e-7, 0.0)
    assert inside.counts["segments_in_field"] > 250
    with pytest.raises(ValueError, match=r"with its border of \d+ um, from x = "):
        build_scene(nodes, segments, meta, FLAT, device, centre=(slack + 1e-4, 0.0))


def test_the_border_is_asked_for_on_every_side() -> None:
    device = small()
    nodes, segments, meta = network(
        [vessel((0.0, 0.0), 45.0, 30.0, 50.0, kind=VEIN)], margin=0.1, centre=(2.0, -1.0)
    )
    slack = 0.1 - border_um(device) / 1000.0

    assert build_scene(nodes, segments, meta, FLAT, device).grid.centre_mm == (2.0, -1.0)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1)):
        near = (2.0 + dx * (slack - 1e-7), -1.0 + dy * (slack - 1e-7))
        far = (2.0 + dx * (slack + 1e-4), -1.0 + dy * (slack + 1e-4))
        build_scene(nodes, segments, meta, FLAT, device, centre=near)
        with pytest.raises(ValueError, match="A field has to lie in the network with its"):
            build_scene(nodes, segments, meta, FLAT, device, centre=far)
    # a field as large as the network, and a larger pattern, have no room for a border
    with pytest.raises(ValueError, match="with its border"):
        build_scene(
            nodes, segments, {**meta, "field": {**meta["field"], "margin": 0.0}}, FLAT, device
        )
    with pytest.raises(ValueError, match="The field of 3.0 mm about"):
        build_scene(nodes, segments, meta, FLAT, PRESETS["triton_3mm"])


# ----------------------------------------------------------------------------
# nothing that is given is changed, and the same arguments give the same scene
# ----------------------------------------------------------------------------
def test_the_tables_are_the_same_before_and_after(eye: Tables) -> None:
    nodes, segments, meta = eye
    grid = layer_grid(meta)
    surfaces = from_layer_grid(grid)
    before = fingerprint(nodes, segments, meta, grid, surfaces)
    generator = np.random.get_state()

    check_network(nodes, segments, meta)
    made = build_scene(nodes, segments, meta, surfaces, small("plex_3mm"))
    for k in range(made.grid.k_top, made.grid.k_bottom):
        made.cell(k)
    made.kept("a map", lambda: np.zeros(3))
    made.without_cache()

    assert fingerprint(nodes, segments, meta, grid, surfaces) == before
    # nothing is drawn at random: the generator of numpy stands where it stood
    now = np.random.get_state()
    assert now[0] == generator[0] and np.array_equal(now[1], generator[1])
    assert now[2:] == generator[2:]
    # the scene has a description of its own: what happens to the one that was given
    # later does not reach it, and it cannot be given other entries
    assert made.meta == meta and made.meta["anat"] is not meta["anat"]
    with pytest.raises(TypeError):
        made.meta["seed"] = 8  # type: ignore[index]


def test_the_same_arguments_give_the_same_scene(eye: Tables) -> None:
    surfaces = from_layer_grid(layer_grid(eye[2]))

    first = build_scene(*eye, surfaces, small("angiovue_3mm"))
    again = build_scene(*eye, surfaces, small("angiovue_3mm"))
    centred = build_scene(*eye, surfaces, small("angiovue_3mm"), centre=(0.0, 0.0))

    assert_same_scene(first, again)
    assert_same_scene(first, centred)


def test_nothing_of_a_scene_can_be_changed(scene_of_eye: Scene) -> None:
    made = scene_of_eye
    with pytest.raises(dataclasses.FrozenInstanceError):
        made.notes = ()  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        made.grid.cells = 3  # type: ignore[misc]
    with pytest.raises(TypeError):
        made.counts["segments_in_field"] = 0  # type: ignore[index]
    with pytest.raises(TypeError):
        made.counts["lumen_fraction"]["deep"] = 1.0
    with pytest.raises(TypeError):
        made.slabs["deeper"] = made.slabs["deep"]  # type: ignore[index]
    for name, array in arrays_of(made).items():
        assert not array.flags.writeable, name
        with pytest.raises(ValueError, match="read-only"):
            array[...] = 0
    # a scene is itself and no other: scenes are not compared by what they hold
    assert made == made and made != made.without_cache() and hash(made) == hash(made)


def test_the_description_that_a_scene_keeps_cannot_be_changed_at_any_depth(
    eye: Tables,
) -> None:
    """What a scene keeps of the description of its network is read later, for the
    record of a shot: a write one level down would change what every later shot says of
    the eye."""
    nodes, segments, meta = eye
    described = {
        **copy.deepcopy(meta),
        "avascular_zone": {"outline_mm": [[0.1, 0.0], [0.0, 0.1], [-0.1, -0.1]]},
        "crossings": [{"at": [0.2, 0.3], "over": (1, 2)}],
        "grid": np.arange(3.0),
    }
    made = build_scene(nodes, segments, described, FLAT, small())
    kept = made.meta
    before = json.dumps({key: kept[key] for key in kept if key != "grid"}, sort_keys=True)

    changes: list[Callable[[], Any]] = [
        lambda: kept.__setitem__("seed", 1),
        lambda: kept.pop("seed"),
        lambda: kept.update(seed=1),
        lambda: kept["anat"].__setitem__("fovea", [9.0, 9.0]),
        lambda: kept["anat"].__delitem__("fovea"),
        lambda: kept["anat"].setdefault("pit", 1.0),
        lambda: kept["anat"].clear(),
        lambda: kept["field"].update(side=99.0),
        lambda: kept["anat"]["fovea"].__setitem__(0, 9.0),
        lambda: kept["anat"]["fovea"].append(9.0),
        lambda: kept["anat"]["fovea"].sort(),
        lambda: kept["anat"]["fovea"].clear(),
        lambda: kept["avascular_zone"]["outline_mm"].pop(),
        lambda: kept["avascular_zone"]["outline_mm"][0].reverse(),
        lambda: kept["avascular_zone"]["outline_mm"].__iadd__([[0.0, 0.0]]),
        lambda: kept["crossings"][0].__setitem__("at", None),
        lambda: kept["crossings"][0]["at"].insert(0, 1.0),
        lambda: kept["roles"].extend(["one more"]),
    ]
    for change in changes:
        with pytest.raises(TypeError, match="cannot be changed"):
            change()
    with pytest.raises(ValueError, match="read-only"):
        kept["grid"][0] = 5.0

    after = json.dumps({key: kept[key] for key in kept if key != "grid"}, sort_keys=True)
    assert after == before and np.array_equal(kept["grid"], np.arange(3.0))
    # it reads as the description that was given: dicts, lists and tuples as they were
    assert kept == {**described, "grid": kept["grid"]}
    assert isinstance(kept["anat"], dict) and isinstance(kept["anat"]["fovea"], list)
    assert kept["crossings"][0]["over"] == (1, 2)
    assert kept["grid"] is not described["grid"]
    # a deep copy of it, or of a part of it, is plain and the copier's own
    copied = copy.deepcopy(kept["anat"])
    assert type(copied) is dict and type(copied["fovea"]) is list
    copied["fovea"][0] = 9.0
    assert kept["anat"]["fovea"] == [0.0, 0.0]
    whole = copy.deepcopy(kept)
    assert type(whole) is dict and type(whole["crossings"]) is list
    assert type(whole["crossings"][0]) is dict and whole["grid"].flags.writeable
    # a copy that is not deep is closed as the description is
    with pytest.raises(TypeError, match="cannot be changed"):
        copy.copy(kept["field"])["side"] = 99.0
    # what the scene was given is as it was, and the scene of a scene's description is
    # the same scene
    assert described["anat"]["fovea"] == [0.0, 0.0] and type(described["anat"]) is dict
    assert_same_scene(made, build_scene(nodes, segments, kept, FLAT, small()))
    # and what happens to the description that was given does not reach the scene
    described["anat"]["fovea"][0] = 9.0
    described["grid"][0] = 5.0
    assert kept["anat"]["fovea"] == [0.0, 0.0] and kept["grid"][0] == 0.0


# ----------------------------------------------------------------------------
# the grids
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", list(PRESETS))
def test_the_grids_of_a_preset(name: str) -> None:
    device = PRESETS[name]
    nodes, segments, meta = network(
        [vessel((0.1, 0.0), 80.0, 30.0, 50.0, kind=ARTERY)], side=device.field_mm
    )
    centre = (0.11, -0.07)

    grid = build_scene(nodes, segments, meta, FLAT, device, centre=centre).grid

    pitch = 1000.0 * device.field_mm / device.a_scans
    assert grid.centre_mm == centre and grid.field_mm == device.field_mm
    assert grid.a_scans == device.a_scans == device.b_scans
    assert grid.pitch_um == pytest.approx(pitch) and grid.fine_um == pytest.approx(pitch / 4)
    assert grid.margin_px == 32 and grid.side_px == 4 * (device.a_scans + 16)
    assert grid.shape == (grid.side_px, grid.side_px)
    # column j of a picture has x = cx - field / 2 + (j + 0.5) p, row i has
    # y = cy + field / 2 - (i + 0.5) p: row 0 is the superior edge
    columns, rows = np.arange(device.a_scans), np.arange(device.a_scans)
    x = centre[0] - device.field_mm / 2 + (columns + 0.5) * pitch / 1000.0
    y = centre[1] + device.field_mm / 2 - (rows + 0.5) * pitch / 1000.0
    assert np.allclose(grid.x_mm(), x, rtol=0, atol=1e-12)
    assert np.allclose(grid.y_mm(), y, rtol=0, atol=1e-12)
    assert grid.y_mm()[0] > grid.y_mm()[-1] and grid.x_mm()[0] < grid.x_mm()[-1]
    # with eight A-scans more on either side, the A-scans of field and margin
    wider = grid.x_mm(8)
    assert len(wider) == device.a_scans + 16 and np.array_equal(wider[8:-8], grid.x_mm())
    assert wider[0] == pytest.approx(x[0] - 8 * pitch / 1000.0)
    assert grid.y_mm(8)[0] == pytest.approx(y[0] + 8 * pitch / 1000.0)
    # the centre of the A-scan (i, j) lies on the corner that the fine rows 32 + 4 i + 1
    # and 32 + 4 i + 2 share with the fine columns 32 + 4 j + 1 and 32 + 4 j + 2
    assert np.allclose(grid.column(x), 32 + 4 * columns + 2, rtol=0, atol=1e-9)
    assert np.allclose(grid.row(y), 32 + 4 * rows + 2, rtol=0, atol=1e-9)
    # and the fine grid ends eight A-scans beyond the field
    edge = device.field_mm / 2 + 8 * pitch / 1000.0
    assert float(grid.column(centre[0] - edge)) == pytest.approx(0.0, abs=1e-9)
    assert float(grid.column(centre[0] + edge)) == pytest.approx(grid.side_px)
    assert float(grid.row(centre[1] + edge)) == pytest.approx(0.0, abs=1e-9)
    assert float(grid.row(centre[1] - edge)) == pytest.approx(grid.side_px)


def test_a_picture_reads_a_fine_map_at_the_four_fine_pixels_round_an_a_scan(
    scene_of_eye: Scene,
) -> None:
    grid = scene_of_eye.grid
    fine_map = np.random.default_rng(2).random(grid.shape).astype(np.float32)

    read = grid.at_a_scans(fine_map)

    assert read.shape == (100, 100) and read.dtype == np.float32
    for i, j in ((0, 0), (0, 99), (57, 3), (99, 99)):
        rows, columns = (32 + 4 * i + 1, 32 + 4 * i + 2), (32 + 4 * j + 1, 32 + 4 * j + 2)
        four = [fine_map[r, c] for r in rows for c in columns]
        assert read[i, j] == pytest.approx(np.mean(four), rel=1e-6)
    # a map that is a plane is read at the centre of the A-scan, to the last digit
    rows, columns = np.indices(grid.shape)
    plane = 3.0 * (columns + 0.5) - 0.5 * (rows + 0.5)
    at_centres = (
        3.0 * (34 + 4 * np.arange(100))[None, :] - 0.5 * (34 + 4 * np.arange(100))[:, None]
    )
    assert np.array_equal(grid.at_a_scans(plane), at_centres)
    # stacks of maps, maps over the field alone, and maps of whole numbers
    stack = np.stack([fine_map, 2.0 * fine_map])
    assert np.array_equal(grid.at_a_scans(stack)[1], 2.0 * read)
    assert np.array_equal(grid.at_a_scans(fine_map[32:-32, 32:-32]), read)
    full = np.full(grid.shape, 255, dtype=np.uint8)
    assert np.array_equal(grid.at_a_scans(full), np.full((100, 100), 255.0))
    with pytest.raises(ValueError, match=r"map of the fine grid has the shape \(464, 464\)"):
        grid.at_a_scans(fine_map[:-1])


def test_a_share_of_a_pixel_is_the_mean_of_its_sixteen_fine_pixels(
    scene_of_eye: Scene,
) -> None:
    grid = scene_of_eye.grid
    fine_map = np.random.default_rng(3).integers(0, 256, grid.shape).astype(np.uint8)

    shares = grid.blocks(fine_map)

    assert shares.shape == (100, 100)
    for i, j in ((0, 0), (12, 99), (99, 40)):
        block = fine_map[32 + 4 * i : 36 + 4 * i, 32 + 4 * j : 36 + 4 * j]
        assert shares[i, j] == pytest.approx(block.mean())
    assert np.array_equal(grid.blocks(fine_map[32:-32, 32:-32]), shares)
    # both readings are centred on the A-scan: of a plane they are the same
    rows, columns = np.indices(grid.shape)
    plane = 2.0 * columns + 7.0 * rows
    assert np.allclose(grid.blocks(plane), grid.at_a_scans(plane), rtol=0, atol=1e-9)
    with pytest.raises(ValueError, match="map of the fine grid"):
        grid.blocks(np.zeros((100, 100)))


def test_the_pieces_of_a_scene_lie_on_its_fine_grid(eye: Tables) -> None:
    nodes, segments, meta = eye
    device = small("angiovue_3mm", scatter_inset_um=0.5)
    centre = (0.05, -0.02)

    made = build_scene(nodes, segments, meta, FLAT, device, centre=centre)

    pieces, grid = made.pieces, made.grid
    of_network = segments.iloc[pieces.row]
    a, b = of_network["a"].to_numpy(), of_network["b"].to_numpy()
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    # in fine pixels of 2.5 um, from the corner of the fine grid, 80 um beyond the field
    left, top = centre[0] - 0.5 - 0.08, centre[1] + 0.5 + 0.08
    assert np.allclose(pieces.start[:, 0], (x[a] - left) / 0.0025, rtol=0, atol=1e-9)
    assert np.allclose(pieces.start[:, 1], (top - y[a]) / 0.0025, rtol=0, atol=1e-9)
    assert np.allclose(pieces.end[:, 0], (x[b] - left) / 0.0025, rtol=0, atol=1e-9)
    assert np.allclose(pieces.end[:, 1], (top - y[b]) / 0.0025, rtol=0, atol=1e-9)
    depth = 1000.0 * nodes["depth"].to_numpy()
    assert np.array_equal(pieces.depth_um, np.column_stack([depth[a], depth[b]]))
    assert np.array_equal(pieces.radius_um, 1000.0 * of_network["radius"].to_numpy())
    # the radius that is drawn is the lumen less the inset of the preset
    assert np.allclose(pieces.drawn_um, pieces.radius_um - 0.5, rtol=0, atol=1e-12)
    for column in ("kind", "bed", "role", "strand", "tree_segment"):
        assert np.array_equal(getattr(pieces, column), of_network[column].to_numpy()), column
    assert pieces.kind.dtype == pieces.bed.dtype == pieces.role.dtype == np.int8
    assert pieces.strand.dtype == pieces.tree_segment.dtype == np.int64
    assert np.array_equal(pieces.speed_mm_s, of_network["speed"].to_numpy())
    assert len(pieces) == len(pieces.row) == made.counts["segments_in_field"]
    # they are the pieces that can reach the fine grid: every piece that the raster
    # draws on it is among them, and of the others none lies further than a fine pixel
    # and its radius beyond the edge
    everything = np.arange(len(segments))
    all_a, all_b = segments["a"].to_numpy(), segments["b"].to_numpy()
    start = np.column_stack([grid.column(x[all_a]), grid.row(y[all_a])])
    end = np.column_stack([grid.column(x[all_b]), grid.row(y[all_b])])
    drawn_um = 1000.0 * segments["radius"].to_numpy() - 0.5
    on_grid = raster.coverage(
        start, end, drawn_um, grid.shape, grid.fine_um, group=everything % 7, groups=7
    )
    of_scene = raster.coverage(
        pieces.start, pieces.end, pieces.drawn_um, grid.shape, grid.fine_um,
        group=pieces.row % 7, groups=7,
    )  # fmt: skip
    assert np.array_equal(on_grid, of_scene) and on_grid.any(axis=(1, 2)).all()
    left_out = np.setdiff1d(everything, pieces.row)
    assert 0 < len(left_out) < len(segments)
    beyond = np.maximum(
        np.maximum(-np.maximum(start, end), np.minimum(start, end) - grid.side_px).max(
            axis=1
        ),
        0.0,
    )
    reach = drawn_um / grid.fine_um + 1.0
    assert (beyond[left_out] >= reach[left_out]).all()
    assert (beyond[pieces.row] < reach[pieces.row]).all()


# ----------------------------------------------------------------------------
# the depth axis
# ----------------------------------------------------------------------------
def test_the_depth_axis_begins_above_the_inner_surface_and_ends_below_the_slabs() -> None:
    """Flat surfaces: 10 um above the ILM at 0, and 20 um below OPL_ONL at 181 um or at
    the deepest bottom of a slab."""
    tables = network([vessel((0.0, 0.0), 10.0, 6.5, 30.0)])

    for name, cells in (("angiovue_3mm", (-2, 41)), ("triton_3mm", (-2, 41))):
        grid = build_scene(*tables, FLAT, small(name)).grid
        assert (grid.k_top, grid.k_bottom) == cells and grid.cells == 43
    # the slab "retina" of PLEX Elite ends at the surface RPE, at 310 um
    plex = build_scene(*tables, FLAT, small("plex_3mm")).grid
    assert (plex.k_top, plex.k_bottom, plex.cells) == (-2, 62, 64)
    assert np.array_equal(plex.cell_centres_um, 5.0 * np.arange(-2, 62) + 2.5)
    deeper = {**FLAT_DEPTHS_UM, "OPL_ONL": 212.0}
    assert build_scene(*tables, flat(deeper), small()).grid.k_bottom == math.ceil(232 / 5)
    lower = SlabRule(("ILM", 0.0), ("BM", 3.0), False, 1.0)
    with_whole = small(slabs={**PRESETS["triton_3mm"].slabs, "whole": lower})
    assert build_scene(*tables, FLAT, with_whole).grid.k_bottom == math.ceil(333 / 5)


def test_the_depth_axis_takes_its_ends_from_the_surfaces_of_field_and_margin(
    eye: Tables,
) -> None:
    grid = layer_grid(eye[2], bulge_um=23.0, tilt_um_per_mm=30.0)
    surfaces = from_layer_grid(grid)

    made = build_scene(*eye, surfaces, small())

    # over the A-scans of field and margin: eight more on every side of the field
    reach = 0.5 + 8 * 0.010
    x, y = np.meshgrid(
        np.arange(-reach + 0.005, reach, 0.010), np.arange(-reach + 0.005, reach, 0.010)
    )
    inner = surfaces.boundary("ILM", x, y).min()
    outer = surfaces.boundary("OPL_ONL", x, y).max()
    assert -23.0 < inner < -20.0 and outer > 181.0 + 30.0 * 0.9
    assert made.grid.k_top == math.floor((inner - 10.0) / 5.0) == -7
    assert made.grid.k_bottom == math.ceil((outer + 20.0) / 5.0)
    # further out the surfaces lie deeper still, and the axis does not follow them
    everywhere = 1000.0 * float(grid["z_opl_onl"].max())
    assert math.ceil((everywhere + 20.0) / 5.0) > made.grid.k_bottom


def test_every_lumen_lies_inside_the_depth_axis() -> None:
    """A vessel 40 um above the inner limiting membrane and one 400 um below it are
    both in the cells, and the first is in the superficial slab."""
    high = vessel((0.0, 0.2), 0.0, 30.0, -40.0, kind=ARTERY)
    deep = vessel((0.0, -0.2), 0.0, 30.0, 400.0, kind=VEIN)
    tables = network([high, deep])

    made = build_scene(*tables, FLAT, small())

    grid = made.grid
    # the lumens reach from -55 to -25 um and from 385 to 415 um
    assert grid.k_top <= -11 and grid.k_bottom >= 84
    assert made.counts["segments_outside_depth_axis"] == 0
    assert made.counts["segments_too_thin"] == 0
    at_once = cells_at_once(made)
    assert at_once.counts["beyond_depth_axis"] == 0
    assert at_once.counts["drawn"] > 0.9 * made.counts["segments_in_field"]
    holding = set((grid.k_top + np.flatnonzero(made.occupied)).tolist())
    assert holding == set(range(-11, -5)) | set(range(77, 83))
    # under their axes, in the fine rows 32 + (500 -+ 200) / 2.5
    row_high, row_deep = 32 + 120, 32 + 280
    assert (made.cell(-8).cover[row_high - 5 : row_high + 5] == 255).all()
    assert (made.cell(80).cover[row_deep - 5 : row_deep + 5] == 255).all()
    assert not made.cell(80).cover[: row_deep - 8].any()
    # a slab from the inner surface takes every cell above it: the vessel above the
    # ILM is in the superficial slab and in the slab of both, and in no other
    lumen = {name: slab.lumen for name, slab in made.slabs.items()}
    under_high = slice(row_high - 32 - 5, row_high - 32 + 5)
    assert (lumen["superficial"][under_high] == 255).all()
    assert (lumen["all"][under_high] == 255).all() and not lumen["deep"].any()
    # the vessel below every slab is in the cells and in no slab
    assert not any(of_slab[200:].any() for of_slab in lumen.values())
    fraction = made.counts["lumen_fraction"]
    assert fraction["superficial"] == fraction["all"] == pytest.approx(0.03, rel=0.01)
    assert fraction["deep"] == 0.0
    assert [note.split("'")[1] for note in made.notes] == ["deep"]


def test_a_lumen_that_ends_on_the_border_of_two_cells_is_inside_the_axis() -> None:
    """The lumens of these vessels end at 30 and at 250 um to the last digit; the axis
    is given the cell on either side of such a border."""
    tables = network(
        [vessel((0.0, 0.1), 0.0, 20.0, -20.0), vessel((0.0, -0.1), 0.0, 20.0, 240.0)]
    )

    made = build_scene(*tables, FLAT, small())

    assert (made.grid.k_top, made.grid.k_bottom) == (-7, 51)
    assert cells_at_once(made).counts["beyond_depth_axis"] == 0
    assert made.counts["segments_outside_depth_axis"] == 0


def test_more_than_two_hundred_cells_are_refused() -> None:
    assert scene.MOST_CELLS == 200
    deep = network([vessel((0.0, 0.0), 0.0, 20.0, 975.0)])
    assert build_scene(*deep, FLAT, small()).grid.cells == 200

    too_deep = network([vessel((0.0, 0.0), 0.0, 20.0, 985.0)])
    with pytest.raises(
        ValueError,
        match=r"would have 202 cells of 5 um, from -10 um below the ILM, where the inner "
        r"surface \(ILM\) puts its top, to 1000 um, where the deepest lumen puts its bottom",
    ):
        build_scene(*too_deep, FLAT, small())
    high_and_deep = network(
        [vessel((0.0, 0.0), 0.0, 20.0, -290.0), vessel((0.0, 0.1), 0.0, 20.0, 800.0)]
    )
    with pytest.raises(
        ValueError,
        match="224 cells of 5 um, from -305 um below the ILM, where the highest lumen "
        "puts its top, to 815 um, where the deepest lumen puts its bottom",
    ):
        build_scene(*high_and_deep, FLAT, small())
    # surfaces in another unit than the network
    in_nm = flat({name: 1000.0 * depth for name, depth in FLAT_DEPTHS_UM.items()})
    capillary = network([vessel((0.0, 0.0), 0.0, 6.5, 30.0)])
    with pytest.raises(ValueError, match="a scene has 200 at most") as refusal:
        build_scene(*capillary, in_nm, small())
    assert "to 181020 um, where the surface OPL_ONL puts its bottom" in str(refusal.value)
    assert "surfaces that are not in mm" in str(refusal.value)
    # a slab rule whose offset is not in um: the message names the slab, and does not
    # put it down to the network alone
    rules = PRESETS["triton_3mm"].slabs
    far = dataclasses.replace(rules["all"], bottom=("OPL_ONL", 9000.0))
    with pytest.raises(
        ValueError, match="where the bottom of the slab 'all' puts"
    ) as refusal:
        build_scene(*capillary, FLAT, small(slabs={**rules, "all": far}))
    assert "or an offset of a slab rule that is not in um" in str(refusal.value)


# ----------------------------------------------------------------------------
# the cells
# ----------------------------------------------------------------------------
def assert_cells_of_raster(made: Scene) -> None:
    """The cells of a scene are those that the raster draws for all its cells at once."""
    at_once = cells_at_once(made)
    weighted = at_once.moving is not at_once.cover
    for number in range(made.grid.cells):
        cell = made.cell(made.grid.k_top + number)
        assert np.array_equal(cell.cover, at_once.cover[number]), number
        assert np.array_equal(cell.moving, at_once.moving[number]), number
        assert np.array_equal(cell.looks, at_once.looks[number]), number
        assert (cell.moving is cell.cover) == (not weighted)
        assert bool(made.occupied[number]) == bool(at_once.cover[number].any())


def test_the_cells_of_a_scene_are_those_of_the_raster(
    eye: Tables, scene_of_eye: Scene
) -> None:
    assert_cells_of_raster(scene_of_eye)
    grid = scene_of_eye.grid
    cell = scene_of_eye.cell(11)
    assert cell.cover.shape == cell.looks.shape == grid.shape and cell.cover.dtype == np.uint8
    assert cell.moving is not cell.cover  # the vessels of the little eye have speeds
    assert cell.cover.max() == 255 and 100 <= cell.looks.max() <= 200
    assert not scene_of_eye.occupied[0] and not scene_of_eye.cell(grid.k_top).cover.any()
    # under real surfaces, off the centre, and with an inset
    surfaces = from_layer_grid(layer_grid(eye[2]))
    other = build_scene(
        *eye, surfaces, small("plex_3mm", scatter_inset_um=0.9), centre=(0.1, 0.05)
    )
    assert_cells_of_raster(other)


def test_a_cell_is_the_same_whichever_cells_are_drawn_with_it(
    eye: Tables, scene_of_eye: Scene, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A scene has the raster draw a few cells at a time; here one at a time, three,
    and all at once."""
    asked: list[int] = []
    real = raster.occupancy

    def watched(*arguments: Any) -> raster.Occupancy:
        asked.append(arguments[7])
        return real(*arguments)

    monkeypatch.setattr(raster, "occupancy", watched)
    plane = scene_of_eye.grid.side_px**2
    with_lumen = int(scene_of_eye.occupied.sum())
    assert with_lumen > 10
    for at_a_time in (1, 3, 1000):
        asked.clear()
        monkeypatch.setattr(scene, "_WINDOW_BYTES", 3 * plane * at_a_time)
        made = build_scene(*eye, FLAT, small())
        assert max(asked) <= at_a_time and sum(asked) <= made.grid.cells
        assert len(asked) >= math.ceil(with_lumen / at_a_time)
        assert len(asked) == 1 or at_a_time < 1000
        assert_same_scene(made, scene_of_eye)


def test_a_scene_holds_the_pixels_on_which_something_lies(scene_of_eye: Scene) -> None:
    """The three arrays of all cells would take 43 x 464 x 464 bytes each; a scene keeps
    a few per cent of that, and what it returns is whole."""
    grid = scene_of_eye.grid
    dense = 3 * grid.cells * grid.side_px**2
    assert dense == 3 * 43 * 464 * 464

    assert scene_of_eye.nbytes < 0.2 * dense
    written = sum(
        int((scene_of_eye.cell(k).cover > 0).sum()) for k in range(grid.k_top, grid.k_bottom)
    )
    assert 0.01 * dense / 3 < written < 0.1 * dense / 3


def test_a_cell_that_the_scene_does_not_hold_is_refused(scene_of_eye: Scene) -> None:
    grid = scene_of_eye.grid
    assert scene_of_eye.cell(np.int64(grid.k_top)).cover.shape == grid.shape

    for k in (grid.k_top - 1, grid.k_bottom, 10**6, 11.0, "11", None, True):
        with pytest.raises(ValueError, match="holds the depth cells -2 to 40; .* not one"):
            scene_of_eye.cell(k)  # type: ignore[arg-type]


def test_a_sloped_vessel_lies_in_the_cells_of_its_depths() -> None:
    """A vessel of 10 um that sinks 100 um per mm towards +x: 20 um deep 0.4 mm left of
    the centre of the field, 100 um deep 0.4 mm right of it."""
    nodes, segments, meta = network(
        [vessel((0.0, 0.0), 0.0, 10.0, 60.0, sinks_um_per_mm=100.0)]
    )

    made = build_scene(nodes, segments, meta, FLAT, small())

    pieces = made.pieces
    a, b = (segments[end].to_numpy()[pieces.row] for end in ("a", "b"))
    depth = 1000.0 * nodes["depth"].to_numpy()
    # each end of a piece has the depth of its own node: a piece of 10 um sinks by 1 um
    assert np.array_equal(pieces.depth_um, np.column_stack([depth[a], depth[b]]))
    assert pieces.depth_um[:, 1] - pieces.depth_um[:, 0] == pytest.approx(1.0)
    assert (pieces.start[:, 0] < pieces.end[:, 0]).all()
    cells = range(made.grid.k_top, made.grid.k_bottom)
    for a_scan, cells_of_lumen in ((10, [3, 4]), (90, [19, 20])):
        column = 32 + 4 * a_scan
        holding = [k for k in cells if made.cell(k).cover[:, column].any()]
        assert holding == cells_of_lumen, a_scan
    assert_cells_of_raster(made)
    # and the raster is given the pieces as the network has them
    start = np.column_stack(
        [made.grid.column(nodes["x"].to_numpy()[a]), np.full(len(a), 232.0)]
    )
    end = np.column_stack(
        [made.grid.column(nodes["x"].to_numpy()[b]), np.full(len(b), 232.0)]
    )
    drawn = raster.occupancy(
        start,
        end,
        np.column_stack([depth[a], depth[b]]),
        np.full(len(a), 5.0),
        made.grid.shape,
        2.5,
        made.grid.k_top,
        made.grid.cells,
    )
    for number, k in enumerate(cells):
        assert np.array_equal(made.cell(k).cover, drawn.cover[number]), k
        assert np.array_equal(made.cell(k).looks, drawn.looks[number]), k


def test_a_field_without_vessels_gives_empty_cells() -> None:
    """A network holds a piece; here its one vessel lies in the margin, beyond what the
    scene reads."""
    nodes, segments, meta = network([vessel((0.0, 0.75), 0.0, 6.5, 40.0)])

    made = build_scene(nodes, segments, meta, FLAT, small())

    assert len(segments) > 100 and len(made.pieces) == 0
    assert made.counts["segments_in_field"] == 0 and not made.occupied.any()
    assert (made.grid.k_top, made.grid.cells) == (-2, 43)
    assert not made.cell(8).cover.any() and not made.cell(8).looks.any()
    assert all(not slab.lumen.any() for slab in made.slabs.values())
    assert dict(made.counts["lumen_fraction"]) == {
        "superficial": 0.0,
        "deep": 0.0,
        "all": 0.0,
    }
    assert len([note for note in made.notes if "nearly empty" in note]) == 3


def test_a_lumen_that_is_too_thin_when_it_is_drawn_is_counted() -> None:
    """With an inset of 0.9 um a lumen of 2 um is drawn 0.1 um in radius, which the
    raster does not draw; one of 6.5 um is drawn 4.7 um wide."""
    tables = network(
        [vessel((0.0, 0.2), 0.0, 2.0, 40.0), vessel((0.0, -0.2), 0.0, 6.5, 40.0)]
    )

    as_given = build_scene(*tables, FLAT, small())
    inset = build_scene(*tables, FLAT, small(scatter_inset_um=0.9))

    assert as_given.counts["segments_too_thin"] == 0
    thin = inset.pieces.radius_um == 1.0
    assert inset.counts["segments_too_thin"] == int(thin.sum()) > 100
    assert np.allclose(inset.pieces.drawn_um[thin], 0.1) and len(inset.pieces) == len(
        as_given.pieces
    )
    upper, lower = slice(32, 232), slice(232, 432)
    assert as_given.cell(8).cover[upper].any() and not inset.cell(8).cover[upper].any()
    wide = as_given.cell(8).cover[lower].sum() / 255.0
    narrow = inset.cell(8).cover[lower].sum() / 255.0
    assert narrow / wide == pytest.approx(4.7 / 6.5, rel=0.01)
    assert_cells_of_raster(inset)


def test_the_synthetic_network_of_the_first_check(gate: Tables) -> None:
    nodes, segments, meta = gate
    assert len(segments) == 24722 and int((segments["kind"] == CAPILLARY).sum()) == 23576
    check_network(nodes, segments, meta)

    made = build_scene(nodes, segments, meta, FLAT, PRESETS["angiovue_3mm"])

    assert made.grid.shape == (1280, 1280) and (made.grid.k_top, made.grid.cells) == (-2, 43)
    assert dict(made.counts) == {
        "segments_in_field": 17374,
        "segments_too_thin": 0,
        "segments_outside_depth_axis": 0,
        "segments_over_15um": 0,
        "segments_without_speed": 17374,
        "segments_with_speed_0": 0,
        "lumen_fraction": made.counts["lumen_fraction"],
    }
    # capillaries of 6.5 um at 30 um lie in the cells 5 and 6, wide vessels of 60 um at
    # 40 um in the cells 2 to 13
    assert (made.grid.k_top + np.flatnonzero(made.occupied)).tolist() == list(range(2, 14))
    assert_cells_of_raster(made)
    # three vessels of 60 um cover 0.0596 of the field and the mesh 0.102 of it; where
    # the mesh passes under the vessels the two overlap
    fraction = made.counts["lumen_fraction"]
    assert fraction["superficial"] == fraction["all"] == pytest.approx(0.1558, abs=0.0005)
    assert fraction["deep"] == 0.0
    # with an empty deep slab; the description has no key of the cell-free layer, which
    # is no matter for a note where no piece has a speed that the layer could weigh
    assert len(made.notes) == 1
    assert made.notes[0].startswith("The slab 'deep' is nearly empty: 0.0000 of the field")
    cell = made.cell(5)
    assert cell.moving is cell.cover and cell.cover.any()


# ----------------------------------------------------------------------------
# the slabs and the noise zones
# ----------------------------------------------------------------------------
def member_cells(made: Scene, name: str) -> np.ndarray:
    """Whether each cell of a scene belongs to a slab at each A-scan, by the centres of
    the cells: (cells, rows, columns)."""
    rule = made.preset.slabs[name]
    top, bottom = slab_bounds(made.surfaces, rule, *a_scan_places(made))
    centres = (5.0 * np.arange(made.grid.k_top, made.grid.k_bottom) + 2.5)[:, None, None]
    below_top = centres >= top if rule.top[0] != "ILM" else np.ones_like(centres >= top)
    return below_top & (centres < bottom)


@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
def test_the_slabs_of_a_scene_are_cut_at_its_a_scans(eye: Tables, name: str) -> None:
    surfaces = from_layer_grid(layer_grid(eye[2]))
    centre = (0.04, -0.03)

    made = build_scene(*eye, surfaces, small(name), centre=centre)

    assert list(made.slabs) == list(made.preset.slabs)
    x, y = a_scan_places(made)
    assert x[0, 0] == pytest.approx(centre[0] - 0.495) and y[0, 0] == pytest.approx(
        centre[1] + 0.495
    )
    cells = np.arange(made.grid.k_top, made.grid.k_bottom)
    for slab_name, rule in made.preset.slabs.items():
        slab = made.slabs[slab_name]
        top, bottom = slab_bounds(surfaces, rule, x, y)
        assert slab.top_um.shape == (100, 100) and slab.top_um.dtype == np.float64
        assert np.allclose(slab.top_um, top, rtol=0, atol=1e-9)
        assert np.allclose(slab.bottom_um, bottom, rtol=0, atol=1e-9)
        assert np.allclose(slab.thickness_um, bottom - top, rtol=0, atol=1e-9)
        assert (slab.thickness_um >= 0).all()
        # the cells of the slab: those whose centres lie at or below its top and above
        # its bottom, and of a slab from the inner surface every cell above as well
        member = member_cells(made, slab_name)
        assert slab.first.dtype == slab.end.dtype == np.int16
        for number, k in enumerate(cells):
            assert np.array_equal(slab.holds(int(k)), member[number]), (slab_name, k)
        assert np.array_equal(slab.end - slab.first, member.sum(axis=0))
        if rule.top[0] == "ILM":
            assert (slab.first == made.grid.k_top).all()
        # its lumen: the largest cover over its cells, on the fine pixels of the field
        largest = np.zeros((400, 400), dtype=np.uint8)
        for number, k in enumerate(cells):
            inside = np.kron(member[number], np.ones((4, 4), dtype=bool))
            cover = made.cell(int(k)).cover[32:-32, 32:-32]
            largest = np.maximum(largest, np.where(inside, cover, 0))
        assert np.array_equal(slab.lumen, largest), slab_name
        assert slab.lumen.dtype == np.uint8 and slab.lumen.any()
        assert made.counts["lumen_fraction"][slab_name] == pytest.approx(
            largest.mean() / 255.0
        )
    # the slab of both holds what either of the two holds
    both = np.maximum(made.slabs["superficial"].lumen, made.slabs["deep"].lumen)
    assert np.array_equal(made.slabs["all"].lumen, both)


def test_where_a_rule_would_turn_a_slab_over_it_has_no_thickness_and_no_cell(
    eye: Tables,
) -> None:
    """In the pit the inner layers are thin, and a rule that begins and ends at offsets
    from two surfaces would put the bottom above the top: there the slab is empty."""
    surfaces = from_layer_grid(layer_grid(eye[2]))
    rule = SlabRule(("GCL_IPL", 0.0), ("IPL_INL", -20.0), False, 1.0)
    device = small(slabs={**PRESETS["triton_3mm"].slabs, "plexiform": rule})

    made = build_scene(*eye, surfaces, device)

    slab = made.slabs["plexiform"]
    x, y = a_scan_places(made)
    in_pit = np.hypot(x, y) < 0.1
    assert (slab.thickness_um[in_pit] == 0.0).all()
    assert (slab.first[in_pit] == slab.end[in_pit]).all()
    assert not any(
        slab.holds(k)[in_pit].any() for k in range(made.grid.k_top, made.grid.k_bottom)
    )
    outside = np.hypot(x, y) > 0.35
    assert (slab.thickness_um[outside] > 25.0).all()
    assert ((slab.end - slab.first)[outside] >= 5).all()
    fine_pit = np.kron(in_pit, np.ones((4, 4), dtype=bool))
    assert not slab.lumen[fine_pit].any() and slab.lumen.any()


def test_the_cuts_of_a_flat_retina(eye: Tables) -> None:
    """On the flat retina of networks without a layer file the slabs of AngioVue and
    Triton are cut at 102 and 190 um and those of PLEX Elite at 140 and 200 um."""
    for name, cut, bottom in (
        ("angiovue_3mm", 102.0, 190.0),
        ("triton_3mm", 102.0, 190.0),
        ("plex_3mm", 140.0, 200.0),
    ):
        slabs = build_scene(*eye, FLAT, small(name)).slabs
        assert (slabs["superficial"].top_um == 0.0).all()
        assert slabs["superficial"].bottom_um == pytest.approx(cut)
        assert slabs["deep"].top_um == pytest.approx(cut)
        assert slabs["deep"].bottom_um == pytest.approx(bottom)
        assert (slabs["all"].top_um == 0.0).all() and slabs["all"].bottom_um == pytest.approx(
            bottom
        )
        # cell k has its centre at 5 k + 2.5 um
        assert (slabs["superficial"].first == -2).all()
        assert (slabs["superficial"].end == math.ceil((cut - 2.5) / 5)).all()
        assert (slabs["deep"].first == math.ceil((cut - 2.5) / 5)).all()
        assert (slabs["deep"].end == math.ceil((bottom - 2.5) / 5)).all()
    # the little eye has a mesh at 55 um and one at 150 um: one in each slab
    made = build_scene(*eye, FLAT, small())
    fraction = made.counts["lumen_fraction"]
    assert 0.05 < fraction["deep"] < fraction["superficial"] < fraction["all"] < 0.5
    assert fraction["all"] < fraction["superficial"] + fraction["deep"]


def test_a_cell_whose_centre_lies_on_a_bound_belongs_to_the_slab_below() -> None:
    """Top at or above the centre, bottom below it: with a cut at 102.5 um, the centre
    of cell 20, that cell is the first of the deeper slab."""
    tables = network([vessel((0.0, 0.0), 0.0, 6.5, 30.0)])
    on_a_centre = flat({**FLAT_DEPTHS_UM, "IPL_INL": 111.5})

    slabs = build_scene(*tables, on_a_centre, small()).slabs

    assert slabs["deep"].top_um == pytest.approx(102.5)
    assert (slabs["superficial"].end == 20).all() and (slabs["deep"].first == 20).all()
    assert not slabs["superficial"].holds(20).any() and slabs["deep"].holds(20).all()
    assert slabs["superficial"].holds(19).all() and not slabs["deep"].holds(19).any()


@pytest.mark.parametrize("apart", [True, False])
def test_tissue_between_two_slabs_is_in_neither_and_in_every_slab_over_both(
    apart: bool,
) -> None:
    """Every slab is cut by its own two bounds. Three level capillaries lie above the place
    at which one slab ends, between that and the place at which the other begins, and below
    both. Where the deep slab begins below the end of the superficial one, the vessel
    between the two is in neither, and in the slabs that reach over it; where it begins
    above that end, both have it."""
    bounds = [("IPL_INL", -30.0), ("ZEISS_IPL", -10.0)]
    device = with_tissue_between(small("plex_3mm"), *(bounds if apart else bounds[::-1]))
    rows = {"higher": 120, "between": 200, "deeper": 280}
    depths_um = {"higher": 45.0, "between": 105.0, "deeper": 150.0}
    tables = network(
        [
            vessel((0.0, 0.5 - row / 400.0), 0.0, 6.5, depths_um[name])
            for name, row in rows.items()
        ]
    )

    slabs = build_scene(*tables, FLAT, device).slabs

    held = {
        name: [one for one, row in rows.items() if slab.lumen[row].any()]
        for name, slab in slabs.items()
    }
    assert held == {
        "superficial": ["higher"] if apart else ["higher", "between"],
        "deep": ["deeper"] if apart else ["between", "deeper"],
        "all": list(rows),
        "retina": list(rows),
    }
    # the bounds lie at 81 and at 130 um, and the cells 16 to 25 have their centres between
    end, first = (16, 26) if apart else (26, 16)
    assert (slabs["superficial"].end == end).all() and (slabs["deep"].first == first).all()
    for k in range(-2, 40):
        both = slabs["superficial"].holds(k) & slabs["deep"].holds(k)
        either = slabs["superficial"].holds(k) | slabs["deep"].holds(k)
        assert both.all() == both.any() == (not apart and 16 <= k < 26), k
        assert either.all() == either.any() == (not (apart and 16 <= k < 26)), k


def test_without_inner_layers_the_superficial_slab_has_what_rises_above_the_retina() -> None:
    """Where the layers above the border by which a slab ends are missing, as in the middle
    of a fovea, the border lies above the inner surface: the slab has no thickness and no
    cell of the tissue. As a slab from the inner surface it keeps the cells above that
    surface, so that no lumen lies above every slab. A vessel in the tissue below is in
    neither of the two slabs down to the place where the deep one begins."""
    missing = {"NFL_GCL": 0.0, "GCL_IPL": 0.0, "IPL_INL": 2.0, "INL_OPL": 4.0}
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 30.0, 4.0, kind=ARTERY),
            vessel((0.0, 0.0), 0.0, 6.5, 40.0),
            vessel((0.0, -0.2), 0.0, 6.5, 150.0),
        ]
    )

    device = with_tissue_between(small("plex_3mm"))
    slabs = build_scene(*tables, flat({**FLAT_DEPTHS_UM, **missing}), device).slabs

    superficial, deep = slabs["superficial"], slabs["deep"]
    assert not superficial.thickness_um.any() and not superficial.bottom_um.any()
    assert (superficial.first == -3).all() and (superficial.end == 0).all()
    assert [slab.lumen[120].any() for slab in slabs.values()] == [True, False, True, True]
    assert [slab.lumen[200].any() for slab in slabs.values()] == [False, False, True, True]
    assert [slab.lumen[280].any() for slab in slabs.values()] == [False, True, True, True]
    assert (deep.first == 26).all()


def test_a_slab_from_the_inner_surface_takes_the_cells_above_it_whatever_its_offset() -> None:
    """A rule may begin a little below the inner surface, as the published one of the
    Triton does: no lumen is left above every slab."""
    tables = network([vessel((0.0, 0.0), 0.0, 20.0, 4.0, kind=ARTERY)])
    published = {
        "superficial": SlabRule(("ILM", 2.6), ("IPL_INL", 15.6), False, 1.0),
        "deep": SlabRule(("IPL_INL", 15.6), ("IPL_INL", 70.2), True, 1.25),
    }

    made = build_scene(*tables, FLAT, small(slabs=published))

    superficial, deep = made.slabs["superficial"], made.slabs["deep"]
    assert superficial.top_um == pytest.approx(2.6)
    assert (superficial.first == made.grid.k_top).all() and made.grid.k_top == -2
    assert superficial.holds(-2).all() and superficial.holds(0).all()
    assert (deep.first == math.ceil((126.6 - 2.5) / 5)).all()
    assert (deep.end == math.ceil((181.2 - 2.5) / 5)).all()
    # the vessel reaches from -6 to 14 um, and all of it is in the slab
    assert made.counts["lumen_fraction"]["superficial"] == pytest.approx(0.02, rel=0.02)


def test_the_noise_zones_of_a_scene(eye: Tables) -> None:
    surfaces = from_layer_grid(layer_grid(eye[2]))

    made = build_scene(*eye, surfaces, small("plex_3mm"))

    assert len(made.zones) == len(made.preset.noise) == 2
    x, y = a_scan_places(made)
    for zone, rule, slab in zip(made.zones, made.preset.noise, ("superficial", "deep")):
        top, bottom = slab_bounds(surfaces, rule, x, y)
        assert np.allclose(zone.top_um, top, rtol=0, atol=1e-9)
        assert np.allclose(zone.bottom_um, bottom, rtol=0, atol=1e-9)
        assert np.allclose(zone.thickness_um, bottom - top, rtol=0, atol=1e-9)
        # the zones of a preset are those of its superficial and of its deep slab
        assert np.array_equal(zone.top_um, made.slabs[slab].top_um)
        assert np.array_equal(zone.bottom_um, made.slabs[slab].bottom_um)
    inner = made.zones[0].thickness_um
    assert inner.min() < 40.0 < 100.0 < inner.max()


def test_a_vessel_added_far_below_changes_no_cell_and_no_slab_above(eye: Tables) -> None:
    """A cell is named by its depth, not by its place in the scene."""
    nodes, segments, meta = eye
    far_below = network([vessel((0.1, 0.0), 60.0, 30.0, 420.0, kind=VEIN, speed=3.0)])
    more_nodes = pd.concat([nodes, far_below[0]], ignore_index=True)
    more_segments = pd.concat(
        [
            segments,
            far_below[1].assign(a=lambda t: t.a + len(nodes), b=lambda t: t.b + len(nodes)),
        ],
        ignore_index=True,
    )

    shallow = build_scene(nodes, segments, meta, FLAT, small())
    deeper = build_scene(more_nodes, more_segments, meta, FLAT, small())

    assert (
        deeper.grid.k_top == shallow.grid.k_top
        and deeper.grid.cells > shallow.grid.cells + 40
    )
    for k in range(shallow.grid.k_top, shallow.grid.k_bottom):
        for one, other in zip(shallow.cell(k), deeper.cell(k)):
            assert np.array_equal(one, other), k
    for name, slab in shallow.slabs.items():
        for array in ("top_um", "bottom_um", "first", "end", "lumen", "feet"):
            assert np.array_equal(getattr(slab, array), getattr(deeper.slabs[name], array))
    assert dict(deeper.counts["lumen_fraction"]) == dict(shallow.counts["lumen_fraction"])
    assert deeper.cell(84).cover.any()


# ----------------------------------------------------------------------------
# the flow weight of a piece
# ----------------------------------------------------------------------------
def test_the_response_to_the_speed_of_the_red_cells() -> None:
    """1 - exp(-2 per ms x the time between two repeats x v / 1.3 mm/s): a vessel whose
    red cells move at 0.1 mm/s gives 0.54 of its full signal on the AngioVue (5 ms) and
    0.42 on the PLEX Elite (3.5 ms); at 1 mm/s it is saturated."""
    angiovue, plex = PRESETS["angiovue_6mm_hd"], PRESETS["plex_3mm"]
    speeds = np.array([0.0, 0.1, 0.3, 1.0])
    radius = np.full(4, 0.01)

    on_angiovue = flow_weight(speeds, radius, angiovue, cell_free_layer_um=0.0)
    on_plex = flow_weight(speeds, radius, plex, cell_free_layer_um=0.0)

    assert on_angiovue == pytest.approx([0.0, 0.54, 0.90, 1.00], abs=0.005)
    assert on_angiovue == pytest.approx(1.0 - np.exp(-2.0 * 5.0 * speeds / 1.3), rel=1e-12)
    assert on_plex[1] == pytest.approx(0.42, abs=0.005)
    assert on_plex == pytest.approx(1.0 - np.exp(-2.0 * 3.5 * speeds / 1.3), rel=1e-12)
    assert on_angiovue[0] == 0.0 and (np.diff(on_angiovue) > 0).all()
    # an AngioVue responds at 3 mm as it does at 6 mm
    at_3_mm = flow_weight(speeds, radius, PRESETS["angiovue_3mm"], cell_free_layer_um=0.0)
    assert np.array_equal(at_3_mm, on_angiovue)


def test_the_red_cells_run_faster_than_the_mean_over_the_lumen() -> None:
    """In a column that is narrower than the lumen by the cell-free layer on every
    side: in a capillary of 6 um with a layer of 0.9 um about twice as fast."""
    device = PRESETS["angiovue_3mm"]
    per_speed = device.flow_alpha_per_ms * device.interscan_ms / device.flow_v_ref

    for lumen_um, layer_um in ((6.0, 0.9), (6.5, 0.9), (40.0, 0.9), (6.0, 0.0), (8.0, 1.5)):
        faster = (lumen_um / 2 / (lumen_um / 2 - layer_um)) ** 2
        weight = flow_weight(0.05, lumen_um / 2000.0, device, layer_um)
        assert float(weight) == pytest.approx(1.0 - math.exp(-per_speed * 0.05 * faster))
    assert (3.0 / 2.1) ** 2 == pytest.approx(2.04, abs=0.005)
    # by default the layer is 0.9 um thick
    assert flow_weight(0.05, 0.003, device) == flow_weight(0.05, 0.003, device, 0.9)
    # the column of red cells is not taken to be narrower than 0.5 um of radius
    narrowest = flow_weight(0.01, 0.001, device, 0.9)
    assert float(narrowest) == pytest.approx(1.0 - math.exp(-per_speed * 0.01 * 4.0))
    assert flow_weight(0.01, 0.0005, device, 0.9) == pytest.approx(
        1.0 - math.exp(-per_speed * 0.01 * 1.0)
    )


def test_blood_without_a_speed_is_saturated_and_blood_at_rest_gives_nothing() -> None:
    device = PRESETS["triton_3mm"]
    speeds = np.array([np.nan, 0.0, 5.0, 1e9, 1e300])

    weight = flow_weight(speeds, 0.004, device)

    assert weight[0] == 1.0 and weight[1] == 0.0 and 0.999 < weight[2] <= 1.0
    assert weight[3] == weight[4] == 1.0
    assert weight.shape == (5,) and flow_weight(0.3, np.full((2, 3), 0.01), device).shape == (
        2,
        3,
    )
    # with a decay rate of 0 the response is switched off: every vessel gives 1
    off = preset("triton_3mm", flow_alpha_per_ms=0.0)
    assert np.array_equal(flow_weight(speeds, 0.004, off), np.ones(5))
    # a field of the preset with which the response cannot be computed is named, alone
    fields = {"flow_v_ref": 0.0, "flow_alpha_per_ms": -1.0, "interscan_ms": -3.7}
    for field, value in fields.items():
        with pytest.raises(ValueError) as refusal:
            flow_weight(speeds, 0.004, preset("triton_3mm", **{field: value}))
        message = str(refusal.value)
        assert message.startswith(f"Field {field!r} of the preset 'triton_3mm' is {value}; ")
        assert not [other for other in fields if other != field and other in message]
    with pytest.raises(
        ValueError, match="cell-free layer is a number of um, 0 or more; got -1"
    ):
        flow_weight(speeds, 0.004, device, -1)


def test_a_speed_below_0_and_a_radius_that_is_none_are_refused() -> None:
    """A speed is an absolute value, and a lumen has a radius above 0. Without the
    refusal a speed of -1 mm/s gave a share of the signal of minus six million, where
    a share lies between 0 and 1."""
    device = PRESETS["angiovue_3mm"]

    with pytest.raises(ValueError, match=r"A speed of -1\.0 mm/s was given; .* absolute"):
        flow_weight(-1.0, 0.003, device)
    with pytest.raises(ValueError, match=r"A speed of -0\.2 mm/s was given"):
        flow_weight(np.array([0.5, np.nan, -0.2, -7.0]), 0.003, device)
    for radius in (-0.003, 0.0, math.nan, np.array([0.003, -0.001])):
        with pytest.raises(ValueError, match="radius of a lumen is a number of mm above 0"):
            flow_weight(0.5, radius, device)
    # also where the response is switched off
    off = preset("angiovue_3mm", flow_alpha_per_ms=0.0)
    with pytest.raises(ValueError, match="A speed of"):
        flow_weight(-1.0, 0.003, off)
    # what is taken: no speed, blood at rest, and any speed above 0, in a share of 0 to 1
    taken = flow_weight(np.array([np.nan, 0.0, 1e-9, 0.1, 50.0]), 0.003, device)
    assert taken[0] == 1.0 and taken[1] == 0.0
    assert (0.0 <= taken).all() and (taken <= 1.0).all() and (np.diff(taken[1:]) >= 0).all()


def flowing(layer: dict[str, float] | None) -> Tables:
    """Six parallel capillaries of 6.5 um with different speeds, and what the
    description says of the layer without cells."""
    speeds = (math.nan, 0.0, 0.02, 0.1, 0.4, 3.0)
    vessels = [
        vessel((0.0, 0.3 - 0.12 * number), 0.0, 6.5, 40.0, speed=speed)
        for number, speed in enumerate(speeds)
    ]
    nodes, segments, meta = network(vessels)
    if layer is None:
        del meta["flow"]
    else:
        meta["flow"] = layer
    return nodes, segments, meta


@pytest.mark.parametrize(
    "layer, thickness_um",
    [
        ({"cell_free_layer_um": 0.0}, 0.0),
        ({"cell_free_layer_um": 1.2}, 1.2),
        (None, 0.9),
        ({}, 0.9),
    ],
)
def test_the_pieces_of_a_scene_have_the_weights_of_their_speeds(
    layer: dict[str, float] | None, thickness_um: float
) -> None:
    nodes, segments, meta = flowing(layer)
    device = small("angiovue_3mm")

    made = build_scene(nodes, segments, meta, FLAT, device)

    pieces = made.pieces
    assert made.cell_free_layer_um == thickness_um
    assert np.array_equal(
        pieces.weight,
        flow_weight(pieces.speed_mm_s, pieces.radius_um / 1000.0, device, thickness_um),
    )
    held = UNDER_NOTICE[device.name]
    assert (device.flow_alpha_per_ms, device.flow_v_ref) == (
        held["flow_alpha_per_ms"],
        held["flow_v_ref"],
    )
    per_speed = device.flow_alpha_per_ms * device.interscan_ms / device.flow_v_ref
    per_speed *= (3.25 / (3.25 - thickness_um)) ** 2
    by_strand = {
        int(strand): float(pieces.weight[pieces.strand == strand][0])
        for strand in np.unique(pieces.strand)
    }
    assert by_strand[0] == 1.0 and by_strand[1] == 0.0
    for strand, speed in ((2, 0.02), (3, 0.1), (4, 0.4), (5, 3.0)):
        assert by_strand[strand] == pytest.approx(1.0 - math.exp(-per_speed * speed))
    per_vessel = len(pieces) // 6
    assert (
        made.counts["segments_without_speed"]
        == made.counts["segments_with_speed_0"]
        == per_vessel
    )
    assert bool([note for note in made.notes if "cell_free_layer_um" in note]) == (not layer)
    # in the cells: the moving cover of a vessel is its cover times its weight
    cover, moving, _ = made.cell(8)
    assert moving is not cover
    for strand, weight in by_strand.items():
        rows = slice(32 + 4 * (20 + 12 * strand) - 8, 32 + 4 * (20 + 12 * strand) + 8)
        assert cover[rows].any()
        assert np.abs(moving[rows] - weight * cover[rows]).max() <= 1.0
    assert_cells_of_raster(made)


def test_without_a_response_to_flow_nothing_is_weighted() -> None:
    nodes, segments, meta = flowing({"cell_free_layer_um": 0.9})

    made = build_scene(nodes, segments, meta, FLAT, small(flow_alpha_per_ms=0.0))

    assert (made.pieces.weight == 1.0).all()
    cell = made.cell(8)
    assert cell.moving is cell.cover and cell.cover.any()
    # the speeds are counted all the same
    assert made.counts["segments_with_speed_0"] == len(made.pieces) // 6


def test_a_small_vessel_has_the_weight_of_its_speed_times_a_share_that_is_its_own() -> None:
    """Under a preset with an ``uneven`` every capillary of the deep mesh of the little eye has
    a weight below that of its speed, by the share that its place in the tissue of the eye
    gives it, and every other vessel the weight of its speed. In the cells what moves changes
    by it and the cover does not, and nothing else of a scene is another. Another eye, which
    is another seed of the description, has other shares."""
    nodes, segments, meta = little_eye()
    plain = small("plex_3mm")
    device = dataclasses.replace(plain, uneven=MANY_SHARES)
    before, made = (build_scene(nodes, segments, meta, FLAT, one) for one in (plain, device))

    given = uneven.shares(nodes, segments, meta["seed"], MANY_SHARES)[made.pieces.row]
    assert np.array_equal(made.pieces.weight, before.pieces.weight * given)
    deep = made.pieces.bed == interchange.DEEP
    assert deep.sum() > 1000 and (given[deep] < 1.0).all() and (given[~deep] == 1.0).all()
    assert given[deep].min() < 0.25 and given[deep].max() > 0.8

    first, second = arrays_of(before), arrays_of(made)
    apart = {name for name in first if not np.array_equal(first[name], second[name])}
    of_the_cells = {name for name in apart if name.endswith(".moving")}
    assert apart == {"pieces.weight"} | of_the_cells and of_the_cells

    other = build_scene(nodes, segments, {**meta, "seed": 2**64 + 8}, FLAT, device)
    assert np.abs(other.pieces.weight[deep] - made.pieces.weight[deep]).mean() > 0.1
    assert np.array_equal(other.pieces.weight[~deep], made.pieces.weight[~deep])


def test_a_share_is_of_what_reaches_into_the_deep_slab_and_of_nothing_above_it() -> None:
    """Of the two deeper beds a vessel above the slab ``deep`` gives all of its signal. On the
    flat surfaces of the tests that slab of PLEX Elite begins at 140 um: a level capillary has
    a share of its own if its lumen comes down to that depth, and of one that sinks through it
    the pieces from there on. Its bed does not matter, nor how much of it lies in the slab."""
    device = dataclasses.replace(small("plex_3mm"), uneven=MANY_SHARES)
    level = [
        (lumen, bottom - lumen / 2.0, bed)
        for lumen in (6.0, 11.0)
        for bottom in (120.0, 139.9, 140.1, 146.0, 170.0)
        for bed in (interchange.INTERMEDIATE, interchange.DEEP)
    ]
    vessels = [
        vessel((0.0, 0.45 - 0.04 * n), 0.0, lumen, depth, bed=bed, speed=0.9)
        for n, (lumen, depth, bed) in enumerate(level)
    ]
    vessels.append(
        vessel((0.0, -0.4), 0.0, 6.0, 140.0, bed=2, speed=0.9, sinks_um_per_mm=60.0)
    )
    nodes, segments, meta = network(vessels)
    before = build_scene(nodes, segments, meta, FLAT, small("plex_3mm"))
    made = build_scene(nodes, segments, meta, FLAT, device).pieces

    lowest_um = made.depth_um.mean(axis=1) + made.radius_um
    expected = lowest_um >= 140.0
    given = uneven.shares(nodes, segments, meta["seed"], MANY_SHARES)[made.row]
    assert (given < 1.0).all()
    assert np.array_equal(made.weight < before.pieces.weight, expected)
    assert np.array_equal(made.weight[expected], (before.pieces.weight * given)[expected])
    # what the vessels of the test are: twelve of twenty reach the slab, and the pieces of the
    # one that sinks from where its middle lies 3 um above it, 50 um before the origin
    reached = {int(strand) for strand in np.unique(made.strand[expected])}
    assert reached == {n for n, (lumen, depth, _) in enumerate(level) if n % 10 >= 4} | {20}
    middle = made.start[:, 0] + made.end[:, 0]
    sinking = made.strand == 20
    fine = before.grid
    assert np.array_equal(
        expected[sinking], middle[sinking] / 2.0 > fine.side_px / 2.0 - 50.0 / fine.fine_um
    )


def test_the_slab_of_the_shares_is_cut_at_the_place_of_the_vessel() -> None:
    """On surfaces that sink towards positive x and thin out about the origin the top of the
    slab is asked at the middle of every piece, and beyond the A-scans of field and margin at
    the nearest of these, where the surfaces need have no depth."""
    device = dataclasses.replace(small("plex_3mm"), uneven=MANY_SHARES)
    depths = (100.0, 140.0, 180.0, 200.0, 220.0)
    rows = [
        vessel((0.0, 0.42 - 0.04 * n), 0.0, 6.0, depths[n % 5], bed=2 + n % 2, speed=0.9)
        for n in range(22)
    ]
    nodes, segments, meta = network(rows)
    grid = layer_grid(meta, tilt_um_per_mm=60.0)
    surfaces = from_layer_grid(grid)
    made = build_scene(nodes, segments, meta, surfaces, device)
    plain = build_scene(nodes, segments, meta, surfaces, small("plex_3mm"))

    pieces, row = made.pieces, made.pieces.row
    a, b = segments["a"].to_numpy()[row], segments["b"].to_numpy()[row]
    x, y = (((at[a] + at[b]) / 2.0) for at in (nodes["x"].to_numpy(), nodes["y"].to_numpy()))
    # the last A-scan of the margin stands at half the field, eight A-scans of 10 um and half
    # an A-scan back
    last = 0.5 + 0.08 - 0.005
    beyond = np.abs(x) > last
    assert beyond.any()
    top, _ = slab_bounds(
        surfaces, device.slabs["deep"], np.clip(x, -last, last), np.clip(y, -last, last)
    )
    expected = pieces.depth_um.mean(axis=1) + pieces.radius_um >= top
    assert 0.3 < expected.mean() < 0.7
    assert expected[beyond].any() and not expected[beyond].all()
    assert np.array_equal(pieces.weight < plain.pieces.weight, expected)

    # surfaces that end just beyond those A-scans give the same scene
    kept = np.abs(grid["x"]) < last + 2 * GRID_STEP
    cut = {
        name: array[kept] if name in "xy" else array[np.ix_(kept, kept)]
        for name, array in grid.items()
    }
    assert not kept.all()
    assert_same_scene(made, build_scene(nodes, segments, meta, from_layer_grid(cut), device))


def test_shares_ask_for_the_slab_that_they_are_of(eye: Tables) -> None:
    """A preset with an ``uneven`` and no slab of the name ``deep`` is refused, and one with
    neither is a preset like any other."""
    device = small("plex_3mm")
    without = {name: rule for name, rule in device.slabs.items() if name != "deep"}
    assert "superficial" in without
    lacking = unchecked(device, slabs=without)

    with pytest.raises(ValueError, match="has an 'uneven', .* the slab 'deep', and no such"):
        build_scene(*eye, FLAT, unchecked(lacking, uneven=MANY_SHARES))
    assert len(build_scene(*eye, FLAT, lacking).pieces) > 0


@pytest.mark.parametrize("seed", [-1, 3.0, "7", None, True])
def test_a_network_without_the_seed_of_an_eye_has_no_numbers_of_its_tissue(seed: Any) -> None:
    """A preset with a number that belongs to the tissue takes the seed of the network for it:
    what is no whole number from 0 up is refused as the ``seed`` of the description, before a
    piece is drawn. A preset without such a number asks for none."""
    nodes, segments, meta = network([vessel((0.0, 0.0), 0.0, 6.5, 60.0)])
    unnamed = {**meta, "seed": seed}
    device = small("plex_3mm")
    for one in ({"uneven": MANY_SHARES}, {"veil": GREY_PATCHES}):
        with pytest.raises(
            ValueError, match="'seed' of the description .* whole number from 0"
        ):
            build_scene(nodes, segments, unnamed, FLAT, dataclasses.replace(device, **one))
    assert len(build_scene(nodes, segments, unnamed, FLAT, device).pieces) > 0


# ----------------------------------------------------------------------------
# counts and notes
# ----------------------------------------------------------------------------
def test_a_slab_that_is_nearly_empty_gives_a_note() -> None:
    """Less than 0.02 of the field over lumen: one capillary of 6.5 um in a field of
    1 mm covers 0.0065 of it."""
    lone = build_scene(*network([vessel((0.0, 0.0), 0.0, 6.5, 40.0)]), FLAT, small())

    fraction = lone.counts["lumen_fraction"]
    assert fraction["superficial"] == fraction["all"] == pytest.approx(0.0065, rel=0.01)
    empty = [note for note in lone.notes if "nearly empty" in note]
    assert [note.split("'")[1] for note in empty] == ["superficial", "deep", "all"]
    assert empty[0] == (
        "The slab 'superficial' is nearly empty: 0.0065 of the field lies over lumen in "
        "it, less than 0.02."
    )
    assert scene.LEAST_LUMEN_FRACTION == 0.02
    # three capillaries cover 0.0195 of the field, and four are enough for a slab
    # without a note
    several = [vessel((0.0, 0.3 - 0.2 * n), 0.0, 6.5, 40.0) for n in range(4)]
    three = build_scene(*network(several[:3]), FLAT, small())
    assert three.counts["lumen_fraction"]["superficial"] == pytest.approx(0.0195, rel=0.01)
    assert len([note for note in three.notes if "nearly empty" in note]) == 3
    filled = build_scene(*network(several), FLAT, small())
    assert filled.counts["lumen_fraction"]["superficial"] == pytest.approx(0.026, rel=0.01)
    assert [note.split("'")[1] for note in filled.notes if "nearly empty" in note] == ["deep"]


def test_the_counts_of_a_scene(eye: Tables, scene_of_eye: Scene) -> None:
    counts = scene_of_eye.counts

    assert list(counts) == [
        "segments_in_field",
        "segments_too_thin",
        "segments_outside_depth_axis",
        "segments_over_15um",
        "segments_without_speed",
        "segments_with_speed_0",
        "lumen_fraction",
    ]
    assert counts["segments_in_field"] == len(scene_of_eye.pieces) < len(eye[1])
    assert counts["segments_too_thin"] == counts["segments_outside_depth_axis"] == 0
    # the pieces of the little eye are 10 um long
    assert counts["segments_over_15um"] == 0
    assert counts["segments_without_speed"] == counts["segments_with_speed_0"] == 0
    assert list(counts["lumen_fraction"]) == ["superficial", "deep", "all"]
    for name in counts["lumen_fraction"]:
        assert isinstance(counts["lumen_fraction"][name], float)
    # what a record of a scan takes from a scene goes into a JSON file as it is
    as_text = json.dumps({**counts, "lumen_fraction": dict(counts["lumen_fraction"])})
    assert json.loads(as_text)["segments_in_field"] == counts["segments_in_field"]
    assert scene_of_eye.notes == ()


def test_a_piece_of_more_than_15_um_is_counted() -> None:
    """A straight piece is to be 15 um long at most, so that it lies in one or two depth
    cells and in one B-scan. A longer one is drawn as it is, and counted: by its length
    in space, from end to end in the plane and in depth, and among the pieces of the
    scene alone."""
    nodes, segments, meta = network([vessel((0.0, 0.0), 0.0, 6.5, 40.0)])
    device = small()
    odd = np.arange(len(nodes)) % 2

    def counted(nodes: pd.DataFrame, segments: pd.DataFrame) -> tuple[int, int]:
        counts = build_scene(nodes, segments, meta, FLAT, device).counts
        return counts["segments_over_15um"], counts["segments_in_field"]

    in_field = counted(nodes, segments)[1]
    assert counted(nodes, segments) == (0, in_field) and 100 < in_field < len(segments)
    # every second node left out: pieces of 20 um, of which the scene holds half as many
    doubled = segments.iloc[::2].assign(b=segments["a"].iloc[::2] + 2).reset_index(drop=True)
    long, held = counted(nodes, doubled)
    assert long == held and abs(held - in_field / 2) <= 1
    # the depth counts: 10 um along and 12 um down are 15.6 um, 10 and 11 um are 14.9 um
    for down_um, over in ((12.0, in_field), (11.0, 0)):
        zigzag = nodes.assign(depth=nodes["depth"] + down_um / 1000.0 * odd)
        assert counted(zigzag, segments) == (over, in_field)
    # a piece of 15 um is not over 15 um, whatever the last digit of its ends
    for stretch, over_15um in ((1.5, False), (1.501, True)):
        long, held = counted(nodes.assign(x=stretch * nodes["x"]), segments)
        assert held > 60 and long == (held if over_15um else 0)


@pytest.mark.parametrize(
    "flow, with_speeds, noted",
    [
        ({"solved": False}, False, ["solved"]),
        ({"solved": False, "cell_free_layer_um": 0.9}, False, ["solved"]),
        ({"solved": np.False_}, False, ["solved"]),
        ({}, False, []),
        (None, False, []),
        ({"solved": True}, False, []),
        ({"solved": True}, True, ["layer"]),
        ({"solved": True, "cell_free_layer_um": 0.9}, True, []),
        ({"solved": False}, True, ["solved", "layer"]),
    ],
)
def test_a_network_without_a_solve_gets_one_note(
    eye: Tables, flow: dict[str, Any] | None, with_speeds: bool, noted: list[str]
) -> None:
    """A network that was made without a solve has no speed on any piece and says so in
    its description. Its scene says it once: every piece is rendered with its full
    signal. Where the pieces of such a network were given speeds, as those of a phantom
    of the bench are, the note counts none without one, and the scene reads the speeds.
    That the description gives no layer without cells is no matter for a note where no
    piece has a speed that the layer would be read for."""
    nodes, segments, _ = eye
    if not with_speeds:
        segments = segments.assign(speed=np.nan, flow=np.nan)
    meta = described(eye, flow=... if flow is None else flow)

    made = build_scene(nodes, segments, meta, FLAT, small())

    pieces = len(made.pieces)
    without = 0 if with_speeds else pieces
    notes = {
        "solved": (
            "The description of the network says that its flow is not solved "
            f"(flow['solved'] is False): {without} of the {pieces} pieces of the scene "
            "have no speed, and a piece without a speed is rendered with its full signal."
        ),
        "layer": (
            "The description of the network gives no flow['cell_free_layer_um']: the "
            "layer without cells is taken to be 0.9 um thick."
        ),
    }
    assert list(made.notes) == [notes[name] for name in noted]
    assert made.counts["segments_without_speed"] == without
    assert made.cell_free_layer_um == 0.9
    if not with_speeds:
        cell = made.cell(11)
        assert (made.pieces.weight == 1.0).all() and cell.moving is cell.cover


def test_a_scene_counts_the_looks_by_the_rule_of_its_preset(
    eye: Tables, scene_of_eye: Scene
) -> None:
    """By which rule a lumen has its looks is a form of the preset, and the scene hands
    it to the raster: the lumens and their covers are the same under both rules, and the
    looks are those of the rule."""
    other = build_scene(*eye, FLAT, small(looks_rule="at_least_one"))

    assert scene_of_eye.preset.looks_rule == "plus_one"
    assert_cells_of_raster(scene_of_eye)
    assert_cells_of_raster(other)
    first, second = arrays_of(scene_of_eye), arrays_of(other)
    assert list(first) == list(second)
    differing = [name for name in first if not np.array_equal(first[name], second[name])]
    assert differing and all(name.endswith(".looks") for name in differing)
    for made, rule in ((scene_of_eye, "at_least_one"), (other, "plus_one")):
        by_the_other_rule = cells_at_once(made, looks_rule=rule)
        number = int(np.flatnonzero(made.occupied)[0])
        cell = made.cell(made.grid.k_top + number)
        assert not np.array_equal(cell.looks, by_the_other_rule.looks[number])
        assert np.array_equal(cell.cover, by_the_other_rule.cover[number])
    # a lumen has fewer looks where it has one for every cell of its height, or one
    looks = {
        name: sum(
            int(made.cell(k).looks.sum()) for k in range(made.grid.k_top, made.grid.k_bottom)
        )
        for name, made in (("plus_one", scene_of_eye), ("at_least_one", other))
    }
    assert 0 < looks["at_least_one"] < looks["plus_one"]
    assert dict(other.counts) == dict(scene_of_eye.counts) and other.notes == ()


# ----------------------------------------------------------------------------
# what a scene keeps
# ----------------------------------------------------------------------------
class Maker:
    """Makes arrays and counts how often it was asked to."""

    def __init__(self) -> None:
        self.calls = 0

    def __call__(self) -> dict[str, Any]:
        self.calls += 1
        return {
            "signal": np.full((2, 3), float(self.calls)),
            "parts": (np.arange(4), [np.ones(2)]),
        }


def test_what_depends_on_the_scene_alone_is_made_on_first_use(eye: Tables) -> None:
    keeping = build_scene(*eye, FLAT, small())
    made = keeping.without_cache()
    maker = Maker()

    first = keeping.kept("lumen by kind", maker)
    again = keeping.kept("lumen by kind", maker)
    other = keeping.kept(("lumen by bed", 3), maker)

    assert maker.calls == 2 and again is first and other is not first
    assert first["signal"][0, 0] == 1.0 and other["signal"][0, 0] == 2.0
    # what is kept cannot be written to, whether it is an array or holds arrays
    for array in (first["signal"], first["parts"][0], first["parts"][1][0]):
        with pytest.raises(ValueError, match="read-only"):
            array[...] = 0
    # a scene that keeps nothing makes it at every call, read-only as well
    maker = Maker()
    assert made.kept("lumen by kind", maker)["signal"][0, 0] == 1.0
    anew = made.kept("lumen by kind", maker)
    assert maker.calls == 2 and anew["signal"][0, 0] == 2.0
    assert not anew["signal"].flags.writeable and not anew["parts"][1][0].flags.writeable


def test_a_scene_keeps_what_was_computed_for_two_widths_of_the_beam(eye: Tables) -> None:
    """The beam of the preset is always one of the two; another width takes the place
    of the one that was kept before it."""
    made = build_scene(*eye, FLAT, small())
    nominal = made.preset.beam_fwhm_um
    assert scene.BEAMS_KEPT == 2 and nominal == 8.6 and made.cached_beams == ()
    makers: dict[Any, Maker] = {}

    def ask(beam_um: float, name: Any = ("cells at the A-scans", 0)) -> Any:
        maker = makers.setdefault((beam_um, name), Maker())
        return made.cached(beam_um, name, maker)

    defocused = math.hypot(8.6, 7.0)
    first = ask(defocused)
    assert made.cached_beams == (defocused,) and ask(defocused) is first
    # per fast axis and beam width: another name under the same width
    assert ask(defocused, ("cells at the A-scans", 1)) is not first
    assert makers[(defocused, ("cells at the A-scans", 1))].calls == 1
    # the beam of the preset comes second, and both are kept
    of_preset = ask(nominal)
    assert made.cached_beams == (defocused, nominal)
    assert ask(defocused) is first and ask(nominal) is of_preset
    assert ask(math.hypot(8.6, 0.0)) is of_preset
    # a third width takes the place of the other one, with everything kept for it
    wider = ask(12.5)
    assert made.cached_beams == (nominal, 12.5)
    assert ask(nominal) is of_preset and ask(12.5) is wider
    assert makers[(nominal, ("cells at the A-scans", 0))].calls == 1
    again = ask(defocused)
    assert again is not first and makers[(defocused, ("cells at the A-scans", 0))].calls == 2
    assert made.cached_beams == (nominal, defocused)
    assert makers[(defocused, ("cells at the A-scans", 1))].calls == 1
    ask(defocused, ("cells at the A-scans", 1))
    assert makers[(defocused, ("cells at the A-scans", 1))].calls == 2
    # however many widths are asked for, two are kept
    for number in range(30):
        ask(9.0 + 0.1 * number)
        assert len(made.cached_beams) == 2 and made.cached_beams[0] == nominal
    assert ask(nominal) is of_preset
    for array in (of_preset["signal"], of_preset["parts"][0]):
        assert not array.flags.writeable


def test_two_widths_other_than_that_of_the_preset_are_never_kept_together(
    eye: Tables,
) -> None:
    made = build_scene(*eye, FLAT, small())

    made.cached(10.0, "a", Maker())
    made.cached(11.0, "a", Maker())

    assert made.cached_beams == (11.0,)
    made.cached(8.6, "a", Maker())
    made.cached(12.0, "a", Maker())
    assert made.cached_beams == (8.6, 12.0)
    for width in (-1.0, math.nan, math.inf, "8.6", None):
        with pytest.raises(ValueError, match="width of a beam is a number of um, 0 or more"):
            made.cached(width, "a", Maker())  # type: ignore[arg-type]
    made.cached(0.0, "no beam", Maker())
    assert made.cached_beams == (8.6, 0.0)


def test_a_scene_without_cache_is_the_same_scene_keeping_nothing(scene_of_eye: Scene) -> None:
    plain = scene_of_eye.without_cache()
    maker = Maker()

    plain.cached(8.6, "signal", maker)
    plain.cached(8.6, "signal", maker)
    plain.cached(11.0, "signal", maker)

    assert maker.calls == 3 and plain.cached_beams == ()
    assert plain is not scene_of_eye and plain.pieces is scene_of_eye.pieces
    assert plain.slabs is scene_of_eye.slabs and plain.grid is scene_of_eye.grid
    assert_same_scene(plain, scene_of_eye)
    # and the scene it was made of keeps as before
    assert scene_of_eye.cached(8.6, "signal", maker) is scene_of_eye.cached(
        8.6, "signal", maker
    )
    assert maker.calls == 4 and scene_of_eye.cached_beams == (8.6,)


def test_a_scene_lets_go_of_what_it_keeps_for_beams_and_of_nothing_else(
    eye: Tables,
) -> None:
    """Whoever takes many scans of a scene and knows that no scan still to come has a
    beam of a width that is kept has the scene let go of it. What is asked for again is
    made again, for the beam of the preset as for another; what the scene keeps for
    itself stays, and so does what was handed out before."""
    made = build_scene(*eye, FLAT, small())
    nominal = made.preset.beam_fwhm_um
    makers = {name: Maker() for name in ("of the scene", "of the preset", "of another")}
    own = made.kept("lumen by kind", makers["of the scene"])
    of_preset = made.cached(nominal, "signal", makers["of the preset"])
    other = made.cached(11.0, "signal", makers["of another"])
    assert made.cached_beams == (nominal, 11.0)

    made.forget_beams()

    assert made.cached_beams == ()
    assert made.kept("lumen by kind", makers["of the scene"]) is own
    assert makers["of the scene"].calls == 1
    assert of_preset["signal"][0, 0] == 1.0 and other["signal"][0, 0] == 1.0
    again = made.cached(nominal, "signal", makers["of the preset"])
    assert again is not of_preset and makers["of the preset"].calls == 2
    assert made.cached(nominal, "signal", makers["of the preset"]) is again
    assert made.cached_beams == (nominal,)
    made.cached(11.0, "signal", makers["of another"])
    assert makers["of another"].calls == 2 and made.cached_beams == (nominal, 11.0)
    # a scene that keeps nothing for a beam has nothing to let go, and neither has one
    # that keeps nothing at all
    made.forget_beams()
    made.forget_beams()
    assert made.cached_beams == () and made.kept("lumen by kind", Maker()) is own
    plain = made.without_cache()
    plain.forget_beams()
    assert plain.cached_beams == ()


def test_a_scene_says_how_many_bytes_it_keeps_for_beams(eye: Tables) -> None:
    """Whoever decides by its size whether a scene goes on keeping what was computed
    for a beam asks the scene: the bytes of the arrays that it keeps for beams now,
    every width together and every array once. What it keeps for itself is not
    counted, and what it has let go of is not."""
    made = build_scene(*eye, FLAT, small())
    nominal = made.preset.beam_fwhm_um
    assert made.cached_nbytes == 0
    made.kept("lumen by kind", Maker())
    assert made.cached_nbytes == 0
    # what a maker of these tests gives: three arrays in a dict, a tuple and a list
    of_a_maker = np.full((2, 3), 1.0).nbytes + np.arange(4).nbytes + np.ones(2).nbytes
    first = made.cached(nominal, "signal", Maker())
    assert made.cached_nbytes == of_a_maker > 0
    made.cached(nominal, "signal", Maker())
    assert made.cached_nbytes == of_a_maker
    made.cached(nominal, ("signal", 1), Maker())
    made.cached(11.0, "signal", Maker())
    assert made.cached_nbytes == 3 * of_a_maker
    # an array that is kept under a second name is counted once, and so is one that a
    # value holds twice
    made.cached(nominal, "the same arrays", lambda: first)
    made.cached(11.0, "one array twice", lambda: (first["signal"], [first["signal"]]))
    assert made.cached_nbytes == 3 * of_a_maker
    lone = np.zeros((5, 7), dtype=np.float32)
    made.cached(11.0, "an array by itself", lambda: lone)
    assert made.cached_nbytes == 3 * of_a_maker + 5 * 7 * 4
    # another width takes the place of the one that was kept beside that of the preset
    made.cached(12.5, "signal", lambda: np.zeros(3, dtype=np.uint8))
    assert made.cached_beams == (nominal, 12.5) and made.cached_nbytes == 2 * of_a_maker + 3
    made.forget_beams()
    assert made.cached_nbytes == 0
    plain = made.without_cache()
    plain.cached(nominal, "signal", Maker())
    assert plain.cached_nbytes == 0


def test_what_fails_to_be_made_is_not_kept(eye: Tables) -> None:
    made = build_scene(*eye, FLAT, small())

    def failing() -> np.ndarray:
        raise RuntimeError("no signal")

    with pytest.raises(RuntimeError, match="no signal"):
        made.cached(8.6, "signal", failing)
    with pytest.raises(RuntimeError, match="no signal"):
        made.kept("lumen", failing)
    assert made.cached(8.6, "signal", lambda: np.ones(2)).sum() == 2.0
    assert made.kept("lumen", lambda: np.ones(3)).sum() == 3.0


# ----------------------------------------------------------------------------
# the roles of the exchange format
# ----------------------------------------------------------------------------
# The two roles that the instrument writes, that of a drawn vessel and that of a
# capillary of a bed, under each of the two tables of roles that the helpers hold.
WRITTEN = {"thirteen": (0, 9), "twelve": (0, 7)}


@pytest.mark.parametrize("table", list(ROLE_TABLES))
def test_the_roles_that_the_instrument_writes_are_found_by_what_they_are(table: str) -> None:
    """A drawn vessel is the first role of the node table. A capillary of a bed is the
    first role whose only kind is the capillary and whose beds hold the superficial bed.
    Neither a number nor a name finds them, so the same lookup is right under the
    thirteen roles with which the instrument was built and under the twelve with which
    the capillary beds are written."""
    names, kinds, beds = tables_of_roles(table)
    tree_roles = ROLE_TABLES[table]["TREE_ROLES"]

    drawn, of_a_bed = scene._roles_written(tree_roles, kinds, beds)

    assert (drawn, of_a_bed) == WRITTEN[table]
    assert (
        names[drawn].endswith("of the node table") and names[of_a_bed] == "capillary of a bed"
    )
    assert set(kinds[drawn]) == {ARTERY, VEIN}
    fitting = [
        number
        for number in range(len(names))
        if kinds[number] == (CAPILLARY,) and interchange.SUPERFICIAL in beds[number]
    ]
    assert fitting[0] == of_a_bed and len(fitting) == 2
    # the lookup is given the tables and reads nothing else: lists do as well as tuples,
    # and the names of the roles are not among what it is given
    as_lists = ([*tree_roles], [[*each] for each in kinds], [[*each] for each in beds])
    assert scene._roles_written(*as_lists) == WRITTEN[table]
    # a role that fits and comes earlier is the one that is found
    earlier = scene._roles_written(tree_roles[::-1], kinds[::-1], beds[::-1])
    assert earlier == (tree_roles[-1], len(names) - 1 - fitting[-1])


@pytest.mark.parametrize("table", list(ROLE_TABLES))
def test_what_makes_a_network_writes_the_roles_of_the_table_in_force(
    monkeypatch: pytest.MonkeyPatch, table: str
) -> None:
    """That no number is used as a role cannot be read off a source. It is held by
    running what makes a network, the networks of the tests and the adapter for old
    networks, with each of the two tables in the place of the format's own: the pieces
    then carry the two roles of that table, and the instrument reads them."""
    names = list(with_roles(monkeypatch, table))
    drawn_role, capillary_role = WRITTEN[table]
    assert roles() == WRITTEN[table] and len(interchange.ROLES) == len(names)
    device = small()

    made = {"little eye": little_eye(), "synthetic": gate_network()}
    made["dense"] = dense_network(device, 0.2)
    made["through the adapter"] = legacy_network(*old_network(made["little eye"]))[:3]
    for name, (nodes, segments, meta) in made.items():
        capillary = segments["kind"].to_numpy() == CAPILLARY
        assert capillary.any() and not capillary.all(), name
        written = np.where(capillary, capillary_role, drawn_role)
        assert np.array_equal(segments["role"], written), name
        assert meta.get("roles", names) == names, name
        check_network(nodes, segments, meta)
        if meta["field"]["side"] == device.field_mm:
            pieces = build_scene(nodes, segments, meta, FLAT, device).pieces
            assert set(np.unique(pieces.role)) == {drawn_role, capillary_role}, name
    assert made["through the adapter"][2]["roles"] == names
    # a role beyond the roles of the table in force is refused by its number
    nodes, segments, meta = made["synthetic"]
    with pytest.raises(
        ValueError, match=f"Segment 5 has the role {len(names)}; .* 0 to {len(names) - 1}"
    ):
        check_network(nodes, changed(segments, "role", 5, len(names)), meta)


@pytest.mark.parametrize("read_under", list(ROLE_TABLES))
def test_a_network_is_read_under_either_table_of_roles(
    eye: Tables, scene_of_eye: Scene, read_under: str
) -> None:
    """A network says in its description which roles its numbers are, and the chain
    reads no role: a network that was written under the twelve roles is accepted under
    the thirteen, and the other way round, and its scene is that of the same pieces."""
    for written_under in ROLE_TABLES:
        with pytest.MonkeyPatch.context() as patch:
            names = list(with_roles(patch, written_under))
            nodes, segments, meta = little_eye()
        assert meta["roles"] == names
        assert set(segments["role"]) == set(WRITTEN[written_under])

        with pytest.MonkeyPatch.context() as patch:
            with_roles(patch, read_under)
            check_network(nodes, segments, meta)
            made = build_scene(nodes, segments, meta, FLAT, small())

        first, second = arrays_of(made), arrays_of(scene_of_eye)
        assert list(first) == list(second)
        differing = [name for name in first if not np.array_equal(first[name], second[name])]
        same_roles = set(segments["role"]) == set(eye[1]["role"])
        assert differing == ([] if same_roles else ["pieces.role"])
        assert dict(made.counts) == dict(scene_of_eye.counts) and made.notes == ()


# ----------------------------------------------------------------------------
# networks from before the exchange format had a version
# ----------------------------------------------------------------------------
def old_network(eye: Tables, own_roles: bool = False) -> Tables:
    """The little eye as networks were written before the exchange format had a
    version: nodes with a place and a depth, segments without role, strand and
    tree_segment, and a description with the outline of the zone in directions about
    the fovea. With ``own_roles`` it has a role of a list of its own, and its outline
    as a polygon as well."""
    nodes, segments, meta = eye
    old_nodes = nodes[["x", "y", "depth"]].reset_index(drop=True)
    old_segments = segments[["a", "b", "radius", "kind", "bed", "flow", "speed"]].copy()
    directions = np.arange(0.0, 360.0, 2.0)
    radii = 0.25 + 0.03 * np.cos(np.deg2rad(2.0 * directions))
    old_meta: dict[str, Any] = {
        "seed": 2001,
        "field": dict(meta["field"]),
        "anat": {"disc": [4.6, 0.4], "disc_radius": 0.9, "fovea": [0.02, -0.01]},
        "avascular_zone_outline_deg_mm": np.column_stack([directions, radii]).tolist(),
        "bed_coding": {"segments": len(segments)},
        "source": "a design",
    }
    if own_roles:
        old_segments["role"] = np.where(old_segments["kind"] == CAPILLARY, 3, 1).astype(
            np.int8
        )
        old_segments["unit"] = np.arange(len(old_segments), dtype=np.int32)
        old_meta["roles"] = ["trunk", "branch", "twig", "mesh"]
        old_meta["avascular_zone_outline_mm"] = [
            [0.2, 0.0],
            [0.0, 0.25],
            [-0.2, 0.0],
            [0.0, -0.25],
        ]
    return old_nodes, old_segments, old_meta


def old_layer_grid(meta: dict[str, Any]) -> dict[str, np.ndarray]:
    """A layer file of before the exchange format had a version: the five borders of
    the inner layers, and Bruch's membrane under the name ``z_rpe``."""
    new = layer_grid(meta)
    old = {name: new[name] for name in ("x", "y", "z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl")}
    old.update({name: new[name] for name in ("z_inl_opl", "z_opl_onl")})
    old["z_rpe"] = new["z_bm"]
    return old


@pytest.mark.parametrize("own_roles", [False, True])
def test_an_old_network_is_refused_as_it_is_and_accepted_through_the_adapter(
    eye: Tables, own_roles: bool
) -> None:
    nodes, segments, meta = old_network(eye, own_roles)
    before = fingerprint(nodes, segments, meta)
    lacking = (
        "'role', 'strand', 'tree_segment'" if not own_roles else "'strand', 'tree_segment'"
    )

    with pytest.raises(
        ValueError, match=r"lacks \['format_version', 'avascular_zone'\].*legacy_network"
    ):
        check_network(nodes, segments, meta)
    with pytest.raises(ValueError, match=rf"segments lack the columns \[{lacking}\]"):
        check_network(nodes, segments, {**eye[2], "seed": 2001})

    made_nodes, made_segments, made_meta, surfaces = legacy_network(nodes, segments, meta)

    # the tables that were given are not changed, and what comes back are copies
    assert fingerprint(nodes, segments, meta) == before
    assert made_nodes is not nodes and made_nodes.equals(nodes)
    assert made_meta is not meta and made_meta["anat"] is not meta["anat"]
    check_network(made_nodes, made_segments, made_meta)
    # the segments: a drawn vessel or a capillary of a bed, and no whole vessel
    capillary = segments["kind"].to_numpy() == CAPILLARY
    drawn_role, capillary_role = roles()
    assert np.array_equal(
        made_segments["role"], np.where(capillary, capillary_role, drawn_role)
    )
    assert (made_segments["strand"] == -1).all() and (
        made_segments["tree_segment"] == -1
    ).all()
    assert (
        made_segments["role"].dtype == np.int8 and made_segments["strand"].dtype == np.int64
    )
    for column in segments.columns.drop("role", errors="ignore"):
        assert made_segments[column].equals(segments[column]), column
    assert ("role_legacy" in made_segments) == own_roles
    if own_roles:
        assert made_segments["role_legacy"].equals(segments["role"])
        assert made_meta["roles_legacy"] == ["trunk", "branch", "twig", "mesh"]
    # the description
    assert made_meta["format_version"] == 1 and made_meta["legacy"] is True
    assert made_meta["roles"] == list(interchange.ROLES)
    assert "flow" not in made_meta
    for key, value in meta.items():
        if key != "roles":
            assert made_meta[key] == value, key
    outline = np.array(made_meta["avascular_zone"]["outline_mm"])
    assert list(made_meta["avascular_zone"]) == ["outline_mm"]
    if own_roles:
        assert outline.tolist() == meta["avascular_zone_outline_mm"]
    else:
        # the directions are counted from +x towards +y about the fovea
        assert outline.shape == (180, 2)
        assert outline[0] == pytest.approx([0.02 + 0.28, -0.01])
        assert outline[45] == pytest.approx([0.02, -0.01 + 0.22])
        assert outline[90] == pytest.approx([0.02 - 0.28, -0.01])
    # the surfaces: the flat retina of networks without a layer file
    assert surfaces.describe() == FLAT.describe()
    assert surfaces.describe()["kind"] == "flat"
    assert surfaces.describe()["surfaces"][-2:] == ["ZEISS_OPL", "ZEISS_IPL"]


def test_a_scene_of_an_old_network_says_what_it_is(eye: Tables, scene_of_eye: Scene) -> None:
    made = build_scene(*legacy_network(*old_network(eye)), small())

    assert made.legacy is True and scene_of_eye.legacy is False
    assert made.meta["legacy"] is True
    assert len(made.notes) == 2
    assert made.notes[0].startswith(
        "The network is of before the exchange format had a version"
    )
    assert "no label that keeps or drops a whole vessel" in made.notes[0]
    assert "cell_free_layer_um" in made.notes[1] and made.cell_free_layer_um == 0.9
    # no piece belongs to a whole vessel
    assert (made.pieces.strand == -1).all() and (made.pieces.tree_segment == -1).all()
    assert set(np.unique(made.pieces.role)) == set(roles())
    # the vessels are those of the eye, and so are the cells
    assert len(made.pieces) == len(scene_of_eye.pieces)
    for k in range(made.grid.k_top, made.grid.k_bottom):
        assert np.array_equal(made.cell(k).cover, scene_of_eye.cell(k).cover)
        assert np.array_equal(made.cell(k).moving, scene_of_eye.cell(k).moving)


def test_an_old_network_without_an_outline_has_no_label_of_the_zone(eye: Tables) -> None:
    nodes, segments, meta = old_network(eye)
    del meta["avascular_zone_outline_deg_mm"]

    made_meta = legacy_network(nodes, segments, meta)[2]

    assert made_meta["avascular_zone"] == {"outline_mm": None}
    # an outline in directions needs the fovea about which it is given
    nodes, segments, meta = old_network(eye)
    meta["anat"] = {"disc": [4.6, 0.4]}
    with pytest.raises(ValueError, match=r"has no anat\['fovea'\]"):
        legacy_network(nodes, segments, meta)
    for outline in ([[0.0, 0.2], [90.0, 0.2]], "round", [[0.0, 0.2, 1.0]] * 4):
        nodes, segments, meta = old_network(eye)
        meta["avascular_zone_outline_deg_mm"] = outline
        with pytest.raises(
            ValueError, match="'avascular_zone_outline_deg_mm' of the description"
        ):
            legacy_network(nodes, segments, meta)
        meta["avascular_zone_outline_mm"] = outline
        with pytest.raises(
            ValueError, match="'avascular_zone_outline_mm' of the description"
        ):
            legacy_network(nodes, segments, meta)


def test_the_flat_retina_of_networks_without_a_layer_file(eye: Tables) -> None:
    assert dict(FLAT_DEPTHS_UM) == {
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
    with pytest.raises(TypeError):
        FLAT_DEPTHS_UM["ILM"] = 5.0  # type: ignore[index]
    # with it the slabs of AngioVue and Triton are cut at 102 and 190 um and those of
    # PLEX Elite at 140 and 200 um
    surfaces = legacy_network(*old_network(eye))[3]
    for name, cuts in (
        ("angiovue_3mm", (102.0, 190.0)),
        ("triton_6mm", (102.0, 190.0)),
        ("plex_6mm", (140.0, 200.0)),
    ):
        top, bottom = slab_bounds(surfaces, PRESETS[name].slabs["deep"], 0.3, -0.2)
        assert (float(top), float(bottom)) == pytest.approx(cuts)
    # other depths can be given
    thinner = {name: 0.9 * depth for name, depth in FLAT_DEPTHS_UM.items()}
    given = legacy_network(*old_network(eye), depths_um=thinner)[3]
    assert float(given.boundary("OPL_ONL", 0.0, 0.0)) == pytest.approx(162.9)
    with pytest.raises(ValueError, match="Flat surfaces cannot be given"):
        legacy_network(*old_network(eye), depths_um={"ILM": 0.0, "CHOROID": 400.0})


def test_an_old_layer_file_is_completed(eye: Tables) -> None:
    """An inner surface at depth 0; Bruch's membrane where the file has ``z_rpe``; and
    the surface of the pigment epithelium above it by a quarter of the length of the
    outer segments, 80 um with a hump of 9 um about the fovea."""
    nodes, segments, meta = old_network(eye)
    grid = old_layer_grid(meta)
    before = fingerprint(nodes, segments, meta, grid)
    with pytest.raises(ValueError, match=r"lacks \['z_ilm', 'z_bm'\]"):
        from_layer_grid(grid)

    *made, surfaces = legacy_network(nodes, segments, meta, layer_grid=grid)

    assert fingerprint(nodes, segments, meta, grid) == before
    check_network(*made)
    described = surfaces.describe()
    assert described["kind"] == "layer grid"
    assert described["surfaces"] == [
        "ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "RPE", "BM", "ZEISS_OPL", "ZEISS_IPL",
    ]  # fmt: skip
    x, y = np.meshgrid(grid["x"], grid["y"])
    bruch = 1000.0 * grid["z_rpe"].astype(float)
    assert np.array_equal(surfaces.boundary("ILM", x, y), np.zeros(x.shape))
    assert np.allclose(surfaces.boundary("BM", x, y), bruch, rtol=0, atol=1e-9)
    # r is the distance from the fovea of the eye, which lies at (0.02, -0.01)
    r = np.hypot(x - 0.02, y + 0.01)
    above = 0.25 * (80.0 + 9.0 * np.exp(-((r / 0.5) ** 2)))
    assert np.allclose(surfaces.boundary("RPE", x, y), bruch - above, rtol=0, atol=1e-9)
    assert above.max() == pytest.approx(22.25, abs=0.01) and above.min() == pytest.approx(
        20.0, abs=0.1
    )
    for name, array in (("IPL_INL", "z_ipl_inl"), ("OPL_ONL", "z_opl_onl")):
        assert np.allclose(surfaces.boundary(name, x, y), 1000.0 * grid[array].astype(float))
    # the file has no surface between the outer layers; nothing in the chain reads one
    with pytest.raises(ValueError, match="have no 'ELM'"):
        surfaces.boundary("ELM", 0.0, 0.0)
    # every preset can cut its slabs from these surfaces
    for name in ("angiovue_3mm", "plex_3mm"):
        slabs = build_scene(*made, surfaces, small(name)).slabs
        assert all((slab.thickness_um >= 0).all() for slab in slabs.values())


def test_a_layer_file_of_the_exchange_format_is_taken_as_it_is(eye: Tables) -> None:
    nodes, segments, meta = old_network(eye)
    grid = layer_grid(meta)

    surfaces = legacy_network(nodes, segments, meta, layer_grid=grid)[3]

    assert surfaces.describe() == from_layer_grid(grid).describe()
    # of a file that lacks more than the adapter adds, the surfaces name what is missing
    broken = {
        name: array for name, array in old_layer_grid(meta).items() if name != "z_opl_onl"
    }
    with pytest.raises(ValueError, match=r"layer grid lacks \['z_opl_onl'\]"):
        legacy_network(nodes, segments, meta, layer_grid=broken)
    no_grid = {name: array for name, array in old_layer_grid(meta).items() if name != "x"}
    with pytest.raises(ValueError, match=r"layer grid lacks \['x'"):
        legacy_network(nodes, segments, meta, layer_grid=no_grid)
    with pytest.raises(ValueError, match="A layer grid is a dict of arrays"):
        legacy_network(nodes, segments, meta, layer_grid=[grid])  # type: ignore[arg-type]


def test_the_adapter_names_what_keeps_an_old_network_from_being_read(eye: Tables) -> None:
    nodes, segments, meta = old_network(eye)
    grid = old_layer_grid(meta)

    with pytest.raises(
        ValueError, match="flat surfaces .* or those of its layer file .*; both"
    ):
        legacy_network(nodes, segments, meta, depths_um=dict(FLAT_DEPTHS_UM), layer_grid=grid)
    with pytest.raises(ValueError, match="segments lack the column 'kind'"):
        legacy_network(nodes, segments.drop(columns=["kind"]), meta)
    with pytest.raises(ValueError, match=r"segments lack the columns \['bed'\]"):
        legacy_network(nodes, segments.drop(columns=["bed"]), meta)
    with pytest.raises(ValueError, match=r"description of the network lacks \['seed'\]"):
        legacy_network(nodes, segments, {k: v for k, v in meta.items() if k != "seed"})
    with pytest.raises(ValueError, match="Segment 3 has the kind 5; "):
        legacy_network(nodes, changed(segments, "kind", 3, 5), meta)
    with pytest.raises(ValueError, match="nodes of a network are a pandas DataFrame"):
        legacy_network(None, segments, meta)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match=r"description of a network \(meta\) is a dict"):
        legacy_network(nodes, segments, "old")  # type: ignore[arg-type]
    # a network of the exchange format is no old network. It has its roles and its
    # strands, which the adapter would replace without a word, and then no label of a
    # policy could be made of it: it is refused by what marks it, its version
    assert eye[2]["format_version"] == 1 and "strand" in eye[1]
    for of_the_format in (eye, (nodes, segments, {**meta, "format_version": 1})):
        with pytest.raises(
            ValueError,
            match=r"description of the network has a format_version \(1\): it is a "
            "network of the exchange format, which the instrument reads as it is, with "
            "the roles and the strands of its pieces",
        ):
            legacy_network(*of_the_format)
    assert fingerprint(nodes, segments, meta, grid) == fingerprint(
        *old_network(eye), old_layer_grid(meta)
    )


# ----------------------------------------------------------------------------
# the networks of the cache directory
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", [*CACHED, *WITHOUT_SUMS])
def test_a_cached_network_is_read_through_the_adapter(name: str) -> None:
    nodes, segments, meta, grid = cached(name)
    before = fingerprint(nodes, segments, meta, grid or {})
    with pytest.raises(ValueError, match=r"lacks \['format_version', 'avascular_zone'\]"):
        check_network(nodes, segments, meta)

    made_nodes, made_segments, made_meta, surfaces = legacy_network(
        nodes, segments, meta, layer_grid=grid
    )

    assert fingerprint(nodes, segments, meta, grid or {}) == before
    check_network(made_nodes, made_segments, made_meta)
    assert set(np.unique(made_segments["role"])) == set(roles())
    assert ("role_legacy" in made_segments) == (grid is not None)
    assert len(made_meta["avascular_zone"]["outline_mm"]) >= 58
    assert surfaces.describe()["kind"] == ("flat" if grid is None else "layer grid")
    if grid is not None:
        # Bruch's membrane is the z_rpe of the file, and the pigment epithelium lies 20
        # to 22.25 um above it
        x, y = np.meshgrid(grid["x"][::7], grid["y"][::7])
        above = surfaces.boundary("BM", x, y) - surfaces.boundary("RPE", x, y)
        assert 20.0 <= above.min() < above.max() <= 22.25 + 1e-9
        assert np.allclose(
            surfaces.boundary("BM", x, y), 1000.0 * grid["z_rpe"][::7, ::7].astype(float)
        )


# What the scenes of two cached networks hold: segments in the field, first cell and
# cells, and the share of the field over lumen in the superficial slab, the deep slab
# and both.
SCENES_OF_CACHED = {
    ("units_2001_3", "angiovue_3mm"): (86961, -2, 43, (0.2847, 0.2567, 0.4614)),
    ("2001_fovea6mm", "triton_6mm"): (347928, -2, 45, (0.3258, 0.2550, 0.4737)),
}


@pytest.mark.parametrize("name, device", list(SCENES_OF_CACHED))
def test_the_scene_of_a_cached_network(name: str, device: str) -> None:
    nodes, segments, meta, grid = cached(name)
    pieces, k_top, cells, fractions = SCENES_OF_CACHED[(name, device)]
    tables = legacy_network(nodes, segments, meta, layer_grid=grid)

    made = build_scene(*tables, PRESETS[device])

    assert made.legacy and made.counts["segments_in_field"] == pieces
    assert (made.grid.k_top, made.grid.cells) == (k_top, cells)
    assert made.counts["segments_outside_depth_axis"] == 0
    assert made.counts["segments_without_speed"] == 0
    found = made.counts["lumen_fraction"]
    assert [found[slab] for slab in ("superficial", "deep", "all")] == pytest.approx(
        fractions, abs=0.0005
    )
    # with its pieces and its slabs the scene is less than half of what the three
    # arrays of all its cells would take
    dense = 3 * made.grid.cells * made.grid.side_px**2
    assert made.nbytes < 0.5 * dense
    # three cells in the middle of its lumen are what the raster draws there from the
    # tables of the network, with every piece of it
    of_nodes, of_segments = tables[0], tables[1]
    a, b = (of_segments[end].to_numpy() for end in ("a", "b"))
    column = made.grid.column(of_nodes["x"].to_numpy())
    row = made.grid.row(of_nodes["y"].to_numpy())
    depth_um = 1000.0 * of_nodes["depth"].to_numpy()
    radius_mm = of_segments["radius"].to_numpy()
    with_lumen = made.grid.k_top + np.flatnonzero(made.occupied)
    middle = int(with_lumen[len(with_lumen) // 2])
    drawn = raster.occupancy(
        np.column_stack([column[a], row[a]]),
        np.column_stack([column[b], row[b]]),
        np.column_stack([depth_um[a], depth_um[b]]),
        1000.0 * radius_mm,
        made.grid.shape,
        made.grid.fine_um,
        middle - 1,
        3,
        flow_weight(of_segments["speed"].to_numpy(), radius_mm, made.preset, 0.9),
    )
    assert drawn.counts["pieces"] == len(of_segments) > pieces
    for number, k in enumerate(range(middle - 1, middle + 2)):
        cell = made.cell(k)
        assert cell.cover.any() and cell.moving is not cell.cover
        assert np.array_equal(cell.cover, drawn.cover[number]), k
        assert np.array_equal(cell.moving, drawn.moving[number]), k
        assert np.array_equal(cell.looks, drawn.looks[number]), k


# ----------------------------------------------------------------------------
# what a scene costs
# ----------------------------------------------------------------------------
# Makes a network of four capillary beds under two wide vessels, builds its scene in a
# process of its own and prints the pieces of the scene, the seconds, the peak of the
# process in MB (nan where the system does not keep it) and the size of the scene in MB.
COST_SCRIPT = """
import sys, time
import numpy as np, pandas as pd
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.scene import FLAT_DEPTHS_UM, _roles_written, build_scene
from vivarium_eye_vessels.octa.surfaces import flat
from vivarium_eye_vessels.retina import interchange

device, spacing = PRESETS[sys.argv[1]], float(sys.argv[2])
half = device.field_mm / 2 + 0.4
along = np.arange(-1.5 * half, 1.5 * half, 0.010)
lines = [
    (degrees, (m + 0.5) * spacing, 0.00325, depth, 3)
    for depth in (0.02, 0.05, 0.11, 0.16)
    for degrees in (25.0, 115.0)
    for m in range(-int(1.5 * half / spacing), int(1.5 * half / spacing))
]
lines += [(8.0, 0.3, 0.035, 0.045, 1), (97.0, -0.2, 0.045, 0.05, 2)]
places, tables, count = [], [], 0
for degrees, offset, radius, depth, kind in lines:
    angle = np.deg2rad(degrees)
    x = -offset * np.sin(angle) + along * np.cos(angle)
    y = offset * np.cos(angle) + along * np.sin(angle)
    inside = (np.abs(x[:-1] + x[1:]) <= 2 * half) & (np.abs(y[:-1] + y[1:]) <= 2 * half)
    first = count + np.flatnonzero(inside)
    places.append(np.column_stack([x, y, np.full(len(x), depth)]))
    tables.append(pd.DataFrame({"a": first, "b": first + 1, "radius": radius, "kind": kind}))
    count += len(x)
nodes = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
segments = pd.concat(tables, ignore_index=True)
segments["bed"] = 1
drawn, of_a_bed = _roles_written(
    interchange.TREE_ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS
)
segments["role"] = np.where(segments["kind"] == 3, of_a_bed, drawn)
segments["speed"] = 1.3
segments["strand"] = -1
segments["tree_segment"] = -1
meta = {
    "format_version": 1,
    "seed": 0,
    "field": {"centre": [0.0, 0.0], "side": device.field_mm, "margin": 0.4},
    "anat": {"fovea": [0.0, 0.0]},
    "avascular_zone": {"outline_mm": None},
}
began = time.perf_counter()
made = build_scene(nodes, segments, meta, flat(FLAT_DEPTHS_UM), device)
seconds = time.perf_counter() - began
# The peak of this process alone is the high-water mark of its own memory. The largest
# resident size that a system reports for a process can hold what the process that
# started it had taken, so it is not read in its place.
peak = float("nan")
try:
    with open("/proc/self/status") as status:
        marks = [line.split()[1] for line in status if line.startswith("VmHWM:")]
    peak = float(marks[0]) / 1024.0
except (OSError, IndexError):
    pass
print(made.counts["segments_in_field"], seconds, peak, made.nbytes / 2**20)
"""


@pytest.mark.parametrize(
    "device, spacing, segments, limit_gb",
    [("angiovue_3mm", 0.086, 90_000, 0.9), ("plex_6mm", 0.0815, 370_000, 2.0)],
)
def test_a_scene_stays_within_its_memory(
    device: str, spacing: float, segments: int, limit_gb: float
) -> None:
    """A 3 mm scene of 90,000 segments stays under 0.9 GB and a 6 mm scene of 370,000
    under 2 GB: the whole process, in which nothing else is done."""
    ran = subprocess.run(
        [sys.executable, "-c", COST_SCRIPT, device, str(spacing)],
        check=True,
        capture_output=True,
        text=True,
    )

    in_field, seconds, peak_mb, scene_mb = (float(number) for number in ran.stdout.split())

    print(
        f"\nscene of {in_field:,.0f} segments for {device}: {seconds:.1f} s, peak of the "
        f"process {peak_mb:.0f} MB, the scene {scene_mb:.0f} MB"
    )
    assert segments <= in_field < 1.1 * segments
    if math.isnan(peak_mb):
        pytest.skip("This system does not keep the peak of the memory of a process.")
    assert peak_mb < 1024.0 * limit_gb
    # and with room: the arrays of all cells are never in memory at once
    assert peak_mb < 0.6 * 1024.0 * limit_gb
