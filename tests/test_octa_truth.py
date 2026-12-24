"""The truth in depth of a scene, the instrument's cells beside it, and what a scan
could show.

One small eye is shared by most tests (``octa_helpers.eye_in_depth``): a network of the
exchange format in a field of 1 mm, with five drawn vessels, a mesh of capillaries for
each of the four beds, steep capillaries between the beds, a layer grid of eleven
sloped surfaces and a list of crossings. Its truth is drawn once, on 100 A-scans of
10 um and the standard depth axis, and held against the tables, against the layer file
read plainly, against the union of the tubes counted on lattice points, and against a
second computation of every number of the row of a scene. The numbers that need the
pieces drawn again are held, to the last bit, against the nine drawings of the rule
that define them, on depth axes that have grown as well, and what the numbers ask of
memory against the voxels of the truth. Two presets that are free of the notice see
the eye, one of one volume and one of two, each in a scan that did not move and in one
that did: the cells of their scenes are held against the scene, the largest cover over
a slab against the lumen label of the scan, and what a scan could show against the two
functions of the acquisition, with a blink and with a reflectance that takes the flow
to nothing.

Arrays have the order (depth, row, column). Nothing is read from outside the package.
"""

import functools
import inspect
import math
import os
import subprocess
import sys
import tracemalloc
import warnings
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from octa_helpers import (
    ARTERY,
    CAPILLARY,
    DEPTH_CROSSINGS,
    DEPTH_VESSELS,
    PATTERN,
    VEIN,
    Network,
    capillaries_by_their_beds,
    crossing_of,
    event,
    eye_in_depth,
    flat_layer_grid,
    little_eye,
    network,
    planted,
    roles,
    scan_with,
    strip,
    traced_peak,
    vessel,
)

from vivarium_eye_vessels.octa import labels as lb
from vivarium_eye_vessels.octa import truth, tubes
from vivarium_eye_vessels.octa.acquire import (
    Shot,
    acquire,
    cells_at_a_scans,
    looks_seen,
)
from vivarium_eye_vessels.octa.presets import PRESETS, preset
from vivarium_eye_vessels.octa.randomise import QUIET, Acquisition
from vivarium_eye_vessels.octa.scene import Scene, build_scene, legacy_network
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.retina import interchange

# The field of the shared eye and its pattern: 100 A-scans of 10 um, 4 x 4 sample lines.
CENTRE = (0.0, 0.0)
FIELD_MM = 1.0
A_SCANS = 100
PITCH_UM = 10.0
FINE = 4
# The two presets that see the eye, under no notice: one volume, and two.
DEVICES = ("plex_3mm", "angiovue_6mm_hd")
# The SHA-256 of all arrays of the truth of the shared eye (``truth.digest``).
DIGEST = "2e2e9790a8c5eed21f6223ce5e1cd0a6cab382190c965e15043142fe9cd60776"
# Lattice points of the union of tubes are about this far apart, um.
LATTICE_UM = 1.5
# The least length of vessel over the field with which the volume of a group is held, mm.
LEAST_LENGTH_MM = 5.0
# A place counts as off the faces of the voxels when it lies further from every face
# than this share of a voxel.
OFF_A_FACE = 1e-6


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# the shared eye, its truth, its scenes and its scans
# ----------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def the_eye() -> Network:
    """The shared eye: nodes, segments, description and layer grid."""
    return eye_in_depth()


def locked(arrays: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Arrays that several tests share, closed against a change."""
    for array in arrays.values():
        array.flags.writeable = False
    return arrays


@functools.lru_cache(maxsize=None)
def the_truth() -> dict[str, np.ndarray]:
    """The truth of the shared eye, in the frame of the eye."""
    return locked(truth.volume(*the_eye(), CENTRE, FIELD_MM, A_SCANS))


@functools.lru_cache(maxsize=None)
def the_measures() -> dict[str, Any]:
    """The numbers of the row of the shared eye."""
    return truth.measures(*the_eye(), the_truth(), CENTRE, FIELD_MM)


@functools.lru_cache(maxsize=None)
def the_scene(name: str) -> Scene:
    """The scene of the shared eye for one of the two presets, on the small pattern."""
    nodes, segments, meta, grid = the_eye()
    return build_scene(nodes, segments, meta, from_layer_grid(grid), preset(name, **PATTERN))


@functools.lru_cache(maxsize=None)
def the_cells(name: str) -> dict[str, np.ndarray]:
    """The cells of a scene of the shared eye, on the depth axis of its truth."""
    first_cell, cells = axis_of(the_truth())
    return locked(truth.cells(the_scene(name), first_cell, cells))


@functools.lru_cache(maxsize=None)
def a_shot(name: str, moving: bool) -> Shot:
    """A scan of the shared eye that did not move, or one in which B-scans and a strip
    of columns are displaced, one B-scan with a dark line."""
    made = the_scene(name)
    if not moving:
        return acquire(made, 11, Acquisition(motion=0.0))
    plans = [
        planted(
            A_SCANS,
            events=[
                event(30, (25.0, -15.0), hold=6, kind="dark", gain=0.5, width=1),
                event(71, (-40.0, 7.5), hold=3),
            ],
        )
    ]
    if made.preset.volumes == 2:
        plans.append(planted(A_SCANS, events=[event(55, (10.0, 30.0), hold=4)]))
    return scan_with(made, 12, Acquisition(), plans, [strip(1, 12, (-17.5, 22.5), 5)])


def axis_of(arrays: Mapping[str, np.ndarray]) -> tuple[int, int]:
    """The first cell and the number of cells of the depth axis of arrays."""
    return int(arrays["first_cell"][0]), int(arrays["lumen"].shape[0])


def shifts_of(shot: Shot) -> np.ndarray:
    """The shift of every A-scan in every volume of a shot, (volumes, rows, columns, 2)."""
    return np.stack([np.asarray(volume["shift_px"]) for volume in shot.record["volumes"]])


def read_by_volume(made: Scene, shot: Shot, first_cell: int, cells: int) -> list[np.ndarray]:
    """For every volume of a shot, where its A-scans read flow on a depth axis, by the
    two functions of the acquisition and nothing else: the signal of the cell without
    noise is above 0, and so are the looks that the A-scan sees there."""
    found = []
    for number, volume in enumerate(shot.record["volumes"]):
        read = cells_at_a_scans(
            made, shot.record["beam_um"], number, np.asarray(volume["shift_px"])
        )
        above = np.zeros(read.signal.shape[1:])
        one = np.zeros((cells, *above.shape), dtype=bool)
        for nth, k in enumerate(read.cells.tolist()):
            seen = looks_seen(read.lumen[nth], read.looks[nth], above, made.preset.looks_max)
            if 0 <= k - first_cell < cells:
                one[k - first_cell] = (read.signal[nth] > 0) & (seen > 0)
            with np.errstate(under="ignore"):
                above = above + read.lumen[nth].astype(np.float64) * read.looks[nth]
        found.append(one)
    return found


def cover_of_the_scene(made: Scene) -> np.ndarray:
    """The cover of every cell of a scene on its whole fine grid, beside the field as
    well: (cells of the scene, fine rows, fine columns)."""
    grid = made.grid
    return np.stack([made.cell(k).cover for k in range(grid.k_top, grid.k_bottom)])


def fine(of_a_scans: np.ndarray) -> np.ndarray:
    """A map of the A-scans on their fine pixels: every value sixteen times."""
    return np.repeat(np.repeat(of_a_scans, FINE, axis=-2), FINE, axis=-1)


# ----------------------------------------------------------------------------
# the arrays of a truth file
# ----------------------------------------------------------------------------
def test_the_types_of_the_file_and_the_values_without_a_vessel() -> None:
    arrays = the_truth()
    described = truth.VOLUMES["truth"]
    first_cell, cells = axis_of(arrays)

    assert list(arrays) == list(described)
    assert (first_cell, cells) == (truth.FIRST_CELL, truth.CELLS) == (-4, 64)
    expected = {
        "lumen": "uint16",
        "vessel": "uint8",
        "piece": "int32",
        "kind": "uint8",
        "bed": "int8",
        "calibre_um": "float32",
        "centreline": "int32",
        "kinds": "uint8",
        "beds": "uint8",
        "layer": "uint8",
    }
    for name, dtype in expected.items():
        assert arrays[name].dtype == np.dtype(dtype) == np.dtype(described[name]["dtype"])
        assert arrays[name].shape == (cells, A_SCANS, A_SCANS), name
        assert described[name]["axes"] == ("depth", "row", "column")
        assert described[name]["shape"] == ("cells", "a_scans", "a_scans")
    for name in ("origin_mm", "step_mm"):
        assert arrays[name].dtype == np.float64 and arrays[name].shape == (3,)
    for name in ("first_cell", "lines"):
        assert arrays[name].dtype == np.int64 and arrays[name].shape == (1,)
    assert arrays["lines"].tolist() == [tubes.lines_per_a_scan(PITCH_UM)] == [4]
    assert arrays["step_mm"].tolist() == [0.005, -0.01, 0.01]
    assert arrays["origin_mm"].tolist() == [-0.0175, 0.495, -0.495]

    # what a voxel without a vessel holds, array by array, as the table says it
    empty = arrays["lumen"] == 0
    assert empty.any() and not empty.all()
    without = {"piece": -1, "kind": 0, "bed": -1, "calibre_um": 0, "kinds": 0, "beds": 0}
    for name, none in without.items():
        assert described[name]["none"] == none
        assert (arrays[name][empty] == none).all() and (arrays[name][~empty] != none).all()
    assert described["lumen"]["none"] == described["vessel"]["none"] == 0
    assert described["centreline"]["none"] == -1 and described["layer"]["none"] is None
    assert int(arrays["centreline"].min()) == -1 and int(arrays["vessel"].min()) == 0
    assert set(np.unique(arrays["vessel"]).tolist()) == {0, 1}
    assert int(arrays["lumen"].max()) == truth.UNITS == 20480
    # the codes of the table are those of the exchange format and of the arrays
    assert dict(described["kind"]["codes"]) == interchange.KIND_NAMES
    assert [code for code, _ in described["bed"]["codes"]] == [0, 1, 2, 3, 4]
    assert [code for code, _ in described["layer"]["codes"]] == list(range(12))
    assert set(np.unique(arrays["kind"]).tolist()) == {0, 1, 2, 3}
    assert set(np.unique(arrays["bed"]).tolist()) == {-1, 0, 1, 2, 3, 4}
    for entry in (e for of_file in truth.VOLUMES.values() for e in of_file.values()):
        assert list(entry) == [
            "dtype",
            "axes",
            "shape",
            "unit",
            "codes",
            "none",
            "several",
            "definition",
        ]
        assert entry["definition"].endswith(".") and len(entry["axes"]) in (
            0,
            len(entry["shape"]),
        )
    # the numbers in the sentences are those of the module, and the rule of a shift is
    # the one that a file of a scan is read by
    assert (truth.UNITS, truth.UNITS // 2, f"{truth.UNITS:,}") == (20480, 10240, "20,480")
    assert described["lumen"]["unit"] == "units; the share is `lumen / 20480`"
    assert (
        "1 where `lumen >= 10240` (half of the 20,480 units of a voxel) or"
        in described["vessel"]["definition"]
    )
    assert truth.VOLUMES["cells"]["cover"]["unit"] == "share x 255"
    assert truth.VOLUMES["cells"]["cover"]["shape"] == ("cells", "4 a_scans", "4 a_scans")
    assert "the depths from 5 (first_cell + k) um" in described["first_cell"]["definition"]
    said = truth.VOLUMES["shown"]["shift_px"]["definition"]
    assert "at the fine columns C + x and the fine rows R - y of its own fine pixels" in said
    assert "lies outside 0 to 4 `a_scans` - 1" in said
    # and the dictionary says the one limit of the two lines that find a voxel
    assert "they may give either neighbour" in described["step_mm"]["definition"]

    # a network without a piece in its tables gives a file without a vessel
    nodes, segments, meta, grid = the_eye()
    none = truth.volume(nodes, segments.iloc[:0], meta, grid, CENTRE, FIELD_MM, A_SCANS)
    truth.check(none, segments.iloc[:0])
    assert list(none) == list(arrays) and axis_of(none) == (first_cell, cells)
    for name, value in {**without, "lumen": 0, "vessel": 0, "centreline": -1}.items():
        assert (none[name] == value).all() and none[name].dtype == arrays[name].dtype
    assert np.array_equal(none["layer"], arrays["layer"])

    # and the two files beside the truth have the arrays that the table gives them
    for name in DEVICES:
        made = the_scene(name)
        of_scan = truth.shown(made, a_shot(name, False), first_cell, cells)
        sizes = {
            "cells": cells,
            "a_scans": A_SCANS,
            "4 a_scans": FINE * A_SCANS,
            "volumes": made.preset.volumes,
        }
        for folder, held in (("cells", the_cells(name)), ("shown", of_scan)):
            names = [
                pattern.replace("<slab>", slab)
                for pattern in truth.VOLUMES[folder]
                for slab in (made.preset.slabs if "<slab>" in pattern else [""])
            ]
            assert sorted(held) == sorted(names)
            for pattern, entry in truth.VOLUMES[folder].items():
                for slab in made.preset.slabs if "<slab>" in pattern else [""]:
                    array = held[pattern.replace("<slab>", slab)]
                    shape = tuple(sizes.get(side, side) for side in entry["shape"])
                    assert array.dtype == np.dtype(entry["dtype"]) and array.shape == shape


def test_the_arrays_are_of_one_mind() -> None:
    arrays = the_truth()
    _, segments, _, _ = the_eye()
    lumen, piece, kind, bed = (arrays[name] for name in ("lumen", "piece", "kind", "bed"))

    has = lumen > 0
    for name, there in (
        ("piece", piece >= 0),
        ("kind", kind > 0),
        ("bed", bed >= 0),
        ("calibre_um", arrays["calibre_um"] > 0),
        ("kinds", arrays["kinds"] > 0),
        ("beds", arrays["beds"] > 0),
    ):
        assert np.array_equal(there, has), name
    assert (arrays["kinds"][has] & (1 << (kind[has] - 1))).all()
    assert (arrays["beds"][has] & (1 << bed[has].astype(np.uint8))).all()
    hard = (lumen >= 10240) | (arrays["centreline"] >= 0)
    assert np.array_equal(arrays["vessel"], hard.astype(np.uint8))
    truth.check(arrays, segments)
    truth.check(truth.flipped(arrays), segments)

    # a file in which one of these fails is refused, with the name of the array
    empty = tuple(int(n) for n in np.argwhere(~has & (arrays["centreline"] < 0))[0])
    full = tuple(int(n) for n in np.argwhere(has & (lumen < 10240) & (kind == CAPILLARY))[0])
    two = tuple(int(n) for n in np.argwhere((arrays["kinds"] == 5) & (kind == ARTERY))[0])
    wide = tuple(
        int(n) for n in np.argwhere((lumen >= 10240) & (arrays["centreline"] < 0))[0]
    )
    broken: list[tuple[str, str, tuple[int, ...], Any]] = [
        ("lumen", "piece", empty, 7),
        ("piece", "piece", full, -1),
        ("kind", "kind", full, 0),
        ("bed", "bed", full, -1),
        ("calibre_um", "calibre_um", full, 0.0),
        ("kinds", "kinds", full, 0),
        ("beds", "beds", full, 0),
        ("kind", "kind", full, ARTERY),
        ("bed", "bed", full, 4),
        ("calibre_um", "calibre_um", full, 9.75),
        ("kinds", "kinds", two, 4),
        ("beds", "beds", full, 32),
        ("vessel", "vessel", empty, 1),
        ("centreline", "vessel", empty, 0),
        ("centreline", "centreline", empty, len(segments)),
        ("layer", "layer", empty, 12),
        ("lines", "lines", (0,), 6),
        ("lumen", "lumen", wide, truth.UNITS + 1),
        ("piece", "piece", wide, len(segments)),
        ("piece", "piece", empty, -2),
        ("centreline", "centreline", empty, -2),
    ]
    for changed, named, voxel, value in broken:
        other = {name: array.copy() for name, array in arrays.items()}
        assert other[changed][voxel] != value
        other[changed][voxel] = value
        with pytest.raises(ValueError, match=f"'{named}'"):
            truth.check(other, segments)
    # and so are an array more or fewer, another type and another shape
    with pytest.raises(ValueError, match=r"\['speed'\] more"):
        truth.check({**arrays, "speed": lumen}, segments)
    with pytest.raises(ValueError, match=r"\['vessel'\] fewer"):
        truth.check({n: a for n, a in arrays.items() if n != "vessel"}, segments)
    with pytest.raises(ValueError, match="'lumen' is not an array of the type uint16"):
        truth.check({**arrays, "lumen": lumen.astype(np.float32)}, segments)
    with pytest.raises(ValueError, match="'layer' has the shape"):
        truth.check({**arrays, "layer": arrays["layer"][1:]}, segments)


def test_kind_bed_and_calibre_are_those_of_the_piece_in_the_segment_table() -> None:
    arrays = the_truth()
    _, segments, _, _ = the_eye()
    voxels = np.argwhere(arrays["piece"] >= 0)
    rows = arrays["piece"][arrays["piece"] >= 0]

    assert len(voxels) > 30_000 and len(np.unique(rows)) > 5_000
    of_table = segments.iloc[rows]
    at = tuple(voxels.T)
    assert np.array_equal(arrays["kind"][at], of_table["kind"].to_numpy())
    assert np.array_equal(arrays["bed"][at], of_table["bed"].to_numpy())
    calibre = (2.0 * (of_table["radius"].to_numpy() * 1000.0)).astype(np.float32)
    assert np.array_equal(arrays["calibre_um"][at], calibre)
    assert set(np.unique(calibre).tolist()) == {6.0, 6.5, 20.0, 24.0, 30.0, 44.0, 52.0}
    # one voxel by hand: the centre of the widest artery, where it is all lumen
    x, y, artery_um, vein_um = crossing_of("artery_above", "vein")
    column, row = int((x + 0.5) * A_SCANS), int((0.5 - y) * A_SCANS)
    cell = int(artery_um // 5) - truth.FIRST_CELL
    assert arrays["lumen"][cell, row, column] == truth.UNITS
    assert arrays["calibre_um"][cell, row, column] == 44.0
    assert (arrays["kind"][cell, row, column], arrays["bed"][cell, row, column]) == (
        ARTERY,
        1,
    )
    # under it lies the vein, which is wider
    below = int(vein_um // 5) - truth.FIRST_CELL
    assert arrays["calibre_um"][below, row, column] == 52.0
    assert arrays["kind"][below, row, column] == VEIN


def test_vessel_is_half_lumen_or_a_centre_line() -> None:
    arrays = the_truth()
    nodes, segments, _, _ = the_eye()
    lumen, vessel, centreline = arrays["lumen"], arrays["vessel"], arrays["centreline"]

    assert np.array_equal(vessel > 0, (lumen >= truth.UNITS // 2) | (centreline >= 0))
    half, on_line = lumen >= truth.UNITS // 2, centreline >= 0
    assert (half & ~on_line).any() and (on_line & ~half).any() and (half & on_line).any()

    # a capillary is thinner than a voxel: along its whole line every voxel is vessel,
    # though most of those voxels are less than half lumen
    capillary = np.flatnonzero((segments["kind"] == CAPILLARY).to_numpy())
    place = nodes[["depth", "y", "x"]].to_numpy()
    start = place[segments["a"].to_numpy()[capillary]]
    end = place[segments["b"].to_numpy()[capillary]]
    marked = below_half = 0
    for share in np.linspace(0.02, 0.98, 25):
        along = start + share * (end - start)
        index = (along - arrays["origin_mm"]) / arrays["step_mm"] + 0.5
        voxel = np.floor(index).astype(int)
        inside = ((voxel >= 0) & (voxel < lumen.shape)).all(axis=1)
        inside &= (np.abs(index - np.rint(index)) > OFF_A_FACE).all(axis=1)
        k, i, j = voxel[inside].T
        assert (vessel[k, i, j] == 1).all() and (centreline[k, i, j] >= 0).all()
        marked += int(inside.sum())
        below_half += int((lumen[k, i, j] < truth.UNITS // 2).sum())
    assert marked > 100_000 and below_half > 0.6 * marked
    # the voxels on the centre line of a capillary alone: every one of them is vessel
    of_capillary = on_line & np.isin(centreline, capillary)
    assert (lumen[of_capillary] < truth.UNITS // 2).mean() > 0.6
    # a voxel of exactly half off every centre line is vessel: beside a lumen of 20 um
    # along the beam about the centre of an A-scan, 8 of the 16 lines of a neighbour lie
    # inside it
    beside = truth.volume(*along_the_beam(0.005, -0.005, 20.0), CENTRE, FIELD_MM, A_SCANS)
    assert beside["lumen"][24, 50, 51] == 10240 and beside["centreline"][24, 50, 51] == -1
    assert beside["vessel"][24, 50, 51] == 1 and beside["lumen"][24, 50, 50] == truth.UNITS


def layers_read_plainly(
    grid: Mapping[str, np.ndarray], arrays: Mapping[str, np.ndarray]
) -> np.ndarray:
    """The layer of every voxel from a layer grid, one A-scan and one surface at a
    time: the depth of a surface at the centre of the A-scan, read between the four
    grid points about it, and for every cell the number of surfaces that do not lie
    below its centre."""
    origin, step = arrays["origin_mm"], arrays["step_mm"]
    cells, rows, columns = arrays["lumen"].shape
    centres_um = [5.0 * (int(arrays["first_cell"][0]) + k) + 2.5 for k in range(cells)]
    grid_x, grid_y = grid["x"].tolist(), grid["y"].tolist()
    layer = np.zeros((cells, rows, columns), dtype=np.uint8)
    for i in range(rows):
        y = float(origin[1] + i * step[1])
        at_y = max(n for n in range(len(grid_y) - 1) if grid_y[n] <= y)
        along = (y - grid_y[at_y]) / (grid_y[at_y + 1] - grid_y[at_y])
        for j in range(columns):
            x = float(origin[2] + j * step[2])
            at_x = max(n for n in range(len(grid_x) - 1) if grid_x[n] <= x)
            across = (x - grid_x[at_x]) / (grid_x[at_x + 1] - grid_x[at_x])
            depths_um = []
            for name in interchange.SURFACES:
                corner = 1000.0 * grid[name][at_y : at_y + 2, at_x : at_x + 2].astype(float)
                here = (1.0 - across) * corner[0, 0] + across * corner[0, 1]
                there = (1.0 - across) * corner[1, 0] + across * corner[1, 1]
                depths_um.append((1.0 - along) * here + along * there)
            layer[:, i, j] = [
                sum(depth <= centre for depth in depths_um) for centre in centres_um
            ]
    return layer


def test_the_layer_of_a_voxel_is_that_of_the_layer_file_read_plainly() -> None:
    arrays = the_truth()
    nodes, segments, meta, grid = the_eye()

    assert len(interchange.SURFACES) == 11
    assert np.array_equal(arrays["layer"], layers_read_plainly(grid, arrays))
    # the surfaces are sloped: the plane from 60 to 65 um holds two layers
    assert np.unique(arrays["layer"][16]).tolist() == [2, 3]
    assert set(np.unique(arrays["layer"]).tolist()) == set(range(10))
    # the widest artery rises above the inner surface: its lumen there is in layer 0,
    # in the cells above the membrane and in no other
    above = (arrays["layer"] == 0) & (arrays["lumen"] > 0)
    assert above.any() and set(np.unique(arrays["kind"][above]).tolist()) <= {
        ARTERY,
        CAPILLARY,
    }
    assert int(np.argwhere(above)[:, 0].max()) < -truth.FIRST_CELL
    assert (arrays["layer"][: -truth.FIRST_CELL] == 0).all()
    assert (arrays["layer"][-truth.FIRST_CELL :] > 0).all()

    # a thin retina has all twelve: every surface at 0.4 of its depth
    thin = {name: array.copy() for name, array in grid.items()}
    for name in interchange.SURFACES:
        thin[name] = (0.4 * grid[name]).astype(np.float32)
    of_thin = truth.volume(nodes, segments, meta, thin, CENTRE, FIELD_MM, A_SCANS)
    assert set(np.unique(of_thin["layer"]).tolist()) == set(range(12))
    assert np.array_equal(of_thin["layer"], layers_read_plainly(thin, of_thin))
    # the layers do not depend on the pieces, and nothing else on the layers
    assert all(
        np.array_equal(of_thin[name], arrays[name]) for name in arrays if name != "layer"
    )
    # the inner surface is that of the layer file and not the zero of depth: with it
    # 12 um above, the centres at -17.5 and -12.5 um lie above it, those at -7.5 and
    # -2.5 um below, and nothing changes from the zero of depth down
    raised = {**grid, "z_ilm": np.full_like(grid["z_ilm"], -0.012)}
    of_raised = truth.volume(
        nodes, segments.iloc[:0], meta, raised, CENTRE, FIELD_MM, A_SCANS
    )
    assert (of_raised["layer"][:2] == 0).all() and (of_raised["layer"][2:4] == 1).all()
    assert np.array_equal(of_raised["layer"][4:], arrays["layer"][4:])
    # "at or above": a surface exactly at the centre of a voxel is counted. 62.5 um is
    # the centre of the cell from 60 to 65 um and 0.0625 mm a number of a layer file;
    # on a grid whose points are the centres of the A-scans a surface is read as it is
    level = one_vessel(100.0)
    first = truth.volume(*level, CENTRE, FIELD_MM, A_SCANS)
    on_centres = {
        "x": first["origin_mm"][2] + np.arange(A_SCANS) * first["step_mm"][2],
        "y": (first["origin_mm"][1] + np.arange(A_SCANS) * first["step_mm"][1])[::-1],
    }
    for name in interchange.SURFACES:
        depth_mm = 0.0625 if name == "z_gcl_ipl" else level[3][name][0, 0]
        on_centres[name] = np.full((A_SCANS, A_SCANS), depth_mm, dtype=np.float32)
    of_level = truth.volume(*level[:3], on_centres, CENTRE, FIELD_MM, A_SCANS)
    assert float(np.float32(0.0625)) * 1000.0 == 62.5 == 5.0 * (16 + truth.FIRST_CELL) + 2.5
    assert [np.unique(plane).tolist() for plane in of_level["layer"][15:18]] == [
        [2],
        [3],
        [3],
    ]
    # a layer file of before the exchange format has fewer surfaces, and gets no truth
    six = {name: array for name, array in grid.items() if name not in ("z_elm", "z_ez")}
    with pytest.raises(ValueError, match=r"lacks \['z_elm', 'z_ez'\]"):
        truth.volume(nodes, segments, meta, six, CENTRE, FIELD_MM, A_SCANS)


def one_vessel(depth_um: float, y_mm: float = 0.0, lumen_um: float = 10.0) -> Network:
    """A network of one level capillary along x at a depth, with a flat layer grid and
    a description that lists no crossing."""
    nodes, segments, meta = network([vessel((0.0, y_mm), 0.0, lumen_um, depth_um)])
    return nodes, segments, {**meta, "crossings": []}, flat_layer_grid(meta["field"])


def along_the_beam(x_mm: float, y_mm: float, lumen_um: float) -> Network:
    """A network of one piece along the beam at a place, from 40 to 140 um of depth,
    with a flat layer grid and a description that lists no crossing."""
    _, segments, meta, grid = one_vessel(100.0)
    nodes = pd.DataFrame({"x": [x_mm, x_mm], "y": [y_mm, y_mm], "depth": [0.040, 0.140]})
    return nodes, segments.iloc[:1].assign(a=0, b=1, radius=lumen_um / 2000.0), meta, grid


def test_the_standard_axis_and_how_it_grows() -> None:
    nodes, segments, meta, grid = the_eye()

    assert (truth.FIRST_CELL, truth.CELLS, truth.BLOCK_CELLS, truth.MOST_CELLS) == (
        -4,
        64,
        16,
        128,
    )
    assert truth.depth_axis(nodes, segments, CENTRE, FIELD_MM) == (-4, 64)
    planted_depths = {
        150.0: (-4, 64),
        -14.9: (-4, 64),
        -15.0: (-4, 64),
        -15.1: (-20, 80),
        -95.0: (-20, 80),
        294.9: (-4, 64),
        295.1: (-4, 80),
        -180.0: (-52, 112),
        455.0: (-4, 96),
        455.1: (-4, 112),
        535.0: (-4, 112),
    }
    for depth_um, axis in planted_depths.items():
        one = one_vessel(depth_um)
        assert truth.depth_axis(one[0], one[1], CENTRE, FIELD_MM) == axis, depth_um
        arrays = truth.volume(*one, CENTRE, FIELD_MM, A_SCANS)
        assert axis_of(arrays) == axis
        assert arrays["origin_mm"][0] == (5.0 * axis[0] + 2.5) / 1000.0
        # no lumen lies outside the axis: a far longer one holds the same units
        pieces, plane = truth.tubes_of(one[0], one[1], CENTRE, FIELD_MM, A_SCANS)
        whole = tubes.shares(pieces, plane, -400.0, 5.0, 240)["lumen"].sum(dtype=np.int64)
        assert int(arrays["lumen"].sum(dtype=np.int64)) == int(whole) > 0
        # the lumen is held where the sample lines find it, 1.25 um beside the axis
        planes = np.flatnonzero(arrays["lumen"].any(axis=(1, 2)))
        half_um = math.sqrt(5.0 * 5.0 - 1.25 * 1.25)
        assert planes[0] == (depth_um - half_um) // 5.0 - axis[0]
        assert planes[-1] == (depth_um + half_um) // 5.0 - axis[0]
    # "until it holds every lumen": the lumens planted at -15 and -95 um end exactly
    # at the top of an axis, which holds them and does not grow
    for depth_um, top_um in ((-15.0, -20.0), (-95.0, -100.0)):
        pieces, _ = truth.tubes_of(*one_vessel(depth_um)[:2], CENTRE, FIELD_MM, A_SCANS)
        tops = pieces.ends_um[:, :, 2].min(axis=1) - pieces.radius_um
        assert float(tops.min()) == float(tops.max()) == top_um
        assert top_um == 5.0 * planted_depths[depth_um][0]
    # a lumen above and one below grow the axis at both ends
    above, below = one_vessel(-40.0), one_vessel(330.0, y_mm=0.1)
    both_nodes = pd.concat([above[0], below[0]], ignore_index=True)
    lower = below[1].assign(a=below[1]["a"] + len(above[0]), b=below[1]["b"] + len(above[0]))
    both = pd.concat([above[1], lower], ignore_index=True)
    assert truth.depth_axis(both_nodes, both, CENTRE, FIELD_MM) == (-20, 96)
    # more than the most cells are refused, with the depth that asks for them
    with pytest.raises(ValueError, match=r"would need 144 cells .* to 630\.0 um .* 128"):
        truth.depth_axis(*one_vessel(625.0)[:2], CENTRE, FIELD_MM)
    with pytest.raises(ValueError, match="MOST_CELLS = 128"):
        truth.volume(*one_vessel(625.0), CENTRE, FIELD_MM, A_SCANS)
    # a piece that cannot reach the field asks for nothing
    beside = one_vessel(625.0, y_mm=0.52)
    assert truth.depth_axis(beside[0], beside[1], CENTRE, FIELD_MM) == (-4, 64)
    assert not truth.volume(*beside, CENTRE, FIELD_MM, A_SCANS)["lumen"].any()
    reaching = one_vessel(625.0, y_mm=0.504)
    with pytest.raises(ValueError, match="would need 144 cells"):
        truth.depth_axis(reaching[0], reaching[1], CENTRE, FIELD_MM)
    # what cannot be drawn as tubes has no axis: the tables that the truth refuses are
    # refused here, by the row of the piece
    for column, wrong in (("depth", np.nan), ("x", np.nan), ("y", np.inf)):
        astray = nodes.copy()
        astray.loc[int(segments["b"].iloc[7]), column] = wrong
        with pytest.raises(ValueError, match="ends_um of row 7 is "):
            truth.depth_axis(astray, segments, CENTRE, FIELD_MM)
    for column, wrong, named in (
        ("radius", np.nan, "radius_um of row 3 is nan"),
        ("radius", -0.0065, "radius_um of row 3 is -6.5: a lumen radius is not"),
        ("kind", 4, "kind of row 3 is 4"),
        ("bed", 5, "bed of row 3 is 5"),
    ):
        other = segments.assign(
            **{column: segments[column].where(segments.index != 3, wrong)}
        )
        with pytest.raises(ValueError, match=named):
            truth.depth_axis(nodes, other, CENTRE, FIELD_MM)
        with pytest.raises(ValueError, match=named):
            truth.volume(nodes, other, meta, grid, CENTRE, FIELD_MM, A_SCANS)


def test_the_arrays_of_the_helper_network_have_this_digest() -> None:
    """The same network gives the same arrays wherever they are drawn: the tubes, and
    with them the layers, the calibres and the grid numbers, which the digest of the
    rule does not cover. The nodes of the eye are whole numbers of steps of 2^-20 mm."""
    arrays = the_truth()
    nodes, _, _, _ = the_eye()
    steps = nodes[["x", "y", "depth"]].to_numpy() * 2.0**20

    assert np.array_equal(steps, np.rint(steps))
    assert truth.digest(arrays) == DIGEST
    # the digest is of names, types, shapes and bytes, in the order of the names
    assert truth.digest(dict(reversed(list(arrays.items())))) == DIGEST
    for name in arrays:
        changed = arrays[name].copy()
        changed.reshape(-1)[-1] += 1
        assert truth.digest({**arrays, name: changed}) != DIGEST, name
    assert truth.digest({**arrays, "lumen": arrays["lumen"].view(np.int16)}) != DIGEST
    assert truth.digest({**arrays, "lines": arrays["lines"].reshape(1, 1)}) != DIGEST
    assert truth.digest({**arrays, "more": arrays["lines"]}) != DIGEST
    assert truth.digest(truth.flipped(arrays)) != DIGEST


def test_a_field_at_the_edge_of_a_network_is_refused() -> None:
    nodes, segments, meta, grid = the_eye()
    held = meta["field"]["side"] / 2 + meta["field"]["margin"]
    pieces, plane = truth.tubes_of(nodes, segments, CENTRE, FIELD_MM, A_SCANS)
    along = pieces.ends_um[:, 1] - pieces.ends_um[:, 0]
    longest = float(np.sqrt((along * along).sum(axis=1)).max())
    widest = float(pieces.radius_um.max())
    spare_mm = (widest + longest / 2.0) / 1000.0

    assert (widest, held) == (26.0, 0.9) and 11.0 < longest < 11.5
    room = held - FIELD_MM / 2
    for axis, (low, high) in enumerate(
        (("smaller x", "greater x"), ("smaller y", "greater y"))
    ):
        for way, side in ((-1.0, low), (1.0, high)):
            centre = [0.0, 0.0]
            centre[axis] = way * (room - spare_mm - 1e-6)
            taken = truth.volume(
                nodes, segments, meta, grid, tuple(centre), FIELD_MM, A_SCANS
            )
            assert taken["lumen"].any()
            centre[axis] = way * (room - spare_mm + 1e-6)
            with pytest.raises(
                ValueError, match=f"edge of its network on the side of {side}"
            ):
                truth.volume(nodes, segments, meta, grid, tuple(centre), FIELD_MM, A_SCANS)
    with pytest.raises(
        ValueError, match=r"26\.0 um\) and half of their longest piece of 11\.\d um\. A"
    ):
        truth.volume(nodes, segments, meta, grid, (0.39, 0.0), FIELD_MM, A_SCANS)
    with pytest.raises(
        ValueError, match=r"end 10\.0 um beyond it, and the truth needs 31\.\d um"
    ):
        truth.volume(nodes, segments, meta, grid, (0.39, 0.0), FIELD_MM, A_SCANS)

    # why: a piece just outside field and margin is not in the tables. With its middle
    # on their edge the longest and widest piece reaches the field that is refused and
    # not the one that is taken
    def with_a_piece_outside(centre_x: float) -> tuple[int, int]:
        of_field, plane = truth.tubes_of(nodes, segments, (centre_x, 0.0), FIELD_MM, A_SCANS)
        edge_um = (held - (centre_x - FIELD_MM / 2)) * 1000.0
        outside = np.array(
            [[[edge_um - longest / 2, 500.0, 60.0], [edge_um + longest / 2, 500.0, 60.0]]]
        )
        more = tubes.Tubes(
            np.concatenate([of_field.ends_um, outside]),
            np.append(of_field.radius_um, widest),
            np.append(of_field.kind, VEIN),
            np.append(of_field.bed, 1),
            np.append(of_field.row, len(of_field.row)),
        )
        drawn = [
            int(tubes.shares(each, plane, -20.0, 5.0, 64)["lumen"].sum(dtype=np.int64))
            for each in (of_field, more)
        ]
        return drawn[0], drawn[1]

    without, with_it = with_a_piece_outside(room - spare_mm - 0.0005)
    assert without == with_it
    without, with_it = with_a_piece_outside(room - spare_mm + 0.005)
    assert without < with_it
    # a scan that moved reads beside the field, and needs that much more
    shifts = np.zeros((A_SCANS, A_SCANS, 2), dtype=np.int64)
    shifts[40:46, :, 0] = 8
    near = (room - spare_mm - 0.019, 0.0)
    assert truth.volume(nodes, segments, meta, grid, near, FIELD_MM, A_SCANS)["lumen"].any()
    with pytest.raises(ValueError, match="and 20 um for the shifts"):
        truth.volume(nodes, segments, meta, grid, near, FIELD_MM, A_SCANS, shifts)
    # a shift is counted in fine pixels, a quarter of an A-scan, also where an A-scan
    # has 8 x 8 sample lines: on 80 A-scans of 12.5 um 8 fine pixels are 25 um
    coarse = truth.volume(nodes, segments, meta, grid, CENTRE, FIELD_MM, 80)
    truth.check(coarse, segments)
    assert coarse["lines"].tolist() == [8] and int(coarse["lumen"].max()) == truth.UNITS
    assert float(coarse["lumen"].sum(dtype=np.int64)) * 1.25**2 == pytest.approx(
        float(the_truth()["lumen"].sum(dtype=np.int64)), rel=1e-3
    )
    with pytest.raises(ValueError, match="and 25 um for the shifts"):
        truth.volume(nodes, segments, meta, grid, (0.39, 0.0), FIELD_MM, 80, shifts[:80, :80])
    # and 4 fine pixels down are one A-scan there too
    level = one_vessel(100.0, y_mm=0.003)
    down = np.zeros((80, 80, 2), dtype=np.int64)
    down[:, 20:30, 1] = -4
    still = truth.volume(*level, CENTRE, FIELD_MM, 80)
    moved = truth.volume(*level, CENTRE, FIELD_MM, 80, down)
    assert still["lines"].tolist() == [8]
    assert still["lumen"][:, 39].any() and still["lumen"][:, 40].any()
    assert np.array_equal(moved["lumen"][:, :-1, 20:30], still["lumen"][:, 1:, 20:30])
    assert np.array_equal(moved["lumen"][:, :, :20], still["lumen"][:, :, :20])
    assert not np.array_equal(moved["lumen"], still["lumen"])

    # the other doors: a column, the field of the description, the shifts, the pitch
    with pytest.raises(ValueError, match="nodes of the network lack the column 'depth'"):
        truth.volume(
            nodes.drop(columns="depth"), segments, meta, grid, CENTRE, FIELD_MM, A_SCANS
        )
    with pytest.raises(ValueError, match="segments of the network lack the column 'bed'"):
        truth.volume(
            nodes, segments.drop(columns="bed"), meta, grid, CENTRE, FIELD_MM, A_SCANS
        )
    for described in ({}, {"field": {"centre": [0.0, 0.0], "side": 1.0}}, None):
        with pytest.raises(ValueError, match="lacks its 'field'"):
            truth.volume(nodes, segments, described, grid, CENTRE, FIELD_MM, A_SCANS)
    with pytest.raises(ValueError, match=r"of the shape \(100, 100, 2\)"):
        truth.volume(nodes, segments, meta, grid, CENTRE, FIELD_MM, A_SCANS, shifts[:50])
    with pytest.raises(ValueError, match="whole fine pixels"):
        truth.volume(nodes, segments, meta, grid, CENTRE, FIELD_MM, A_SCANS, shifts * 0.5)
    with pytest.raises(ValueError, match="A pitch of 25 um is above 20 um"):
        truth.volume(nodes, segments, meta, grid, CENTRE, FIELD_MM, 40)
    astray = nodes.copy()
    astray.loc[int(segments["b"].iloc[7]), "depth"] = np.nan
    with pytest.raises(ValueError, match="ends_um of row 7 is "):
        truth.volume(astray, segments, meta, grid, CENTRE, FIELD_MM, A_SCANS)
    with pytest.raises(ValueError, match="radius_um of row 3 is -6.5: a lumen radius is not"):
        narrow = segments.assign(
            radius=segments["radius"].where(segments.index != 3, -0.0065)
        )
        truth.volume(nodes, narrow, meta, grid, CENTRE, FIELD_MM, A_SCANS)
    with pytest.raises(ValueError, match="joins the nodes"):
        truth.volume(nodes.iloc[:100], segments, meta, grid, CENTRE, FIELD_MM, A_SCANS)
    for centre, field, scans, named in (
        ((0.0,), FIELD_MM, A_SCANS, "centre_mm"),
        (CENTRE, 0.0, A_SCANS, "field_mm"),
        (CENTRE, FIELD_MM, 100.0, "a_scans"),
        (CENTRE, FIELD_MM, 0, "a_scans"),
        # text is no number, also where it spells one
        (CENTRE, "1", A_SCANS, "field_mm is the side of a field, above 0 mm; got '1'"),
        (("0.0", "0.0"), FIELD_MM, A_SCANS, "centre_mm is the centre of a field"),
        ((0.0, b"0"), FIELD_MM, A_SCANS, "centre_mm is the centre of a field"),
        (CENTRE, FIELD_MM, "100", "a_scans"),
        # nor is a truth value a number: not 1.0 for a centre or for the side of a field
        ((True, 0.0), FIELD_MM, A_SCANS, "centre_mm is the centre of a field"),
        (CENTRE, True, A_SCANS, "field_mm is the side of a field"),
    ):
        with pytest.raises(ValueError, match=named):
            truth.volume(nodes, segments, meta, grid, centre, field, scans)
        if named != "a_scans":
            with pytest.raises(ValueError, match=named):
                truth.depth_axis(nodes, segments, centre, field)
    # and a column of places or of radii that holds text is refused by its name, not in
    # the words of a conversion
    as_text = nodes.assign(depth=nodes["depth"].astype(str))
    for refused in (
        lambda: truth.volume(as_text, segments, meta, grid, CENTRE, FIELD_MM, A_SCANS),
        lambda: truth.depth_axis(as_text, segments, CENTRE, FIELD_MM),
        lambda: truth.crossings(as_text, segments, meta, the_truth()),
    ):
        with pytest.raises(
            ValueError, match="The column 'depth' of the nodes of the network holds numbers"
        ):
            refused()
    in_words = segments.assign(radius="wide")
    with pytest.raises(
        ValueError, match="The column 'radius' of the segments of the network holds numbers"
    ):
        truth.volume(nodes, in_words, meta, grid, CENTRE, FIELD_MM, A_SCANS)
    with pytest.raises(ValueError, match="The column 'radius' of the segments"):
        truth.check(the_truth(), in_words)


def test_origin_and_step_find_the_voxel_of_a_node() -> None:
    arrays = the_truth()
    nodes, segments, _, _ = the_eye()
    places = nodes[["depth", "y", "x"]].to_numpy()
    radius = segments["radius"].to_numpy()
    widest = np.zeros(len(nodes))
    for end in ("a", "b"):
        np.maximum.at(widest, segments[end].to_numpy(), radius)

    for of_eye in (arrays, truth.flipped(arrays)):
        origin, step = of_eye["origin_mm"], of_eye["step_mm"]
        index = (places - origin) / step + 0.5
        voxels = np.floor(index).astype(int)
        in_volume = ((voxels >= 0) & (voxels < of_eye["lumen"].shape)).all(axis=1)
        off_faces = (np.abs(index - np.rint(index)) > OFF_A_FACE).all(axis=1)
        assert 6_000 < in_volume.sum() < len(nodes) and (in_volume & ~off_faces).sum() < 200
        k, i, j = voxels[in_volume & off_faces].T
        named = of_eye["centreline"][k, i, j]
        assert (named >= 0).all()
        assert (radius[named] >= widest[in_volume & off_faces]).all()
        # and the first line gives the centre of the voxel that the second finds
        centre = origin + voxels[in_volume] * step
        assert (np.abs(centre - places[in_volume]) <= np.abs(step) / 2 + 1e-12).all()
    # the six numbers of a left eye: the same voxel centres, counted from the other side
    left = truth.flipped(arrays)
    assert left["step_mm"].tolist() == [0.005, -0.01, -0.01]
    assert left["origin_mm"][:2].tolist() == arrays["origin_mm"][:2].tolist()
    assert left["origin_mm"][2] == pytest.approx(0.495, abs=1e-15)
    for j in (0, 37, A_SCANS - 1):
        x = left["origin_mm"][2] + j * left["step_mm"][2]
        assert x == pytest.approx(
            arrays["origin_mm"][2] + (A_SCANS - 1 - j) * 0.01, abs=1e-13
        )
    # one node by hand: the middle of the field, 2.5 um into its voxel on every axis
    voxel = np.floor(
        (np.array([0.0575, -0.0025, 0.0025]) - arrays["origin_mm"]) / arrays["step_mm"] + 0.5
    )
    assert voxel.tolist() == [15.0, 50.0, 50.0]


def test_the_truth_is_drawn_again_from_the_tables(tmp_path: Path) -> None:
    arrays = the_truth()
    nodes, segments, meta, grid = the_eye()

    # from the four files of the network, as a data set holds them
    interchange.save(tmp_path / "networks" / "eye", nodes, segments, meta, grid)
    again = truth.volume(
        *interchange.load(tmp_path / "networks" / "eye"), CENTRE, FIELD_MM, A_SCANS
    )
    assert list(again) == list(arrays)
    for name in arrays:
        assert again[name].dtype == arrays[name].dtype
        assert again[name].tobytes() == arrays[name].tobytes(), name
    assert truth.digest(again) == truth.digest(arrays)
    assert truth.digest(truth.flipped(again)) == truth.digest(truth.flipped(arrays))

    # it reads nothing of a preset but its field and its A-scans: the scenes of two
    # presets with other beams, insets, looks and slabs have one truth
    for name in DEVICES:
        at = the_scene(name).grid
        assert (at.centre_mm, at.field_mm, at.a_scans) == (CENTRE, FIELD_MM, A_SCANS)
    one, two = (PRESETS[name] for name in DEVICES)
    assert (one.volumes, one.looks_max, list(one.slabs)) != (
        two.volumes,
        two.looks_max,
        list(two.slabs),
    )
    assert list(inspect.signature(truth.volume).parameters) == [
        "nodes",
        "segments",
        "meta",
        "layer_grid",
        "centre_mm",
        "field_mm",
        "a_scans",
        "shifts",
    ]
    # and it is the rule of the tubes on the tubes of the tables, in the types of a file
    pieces, plane = truth.tubes_of(nodes, segments, CENTRE, FIELD_MM, A_SCANS)
    assert (plane.rows, plane.columns, plane.pitch_um, plane.lines) == (100, 100, 10.0, 4)
    assert pieces.row.tolist() == list(range(len(segments)))
    by_hand = np.column_stack(
        [
            (nodes["x"].to_numpy() - (0.0 - 1.0 / 2.0)) * 1000.0,
            ((0.0 + 1.0 / 2.0) - nodes["y"].to_numpy()) * 1000.0,
            nodes["depth"].to_numpy() * 1000.0,
        ]
    )
    assert np.array_equal(pieces.ends_um[:, 0], by_hand[segments["a"].to_numpy()])
    assert np.array_equal(pieces.ends_um[:, 1], by_hand[segments["b"].to_numpy()])
    assert np.array_equal(pieces.radius_um, segments["radius"].to_numpy() * 1000.0)
    # by the operations of the rule, in their order. The nodes of the eye are whole
    # steps of 2^-20 mm in a round field, where every order gives the same ends: nodes
    # off those steps in a field that is not round tell the orders apart, in plain
    # Python numbers and one operation at a time
    off = nodes.assign(
        x=nodes["x"] * 1.0000001, y=nodes["y"] * 0.9999999, depth=nodes["depth"] * 1.0000003
    )
    centre, side = (0.0371, -0.0213), 0.9
    left, top = centre[0] - side / 2.0, centre[1] + side / 2.0
    of_rule, _ = truth.tubes_of(off, segments, centre, side, 90)
    by_rule = [
        [(x - left) * 1000.0 for x in off["x"].tolist()],
        [(top - y) * 1000.0 for y in off["y"].tolist()],
        [depth * 1000.0 for depth in off["depth"].tolist()],
    ]
    for end, column in enumerate(("a", "b")):
        joined = segments[column].tolist()
        for axis, values in enumerate(by_rule):
            assert of_rule.ends_um[:, end, axis].tolist() == [values[n] for n in joined]
    assert by_rule[0] != [x * 1000.0 - left * 1000.0 for x in off["x"].tolist()]
    assert by_rule[1] != [top * 1000.0 - y * 1000.0 for y in off["y"].tolist()]
    # and the pitch, on patterns where the order decides
    for side, scans in ((2.9, 300), (5.9, 320)):
        assert side * 1000.0 / scans != side / scans * 1000.0
        _, of_pattern = truth.tubes_of(nodes, segments, CENTRE, side, scans)
        assert of_pattern.pitch_um == side * 1000.0 / scans
    drawn = tubes.shares(pieces, plane, 5.0 * truth.FIRST_CELL, 5.0, truth.CELLS, band=7)
    for name in ("lumen", "piece", "centreline", "kinds", "beds"):
        assert np.array_equal(drawn[name], arrays[name]), name
    # units are conserved: no lumen lies outside the axis, so the sum of the file is the
    # steps of merged chord over the field, which a far longer axis holds as well
    longer = tubes.shares(pieces, plane, -400.0, 5.0, 240)["lumen"]
    assert int(longer.sum(dtype=np.int64)) == int(arrays["lumen"].sum(dtype=np.int64))
    assert np.array_equal(longer[76:140], arrays["lumen"])
    # a scan that moved: its truth is what lies where each A-scan read
    shifts = np.zeros((A_SCANS, A_SCANS, 2), dtype=np.int64)
    shifts[30:36, :, 0], shifts[30:36, :, 1] = 8, -4
    moved = truth.volume(nodes, segments, meta, grid, CENTRE, FIELD_MM, A_SCANS, shifts)
    assert all(np.array_equal(moved[name], arrays[name]) for name in ("layer", "origin_mm"))
    # 8 fine pixels along x are two A-scans, 4 fine pixels down are one
    assert np.array_equal(moved["lumen"][:, 30:36, :-2], arrays["lumen"][:, 31:37, 2:])
    assert np.array_equal(moved["piece"][:, 30:36, :-2], arrays["piece"][:, 31:37, 2:])
    assert np.array_equal(moved["lumen"][:, :30], arrays["lumen"][:, :30])
    assert np.array_equal(moved["lumen"][:, 36:], arrays["lumen"][:, 36:])
    truth.check(moved, segments)


# ----------------------------------------------------------------------------
# the instrument's cells
# ----------------------------------------------------------------------------
def largest_cover(held: Mapping[str, np.ndarray], slab: str) -> np.ndarray:
    """The largest cover over the cells of a slab on the fine pixels of the field, from
    the arrays of a cells file, as a README computes it."""
    cover = held["cover"]
    depth = np.arange(cover.shape[0])[:, None, None]
    in_slab = (depth >= held[f"slab_first_{slab}"]) & (depth < held[f"slab_end_{slab}"])
    in_slab = np.repeat(np.repeat(in_slab, 4, axis=1), 4, axis=2)
    largest: np.ndarray = np.where(in_slab, cover, 0).max(axis=0)
    return largest


@pytest.mark.parametrize("name", DEVICES)
def test_the_cover_is_the_scene_s_and_0_outside_its_cells(name: str) -> None:
    made = the_scene(name)
    held = the_cells(name)
    first_cell, cells = axis_of(the_truth())
    grid = made.grid
    margin, side = grid.margin_px, FINE * A_SCANS

    assert held["cover"].shape == (cells, side, side) and held["cover"].any()
    assert first_cell < grid.k_top < grid.k_bottom
    # where the cells of a scene end below the file, they hold no cover
    for k in range(first_cell + cells, grid.k_bottom):
        assert not made.cell(k).cover.any()
    for index in range(cells):
        k = first_cell + index
        if grid.k_top <= k < grid.k_bottom:
            of_scene = made.cell(k).cover[margin : margin + side, margin : margin + side]
            assert held["cover"][index].tobytes() == of_scene.tobytes(), k
        else:
            assert not held["cover"][index].any()
    assert held["first_cell"].tolist() == [first_cell]
    # the cells of every slab, as indices of the axis, and the largest cover over them
    for slab, record in made.slabs.items():
        first, end = held[f"slab_first_{slab}"], held[f"slab_end_{slab}"]
        assert np.array_equal(first, np.clip(record.first.astype(int) - first_cell, 0, cells))
        assert np.array_equal(end, np.clip(record.end.astype(int) - first_cell, 0, cells))
        assert largest_cover(held, slab).tobytes() == record.lumen.tobytes()
        assert record.lumen.any()
    # an axis that holds fewer cells than the scene cuts the slabs to its own
    short = truth.cells(made, 6, 20)
    assert np.array_equal(short["cover"], held["cover"][10:30])
    for slab, record in made.slabs.items():
        for end in ("first", "end"):
            cut = np.clip(held[f"slab_{end}_{slab}"].astype(int) - 10, 0, 20)
            assert np.array_equal(short[f"slab_{end}_{slab}"], cut)
            assert short[f"slab_{end}_{slab}"].dtype == np.int16
    # the truth and the cells are two rasters: the counts of where they part
    lumen = the_truth()["lumen"]
    covered = held["cover"].reshape(cells, A_SCANS, FINE, A_SCANS, FINE).max(axis=(2, 4)) > 0
    parted = truth.against_cells(made, lumen, first_cell)
    assert parted == (
        int(((lumen > 0) & ~covered).sum()),
        int((covered & ~(lumen > 0)).sum()),
    )
    assert parted[0] > 0 and parted[1] > 100
    # lumen in a cell that the scene does not hold is in the truth only: the same lumen
    # laid 40 cells higher, above every cell of the scene
    high = truth.cells(made, first_cell - 40, cells)["cover"]
    over = high.reshape(cells, A_SCANS, FINE, A_SCANS, FINE).max(axis=(2, 4)) > 0
    apart = (int(((lumen > 0) & ~over).sum()), int((over & ~(lumen > 0)).sum()))
    assert not over[: grid.k_top - (first_cell - 40)].any() and over.any()
    assert truth.against_cells(made, lumen, first_cell - 40) == apart
    assert apart[0] == int((lumen > 0).sum()) > 10_000
    with pytest.raises(ValueError, match=r"of the shape \(cells, 100, 100\)"):
        truth.against_cells(made, lumen[:, :50], first_cell)
    with pytest.raises(ValueError, match="first_cell of a depth axis is a whole number"):
        truth.cells(made, -4.0, cells)
    with pytest.raises(ValueError, match="1 to MOST_CELLS = 128 cells"):
        truth.cells(made, -4, 129)


def lumen_label_through_the_shifts(made: Scene, shot: Shot, slab: str) -> np.ndarray:
    """The lumen label of a slab for a scan, from the cover of the cells of its scene:
    every A-scan of every volume reads the cover at the fine pixels to which it is
    displaced, in the cells of the slab at its own place; the largest of that, over
    255, is averaged over the volumes and then over the sixteen fine pixels of each
    A-scan."""
    grid, record = made.grid, made.slabs[slab]
    cover = cover_of_the_scene(made)
    depth = (grid.k_top + np.arange(grid.cells))[:, None, None]
    in_slab = (depth >= fine(record.first)) & (depth < fine(record.end))
    rows, columns = np.meshgrid(*(np.arange(FINE * A_SCANS),) * 2, indexing="ij")
    shifts = shifts_of(shot)
    total = np.zeros(rows.shape, dtype=np.float32)
    for shift in shifts:
        read = cover[
            :,
            grid.margin_px + rows - fine(shift[..., 1]),
            grid.margin_px + columns + fine(shift[..., 0]),
        ]
        total += np.where(in_slab, read, 0).max(axis=0)
    share = total / (np.float32(255) * np.float32(len(shifts)))
    label: np.ndarray = share.reshape(A_SCANS, 4, A_SCANS, 4).mean(axis=(1, 3))
    return label


@pytest.mark.parametrize("name", DEVICES)
@pytest.mark.parametrize("moving", [False, True])
def test_the_largest_cover_over_a_slab_is_the_2d_lumen_label(name: str, moving: bool) -> None:
    made, shot = the_scene(name), a_shot(name, moving)
    held = the_cells(name)
    of_scan = lb.labels(made, shot)
    moved, _ = truth.displaced(shifts_of(shot))

    assert made.preset.export_pixels == A_SCANS and len(made.slabs) >= 3
    assert (moved > 0) == moving
    for slab in made.slabs:
        label = of_scan[f"lumen_{slab}"]
        assert label.dtype == np.float32 and label.max() > 0.5
        through = lumen_label_through_the_shifts(made, shot, slab)
        assert through.dtype == np.float32
        assert float(np.abs(through - label).max()) == 0.0, slab
        # for a scan that did not move that is one line on the arrays of the cells file
        largest = largest_cover(held, slab)
        of_file = (
            (largest.astype(np.float32) / np.float32(255))
            .reshape(A_SCANS, 4, A_SCANS, 4)
            .mean(axis=(1, 3))
        )
        assert np.array_equal(of_file, label) == (not moving), slab
        # averaged over the A-scans first, the largest value is not the label
        cover_a_scans = (
            held["cover"]
            .reshape(-1, A_SCANS, 4, A_SCANS, 4)
            .sum(axis=(2, 4), dtype=np.uint16)
        )
        depth = np.arange(len(cover_a_scans))[:, None, None]
        in_slab = (depth >= held[f"slab_first_{slab}"]) & (depth < held[f"slab_end_{slab}"])
        short = np.where(in_slab, cover_a_scans, 0).max(axis=0) / 4080.0
        if not moving:
            assert (short <= label + 1e-6).all() and (short < label - 0.05).any()


# ----------------------------------------------------------------------------
# volume, and the numbers of a row
# ----------------------------------------------------------------------------
def union_on_a_lattice(pieces: tubes.Tubes, field_um: float) -> dict[str, float]:
    """The volume of the union of tubes over a field, um^3, counted on lattice points,
    each once: of all pieces, of every kind by itself and of every bed by itself. A
    point belongs to a piece when it lies within its radius of the line between its
    two ends, which is the rule and uses no sample line."""
    across = round(field_um / LATTICE_UM)
    step = field_um / across
    top = float((pieces.ends_um[:, :, 2].min(axis=1) - pieces.radius_um).min())
    bottom = float((pieces.ends_um[:, :, 2].max(axis=1) + pieces.radius_um).max())
    deep = math.ceil((bottom - top) / LATTICE_UM)
    held = np.zeros((across, across, deep), dtype=np.uint8)
    origin = np.array([0.0, 0.0, top])
    steps = np.array([step, step, LATTICE_UM])
    sizes = (across, across, deep)
    bit = (1 << (pieces.kind.astype(int) - 1)) | (1 << (pieces.bed.astype(int) + 3))
    for ends, radius, mark in zip(
        pieces.ends_um.tolist(), pieces.radius_um.tolist(), bit.tolist()
    ):
        a, b = np.array(ends[0]), np.array(ends[1])
        low = np.ceil((np.minimum(a, b) - radius - origin) / steps - 0.5).astype(int)
        high = np.floor((np.maximum(a, b) + radius - origin) / steps - 0.5).astype(int)
        low, high = np.maximum(low, 0), np.minimum(high, np.array(sizes) - 1)
        if (high < low).any():
            continue
        axes = [
            origin[n] + (np.arange(low[n], high[n] + 1) + 0.5) * steps[n] for n in range(3)
        ]
        x, y, z = np.meshgrid(*axes, indexing="ij", sparse=True)
        along = b - a
        long = float(along @ along)
        with np.errstate(under="ignore"):
            t = ((x - a[0]) * along[0] + (y - a[1]) * along[1] + (z - a[2]) * along[2]) / long
            t = np.clip(t, 0.0, 1.0)
            apart = (
                (x - a[0] - t * along[0]) ** 2
                + (y - a[1] - t * along[1]) ** 2
                + (z - a[2] - t * along[2]) ** 2
            )
        box = held[low[0] : high[0] + 1, low[1] : high[1] + 1, low[2] : high[2] + 1]
        box |= np.where(apart <= radius * radius, np.uint8(mark), np.uint8(0))
    point_um3 = step * step * LATTICE_UM
    volume = {"all": float((held > 0).sum()) * point_um3}
    for kind, named in interchange.KIND_NAMES.items():
        volume[named] = float(((held & (1 << (kind - 1))) > 0).sum()) * point_um3
    for bed in range(5):
        volume[f"bed{bed}"] = float(((held & (1 << (bed + 3))) > 0).sum()) * point_um3
    return volume


def test_the_volume_of_each_kind_and_bed_drawn_by_itself() -> None:
    nodes, segments, _, _ = the_eye()
    measured = the_measures()
    pieces, _ = truth.tubes_of(nodes, segments, CENTRE, FIELD_MM, A_SCANS)

    union = union_on_a_lattice(pieces, 1000.0 * FIELD_MM)

    assert truth.VOLUME_TOLERANCE == 0.01
    lengths = {
        "all": sum(
            measured[f"length_mm_{named}"] for named in interchange.KIND_NAMES.values()
        )
    }
    volumes = {"all": measured["lumen_mm3"]}
    for named in (*interchange.KIND_NAMES.values(), *(f"bed{bed}" for bed in range(5))):
        lengths[named] = measured[f"length_mm_{named}"]
        volumes[named] = measured[f"lumen_mm3_{named}"]
    held = [named for named in union if lengths[named] >= LEAST_LENGTH_MM]
    assert held == ["all", "capillary", "bed0", "bed1", "bed2", "bed3"]
    for named in union:
        ratio = volumes[named] * 1e9 / union[named]
        # the short groups are the wide vessels and the steep capillaries of this eye
        bound = truth.VOLUME_TOLERANCE if named in held else 3 * truth.VOLUME_TOLERANCE
        assert abs(ratio - 1.0) < bound, (named, ratio)
    # the reference is the union and not pi r^2 length: lumens lie inside one another
    # where a capillary meets a wide vessel, and a sum of the kinds counts those twice
    assert (
        sum(union[named] for named in interchange.KIND_NAMES.values()) > 1.005 * union["all"]
    )
    # "the wider has it": a sum of lumen over the voxels of a bed is not its volume
    arrays = the_truth()
    for bed in (0, 2, 3):
        labelled = int(arrays["lumen"][arrays["bed"] == bed].sum(dtype=np.int64))
        alone = measured[f"lumen_mm3_bed{bed}"] * 1e9 / 500.0 * truth.UNITS
        assert labelled != round(alone) and 0.5 < labelled / alone < 1.5


def length_over_the_field(
    nodes: pd.DataFrame, segments: pd.DataFrame, of: np.ndarray
) -> float:
    """The length of the axes of pieces over the field, mm, by a plain count: every
    piece in 400 stretches, of which those count whose middle lies over the field."""
    place = nodes[["x", "y", "depth"]].to_numpy()
    start = place[segments["a"].to_numpy()[of]]
    end = place[segments["b"].to_numpy()[of]]
    long = np.sqrt(((end - start) ** 2).sum(axis=1))
    over = np.zeros(len(start))
    for share in (np.arange(400) + 0.5) / 400:
        middle = start + share * (end - start)
        over += (np.abs(middle[:, :2]) <= FIELD_MM / 2).all(axis=1)
    return float((long * over / 400).sum())


def test_the_numbers_of_a_row_are_those_of_the_arrays() -> None:
    arrays = the_truth()
    nodes, segments, meta, grid = the_eye()
    measured = the_measures()
    lumen, kinds, beds = arrays["lumen"].astype(np.int64), arrays["kinds"], arrays["beds"]
    on_line = arrays["centreline"] >= 0
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()

    def bits(of: np.ndarray) -> np.ndarray:
        counted: np.ndarray = np.unpackbits(of[..., None], axis=-1).sum(axis=-1)
        return counted

    def units_alone(of: np.ndarray) -> np.ndarray:
        """The lumen of some pieces drawn by themselves: the truth of a network that has
        no other piece."""
        alone = truth.volume(nodes, segments[of], meta, grid, CENTRE, FIELD_MM, A_SCANS)
        assert axis_of(alone) == axis_of(arrays)
        return alone["lumen"].astype(np.int64)

    planes = [k for k in range(len(lumen)) if lumen[k].any()]
    expected: dict[str, Any] = {
        "network_nodes": len(nodes),
        "network_segments": len(segments),
        "first_cell": -4,
        "cells": 64,
        "lines": 4,
        "voxels_lumen": int(np.count_nonzero(lumen)),
        "voxels_vessel": int(arrays["vessel"].sum(dtype=np.int64)),
        "voxels_centreline": int(np.count_nonzero(on_line)),
        "first_lumen_cell": planes[0],
        "last_lumen_cell": planes[-1],
        "voxels_two_kinds": int((bits(kinds) >= 2).sum()),
        "voxels_two_beds": int((bits(beds) >= 2).sum()),
        "voxels_artery_and_vein": int(((kinds & 1 > 0) & (kinds & 2 > 0)).sum()),
        "centreline_voxels_below_half": int((lumen[on_line] < 10240).sum()),
        "centreline_voxels_without_lumen": int((lumen[on_line] == 0).sum()),
        "pieces_without_a_line": 0,
        "lumen_units": int(lumen.sum()),
        "lumen_units_in_vessel": int((lumen * arrays["vessel"]).sum()),
        "lumen_mm3": int(lumen.sum()) / 20480.0 * 0.01 * 0.01 * 0.005,
    }
    alone = {}
    for code, named in interchange.KIND_NAMES.items():
        alone[code] = int(units_alone(kind == code).sum())
        expected[f"lumen_mm3_{named}"] = alone[code] / 20480.0 * 5e-7
        expected[f"length_mm_{named}"] = length_over_the_field(nodes, segments, kind == code)
    both = int(units_alone((kind == ARTERY) | (kind == VEIN)).sum())
    expected["lumen_units_artery_and_vein"] = alone[ARTERY] + alone[VEIN] - both
    by_layer = []
    for code in range(5):
        of_bed = units_alone(bed == code)
        expected[f"lumen_mm3_bed{code}"] = int(of_bed.sum()) / 20480.0 * 5e-7
        expected[f"length_mm_bed{code}"] = length_over_the_field(nodes, segments, bed == code)
        by_layer.append([int(of_bed[arrays["layer"] == layer].sum()) for layer in range(12)])
    expected["lumen_units_by_bed_and_layer"] = by_layer
    # the voxels with lumen by the vessel that has them and by layer, counted plainly:
    # those of the drawn pieces first, then those of the other pieces by their bed
    drawn = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    owner = np.maximum(arrays["piece"], 0)
    by_vessel = []
    for of_group in (drawn, *(~drawn & (bed == code) for code in range(5))):
        theirs = (lumen > 0) & of_group[owner]
        by_vessel.append(
            [int((theirs & (arrays["layer"] == layer)).sum()) for layer in range(12)]
        )
    expected["voxels_drawn_and_beds_by_layer"] = by_vessel
    rows = truth.crossings(nodes, segments, meta, arrays)
    expected.update(
        crossings=len(rows),
        crossings_artery_above=sum(row["artery_above"] == 1 for row in rows),
        crossings_order_not_as_planned=1,
        crossings_lumens_overlap=sum(row["gap_um"] < 0 for row in rows),
        crossings_without_pieces=sum(row["artery_piece"] == -1 for row in rows),
        crossings_at_one_depth=0,
    )

    assert sorted(measured) == sorted(expected)
    for name, value in expected.items():
        if name.startswith("length_mm_"):
            assert measured[name] == pytest.approx(value, rel=2e-3), name
        elif isinstance(value, float):
            assert measured[name] == pytest.approx(value, rel=1e-12), name
        else:
            assert measured[name] == value and type(measured[name]) is type(value), name
    # what the numbers say of this eye
    assert measured["voxels_two_kinds"] > measured["voxels_artery_and_vein"] > 0
    assert measured["lumen_units_artery_and_vein"] > 0 and measured["voxels_two_beds"] > 0
    assert measured["centreline_voxels_below_half"] > 0.5 * measured["voxels_centreline"]
    assert measured["centreline_voxels_without_lumen"] == 0
    assert 0.5 < measured["lumen_units_in_vessel"] / measured["lumen_units"] < 1.0
    assert sum(alone.values()) > measured["lumen_units"] > max(alone.values())
    assert sum(sum(of_bed) for of_bed in by_layer) > measured["lumen_units"]
    assert by_layer[1][0] > 0 and by_layer[0][2] == 0 and by_layer[3][5] > by_layer[3][4]
    assert [type(value) for value in by_layer[0]] == [int] * 12
    # every voxel with lumen has one vessel, and the widest artery, which rises above
    # the inner surface, has the voxels with lumen there
    assert sum(sum(of_group) for of_group in by_vessel) == measured["voxels_lumen"]
    assert by_vessel[0][0] > 0 and not any(of_group[0] for of_group in by_vessel[1:])
    assert all(sum(of_group) > 0 for of_group in by_vessel)
    # the arrays of a left eye give the same numbers, and measures no array of its own
    assert (
        truth.measures(nodes, segments, meta, grid, truth.flipped(arrays), CENTRE, FIELD_MM)
        == measured
    )

    # the centre and the field are those with which the arrays were drawn: the numbers
    # of a row are of one grid, and arrays of another are refused
    for given, centre, side in (
        (arrays, (0.05, 0.0), FIELD_MM),
        (truth.flipped(arrays), (0.05, 0.0), FIELD_MM),
        (arrays, (0.0, 1e-9), FIELD_MM),
        (arrays, CENTRE, 1.1),
        ({**arrays, "first_cell": arrays["first_cell"] + 1}, CENTRE, FIELD_MM),
    ):
        with pytest.raises(ValueError, match="are not those of the truth of a field of"):
            truth.measures(nodes, segments, meta, grid, given, centre, side)

    # a centre-line voxel of exactly half is not below half: of the A-scan that has the
    # axis of a lumen of 10.8 um along the beam on its face of smaller x, 8 of the 16
    # lines lie inside the lumen
    upright = along_the_beam(0.0, -0.005, 10.8)
    of_it = truth.volume(*upright, CENTRE, FIELD_MM, A_SCANS)
    on_axis = of_it["centreline"] >= 0
    assert np.unique(np.argwhere(on_axis)[:, 1:], axis=0).tolist() == [[50, 50]]
    assert int((of_it["lumen"][on_axis] == 10240).sum()) >= 15
    counted = truth.measures(*upright, of_it, CENTRE, FIELD_MM)
    assert (
        counted["centreline_voxels_below_half"]
        == int((of_it["lumen"][on_axis] < 10240).sum())
        < counted["voxels_centreline"]
    )

    # a hair between the sample lines: no lumen in any voxel, a centre line in each that
    # its axis passes, and every piece of it over the field is counted
    hair = one_vessel(52.5, y_mm=0.0, lumen_um=1.0)
    beside = (0.003, 0.0)
    of_hair = truth.volume(*hair, beside, FIELD_MM, A_SCANS)
    counted = truth.measures(*hair, of_hair, beside, FIELD_MM)
    # 99 pieces of 10 um lie over the field, and one more at either edge reaches over it
    assert counted["pieces_without_a_line"] == 101 and counted["lumen_units"] == 0
    assert counted["voxels_centreline"] == counted["centreline_voxels_without_lumen"] == 100
    assert counted["voxels_vessel"] == 100 and counted["voxels_lumen"] == 0
    assert (counted["first_lumen_cell"], counted["last_lumen_cell"]) == (-1, -1)
    assert counted["length_mm_capillary"] == pytest.approx(1.0, abs=1e-9)
    assert counted["lumen_mm3_capillary"] == counted["lumen_mm3_bed1"] == 0.0
    assert np.argwhere(of_hair["centreline"] >= 0)[:, :2].tolist() == [[14, 50]] * 100
    truth.check(of_hair, hair[1])
    # and the pieces of every kind are counted: a second hair, an artery
    tables = network(
        [
            vessel((0.0, 0.0), 0.0, 1.0, 52.5, kind=ARTERY),
            vessel((0.0, 0.1), 0.0, 1.0, 52.5),
        ]
    )
    hairs = (*tables[:2], {**tables[2], "crossings": []}, hair[3])
    of_hairs = truth.volume(*hairs, beside, FIELD_MM, A_SCANS)
    counted = truth.measures(*hairs, of_hairs, beside, FIELD_MM)
    assert counted["pieces_without_a_line"] == 2 * 101 and counted["lumen_units"] == 0
    assert counted["voxels_centreline"] == 2 * 100


# ----------------------------------------------------------------------------
# the faults of depth of an eye, planted
# ----------------------------------------------------------------------------
# Vessels that lie in layers in which they do not belong, and others in their place,
# under the flat surfaces: each level along x through the field, with its y (mm), its
# depth (um), its lumen (um), its kind and its bed. A thin one lies in the middle of a
# row of A-scans and of a depth cell, so that it has lumen in one voxel of every A-scan
# along its course; the artery lies whole in the outer plexiform layer, and the vein
# reaches through the surface of the pigment epithelium.
OUT_OF_PLACE = {
    "fibre bed in its layer": (0.455, 12.5, 4.0, CAPILLARY, 0),
    "fibre bed below its layer": (0.405, 42.5, 4.0, CAPILLARY, 0),
    "superficial in its place": (0.355, 47.5, 4.0, CAPILLARY, 1),
    "superficial in the inner nuclear layer": (0.305, 117.5, 4.0, CAPILLARY, 1),
    "artery in the outer plexiform layer": (0.1055, 150.0, 40.0, ARTERY, 1),
    "vein at the pigment epithelium": (-0.105, 315.0, 30.0, VEIN, 1),
    "between beds below the outer plexiform layer": (-0.305, 202.5, 4.0, CAPILLARY, 4),
    "intermediate in its place": (-0.355, 97.5, 4.0, CAPILLARY, 2),
    "deep in its place": (-0.405, 122.5, 4.0, CAPILLARY, 3),
}
# One capillary more, of the superficial bed: level along y at x = 0.203 mm and at the
# depth of the axis of the artery, through whose lumen it passes without a junction.
ACROSS_THE_ARTERY = vessel((0.203, 0.0), 90.0, 4.0, 150.0)


def out_of_place(names: Sequence[str] = tuple(OUT_OF_PLACE), across: bool = False) -> Network:
    """The planted vessels of these names, with the capillary across the artery where
    it is asked for: a network with a flat layer grid and a description that lists no
    crossing. A capillary has the role that the format gives one in its bed."""
    vessels = [
        vessel((0.0, y_mm), 0.0, lumen_um, depth_um, kind=kind, bed=bed)
        for y_mm, depth_um, lumen_um, kind, bed in (OUT_OF_PLACE[name] for name in names)
    ]
    if across:
        vessels.append(ACROSS_THE_ARTERY)
    nodes, segments, meta = network(vessels)
    capillaries_by_their_beds(segments)
    return nodes, segments, {**meta, "crossings": []}, flat_layer_grid(meta["field"])


def test_lumen_in_a_layer_in_which_its_vessel_does_not_belong_is_counted() -> None:
    """The faults of depth of an eye that a layer tells, planted and counted: the bed of
    the nerve fibre layer below that layer, a capillary of the superficial bed in the
    inner nuclear layer, a drawn artery in the outer plexiform layer, a vessel between
    beds below it, and a drawn vein through the surface of the pigment epithelium. The
    row of a scene has the voxels with lumen by the vessel that has them and by layer:
    one voxel an A-scan for a thin vessel, in the layer of its depth, and for a wide
    one the voxels of that vessel drawn by itself. Every voxel is counted once, with
    its widest vessel: a capillary through the lumen of the artery has the voxels that
    it does not share with it. The lumen of every bed drawn by itself in every layer,
    which the row has had before, tells the first and the fourth of these faults in
    units of lumen."""
    planted = out_of_place(across=True)
    arrays = truth.volume(*planted, CENTRE, FIELD_MM, A_SCANS)
    truth.check(arrays, planted[1])

    counted = truth.measures(*planted, arrays, CENTRE, FIELD_MM)

    # the surface of the pigment epithelium lies at 310 um: the axis grows for the vein
    assert axis_of(arrays) == (truth.FIRST_CELL, truth.CELLS + truth.BLOCK_CELLS)
    by_vessel = np.array(counted["voxels_drawn_and_beds_by_layer"])
    assert by_vessel.shape == (6, 12) and by_vessel.sum() == counted["voxels_lumen"]
    assert [type(voxels) for voxels in counted["voxels_drawn_and_beds_by_layer"][0]] == (
        [int] * 12
    )

    def alone(*names: str, across: bool = False) -> dict[str, np.ndarray]:
        """The truth of some of the planted vessels by themselves, on the same axis."""
        held = out_of_place([*names, "vein at the pigment epithelium"], across)
        if "vein at the pigment epithelium" not in names:
            held = (held[0], held[1][held[1]["kind"] != VEIN], *held[2:])
        return truth.volume(*held, CENTRE, FIELD_MM, A_SCANS)

    def in_layers(of: dict[str, np.ndarray]) -> list[int]:
        counts: list[int] = np.bincount(of["layer"][of["lumen"] > 0], minlength=12).tolist()
        return counts

    expected = np.zeros((6, 12), dtype=np.int64)
    # the thin vessels: 100 voxels each, one of every A-scan along the field. Of the bed
    # of the nerve fibre layer one lies in its layer and one in the ganglion cell layer;
    # of the superficial bed one lies there and one in the inner nuclear layer; the
    # intermediate and the deep one lie in their places, and the one between beds below
    # the outer plexiform layer
    for group, layer in ((1, 1), (1, 2), (2, 2), (2, 4), (3, 3), (4, 4), (5, 6)):
        expected[group, layer] += A_SCANS
    for name in OUT_OF_PLACE:
        if OUT_OF_PLACE[name][2] < 10.0:
            assert sum(in_layers(alone(name))) == A_SCANS, name
    # the two drawn vessels, each as it is drawn by itself: the artery whole in the
    # outer plexiform layer, the vein on either side of the surface at 310 um
    of_artery = alone("artery in the outer plexiform layer")
    of_vein = alone("vein at the pigment epithelium")
    expected[0] = np.add(in_layers(of_artery), in_layers(of_vein))
    assert in_layers(of_artery) == [0, 0, 0, 0, 0, 3600, 0, 0, 0, 0, 0, 0]
    assert in_layers(of_vein) == [0, 0, 0, 0, 0, 0, 0, 0, 0, 600, 1200, 0]
    # the capillary across the artery: 200 voxels by itself, two depth cells of every
    # A-scan along it, all in the outer plexiform layer; the artery has the ten of them
    # in which it has lumen too, and none of its own voxels goes to the capillary
    across = alone(across=True)
    shared = int(((across["lumen"] > 0) & (of_artery["lumen"] > 0)).sum())
    assert (in_layers(across)[5], shared) == (2 * A_SCANS, 10)
    expected[2, 5] = 2 * A_SCANS - shared
    assert by_vessel.tolist() == expected.tolist()

    # what a README says of it: the voxels of a vessel below the layers in which it
    # belongs, and the lumen below the outer plexiform layer and at the pigment epithelium
    assert by_vessel[1, 2:].sum() == 100 and by_vessel[2, 4:].sum() == 100 + 190
    assert by_vessel[0, 5:].sum() == 3600 + 600 + 1200 == by_vessel[0].sum()
    assert by_vessel[5, 0] + by_vessel[5, 6:].sum() == 100
    assert by_vessel[:, 6:].sum() == 100 + 600 + 1200 and by_vessel[:, 10:].sum() == 1200
    assert by_vessel[:, 0].sum() == 0
    # and in units of lumen, by the beds drawn alone: the bed of the nerve fibre layer
    # has half of its lumen below its layer, and the vessel between beds all of it
    # below the outer plexiform layer
    by_bed = np.array(counted["lumen_units_by_bed_and_layer"])
    thin = int(alone("fibre bed below its layer")["lumen"].sum(dtype=np.int64))
    assert by_bed[0].tolist() == [0, thin, thin, 0, 0, 0, 0, 0, 0, 0, 0, 0] and thin > 0
    assert by_bed[4].tolist() == [0, 0, 0, 0, 0, 0, thin, 0, 0, 0, 0, 0]
    # the arrays of a left eye give the same numbers
    as_left_eye = truth.measures(*planted, truth.flipped(arrays), CENTRE, FIELD_MM)
    assert as_left_eye == counted

    # arrays in which a voxel with lumen names no piece are not counted without a word
    for row in (-1, len(planted[1])):
        astray = arrays["piece"].copy()
        astray[tuple(np.argwhere(arrays["lumen"])[0])] = row
        with pytest.raises(ValueError, match="'piece' names no row of the segment table"):
            truth.measures(*planted, {**arrays, "piece": astray}, CENTRE, FIELD_MM)
    astray = arrays["layer"].copy()
    astray[tuple(np.argwhere(arrays["lumen"])[0])] = 12
    with pytest.raises(ValueError, match="'layer' is above 11 in a voxel with lumen"):
        truth.measures(*planted, {**arrays, "layer": astray}, CENTRE, FIELD_MM)


# ----------------------------------------------------------------------------
# the numbers of a row, to the last bit
# ----------------------------------------------------------------------------
Drawings = dict[str, tuple[int, int, np.ndarray | None]]


def with_vessels(eye: Network, vessels: Sequence[dict[str, Any]]) -> Network:
    """A network with planted vessels more: straight vessels in pieces of 10 um, whose
    nodes and pieces stand after its own. A capillary has the role that the format
    gives one in its bed."""
    nodes, segments, meta, grid = eye
    more_nodes, more, _ = network(list(vessels))
    capillaries_by_their_beds(more)
    more = more.assign(a=more["a"] + len(nodes), b=more["b"] + len(nodes))
    places = pd.concat(
        [nodes[["x", "y", "depth"]], more_nodes[["x", "y", "depth"]]], ignore_index=True
    )
    pieces = pd.concat([segments, more[list(segments.columns)]], ignore_index=True)
    return places, pieces, meta, grid


def hair(y_mm: float, kind: int = CAPILLARY, bed: int = 1) -> dict[str, Any]:
    """A level vessel of 1 um along x, 52.5 um deep, at a y that is a whole number of
    tenths of a mm: it runs between two sample lines of the shared pattern, 1.25 um
    from either, so that no line meets its lumen. Its nodes stand 3 um beside the
    faces of the A-scans: 99 of its pieces lie over the field, and one more at either
    edge reaches over it."""
    assert (y_mm * 10.0).is_integer()
    return vessel((0.003, y_mm), 0.0, 1.0, 52.5, kind=kind, bed=bed)


def groups_drawn_alone(segments: pd.DataFrame) -> dict[str, np.ndarray]:
    """The groups of pieces that the numbers of a row draw by themselves, each by the
    rows of the segment table that belong to it: the three kinds, arteries and veins
    together, and the five beds."""
    kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy()
    return {
        **{named: kind == code for code, named in interchange.KIND_NAMES.items()},
        "artery and vein": (kind == ARTERY) | (kind == VEIN),
        **{f"bed{code}": bed == code for code in range(5)},
    }


def nine_drawings(eye: Network, axis: tuple[int, int]) -> Drawings:
    """The nine drawings of the row of a scene, each of the pieces of one group over
    the whole depth axis and each by one call of the rule (``tubes.shares``): of every
    group the units of its lumen, the pieces of it that no sample line meets, and its
    lumen in every voxel. A group without a piece is not drawn, and has no lumen."""
    nodes, segments, _, _ = eye
    pieces, plane = truth.tubes_of(nodes, segments, CENTRE, FIELD_MM, A_SCANS)
    first_cell, cells = axis
    drawn: Drawings = {}
    for named, use in groups_drawn_alone(segments).items():
        if not use.any():
            drawn[named] = (0, 0, None)
            continue
        made = tubes.shares(pieces, plane, 5.0 * first_cell, 5.0, cells, use=use)
        units = int(made["lumen"].sum(dtype=np.int64))
        drawn[named] = (units, int(made["pieces_without_a_line"][0]), made["lumen"])
    return drawn


def lengths_over_the_field_um(ends: np.ndarray, field_um: float) -> np.ndarray:
    """The length of the axis of every piece over the closed square of a field, um, in
    space: the length of the piece times the share of it that lies over the field, by
    the two places at which its axis enters and leaves the square along x and along y,
    one operation at a time."""
    with np.errstate(under="ignore"):
        along = ends[:, 1, :] - ends[:, 0, :]
        length = np.sqrt(
            (along[:, 0] * along[:, 0] + along[:, 1] * along[:, 1])
            + along[:, 2] * along[:, 2]
        )
        enter, leave = np.zeros(len(ends)), np.ones(len(ends))
        for axis in (0, 1):
            start, step = ends[:, 0, axis], along[:, axis]
            moves = step != 0.0
            divisor = np.where(moves, step, 1.0)
            first, second = (0.0 - start) / divisor, (field_um - start) / divisor
            inside = (start >= 0.0) & (start <= field_um)
            low = np.where(moves, np.minimum(first, second), np.where(inside, 0.0, 2.0))
            high = np.where(moves, np.maximum(first, second), np.where(inside, 1.0, -1.0))
            enter, leave = np.maximum(enter, low), np.minimum(leave, high)
        shares: np.ndarray = length * np.maximum(leave - enter, 0.0)
    return shares


def numbers_by_nine_drawings(
    eye: Network, arrays: Mapping[str, np.ndarray], drawn: Drawings
) -> dict[str, Any]:
    """Every number of the row of a scene that follows from its network and its truth,
    as it is defined: from the arrays of a truth file, as they are or as an eye is
    written as a left eye, from the two tables, and from the nine drawings of the
    groups, each over the whole depth axis in the frame of the eye. Whole numbers are
    Python's own, and a volume and a length are computed from them one operation at a
    time."""
    nodes, segments, meta, _ = eye
    lumen = arrays["lumen"]
    cells = int(lumen.shape[0])
    has, on_line, hard = lumen > 0, arrays["centreline"] >= 0, arrays["vessel"] > 0
    kinds, beds = arrays["kinds"], arrays["beds"]
    with_lumen = [k for k in range(cells) if has[k].any()]
    units = int(lumen.sum(dtype=np.int64))
    voxel_mm3 = abs(float(np.prod(arrays["step_mm"])))

    def bits(of: np.ndarray) -> np.ndarray:
        counted: np.ndarray = np.unpackbits(of[..., None], axis=-1).sum(axis=-1)
        return counted

    made: dict[str, Any] = {
        "network_nodes": len(nodes),
        "network_segments": len(segments),
        "first_cell": int(arrays["first_cell"][0]),
        "cells": cells,
        "lines": int(arrays["lines"][0]),
        "voxels_lumen": int(np.count_nonzero(has)),
        "voxels_vessel": int(np.count_nonzero(hard)),
        "voxels_centreline": int(np.count_nonzero(on_line)),
        "first_lumen_cell": with_lumen[0] if with_lumen else -1,
        "last_lumen_cell": with_lumen[-1] if with_lumen else -1,
        "voxels_two_kinds": int((bits(kinds) >= 2).sum()),
        "voxels_two_beds": int((bits(beds) >= 2).sum()),
        "voxels_artery_and_vein": int(((kinds & 1 > 0) & (kinds & 2 > 0)).sum()),
        "centreline_voxels_below_half": int((on_line & (lumen < 10240)).sum()),
        "centreline_voxels_without_lumen": int((on_line & ~has).sum()),
        "lumen_units": units,
        "lumen_units_in_vessel": int(lumen[hard].sum(dtype=np.int64)),
        "lumen_mm3": units / 20480.0 * voxel_mm3,
    }
    # the voxels with lumen by the vessel that has them and by layer: those of the drawn
    # pieces first, then those of the other pieces by their bed
    of_tree = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    bed = segments["bed"].to_numpy()
    owner = np.maximum(arrays["piece"], 0)
    made["voxels_drawn_and_beds_by_layer"] = [
        np.bincount(arrays["layer"][has & of_group[owner]], minlength=12).tolist()
        for of_group in (of_tree, *(~of_tree & (bed == code) for code in range(5)))
    ]
    # the groups drawn alone: the volume of each from its units, the pieces without a
    # line from the three kinds, which hold every piece once, and the lumen that the
    # arteries and the veins both hold
    pieces, _ = truth.tubes_of(nodes, segments, CENTRE, FIELD_MM, int(lumen.shape[1]))
    over_field_um = lengths_over_the_field_um(pieces.ends_um, 1000.0 * FIELD_MM)
    groups = groups_drawn_alone(segments)
    for named in interchange.KIND_NAMES.values():
        made[f"lumen_mm3_{named}"] = drawn[named][0] / 20480.0 * voxel_mm3
        made[f"length_mm_{named}"] = float(over_field_um[groups[named]].sum()) / 1000.0
    made["pieces_without_a_line"] = sum(
        drawn[named][1] for named in interchange.KIND_NAMES.values()
    )
    made["lumen_units_artery_and_vein"] = (
        drawn["artery"][0] + drawn["vein"][0] - drawn["artery and vein"][0]
    )
    # the lumen of every bed in every layer: the drawings stand in the frame of the
    # eye, so the layers of a left eye are turned back along their columns
    as_left_eye = float(arrays["step_mm"][2]) < 0.0
    layer = np.flip(arrays["layer"], axis=2) if as_left_eye else arrays["layer"]
    by_layer = []
    for code in range(5):
        of_bed, _, in_voxels = drawn[f"bed{code}"]
        made[f"lumen_mm3_bed{code}"] = of_bed / 20480.0 * voxel_mm3
        made[f"length_mm_bed{code}"] = (
            float(over_field_um[groups[f"bed{code}"]].sum()) / 1000.0
        )
        by_layer.append(
            [0] * 12
            if in_voxels is None
            else [int(in_voxels[layer == n].sum(dtype=np.int64)) for n in range(12)]
        )
    made["lumen_units_by_bed_and_layer"] = by_layer
    rows = truth.crossings(nodes, segments, meta, arrays)
    found = [row for row in rows if row["artery_piece"] >= 0]
    in_order = [row for row in found if row["artery_above"] >= 0]
    made.update(
        crossings=len(rows),
        crossings_artery_above=sum(row["artery_above"] == 1 for row in rows),
        crossings_order_not_as_planned=sum(
            (row["artery_above"] == 1) != row["artery_on_top"] for row in in_order
        ),
        crossings_lumens_overlap=sum(row["gap_um"] < 0.0 for row in found),
        crossings_without_pieces=len(rows) - len(found),
        crossings_at_one_depth=len(found) - len(in_order),
    )
    return made


def same_to_the_last_bit(measured: Mapping[str, Any], expected: Mapping[str, Any]) -> None:
    """Hold the numbers of a row against others: the same names, and under each the
    same value of the same type, a float to its last bit and a table whole number by
    whole number."""
    assert sorted(measured) == sorted(expected)
    for name, value in expected.items():
        assert type(measured[name]) is type(value), name
        assert measured[name] == value, name
        if isinstance(value, list):
            for of_group, counted in zip(measured[name], value):
                assert [type(number) for number in of_group] == [int] * len(counted), name


def held_to_nine_drawings(
    eye: Network,
    as_left_eye: bool,
    arrays: Mapping[str, np.ndarray] | None = None,
    measured: Mapping[str, Any] | None = None,
) -> tuple[Mapping[str, np.ndarray], Drawings, dict[str, Any]]:
    """Hold the numbers of the row of a network against those of its nine drawings, to
    the last bit, and with ``as_left_eye`` those of its arrays as a left eye is written
    as well. Returned are the arrays of its truth, the nine drawings and the numbers."""
    if arrays is None:
        arrays = truth.volume(*eye, CENTRE, FIELD_MM, A_SCANS)
    drawn = nine_drawings(eye, axis_of(arrays))
    expected = numbers_by_nine_drawings(eye, arrays, drawn)
    if measured is None:
        measured = truth.measures(*eye, arrays, CENTRE, FIELD_MM)
    same_to_the_last_bit(measured, expected)
    if as_left_eye:
        written = truth.flipped(arrays)
        same_to_the_last_bit(numbers_by_nine_drawings(eye, written, drawn), expected)
        same_to_the_last_bit(truth.measures(*eye, written, CENTRE, FIELD_MM), expected)
    return arrays, drawn, expected


def test_every_number_of_a_row_is_that_of_nine_drawings_over_the_whole_axis() -> None:
    """The numbers of a row that need the pieces drawn again are defined by nine
    drawings: every kind, arteries and veins together and every bed, each by itself
    over the whole depth axis of the truth, by one call of the rule. However the
    module makes its drawings, it gives the numbers of that definition, every one to
    the last bit and of the same type: for the shared eye; with lumen in the first and
    in the last cell of an axis that has grown at both ends, and with pieces of every
    kind that no sample line meets; without a kind and without two beds; on axes of 80
    and of 96 cells; with more units of lumen in a group, in a layer and in the truth
    than 32 bits hold; and for the arrays of an eye that is written as a left eye, whose
    layers are turned back before a drawing in the frame of the eye is laid on them."""
    eye = the_eye()
    nodes, segments, meta, grid = eye

    # the shared eye, and its arrays as a left eye is written
    arrays, drawn, expected = held_to_nine_drawings(eye, True, the_truth(), the_measures())
    assert axis_of(arrays) == (truth.FIRST_CELL, truth.CELLS)
    # its layers slope along x: read as the file of a left eye has them, without turning
    # them back, the drawings of four beds give other numbers by layer (the bed of the
    # nerve fibre layer lies whole in its layer either way)
    unturned = truth.flipped(arrays)["layer"]
    for code in range(5):
        in_voxels = drawn[f"bed{code}"][2]
        assert in_voxels is not None
        astray = [int(in_voxels[unturned == n].sum(dtype=np.int64)) for n in range(12)]
        as_it_is = expected["lumen_units_by_bed_and_layer"][code]
        assert (astray != as_it_is) == (code > 0) and sum(astray) == sum(as_it_is), code

    # lumen in the first and in the last cell of an axis that has grown at both ends to
    # the most cells that a volume may have, and hairs of every kind between the lines
    grown = with_vessels(
        eye,
        [
            vessel((0.0, 0.33), 0.0, 10.0, -95.0, bed=0),
            vessel((-0.41, 0.0), 90.0, 10.0, 535.0, bed=3),
            hair(0.0, kind=ARTERY),
            hair(0.2, kind=VEIN),
            hair(-0.1),
            hair(-0.3, bed=3),
        ],
    )
    arrays, drawn, expected = held_to_nine_drawings(grown, True)
    assert axis_of(arrays) == (truth.FIRST_CELL - truth.BLOCK_CELLS, truth.MOST_CELLS)
    assert (expected["first_lumen_cell"], expected["last_lumen_cell"]) == (0, 127)
    # 101 pieces of every hair reach over the field. One drawing of a kind does not
    # have the count of the three, and two drawings that share a piece count it twice
    unmet = {named: of_group[1] for named, of_group in drawn.items()}
    assert (unmet["artery"], unmet["vein"], unmet["capillary"]) == (101, 101, 202)
    assert (unmet["artery and vein"], unmet["bed1"], unmet["bed3"]) == (202, 303, 101)
    assert expected["pieces_without_a_line"] == 404

    # no vein, no intermediate bed and no vessel between the beds: three groups without
    # a piece, which are not drawn
    gone = (segments["bed"].isin([2, 4]) | (segments["kind"] == VEIN)).to_numpy()
    assert 3_000 < gone.sum() < len(segments) / 2
    _, drawn, expected = held_to_nine_drawings((nodes, segments[~gone], meta, grid), False)
    by_bed = expected["lumen_units_by_bed_and_layer"]
    assert drawn["vein"] == drawn["bed2"] == drawn["bed4"] == (0, 0, None)
    assert expected["lumen_mm3_vein"] == expected["length_mm_bed2"] == 0.0
    assert by_bed[2] == by_bed[4] == [0] * 12 and min(map(sum, by_bed[:2])) > 0
    assert expected["lumen_units_artery_and_vein"] == 0 < expected["voxels_two_beds"]
    assert expected["crossings_without_pieces"] == expected["crossings"] > 0

    # the planted eye of the layers, whose axis has 80 cells for its deepest vein, with
    # a hair; and with a capillary whose lumen ends at the bottom of an axis of 96
    planted = out_of_place(across=True)
    arrays, _, expected = held_to_nine_drawings(with_vessels(planted, [hair(0.2)]), True)
    assert axis_of(arrays) == (truth.FIRST_CELL, truth.CELLS + truth.BLOCK_CELLS)
    assert expected["pieces_without_a_line"] == 101
    assert all(sum(of_bed) > 0 for of_bed in expected["lumen_units_by_bed_and_layer"])
    deeper = with_vessels(planted, [vessel((0.0, 0.25), 0.0, 10.0, 455.0, bed=3)])
    arrays, _, expected = held_to_nine_drawings(deeper, False)
    assert axis_of(arrays) == (truth.FIRST_CELL, truth.CELLS + 2 * truth.BLOCK_CELLS)
    assert expected["last_lumen_cell"] == 95 and expected["pieces_without_a_line"] == 0

    # more units than 32 bits hold: ten level veins of 120 um in pieces of 200 um, five
    # side by side on each of two levels below the last surface. The veins, arteries and
    # veins together, the bed of the drawn vessels and its lowest layer hold 4.6
    # thousand million units each, as the truth does, where 2^32 is 4.3. A field on
    # the nerve head of a grown eye has two to three times as many in that bed
    wide: list[Planted] = [
        ([(0.2 * n, 0.2 * across, depth_um) for n in range(-4, 5)], 120.0, VEIN, True)
        for depth_um in (400.0, 530.0)
        for across in range(-2, 3)
    ]
    nodes, segments, meta = graph(wide)
    veins = (nodes, segments, {**meta, "crossings": []}, flat_layer_grid(meta["field"]))
    arrays, drawn, expected = held_to_nine_drawings(veins, True)
    assert axis_of(arrays) == (truth.FIRST_CELL, truth.MOST_CELLS)
    of_veins = drawn["vein"][0]
    assert of_veins == drawn["artery and vein"][0] == drawn["bed1"][0] > 2**32
    assert expected["lumen_units_by_bed_and_layer"][1] == [0] * 11 + [of_veins]
    assert expected["lumen_units"] == of_veins > expected["lumen_units_in_vessel"] > 2**32


def test_a_drawing_of_the_measures_lays_the_lumen_alone_on_the_voxels(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The numbers of a row draw the pieces of nine groups again, each on every voxel
    of the truth. A drawing that names the piece, the centre line, the kinds and the
    beds of every voxel lays 12 bytes and more on each; the numbers ask the rule for
    the lumen alone, 2 bytes a voxel, and let a drawing go before the next. Beside the
    arrays that they are given they so ask for less than 8 bytes a voxel at any one
    time (about 4, most of it for the maps of truth values of their counts), for an
    eye as it is and as a left eye is written. And when one of their nine drawings
    begins, less than 1 byte a voxel stands of what they have asked for till then
    (about 0.08): neither the lumen of a drawing before it nor a map of truth values
    of the counts. That is held on the most depth cells that a volume may have, with
    thin vessels of every kind and bed, so that the voxels are what counts and not the
    pieces."""
    thin = [
        vessel((0.0, 0.33), 0.0, 10.0, -95.0, bed=0),
        vessel((0.0, 0.2), 0.0, 10.0, 40.0, kind=ARTERY),
        vessel((0.0, 0.1), 0.0, 10.0, 60.0, kind=VEIN),
        vessel((0.0, 0.0), 0.0, 10.0, 80.0, bed=2),
        vessel((0.0, -0.1), 0.0, 10.0, 200.0, bed=4),
        vessel((0.0, -0.2), 0.0, 10.0, 535.0, bed=3),
    ]
    nodes, segments, meta = network(thin)
    capillaries_by_their_beds(segments)
    meta = {**meta, "crossings": []}
    eye: Network = (nodes, segments, meta, flat_layer_grid(meta["field"]))
    arrays = truth.volume(*eye, CENTRE, FIELD_MM, A_SCANS)
    first_cell, cells = axis_of(arrays)
    voxels = cells * A_SCANS * A_SCANS
    assert cells == truth.MOST_CELLS and len(segments) < 2_000
    groups = groups_drawn_alone(segments)
    assert all(use.any() for use in groups.values()) and len(groups) == 9

    # the drawing that the numbers ask of the rule is watched: what stands of the memory
    # that was asked for when the numbers begin, and then when each drawing begins
    draw = tubes._lumen_alone
    standing: list[int] = []

    def watched(*asked: Any) -> tuple[np.ndarray, int]:
        standing.append(tracemalloc.get_traced_memory()[0])
        return draw(*asked)

    def numbers_of(given: Mapping[str, np.ndarray]) -> None:
        standing[:] = [tracemalloc.get_traced_memory()[0]]
        truth.measures(*eye, given, CENTRE, FIELD_MM)

    monkeypatch.setattr(tubes, "_lumen_alone", watched)
    for given in (arrays, truth.flipped(arrays)):
        asked = traced_peak(lambda: numbers_of(given))
        assert asked < 8 * voxels, asked / voxels
        at_the_start, *at_a_drawing = standing
        assert len(at_a_drawing) == len(groups)
        assert max(at_a_drawing) - at_the_start < voxels, (
            np.subtract(at_a_drawing, at_the_start) / voxels
        )
    # one drawing of the rule with its five arrays asks for more than that
    pieces, plane = truth.tubes_of(nodes, segments, CENTRE, FIELD_MM, A_SCANS)
    with_names = traced_peak(
        lambda: tubes.shares(pieces, plane, 5.0 * first_cell, 5.0, cells, use=groups["bed3"])
    )
    assert with_names > 12 * voxels


# A graph that is planted by hand, every coordinate a whole number of 64ths of a mm.
# A vessel is the places that it passes (x and y in mm, the depth in um), its lumen
# (um), its kind and whether it is drawn; a place that two vessels have is one node.
EIGHTH = 0.125
DRAWN_ARTERY = ([(EIGHTH * n, 0.0, 100.0) for n in range(-3, 4)], 40.0, ARTERY, True)
# A capillary that leaves the artery at a node of its axis, turns and comes back
# through its lumen at the next node, 250 um further along its own way.
LEAVES_AND_COMES_BACK = (
    [
        (-0.25, 0.0, 100.0),
        (-0.25, 0.0625, 100.0),
        (-0.125, 0.0625, 100.0),
        (-0.125, 0.015625, 100.0),
        (-0.125, -0.0625, 100.0),
    ],
    6.0,
    CAPILLARY,
    False,
)
# Two capillaries that meet at a node; two that cross 20 um apart in depth; two that
# cross 2 um apart in depth without a node, their lumens of 6 um through each other;
# and two that do so beside the field.
A_JUNCTION = (
    ([(0.125, 0.25, 60.0), (0.25, 0.25, 60.0), (0.375, 0.25, 60.0)], 6.0, CAPILLARY, False),
    ([(0.25, 0.125, 60.0), (0.25, 0.25, 60.0), (0.25, 0.375, 60.0)], 6.0, CAPILLARY, False),
)
APART_IN_DEPTH = (
    ([(0.125, -0.25, 60.0), (0.375, -0.25, 60.0)], 6.0, CAPILLARY, False),
    ([(0.25, -0.375, 80.0), (0.25, -0.125, 80.0)], 6.0, CAPILLARY, False),
)
THROUGH_EACH_OTHER = (
    ([(-0.375, -0.25, 60.0), (-0.125, -0.25, 60.0)], 6.0, CAPILLARY, False),
    ([(-0.25, -0.375, 62.0), (-0.25, -0.125, 62.0)], 6.0, CAPILLARY, False),
)
BESIDE_THE_FIELD = (
    ([(0.5625, 0.3125, 60.0), (0.8125, 0.3125, 60.0)], 6.0, CAPILLARY, False),
    ([(0.6875, 0.1875, 62.0), (0.6875, 0.4375, 62.0)], 6.0, CAPILLARY, False),
)
Planted = tuple[list[tuple[float, float, float]], float, int, bool]


def graph(vessels: Sequence[Planted]) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Planted vessels as the nodes and the segments of a network, with the description
    of a field of 1 mm about the origin and a margin of 0.4 mm."""
    drawn_role, capillary_role = roles()
    places: dict[tuple[float, float, float], int] = {}
    pieces = []
    for points, lumen_um, kind, drawn in vessels:
        ids = [places.setdefault(point, len(places)) for point in points]
        for a, b in zip(ids, ids[1:]):
            role = drawn_role if drawn else capillary_role
            pieces.append((a, b, lumen_um / 2000.0, kind, 1, role))
    nodes = pd.DataFrame(
        [(x, y, depth_um / 1000.0) for x, y, depth_um in places], columns=["x", "y", "depth"]
    )
    segments = pd.DataFrame(pieces, columns=["a", "b", "radius", "kind", "bed", "role"])
    return nodes, segments, {"field": {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.4}}


def test_vessels_through_each_other_are_counted_on_the_graph() -> None:
    """Two lumens through each other are one lumen in a drawing, as at a junction, so
    the two faults of this kind are counted on the graph. A pair of pieces without a
    node in common whose axes cross in the plane over the field, nearer to each other
    along depth than their two radii together, is counted once: not where the two
    vessels meet at a node, not where they cross further apart in depth, and not
    beside the field. And the length of a vessel that is not drawn inside the lumen of
    a drawn one is counted without the first stretch of a vessel that leaves it, which
    begins on its axis."""
    assert (truth.INSIDE_PART_UM, truth.FIRST_STRETCH_RADII, truth.FIRST_STRETCH_UM) == (
        2.0,
        1.2,
        5.0,
    )

    def counted(*vessels: Planted) -> tuple[int, float]:
        found = truth.through_each_other(*graph(vessels), CENTRE, FIELD_MM)
        assert list(found) == ["pairs_through_each_other", "length_mm_in_drawn_lumen"]
        pairs, inside_mm = found.values()
        assert type(pairs) is int and type(inside_mm) is float
        return pairs, inside_mm

    assert counted(DRAWN_ARTERY) == (0, 0.0)
    assert counted(*A_JUNCTION) == counted(*APART_IN_DEPTH) == (0, 0.0)
    assert counted(*THROUGH_EACH_OTHER) == (1, 0.0)
    assert counted(*BESIDE_THE_FIELD) == (0, 0.0)
    # the capillary that leaves the artery and comes back through its lumen. It crosses
    # the axis at a node of the artery, and is counted there with the piece of the
    # artery that begins at the node, once. Of its first piece, 62.5 um from the node
    # at which it leaves, the first 20 um lie inside the lumen and are not counted: a
    # piece begins 0 um from the artery, and the first stretch is 1.2 x 20 + 5 = 29 um.
    # On its way back it is asked in parts of 1.953 um, 24 in the piece of 46.875 um
    # and 40 in the piece of 78.125 um, and 2 and 18 of them have their middle nearer
    # than 20 um to the middle of a part of the artery, which lies 0.992 um beside it
    pairs, inside_mm = counted(DRAWN_ARTERY, LEAVES_AND_COMES_BACK)
    assert pairs == 1 and inside_mm == pytest.approx(20 * 0.125 / 64.0, rel=1e-12)
    assert inside_mm == pytest.approx(0.0390625, rel=1e-12)
    # with a lumen of 60 um in the place of 40, the first stretch is 41 um, as before
    # all of the first piece; with one of 160 um it is 101 um, and of the way back the
    # piece that begins 62.5 um from the artery is not counted either
    wide = (DRAWN_ARTERY[0], 60.0, ARTERY, True)
    assert counted(wide, LEAVES_AND_COMES_BACK)[1] > inside_mm
    wider = (DRAWN_ARTERY[0], 160.0, ARTERY, True)
    way_back = counted(wider, LEAVES_AND_COMES_BACK)[1]
    assert way_back == pytest.approx((24 + 40) * 0.125 / 64.0, rel=1e-12)
    # all of them together: every pair and every length is counted once
    everything = (
        DRAWN_ARTERY,
        LEAVES_AND_COMES_BACK,
        *A_JUNCTION,
        *APART_IN_DEPTH,
        *THROUGH_EACH_OTHER,
        *BESIDE_THE_FIELD,
    )
    assert counted(*everything) == (2, inside_mm)
    # in a field that holds the crossing beside it, that pair is counted
    nodes, segments, meta = graph(BESIDE_THE_FIELD)
    beside = truth.through_each_other(nodes, segments, meta, (0.5, 0.25), FIELD_MM / 2)
    assert beside == {"pairs_through_each_other": 1, "length_mm_in_drawn_lumen": 0.0}
    # the planted eye of the layers: the capillary across the artery crosses its axis at
    # one depth, and 20 of its parts of 2 um lie inside the lumen of 40 um
    nodes, segments, meta, _ = out_of_place(across=True)
    of_eye = truth.through_each_other(nodes, segments, meta, CENTRE, FIELD_MM)
    assert of_eye["pairs_through_each_other"] == 1
    assert of_eye["length_mm_in_drawn_lumen"] == pytest.approx(0.040, rel=1e-9)
    nodes, segments, meta, _ = out_of_place()
    assert truth.through_each_other(nodes, segments, meta, CENTRE, FIELD_MM) == {
        "pairs_through_each_other": 0,
        "length_mm_in_drawn_lumen": 0.0,
    }


def test_what_cannot_be_counted_on_a_graph_is_refused_by_name() -> None:
    """The door of the count on the graph: what the truth refuses of the tables and of
    a field at the edge of its network, because a piece that the tables lack could
    cross one that they have; and tables with which the count would take memory
    without bound, before an array of parts or of pairs is made: more than 40 m of
    vessel about a field, and pieces that lie on each other in millions of pairs."""
    nodes, segments, meta = graph(THROUGH_EACH_OTHER)
    assert truth.through_each_other(nodes, segments, meta, CENTRE, FIELD_MM) == {
        "pairs_through_each_other": 1,
        "length_mm_in_drawn_lumen": 0.0,
    }
    with pytest.raises(ValueError, match="lack the column 'role'"):
        truth.through_each_other(nodes, segments.drop(columns="role"), meta, CENTRE, FIELD_MM)
    with pytest.raises(ValueError, match="lacks its 'field'"):
        truth.through_each_other(nodes, segments, {}, CENTRE, FIELD_MM)
    with pytest.raises(ValueError, match="edge of its network on the side of greater x"):
        truth.through_each_other(nodes, segments, meta, (0.35, 0.0), FIELD_MM)
    with pytest.raises(ValueError, match="centre_mm is the centre of a field"):
        truth.through_each_other(nodes, segments, meta, ("0", 0.0), FIELD_MM)
    not_finite = nodes.assign(depth=[0.06, math.nan, 0.062, 0.062])
    with pytest.raises(ValueError, match="row 0"):
        truth.through_each_other(not_finite, segments, meta, CENTRE, FIELD_MM)

    _, capillary_role = roles()

    def lines(count: int, from_x: float, to_x: float, spread_mm: float) -> list[pd.DataFrame]:
        """So many capillaries of one piece each, level along x between two places, side
        by side over a width of the field: their nodes and their segments."""
        y = np.linspace(-spread_mm / 2.0, spread_mm / 2.0, count)
        ends = pd.DataFrame(
            {"x": np.repeat([from_x, to_x], count), "y": np.tile(y, 2), "depth": 0.05}
        )
        pieces = pd.DataFrame({"a": np.arange(count), "b": count + np.arange(count)})
        pieces = pieces.assign(radius=0.003, kind=CAPILLARY, bed=1, role=capillary_role)
        return [ends, pieces]

    # 55,000 capillaries of 0.78 mm side by side: 42.9 m of vessel, which is 21 million
    # parts of 2 um where 20 million are looked at
    with pytest.raises(ValueError, match="42,900 mm long in the plane") as refused:
        truth.through_each_other(*lines(55_000, -0.39, 0.39, 0.8), meta, CENTRE, FIELD_MM)
    assert "in parts of 2 um, 20,000,000 at the most" in str(refused.value)
    assert "Places of the network that are not in mm?" in str(refused.value)
    # 7,000 capillaries of 10 um on one and the same line: every two of them lie within
    # 12 um of each other, 24 million pairs where 20 million are looked at
    with pytest.raises(ValueError, match="24,496,500 pairs of parts of pieces") as refused:
        truth.through_each_other(*lines(7_000, 0.0, 0.01, 0.0), meta, CENTRE, FIELD_MM)
    assert "among 20,000,000 such pairs at the most" in str(refused.value)
    # a tenth of them are counted: no two cross, because they run side by side
    assert truth.through_each_other(*lines(700, 0.0, 0.01, 0.0), meta, CENTRE, FIELD_MM) == {
        "pairs_through_each_other": 0,
        "length_mm_in_drawn_lumen": 0.0,
    }


# ----------------------------------------------------------------------------
# a stem is a drawn vessel
# ----------------------------------------------------------------------------
def test_a_stem_is_a_drawn_vessel_of_the_truth() -> None:
    """A drawn vessel of the truth is a piece of one of the roles
    ``interchange.TREE_ROLES``: a kept segment of the node table or a stem, of which
    the network of a grown eye has hundreds. The networks of the other tests draw every
    artery and vein with the first of the two roles. Here vessels of the shared eye are
    stems, and the truth has to take them for drawn in each of the three places where
    it asks: a crossing of which a vessel is a stem has its two pieces and its order;
    the voxels of a stem stand with the drawn arteries and veins in the table of the
    voxels by vessel and by layer, and not with the superficial bed, whose label a stem
    carries; and a capillary inside the lumen of a stem is one inside a drawn lumen.
    Every number of a row is the number that it is where every drawn piece is a kept
    segment."""
    kept, _ = roles()
    (stem,) = (role for role in interchange.TREE_ROLES if role != kept)
    nodes, segments, meta, grid = the_eye()
    arrays = the_truth()
    role, kind = segments["role"].to_numpy(), segments["kind"].to_numpy()
    # in the shared eye every artery and every vein is a kept piece, and no other piece
    assert np.array_equal(role == kept, kind != CAPILLARY) and not (role == stem).any()
    rows = truth.crossings(nodes, segments, meta, arrays)
    through = truth.through_each_other(nodes, segments, meta, CENTRE, FIELD_MM)
    assert through["pairs_through_each_other"] > 100
    assert through["length_mm_in_drawn_lumen"] > 1.0
    # the voxels of the drawn vessels by layer, counted without a role: those whose
    # widest piece is an artery or a vein
    has = arrays["lumen"] > 0
    of_the_drawn = np.bincount(
        arrays["layer"][has & (arrays["kind"] != CAPILLARY)], minlength=12
    ).tolist()
    assert the_measures()["voxels_drawn_and_beds_by_layer"][0] == of_the_drawn
    assert min(of_the_drawn[:6]) > 0

    for as_stems in (kind == VEIN, kind == ARTERY, kind != CAPILLARY):
        with_stems = segments.assign(role=np.where(as_stems, stem, role).astype(role.dtype))
        # with stems it is a network of the exchange format still
        interchange.validate(nodes, with_stems, meta, grid)
        # the crossings: the two pieces, the depths and the order of every row
        found = truth.crossings(nodes, with_stems, meta, arrays)
        np.testing.assert_equal(found, rows)
        assert [row["artery_above"] for row in found] == [1, 0, 1, 1, -1]
        for row in found[:4]:
            assert as_stems[row["artery_piece"]] or as_stems[row["vein_piece"]]
        # the table of the voxels by vessel and by layer, and every other number of a row
        counted = truth.measures(nodes, with_stems, meta, grid, arrays, CENTRE, FIELD_MM)
        assert counted["voxels_drawn_and_beds_by_layer"][0] == of_the_drawn
        assert counted == the_measures()
        # the vessels that are not drawn inside the lumen of a drawn one
        assert truth.through_each_other(nodes, with_stems, meta, CENTRE, FIELD_MM) == through

    # and to the number, in the planted eye of the layers: the capillary across the
    # artery lies with 20 parts of 2 um inside its lumen, also where that artery is a stem
    nodes, segments, meta, _ = out_of_place(across=True)
    is_artery = segments["kind"].to_numpy() == ARTERY
    of_a_stem = segments.assign(
        role=np.where(is_artery, stem, segments["role"]).astype(segments["role"].dtype)
    )
    inside = truth.through_each_other(nodes, of_a_stem, meta, CENTRE, FIELD_MM)
    assert inside["pairs_through_each_other"] == 1
    assert inside["length_mm_in_drawn_lumen"] == pytest.approx(0.040, rel=1e-9)


# ----------------------------------------------------------------------------
# what a scan could show
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", DEVICES)
@pytest.mark.parametrize("moving", [False, True])
def test_shown_is_what_the_two_functions_of_the_acquisition_give(
    name: str, moving: bool
) -> None:
    made, shot = the_scene(name), a_shot(name, moving)
    first_cell, cells = axis_of(the_truth())

    of_scan = truth.shown(made, shot, first_cell, cells)

    volumes = made.preset.volumes
    assert volumes == len(shot.record["volumes"]) == (1 if name == "plex_3mm" else 2)
    read = read_by_volume(made, shot, first_cell, cells)
    either = np.logical_or.reduce(read)
    assert of_scan["shown"].dtype == np.uint8 and set(np.unique(of_scan["shown"])) == {0, 1}
    assert np.array_equal(of_scan["shown"] > 0, either)
    assert np.array_equal(of_scan["shift_px"], shifts_of(shot))
    assert of_scan["shift_px"].dtype == np.int8
    assert of_scan["shift_px"].shape == (volumes, A_SCANS, A_SCANS, 2)
    assert of_scan["first_cell"].tolist() == [first_cell]
    assert of_scan["shift_px"].any() == moving
    if moving:
        # the dark line of a B-scan only dims it: what could be shown stays
        assert shot.record["line_gain"].min() < 0.8 and either[:, 30].any()
        if volumes == 2:
            assert (read[0] != read[1]).any()
    # 0 in a cell that the scene does not hold, whatever the axis
    grid = made.grid
    assert not of_scan["shown"][: grid.k_top - first_cell].any()
    assert not of_scan["shown"][grid.k_bottom - first_cell :].any()
    longer = truth.shown(made, shot, -30, 120)
    assert np.array_equal(longer["shown"][first_cell + 30 :][:cells], of_scan["shown"])
    assert int(longer["shown"].sum()) == int(of_scan["shown"].sum())
    short = truth.shown(made, shot, 8, 12)
    assert np.array_equal(short["shown"], of_scan["shown"][12:24])
    # it is no part of the lumen: the beam is wider than a capillary
    lumen = the_truth()["lumen"]
    assert int(of_scan["shown"].sum()) > 1.5 * int((lumen > 0).sum())
    if not moving:
        assert ((of_scan["shown"] > 0) & (lumen == 0)).sum() > 10_000
        assert ((of_scan["shown"] == 0) & (the_truth()["vessel"] > 0)).any()
        # out of focus the beam of a scan is wider than that of its preset, and what the
        # scan could show is read under the beam of the scan
        blurred = acquire(made, 11, Acquisition(motion=0.0, defocus_um=20.0))
        assert blurred.record["beam_um"] > shot.record["beam_um"]
        assert shot.record["beam_um"] == made.preset.beam_fwhm_um
        of_blurred = truth.shown(made, blurred, first_cell, cells)["shown"]
        under_its_beam = read_by_volume(made, blurred, first_cell, cells)
        assert np.array_equal(of_blurred > 0, np.logical_or.reduce(under_its_beam))
        assert int(of_blurred.sum()) > int(of_scan["shown"].sum())
        # the noise, the speckle, the tails and the display of a scan change nothing,
        # and neither does its seed
        quiet = truth.shown(made, acquire(made, 12, QUIET), first_cell, cells)
        assert np.array_equal(quiet["shown"], of_scan["shown"])


def test_shown_is_0_where_a_volume_left_no_flow() -> None:
    first_cell, cells = axis_of(the_truth())
    band = slice(40, 49)
    blink = planted(A_SCANS, blinks=[{"line": 40, "lines": 9}])
    still = planted(A_SCANS)
    scan = Acquisition(motion=0.0, blinks=1)

    # a preset of one volume: nothing is shown in the band that a blink took
    one = the_scene("plex_3mm")
    shot = scan_with(one, 21, scan, [blink])
    assert shot.record["blink"][band].all() and shot.record["blink"].sum() == 9 * A_SCANS
    assert max(float(picture[44].max()) for picture in shot.linear.values()) == 0.0
    of_scan = truth.shown(one, shot, first_cell, cells)["shown"] > 0
    read = read_by_volume(one, shot, first_cell, cells)[0]
    assert read[:, band].sum() > 2_000 and not of_scan[:, band].any()
    outside = np.ones(A_SCANS, dtype=bool)
    outside[band] = False
    assert np.array_equal(of_scan[:, outside], read[:, outside])

    # a preset of two volumes: the band keeps what the second volume read
    two = the_scene("angiovue_6mm_hd")
    shot = scan_with(two, 21, scan, [blink, still])
    of_scan = truth.shown(two, shot, first_cell, cells)["shown"] > 0
    first, second = read_by_volume(two, shot, first_cell, cells)
    assert np.array_equal(of_scan[:, band], second[:, band]) and second[:, band].any()
    assert (first[:, band] & ~second[:, band]).any()
    assert np.array_equal(of_scan[:, outside], (first | second)[:, outside])
    # a blink in both volumes takes where their bands cross, and nothing else
    shot = scan_with(two, 21, scan, [blink, blink])
    of_scan = truth.shown(two, shot, first_cell, cells)["shown"] > 0
    assert not of_scan[:, band, band].any() and of_scan[:, band, :40].any()
    assert np.array_equal(
        of_scan[:, outside][:, :, outside], (first | second)[:, outside][:, :, outside]
    )

    # a reflectance a decade or more below the median scan takes the flow to nothing
    log_r = np.zeros((A_SCANS, A_SCANS))
    log_r[10:20, 10:60], log_r[30:40, 10:60], log_r[60:70, 10:60] = -1.0, -1.2, -0.99
    for made in (one, two):
        shot = scan_with(made, 22, Acquisition(motion=0.0), reflectance=log_r)
        of_scan = truth.shown(made, shot, first_cell, cells)["shown"] > 0
        read = np.logical_or.reduce(read_by_volume(made, shot, first_cell, cells))
        gone = np.zeros((A_SCANS, A_SCANS), dtype=bool)
        gone[10:20, 10:60] = gone[30:40, 10:60] = True
        assert read[:, gone].sum() > 1_000 and not of_scan[:, gone].any()
        assert np.array_equal(of_scan[:, ~gone], read[:, ~gone])
        assert of_scan[:, 60:70, 10:60].any()

    # a dark line dims a B-scan and leaves what it could show; a gain of nothing does not
    for gain, left in ((0.3, True), (0.0, False)):
        dark = planted(A_SCANS, events=[event(70, kind="dark", gain=gain, width=2)])
        shot = scan_with(one, 23, Acquisition(motion=0.0), [dark])
        of_scan = truth.shown(one, shot, first_cell, cells)["shown"] > 0
        read = read_by_volume(one, shot, first_cell, cells)[0]
        assert read[:, 70:72].any() and read[:, 72].any()
        assert np.array_equal(of_scan[:, 70:72], read[:, 70:72] & left)
        # its two B-scans and no other
        assert np.array_equal(of_scan[:, :70], read[:, :70])
        assert np.array_equal(of_scan[:, 72:], read[:, 72:])

    # and nothing is shown of a vessel without flow: it has lumen and looks under the
    # beam, and no signal
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 20.0, 60.0, kind=ARTERY, speed=0.0),
            vessel((0.0, -0.2), 0.0, 20.0, 60.0, kind=VEIN, speed=2.0),
        ]
    )
    surfaces = from_layer_grid(flat_layer_grid(tables[2]["field"]))
    stalled = build_scene(*tables, surfaces, preset("plex_3mm", **PATTERN))
    shot = acquire(stalled, 5, Acquisition(motion=0.0))
    of_scan = truth.shown(stalled, shot, first_cell, cells)["shown"] > 0
    under_beam = cells_at_a_scans(stalled, shot.record["beam_um"], 0, None)
    assert (under_beam.lumen[:, 29:31] > 0).any() and (under_beam.looks[:, 29:31] > 0).any()
    assert not (under_beam.signal[:, 25:35] > 0).any()
    assert (under_beam.signal[:, 65:75] > 0).any()
    assert not of_scan[:, 25:35].any() and of_scan[:, 65:75].any()

    # a record that does not say how its scan read is refused
    shot = a_shot("plex_3mm", False)
    for lacking, named in (
        ("volumes", "volumes"),
        ("reflectance_log10", "reflectance"),
        ("beam_um", "beam"),
    ):
        record = {key: value for key, value in shot.record.items() if key != lacking}
        with pytest.raises(ValueError, match=f"does not say how its scan read.*{named}"):
            truth.shown(
                one, Shot(shot.images, shot.linear, shot.clean, shot.raw, record), -4, 64
            )
    with pytest.raises(ValueError, match="does not say how its scan read.*NoneType"):
        truth.shown(one, None, -4, 64)  # type: ignore[arg-type]
    record = {**shot.record, "volumes": shot.record["volumes"] * 2}
    with pytest.raises(ValueError, match="are not the 1 of the preset"):
        truth.shown(one, Shot(shot.images, shot.linear, shot.clean, shot.raw, record), -4, 64)
    # nor is a shift that the bytes of a file of a scan do not hold
    far = [dict(volume) for volume in shot.record["volumes"]]
    far[0]["shift_px"] = np.full((A_SCANS, A_SCANS, 2), 128)
    record = {**shot.record, "volumes": far}
    with pytest.raises(ValueError, match="a shift of more than 127 fine pixels"):
        truth.shown(one, Shot(shot.images, shot.linear, shot.clean, shot.raw, record), -4, 64)


def test_a_shot_of_another_scene_says_nothing_of_what_was_shown() -> None:
    """What a scan could show is read from the cells of a scene by the record of a shot of
    it. The shot of another scene is refused by what it differs in, whether it has another
    preset, another field, other vessels or another eye."""
    nodes, segments, meta, grid = the_eye()
    surfaces, device = from_layer_grid(grid), preset("plex_3mm", **PATTERN)
    shot = a_shot("plex_3mm", True)
    x_mm, y_mm = CENTRE
    others = {
        "made with the preset 'plex_3mm', and the scene has 'angiovue_6mm_hd'": the_scene(
            "angiovue_6mm_hd"
        ),
        "its field lies about": build_scene(
            nodes, segments, meta, surfaces, device, (x_mm + 0.01, y_mm)
        ),
        "its network has other vessels in the field": build_scene(
            nodes, segments.assign(radius=1.1 * segments["radius"]), meta, surfaces, device
        ),
        f"of the seed {meta['seed']}, and that of the scene of the seed 99": build_scene(
            nodes, segments, {**meta, "seed": 99}, surfaces, device
        ),
    }
    for said, other in others.items():
        for asked in (truth.shown, truth.shown_beyond):
            with pytest.raises(ValueError, match=f"not a scan of this scene: .*{said}"):
                asked(other, shot, -4, 64)


def test_an_a_scan_that_read_beside_the_field_is_counted() -> None:
    # by hand, on 8 A-scans: a fine pixel is beside the field below 0 and above 31
    shifts = np.zeros((2, 8, 8, 2), dtype=np.int8)
    assert truth.displaced(shifts) == (0, 0)
    shifts[0, 3, 4] = (5, -3)  # inside: columns 21 to 24, rows 15 to 18
    assert truth.displaced(shifts) == (1, 0)
    shifts[1, 3, 4] = (-2, 7)  # the same A-scan in the other volume counts once
    assert truth.displaced(shifts) == (1, 0)
    for at, shift in (
        ((2, 0), (-1, 0)),
        ((2, 7), (1, 0)),
        ((0, 5), (0, 1)),
        ((7, 5), (0, -1)),
    ):
        one = np.zeros((1, 8, 8, 2), dtype=np.int8)
        one[0][at] = shift
        assert truth.displaced(one) == (1, 1), at
        one[0][at] = (-shift[0], -shift[1])
        assert truth.displaced(one) == (1, 0), at
        # as an eye is written as a left eye the counts are the same
        of_a_file = {
            "shown": np.zeros((1, 8, 8), dtype=np.uint8),
            "shift_px": one,
            "first_cell": np.array([0]),
        }
        assert truth.displaced(truth.flipped(of_a_file)["shift_px"]) == (1, 0)
    # at the far edge the last fine pixel of an A-scan decides: 4 j + 3 + x above 31
    edge = np.zeros((1, 8, 8, 2), dtype=np.int8)
    edge[0, :, 6, 0] = 4
    assert truth.displaced(edge) == (8, 0)
    edge[0, :, 6, 0] = 5
    assert truth.displaced(edge) == (8, 8)

    # a scan of the eye: B-scans displaced by 10 fine pixels towards greater x read
    # beside the field in their last three A-scans
    made = the_scene("plex_3mm")
    plan = planted(A_SCANS, events=[event(30, (25.0, 0.0), hold=6)])
    shot = scan_with(made, 31, Acquisition(), [plan], [])
    of_scan = truth.shown(made, shot, *axis_of(the_truth()))
    assert (of_scan["shift_px"][0, 30:36] == (10, 0)).all()
    assert truth.displaced(of_scan["shift_px"]) == (6 * A_SCANS, 6 * 3)
    assert truth.displaced(truth.flipped(of_scan)["shift_px"]) == (6 * A_SCANS, 6 * 3)
    assert truth.displaced(shifts_of(a_shot("plex_3mm", False))) == (0, 0)
    for wrong, named in (
        (np.zeros((8, 8, 2), dtype=np.int8), "of the shape"),
        (np.zeros((1, 8, 8, 2)), "whole fine pixels"),
        (np.zeros((1, 8, 6, 2), dtype=np.int8), "of the shape"),
    ):
        with pytest.raises(ValueError, match=named):
            truth.displaced(wrong)


@pytest.mark.parametrize("name", DEVICES)
def test_what_a_scan_showed_beyond_the_axis_of_the_truth_is_counted(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A capillary that runs 12 um beside the border of the field, below the standard
    depth axis or above it, has no lumen over the field: the axis of the truth does not
    grow for it. The scene holds it, and the beam of the A-scans at the border reads
    it, in depth cells that the axis does not have. What a scan could show leaves
    those voxels out of its array, and they are counted: as many as an axis that holds
    every cell of the scene has more. At 30 um beside the field nothing is read."""
    device = preset(name, **PATTERN)
    still = Acquisition(motion=0.0)
    cases = ((12.0, 330.0, True), (12.0, -45.0, True), (30.0, 330.0, False))
    for beside_um, depth_um, read in cases:
        over_the_field = vessel((0.0, 0.0), 0.0, 10.0, 100.0)
        beside = vessel((0.0, 0.5 + beside_um / 1000.0), 0.0, 10.0, depth_um)
        nodes, segments, meta = network([over_the_field, beside])
        meta, grid = {**meta, "crossings": []}, flat_layer_grid(meta["field"])
        arrays = truth.volume(nodes, segments, meta, grid, CENTRE, FIELD_MM, A_SCANS)
        first_cell, cells = axis_of(arrays)
        assert (first_cell, cells) == (truth.FIRST_CELL, truth.CELLS)
        made = build_scene(nodes, segments, meta, from_layer_grid(grid), device)
        shot = acquire(made, 5, still)
        # the scene holds the capillary in cells that the axis of the truth does not have
        at = made.grid
        assert at.k_top < first_cell or at.k_bottom > first_cell + cells

        on_the_axis = truth.shown(made, shot, first_cell, cells)["shown"]
        beyond = truth.shown_beyond(made, shot, first_cell, cells)

        whole = truth.shown(made, shot, at.k_top - 2, at.k_bottom - at.k_top + 4)["shown"]
        assert beyond == int(whole.sum()) - int(on_the_axis.sum())
        assert (beyond > 0) == read, (beside_um, depth_um)
        if read:
            # two depth cells of the capillary, under the beam of the A-scans of one row
            assert beyond == 2 * A_SCANS and int(on_the_axis.sum()) > 2 * beyond
            outside = np.flatnonzero(whole.any(axis=(1, 2))) + at.k_top - 2
            cut = outside[(outside < first_cell) | (outside >= first_cell + cells)]
            assert cut.tolist() == [int(depth_um // 5) - 1, int(depth_um // 5)]
        # on an axis that holds every cell of the scene nothing lies beyond it
        assert truth.shown_beyond(made, shot, at.k_top - 2, at.k_bottom - at.k_top + 4) == 0
        # and the truth has no lumen that the cells of the instrument lack
        assert truth.against_cells(made, arrays["lumen"], first_cell) == (0, 0)

    # a scene whose cells with lumen all lie on the axis has nothing beyond it, and no
    # cell is read to say so
    made, shot = the_scene(name), a_shot(name, True)
    first_cell, cells = axis_of(the_truth())

    def not_read(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("a cell was read")

    monkeypatch.setattr(truth.acquire, "cells_at_a_scans", not_read)
    assert truth.shown_beyond(made, shot, first_cell, cells) == 0
    monkeypatch.undo()
    # on a shorter axis the cells that it lacks are counted, in a scan that moved too
    of_scan = truth.shown(made, shot, first_cell, cells)["shown"]
    short = truth.shown(made, shot, 8, 12)["shown"]
    assert truth.shown_beyond(made, shot, 8, 12) == int(of_scan.sum()) - int(short.sum()) > 0
    # what is no axis and a record that does not say how its scan read are refused
    with pytest.raises(ValueError, match="A depth axis has 1 to MOST_CELLS"):
        truth.shown_beyond(made, shot, first_cell, 0)
    record = {key: value for key, value in shot.record.items() if key != "beam_um"}
    with pytest.raises(ValueError, match="does not say how its scan read.*beam"):
        truth.shown_beyond(made, Shot({}, {}, {}, {}, record), first_cell, cells)


@pytest.mark.parametrize("name", DEVICES)
def test_a_left_eye_flips_columns_and_the_x_of_a_shift(name: str) -> None:
    made, shot = the_scene(name), a_shot(name, True)
    arrays, held = the_truth(), the_cells(name)
    first_cell, cells = axis_of(arrays)
    of_scan = truth.shown(made, shot, first_cell, cells)

    left = {
        folder: truth.flipped(of_eye)
        for folder, of_eye in (("truth", arrays), ("cells", held), ("shown", of_scan))
    }

    # every array with a column axis is turned along it, as a view, and no other is
    for folder, of_eye in (("truth", arrays), ("cells", held), ("shown", of_scan)):
        assert list(left[folder]) == list(of_eye)
        for array_name, array in of_eye.items():
            written = left[folder][array_name]
            assert written.dtype == array.dtype and written.shape == array.shape
            if array.ndim == 1:
                continue
            columns = 2 if array.ndim >= 3 else 1
            if array_name != "shift_px":
                assert np.shares_memory(written, array)
                assert np.array_equal(written, np.flip(array, axis=columns)), array_name
    assert left["cells"]["first_cell"] is held["first_cell"]
    assert np.array_equal(left["truth"]["lumen"][:, :, 3], arrays["lumen"][:, :, A_SCANS - 4])
    assert np.array_equal(
        left["cells"]["cover"][:, :, 5], held["cover"][:, :, FINE * A_SCANS - 6]
    )
    slab = next(iter(made.slabs))
    assert np.array_equal(
        left["cells"][f"slab_end_{slab}"], held[f"slab_end_{slab}"][:, ::-1]
    )
    # the x of a shift changes its sign, its y does not
    assert np.array_equal(
        left["shown"]["shift_px"][..., 0], -of_scan["shift_px"][:, :, ::-1, 0]
    )
    assert np.array_equal(
        left["shown"]["shift_px"][..., 1], of_scan["shift_px"][:, :, ::-1, 1]
    )
    assert not arrays["lumen"].flags.writeable and arrays["step_mm"][2] == 0.01

    # one rule in the frame of the picture as written: the A-scan at (row, column) read
    # the cover of the file at the fine columns C + x and the fine rows R - y of its own
    # fine pixels, where that lies in the file
    side = FINE * A_SCANS
    rows, columns = np.meshgrid(np.arange(side), np.arange(side), indexing="ij")
    cover, margin = cover_of_the_scene(made), made.grid.margin_px
    # the cells that the scene and the file both hold, as indices of each
    last = min(made.grid.k_bottom, first_cell + cells)
    of_file = slice(made.grid.k_top - first_cell, last - first_cell)
    of_scene = slice(0, last - made.grid.k_top)
    for volume in range(made.preset.volumes):
        shift = left["shown"]["shift_px"][volume].astype(int)
        at_row, at_column = rows - fine(shift[..., 1]), columns + fine(shift[..., 0])
        inside = (at_row >= 0) & (at_row < side) & (at_column >= 0) & (at_column < side)
        beside = ~inside.reshape(A_SCANS, FINE, A_SCANS, FINE).all(axis=(1, 3))
        assert (
            int(beside.sum())
            == truth.displaced(of_scan["shift_px"][volume : volume + 1])[1]
            > 0
        )
        through = left["cells"]["cover"][
            :, np.clip(at_row, 0, side - 1), np.clip(at_column, 0, side - 1)
        ]
        # what the scan read: the fine grid of the scene, in the frame of the eye
        eye_shift = np.asarray(shot.record["volumes"][volume]["shift_px"])
        read = cover[
            :,
            margin + rows - fine(eye_shift[..., 1]),
            margin + columns + fine(eye_shift[..., 0]),
        ]
        assert np.array_equal(
            through[of_file][:, inside], read[of_scene][:, :, ::-1][:, inside]
        )
        still = left["cells"]["cover"][of_file][:, inside]
        assert (through[of_file][:, inside] != still).any()
    # turned twice, the arrays are those that were given
    for folder, of_eye in (("truth", arrays), ("cells", held), ("shown", of_scan)):
        twice = truth.flipped(left[folder])
        for array_name, array in of_eye.items():
            if array_name == "origin_mm":
                assert twice[array_name] == pytest.approx(array, abs=1e-15)
            else:
                assert np.array_equal(twice[array_name], array), array_name
    for wrong in (
        {"cover": held["cover"], "lumen": arrays["lumen"]},
        {"first_cell": held["first_cell"]},
    ):
        with pytest.raises(ValueError, match="those of no volume file"):
            truth.flipped(wrong)
    with pytest.raises(ValueError, match="describes no array 'speed'"):
        truth.flipped({**arrays, "speed": arrays["lumen"]})


# ----------------------------------------------------------------------------
# the crossings
# ----------------------------------------------------------------------------
def test_a_planted_crossing_is_measured_not_copied() -> None:
    arrays = the_truth()
    nodes, segments, meta, _ = the_eye()

    rows = truth.crossings(nodes, segments, meta, arrays)

    # five of the six listed places lie in the field, in the order of the description
    assert len(meta["crossings"]) == 6 and [row["crossing"] for row in rows] == [
        0,
        1,
        2,
        3,
        4,
    ]
    assert list(rows[0]) == [
        "crossing",
        "x_mm",
        "y_mm",
        "row",
        "column",
        "artery_on_top",
        "artery_piece",
        "vein_piece",
        "artery_depth_um",
        "vein_depth_um",
        "artery_calibre_um",
        "vein_calibre_um",
        "gap_um",
        "artery_above",
    ]
    tree = np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    for row, listed, (first, second, beside_um, planned) in zip(
        rows, meta["crossings"], DEPTH_CROSSINGS
    ):
        x, y, of_artery, of_vein = crossing_of(first, second)
        assert (row["x_mm"], row["y_mm"]) == (listed["x"], listed["y"])
        assert row["x_mm"] == x + beside_um / 1000.0 and row["artery_on_top"] is planned
        assert (row["row"], row["column"]) == (
            int((0.5 - row["y_mm"]) * 100),
            int((row["x_mm"] + 0.5) * 100),
        )
        if beside_um > truth.CROSSING_REACH_UM:
            continue
        # the two pieces are drawn vessels of the two kinds, and their axes hold the place
        artery, vein = segments.iloc[row["artery_piece"]], segments.iloc[row["vein_piece"]]
        assert (artery["kind"], vein["kind"]) == (ARTERY, VEIN)
        assert tree[row["artery_piece"]] and tree[row["vein_piece"]]
        for piece in (artery, vein):
            ends = nodes[["x", "y"]].to_numpy()[[int(piece["a"]), int(piece["b"])]]
            assert (ends.min(axis=0) <= (x + 1e-6, y + 1e-6)).all()
            assert (ends.max(axis=0) >= (x - 1e-6, y - 1e-6)).all()
        # the depths are those of the two lines at the crossing point, to a nanometre
        assert row["artery_depth_um"] == pytest.approx(of_artery, abs=2e-3)
        assert row["vein_depth_um"] == pytest.approx(of_vein, abs=2e-3)
        calibres = (DEPTH_VESSELS[first][2], DEPTH_VESSELS[second][2])
        assert (row["artery_calibre_um"], row["vein_calibre_um"]) == calibres
        gap = abs(of_artery - of_vein) - sum(calibres) / 2
        assert row["gap_um"] == pytest.approx(gap, abs=4e-3)
        assert row["artery_above"] == int(of_artery < of_vein)
        assert type(row["artery_above"]) is type(row["artery_piece"]) is int
    # the first as planned; the second with depths that contradict the listed order;
    # the third with lumens that lie through each other, found a second time from a
    # place 1.5 um beside it
    assert [row["artery_above"] for row in rows] == [1, 0, 1, 1, -1]
    assert [row["artery_on_top"] for row in rows] == [True, True, True, True, False]
    assert rows[0]["gap_um"] > 20 and rows[1]["gap_um"] > 15 and rows[2]["gap_um"] < -10
    for key in ("artery_piece", "vein_piece", "artery_depth_um", "gap_um"):
        assert rows[3][key] == rows[2][key]
    # which is on top is what the volume shows: above the crossing the lumen of the
    # shallower vessel, below it that of the deeper one
    for row in rows[:2]:
        column = arrays["kind"][:, row["row"], row["column"]]
        upper = int(min(row["artery_depth_um"], row["vein_depth_um"]) // 5) - truth.FIRST_CELL
        lower = int(max(row["artery_depth_um"], row["vein_depth_um"]) // 5) - truth.FIRST_CELL
        assert column[upper] == (ARTERY if row["artery_above"] else VEIN)
        assert column[lower] == (VEIN if row["artery_above"] else ARTERY)
    both = arrays["kinds"][:, rows[2]["row"], rows[2]["column"]]
    assert (both & 3 == 3).any()
    # as an eye is written as a left eye, the A-scan is counted from the other side
    as_left = truth.crossings(nodes, segments, meta, truth.flipped(arrays))
    for row, turned in zip(rows, as_left):
        assert turned == {**row, "column": A_SCANS - 1 - row["column"]}

    # which A-scan holds a place is decided as the tubes are drawn, in the frame of
    # the eye: a voxel has its superior face and its face of smaller x. So has the
    # field: a place on its superior border or on its border of smaller x lies in it
    # and a place on the two others does not; and the arrays of a left eye give the
    # same crossings, each in the A-scan counted from the other side
    def a_scans_of(x: float, y: float) -> list[tuple[int, int]]:
        at = {**meta, "crossings": [{"x": x, "y": y, "artery_on_top": True}]}
        found = [
            [
                (each["row"], each["column"])
                for each in truth.crossings(nodes, segments, at, of)
            ]
            for of in (arrays, truth.flipped(arrays))
        ]
        assert found[1] == [(i, A_SCANS - 1 - j) for i, j in found[0]]
        return found[0]

    assert a_scans_of(0.0, 0.1025) == [(39, 50)] and a_scans_of(0.1025, 0.0) == [(50, 60)]
    assert a_scans_of(-0.5, 0.1025) == [(39, 0)] and a_scans_of(0.1025, 0.5) == [(0, 60)]
    assert a_scans_of(0.5, 0.1025) == [] and a_scans_of(0.1025, -0.5) == []
    # nor does a place in the first A-scan beyond an edge
    for x, y in ((0.503, 0.1025), (0.1025, -0.503), (-0.503, 0.1025), (0.1025, 0.503)):
        assert a_scans_of(x, y) == [], (x, y)
    # a crossing on a node that two pieces of each vessel share: an end of a piece is
    # part of it, so four pairs cross there at one distance, and the earlier rows of
    # the table have it
    on_a_node = pd.DataFrame(
        {
            "x": [-0.01, 0.0, 0.01, 0.0, 0.0, 0.0],
            "y": [0.0, 0.0, 0.0, -0.01, 0.0, 0.01],
            "depth": [0.05, 0.05, 0.05, 0.09, 0.09, 0.09],
        }
    )
    four = pd.DataFrame(
        {
            "a": [0, 1, 3, 4],
            "b": [1, 2, 4, 5],
            "radius": 0.01,
            "kind": np.int8([ARTERY, ARTERY, VEIN, VEIN]),
            "bed": np.int8(1),
            "role": np.int8(interchange.TREE_ROLES[0]),
        }
    )
    at_the_node = {"crossings": [{"x": 0.0, "y": 0.0, "artery_on_top": True}]}
    (row,) = truth.crossings(on_a_node, four, at_the_node, arrays)
    assert (row["artery_piece"], row["vein_piece"], row["artery_above"]) == (0, 2, 1)
    assert (row["artery_depth_um"], row["vein_depth_um"], row["gap_um"]) == (50.0, 90.0, 20.0)
    turned_round = four.iloc[::-1].reset_index(drop=True)
    (row,) = truth.crossings(on_a_node, turned_round, at_the_node, arrays)
    assert (row["artery_piece"], row["vein_piece"]) == (2, 0)
    # the pieces are found by their roles: a capillary is no drawn vessel
    as_capillaries = segments.assign(kind=np.int8(CAPILLARY))
    assert all(
        row["artery_piece"] == -1
        for row in truth.crossings(nodes, as_capillaries, meta, arrays)
    )
    # and an artery or a vein of another role than those of the node table is none either
    of_a_bed = segments.assign(role=np.int8(max(interchange.TREE_ROLES) + 1))
    assert all(
        row["vein_piece"] == -1 for row in truth.crossings(nodes, of_a_bed, meta, arrays)
    )
    with pytest.raises(ValueError, match="lack the column 'role'"):
        truth.crossings(nodes, segments.drop(columns="role"), meta, arrays)


def test_a_crossing_without_pieces_is_counted() -> None:
    arrays = the_truth()
    nodes, segments, meta, _ = the_eye()
    measured = the_measures()

    rows = truth.crossings(nodes, segments, meta, arrays)

    # the place 3 um beside a crossing is beyond the reach of 2 um: no two pieces
    assert truth.CROSSING_REACH_UM == 2.0 and DEPTH_CROSSINGS[4][2] == 3.0
    last = rows[4]
    assert (last["artery_piece"], last["vein_piece"], last["artery_above"]) == (-1, -1, -1)
    for key in (
        "artery_depth_um",
        "vein_depth_um",
        "artery_calibre_um",
        "vein_calibre_um",
        "gap_um",
    ):
        assert math.isnan(last[key]), key
    assert last["artery_on_top"] is False and (last["row"], last["column"]) == (54, 77)
    assert {key: measured[key] for key in measured if key.startswith("crossings")} == {
        "crossings": 5,
        "crossings_artery_above": 3,
        "crossings_order_not_as_planned": 1,
        "crossings_lumens_overlap": 2,
        "crossings_without_pieces": 1,
        "crossings_at_one_depth": 0,
    }
    # every listed crossing is one of four: the artery above, the vein above, no two
    # pieces, or two at one depth
    vein_above = sum(row["artery_above"] == 0 for row in rows)
    assert vein_above == 1 and measured["crossings"] == (
        measured["crossings_artery_above"]
        + vein_above
        + measured["crossings_without_pieces"]
        + measured["crossings_at_one_depth"]
    )
    # a network that lists none has none, and one without its list is refused
    assert truth.crossings(nodes, segments, {**meta, "crossings": []}, arrays) == []
    for described in (
        {},
        {"crossings": [{"x": 0.0, "y": 0.0}]},
        {"crossings": [{"x": 0.0, "y": 0.0, "artery_on_top": 1}]},
    ):
        with pytest.raises(ValueError, match="crossings"):
            truth.crossings(nodes, segments, described, arrays)
    # and so is a place that is no finite number, by its entry: a description is read
    # from a file, which can hold both
    for wrong in (math.nan, math.inf, -math.inf):
        for place in ({"x": wrong, "y": 0.0}, {"x": 0.0, "y": wrong}):
            listed = [meta["crossings"][0], {**place, "artery_on_top": True}]
            with pytest.raises(
                ValueError, match="Entry 1 of 'crossings' .* no finite number"
            ):
                truth.crossings(nodes, segments, {**meta, "crossings": listed}, arrays)
    # two axes at one depth: neither is on top, and the lumens lie through each other
    level = network(
        [
            vessel((0.0, 0.0), 0.0, 20.0, 60.0, kind=ARTERY),
            vessel((0.0, 0.0), 90.0, 30.0, 60.0, kind=VEIN),
        ]
    )
    described = {**level[2], "crossings": [{"x": 0.0, "y": 0.0, "artery_on_top": True}]}
    grid = flat_layer_grid(described["field"])
    of_level = truth.volume(level[0], level[1], described, grid, CENTRE, FIELD_MM, A_SCANS)
    (row,) = truth.crossings(level[0], level[1], described, of_level)
    assert (row["artery_depth_um"], row["vein_depth_um"], row["artery_above"]) == (
        60.0,
        60.0,
        -1,
    )
    assert row["gap_um"] == -25.0 and row["artery_piece"] >= 0
    counted = truth.measures(level[0], level[1], described, grid, of_level, CENTRE, FIELD_MM)
    assert (counted["crossings"], counted["crossings_order_not_as_planned"]) == (1, 0)
    assert (counted["crossings_lumens_overlap"], counted["crossings_without_pieces"]) == (
        1,
        0,
    )
    assert (
        counted["crossings_artery_above"] == 0 and counted["lumen_units_artery_and_vein"] > 0
    )
    # it is counted: the one listed crossing has neither vessel above
    assert counted["crossings_at_one_depth"] == 1


def drawn_pieces(
    places: list[tuple[float, float, float]], joined: list[tuple[int, int, int, float]]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nodes at places (x, y in mm, depth in um) and drawn pieces between them, each as
    its two nodes, its kind and its lumen radius in um."""
    nodes = pd.DataFrame(
        {
            "x": [x for x, _, _ in places],
            "y": [y for _, y, _ in places],
            "depth": [depth / 1000.0 for _, _, depth in places],
        }
    )
    segments = pd.DataFrame(
        {
            "a": [a for a, _, _, _ in joined],
            "b": [b for _, b, _, _ in joined],
            "radius": [radius / 1000.0 for _, _, _, radius in joined],
            "kind": np.int8([kind for _, _, kind, _ in joined]),
            "bed": np.int8(1),
            "role": np.int8(interchange.TREE_ROLES[0]),
        }
    )
    return nodes, segments


def test_a_crossing_on_a_node_is_found_whichever_way_its_quotient_rounds() -> None:
    """An end of a piece is part of it, so a crossing on a node of a vessel is one of
    both pieces that end there. Computed, the point lies at 1 of the piece that ends
    on the node and at 0 of the one that begins there, to a last digit either way: at
    this node the first quotient rounds above 1 and the second below 0. The crossing
    is found all the same, with the depths of the node, and of the pairs at the node
    the one with the smaller rows is taken, whichever lies nearer by a last digit."""
    arrays = the_truth()
    # an artery with a node where a vein passes, and the place as a description lists
    # it, rounded to a nanometre
    node = (-0.15828907797418512, -0.28848423481514196)
    places = [
        (-0.150856953864229, -0.29671829090681257, 48.0),
        (*node, 52.0),
        (-0.16533820700977347, -0.2806744992647488, 55.0),
        (-0.15376590043259558, -0.2902267935498636, 90.0),
        (-0.16349135095547904, -0.2864800538736231, 90.0),
    ]
    joined = [(0, 1, ARTERY, 10.0), (1, 2, ARTERY, 8.0), (3, 4, VEIN, 12.0)]
    nodes, segments = drawn_pieces(places, joined)
    listed = {"crossings": [{"x": -0.158289, "y": -0.288484, "artery_on_top": False}]}

    (row,) = truth.crossings(nodes, segments, listed, arrays)

    assert (row["artery_piece"], row["vein_piece"], row["artery_above"]) == (0, 2, 1)
    assert row["artery_depth_um"] == pytest.approx(52.0, abs=1e-9)
    assert row["vein_depth_um"] == 90.0 and row["artery_calibre_um"] == 20.0
    assert row["gap_um"] == pytest.approx(38.0 - 22.0, abs=1e-9)
    # the same pieces in the other order of the table: the smaller rows again
    turned_round = segments.iloc[::-1].reset_index(drop=True)
    (row,) = truth.crossings(nodes, turned_round, listed, arrays)
    assert (row["artery_piece"], row["vein_piece"]) == (1, 0)
    assert row["artery_calibre_um"] == 16.0 and row["artery_above"] == 1

    # a node that two pieces of either vessel share, none along an axis of the frame,
    # and the place listed a few tenths of a nanometre beside it: four pairs cross on
    # the node, their points differ in their last digits, and the earlier rows have it
    shared = (0.0123456789, -0.0456789123)
    places = [
        (0.001156, -0.047251, 48.0),
        (*shared, 50.0),
        (0.020179, -0.044578, 51.0),
        (0.013528, -0.055307, 93.0),
        (*shared, 90.0),
        (0.011518, -0.038939, 88.5),
    ]
    joined = [
        (0, 1, ARTERY, 10.0),
        (1, 2, ARTERY, 8.0),
        (3, 4, VEIN, 12.0),
        (4, 5, VEIN, 11.0),
    ]
    nodes, segments = drawn_pieces(places, joined)
    for beside in ((0.0, 0.0), (1e-7, -2e-7), (-3e-7, 1e-7)):
        at = {"x": shared[0] + beside[0], "y": shared[1] + beside[1], "artery_on_top": True}
        (row,) = truth.crossings(nodes, segments, {"crossings": [at]}, arrays)
        assert (row["artery_piece"], row["vein_piece"]) == (0, 2), beside
        assert row["artery_depth_um"] == pytest.approx(50.0, abs=1e-3)
        assert row["vein_depth_um"] == pytest.approx(90.0, abs=1e-3)
        assert (row["artery_calibre_um"], row["vein_calibre_um"]) == (20.0, 24.0)
        turned_round = segments.iloc[::-1].reset_index(drop=True)
        (row,) = truth.crossings(nodes, turned_round, {"crossings": [at]}, arrays)
        assert (row["artery_piece"], row["vein_piece"]) == (2, 0), beside
    # a piece that ends a millionth of its length short of the place does not reach it:
    # an end counts to a billionth of a piece, not further
    short = [
        (-0.01, 0.0, 50.0),
        (-1e-8, 0.0, 50.0),
        (0.0, -0.01, 90.0),
        (0.0, 0.01, 90.0),
    ]
    nodes, segments = drawn_pieces(short, [(0, 1, ARTERY, 10.0), (2, 3, VEIN, 10.0)])
    at_the_vein = {"crossings": [{"x": 0.0, "y": 0.0, "artery_on_top": True}]}
    (row,) = truth.crossings(nodes, segments, at_the_vein, arrays)
    assert (row["artery_piece"], row["vein_piece"], row["artery_above"]) == (-1, -1, -1)


def test_a_place_beside_a_face_in_a_field_that_is_not_round() -> None:
    """Which A-scan holds a listed place is computed in mm from the grid numbers of
    the arrays, for a left eye from those numbers turned back. In a field whose centre
    and side are no round numbers that turn is not exact: away from the faces of the
    A-scans the arrays of a left eye still give the A-scan of the eye counted from the
    other side, at every place; within a last digit of a face either form may give
    either neighbour, and never another A-scan."""
    nodes, segments, meta, grid = the_eye()
    centre, side, scans = (0.0457, -0.0213), 0.95, 95
    of_eye = truth.volume(nodes, segments, meta, grid, centre, side, scans)
    of_left = truth.flipped(of_eye)
    origin, step = of_eye["origin_mm"], of_eye["step_mm"]
    # turned twice, the place of the first column is another number by a last digit
    assert truth.flipped(of_left)["origin_mm"][2] != origin[2]

    def a_scans_at(places: list[tuple[float, float]], arrays: Any) -> list[tuple[int, int]]:
        listed = [{"x": x, "y": y, "artery_on_top": True} for x, y in places]
        rows = truth.crossings(nodes, segments, {"crossings": listed}, arrays)
        assert len(rows) == len(places)
        return [(row["row"], row["column"]) for row in rows]

    # off the faces: a third and three quarters of the way through an A-scan
    inside = [
        (
            float(origin[2] + (j - 0.5 + part) * step[2]),
            float(origin[1] + (i - 0.5 + part) * step[1]),
        )
        for i in range(0, scans, 7)
        for j in range(0, scans, 3)
        for part in (1.0 / 3.0, 0.75)
    ]
    expected = [(i, j) for i in range(0, scans, 7) for j in range(0, scans, 3) for _ in "ab"]
    assert a_scans_at(inside, of_eye) == expected
    assert a_scans_at(inside, of_left) == [(i, scans - 1 - j) for i, j in expected]
    # on the faces between two columns, as the numbers of each form give them, and a
    # last digit to either side
    turned, back = float(of_left["origin_mm"][2]), float(of_left["step_mm"][2])
    faces = []
    for j in range(1, scans):
        for face in (
            float(origin[2] - step[2] / 2.0 + j * step[2]),
            turned - back / 2.0 + (scans - j) * back,
        ):
            for nudged in (face, math.nextafter(face, -1.0), math.nextafter(face, 1.0)):
                faces.append((j, nudged))
    on_a_face = [(x, float(origin[1])) for _, x in faces]
    in_eye, in_left = a_scans_at(on_a_face, of_eye), a_scans_at(on_a_face, of_left)
    parted = 0
    for (j, x), (_, column), (_, from_the_other_side) in zip(faces, in_eye, in_left):
        assert column in (j - 1, j), (j, x)
        assert scans - 1 - from_the_other_side in (j - 1, j), (j, x)
        parted += column != scans - 1 - from_the_other_side
    # the two forms part at some of these places, as the function says they may
    assert 0 < parted < len(faces)


def without(arrays: Mapping[str, np.ndarray], name: str) -> dict[str, np.ndarray]:
    """The arrays of a file but for one."""
    return {key: array for key, array in arrays.items() if key != name}


def test_arrays_that_are_not_those_of_a_volume_file_are_refused_by_name() -> None:
    """The three functions that take the arrays of a volume file from whoever read one
    refuse what is no such set of arrays with a sentence that names the array: what is
    no mapping, a missing array, an array of another type or of other axes, volume
    arrays of two shapes, and a ``shift_px`` of another shape than the A-scans of
    ``shown``. Nothing of it is left to the words of numpy or of a dict."""
    arrays = the_truth()
    nodes, segments, meta, grid = the_eye()
    held = the_cells("plex_3mm")
    made, shot = the_scene("plex_3mm"), a_shot("plex_3mm", True)
    of_scan = truth.shown(made, shot, *axis_of(arrays))
    half = {
        name: array[:, :, :50] if array.ndim == 3 else array for name, array in arrays.items()
    }

    def measured(given: Any) -> Any:
        return truth.measures(nodes, segments, meta, grid, given, CENTRE, FIELD_MM)

    def crossed(given: Any) -> Any:
        return truth.crossings(nodes, segments, meta, given)

    not_of_a_truth_file = [
        (None, "are a mapping from their names to the arrays.*NoneType"),
        ([arrays["lumen"]], "are a mapping from their names to the arrays.*type list"),
        (without(arrays, "step_mm"), "not those of a truth file: 'step_mm' is missing"),
        (without(arrays, "lumen"), "'lumen' is missing|those of no volume file"),
        (
            {**arrays, "lumen": arrays["lumen"].astype(np.float32)},
            "'lumen' is not an array of the type uint16",
        ),
        (
            {**arrays, "origin_mm": arrays["origin_mm"].tolist()},
            "'origin_mm' is not an array of the type float64",
        ),
        (
            {**arrays, "lumen": arrays["lumen"][0]},
            r"'lumen' has 2 axes \(the shape \(100, 100\)\), not the 3 of depth, row, column",
        ),
        (
            {**arrays, "origin_mm": arrays["origin_mm"][:2]},
            r"'origin_mm' has the shape \(2,\), not \(3,\)",
        ),
    ]
    for wrong, said in not_of_a_truth_file:
        for door in (measured, crossed, truth.flipped):
            with pytest.raises(ValueError, match=said):
                door(wrong)
    of_all_arrays = [
        (without(arrays, "calibre_um"), "'calibre_um' is missing"),
        (without(arrays, "first_cell"), "'first_cell' is missing"),
        (
            {**arrays, "first_cell": [truth.FIRST_CELL]},
            "'first_cell' is not an array of the type int64",
        ),
        (
            {**arrays, "kinds": arrays["kinds"][:, :50]},
            r"'kinds' has the shape \(64, 50, 100\), and the arrays over \(depth, row, "
            r"column\) before it the shape \(64, 100, 100\)",
        ),
        (half, "'lumen' has 100 rows and 50 columns"),
        ({**arrays, "speed": arrays["lumen"]}, "describes no array 'speed'"),
    ]
    for wrong, said in of_all_arrays:
        for door in (measured, truth.flipped):
            with pytest.raises(ValueError, match=said):
                door(wrong)
    # the crossings read the grid numbers alone, and take them alone
    of_the_grid = {name: arrays[name] for name in ("lumen", "origin_mm", "step_mm")}
    assert crossed(of_the_grid) == crossed(arrays)

    not_of_a_scan = [
        (without(of_scan, "first_cell"), "not those of a file of a scan: 'first_cell' is"),
        (without(of_scan, "shift_px"), "'shift_px' is missing"),
        (
            {**of_scan, "shown": of_scan["shown"] > 0},
            "'shown' is not an array of the type uint8",
        ),
        ({**of_scan, "shift_px": of_scan["shift_px"][0]}, "'shift_px' has 3 axes"),
        (
            {**of_scan, "shift_px": of_scan["shift_px"][:, :50]},
            r"'shift_px' has the shape \(1, 50, 100, 2\), not \(volumes, 100, 100, 2\)",
        ),
        (
            {**of_scan, "shift_px": of_scan["shift_px"][..., :1]},
            r"'shift_px' has the shape \(1, 100, 100, 1\), not \(volumes, 100, 100, 2\)",
        ),
        (
            {**of_scan, "shift_px": of_scan["shift_px"].astype(np.int64)},
            "'shift_px' is not an array of the type int8",
        ),
    ]
    not_of_cells = [
        (without(held, "first_cell"), "not those of a cells file: 'first_cell' is missing"),
        ({**held, "cover": held["cover"][0]}, "'cover' has 2 axes"),
        (
            {**held, "slab_first_deep": held["cover"]},
            "'slab_first_deep' is not an array of the type int16",
        ),
        (
            {**held, "slab_end_deep": held["slab_end_deep"][:50]},
            r"'slab_end_deep' has the shape \(50, 100\), and the arrays over \(row, "
            r"column\) before it the shape \(100, 100\)",
        ),
        ({**held, "slab": held["slab_end_deep"]}, "describes no array 'slab'"),
    ]
    for wrong, said in (*not_of_a_scan, *not_of_cells):
        with pytest.raises(ValueError, match=said):
            truth.flipped(wrong)
    # what is given is not changed, and the arrays of a file are taken as they are
    assert not arrays["lumen"].flags.writeable and len(truth.flipped(of_scan)) == 3
    assert list(truth.flipped(held)) == list(held)


def test_a_legacy_network_is_refused_before_an_array_is_made(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    nodes, segments, meta = little_eye()
    old = {
        key: value
        for key, value in meta.items()
        if key not in ("format_version", "avascular_zone")
    }
    legacy = legacy_network(
        nodes, segments.drop(columns=["role", "strand", "tree_segment"]), old
    )
    made = build_scene(*legacy, preset("plex_3mm", **PATTERN))
    shot = acquire(made, 5, Acquisition(motion=0.0))
    assert made.legacy and legacy[2]["legacy"] is True

    def not_asked(*args: Any, **kwargs: Any) -> None:
        raise AssertionError("an array was asked of the scene")

    monkeypatch.setattr(Scene, "cell", not_asked)
    monkeypatch.setattr(np, "zeros", not_asked)
    for refused in (
        lambda: truth.cells(made, -4, 64),
        lambda: truth.against_cells(made, the_truth()["lumen"], -4),
        lambda: truth.shown(made, shot, -4, 64),
        lambda: truth.shown_beyond(made, shot, -4, 64),
    ):
        with pytest.raises(ValueError, match="before the exchange format"):
            refused()
    monkeypatch.undo()
    # what is no scene is refused as well
    with pytest.raises(ValueError, match="those of a Scene"):
        truth.cells(None, -4, 64)  # type: ignore[arg-type]
    # and such a network has no layer file of eleven surfaces for a truth
    with pytest.raises(ValueError, match="layer grid is a dict of arrays"):
        truth.volume(nodes, segments, legacy[2], legacy[3], CENTRE, FIELD_MM, A_SCANS)


# ----------------------------------------------------------------------------
# what the truth of a scene costs
# ----------------------------------------------------------------------------
# Makes, in a process of its own, a dense network of 3 mm as a network of the exchange
# format, its scene for a preset, and of the scene what a data set makes before its
# first scan, in that order: the count of the vessels that lie through each other on the
# graph, the truth, its check, its measures and the counts against the cells, and with
# the truth dropped the cells. Prints the pieces of the network, the voxels with lumen,
# and the seconds that the processor worked for the scene, for the count on the graph,
# for the truth, for its measures and for the rest, then the same by the clock, and the
# peak of the process in MB (nan where the system does not keep it).
COST_SCRIPT = """
import sys, time
import numpy as np
sys.path.insert(0, sys.argv[2])
import octa_helpers
from vivarium_eye_vessels.octa import truth
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid

device = PRESETS[sys.argv[1]]
nodes, segments, meta = octa_helpers.dense_network(device, 0.086)
depth = nodes["depth"].to_numpy()[segments["a"].to_numpy()]
capillary = (segments["kind"] == octa_helpers.CAPILLARY).to_numpy()
for bed, of_bed in enumerate((0.02, 0.05, 0.11, 0.16)):
    segments.loc[capillary & (depth == of_bed), "bed"] = bed
octa_helpers.capillaries_by_their_beds(segments)
nodes, segments, meta, grid = octa_helpers.as_format((nodes, segments, meta))
worked, clock = [time.process_time()], [time.perf_counter()]

def done():
    worked.append(time.process_time())
    clock.append(time.perf_counter())

made = build_scene(nodes, segments, meta, from_layer_grid(grid), device)
done()
at = made.grid
through = truth.through_each_other(nodes, segments, meta, at.centre_mm, at.field_mm)
done()
arrays = truth.volume(nodes, segments, meta, grid, at.centre_mm, at.field_mm, at.a_scans)
truth.check(arrays, segments)
done()
measured = truth.measures(nodes, segments, meta, grid, arrays, at.centre_mm, at.field_mm)
done()
first_cell, cells = int(arrays["first_cell"][0]), arrays["lumen"].shape[0]
parted = truth.against_cells(made, arrays["lumen"], first_cell)
sha = truth.digest(truth.flipped(arrays))
del arrays
cover = truth.cells(made, first_cell, cells)
done()
peak = float("nan")
try:
    with open("/proc/self/status") as status:
        marks = [line.split()[1] for line in status if line.startswith("VmHWM:")]
    peak = float(marks[0]) / 1024.0
except (OSError, IndexError):
    pass
pairs = through["pairs_through_each_other"]
print(len(segments), measured["voxels_lumen"], pairs, *np.diff(worked), *np.diff(clock), peak)
"""


def test_the_truth_of_a_3mm_scene_in_a_process_of_its_own(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A scene of 3 mm on 300 A-scans, of a network of 135,000 pieces, with the count
    of its vessels that lie through each other, its truth, its measures and its cells
    stays under 1.0 GB, the whole process, and the work of the processor for all of it
    under 60 s. The measures draw every kind and every bed by itself: eight drawings
    here. The capillaries of the network are lines that cross without a node, so every
    crossing of two lines of one depth is a pair of pieces through each other. The
    seconds are printed, as the time that the processor worked for the process and, in
    brackets, by the clock."""
    ran = subprocess.run(
        [sys.executable, "-c", COST_SCRIPT, "plex_3mm", str(Path(__file__).parent)],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    )

    pieces, voxels, pairs, *seconds, peak_mb = (
        float(number) for number in ran.stdout.split()
    )
    work, by_clock = seconds[:5], seconds[5:]

    with capsys.disabled():
        print(
            f"\nplex_3mm, {pieces:,.0f} pieces, {voxels:,.0f} voxels with lumen: scene "
            f"built in {work[0]:.1f} s ({by_clock[0]:.1f} s by the clock), the vessels "
            f"through each other counted in {work[1]:.1f} s ({by_clock[1]:.1f} s; "
            f"{pairs:,.0f} pairs), the truth drawn and checked in {work[2]:.1f} s "
            f"({by_clock[2]:.1f} s), its measures in {work[3]:.1f} s ({by_clock[3]:.1f} "
            f"s), the counts against the cells, the digest and the cells in "
            f"{work[4]:.1f} s ({by_clock[4]:.1f} s), peak of the process {peak_mb:.0f} MB"
        )
    assert pieces > 130_000 and voxels > 300_000 and len(by_clock) == 5
    assert pairs > 4_000
    assert sum(work) < 60.0
    if sum(by_clock) > 60.0:
        warnings.warn(
            f"The truth of a 3 mm scene took {sum(by_clock):.0f} s by the clock, of which "
            f"the processor worked {sum(work):.0f} s for it: more than 60 s.",
            stacklevel=1,
        )
    if math.isnan(peak_mb):
        pytest.skip("This system does not keep the peak of the memory of a process.")
    assert peak_mb < 1024.0
