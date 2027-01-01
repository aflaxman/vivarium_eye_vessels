"""The labels of the OCTA instrument: what is refused, the labels that are geometry, how
much of them a scan can show, the policies of the public label sets, and how every label
follows the scan through displaced B-scans, strips, dark lines, blinks and shadows.

A label is drawn from the network and never detected in the picture. So what a label
has to be is worked out here a second time from the tables of the network, with code of
the tests' own: the lumen of a slab from the cells of the scene, a calibre and a stroke
from the distance of every pixel to every piece, the inside of an outline by counting
crossings, the reach of a slab from the depth and the radius of a piece. Where a label
is a line, it is held by what a line is: thinned to one pixel, in one part, on the axes
of its pieces and as long as the measures count it. What a scan can show is held
against the pictures themselves: the picture of a scan without speckle, read at half
the height of its ridges, the mean of the pictures of sixteen scans with speckle, and,
on a cached network, the pixels that stand above the noise in half of twenty scans.

A policy is a record of words and numbers, and the code that draws reads nothing else
of it. Whoever sets the numbers of a rule will give the policies other start values, so
that seam is held three ways: two records that differ in one field give labels that
differ as the field says, the table under other names and with other numbers is drawn
by the same code, and no function of the module holds the name of a policy. Which
pieces a policy chose is read from its label of strokes one pixel wide on a picture of
2.5 um to the pixel, where every piece of 10 um has pixels that no other piece reaches.

The networks are those of ``octa_helpers``: straight level vessels, the little eye with
two capillary beds, the synthetic network of the first check with a strand for every
capillary, and a tree that forks, on which a whole drawn vessel has to be found as a
chain between forks. They test that the code draws what a record says. They cannot test
a number of a policy: none of them is an eye.

Many shots of these tests are of the scan with speckle and nothing else (``CORE``) or
of the scan that shows the noise-free signal (``QUIET``), in which the level that hides
a vessel is the black of the display. A scan with static noise or tails asks four
things of the composition of a picture, the level of the static noise at a place, the
weight of a tail, what lies above a slab by which its removal goes and what the
reflectance leaves of the flow: what the labels ask, and what they make of the answers,
is held here against a stand-in in the place of the composition, whose answers are
planted. That the answers of the composition itself are those of the pictures is held
where the parts of the instrument are held against each other
(``tests/test_octa_package.py``), and here for the forms of a preset that act on what a
slab shows of its flow, on its noise and on its display: what the labels expect is what
sixteen scans show in the mean, and what a form lays beside the vessels is marked as
none.

A label lies where the picture has what it marks, also where the eye moved. That is
held with motion of the tests' own, a plan whose arrays are what its events say, put in
the place of the plan that is drawn: every label is laid over the noise-free picture at
shifts of up to six pixels, in the parts of the picture that were displaced and in the
others, and has to fit best within a fifth of a pixel of where it lies; a label that is
a function of the place is the label of the scan without motion read through the shifts
of the record, fine pixel by fine pixel; and what the displaced A-scans read is the
whole fine grid laid under the beam and read there. With the motion that is drawn, the
lines of a picture that differ from the scan without motion are those that the labels
of the record mark. A reflectance of the tests' own, in the place of the one that is
drawn, puts a shadow where a test wants it.

Nothing is downloaded. Two tests read a cached network and are skipped without it, one
runs a process of its own to time the labels, and the one file that is read besides is
the source of the module.
"""

import ast
import dataclasses
import hashlib
import inspect
import math
import os
import subprocess
import sys
import types
import warnings
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from octa_helpers import (
    ARTERY,
    CAPILLARY,
    CORE,
    FLAT,
    FLAT_DEPTHS_UM,
    PATTERN,
    PIECES_PER_TREE_SEGMENT,
    ROLE_TABLES,
    TREE_VESSELS,
    VEIN,
    Tables,
    arrays_of,
    cached,
    digest,
    digests,
    event,
    eye_in_depth,
    fingerprint,
    forked_tree,
    gate_network,
    little_eye,
    network,
    plan_of,
    planted,
    roles,
    scan_with,
    strip,
    vessel,
    walk_of_the_seams,
    with_drift,
    with_every_form,
    with_roles,
    with_seams,
    with_tissue_between,
)
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE
from scipy import ndimage
from scipy.spatial import cKDTree

from vivarium_eye_vessels.octa import acquire as acquisition
from vivarium_eye_vessels.octa import compose
from vivarium_eye_vessels.octa import labels as lb
from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.acquire import (
    FAST_AXES,
    Shot,
    acquire,
    beam_sigmas_px,
    cell_under_beam,
    grey_levels,
    looks_seen,
    mostly_displaced,
    processed,
)
from vivarium_eye_vessels.octa.labels import (
    CALIBRATIONS,
    LABELS,
    POLICIES,
    POLICY_EVIDENCE,
    Policy,
    labels,
)
from vivarium_eye_vessels.octa.presets import (
    Preset,
    Sharpness,
    SlabRule,
    plateau_gain,
    preset,
)
from vivarium_eye_vessels.octa.randomise import QUIET, Acquisition
from vivarium_eye_vessels.octa.scene import Scene, build_scene, legacy_network
from vivarium_eye_vessels.octa.surfaces import SURFACES, Surfaces, flat, from_layer_grid
from vivarium_eye_vessels.retina import interchange
from vivarium_eye_vessels.vnv import octa_measures as om

FINE_PER_A_SCAN = 4
A_SCANS_BEYOND = 8
# Height of a depth cell, um.
CELL_UM = 5.0
# The numbers of a policy, each of which has its evidence.
NUMBERS_OF_A_POLICY = ("lumen_um", "level", "ring_um", "stroke", "expected_level", "grey")
# The labels that say where a scan left its marks, each with the entry of the record of
# a shot that it is the map of: three masks for every slab of which the shot has a
# picture, and six maps of the whole scan.
OF_THE_RECORD = {
    "replica_<slab>": "replica",
    "replica_left_<slab>": "replica_left",
    "removed_flow_<slab>": "removed_flow",
    "bright_lines": "rise",
    "dark_lines": "line_gain",
    "blink": "blink",
    "displacement_um": "displacement_um",
    "doubling_um": "doubling_um",
    "reflectance_log10": "reflectance_log10",
}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway; this file run
    alone is no other."""
    with np.errstate(all="raise"):
        yield


# ----------------------------------------------------------------------------
# presets, networks and readings of the tests
# ----------------------------------------------------------------------------
def small(name: str = "angiovue_3mm", **changes: Any) -> Preset:
    """A preset with the small pattern."""
    return preset(name, **{**PATTERN, **changes})


def with_settings(shot: Shot, **settings: Any) -> Shot:
    """A shot whose record says that it was made with other settings: the pictures and
    the rest of the record are those of the shot. That is how a shot is shown to be
    refused, and how the labels are asked what they make of a setting by itself."""
    acquisition = {**shot.record["acquisition"], **settings}
    return dataclasses.replace(shot, record={**shot.record, "acquisition": acquisition})


def straight(start: Sequence[float], end: Sequence[float]) -> np.ndarray:
    """The points of a straight course from a place to a place (mm), 10 um apart or a
    little less."""
    begin, finish = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    steps = max(1, math.ceil(float(np.hypot(*(finish - begin))) / 0.010 - 1e-9))
    return begin + (finish - begin) * np.linspace(0.0, 1.0, steps + 1)[:, None]


def course(
    points: np.ndarray,
    lumen_um: float | np.ndarray,
    depth_um: float | np.ndarray = 40.0,
    kind: int = CAPILLARY,
    speed: float = math.nan,
    bed: int = 1,
) -> dict[str, Any]:
    """One vessel along given points (mm): its lumen, one number or one for every
    piece, the depth of its axis, one number or one for every point, its kind, its
    speed and its bed."""
    return {
        "points": np.asarray(points, dtype=float),
        "lumen_um": lumen_um,
        "depth_um": depth_um,
        "kind": kind,
        "speed": speed,
        "bed": bed,
    }


def courses(
    vessels: Sequence[dict[str, Any]],
    side: float = 1.0,
    fovea: tuple[float, float] = (0.0, 0.0),
    outline: Any = None,
) -> Tables:
    """Vessels along given courses as the tables and the description that the
    instrument reads: every vessel with nodes of its own, a capillary as a capillary
    of a bed and one strand, an artery or a vein as a drawn vessel. Each may end where
    it ends: nothing is cut at the edge of field and margin."""
    drawn_role, capillary_role = roles()
    places, pieces, count = [], [], 0
    for number, each in enumerate(vessels):
        points = each["points"]
        capillary = each["kind"] == CAPILLARY
        depth = np.broadcast_to(np.asarray(each["depth_um"], dtype=float), (len(points),))
        places.append(np.column_stack([points, depth / 1000.0]))
        lumen = np.broadcast_to(np.asarray(each["lumen_um"], dtype=float), (len(points) - 1,))
        pieces.append(
            pd.DataFrame(
                {
                    "a": count + np.arange(len(points) - 1),
                    "b": count + np.arange(1, len(points)),
                    "radius": lumen / 2000.0,
                    "kind": np.int8(each["kind"]),
                    "bed": np.int8(each["bed"]),
                    "role": np.int8(capillary_role if capillary else drawn_role),
                    "speed": each["speed"],
                    "strand": np.int64(number if capillary else -1),
                    "tree_segment": np.int64(-1 if capillary else number),
                }
            )
        )
        count += len(points)
    nodes = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
    meta = {
        "format_version": 1,
        "seed": 5,
        "field": {"centre": [0.0, 0.0], "side": side, "margin": 0.4},
        "anat": {"fovea": list(fovea)},
        "roles": list(interchange.ROLES),
        "avascular_zone": {"outline_mm": outline},
        "flow": {"cell_free_layer_um": 0.9},
    }
    return nodes, pd.concat(pieces, ignore_index=True), meta


def on_picture(places_mm: np.ndarray, device: Preset) -> np.ndarray:
    """Places (x, y in mm) of a field about the origin as (column, row) on the grid of
    the exported picture of a preset, in pixels and fractions of one: column 0 has the
    smallest x and row 0 the greatest y."""
    places = np.asarray(places_mm, dtype=float)
    per_mm = device.export_pixels / device.field_mm
    column = (places[..., 0] + device.field_mm / 2) * per_mm
    row = (device.field_mm / 2 - places[..., 1]) * per_mm
    return np.stack([column, row], axis=-1)


def ends_on_picture(tables: Tables, device: Preset) -> tuple[np.ndarray, np.ndarray]:
    """The two ends of every piece of a network on the grid of the exported picture."""
    nodes, segments, _ = tables
    place = nodes[["x", "y"]].to_numpy()
    return (
        on_picture(place[segments["a"].to_numpy()], device),
        on_picture(place[segments["b"].to_numpy()], device),
    )


def pixel_centres(shape: tuple[int, int]) -> np.ndarray:
    """The centre of every pixel of a grid as (column, row), in an array (rows, columns,
    2)."""
    rows, columns = np.indices(shape)
    return np.stack([columns + 0.5, rows + 0.5], axis=-1)


def centres_of(mask: np.ndarray) -> np.ndarray:
    """The centres of the pixels of a mask as (column, row), row by row."""
    return np.argwhere(mask)[:, ::-1] + 0.5


def away_from_pieces(
    start: np.ndarray, end: np.ndarray, places: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """For places of a grid (..., 2), as (column, row), the distance of each to every
    piece, in pixels, as an array (..., pieces), and how far along the piece its nearest
    point lies, from 0 at the start to 1 at the end: worked out for each pair by
    itself."""
    centre = np.asarray(places, dtype=float)[..., None, :]
    along = end - start
    squared = np.maximum((along * along).sum(axis=1), 1e-30)
    share = np.clip(((centre - start) * along).sum(axis=-1) / squared, 0.0, 1.0)
    nearest = start + share[..., None] * along
    return np.sqrt(((centre - nearest) ** 2).sum(axis=-1)), share


# A pixel that holds a point of an axis has its centre within half a diagonal of it.
HALF_DIAGONAL_PX = math.sqrt(0.5)
# An axis that passes within a quarter of a pixel of the centre of a pixel runs through
# it for 0.87 pixels or ends in it, so one of its points, which lie a quarter of a pixel
# apart or less (``raster.LINE_STEP_PX``) with both ends among them, falls into it.
SURELY_THROUGH_PX = 0.25


def lines_follow_the_pieces(
    lines: np.ndarray,
    start: np.ndarray,
    end: np.ndarray,
    values: np.ndarray,
    rank: np.ndarray | None = None,
) -> None:
    """Hold a line label to the pieces that it is drawn from, given by their ends on the
    grid of the label, by the value that the line of each has and by the rank that
    decides between two pieces in one pixel (their values, if no rank is given).

    Every pixel of a line holds a point of the axis of a piece and has the value of such
    a piece, which does not rank below any piece that surely passes through the pixel;
    and every piece that lies in the picture has a pixel of a line within two pixels of
    its middle, which is what thinning to one pixel can move a line by."""
    on_line = lines > 0
    assert on_line.any()
    rank = values if rank is None else rank
    away, _ = away_from_pieces(start, end, centres_of(on_line))
    with_the_value = np.isclose(lines[on_line][:, None], values[None, :], atol=1e-4)
    passing = with_the_value & (away <= HALF_DIAGONAL_PX + 1e-9)
    assert passing.any(axis=1).all()
    highest = np.where(passing, rank[None, :], -np.inf).max(axis=1)
    surely = np.where(away <= SURELY_THROUGH_PX, rank[None, :], -np.inf).max(axis=1)
    assert (highest >= surely - 1e-4).all()

    middle = (start + end) / 2.0
    rows, columns = lines.shape
    inside = (middle > 3.0).all(axis=1) & (middle[:, 0] < columns - 3.0)
    inside &= middle[:, 1] < rows - 3.0
    assert inside.sum() > 20
    to_a_line, _ = cKDTree(centres_of(on_line)).query(middle[inside])
    assert to_a_line.max() <= 2.0


def reaches_by_hand(tables: Tables) -> dict[str, np.ndarray]:
    """Which pieces of a network reach the superficial and the deep slab of an AngioVue
    under the flat surfaces of the helpers, where the superficial slab holds the depth
    cells up to 19 (their centres lie above 102 um) and the deep slab the cells 20 to
    37: a piece reaches a slab when one of the cells of its lumen at its middle, from
    floor((z - r) / 5) to floor((z + r) / 5), is a cell of the slab."""
    nodes, segments, _ = tables
    depth = nodes["depth"].to_numpy()
    middle_um = 500.0 * (depth[segments["a"].to_numpy()] + depth[segments["b"].to_numpy()])
    radius_um = 1000.0 * segments["radius"].to_numpy()
    highest = np.floor((middle_um - radius_um) / CELL_UM)
    lowest = np.floor((middle_um + radius_um) / CELL_UM)
    return {"superficial": highest <= 19, "deep": (lowest >= 20) & (highest <= 37)}


def count_of_a_digital_line(degrees: float) -> float:
    """What the measures count for a line one pixel wide, over the length of the straight
    line that it follows: a step along a row or a column counts 1 and a diagonal step
    sqrt 2."""
    angle = math.radians(degrees)
    less, more = sorted((abs(math.cos(angle)), abs(math.sin(angle))))
    return more + (math.sqrt(2.0) - 1.0) * less


def one_pixel_wide(lines: np.ndarray) -> bool:
    """Whether no block of two by two pixels of a line label is set."""
    return not (lines[1:, 1:] & lines[:-1, :-1] & lines[1:, :-1] & lines[:-1, 1:]).any()


def parts_of(mask: np.ndarray) -> int:
    """The number of parts of a mask that hang together, diagonal neighbours included."""
    return int(ndimage.label(mask, structure=np.ones((3, 3)))[1])


# The record of policy_all before its level: every pixel that is seen and stands at 0.7
# of its ridge. It marks capillaries on every device, so rules of the drawing are
# asked of it.
EVERY_PIXEL_SEEN = Policy(
    slab="superficial", kinds=(1, 2, 3), whole=False, draw="expected", expected_level=0.7
)


@pytest.fixture(scope="module")
def eye() -> Tables:
    return little_eye()


@pytest.fixture(scope="module")
def scene_of_eye(eye: Tables) -> Scene:
    """The little eye under flat surfaces, for the small pattern of an AngioVue: two
    volumes, capillaries with a strand each, and an artery and a vein that the meshes
    of both beds cross."""
    return build_scene(*eye, FLAT, small())


@pytest.fixture(scope="module")
def shot_of_eye(scene_of_eye: Scene) -> Shot:
    return acquire(scene_of_eye, 1, CORE)


@pytest.fixture(scope="module")
def labels_of_eye(scene_of_eye: Scene, shot_of_eye: Shot) -> dict[str, np.ndarray]:
    """Every label of a shot of the little eye, also on the fine grid."""
    return labels(scene_of_eye, shot_of_eye, fine=True)


# ----------------------------------------------------------------------------
# the dictionary of the labels, and what a call returns
# ----------------------------------------------------------------------------
def names_of(pattern: str, slabs: Sequence[str], policies: Sequence[str] = ()) -> list[str]:
    """The names of the arrays that an entry of the dictionary stands for."""
    if "<slab>" in pattern:
        return [pattern.replace("<slab>", slab) for slab in slabs]
    if "<n>" in pattern:
        return [pattern.replace("<n>", str(bed)) for bed in range(5)]
    if pattern == "<policy>":
        return list(policies)
    return [pattern]


@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
def test_every_label_has_its_entry_in_the_dictionary_and_every_entry_a_label(
    eye: Tables, name: str
) -> None:
    device = small(name)
    made = build_scene(*eye, FLAT, device)
    mine = Policy(
        slab="deep", kinds=(3,), whole=False, draw="stroke", stroke=(20.0, 0.0, 0.0)
    )

    found = labels(
        made, acquire(made, 3, CORE), fine=True, policies={**POLICIES, "mine": mine}
    )

    expected: dict[str, tuple[str, str]] = {}
    for pattern, entry in LABELS.items():
        assert list(entry) == ["dtype", "unit", "definition", "slabs", "fine"], pattern
        assert all(isinstance(text, str) and text for text in entry.values()), pattern
        assert entry["fine"] in ("yes", "no") and entry["definition"].endswith(".")
        for array in names_of(pattern, list(device.slabs), ["mine"]):
            expected[array] = (entry["dtype"], "picture")
            if entry["fine"] == "yes":
                expected[f"{array}_fine"] = (entry["dtype"], "fine")
    # every array has an entry with its type, and every entry an array
    assert set(found) == set(expected)
    side = {"picture": device.export_pixels, "fine": FINE_PER_A_SCAN * device.a_scans}
    for array, (dtype, grid) in expected.items():
        assert found[array].dtype == np.dtype(dtype), array
        assert found[array].shape == (side[grid], side[grid]), array
    # a share lies between 0 and 1, and a label that is a truth value has no other type
    for pattern, entry in LABELS.items():
        if entry["unit"].startswith("share"):
            assert entry["dtype"] == "float32" and entry["fine"] == "yes"
            for array in names_of(pattern, list(device.slabs)):
                assert 0.0 <= found[array].min() and found[array].max() <= 1.0, array
        assert (entry["dtype"] == "bool") == (entry["unit"] == "True or False"), pattern
    # the union of the thick and the thin label of one set is no label of its own
    assert "policy_rose" not in found and "policy_rose" not in LABELS
    # what a name stands for can be written into the name of a file
    assert all(array.replace("_", "").isalnum() for array in found)


def test_the_dictionary_says_what_each_label_is() -> None:
    assert list(LABELS)[:14] == [
        "lumen_<slab>",
        "lumen_artery",
        "lumen_vein",
        "lumen_capillary",
        "bed_<n>",
        "no_flow",
        "calibre",
        "centreline_<slab>",
        "centreline_kind",
        "zone_<slab>",
        "zone_outline",
        "visible_<slab>",
        "visible_kind_<slab>",
        "zone_visible_<slab>",
    ]
    # then the labels that are maps of the record of a shot, and those of the policies
    assert list(LABELS)[14:23] == list(OF_THE_RECORD)
    assert list(LABELS)[23:] == ["<policy>", *POLICIES]
    types = {name: entry["dtype"] for name, entry in LABELS.items()}
    assert {name for name, dtype in types.items() if dtype == "uint8"} == {
        "centreline_kind",
        "visible_kind_<slab>",
    }
    assert types["calibre"] == types["centreline_<slab>"] == "float32"
    assert LABELS["calibre"]["unit"] == LABELS["centreline_<slab>"]["unit"] == "um"
    # a line, a stroke, a kind and a label of a policy are drawn for the pixels of the
    # picture, and a map of the record has a value for every A-scan: they have no form
    # on the fine grid
    without_fine = {name for name, entry in LABELS.items() if entry["fine"] == "no"}
    assert without_fine == {
        "calibre",
        "centreline_<slab>",
        "centreline_kind",
        "visible_kind_<slab>",
        *OF_THE_RECORD,
        "<policy>",
        *POLICIES,
    }
    for name in OF_THE_RECORD:
        assert "record of the shot" in LABELS[name]["definition"], name
    of_a_picture = {name for name in LABELS if "picture" in LABELS[name]["slabs"]}
    assert of_a_picture == {"replica_<slab>", "replica_left_<slab>", "removed_flow_<slab>"}
    # what a scan can show is said by what it holds, and no label but those of the
    # policies is said to be what a grader draws
    for name in ("visible_<slab>", "zone_visible_<slab>"):
        told = LABELS[name]["definition"]
        assert "the most that the scan can show" in told and "grader" in told, name
        assert "not what a grader draws" in told or "not the outline that a grader" in told
    assert LABELS["visible_<slab>"]["definition"].startswith(
        "The vessels of the slab whose ridge is expected to stand above the level that "
        "hides a vessel in this scan, each as wide as its expected cross-section is at "
        "half height"
    )
    assert "the labels that imitate a grader are those of the policies" in (
        LABELS["visible_<slab>"]["definition"]
    )
    # what a gap takes is taken in the mean of all scans, so there can be a vessel that a
    # scan shows between its gaps and that is not in the label
    # (tests/test_octa_forms.py has one)
    assert (
        "but for a vessel of which the gaps of a preset take so much that it stands above "
        "the level between them alone. " in LABELS["visible_<slab>"]["definition"]
    )
    assert LABELS["visible_kind_<slab>"]["definition"].startswith(
        "The kind of the vessel at every pixel of visible_<slab>"
    )
    for name, record in POLICIES.items():
        assert LABELS[name]["dtype"] == "bool" and LABELS[name]["slabs"].startswith(
            record.slab
        )
        assert f"POLICIES[{name!r}]" in LABELS[name]["definition"]
        of_numbers = (
            "marks as much as a rater" if name == "policy_all" else "numbers are start values"
        )
        assert of_numbers in LABELS[name]["definition"]


def test_the_labels_of_a_shot_are_those_of_its_pictures(
    scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    """Without a list of slabs the labels are those of the slabs of which the shot has
    pictures. A slab that is asked for alone has the labels that it has with the
    others, and a label that belongs to no slab is the same whatever slabs are asked
    for."""
    by_slab = [name for name in labels_of_eye if name.endswith(("_deep", "_deep_fine"))]
    assert len(by_slab) == 14

    one = acquire(scene_of_eye, 1, CORE, ["deep"])
    of_one = labels(scene_of_eye, one, fine=True)
    asked = labels(scene_of_eye, shot_of_eye, ["deep"], fine=True)

    assert list(of_one) == list(asked)
    slabs_named = {name for name in asked for slab in ("superficial", "all") if slab in name}
    assert not slabs_named and "policy_deep" in asked and "policy_thin" not in asked
    for name, array in asked.items():
        assert np.array_equal(array, labels_of_eye[name]), name
        assert np.array_equal(array, of_one[name]), name
    # a slab of the preset of which the shot has no picture can be asked for all the same
    both = labels(scene_of_eye, one, ["deep", "superficial", "deep"], policies=False)
    assert np.array_equal(both["visible_superficial"], labels_of_eye["visible_superficial"])
    # but for the masks of where a tail acted, which are events of the scan and are
    # made with the picture of a slab
    of_tails = [name for name in both if name.startswith(("replica", "removed_flow"))]
    assert of_tails == ["replica_deep", "replica_left_deep", "removed_flow_deep"]
    assert [name for name in both if name.startswith("lumen_")][:2] == [
        "lumen_deep",
        "lumen_superficial",
    ]


def test_the_same_call_gives_the_same_labels_and_they_are_the_callers_own(
    scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    again = labels(scene_of_eye, shot_of_eye, fine=True)
    assert list(again) == list(labels_of_eye)
    for name, array in again.items():
        assert np.array_equal(array, labels_of_eye[name]), name
        assert array.flags.writeable and array.flags.owndata, name
        array[...] = 1
    # what a caller does with the arrays changes nothing for the next
    third = labels(scene_of_eye, shot_of_eye, fine=True)
    for name, array in third.items():
        assert np.array_equal(array, labels_of_eye[name]), name
    # and the labels do not depend on the seed of the scan: they are not read off it
    other_seed = labels(scene_of_eye, acquire(scene_of_eye, 2026, CORE), fine=True)
    for name, array in other_seed.items():
        assert np.array_equal(array, labels_of_eye[name]), name


def test_the_tables_the_scene_and_the_shot_are_the_same_after_the_labels(eye: Tables) -> None:
    made = build_scene(*eye, FLAT, small("triton_3mm"))
    shot = acquire(made, 4, CORE)
    tables = fingerprint(*eye, FLAT)
    of_scene = {name: array.copy() for name, array in arrays_of(made).items()}
    of_shot, record = digests(shot), repr(shot.record)

    labels(made, shot, fine=True)

    assert fingerprint(*eye, FLAT) == tables
    after = arrays_of(made)
    assert list(after) == list(of_scene)
    for name, array in after.items():
        assert np.array_equal(array, of_scene[name]), name
        assert not array.flags.writeable, name
    assert digests(shot) == of_shot and repr(shot.record) == record
    # what the labels keep with the scene cannot be written to
    for volume in range(made.preset.volumes):
        kept = made.cached(
            made.preset.beam_fwhm_um, ("labels: what the A-scans see", volume), dict
        )
        assert set(kept) == {*made.preset.slabs, ("above", "deep")}
        for signal, looks in kept.values():
            assert not signal.flags.writeable and not looks.flags.writeable
        # the deep slab begins where the superficial one ends, so the cells above it are
        # those of the superficial slab: one pair of maps
        assert kept["above", "deep"][0] is kept["superficial"][0]


def test_no_label_depends_on_what_a_scene_keeps(
    scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    keeps_nothing = scene_of_eye.without_cache()
    found = labels(keeps_nothing, shot_of_eye, fine=True)
    assert list(found) == list(labels_of_eye)
    for name, array in found.items():
        assert np.array_equal(array, labels_of_eye[name]), name
    # a scan out of focus has a beam of its own, and takes its place among the two
    # beams that a scene keeps for; the sharp scan finds its own again
    blurred = acquire(scene_of_eye, 1, dataclasses.replace(CORE, defocus_um=12.0))
    of_blurred = labels(scene_of_eye, blurred)
    assert len(scene_of_eye.cached_beams) == 2
    assert (
        of_blurred["visible_superficial"].sum() > labels_of_eye["visible_superficial"].sum()
    )
    assert np.array_equal(of_blurred["lumen_superficial"], labels_of_eye["lumen_superficial"])
    sharp = labels(scene_of_eye, shot_of_eye)
    assert np.array_equal(sharp["visible_superficial"], labels_of_eye["visible_superficial"])


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def test_what_is_no_scene_and_no_shot_is_refused(
    eye: Tables, scene_of_eye: Scene, shot_of_eye: Shot
) -> None:
    with pytest.raises(ValueError, match="of a Scene.*type tuple for the scene"):
        labels(eye, shot_of_eye)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="a Shot of a scene.*type dict for the shot"):
        labels(scene_of_eye, shot_of_eye.images)  # type: ignore[arg-type]
    for no_choice in (1, "yes", None):
        with pytest.raises(ValueError, match="fine takes True or False"):
            labels(scene_of_eye, shot_of_eye, fine=no_choice)  # type: ignore[arg-type]
    without_record = dataclasses.replace(shot_of_eye, record={"preset": "angiovue_3mm"})
    with pytest.raises(ValueError, match="does not say how the shot was made.*KeyError"):
        labels(scene_of_eye, without_record)
    misspelt = with_settings(shot_of_eye, speckl=1.0)
    with pytest.raises(ValueError, match="does not say how the shot was made.*TypeError"):
        labels(scene_of_eye, misspelt)


def test_a_shot_of_another_scene_is_refused(
    eye: Tables, scene_of_eye: Scene, shot_of_eye: Shot
) -> None:
    """The labels are those of the scan that made the shot: of another device, of
    another pattern, under another beam or with another speckle they would lie beside
    its picture or be those of another picture."""
    less_speckled = small(speckle_cv=0.4)
    others = {
        "preset 'triton_3mm'": build_scene(*eye, FLAT, small("triton_3mm")),
        "pictures of 80 pixels": build_scene(*eye, FLAT, small(export_pixels=80)),
        "a beam of 12 um": build_scene(*eye, FLAT, small(beam_fwhm_um=12.0)),
        f"a unit V of {plateau_gain(less_speckled):g} and": build_scene(
            *eye, FLAT, less_speckled
        ),
    }
    for what, other in others.items():
        with pytest.raises(ValueError, match=f"not a scan of this scene.*{what}"):
            labels(other, shot_of_eye)
    # and a shot whose record was given another scan
    for setting, value in (("defocus_um", 6.0), ("speckle", 1.2)):
        with pytest.raises(ValueError, match="not a scan of this scene"):
            labels(scene_of_eye, with_settings(shot_of_eye, **{setting: value}))
    # the display of a scan is no part of the scene
    brighter = acquire(scene_of_eye, 1, dataclasses.replace(CORE, display_gain=1.2))
    assert labels(scene_of_eye, brighter, policies=False)["visible_deep"].any()
    # with the same beam, the same unit and pictures of the same size a scene can still be
    # another: in its network, in the place of its field or in its preset
    nodes, segments, meta = eye
    display = dataclasses.replace(small().display, white=0.7)
    for said, other in {
        "of the eye of the seed 7, and that of the scene of the seed 99": build_scene(
            nodes, segments, {**meta, "seed": 99}, FLAT, small()
        ),
        "its network has other vessels in the field": build_scene(
            nodes, segments.assign(kind=ARTERY, role=0), meta, FLAT, small()
        ),
        "its field lies about .0.0, 0.0. mm, and that of the scene about .0.05, 0.0": (
            build_scene(*eye, FLAT, small(), (0.05, 0.0))
        ),
        "another than that of the scene: display.white .* and 0.7": build_scene(
            *eye, FLAT, small(display=display)
        ),
    }.items():
        with pytest.raises(ValueError, match=f"not a scan of this scene: .*{said}"):
            labels(other, shot_of_eye)
    # and a scene that was built again is the same
    again = labels(build_scene(*eye, FLAT, small()), shot_of_eye, ["deep"], policies=False)
    assert again["visible_deep"].any()


def test_a_slab_that_the_preset_does_not_have_is_refused(
    scene_of_eye: Scene, shot_of_eye: Shot
) -> None:
    with pytest.raises(
        ValueError,
        match=r"'angiovue_3mm' has no slab 'retina'.*\['superficial', 'deep', 'all'\]",
    ):
        labels(scene_of_eye, shot_of_eye, ["deep", "retina"])
    no_lists: tuple[Any, ...] = ("deep", [], 3, [None])
    for no_list in no_lists:
        with pytest.raises(ValueError, match="slab"):
            labels(scene_of_eye, shot_of_eye, no_list)


def with_record(shot: Shot, **entries: Any) -> Shot:
    """A shot whose record holds other entries; the pictures are those of the shot."""
    return dataclasses.replace(shot, record={**shot.record, **entries})


def test_a_record_that_does_not_say_what_happened_in_its_scan_is_refused(
    scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    """The labels follow a scan by the record of its shot: the shift of every A-scan of
    every volume, the dark lines and the blinks of its lists, and its maps. A record
    that lacks one of them, or whose lists and maps say two things, is refused by what
    it lacks, before a label is made: a label that lay beside a displaced B-scan, or
    in the band of a blink, would be wrong without a word."""
    record = shot_of_eye.record
    first, second = record["volumes"]
    shift = first["shift_px"]
    assert shift.shape == (100, 100, 2) and shift.dtype == np.int64 and not shift.any()
    too_far = shift.copy()
    too_far[40, 7] = (0, -33)
    a_dark_line = event(30, kind="dark", gain=0.5, width=1)
    without_a_hold = {key: value for key, value in a_dark_line.items() if key != "hold"}
    in_a_band = record["blink"].copy()
    in_a_band[60:64] = True
    without_a_map = {key: value for key, value in record.items() if key != "doubling_um"}
    refused = {
        "'volumes' are not the 2 of the preset 'angiovue_3mm'": {"volumes": [first]},
        "volume 1 lacks its shifts, its events or its blinks .KeyError: 'shift_px'": {
            "volumes": [first, {key: second[key] for key in ("events", "blinks")}]
        },
        "volume 0 lacks its shifts, its events or its blinks .KeyError: 'width'": {
            "volumes": [{**first, "events": [{"line": 30, "gain": 0.5}]}, second]
        },
        "'shift_px' of volume 0 is not whole fine pixels.*the type float64": {
            "volumes": [{**first, "shift_px": shift.astype(np.float64)}, second]
        },
        r"'shift_px' of volume 1 is not whole.*the shape \(100, 50, 2\)": {
            "volumes": [first, {**second, "shift_px": shift[:, :50]}]
        },
        "'shift_px' of volume 0 has a shift of 33 fine pixels.*ends 32 fine pixels": {
            "volumes": [{**first, "shift_px": too_far}, second]
        },
        "lists .'events' and 'blinks' of every volume. are not those of its maps": {
            "volumes": [{**first, "events": [a_dark_line]}, second]
        },
        "lists.*are not those of its maps .'line_gain', 'blink'.": {"blink": in_a_band},
        "its 'line_gain' is no map of the A-scans, of the shape .100, 100.": {
            "line_gain": record["line_gain"][:50]
        },
        "its 'reflectance_log10' is no map of the A-scans": {"reflectance_log10": 0.0},
        "events of its first volume, do not say between which B-scans.*KeyError: 'hold'": {
            "volumes": [{**first, "events": [without_a_hold]}, second],
            "line_gain": 1.0 - 0.25 * (np.arange(100)[:, None] == 30) * np.ones((100, 100)),
        },
        "its 'strips', or the events.*TypeError": {"strips": None},
        "its 'strips', or the events.*KeyError: 'line'": {"strips": [{"axis": 0, "hold": 3}]},
        "it has no masks 'replica' by slab": {"replica": None},
        "'removed_flow' of the slab 'deep' is no mask of the A-scans": {
            "removed_flow": {**record["removed_flow"], "deep": record["rise"]}
        },
    }
    # nothing is drawn before a record is refused: neither the labels that are the
    # geometry of the network alone, which come first, nor the vessels of a slab
    made = []
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(lb, "_exact", lambda *asked: made.append(asked))
        patch.setattr(lb, "_drawn_on", lambda *asked: made.append(asked))
        for what, entries in refused.items():
            with pytest.raises(
                ValueError, match=f"does not say what happened in its scan.*{what}"
            ):
                labels(scene_of_eye, with_record(shot_of_eye, **entries))
        with pytest.raises(ValueError, match="it has no 'doubling_um'"):
            labels(scene_of_eye, dataclasses.replace(shot_of_eye, record=without_a_map))
    assert not made
    # the two say one thing where the line of the list is in the map
    dimmed = record["line_gain"].copy()
    dimmed[30] = 0.75
    said = {"volumes": [{**first, "events": [a_dark_line]}, second], "line_gain": dimmed}
    assert labels(scene_of_eye, with_record(shot_of_eye, **said))["dark_lines"][30, 5] == 0.75
    # what happened is asked of the record and not of the settings: a scan that was set
    # to move and in which nothing moved has the labels of the scan without motion
    set_to_move = labels(scene_of_eye, with_settings(shot_of_eye, motion=1.0, blinks=1))
    for name, array in set_to_move.items():
        assert np.array_equal(array, labels_of_eye[name]), name


def test_a_plan_whose_lists_do_not_name_what_its_arrays_hold_gives_a_shot_without_labels(
    eye: Tables,
) -> None:
    """A plan of the motion that is made by hand may hold a dark line or a blink in its
    arrays and name neither in its lists: the acquisition reads the arrays and takes
    it. The record of its shot then says two things, a map with the line and lists
    without it, and the labels refuse the shot. The same line and the same blink in a
    plan that lists them give a shot with labels, which say where they lie."""
    made = build_scene(*eye, FLAT, small("triton_3mm"))
    by_arrays = {
        "a dark line": plan_of(gain={35: 0.6}),
        "a blink": plan_of(blink=(40, 46)),
    }
    for what, plan in by_arrays.items():
        assert plan.events == () and plan.blinks == (), what
        shot = scan_with(made, 3, QUIET, [plan])
        assert (shot.record["line_gain"] != 1).any() or shot.record["blink"].any(), what
        with pytest.raises(
            ValueError,
            match="does not say what happened in its scan.*lists .'events' and 'blinks' "
            "of every volume. are not those of its maps",
        ):
            labels(made, shot)
    # a plan without a line and without a blink lists all that it holds, which is nothing
    assert not labels(made, scan_with(made, 3, QUIET, [plan_of()]))["blink"].any()

    dark = event(35, kind="dark", gain=0.6, width=1)
    listed = planted(100, [dark], [{"line": 40, "lines": 6}])
    assert np.array_equal(listed.gain, by_arrays["a dark line"].gain)
    assert np.array_equal(listed.blink, by_arrays["a blink"].blink)
    found = labels(made, scan_with(made, 3, QUIET, [listed]))
    assert (found["dark_lines"][35] == np.float32(0.6)).all() and found["blink"][40:46].all()
    assert found["blink"].sum() == 600 and (found["dark_lines"] != 1).sum() == 100


def test_a_filter_that_an_acquisition_does_not_take_is_refused(eye: Tables) -> None:
    """Three numbers of every preset set the width of a filter of the labels: the smoothing of
    a picture, how many times as wide it is across the rows, and the width of the beam. (What
    some presets have beside them, the reach of a haze and its like,
    ``tests/test_octa_forms.py`` holds.) The labels take what an acquisition takes, a Gaussian
    with a sigma of up to 256 pixels of the grid that the acquisition filters, and refuse a
    wider one by its name before an array is made: one that is too wide across the rows alone
    by the name of that number, with the width that it has there. The acquisition makes no
    shot with such a filter, so the shot is one of another scene of the same name, or has a
    record that was written by hand."""
    like = acquire(build_scene(*eye, FLAT, small()), 1, QUIET, ["deep"])
    for smooth in (256.5, 1e9):
        made = build_scene(*eye, FLAT, small(smooth_px=smooth))
        with pytest.raises(
            ValueError, match=f"'smooth_px' of the preset.*{smooth!r}.*0 to 256 pixels"
        ):
            labels(made, like)
    for smooth, times, across in ((100.0, 2.6, "260"), (256.0, 1.25, "320")):
        made = build_scene(*eye, FLAT, small(smooth_px=smooth, smooth_across=times))
        found = f"'smooth_across' of the preset.*{times!r}.*rows is {across} pixels.*0 to 256"
        with pytest.raises(ValueError, match=found):
            labels(made, like)
    made = build_scene(*eye, FLAT, small())
    wide = dataclasses.replace(QUIET, defocus_um=1e7)
    record = {**acquire(made, 1, QUIET).record, "beam_um": math.hypot(8.6, 1e7)}
    forged = with_settings(dataclasses.replace(acquire(made, 1, QUIET), record=record))
    forged.record["acquisition"]["defocus_um"] = wide.defocus_um
    with pytest.raises(
        ValueError, match="beam of the shot is 1e\\+07 um wide.*256 fine pixels at the most"
    ):
        labels(made, forged)


def test_the_widest_filters_that_an_acquisition_takes_are_taken() -> None:
    """A shot of a preset that smooths its pictures with a sigma of 256 pixels, one of a
    preset whose smoothing is as wide across the rows alone, and a shot under a beam with a
    sigma of 256 fine pixels, all of which the acquisition makes, have their labels. The
    lumen, the lines and the strokes of the large vessels are where they are under any filter;
    what a grader would draw of such a picture is another matter, and no vessel is drawn under
    a beam that leaves next to nothing of it."""
    line = [vessel((0.0, 0.0), 0.0, 6.5, 60.0), vessel((0.0, 0.2), 0.0, 40.0, 45.0, ARTERY)]
    blurring = small(smooth_px=256.0)
    made = build_scene(*network(line), FLAT, blurring)
    shot = acquire(made, 1, CORE)
    smoothed = shot.linear["superficial"]
    assert np.ptp(smoothed) < 0.001 < smoothed.min()
    found = labels(made, shot)
    sharp = build_scene(*network(line), FLAT, small())
    of_sharp = labels(sharp, acquire(sharp, 1, CORE))
    for name in ("lumen_superficial", "centreline_superficial", "calibre", "policy_large"):
        assert found[name].any() and np.array_equal(found[name], of_sharp[name]), name
    assert sorted(found) == sorted(of_sharp)
    assert all(label.shape == (100, 100) for label in found.values())
    # 32 pixels along the rows and eight times as many across them
    made = build_scene(*network(line), FLAT, small(smooth_px=32.0, smooth_across=8.0))
    shot = acquire(made, 1, CORE, ["superficial"])
    found = labels(made, shot, policies=False)
    assert np.ptp(shot.linear["superficial"]) < 0.001
    for name in ("lumen_superficial", "centreline_superficial", "calibre"):
        assert np.array_equal(found[name], of_sharp[name]), name

    # the pitch of a pattern of 10 A-scans over 0.1 mm is 10 um and its fine pixel 2.5
    # um, and a Gaussian is 2.3548 sigmas wide at half its maximum; a scene holds its
    # field with a border of three sigmas of the beam of its preset, which a network
    # with a margin of 2.2 mm has
    tiny = {"field_mm": 0.1, "a_scans": 10, "b_scans": 10, "export_pixels": 10}
    widest = preset("angiovue_3mm", **tiny, beam_fwhm_um=255.9 * 2.3548 * 2.5, scan_duty=0.0)
    made = build_scene(*network(line[:1], margin=2.2), FLAT, widest)
    shot = acquire(made, 1, QUIET, ["superficial"])
    assert 0.0 < shot.clean["superficial"].max() < 0.03
    found = labels(made, shot, policies=False)
    assert found["lumen_superficial"].any() and found["centreline_superficial"].any()
    assert not found["visible_superficial"].any()


def test_a_network_without_a_version_has_no_policy_labels(eye: Tables) -> None:
    """A network of before the exchange format had a version has no strand, the name
    of a whole vessel of a bed: no label that keeps or drops a vessel can be made for
    it, and every other label can."""
    nodes, segments, meta = eye
    old = segments.drop(columns=["role", "strand", "tree_segment"])
    old_meta = {key: meta[key] for key in ("seed", "field", "anat")}
    made = build_scene(*legacy_network(nodes, old, old_meta), small())
    shot = acquire(made, 1, CORE)
    assert made.legacy and (made.pieces.strand == -1).all()

    with pytest.raises(
        ValueError, match="No policy label.*before the exchange format.*strand"
    ):
        labels(made, shot)
    with pytest.raises(ValueError, match="No policy label"):
        labels(made, shot, policies={"large": POLICIES["policy_large"]})
    without = labels(made, shot, policies=False)
    assert list(without) == list(labels(made, shot, policies={})) and len(without) == 45
    # the network is the little eye: but for the labels of the policies it has its labels
    of_the_format = build_scene(*eye, FLAT, small())
    of_eye = labels(of_the_format, acquire(of_the_format, 1, CORE), policies=False)
    assert list(without) == list(of_eye)
    for name, array in without.items():
        assert np.array_equal(array, of_eye[name]), name


# ----------------------------------------------------------------------------
# the labels that are geometry: lumen
# ----------------------------------------------------------------------------
def lumen_by_hand(made: Scene, slab: str) -> np.ndarray:
    """The share of every fine pixel of the field that lies over lumen in a slab: the
    largest cover over the cells that belong to the slab at the A-scan of the pixel,
    cell by cell."""
    grid = made.grid
    margin = FINE_PER_A_SCAN * A_SCANS_BEYOND
    largest = np.zeros((FINE_PER_A_SCAN * grid.a_scans,) * 2)
    for k in range(grid.k_top, grid.k_bottom):
        cover = made.cell(k).cover[margin:-margin, margin:-margin] / 255.0
        of_slab = np.kron(made.slabs[slab].holds(k), np.ones((FINE_PER_A_SCAN,) * 2))
        largest = np.maximum(largest, cover * of_slab)
    return largest


def test_the_lumen_of_a_slab_is_the_block_mean_of_its_occupancy(
    scene_of_eye: Scene, labels_of_eye: dict[str, np.ndarray]
) -> None:
    side = scene_of_eye.grid.a_scans
    for slab in scene_of_eye.slabs:
        by_hand = lumen_by_hand(scene_of_eye, slab)
        fine = labels_of_eye[f"lumen_{slab}_fine"]
        assert fine.dtype == np.float32 and np.array_equal(fine, by_hand.astype(np.float32))
        blocks = by_hand.reshape(side, FINE_PER_A_SCAN, side, FINE_PER_A_SCAN).mean(
            axis=(1, 3)
        )
        assert labels_of_eye[f"lumen_{slab}"] == pytest.approx(blocks, abs=1e-6)
        # the share of the field over lumen is the count of the scene
        assert float(fine.mean()) == pytest.approx(
            scene_of_eye.counts["lumen_fraction"][slab], rel=1e-6
        )
    # every lumen of the superficial and of the deep slab is in the slab of both
    both = labels_of_eye["lumen_all_fine"]
    assert (both >= labels_of_eye["lumen_superficial_fine"]).all()
    assert (both >= labels_of_eye["lumen_deep_fine"]).all()
    assert (labels_of_eye["lumen_deep_fine"] > 0).sum() > 10000


def test_a_wide_vessel_under_a_slab_is_in_its_lumen_where_the_picture_shows_it() -> None:
    """A vessel of 60 um whose axis lies 13 um below the superficial slab reaches up
    into it. The picture of the slab shows the top of the vessel, and the lumen label
    of the slab has it there: on the pixels where the noise-free picture is brighter
    than 0.6 V, and in the label of the deep slab, where most of the lumen lies, as
    well."""
    device = small()
    tables = network([vessel((0.0, 0.07), 12.0, 60.0, 115.0, kind=ARTERY)])
    made = build_scene(*tables, FLAT, device)
    assert made.slabs["superficial"].bottom_um[0, 0] == 102.0

    shot = acquire(made, 0, QUIET)
    found = labels(made, shot, policies=False)

    bright = shot.linear["superficial"] > 0.6
    assert bright.sum() > 300
    assert (found["lumen_superficial"][bright] > 0).mean() >= 0.99
    assert (found["lumen_deep"][bright] > 0).all()
    # the top of the lumen, which is all that the superficial slab holds, is narrower
    assert 0.6 < found["lumen_superficial"].sum() / found["lumen_deep"].sum() < 0.9
    assert found["lumen_all"] == pytest.approx(found["lumen_deep"], abs=1e-6)


# Where the artery and the vein of the five vessels cross, mm: the middle of a pixel of
# the picture.
WIDE_VESSELS_CROSS = (-0.225, 0.255)


@pytest.fixture(scope="module")
def of_kinds() -> tuple[Tables, Scene, Shot, dict[str, np.ndarray]]:
    """Five vessels that cross in a field of 1 mm: a capillary of the superficial bed,
    one of the nerve fibre layer whose blood is at rest, one of the deep bed, an artery
    and a vein, with the quiet shot of them and its labels."""
    tables = network(
        [
            vessel((0.0, -0.3), 5.0, 6.5, 50.0, speed=1.2),
            vessel((0.0, 0.1), -20.0, 8.0, 20.0, speed=0.0, bed=0),
            vessel((0.1, 0.0), 70.0, 6.0, 150.0, speed=0.8, bed=3),
            vessel(WIDE_VESSELS_CROSS, 95.0, 40.0, 45.0, kind=ARTERY, speed=12.0),
            vessel(WIDE_VESSELS_CROSS, 12.0, 52.0, 48.0, kind=VEIN, speed=9.0, bed=4),
        ]
    )
    made = build_scene(*tables, FLAT, small())
    shot = acquire(made, 0, QUIET)
    return tables, made, shot, labels(made, shot, fine=True, policies=False)


def test_the_lumen_of_every_kind_and_of_every_bed(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    (nodes, segments, _), made, _, found = of_kinds
    grid = made.grid
    margin = FINE_PER_A_SCAN * A_SCANS_BEYOND
    pieces = made.pieces

    def cover_of(chosen: np.ndarray) -> np.ndarray:
        drawn = raster.coverage(
            pieces.start[chosen],
            pieces.end[chosen],
            pieces.drawn_um[chosen],
            grid.shape,
            grid.fine_um,
        )
        return (drawn[0][margin:-margin, margin:-margin] / np.float32(255)).astype(np.float32)

    kinds = {"lumen_artery": ARTERY, "lumen_vein": VEIN, "lumen_capillary": CAPILLARY}
    for name, kind in kinds.items():
        assert np.array_equal(found[f"{name}_fine"], cover_of(pieces.kind == kind)), name
        assert found[name] == pytest.approx(grid.blocks(found[f"{name}_fine"]), abs=1e-6)
        assert found[name].sum() > 20
    for bed in range(5):
        assert np.array_equal(found[f"bed_{bed}_fine"], cover_of(pieces.bed == bed)), bed
    # the beds of the five vessels: the two wide ones lie in the beds 1 and 4
    assert [bool(found[f"bed_{bed}"].any()) for bed in range(5)] == [
        True,
        True,
        False,
        True,
        True,
    ]
    assert np.array_equal(found["bed_4_fine"], found["lumen_vein_fine"])
    assert segments["bed"].isin([0, 1, 3, 4]).all() and len(nodes) > 700


def test_a_vessel_whose_blood_is_at_rest_is_in_the_labels_and_not_in_the_picture(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    _, made, shot, found = of_kinds
    at_rest = made.pieces.speed_mm_s == 0
    assert made.counts["segments_with_speed_0"] == at_rest.sum() > 100
    assert (made.pieces.weight[at_rest] == 0).all()

    # the capillary of the nerve fibre layer is the one without flow: its lumen is the
    # label, also where it lies in the slab of the picture
    assert np.array_equal(found["no_flow_fine"], found["bed_0_fine"])
    assert found["no_flow"].sum() > 20
    alone = (found["no_flow"] > 0.3) & (found["lumen_superficial"] <= found["no_flow"] + 1e-6)
    away_from_others = ndimage.binary_erosion(
        ~((found["bed_1"] > 0) | (found["bed_3"] > 0) | (found["bed_4"] > 0)), iterations=4
    )
    alone &= away_from_others
    assert alone.sum() > 60
    assert (found["lumen_superficial"][alone] > 0.3).all()
    # the noise-free picture shows nothing of it, and no grader would draw it
    assert shot.clean["superficial"][alone].max() == 0.0
    assert not found["visible_superficial"][alone].any()
    # the capillary beside it, whose blood moves, is in the picture and is drawn
    moving = (
        (found["bed_1"] > 0.3)
        & (found["lumen_capillary"] > 0.3)
        & away_from_others_of(found, ("bed_0", "bed_3", "bed_4"))
    )
    assert moving.sum() > 60 and shot.clean["superficial"][moving].min() > 0.2
    assert found["visible_superficial"][moving].mean() > 0.95


def away_from_others_of(found: dict[str, np.ndarray], others: Sequence[str]) -> np.ndarray:
    """The pixels that lie four pixels or more from every lumen of some labels."""
    near = np.zeros(found[others[0]].shape, dtype=bool)
    for name in others:
        near |= found[name] > 0
    return ndimage.binary_erosion(~near, iterations=4)


def test_the_calibre_is_the_lumen_of_the_widest_vessel_that_holds_the_centre_of_a_pixel(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    tables, made, _, found = of_kinds
    device = made.preset
    _, segments, _ = tables
    start, end = ends_on_picture(tables, device)
    radius_px = 1000.0 * segments["radius"].to_numpy() / (1000.0 * device.field_mm / 100)
    shape = (device.export_pixels, device.export_pixels)
    near = np.full(shape, -1.0)
    # piece by piece: a pixel has the lumen of the widest piece whose axis lies within
    # the radius of the piece from its centre
    for chunk in np.array_split(np.arange(len(segments)), 40):
        away, _ = away_from_pieces(start[chunk], end[chunk], pixel_centres(shape))
        held = np.where(away <= radius_px[chunk], 2.0 * radius_px[chunk], -1.0)
        near = np.maximum(near, held.max(axis=-1))
    by_hand = np.where(near > 0, near * 10.0, 0.0)

    calibre = found["calibre"]
    assert calibre.dtype == np.float32
    # but for a pixel whose centre lies on the edge of a lumen to the last digit
    assert (np.abs(calibre - by_hand) > 1e-4).sum() <= 2
    assert sorted(set(np.round(calibre[calibre > 0], 3).tolist())) == [
        6.0,
        6.5,
        8.0,
        40.0,
        52.0,
    ]
    # where the artery crosses the vein, the vein is the wider one
    assert (calibre == 52.0).sum() > (calibre == 40.0).sum() > 300
    assert "calibre_fine" not in found


# ----------------------------------------------------------------------------
# centre lines
# ----------------------------------------------------------------------------
def lines_of(courses_mm: Sequence[np.ndarray], side: float = 2.0) -> np.ndarray:
    """The centre lines of capillaries along given courses, in a field of ``side`` mm
    that has 100 A-scans to the mm: where the label of the superficial slab is set."""
    device = preset(
        "angiovue_3mm",
        field_mm=side,
        a_scans=round(100 * side),
        b_scans=round(100 * side),
        export_pixels=round(100 * side),
    )
    tables = courses(
        [course(points, 6.5) for points in courses_mm], side=side, fovea=(9.0, 9.0)
    )
    made = build_scene(*tables, FLAT, device)
    found = labels(made, acquire(made, 0, QUIET, ["superficial"]), policies=False)
    assert np.array_equal(found["centreline_superficial"] > 0, found["centreline_kind"] == 3)
    return found["centreline_superficial"] > 0


@pytest.mark.parametrize(
    "degrees", [0.0, 10.0, 22.5, 30.0, 45.0, 63.4, 90.0, 112.5, 135.0, 170.0]
)
def test_a_centre_line_is_one_pixel_wide_in_one_part_and_as_long_as_the_measures_count_it(
    degrees: float,
) -> None:
    """Five straight vessels of 1.6 mm with free ends, side by side, each laid at a
    place of its own within a pixel. A line along the diagonal on which rows and
    columns grow together is among them (45 degrees): the thinning keeps its ends."""
    angle = math.radians(degrees)
    along = np.array([math.cos(angle), math.sin(angle)])
    across = np.array([-math.sin(angle), math.cos(angle)])
    places = (0.0, 0.2, 0.45, 0.625, 0.85)
    vessels = []
    for number, place in enumerate(places):
        middle = (0.11 * (number - 2) + 0.01 * place) * across
        vessels.append(straight(middle - 0.8 * along, middle + 0.8 * along))

    lines = lines_of(vessels)

    assert one_pixel_wide(lines)
    parts, count = ndimage.label(lines, structure=np.ones((3, 3)))
    assert count == len(places)
    over_true = []
    for part in range(1, count + 1):
        over_true.append(om.line_length_px(parts == part) / 160.0)
        assert 0.97 < over_true[-1] < 1.09, (degrees, part)
    assert np.mean(over_true) == pytest.approx(count_of_a_digital_line(degrees), abs=0.02)
    # and a label of such lines is measured by that length
    read = om.label_measures(lines, 10.0, lines=True)
    assert read["length_mm_per_mm2"] == pytest.approx(sum(over_true) * 1.6 / 4.0, rel=1e-9)
    assert 0.7 < read["width_px"] < 1.01


@pytest.mark.parametrize("degrees", [45.0, 135.0])
def test_a_free_line_along_a_diagonal_keeps_its_ends(degrees: float) -> None:
    """Sixteen short vessels along a diagonal of the picture, each laid a sixteenth of
    a pixel further along x than the one before. A thinning that takes pixels from the
    free end of such a line leaves half of it or nothing, at most of these places and
    on one of the two diagonals; the labels have every line from end to end, to the
    pixel at each end that the count of a line does not reach."""
    angle = math.radians(degrees)
    along = np.array([math.cos(angle), math.sin(angle)])
    vessels = []
    for number in range(16):
        middle = np.array(
            [-0.6 + 0.4 * (number % 4) + 0.01 * number / 16.0, -0.6 + 0.4 * (number // 4)]
        )
        vessels.append(straight(middle - 0.12 * along, middle + 0.12 * along))

    lines = lines_of(vessels)

    assert one_pixel_wide(lines)
    parts, count = ndimage.label(lines, structure=np.ones((3, 3)))
    assert count == 16
    lengths = [om.line_length_px(parts == part) for part in range(1, count + 1)]
    assert 24.0 - 2.0 < min(lengths) and max(lengths) < 24.0 + 2.5


def test_the_centre_line_of_a_curved_vessel() -> None:
    turn = np.linspace(0.0, 2.0 * math.pi, 400)
    ring = 0.45 * np.column_stack([np.cos(turn), np.sin(turn)])
    reach = np.linspace(-0.85, 0.85, 400)
    wave = np.column_stack([reach, 0.75 + 0.12 * np.sin(8.0 * reach)])
    arc_turn = np.linspace(0.5, 2.64, 300)
    arc = np.column_stack([0.55 * np.cos(arc_turn), -1.2 + 0.55 * np.sin(arc_turn)])
    lengths = [
        float(np.hypot(*np.diff(points, axis=0).T).sum()) for points in (ring, wave, arc)
    ]

    lines = lines_of([ring, wave, arc])

    assert one_pixel_wide(lines)
    parts, count = ndimage.label(lines, structure=np.ones((3, 3)))
    assert count == 3
    by_size = sorted(range(1, 4), key=lambda part: -int((parts == part).sum()))
    for part, length_mm in zip(by_size, sorted(lengths, reverse=True)):
        assert 0.99 < om.line_length_px(parts == part) / (100.0 * length_mm) < 1.06


def test_a_centre_line_has_the_lumen_and_the_kind_of_its_vessel(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    tables, made, _, found = of_kinds
    device = made.preset
    _, segments, _ = tables
    start, end = ends_on_picture(tables, device)
    lumen = 2000.0 * segments["radius"].to_numpy()
    kind = segments["kind"].to_numpy()
    shape = (device.export_pixels, device.export_pixels)

    for slab, depths in (("superficial", (20.0, 45.0, 48.0, 50.0)), ("deep", (150.0,))):
        nodes = tables[0]
        depth = 1000.0 * nodes["depth"].to_numpy()[segments["a"].to_numpy()]
        of_slab = np.isin(np.round(depth, 6), depths)
        lines = found[f"centreline_{slab}"]
        assert lines.dtype == np.float32 and one_pixel_wide(lines > 0)
        # every pixel of a line holds the axis of a piece of the slab and has the lumen
        # of the widest piece whose axis passes through it, and no piece is left out
        lines_follow_the_pieces(lines, start[of_slab], end[of_slab], lumen[of_slab])
        # so the lines of the slab are about as long as its vessels are
        true_mm = float(
            np.hypot(*((end - start)[of_slab] / 100.0).T)[
                (np.abs(start[of_slab] - 50.0) < 50.0).all(axis=1)
            ].sum()
        )
        assert 0.9 < om.line_length_px(lines > 0) / (100.0 * true_mm) < 1.1, slab
    assert set(np.unique(found["centreline_deep"]).tolist()) == {0.0, 6.0}
    # where two lines meet, the pixel is that of the wider vessel: the artery and the
    # vein cross in the middle of a pixel
    column, row = np.floor(on_picture(np.array(WIDE_VESSELS_CROSS), device)).astype(int)
    assert found["centreline_superficial"][row, column] == 52.0
    about = found["centreline_superficial"][row - 3 : row + 4, column - 3 : column + 4]
    assert set(about.ravel().tolist()) == {0.0, 40.0, 52.0}
    # the kinds stand on the lines of all vessels, those of the deep slab among them,
    # and where two lines meet the pixel has the kind of the wider vessel
    kinds = found["centreline_kind"]
    assert kinds.dtype == np.uint8 and one_pixel_wide(kinds > 0)
    assert set(np.unique(kinds).tolist()) == {0, ARTERY, VEIN, CAPILLARY}
    lines_follow_the_pieces(kinds.astype(float), start, end, kind.astype(float), rank=lumen)
    assert kinds[row, column] == VEIN
    assert (kinds > 0).sum() > (found["centreline_superficial"] > 0).sum()


def test_a_vessel_is_on_the_lines_of_the_slabs_that_its_lumen_reaches() -> None:
    """A capillary that sinks along its course from the superficial into the deep slab,
    and a vessel of 30 um whose lumen lies in both. A piece is on the lines of a slab
    when, at the A-scan of its middle, a depth cell of its lumen belongs to the slab:
    worked out by the tests for every piece from its depth and its radius."""
    device = small()
    sinking = vessel((0.0, 0.2), 0.0, 6.0, 102.0, sinks_um_per_mm=60.0)
    in_both = vessel((0.0, -0.2), 0.0, 30.0, 100.0, kind=VEIN)
    tables = network([sinking, in_both])
    nodes, segments, _ = tables
    made = build_scene(*tables, FLAT, device)
    found = labels(made, acquire(made, 0, QUIET), policies=False)

    reaches = reaches_by_hand(tables)
    start, end = ends_on_picture(tables, device)
    shape = (device.export_pixels, device.export_pixels)
    lumen = 2000.0 * segments["radius"].to_numpy()
    for slab, of_slab in reaches.items():
        assert 100 < of_slab.sum() < len(segments), slab
        lines_follow_the_pieces(
            found[f"centreline_{slab}"], start[of_slab], end[of_slab], lumen[of_slab]
        )
    # the vein is on the lines of both slabs, along the whole picture
    row = round(float(on_picture(np.array([0.0, -0.2]), device)[1]))
    for slab in ("superficial", "deep", "all"):
        assert (
            (found[f"centreline_{slab}"][row - 1 : row + 1] == 30.0).any(axis=0).all()
        ), slab
    # the capillary changes slabs where its lumen does: left of the picture it is 72 um
    # deep and right of it 132 um
    upper = found["centreline_superficial"][:40] == 6.0
    lower = found["centreline_deep"][:40] == 6.0
    assert upper[:, :40].any(axis=0).all() and not upper[:, 60:].any()
    assert lower[:, 60:].any(axis=0).all() and not lower[:, :40].any()
    assert (upper | lower).any(axis=0).all() and (upper & lower).any()
    # as the lumen labels do
    assert (found["lumen_superficial"][:40, :40] > 0).any() and not found[
        "lumen_superficial"
    ][:40, 62:].any()


def test_no_vessel_is_on_a_line_of_a_slab_where_the_slab_has_no_depth_cell() -> None:
    """A slab of one's own whose two bounds cross in the field, as the tissue between the two
    single slabs of the matched preset does beside the nerve head: its top sinks from left to
    right and passes its bottom in the right third of the picture. Beyond that place no depth
    cell belongs to it, which the test counts from the two bounds by itself. Two level
    arterioles run through the field, one through the slab in the left half of the picture and
    one at the depth at which the bounds cross, whose lumen lies about the top of the slab all
    the way to the right. The label of the centre lines, and that of a policy that does not ask
    whether the slab shows a vessel, mark neither where the slab holds no cell, but for the end
    of a line that comes from the A-scan beside. So does the label of the lumen, which is made
    of the cells."""
    x = np.linspace(-1.0, 1.0, 81)
    depths: dict[str, Any] = {
        name: np.full((81, 81), float(depth)) for name, depth in FLAT_DEPTHS_UM.items()
    }
    depths["IPL_INL"] = np.broadcast_to(136.0 + 60.0 * x, (81, 81))
    surfaces = Surfaces(depths, x, x)
    # 18 um above the sloped border, and 15 um above a level one that lies at 140 um
    between = SlabRule(("IPL_INL", -18.0), ("ZEISS_IPL", -15.0), removal=False, gain=1.0)
    usual = small()
    device = dataclasses.replace(usual, slabs={**usual.slabs, "between": between})
    a_scan = -0.495 + 0.01 * np.arange(100)
    centres = CELL_UM * (np.arange(80) + 0.5)
    holds = (centres[:, None] >= 118.0 + 60.0 * a_scan) & (centres < 125.0)[:, None]
    cells = holds.sum(axis=0)
    empty = np.flatnonzero(cells == 0)
    assert 20 < len(empty) < 50 and empty[0] > 50 and (np.diff(empty) == 1).all()

    rows, lumen = {"through it": 25, "at the crossing": 75}, 24.0
    depth_um = {"through it": 100.0, "at the crossing": 128.0}
    tables = network(
        [
            vessel((0.0, 0.5 - (row + 0.5) / 100.0), 0.0, lumen, depth_um[name], kind=ARTERY)
            for name, row in rows.items()
        ]
    )
    made = build_scene(*tables, surfaces, device)
    policy = Policy("between", (ARTERY, VEIN, CAPILLARY), whole=False, seen=False)
    found = labels(made, acquire(made, 0, QUIET), policies={"policy_between": policy})

    for name, row in rows.items():
        highest, lowest = (depth_um[name] + side * lumen / 2 for side in (-1.0, 1.0))
        of_lumen = np.arange(math.floor(highest / CELL_UM), math.floor(lowest / CELL_UM) + 1)
        reaches = holds[of_lumen].any(axis=0)
        assert 20 < reaches.sum() < 80 and not reaches[empty].any(), name
        for label in ("centreline_between", "policy_between", "lumen_between"):
            marked = (found[label][row - 3 : row + 4] > 0).any(axis=0)
            assert marked[reaches].mean() > 0.95, (label, name)
            assert not marked[empty[2:]].any(), (label, name)
        # its lumen does lie on both sides of the top of the slab where no cell is held
        top = 118.0 + 60.0 * a_scan[empty]
        if name == "at the crossing":
            assert ((highest < top) & (top < lowest)).sum() > 10


# ----------------------------------------------------------------------------
# the avascular zone
# ----------------------------------------------------------------------------
# Radius of the ring of the zone tests, mm, and the lumen of its vessel, um.
RING_MM = 0.3
RING_LUMEN_UM = 8.0
# An outline that is no disc: a star of seven points about the fovea, mm.
STAR = np.column_stack(
    [
        np.where(np.arange(14) % 2 == 0, 0.31, 0.13)
        * np.cos(0.1 + math.pi * np.arange(14) / 7),
        np.where(np.arange(14) % 2 == 0, 0.31, 0.13)
        * np.sin(0.1 + math.pi * np.arange(14) / 7),
    ]
)


def ring_course(radius_mm: float, gap_mm: float = 0.0) -> np.ndarray:
    """The points of a ring about the origin: closed, or open by a gap of a given
    length at its right-most point."""
    half_gap = gap_mm / (2.0 * radius_mm)
    turn = np.linspace(half_gap, 2.0 * math.pi - half_gap, 400)
    return radius_mm * np.column_stack([np.cos(turn), np.sin(turn)])


def ring(gap_mm: float = 0.0, speed: float = 1.0, **described: Any) -> Tables:
    """A network of one capillary that runs round the fovea."""
    return courses(
        [course(ring_course(RING_MM, gap_mm), RING_LUMEN_UM, speed=speed)], **described
    )


def from_the_fovea(device: Preset) -> np.ndarray:
    """How far the centre of every pixel of the picture lies from the middle of the
    field, where the fovea of the test networks is, in pixels."""
    shape = (device.export_pixels, device.export_pixels)
    away = pixel_centres(shape) - on_picture(np.zeros(2), device)
    return np.hypot(away[..., 0], away[..., 1])


def fine_places(device: Preset) -> np.ndarray:
    """The centre of every fine pixel of the field of a preset about the origin, as
    (x, y) in mm: row 0 has the greatest y."""
    side = FINE_PER_A_SCAN * device.a_scans
    step = device.field_mm / side
    rows, columns = np.indices((side, side))
    x = -device.field_mm / 2 + (columns + 0.5) * step
    y = device.field_mm / 2 - (rows + 0.5) * step
    return np.stack([x, y], axis=-1)


def inside_polygon(places: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """Whether places (..., 2) lie inside a closed polygon: by the number of its sides
    that a ray from the place towards +x crosses."""
    x, y = places[..., 0, None], places[..., 1, None]
    x0, y0 = polygon[:, 0], polygon[:, 1]
    x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    spans = (y0 <= y) != (y1 <= y)
    rise = np.where(spans, y1 - y0, 1.0)
    crossed_at = x0 + (y - y0) * (x1 - x0) / rise
    return ((spans & (crossed_at > x)).sum(axis=-1) % 2).astype(bool)


def blocks_of(fine_map: np.ndarray) -> np.ndarray:
    """The mean of a map of the fine grid over the sixteen fine pixels of every A-scan."""
    side = fine_map.shape[0] // FINE_PER_A_SCAN
    return fine_map.reshape(side, FINE_PER_A_SCAN, side, FINE_PER_A_SCAN).mean(axis=(1, 3))


def test_the_zone_of_a_slab_is_the_inside_of_a_ring_less_its_lumen() -> None:
    device = small()
    made = build_scene(*ring(outline=STAR.tolist()), FLAT, device)
    found = labels(made, acquire(made, 0, QUIET), fine=True, policies=False)

    # the ring is free up to its lumen, which begins 296 um from the fovea
    inner_um = 1000.0 * RING_MM - RING_LUMEN_UM / 2
    away = from_the_fovea(device)
    zone = found["zone_superficial"]
    assert zone.dtype == bool
    assert zone[away <= inner_um / 10.0 - 1.0].all()
    assert not zone[away >= inner_um / 10.0 + 1.0].any()
    # on the fine grid within one of its pixels, of 2.5 um
    away_um = 1000.0 * np.hypot(*np.moveaxis(fine_places(device), -1, 0))
    fine = found["zone_superficial_fine"]
    assert fine.dtype == bool and fine[away_um <= inner_um - 2.5].all()
    assert not fine[away_um >= inner_um + 2.5].any()
    assert np.array_equal(zone, blocks_of(fine) >= 0.5)
    # the ring lies in the slab of all depths as well, and the deep slab has no vessel:
    # all of it is free, and all of it is zone but for the corners of the field, into
    # which no diamond reaches
    assert np.array_equal(found["zone_all"], zone)
    assert found["zone_deep"][1:-1, 1:-1].all() and found["zone_deep"].mean() > 0.999

    # the network's own outline of the zone is another thing: the inside of its polygon
    inside = inside_polygon(fine_places(device), STAR)
    assert found["zone_outline_fine"].dtype == bool
    assert np.array_equal(found["zone_outline_fine"], inside)
    assert np.array_equal(found["zone_outline"], blocks_of(inside) >= 0.5)
    assert 1000 < found["zone_outline"].sum() < 0.6 * zone.sum()
    assert (found["zone_outline"] != zone).sum() > 1000


def test_a_field_without_the_fovea_has_no_zone_and_a_network_without_an_outline_none(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    _, _, _, found = of_kinds
    # the five vessels leave the fovea free, and their network names no outline
    assert found["zone_superficial"][50, 50] and found["zone_visible_superficial"][50, 50]
    assert found["zone_outline"].dtype == bool and not found["zone_outline"].any()
    assert not found["zone_outline_fine"].any()

    device = small()
    made = build_scene(*ring(fovea=(0.9, 0.0), outline=STAR.tolist()), FLAT, device)
    elsewhere = labels(made, acquire(made, 0, QUIET), fine=True, policies=False)
    for slab in device.slabs:
        for name in (f"zone_{slab}", f"zone_visible_{slab}"):
            assert elsewhere[name].dtype == bool and not elsewhere[name].any(), name
            assert not elsewhere[f"{name}_fine"].any(), name
    # the outline does not ask where the fovea is
    assert elsewhere["zone_outline"].sum() > 1000


def test_the_zone_that_a_picture_shows() -> None:
    """The zone of a slab is geometry: what is free of lumen. The zone that a picture
    shows is what is free of the vessels that it shows, and an opening of less than 60
    um in their ring is closed by eye."""
    device = small()
    away = from_the_fovea(device)
    made = build_scene(*ring(gap_mm=0.05), FLAT, device)
    found = labels(made, acquire(made, 0, CORE), policies=False)

    # a gap of 50 um is wider than twice the 15 um that are taken from the edge of what
    # is free: the zone of the slab runs out through it, into the corners of the field
    assert found["zone_superficial"][50, 50] and found["zone_superficial"][3, 3]
    assert found["zone_superficial"].mean() > 0.9
    # the picture shows the ring wider than its lumen, and its zone ends there
    shown = found["zone_visible_superficial"]
    assert shown.dtype == bool and shown[away <= 27.0].all() and not shown[away >= 31.0].any()
    assert not (shown & found["visible_superficial"]).any()
    assert (found["visible_superficial"] & (np.abs(away - 30.0) < 1.0)).sum() > 150

    # a ring whose blood is at rest is in no picture: all that the picture shows is
    # free and is zone, but for the corners of the field, into which no diamond of 30
    # um reaches; the zone of the slab is the inside of the ring as before
    made = build_scene(*ring(speed=0.0), FLAT, device)
    found = labels(made, acquire(made, 0, CORE), policies=False)
    assert not found["visible_superficial"].any()
    assert found["zone_visible_superficial"][3:-3, 3:-3].all()
    assert found["zone_visible_superficial"].mean() > 0.997
    assert found["zone_superficial"][away <= 28.0].all()
    assert not found["zone_superficial"][away >= 31.0].any()


# ----------------------------------------------------------------------------
# what a grader of the picture would draw
# ----------------------------------------------------------------------------
def one_grey_level(device: Preset, shot: Shot) -> float:
    """One grey level above the black of a shot, in units of V before its display
    gain: the level below which no vessel is drawn in a scan without static noise."""
    settings = shot.record["acquisition"]
    black = device.display.black + settings["black_shift"]
    return (black + (shot.record["white"] - black) / 255.0) / settings["display_gain"]


def half_height_of_the_picture(
    picture_v: np.ndarray, start: np.ndarray, end: np.ndarray, level_v: np.ndarray | float
) -> np.ndarray:
    """The rule of what is drawn, read from a noise-free picture itself.

    The ridge of a pixel is the picture at the pixel that holds the nearest point of an
    axis of the pieces given (their ends on the grid of the picture). A pixel is drawn
    where its ridge stands at the level or above and the pixel itself at the level and
    at half of its ridge or more."""
    shares = np.linspace(0.0, 1.0, 9)[:, None, None]
    points = (start[None] + shares * (end - start)[None]).reshape(-1, 2)
    _, nearest = cKDTree(points).query(pixel_centres(picture_v.shape).reshape(-1, 2))
    most = np.array(picture_v.shape[::-1]) - 1
    held = np.clip(np.floor(points[nearest]).astype(int), 0, most)
    ridge = picture_v[held[:, 1], held[:, 0]].reshape(picture_v.shape)
    return (ridge >= level_v) & (picture_v >= np.maximum(level_v, 0.5 * ridge))


def dice(one: np.ndarray, other: np.ndarray) -> float:
    """Twice the pixels that two masks share over the pixels of both."""
    return 2.0 * float((one & other).sum()) / float(one.sum() + other.sum())


def test_a_quiet_shot_is_drawn_where_its_picture_stands_at_half_of_the_ridge(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    """A scan without speckle and noise shows what is expected of it, so its own
    picture says what is drawn: the label is made on the fine grid from the cells of
    the scene, and the picture is read here on its own grid, which differ by pixels at
    the edge of a vessel."""
    tables, made, shot, found = of_kinds
    device = made.preset
    start, end = ends_on_picture(tables, device)
    level = one_grey_level(device, shot)
    assert level == pytest.approx(device.display.white / 255.0)
    for slab, of_slab in reaches_by_hand(tables).items():
        picture = shot.linear[slab]
        drawn = found[f"visible_{slab}"]
        by_hand = half_height_of_the_picture(picture, start[of_slab], end[of_slab], level)
        assert drawn.dtype == bool and dice(drawn, by_hand) > 0.93, slab
        assert (drawn & ~by_hand).sum() < 0.12 * drawn.sum(), slab
        assert (by_hand & ~drawn).sum() < 0.03 * drawn.sum(), slab
        assert np.array_equal(drawn, blocks_of(found[f"visible_{slab}_fine"]) >= 0.5)
        # nothing is drawn where the picture shows nothing, and the ridge of every
        # vessel that the picture shows is drawn
        assert picture[drawn].min() > level
        ridges = (found[f"centreline_{slab}"] > 0) & (picture >= 0.3 * picture.max())
        assert ridges.sum() > 80 and drawn[ridges].mean() > 0.95, slab
    # a vessel is drawn about as wide as its picture is at half height: the artery of
    # 40 um, which crosses the rows of the picture, over 4 to 5 pixels of a row, in the
    # rows where no other vessel is near it
    rows = np.arange(60, 77)
    widths = (found["visible_kind_superficial"][rows] == ARTERY).sum(axis=1)
    by_picture = np.array(
        [
            (
                shot.linear["superficial"][row, :40]
                >= 0.5 * shot.linear["superficial"][row, :40].max()
            ).sum()
            for row in rows
        ]
    )
    assert 3.9 < widths.mean() < 5.1 and abs(widths.mean() - by_picture.mean()) < 0.3


def test_a_scan_of_one_volume_draws_the_vessel_across_its_fast_axis_wider() -> None:
    """The beam of a scan is smeared along its fast axis, which is x in the first
    volume and y in the second. Two capillaries, one along x and one along y, each on
    the border between two A-scans: a scan of both volumes shows and draws them alike,
    and a scan of the first alone draws the one along y wider, across which its beam is
    smeared, as its picture shows that one brighter 5 um beside its axis."""
    tables = network(
        [
            vessel((0.0, 0.25), 0.0, 6.5, 50.0, speed=2.0),
            vessel((0.25, 0.0), 90.0, 6.5, 50.0, speed=2.0),
        ]
    )
    widths, ridges = {}, {}
    for volumes in (1, 2):
        made = build_scene(*tables, FLAT, small(volumes=volumes))
        shot = acquire(made, 0, QUIET)
        found = labels(made, shot, ["superficial"], fine=True, policies=False)
        drawn, picture = found["visible_superficial_fine"], shot.linear["superficial"]
        widths[volumes] = (
            float(drawn[60:140, 40:240].sum(axis=0).mean()),
            float(drawn[160:360, 260:340].sum(axis=1).mean()),
        )
        ridges[volumes] = (
            float(picture[20:30, 10:60].max(axis=0).mean()),
            float(picture[40:90, 70:80].max(axis=1).mean()),
        )
    along_x, along_y = 0, 1
    assert widths[2][along_x] == widths[2][along_y] > 6.0
    assert ridges[2][along_x] == pytest.approx(ridges[2][along_y], rel=1e-4)
    assert widths[1][along_y] >= widths[1][along_x] + 1.0
    assert ridges[1][along_y] > 1.01 * ridges[1][along_x]


def sinking_layers(meta: dict[str, Any], um_per_mm: float) -> Surfaces:
    """The layers of the flat retina of the helpers, sinking towards positive x by so
    many um per mm under an inner surface that stays where it is: from a layer grid
    over field and margin of a network, as the exchange format holds it."""
    half = meta["field"]["side"] / 2 + meta["field"]["margin"]
    steps = math.ceil(round(2 * half / interchange.GRID_STEP, 6))
    grid: dict[str, np.ndarray] = {}
    for axis, centre in zip("xy", meta["field"]["centre"]):
        grid[axis] = centre - half + interchange.GRID_STEP * np.arange(steps + 1)
    x_of_every_point = np.meshgrid(grid["x"], grid["y"])[0]
    for surface, array in zip(SURFACES, interchange.SURFACES):
        sunk_um = (0.0 if surface == "ILM" else um_per_mm) * x_of_every_point
        grid[array] = ((FLAT_DEPTHS_UM[surface] + sunk_um) / 1000.0).astype(np.float32)
    return from_layer_grid(grid)


def test_a_slab_between_layers_that_sink_has_its_labels_where_its_picture_has_a_vessel() -> (
    None
):
    """The layers sink by 60 um over the field, from left to right. A level capillary
    100 um deep lies below the superficial slab at the left of the picture and in it at
    the right, and an artery of 30 um beside it in both slabs over most of the field:
    the cells of a slab are those of each A-scan, in the labels as in the picture."""
    device = small()
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 6.5, 100.0, speed=1.0),
            vessel((0.0, -0.2), 0.0, 30.0, 96.0, kind=ARTERY, speed=5.0),
        ]
    )
    made = build_scene(*tables, sinking_layers(tables[2], 60.0), device)
    bottom = made.slabs["superficial"].bottom_um
    assert bottom[50, 0] == pytest.approx(72.3, abs=0.1) and np.ptp(bottom[:, 99]) < 1e-6
    assert bottom[50, 99] == pytest.approx(131.7, abs=0.1)
    shot = acquire(made, 0, QUIET)
    found = labels(made, shot, policies=False)

    start, end = ends_on_picture(tables, device)
    level = one_grey_level(device, shot)
    for slab in ("superficial", "deep"):
        by_hand = half_height_of_the_picture(shot.linear[slab], start, end, level)
        assert by_hand.sum() > 300 and dice(found[f"visible_{slab}"], by_hand) > 0.9, slab
    # the capillary runs along row 30 of the picture: its lumen is in the superficial
    # slab right of column 42 and in the deep slab left of column 51
    for name, least in (("visible", True), ("lumen", 0.0), ("centreline", 0.0)):
        upper = found[f"{name}_superficial"][25:35] > 0
        lower = found[f"{name}_deep"][25:35] > 0
        assert upper[:, 53:].any(axis=0).all() and not upper[:, :40].any(), name
        assert lower[:, :40].any(axis=0).all() and not lower[:, 53:].any(), name
    assert (found["lumen_superficial"][25:35, 44:50] > 0).any(axis=0).all()
    assert (found["lumen_deep"][25:35, 44:50] > 0).any(axis=0).all()
    # the artery along row 70, whose lumen lies 81 to 111 um deep, reaches the
    # superficial slab right of column 18 and the deep slab left of column 67
    upper, lower = (
        found[f"centreline_{slab}"][65:75] == 30.0 for slab in ("superficial", "deep")
    )
    assert upper[:, 20:].any(axis=0).all() and not upper[:, :16].any()
    assert lower[:, :65].any(axis=0).all() and not lower[:, 70:].any()
    assert (found["centreline_all"][65:75] == 30.0).any(axis=0).all()


def test_a_vessel_between_two_slabs_is_in_the_labels_of_neither() -> None:
    """Three level arterioles lie above the place at which the superficial slab ends,
    between that and the place at which the deep one begins, and below both. The label of
    the lumen, that of the centre lines and that of what the scan can show have the one
    between in neither of the two slabs, as the pictures have it, and in the slabs that
    reach over it; its kind and its calibre are in the labels that know no slab. The cells
    above the deep slab hold both vessels above its top and those of the superficial slab
    one of them: they are two runs of cells, each with maps of its own."""
    device = with_tissue_between(small("plex_3mm"))
    rows = {"higher": 20, "between": 50, "deeper": 80}
    depths_um = {"higher": 45.0, "between": 105.0, "deeper": 150.0}
    tables = network(
        [
            vessel((0.0, 0.5 - (row + 0.5) / 100.0), 0.0, 14.0, depths_um[name], kind=ARTERY)
            for name, row in rows.items()
        ]
    )
    made = build_scene(*tables, FLAT, device)

    found = labels(made, acquire(made, 3, Acquisition(motion=0.0)), policies=False)

    seen = {"superficial": ["higher"], "deep": ["deeper"], "all": [*rows], "retina": [*rows]}
    for slab, held in seen.items():
        for label in ("lumen", "visible", "centreline"):
            for name, row in rows.items():
                marked = found[f"{label}_{slab}"][row] > 0
                assert marked.all() == marked.any() == (name in held), (label, slab, name)
    for row in rows.values():
        assert (found["lumen_artery"][row] > 0.5).all() and (found["calibre"][row] > 13).all()

    kept = made.cached(device.beam_fwhm_um, ("labels: what the A-scans see", 0), dict)
    above, superficial = kept["above", "deep"][0], kept["superficial"][0]
    assert above is not superficial
    # the fine row through the axis of a vessel, 32 rows from the edge of the fine grid
    at = {name: 32 + 4 * row + 2 for name, row in rows.items()}
    assert [bool(above[at[name], 40:-40].all()) for name in rows] == [True, True, False]
    assert [bool(superficial[at[name], 40:-40].all()) for name in rows] == [
        True,
        False,
        False,
    ]


def test_without_inner_layers_the_superficial_labels_hold_no_vessel_of_the_tissue() -> None:
    """Where the layers above the border by which the superficial slab ends are missing, the
    slab has no thickness. Its labels hold of an artery that rises above the inner surface
    what stands above it, and nothing of a capillary in the tissue, which is in the labels
    of the slabs that reach over it. The deep slab begins below both."""
    missing = {"NFL_GCL": 0.0, "GCL_IPL": 0.0, "IPL_INL": 2.0, "INL_OPL": 4.0}
    tables = network(
        [
            vessel((0.0, 0.295), 0.0, 30.0, 4.0, kind=ARTERY),
            vessel((0.0, -0.005), 0.0, 6.5, 40.0),
        ]
    )
    device = with_tissue_between(small("plex_3mm"))
    made = build_scene(*tables, flat({**FLAT_DEPTHS_UM, **missing}), device)

    found = labels(made, acquire(made, 3, Acquisition(motion=0.0)), policies=False)

    for label in ("lumen", "visible"):
        in_the_rows = {
            slab: [bool((found[f"{label}_{slab}"][row] > 0).all()) for row in (20, 50)]
            for slab in device.slabs
        }
        assert in_the_rows == {
            "superficial": [True, False],
            "deep": [False, False],
            "all": [True, True],
            "retina": [True, True],
        }, label
        assert not found[f"{label}_deep"].any()
        assert not found[f"{label}_superficial"][40:].any()


def seen_on_the_whole_grid(
    made: Scene, beam_um: float, volume: int
) -> tuple[dict[Any, np.ndarray], dict[Any, np.ndarray], int, int]:
    """What the A-scans of one volume of a scan without a displacement see at every
    fine pixel of the grid of a scene, worked out the long way: for every run of depth
    cells two maps of the whole fine grid say where the run begins and where it ends,
    each fine pixel with the numbers of its A-scan and, beyond the field, with those
    of the nearest one, and a cell is asked of them fine pixel by fine pixel.

    For every slab, and under ("above", slab) for the cells above a slab that does
    not begin at the inner surface, the largest noise-free signal over the cells that
    are seen and the looks that are seen in them. With them two counts: the pairs of a
    cell and a run in which the run holds the cell at some fine pixels and not at
    others, and the fine pixels at which something is seen in such a cell where the
    run does not hold it."""
    grid, device = made.grid, made.preset
    across, along = beam_sigmas_px(device, beam_um)
    sigma = (across, along) if FAST_AXES[volume] == "x" else (along, across)
    of_a_scan = np.ones((FINE_PER_A_SCAN, FINE_PER_A_SCAN), dtype=np.int64)

    def on_the_grid(a_scan_map: np.ndarray) -> np.ndarray:
        return np.kron(np.pad(a_scan_map, A_SCANS_BEYOND, mode="edge"), of_a_scan)

    runs: dict[Any, tuple[np.ndarray, np.ndarray]] = {}
    for name, slab in made.slabs.items():
        runs[name] = (on_the_grid(slab.first), on_the_grid(slab.end))
        if device.slabs[name].top[0] != "ILM":
            runs["above", name] = (np.full(grid.shape, grid.k_top), on_the_grid(slab.first))
    signal = {part: np.zeros(grid.shape, dtype=np.float32) for part in runs}
    looks = {part: np.zeros(grid.shape, dtype=np.float32) for part in runs}
    above = np.zeros(grid.shape)
    cut, cut_away = 0, 0
    for k in (grid.k_top + np.flatnonzero(made.occupied)).tolist():
        of_cell, under_beam, weighted = cell_under_beam(made.cell(k), sigma, device.overlap_b)
        of_lumen = np.zeros_like(weighted)
        np.divide(weighted, under_beam, out=of_lumen, where=under_beam > 1e-6)
        seen = looks_seen(under_beam, of_lumen, above, device.looks_max)
        above += under_beam.astype(np.float64) * of_lumen
        for part, (first, end) in runs.items():
            inside = (first <= k) & (k < end)
            if inside.any() and not inside.all():
                cut += 1
                cut_away += int(((seen > 0) & ~inside).sum())
            picked = (seen > 0) & inside
            signal[part] = np.maximum(signal[part], np.where(picked, of_cell, 0.0))
            looks[part] += np.where(picked, seen, 0.0)
    for part in runs:
        np.minimum(looks[part], device.looks_max, out=looks[part])
    return signal, looks, cut, cut_away


@pytest.mark.parametrize(
    "name, apart", [("plex_3mm", False), ("angiovue_6mm_hd", False), ("plex_3mm", True)]
)
def test_under_surfaces_that_are_not_level_an_a_scan_sees_a_cell_in_the_slabs_of_its_place(
    name: str, apart: bool
) -> None:
    """Under surfaces that are not level a slab holds a depth cell at some A-scans and
    not at others, and what the A-scans of a volume see of the slab is cut there by
    the cells that the slab has at each of them. The labels ask that of the A-scans
    and lay the answer on the fine grid for the cell at hand. Held on the eye in
    depth, whose eleven surfaces are sloped and warped, for every volume of a device
    and under two beams: the two maps of every slab and of the cells above it are, to
    the last bit, those of the long way round, in which every fine pixel is asked
    where a run of cells begins and ends. The cut is no formality there: six pairs of
    a cell with lumen and a run or more are cut, and an A-scan sees lumen on the far
    side of a cut at more than a hundred thousand fine pixels. One device has tissue
    between its two single slabs, which the cells above the deep slab hold."""
    nodes, segments, meta, layer_grid = eye_in_depth()
    device = with_tissue_between(small(name)) if apart else small(name)
    made = build_scene(nodes, segments, meta, from_layer_grid(layer_grid), device)
    assert any(np.ptp(slab.first) > 0 or np.ptp(slab.end) > 0 for slab in made.slabs.values())
    for beam_um in (device.beam_fwhm_um, math.hypot(device.beam_fwhm_um, 12.0)):
        for volume in range(device.volumes):
            with np.errstate(under="ignore"):
                found = lb._seen(made, beam_um, volume)
                signal, looks, cut, cut_away = seen_on_the_whole_grid(made, beam_um, volume)
            assert set(found) == set(signal) and ("above", "deep") in found
            assert cut >= 6 and cut_away > 100_000, (beam_um, volume, cut, cut_away)
            for part, (of_signal, of_looks) in found.items():
                assert of_signal.shape == made.grid.shape and of_signal.dtype == np.float32
                assert np.array_equal(of_signal, signal[part]), (beam_um, volume, part)
                assert np.array_equal(of_looks, looks[part]), (beam_um, volume, part)
                assert of_signal.any() and of_looks.any(), (beam_um, volume, part)


@pytest.mark.parametrize(
    "forms",
    [{}, {"look_law": "weibull", "speckle_pairs": 3, "looks_rule": "at_least_one"}],
    ids=["as the preset has them", "the Weibull law, three pairs, at least one look"],
)
def test_the_expected_picture_is_the_mean_of_the_pictures(
    eye: Tables, forms: dict[str, Any]
) -> None:
    """With speckle a picture is one draw, and what is expected of it is the signal
    times the gain of the largest of the looks that an A-scan sees. A policy that marks
    from a grey level on shows that expectation through the door: at four grey levels
    it marks what the mean of 16 pictures of the scene has from that level on. The gain
    of the looks is in it: a capillary has few looks and stands far lower in the mean
    than in a scan without speckle, which has twice as much above grey 100."""
    device = small(**forms)
    assert (device.look_law, device.looks_rule) == (
        forms.get("look_law", "lognormal"),
        forms.get("looks_rule", "plus_one"),
    )
    made = build_scene(*eye, FLAT, device)
    shots = [acquire(made, seed, CORE, ["superficial"]) for seed in range(16)]
    with np.errstate(under="ignore"):
        mean = np.mean([shot.linear["superficial"] for shot in shots], axis=0)
    display, white = device.display, shots[0].record["white"]
    grey = grey_levels(mean, display.black, white, display.gamma, display.levels)
    quiet = acquire(made, 0, QUIET, ["superficial"]).linear["superficial"]
    grey_of_quiet = grey_levels(quiet, display.black, white, display.gamma, display.levels)

    marked = {}
    for cut in (30.0, 60.0, 100.0, 150.0):
        record = Policy(
            slab="superficial",
            kinds=(1, 2, 3),
            whole=False,
            seen=False,
            draw="expected",
            grey=cut,
        )
        marked[cut] = labels(made, shots[0], policies={"from_a_grey": record})["from_a_grey"]
        assert dice(marked[cut], grey >= cut) > 0.9, cut
        assert 0.95 < marked[cut].sum() / (grey >= cut).sum() < 1.15, cut
    assert marked[30.0].sum() > 3 * marked[100.0].sum() > 3 * marked[150.0].sum() > 2000
    assert (grey_of_quiet >= 100.0).sum() > 1.8 * marked[100.0].sum()
    assert dice(marked[100.0], grey_of_quiet >= 100.0) < 0.75


def test_the_gain_of_the_looks_is_tabled_as_far_as_a_scan_sees_looks(
    monkeypatch: pytest.MonkeyPatch,
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    """The gain of the looks is read from a table at steps of 0.05 looks. For a preset
    that sees a few looks the table ends there. One that sees ten million has no table of
    two hundred million entries: it ends at the looks of its deepest vessel. And one
    that sees every look has no unit for a scan with speckle, which is refused."""
    tables, made, _, _ = of_kinds
    tabled_up_to = []
    table_of = lb._gain_table

    def recorded(cv: float, law: str, pairs: int, looks_max: float) -> Any:
        tabled_up_to.append(looks_max)
        return table_of(cv, law, pairs, looks_max)

    monkeypatch.setattr(lb, "_gain_table", recorded)
    labels(made, acquire(made, 0, CORE), ["superficial"], policies=False)
    sees = made.preset.looks_max
    assert sees == UNDER_NOTICE[made.preset.name]["looks_max"] and set(tabled_up_to) == {sees}

    tabled_up_to.clear()
    seeing_all = build_scene(*tables, FLAT, small(looks_max=1e7))
    found = labels(seeing_all, acquire(seeing_all, 0, CORE), ["superficial"], policies=False)
    assert len(set(tabled_up_to)) == 1 and 16.0 <= tabled_up_to[0] <= 64.0
    assert (
        tabled_up_to[0] == int(tabled_up_to[0]) and found["visible_superficial"].sum() > 800
    )

    tabled_up_to.clear()
    endless = build_scene(*tables, FLAT, small(looks_max=math.inf))
    quiet = acquire(endless, 0, QUIET)
    drawn = labels(endless, quiet, ["superficial"], policies=False)["visible_superficial"]
    assert drawn.sum() > 800 and not tabled_up_to
    with pytest.raises(ValueError, match="looks_max = inf looks.*no unit V"):
        labels(endless, with_settings(quiet, speckle=1.0), ["superficial"])


def test_a_vessel_under_the_level_is_not_drawn_and_none_is_drawn_below_it(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    """The black of a display is the level in a scan without static noise: one grey
    level above it. The ridge of the capillary of the superficial slab stands at 0.62
    V and those of the artery and of the vein at 1 V."""
    tables, made, _, found = of_kinds
    device = made.preset
    start, end = ends_on_picture(tables, device)
    of_slab = reaches_by_hand(tables)["superficial"]
    before = found["visible_superficial"]
    kinds_left = {}
    for shift in (0.2, 0.5, 0.9):
        shot = acquire(made, 0, dataclasses.replace(QUIET, black_shift=shift))
        level = one_grey_level(device, shot)
        assert level == pytest.approx(shift + (device.display.white - shift) / 255.0)
        at_shift = labels(made, shot, ["superficial"], policies=False)
        drawn = at_shift["visible_superficial"]
        picture = shot.linear["superficial"]
        by_hand = half_height_of_the_picture(picture, start[of_slab], end[of_slab], level)
        assert dice(drawn, by_hand) > 0.93, shift
        # what a higher level leaves was drawn under the lower one, and nothing that is
        # drawn lies far below the level
        assert not (drawn & ~before).any() and drawn.sum() < before.sum()
        assert picture[drawn].min() > 0.85 * level
        before = drawn
        kinds_left[shift] = set(np.unique(at_shift["visible_kind_superficial"]).tolist())
    # at 0.5 V the capillary is drawn narrower than at half its height, at 0.9 V it is
    # gone and the wide vessels are narrower
    assert kinds_left == {
        0.2: {0, ARTERY, VEIN, CAPILLARY},
        0.5: {0, ARTERY, VEIN, CAPILLARY},
        0.9: {0, ARTERY, VEIN},
    }
    assert 500 < before.sum() < 0.65 * found["visible_superficial"].sum()

    # a display without a gain shows nothing, and nothing is drawn
    dark = acquire(made, 0, dataclasses.replace(QUIET, display_gain=0.0))
    assert not labels(made, dark, ["superficial"], policies=False)[
        "visible_superficial"
    ].any()


def test_a_drawn_pixel_has_the_kind_of_the_vessel_that_holds_it(
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
    scene_of_eye: Scene,
    labels_of_eye: dict[str, np.ndarray],
) -> None:
    _, _, _, found = of_kinds
    for slab in ("superficial", "deep", "all"):
        kinds, drawn = found[f"visible_kind_{slab}"], found[f"visible_{slab}"]
        assert kinds.dtype == np.uint8 and np.array_equal(kinds > 0, drawn)
    assert set(np.unique(found["visible_kind_deep"]).tolist()) == {0, CAPILLARY}

    def of_the_kinds(found: dict[str, np.ndarray], slab: str) -> dict[int, np.ndarray]:
        """The kinds of the drawn pixels of a slab that lie over the lumen of an
        artery alone, of a vein alone, and two pixels and more from both."""
        drawn = found[f"visible_{slab}"]
        artery, vein = found["lumen_artery"], found["lumen_vein"]
        wide = ndimage.binary_dilation((artery > 0) | (vein > 0), iterations=2)
        places = {
            ARTERY: (artery >= 0.5) & (vein == 0),
            VEIN: (vein >= 0.5) & (artery == 0),
            CAPILLARY: ~wide,
        }
        return {
            kind: found[f"visible_kind_{slab}"][drawn & place]
            for kind, place in places.items()
        }

    # the lines of two capillaries pass over the artery and over the vein: a pixel in a
    # wide lumen is that of the wide vessel all the same
    for kind, kinds in of_the_kinds(found, "superficial").items():
        assert len(kinds) > 150 and (kinds == kind).all(), kind
    # and so in the little eye, where the meshes of two beds cross an artery and a vein
    assert scene_of_eye.counts["segments_in_field"] > 3000
    for slab in ("superficial", "all"):
        for kind, kinds in of_the_kinds(labels_of_eye, slab).items():
            assert len(kinds) > 300 and (kinds == kind).mean() >= 0.99, (slab, kind)


# ----------------------------------------------------------------------------
# what the labels ask of the composition of a picture
# ----------------------------------------------------------------------------
def test_the_labels_ask_the_composition_for_the_noise_level_and_for_the_tails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What the labels ask of the composition of a picture, and what they make of its answers,
    held against a stand-in that has the signatures of the composition and answers of the
    test's own: the level of the static noise at every A-scan, below which no vessel is drawn,
    the weight of a tail, with which the removal of projections takes a vessel that lies under
    another out of the label of the deep slab, what lies above that slab, as its removal goes
    by it, and what the reflectance of the scan leaves of the flow, without which no vessel is
    drawn either. The record of the shot is that of a quiet scan with the two settings written
    into it, so that nothing but the planted answers differs."""
    device = small()
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 8.0, 50.0, speed=2.0),
            vessel((0.0, 0.2), 0.0, 6.0, 150.0, speed=0.8, bed=3),
            vessel((0.0, -0.2), 0.0, 6.0, 150.0, speed=0.8, bed=3),
            vessel((0.0, -0.35), 0.0, 8.0, 50.0, speed=2.0),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    shot = acquire(made, 0, QUIET)
    without = labels(made, shot, policies=False)
    top = np.arange(device.a_scans)[:, None] < device.a_scans // 2
    left = np.arange(device.a_scans)[None, :] < device.a_scans // 2
    in_a_corner = ~top & (np.arange(device.a_scans)[None, :] >= 80)
    for name, rows in (("visible_superficial", (30, 85)), ("visible_deep", (30, 70))):
        assert all(without[name][row - 1 : row + 1].any(axis=0).all() for row in rows), name

    asked: list[tuple[Any, ...]] = []
    above_every_ridge = 1.2 * float(shot.linear["superficial"].max())
    shape = (device.a_scans, device.a_scans)

    def noise_gain(log10_reflectance: np.ndarray) -> np.ndarray:
        asked.append(("noise_gain", log10_reflectance))
        return np.full(shape, 1.5)

    def static_noise(
        scene: Scene,
        fields: Sequence[np.ndarray],
        slab: str,
        unit: float,
        gain: np.ndarray,
        background: float,
    ) -> np.ndarray:
        asked.append(("static_noise", scene, fields, slab, unit, gain, background))
        if slab != "superficial":
            return np.zeros(shape)
        return np.where(top, above_every_ridge, 0.0) * np.ones(shape)

    def tail_weights(
        scene: Scene, slab: str, shifts: np.ndarray | None = None
    ) -> np.ndarray | float:
        asked.append(("tail_weights", scene, slab, shifts))
        return np.where(left, 4.0, 0.5) * np.ones(shape)

    def flow_factor(
        log10_reflectance: np.ndarray, signal: float, flow_coupling: float
    ) -> np.ndarray:
        asked.append(("flow_factor", log10_reflectance, signal, flow_coupling))
        return np.where(in_a_corner, 0.0, 1.0)

    def above_about(above: np.ndarray, reach_um: float, pitch_um: float) -> np.ndarray:
        asked.append(("above_about", above, reach_um, pitch_um))
        return above

    stand_in = types.ModuleType("vivarium_eye_vessels.octa.compose")
    for function in (noise_gain, static_noise, tail_weights, flow_factor, above_about):
        setattr(stand_in, function.__name__, function)
        # each stands for the function of that name, argument by argument
        of_the_composition = inspect.signature(getattr(lb.compose, function.__name__))
        assert list(inspect.signature(function).parameters) == list(
            of_the_composition.parameters
        )
    assert lb.compose.__name__ == stand_in.__name__
    monkeypatch.setattr(lb, "compose", stand_in)

    found = labels(made, with_settings(shot, background=0.8, tails=1.0), policies=False)

    # the level of the noise: asked once for each slab, with constants in the place of
    # the random fields, in units of V, for the reflectance and the setting of the scan
    gains = [call for call in asked if call[0] == "noise_gain"]
    levels = [call for call in asked if call[0] == "static_noise"]
    assert [call[3] for call in levels] == list(device.slabs)
    assert all(call[1] is shot.record["reflectance_log10"] for call in gains)
    for _, scene, fields, _, unit, gain, background in levels:
        assert scene is made and (unit, background) == (1.0, 0.8)
        assert len(fields) == len(made.zones) == 2
        assert all(field.shape == shape and (field == 0.975).all() for field in fields)
        assert gain.shape == shape and (gain == 1.5).all()
    # no vessel of the superficial slab is drawn where the level stands above its
    # ridge, and where it does not, the label is that of the scan without noise
    drawn = found["visible_superficial"]
    assert not drawn[:50].any() and np.array_equal(
        drawn[50:, :76], without["visible_superficial"][50:, :76]
    )
    assert not found["visible_kind_superficial"][:50].any()

    # what the reflectance leaves of the flow: asked once, for the reflectance of the
    # record, the level of the scan and the coupling of the device. Where nothing is
    # left no vessel is drawn, in either slab, as far as the smoothing of the picture
    # does not reach from where the flow is whole
    (of_flow,) = [call for call in asked if call[0] == "flow_factor"]
    assert of_flow[1] is shot.record["reflectance_log10"]
    assert of_flow[2:] == (0.0, device.flow_coupling)
    for name in ("visible_superficial", "visible_deep"):
        assert without[name][50:, 84:].sum() > 30, name
        assert not found[name][50:, 84:].any(), name

    # the weight of a tail: asked for the slab from which projections are removed, for
    # a scan whose B-scans are not displaced
    tails = [call for call in asked if call[0] == "tail_weights"]
    assert len(tails) == 1 and tails[0][1] is made and tails[0][2:] == ("deep", None)
    # the deep vessel under the superficial one is taken for its projection where the
    # tail is heavy, and is drawn where it is light; the one that lies alone is drawn
    deep = found["visible_deep"]
    assert not deep[25:35, :48].any() and deep[29:31, 52:].any(axis=0).all()
    assert np.array_equal(deep[50:, :76], without["visible_deep"][50:, :76])
    assert np.array_equal(deep[:50, 52:], without["visible_deep"][:50, 52:])
    # what lies above that slab, by which its removal goes: a map of the whole field and the
    # distance between two of its places, with the reach of the preset, which has none
    for _, above, reach_um, pitch_um in (call for call in asked if call[0] == "above_about"):
        assert reach_um == 0.0 and above.shape[0] * pitch_um == 1000.0 * device.field_mm
        assert 0.0 < above[:, :200].max() < 2.0
    # nothing of this changes a label that is geometry
    for name in ("lumen_deep", "centreline_deep", "zone_deep", "calibre"):
        assert np.array_equal(found[name], without[name]), name


# ----------------------------------------------------------------------------
# what the labels expect is what many scans show in the mean
# ----------------------------------------------------------------------------
# A scan of which nothing but the speckle is another from seed to seed.
SPECKLE_ALONE = Acquisition(background=0.0, motion=0.0)
BOTH = ("superficial", "deep")


def cleared(**changes: Any) -> Preset:
    """A device of one volume with the small pattern that sees under a wide vessel and removes
    the projections from its deep slab: of a tail it leaves nothing, and of the flow of the
    slab it takes 0.6 under a wide vessel. ``changes`` are other numbers of the preset."""
    numbers = {
        "smooth_px": 0.7,
        "looks_max": 40.0,
        "removal_residue": 0.0,
        "removal_loss": 0.6,
    }
    device = small("plex_3mm", **{**numbers, **changes})
    deep = dataclasses.replace(device.slabs["deep"], removal=True)
    return dataclasses.replace(device, slabs={**device.slabs, "deep": deep})


def down(columns: Sequence[int], lumen_um: float) -> list[dict[str, Any]]:
    """Deep vessels of a lumen that run down the picture, along the middles of the A-scans of
    some columns."""
    return [
        vessel((-0.495 + 0.01 * column, 0.0), 90.0, lumen_um, 170.0, bed=3)
        for column in columns
    ]


# A wide artery along the row 29 of the picture.
WIDE_ONE = vessel((0.0, 0.205), 0.0, 60.0, 45.0, kind=ARTERY)
# With it a fine capillary along the row 64 of the same slab, a deep vessel of 30 um that
# crosses under both along the column 25, and a fine deep one along the row 85; and where a
# picture has these vessels, by the slab, the rows and the columns.
TWO_OVER_TWO = [
    WIDE_ONE,
    vessel((0.0, -0.145), 0.0, 9.0, 45.0),
    *down([25], 30.0),
    vessel((0.0, -0.355), 0.0, 9.0, 170.0, bed=3),
]
PLACES = {
    "under the wide one": ("deep", np.s_[27:32, 24:27]),
    "under the fine one": ("deep", np.s_[63:66, 24:27]),
    "alone": ("deep", np.s_[40:55, 24:27]),
    "a fine one": ("deep", np.s_[84:87, 35:95]),
    "a fine one above": ("superficial", np.s_[63:66, 35:95]),
}


def expected_of(made: Scene, shot: Shot) -> dict[str, np.ndarray]:
    """What the labels of a shot expect its pictures to show at every A-scan, in units of V:
    of either slab its flow with its gain, on the grey on which it stands, in the mean over
    the four fine pixels in the middle of the A-scan."""
    vessels = lb._vessels(made, tuple(interchange.TREE_ROLES))
    scan = lb._scan_of(made, shot, Acquisition(**shot.record["acquisition"]), vessels)
    found = {}
    for slab in BOTH:
        of_slab = lb._of_slab(scan, slab)
        shown = of_slab.on_its_grey(of_slab.gain * of_slab.expected).astype(np.float64)
        found[slab] = shown.reshape(100, 4, 100, 4)[:, 1:3, :, 1:3].mean(axis=(1, 3))
    return found


def at_places(pictures: dict[str, np.ndarray]) -> dict[str, float]:
    """The means of a picture of either slab over the places of the field."""
    return {
        place: float(pictures[slab][at].mean(dtype=np.float64))
        for place, (slab, at) in PLACES.items()
    }


def in_the_mean(shots: Sequence[Shot]) -> dict[str, float]:
    """What some scans show at the places of the field in the mean, before their display."""
    of_shots = [at_places(shot.linear) for shot in shots]
    return {place: float(np.mean([one[place] for one in of_shots])) for place in PLACES}


# A level of the share of a sharpness that is nothing.
NO_LEVEL = (0.0, 10.0)
# Forms that act on what a slab shows of its flow, each with the place at which it moves
# that the most and with the least by which it does so, as a factor.
OF_A_FLOW: dict[str, tuple[dict[str, Any], str, float]] = {
    "a power of the loss": ({"removal_power": 2.5}, "under the wide one", 1.2),
    "a reach of the loss": ({"removal_reach_um": 25.0}, "under the wide one", 1.2),
    "a part of the loss that comes back": (
        {"removal_even": (1.0, 20.0)},
        "under the wide one",
        1.4,
    ),
    "a wider smoothing across the rows": ({"smooth_across": 3.0}, "a fine one above", 0.7),
    "a share of the flow that is spread": (
        {"sharpness": Sharpness(0.6, NO_LEVEL, NO_LEVEL, NO_LEVEL, (20.0, 25.0))},
        "alone",
        0.8,
    ),
}


@pytest.mark.parametrize("form", list(OF_A_FLOW))
def test_what_the_labels_expect_with_a_form_of_the_flow_is_the_mean_of_the_scans(
    form: str,
) -> None:
    """Deep vessels under a wide one, under a fine one and alone, and a fine one in either
    slab, in sixteen scans that differ in their speckle. Under a preset with a form that acts
    on what a slab shows of its flow the labels expect at each of these places what the
    pictures of the scans have there in the mean, within 6 %. The form moves that number by a
    fifth and more at the place where it acts the most: without it the labels expect
    another."""
    changes, where, least = OF_A_FLOW[form]
    made, plain = (
        build_scene(*network(TWO_OVER_TWO), FLAT, cleared(**of)) for of in (changes, {})
    )
    shots = [acquire(made, seed, SPECKLE_ALONE, BOTH) for seed in range(16)]
    expected, shown = at_places(expected_of(made, shots[0])), in_the_mean(shots)
    without = at_places(expected_of(plain, acquire(plain, 0, SPECKLE_ALONE, BOTH)))
    for place, value in expected.items():
        assert shown[place] == pytest.approx(value, rel=0.06), place
    times = expected[where] / without[where]
    assert times > least if least > 1.0 else times < least, times


def test_a_scan_without_speckle_is_what_the_labels_expect_with_all_these_forms() -> None:
    """All forms of the test before in one preset, with a share of the flow that is spread
    that changes from row to row and from place to place, in a scan without speckle and noise
    in which some B-scans are displaced: at every A-scan of either slab the picture is what
    the labels expect there, within 0.02 V. So the labels take the forms in the order in which
    the scan does. Each of them is needed for that: a preset that lacks one has another
    picture, by 0.05 V and more at some A-scans."""
    forms = {name: value for of, _, _ in OF_A_FLOW.values() for name, value in of.items()}
    changing = Sharpness(0.5, (0.2, 200.0), (0.1, 25.0), (0.1, 150.0), (20.0, 25.0))
    forms["sharpness"] = changing
    scan = dataclasses.replace(SPECKLE_ALONE, speckle=0.0, motion=1.0)

    def taken(**changes: Any) -> tuple[Scene, Shot]:
        made = build_scene(*network(TWO_OVER_TWO), FLAT, cleared(**changes))
        return made, acquire(made, 2, scan, BOTH)

    made, shot = taken(**forms)
    share, (volume,) = shot.record["share_spread"], shot.record["volumes"]
    assert share.min() < 0.1 and share.max() > 0.6 and volume["shift_px"].any()
    expected = expected_of(made, shot)
    for slab in BOTH:
        np.testing.assert_allclose(expected[slab], shot.linear[slab], rtol=0.0, atol=0.02)
    for left_out in forms:
        _, other = taken(**{name: of for name, of in forms.items() if name != left_out})
        apart = [np.abs(other.linear[slab] - shot.linear[slab]).max() for slab in BOTH]
        assert max(apart) > 0.05, left_out


def test_a_speckle_across_the_b_scans_moves_no_label_and_no_mean_of_many_scans() -> None:
    """With a speckle that is alike between neighbouring B-scans a scan has another speckle:
    at some A-scans a picture is brighter or darker than without it by a fifth of V and more.
    Sixteen such scans show in the mean what the labels expect without it, within 6 %, and
    every label of one of them is that of the scan of the same seed without it, to the last
    bit, the policies among them."""
    made, plain = (
        build_scene(*network(TWO_OVER_TWO), FLAT, cleared(speckle_across=across))
        for across in (0.4, 0.0)
    )
    shots = [acquire(made, seed, SPECKLE_ALONE, BOTH) for seed in range(16)]
    before = acquire(plain, 0, SPECKLE_ALONE, BOTH)
    for slab in BOTH:
        assert np.abs(shots[0].linear[slab] - before.linear[slab]).max() > 0.2, slab
    expected, with_it = (expected_of(*one) for one in ((plain, before), (made, shots[0])))
    assert all(np.array_equal(with_it[slab], expected[slab]) for slab in BOTH)
    shown = in_the_mean(shots)
    for place, value in at_places(expected).items():
        assert shown[place] == pytest.approx(value, rel=0.06), place

    found, of_none = labels(made, shots[0], fine=True), labels(plain, before, fine=True)
    held = [name for name in of_none if not name.startswith(("replica_", "removed_flow_"))]
    assert set(found) == set(of_none) and set(POLICIES) & set(held) and len(held) > 50
    for name in held:
        assert np.array_equal(found[name], of_none[name]), name


def test_nothing_that_comes_back_of_a_loss_is_marked_as_a_vessel() -> None:
    """Under a wide vessel a slab has lost nine tenths of its flow, and all of that comes back
    as the mean over 40 um: beside the deep vessel that crosses there the picture has a grey
    of 40 levels where the slab shows nothing of its own. No label marks it. What a scan can
    show, the lumen, the lines and all labels but those that read a grey level are those of
    the preset without the form, to the last bit; and a policy that marks from a grey level on
    marks no A-scan at which the slab has no flow of a vessel. The crossing itself stands on
    that grey: from 80 levels on the policy marks there what the picture has, and without the
    form nothing."""
    from_a_grey = {
        f"from_{grey}": Policy(
            "deep", (1, 2, 3), whole=False, seen=False, draw="expected", grey=float(grey)
        )
        for grey in (20, 80)
    }
    pictures, marked = [], []
    for even in ((1.0, 40.0), (0.0, 0.0)):
        device = cleared(removal_loss=0.9, removal_even=even)
        made = build_scene(*network([WIDE_ONE, *down([25], 30.0)]), FLAT, device)
        shot = acquire(made, 1, Acquisition(speckle=0.0, background=0.0, motion=0.0))
        assert device.display.black == 0.0 and device.display.gamma == 1.0
        pictures.append(255.0 * shot.linear["deep"] / shot.record["white"])
        marked.append(labels(made, shot, fine=True, policies={**POLICIES, **from_a_grey}))
    (grey, of_flow), (with_it, without) = pictures, marked
    under = slice(27, 32)
    for column in (21, 29):
        assert grey[29, column] > 40.0 and of_flow[29, column] < 1.0
    assert grey[29, 50] < 0.1 and np.array_equal(grey[45:], of_flow[45:])

    reading_a_grey = {
        name
        for name, record in {**POLICIES, **from_a_grey}.items()
        if record.grey is not None or record.level_unit == "sd"
    }
    same = set(without) - reading_a_grey - {"replica_left_deep", "removed_flow_deep"}
    assert {"visible_deep_fine", "lumen_deep", "centreline_deep", "policy_deep"} <= same
    for name in same:
        assert np.array_equal(with_it[name], without[name]), name
    assert with_it["from_20"][under].any() and not with_it["from_20"][of_flow < 1.0].any()
    assert np.array_equal(with_it["from_80"][under], grey[under] >= 80.0)
    assert with_it["from_80"][under, 25].all() and not without["from_80"][under].any()


def test_the_noise_that_a_label_expects_is_whole_where_a_slab_shows_little() -> None:
    """The static noise of a slab is one level here, 0.6 V, of which the removal takes 0.3 V
    under a wide vessel by what the slab shows of its own about the place. Two fine deep
    vessels cross there, each with a ridge between the two levels. One lies among wide ones:
    the noise about it is taken down, the picture has the vessel, and so has the label of what
    the scan can show. The other lies alone: about it the slab shows less than a third of the
    flow that the rule asks for, the noise is nearly whole, and neither picture nor label has
    the vessel. Without the rule both have it. Beside the wide vessel, where nothing is taken,
    both fine ones are in the label, with the rule and without."""
    plain = cleared(smooth_px=0.0, removal_loss=0.5, removal_noise=(0.3, 0.0))
    level = dataclasses.replace(plain.noise[1], scale=0.0, offset=0.6)
    plain = dataclasses.replace(plain, noise=(plain.noise[0], level))
    tables = network([WIDE_ONE, *down([9, 17, 33, 41], 30.0), *down([25, 75], 13.0)])
    under, beside = slice(27, 32), slice(45, 95)
    for near, is_shown in (((0.0, 0.0), True), ((0.3, 80.0), False)):
        made = build_scene(*tables, FLAT, dataclasses.replace(plain, removal_noise_near=near))
        shot = acquire(made, 2, Acquisition(speckle=0.0, motion=0.0))
        picture = shot.linear["deep"][29].astype(np.float64)
        found = labels(made, shot, ["deep"], policies=False)["visible_deep"]
        assert picture[25] > picture[21] + 0.1 and found[under, 25].all(), near
        assert (picture[75] > picture[60] + 0.1) == is_shown, near
        assert found[under, 75].all() == found[under, 75].any() == is_shown, near
        assert found[beside, 25].all() and found[beside, 75].all(), near
        assert picture[60] == pytest.approx(0.3 if is_shown else 0.58, abs=0.02), near
        assert is_shown or 0.0 < (0.6 - picture[75]) / 0.3 < 1.0 / 3.0


def test_the_grey_of_a_policy_follows_the_shoulder_of_the_display() -> None:
    """A display that takes no background away, with a black of 0.05 V, a gamma of 0.8 and a
    shoulder c, shows the value v of a picture as 255 x (1 + c) / (1 + c x) with x = ((v -
    black) / (white - black))^0.8, worked out here for the ridge of a vessel of 9 um in a scan
    without speckle. The picture has that grey level there. A policy that marks from a grey
    level on marks the ridge up to 3 % below it and not from 3 % above it on, and one that
    asks for a level in standard deviations of the picture chooses the vessel up to that of
    its grey level: with a shoulder of 2 at a grey that is a third higher than without one."""
    ridges, fine = [], vessel((-0.245, 0.0), 90.0, 9.0, 50.0)
    plain = small("plex_3mm", smooth_px=0.7)
    nothing_taken = {"local_background": (0.0, 0.0), "row_offset_removal": 0.0}
    for shoulder in (0.0, 2.0):
        display = dataclasses.replace(
            plain.display, **nothing_taken, black=0.05, gamma=0.8, shoulder=shoulder
        )
        device = dataclasses.replace(plain, display=display)
        made = build_scene(*network([fine]), FLAT, device)
        shot = acquire(made, 1, Acquisition(speckle=0.0, background=0.0, motion=0.0))
        white = shot.record["white"]
        x = ((float(shot.linear["superficial"][50, 25]) - 0.05) / (white - 0.05)) ** 0.8
        grey = 255.0 * x * (1.0 + shoulder) / (1.0 + shoulder * x)
        picture = shot.images["superficial"].astype(np.float64)
        assert abs(picture[50, 25] - grey) < 1.0 and 40.0 < grey < 200.0
        ridges.append(grey)
        in_deviations = (grey - picture.mean()) / picture.std()
        for share, is_marked in ((0.97, True), (1.03, False)):
            reading = {
                "by_grey": Policy(
                    "superficial", (3,), False, seen=False, draw="expected", grey=share * grey
                ),
                "by_level": Policy(
                    "superficial", (3,), False, level=share * in_deviations, level_unit="sd"
                ),
            }
            found = labels(made, shot, ["superficial"], policies=reading)
            for name in reading:
                marked = found[name][10:90, 24:27]
                assert marked.any() == is_marked, (name, shoulder, share)
                assert marked.any(axis=1).all() == is_marked, (name, shoulder, share)
    assert ridges[1] > 1.33 * ridges[0]


# ----------------------------------------------------------------------------
# through the scan: motion and reflectance of the tests' own
# ----------------------------------------------------------------------------
def marked_by_the_record(found: dict[str, np.ndarray]) -> np.ndarray:
    """The pixels at which the labels of a shot say that the movement of the eye or a
    blink acted: on a bright or a dark line, in the band of a blink, or where an
    A-scan read beside its own place."""
    return (
        (found["bright_lines"] > 0)
        | (found["dark_lines"] != 1)
        | found["blink"]
        | (found["displacement_um"] > 0)
    )


def read_alike(record: dict[str, Any]) -> dict[str, np.ndarray]:
    """The A-scans of a shot by how its volumes read them: "in place" where no volume
    was displaced, "displaced" where every volume read with one shift that is not
    zero, as a device with one volume reads a displaced B-scan and one with two a
    strip, and "doubled" where two volumes read with two shifts."""
    shifts = [volume["shift_px"] for volume in record["volumes"]]
    in_place = ~np.logical_or.reduce([(shift != 0).any(axis=-1) for shift in shifts])
    alike = np.logical_and.reduce([(shift == shifts[0]).all(axis=-1) for shift in shifts])
    return {"in place": in_place, "displaced": alike & ~in_place, "doubled": ~alike}


def read_through(fine_map: np.ndarray, shift: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A map of the fine pixels of a field as the A-scans of one volume read it, by the
    one convention of the chain: an A-scan with the shift (sx, sy) reads sx fine
    columns to the right of its own place and sy fine rows above it, and so does each
    of its sixteen fine pixels. Also the fine pixels that read inside the field; the
    others read the margin of the scene, which a label does not hold."""
    side = fine_map.shape[0]
    rows, columns = np.indices((side, side))
    of_a_scan = np.ones((FINE_PER_A_SCAN, FINE_PER_A_SCAN), dtype=np.int64)
    at_row = rows - np.kron(shift[..., 1], of_a_scan)
    at_column = columns + np.kron(shift[..., 0], of_a_scan)
    inside = (at_row >= 0) & (at_row < side) & (at_column >= 0) & (at_column < side)
    return fine_map[np.clip(at_row, 0, side - 1), np.clip(at_column, 0, side - 1)], inside


# How far a label is laid from a picture, to every side, when the two are held against
# each other, in pixels.
LAID_UP_TO_PX = 6


def standard(values: np.ndarray) -> np.ndarray:
    """Numbers less their mean, over their standard deviation; zeros where they are
    one number."""
    values = values.astype(np.float64)
    spread = float(values.std())
    return (values - values.mean()) / spread if spread > 0 else np.zeros(values.shape)


def away_from_the_picture(
    picture: np.ndarray, label: np.ndarray, where: np.ndarray
) -> tuple[float, float]:
    """How far a label lies from a picture in the pixels ``where``, in pixels, and how
    well the two fit there.

    The label is laid over the picture at every shift of up to six pixels along the
    rows and along the columns, and at each the two are correlated over the pixels
    given, those within six pixels of an edge left out. The place of the largest
    correlation is refined by a parabola through its two neighbours along each axis.
    A label that lies on the picture has it at no shift at all: returned are the
    distance of that place from there and the correlation at it."""
    reach = LAID_UP_TO_PX
    inner = np.zeros(picture.shape, dtype=bool)
    inner[reach:-reach, reach:-reach] = True
    rows, columns = np.nonzero(where & inner)
    assert len(rows) > 1000
    of_picture = standard(picture[rows, columns])
    fit = np.zeros((2 * reach + 1, 2 * reach + 1))
    for down in range(-reach, reach + 1):
        for right in range(-reach, reach + 1):
            laid = standard(label[rows + down, columns + right])
            fit[down + reach, right + reach] = float((of_picture * laid).mean())
    best = np.unravel_index(int(np.argmax(fit)), fit.shape)
    place = []
    for index, line in ((best[0], fit[:, best[1]]), (best[1], fit[best[0], :])):
        refined = 0.0
        if 0 < index < 2 * reach:
            before, at, after = (float(value) for value in line[index - 1 : index + 2])
            bend = before - 2.0 * at + after
            refined = 0.5 * (before - after) / bend if bend != 0 else 0.0
        place.append(index - reach + refined)
    return math.hypot(*place), float(fit[best])


def held_against_a_picture(
    found: dict[str, np.ndarray], slabs: Sequence[str]
) -> dict[str, tuple[np.ndarray, str]]:
    """The labels of a call that a picture can be asked about, each as a map of numbers
    with the slab of its picture: a share and a truth value as they are, and a line or
    a calibre as the pixels that it marks. A label of no slab is held against the
    picture of all slabs, and a label that marks nothing is left out, as are the
    labels that are held another way: a zone, the kind of what a scan can show, the
    vessels without flow, and the maps of the record."""
    names = [
        f"{label}_{slab}" for label in ("lumen", "centreline", "visible") for slab in slabs
    ]
    names += ["lumen_artery", "lumen_vein", "lumen_capillary", "calibre", "centreline_kind"]
    names += [f"bed_{bed}" for bed in range(5)]
    held = {}
    for name in [*names, *(name for name in found if name in POLICIES)]:
        slab = next((slab for slab in slabs if name.endswith(f"_{slab}")), "all")
        if name in POLICIES:
            slab = POLICIES[name].slab
        label = found[name]
        if label.any():
            share = label.dtype == np.float32 and name.startswith(("lumen", "bed"))
            held[name] = (label if share else (label > 0).astype(np.float64), slab)
    return held


# A field of 2 mm in 200 A-scans: 10 um to the A-scan and 2.5 um to the fine pixel.
TWO_MM = {"field_mm": 2.0, "a_scans": 200, "b_scans": 200, "export_pixels": 200}
# Five strips of the merged picture, each displaced by 30 um: three runs of rows along
# x and two runs of columns along y, so that with an event of 30 um in a direction that
# is none of the axes no A-scan is displaced beyond the reach of a scan.
FIVE_STRIPS = (
    strip(0, 23, (30.0, 0.0), 14),
    strip(0, 93, (-30.0, 0.0), 16),
    strip(0, 150, (30.0, 0.0), 18),
    strip(1, 60, (0.0, 30.0), 17),
    strip(1, 131, (0.0, -30.0), 15),
)


def twenty_events(volume: int) -> list[dict[str, Any]]:
    """Twenty events of 30 um for one volume of 200 B-scans, each held for three
    B-scans, ten B-scans apart, in eight directions of which none is an axis. The
    events of the second volume lie one B-scan further on and begin with another
    direction."""
    events = []
    for number in range(20):
        angle = math.radians(30.0 + 45.0 * ((number + 3 * volume) % 8))
        step = (30.0 * math.cos(angle), 30.0 * math.sin(angle))
        events.append(event(10 * number + 2 + volume, step, 3))
    return events


def field_of_many_directions() -> Tables:
    """A field of 2 mm in which every label has something to hold against a picture
    wherever a B-scan is displaced: a superficial and a deep mesh of capillaries, each
    with a hole about the fovea, of 0.25 and of 0.18 mm, three arteries and three
    veins of 40 to 60 um in six directions, none of them within half a millimetre of
    the fovea, a vessel of 12 um whose blood is at rest, and the outline of a zone of
    0.25 mm."""
    lines = []
    for degrees, spacing, lumen_um, depth_um, bed in (
        (20.0, 0.12, 6.5, 30.0, 1),
        (110.0, 0.12, 6.5, 30.0, 1),
        (65.0, 0.15, 6.0, 150.0, 3),
        (155.0, 0.15, 6.0, 150.0, 3),
    ):
        angle = math.radians(degrees)
        for number in range(-math.ceil(2.0 / spacing), math.ceil(2.0 / spacing)):
            foot = (number + 0.5) * spacing
            point = (-foot * math.sin(angle), foot * math.cos(angle))
            lines.append(vessel(point, degrees, lumen_um, depth_um, bed=bed))
    wide = [
        vessel((0.0, 0.62), 8.0, 60.0, 40.0, kind=ARTERY),
        vessel((-0.66, 0.0), 96.0, 60.0, 40.0, kind=ARTERY),
        vessel((0.75, 0.0), 50.0, 40.0, 40.0, kind=ARTERY),
        vessel((0.0, -0.55), -6.0, 60.0, 40.0, kind=VEIN),
        vessel((-0.95, 0.1), 140.0, 44.0, 40.0, kind=VEIN),
        vessel((0.7, 0.0), 75.0, 50.0, 40.0, kind=VEIN),
    ]
    at_rest = vessel((0.0, 0.75), 32.0, 12.0, 45.0, speed=0.0)
    nodes, segments, meta = network([*lines, *wide, at_rest], side=2.0)
    place = nodes[["x", "y"]].to_numpy()
    middle = (place[segments["a"].to_numpy()] + place[segments["b"].to_numpy()]) / 2.0
    from_fovea = np.hypot(middle[:, 0], middle[:, 1])
    bed = segments["bed"].to_numpy()
    of_a_mesh = (segments["kind"] == CAPILLARY).to_numpy() & segments[
        "speed"
    ].isna().to_numpy()
    in_a_hole = of_a_mesh & (from_fovea < np.where(bed == 1, 0.25, 0.18))
    around = np.deg2rad(np.arange(0.0, 360.0, 2.0))
    outline = np.column_stack([0.25 * np.cos(around), 0.25 * np.sin(around)])
    meta = {**meta, "avascular_zone": {"outline_mm": outline.tolist()}}
    return nodes, segments[~in_a_hole].reset_index(drop=True), meta


@pytest.fixture(scope="module")
def many_directions() -> Tables:
    return field_of_many_directions()


def zones_keep_to_what_is_free(
    found: dict[str, np.ndarray], of_still: dict[str, np.ndarray], slabs: Sequence[str]
) -> None:
    """A zone is held by what it is made of, to the fine pixel: no pixel of the zone of
    a slab lies over a quarter of lumen as the scan acquired it, and none of the zone
    that the scan can show on a vessel that it can show. The zones of the scan without
    motion do, where the scan displaced the vessels under them."""
    for slab in slabs:
        over_lumen = found[f"lumen_{slab}_fine"] >= 0.25
        shown = found[f"visible_{slab}_fine"]
        zone, of_picture = found[f"zone_{slab}_fine"], found[f"zone_visible_{slab}_fine"]
        assert zone.sum() > 20_000 and of_picture.sum() > 20_000, slab
        assert not (zone & over_lumen).any() and not (of_picture & shown).any(), slab
        assert (of_still[f"zone_{slab}_fine"] & over_lumen).sum() > 500, slab
        assert (of_still[f"zone_visible_{slab}_fine"] & shown).sum() > 500, slab


def test_the_labels_of_one_volume_lie_on_its_picture_where_b_scans_were_displaced(
    many_directions: Tables,
) -> None:
    """Twenty events of 30 um and five strips of 30 um, planted in a scan of a device
    with one volume that shows the noise-free signal. Every label that a picture can
    be asked about lies within a fifth of a pixel of the picture of its slab, in the
    displaced B-scans and strips and in the others, where the labels of the same scan
    without motion lie a pixel and more beside the displaced ones. And a label that
    is a function of the place is, fine pixel by fine pixel, the label of the scan
    without motion read through the shifts of the record."""
    device = preset("triton_3mm", **TWO_MM)
    assert device.volumes == 1
    made = build_scene(*many_directions, FLAT, device)
    moved = scan_with(made, 5, QUIET, [planted(200, twenty_events(0))], FIVE_STRIPS)
    still = scan_with(made, 5, QUIET, [planted(200)])
    record = moved.record
    (shift,) = (volume["shift_px"] for volume in record["volumes"])
    parts = read_alike(record)
    assert record["limited"] == 0 and not parts["doubled"].any()
    assert parts["displaced"].sum() > 20_000 and parts["in place"].sum() > 12_000
    # 30 um are 12 fine pixels, or 3 A-scans: the shifts are whole fine pixels, and
    # most of them no whole A-scans
    in_fine_pixels = np.unique(np.abs(shift)).tolist()
    assert max(in_fine_pixels) == 24 and sum(size % 4 > 0 for size in in_fine_pixels) >= 5
    assert len(record["volumes"][0]["events"]) == 20 and len(record["strips"]) == 5

    found = labels(made, moved, fine=True)
    of_still = labels(made, still, fine=True)

    held = held_against_a_picture(found, list(device.slabs))
    assert len(held) == 21 and set(POLICIES) <= set(held)
    for name, (label, slab) in held.items():
        for part in ("displaced", "in place"):
            away, fit = away_from_the_picture(moved.linear[slab], label, parts[part])
            assert away <= 0.2 and fit > 0.25, (name, part, away, fit)
    # a label that does not follow the scan is seen by this
    not_following = held_against_a_picture(of_still, list(device.slabs))
    for name in ("lumen_superficial", "centreline_deep", "visible_all", "policy_large"):
        label, slab = not_following[name]
        away, _ = away_from_the_picture(moved.linear[slab], label, parts["displaced"])
        assert away > 1.0, name
        away, _ = away_from_the_picture(moved.linear[slab], label, parts["in place"])
        assert away <= 0.2, name

    # fine pixel by fine pixel: the lumen of every slab, kind and bed, the vessels
    # without flow and the outline of the zone
    of_a_place = [
        name
        for name in found
        if name.endswith("_fine")
        and name.startswith(("lumen_", "bed_", "no_flow", "zone_outline"))
    ]
    assert len(of_a_place) == 13
    for name in of_a_place:
        read, inside = read_through(of_still[name], shift)
        assert inside.mean() > 0.99 and not inside.all()
        assert np.array_equal(found[name][inside], read[inside]), name
        assert not np.array_equal(found[name], of_still[name]) or not found[name].any()
    for name in ("no_flow_fine", "zone_outline_fine", "bed_3_fine", "lumen_vein_fine"):
        assert found[name].sum() > 2500, name
    # and the picture has the mean of the sixteen fine pixels of an A-scan
    for name in ("lumen_superficial", "lumen_artery", "bed_3", "no_flow"):
        assert np.abs(found[name] - blocks_of(found[f"{name}_fine"])).max() < 1e-6, name
    assert np.array_equal(found["zone_outline"], blocks_of(found["zone_outline_fine"]) >= 0.5)
    # what a scan can show has the kind of a vessel wherever it shows one
    for slab in device.slabs:
        assert np.array_equal(found[f"visible_kind_{slab}"] > 0, found[f"visible_{slab}"])
    zones_keep_to_what_is_free(found, of_still, list(device.slabs))


def test_the_labels_of_two_volumes_are_the_mean_of_what_each_read_and_the_lines_of_the_first(
    many_directions: Tables,
) -> None:
    """The same strips, and twenty events of 30 um in each of the two volumes of an
    AngioVue, whose B-scans cross. A share is the mean of the two maps, each read
    through the shifts of its volume, fine pixel by fine pixel, and lies on the merged
    picture: in the strips, which displace both volumes alike, in the A-scans that no
    volume displaced, and where the two volumes read two places and the picture shows
    a vessel twice. A line, a stroke and a calibre do not average: they are those of
    the first volume, the labels of the scan of that volume alone, and lie on its
    picture."""
    device = preset("angiovue_3mm", **TWO_MM)
    assert device.volumes == 2
    made = build_scene(*many_directions, FLAT, device)
    plans = [planted(200, twenty_events(volume)) for volume in (0, 1)]
    moved = scan_with(made, 5, QUIET, plans, FIVE_STRIPS)
    still = scan_with(made, 5, QUIET, [planted(200), planted(200)])
    record = moved.record
    shifts = [volume["shift_px"] for volume in record["volumes"]]
    parts = read_alike(record)
    assert record["limited"] == 0
    assert [int(part.sum()) > 6000 for part in parts.values()] == [True, True, True]
    assert parts["doubled"].sum() > 18_000

    found = labels(made, moved, fine=True)
    of_still = labels(made, still, fine=True)

    # fine pixel by fine pixel: the mean of the two volumes
    of_a_place = [
        name
        for name in found
        if name.endswith("_fine") and name.startswith(("lumen_", "bed_", "no_flow"))
    ]
    assert len(of_a_place) == 12
    for name in of_a_place:
        (first, inside), (second, also) = (
            read_through(of_still[name], shift) for shift in shifts
        )
        mean = 0.5 * (first.astype(np.float64) + second.astype(np.float64))
        both = inside & also
        assert np.abs(found[name][both] - mean[both]).max() < 1e-6, name
    twice = (found["lumen_superficial_fine"] > 0).sum()
    assert twice > 1.15 * (of_still["lumen_superficial_fine"] > 0).sum()
    # the inside of the outline is what one of the two volumes has inside
    (first, inside), (second, also) = (
        read_through(of_still["zone_outline_fine"], shift) for shift in shifts
    )
    both = inside & also
    assert np.array_equal(found["zone_outline_fine"][both], (first | second)[both])
    assert (first ^ second).sum() > 2000

    # on the merged picture: every label in the strips and in place, and where the
    # picture is doubled those that are means and those of thin vessels, whose two
    # copies lie apart
    held = held_against_a_picture(found, list(device.slabs))
    assert len(held) == 21
    for name, (label, slab) in held.items():
        for part, where in parts.items():
            away, fit = away_from_the_picture(moved.linear[slab], label, where)
            assert away <= 0.2 and fit > 0.2, (name, part, away, fit)
    not_following = held_against_a_picture(of_still, list(device.slabs))
    for name in ("lumen_superficial", "centreline_deep", "visible_all", "policy_large"):
        label, slab = not_following[name]
        away, _ = away_from_the_picture(moved.linear[slab], label, parts["displaced"])
        assert away > 1.0, name

    # the lines, the strokes and the calibre are those of the first volume alone, and
    # lie on its picture in its displaced B-scans as in the others
    alone = build_scene(*many_directions, FLAT, preset("angiovue_3mm", **TWO_MM, volumes=1))
    first_alone = scan_with(alone, 5, QUIET, plans[:1], FIVE_STRIPS)
    of_first = labels(alone, first_alone)
    assert np.array_equal(first_alone.record["volumes"][0]["shift_px"], shifts[0])
    of_the_first = read_alike(first_alone.record)
    drawn = [name for name in found if name.startswith(("centreline_", "calibre"))]
    assert len(drawn) == 5
    for name in [*drawn, "policy_large", "policy_thin"]:
        assert np.array_equal(found[name], of_first[name]) and found[name].any(), name
        label, slab = held[name]
        for part in ("displaced", "in place"):
            away, fit = away_from_the_picture(
                first_alone.linear[slab], label, of_the_first[part]
            )
            assert away <= 0.2 and fit > 0.25, (name, part, away, fit)
        label, slab = not_following[name]
        away, _ = away_from_the_picture(
            first_alone.linear[slab], label, of_the_first["displaced"]
        )
        assert away > 1.0, name
    # where the two volumes read two places the record says how far apart, and nowhere
    # else: in a strip they read one place
    assert np.array_equal(found["doubling_um"] > 0, parts["doubled"])
    assert found["displacement_um"][parts["displaced"]].min() > 0
    # row 100 lies in a strip, and column 8 in no event of the second volume
    assert found["displacement_um"][100, 8] == 30.0 and found["doubling_um"][100, 8] == 0
    assert found["displacement_um"][100, 4] > 0 < found["doubling_um"][100, 4]
    for slab in device.slabs:
        assert np.array_equal(found[f"visible_kind_{slab}"] > 0, found[f"visible_{slab}"])
    zones_keep_to_what_is_free(found, of_still, list(device.slabs))


# ----------------------------------------------------------------------------
# through the scan: what the displaced A-scans read
# ----------------------------------------------------------------------------
def whole_grid_under_the_beam(
    made: Scene, beam_um: float, volume: int, shift: np.ndarray
) -> tuple[dict[Any, np.ndarray], dict[Any, np.ndarray], dict[str, np.ndarray]]:
    """What the A-scans of one volume of a scan read of a scene, worked out the long
    way: every depth cell of the whole fine grid is laid under the beam, and each fine
    pixel of the field reads it at the place to which its A-scan is displaced.

    For every slab, and under ("above", slab) for the cells above a slab that does
    not begin at the inner surface, the largest noise-free signal over the cells that
    are seen and the looks that are seen in them; and for every slab the largest cover
    over its cells. The cells of a slab are those of the A-scan where it stands in the
    picture."""
    grid, device = made.grid, made.preset
    across, along = beam_sigmas_px(device, beam_um)
    sigma = (across, along) if FAST_AXES[volume] == "x" else (along, across)
    side, margin = FINE_PER_A_SCAN * grid.a_scans, FINE_PER_A_SCAN * A_SCANS_BEYOND
    of_a_scan = np.ones((FINE_PER_A_SCAN, FINE_PER_A_SCAN), dtype=np.int64)
    rows, columns = np.indices((side, side))
    at = (
        margin + rows - np.kron(shift[..., 1], of_a_scan),
        margin + columns + np.kron(shift[..., 0], of_a_scan),
    )
    runs: dict[Any, tuple[np.ndarray, np.ndarray]] = {}
    for name, slab in made.slabs.items():
        runs[name] = (slab.first, slab.end)
        if device.slabs[name].top[0] != "ILM":
            runs["above", name] = (np.full(slab.first.shape, grid.k_top), slab.first)
    signal = {part: np.zeros((side, side), dtype=np.float32) for part in runs}
    looks = {part: np.zeros((side, side), dtype=np.float32) for part in runs}
    lumen = {name: np.zeros((side, side), dtype=np.uint8) for name in made.slabs}
    above = np.zeros((side, side))
    for k in (grid.k_top + np.flatnonzero(made.occupied)).tolist():
        cell = made.cell(k)
        of_cell, under_beam, weighted = (
            fine_map[at] for fine_map in cell_under_beam(cell, sigma, device.overlap_b)
        )
        of_lumen = np.zeros_like(weighted)
        np.divide(weighted, under_beam, out=of_lumen, where=under_beam > 1e-6)
        seen = looks_seen(under_beam, of_lumen, above, device.looks_max)
        above += under_beam.astype(np.float64) * of_lumen
        for name, slab in made.slabs.items():
            in_slab = np.kron(slab.holds(k), of_a_scan).astype(bool)
            lumen[name] = np.maximum(lumen[name], np.where(in_slab, cell.cover[at], 0))
        for part, (first, end) in runs.items():
            picked = (seen > 0) & np.kron((first <= k) & (k < end), of_a_scan).astype(bool)
            signal[part] = np.maximum(signal[part], np.where(picked, of_cell, 0.0))
            looks[part] += np.where(picked, seen, 0.0)
    for part in runs:
        np.minimum(looks[part], device.looks_max, out=looks[part])
    return signal, looks, lumen


@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm"])
def test_a_displaced_a_scan_reads_the_whole_grid_at_its_place_within_its_own_slab(
    eye: Tables, name: str
) -> None:
    """For the A-scans that the eye displaced the labels lay the depth cells under the
    beam again, in the parts of the fine grid that they read. Held against the whole
    fine grid laid under the beam, with the motion that is drawn for scans with six
    times the motion of the device and a blink, under layers that sink across the
    field: the signal and the looks of every slab and of the cells above it are the
    same numbers to the last bit, and the lumen of a slab is the cover of the cells
    that the slab has at the A-scan where it stands in the picture, read at the place
    to which the A-scan was displaced."""
    made = build_scene(*eye, sinking_layers(eye[2], 60.0), small(name))
    volumes = made.preset.volumes
    scan = Acquisition(motion=6.0, blinks=1)
    displaced, bounds_matter = 0, 0
    for seed in (0, 3):
        shot = acquire(made, seed, scan)
        record = shot.record
        beam_um = record["beam_um"]
        found = labels(made, shot, fine=True, policies=False)
        over_lumen = {slab: np.zeros((400, 400), dtype=np.float32) for slab in made.slabs}
        for volume, of_volume in enumerate(record["volumes"]):
            shift = of_volume["shift_px"]
            signal, looks, lumen = whole_grid_under_the_beam(made, beam_um, volume, shift)
            for slab in made.slabs:
                over_lumen[slab] += lumen[slab]
            # read whole, as the labels read a volume that is mostly displaced, every
            # A-scan has these numbers, the displaced and the others
            tiles = lb._tiles(shift)
            with np.errstate(under="ignore"):
                whole = lb._seen(made, beam_um, volume, tiles)
            assert set(whole) == set(signal)
            for part, (of_signal, of_looks) in whole.items():
                assert np.array_equal(of_signal, signal[part]), (seed, part)
                assert np.array_equal(of_looks, looks[part]), (seed, part)
            for slab, of_slab in lb._lumen_through(made, tiles).items():
                assert np.array_equal(of_slab, lumen[slab]), (seed, slab)
            read = lb._read_displaced(made, beam_um, volume, shift)
            if read is None:
                assert not shift.any()
                continue
            place = (read.row, read.column)
            displaced += len(read.row)
            assert len(read.row) == 16 * (shift != 0).any(axis=-1).sum()
            assert set(read.key_of) == set(signal)
            for part, key in read.key_of.items():
                assert np.array_equal(read.signal[key], signal[part][place]), (seed, part)
                assert np.array_equal(read.looks[key], looks[part][place]), (seed, part)
            for slab in made.slabs:
                assert np.array_equal(read.lumen[slab], lumen[slab][place]), (seed, slab)
            # the bounds of a slab are those of the A-scan in the picture and not those
            # of the place that it read: under these layers the two differ
            for slab in ("superficial", "deep"):
                at_scan = (
                    np.clip(read.at[0] - 32, 0, 399) // FINE_PER_A_SCAN,
                    np.clip(read.at[1] - 32, 0, 399) // FINE_PER_A_SCAN,
                )
                there = made.slabs[slab].first[at_scan], made.slabs[slab].end[at_scan]
                here = (
                    made.slabs[slab].first[read.row // 4, read.column // 4],
                    made.slabs[slab].end[read.row // 4, read.column // 4],
                )
                bounds_matter += int(((there[0] != here[0]) | (there[1] != here[1])).sum())
        # through the door: the lumen of a slab is the mean over the volumes
        for slab in made.slabs:
            by_hand = over_lumen[slab] / np.float32(255.0 * volumes)
            assert np.array_equal(found[f"lumen_{slab}_fine"], by_hand), (seed, slab)
    assert displaced > 20_000 and bounds_matter > 2000


def test_a_part_of_a_picture_is_drawn_with_the_pieces_as_it_shows_them() -> None:
    """A line, a stroke and a calibre are drawn part by part, a part being the A-scans
    that the first volume read with one shift. Two vessels and one displaced run of
    B-scans: within the run every line lies where the pieces lie when they are moved
    as the run shows them, 30 um to the left and 20 um down, and outside it where
    they lie in the eye; a line breaks where the picture breaks, and a piece that the
    run shows and the rows above it show as well is drawn in both."""
    device = small("triton_3mm")
    tables = network(
        [
            vessel((0.1, 0.0), 80.0, 30.0, 40.0, kind=ARTERY, speed=5.0),
            vessel((-0.2, 0.0), 100.0, 6.5, 50.0, speed=1.0),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    rows = slice(40, 60)
    # the eye moves by +30 um along x and +20 um along y: the A-scans read 12 fine
    # pixels to the right and 8 above, and the picture shows the eye 3 pixels to the
    # left and 2 down
    shot = scan_with(made, 1, QUIET, [planted(100, [event(40, (30.0, 20.0), 20)])])
    assert (shot.record["volumes"][0]["shift_px"][rows] == (12, 8)).all()
    found = labels(made, shot, policies={"large": POLICIES["policy_large"]})
    still = labels(
        made,
        scan_with(made, 1, QUIET, [planted(100)]),
        policies={"large": POLICIES["policy_large"]},
    )

    start, end = ends_on_picture(tables, device)
    lumen = 2000.0 * tables[1]["radius"].to_numpy()
    shown = np.array([-3.0, 2.0])
    in_the_run = np.zeros((100, 100), dtype=bool)
    in_the_run[rows] = True
    lines = found["centreline_superficial"]
    for part, moved in ((in_the_run, shown), (~in_the_run, np.zeros(2))):
        on_line = (lines > 0) & part
        assert on_line.sum() > 30
        away, _ = away_from_pieces(start + moved, end + moved, centres_of(on_line))
        with_the_value = np.isclose(lines[on_line][:, None], lumen[None, :], atol=1e-4)
        assert (with_the_value & (away <= HALF_DIAGONAL_PX + 1e-9)).any(axis=1).all()
    # the lines of the scan without motion, read three pixels to the right and two up,
    # are the lines of the run but for its first and last rows, where a thinning sees
    # what lies beyond
    inner = (slice(42, 58), slice(5, 90))
    read_there = (slice(40, 56), slice(8, 93))
    assert np.array_equal(lines[inner] > 0, still["centreline_superficial"][read_there] > 0)
    for name in ("calibre", "large", "centreline_kind"):
        assert np.array_equal(found[name][inner], still[name][read_there]), name
        assert np.array_equal(found[name][:39], still[name][:39]), name
        assert not np.array_equal(found[name][rows], still[name][rows]), name
    # the artery runs down and to the left through the picture: its line breaks where
    # the run begins, by three pixels and more to the left, and where it ends, to the
    # right. The thinning takes the end of a line that is two pixels wide there: the
    # first row below a break has no line
    artery = lines == 30.0
    at_the_break = [float(np.flatnonzero(artery[row]).mean()) for row in (38, 41, 58, 61)]
    assert at_the_break[1] < at_the_break[0] - 3.0 and at_the_break[3] > at_the_break[2] + 2.0
    assert not lines[40].any() and not lines[60].any()
    assert (found["calibre"][40] == 30.0).sum() == (found["calibre"][60] == 30.0).sum() == 3
    # two rows of the eye are shown twice, above the run and in it, and two are shown
    # by no row below it: the picture has as many rows as the eye
    assert (found["displacement_um"][rows] == np.float32(2.5 * math.hypot(12, 8))).all()
    assert not found["displacement_um"][~in_the_run].any()


@pytest.mark.parametrize(
    "step_um, shown_px",
    [((30.0, 20.0), (-3, 2)), ((-30.0, -20.0), (3, -2)), ((20.0, 0.0), (-2, 0))],
)
def test_a_displaced_run_shows_what_the_scan_without_motion_shows_where_it_read(
    step_um: tuple[float, float], shown_px: tuple[int, int]
) -> None:
    """Twenty B-scans of a device with one volume read the eye a whole number of
    A-scans beside their place, in its nominal scan with static noise, with strong
    tails whose weight follows the calibre of the vessel above, and with the removal
    of projections in the deep slab. Away from the two breaks, every label of the run
    is the label of the same scan without motion at the place that the run read, to
    the pixel: what the scan can show, with the kinds, the lines, the strokes and
    every policy, also one that asks every piece for its level where the scan shows
    it. And above the run, a label that asks nothing of a whole vessel is the label
    of the scan without motion where it lies."""
    device = small("triton_3mm", tail_by_calibre_um=37.5)
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 44.0, 40.0, kind=ARTERY),
            vessel((0.1, 0.0), 80.0, 20.0, 45.0, kind=ARTERY),
            vessel((0.0, 0.33), 5.0, 6.5, 55.0),
            vessel((0.0, 0.27), -4.0, 6.5, 150.0, bed=3),
            vessel((-0.2, 0.0), 95.0, 6.5, 152.0, bed=3),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    scan = Acquisition(tails=1.5)
    by_piece = Policy(
        slab="deep",
        kinds=(3,),
        whole=False,
        level=1.0,
        draw="stroke",
        stroke=(15.0, 0.0, 0.0),
    )
    asked = {**POLICIES, "by_piece": by_piece}
    moved = scan_with(made, 3, scan, [planted(100, [event(20, step_um, 20)])])
    still = scan_with(made, 3, scan, [planted(100)])
    right, down = shown_px
    assert (moved.record["volumes"][0]["shift_px"][20:40] == (-4 * right, 4 * down)).all()

    found = labels(made, moved, policies=asked)
    of_still = labels(made, still, policies=asked)

    # six rows from either break, and the same rows and columns of the eye
    in_the_run = (slice(26, 34), slice(8, 90))
    in_the_eye = (slice(26 - down, 34 - down), slice(8 - right, 90 - right))
    held = [
        name
        for name in found
        if name not in OF_THE_RECORD
        and not name.startswith(("zone", "replica", "removed_flow"))
    ]
    assert len(held) == 29 and "by_piece" in held
    of_whole_vessels = [name for name in held if name in POLICIES and POLICIES[name].whole]
    assert of_whole_vessels == ["policy_thick", "policy_thin", "policy_deep"]
    marking = 0
    for name in held:
        assert np.array_equal(found[name][in_the_run], of_still[name][in_the_eye]), name
        marking += bool(found[name][in_the_run].any())
        if name not in of_whole_vessels:
            assert np.array_equal(found[name][:14], of_still[name][:14]), name
    assert marking >= 18
    for name in ("visible_superficial", "visible_deep", "policy_thin", "by_piece", "calibre"):
        assert found[name][in_the_run].any(), name
        assert not np.array_equal(found[name][20:40], of_still[name][20:40]), name


def test_a_displaced_b_scan_is_cut_by_the_slab_of_the_place_where_it_stands() -> None:
    """The layers sink by 60 um over the field, and a level capillary 100 um deep lies
    below the superficial slab at the left of the picture and in it at the right. The
    B-scans about it read the eye 60 um further along its course. The slab of an
    A-scan is cut where the A-scan stands in the picture, in the acquisition and in
    the labels: displaced along itself, the capillary changes from the deep slab to
    the superficial one at the columns at which it did, in the pictures and in every
    label, where a slab that followed the displaced B-scan would have it change six
    pixels further left."""
    device = small("triton_3mm")
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 6.5, 100.0, speed=1.0),
            vessel((0.0, -0.2), 0.0, 30.0, 96.0, kind=ARTERY, speed=5.0),
        ]
    )
    made = build_scene(*tables, sinking_layers(tables[2], 60.0), device)
    moved = scan_with(made, 0, QUIET, [planted(100, [event(22, (60.0, 0.0), 16)])])
    still = scan_with(made, 0, QUIET, [planted(100)])
    assert (moved.record["volumes"][0]["shift_px"][22:38] == (24, 0)).all()
    assert moved.record["limited"] == 0

    found = labels(made, moved, fine=True, policies=False)
    of_still = labels(made, still, fine=True, policies=False)

    rows = slice(25, 35)
    for slab in ("superficial", "deep"):
        assert np.array_equal(moved.linear[slab][rows], still.linear[slab][rows]), slab
        for name in ("lumen", "centreline", "visible", "visible_kind"):
            label = f"{name}_{slab}"
            assert found[label][rows].any(), label
            assert np.array_equal(found[label][rows], of_still[label][rows]), label
    # the capillary enters the superficial slab between the columns 42 and 53
    upper = (found["centreline_superficial"][rows] > 0).any(axis=0)
    assert upper[53:].all() and not upper[:40].any()
    # the B-scans of the run did read 60 um beside their place, and say so
    assert (found["displacement_um"][22:38] == 60.0).all()
    assert not found["displacement_um"][:22].any() and not found["displacement_um"][38:].any()


# ----------------------------------------------------------------------------
# through a scan in which every B-scan moved
# ----------------------------------------------------------------------------
def steps_of_a_drift(record: dict[str, Any], rows: list[int], least: float) -> np.ndarray:
    """How many fine columns further right and fine rows further down every one of some
    ``rows`` of a scan shows the eye than the one before it, where the drift alone sets
    the two apart and by fewer than ``least`` along either axis: by the shifts of the
    first volume and by the lists of its events and of the strips of rows, for every
    A-scan of every row, and 0 for the first row and behind the last."""
    shift = record["volumes"][0]["shift_px"]
    runs = [*record["volumes"][0]["events"]]
    runs += [one for one in record["strips"] if one["axis"] == 0]
    breaks = {edge for one in runs for edge in (one["line"], one["line"] + one["hold"])}
    steps = np.zeros((len(rows) + 1, len(shift), 2), dtype=int)
    for number, (above, row) in enumerate(zip(rows[:-1], rows[1:]), start=1):
        if breaks & set(range(above + 1, row + 1)):
            continue
        for column in range(len(shift)):
            (above_x, above_y), (x, y) = shift[above, column], shift[row, column]
            right, down = above_x - x, y - above_y
            if max(abs(right), abs(down)) < least:
                steps[number, column] = right, down
    return steps


def laid_on_a_row(
    start: np.ndarray,
    end: np.ndarray,
    edge: float,
    step: np.ndarray,
    below: bool,
    joins: bool,
) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """What a row shows of one straight piece at an edge of its own beside what it reads:
    the nearer half of what lies between it and the row beyond the edge, laid flat on the
    row; and where a picture ``joins`` its rows, a line from where the row shows the
    middle between the two to where the other row shows it. ``step`` is how much further
    right and down the row beyond the edge shows the eye, all in pixels, and ``below``
    says that the edge is the lower one of the row."""
    (ax, ay), (bx, by) = start.tolist(), end.tolist()
    right, down = step.tolist()
    half = (-down if below else down) / 2.0
    middle = edge - down / 2.0
    found = []
    if half > 0:
        low, high = sorted((edge, middle))
        on_row = np.nextafter(edge, -np.inf) if below else edge
        if ay == by:
            if low <= ay <= high:
                found.append(((ax, on_row), (bx, on_row)))
        else:
            first, last = sorted(((low - ay) / (by - ay), (high - ay) / (by - ay)))
            first, last = max(first, 0.0), min(last, 1.0)
            if first <= last:
                ends = (ax + share * (bx - ax) for share in (first, last))
                found.append(tuple((x, on_row) for x in ends))
    if joins and (right or down) and ay != by and 0.0 <= (middle - ay) / (by - ay) <= 1.0:
        column = ax + (middle - ay) / (by - ay) * (bx - ax)
        of_row, of_other = (min, max) if below else (max, min)
        there = column + right, of_other(edge, edge + down / 2.0)
        found.append(((column, of_row(edge, middle)), there))
    return found


def row_by_row(
    scan: Any,
    pixels: int,
    numbers: np.ndarray,
    slab: str | None,
    beside_px: Any,
    draw: Any,
    rank: Any = None,
) -> np.ndarray:
    """The long way round of drawing the pieces of a scene as a scan acquired them: for
    every row of A-scans, and in it for every shift that its A-scans have, the whole
    picture is drawn anew with all the pieces displaced as that shift shows them, and
    those A-scans take their pixels of it. With a slab the pieces are those whose lumen
    has a cell of the slab at the A-scan that shows its middle there. With them is drawn,
    piece by piece, what the row shows of the eye at its two edges beside what it reads
    (:func:`laid_on_a_row`), in a picture with more pixels than A-scans joined to what the
    next row shows."""
    vessels, shift, scans = scan.vessels, scan.shifts[0], len(scan.shifts[0])
    per_fine_pixel = pixels / scan.side
    joins = pixels == scan.pixels and pixels > scans
    start, end = scan.ends(per_fine_pixel)
    # a picture with fewer pixels than A-scans has no pixel for some of its rows
    of_a_scan = ((np.arange(pixels) + 0.5) * scans / pixels).astype(int)
    rows = sorted(set(of_a_scan.tolist()))
    steps = steps_of_a_drift(scan.shot.record, rows, 4 * max(1.0, scans / pixels))
    holder = np.full((pixels, pixels), -1)
    for number, row in enumerate(rows):
        lines = np.flatnonzero(of_a_scan == row)
        as_read = np.concatenate([shift[row], -steps[number], steps[number + 1]], axis=1)
        for sx, sy, *beside in np.unique(as_read, axis=0).tolist():
            pieces = numbers
            if slab is not None:
                middle = np.clip(vessels.middle + np.array([-sx, sy]), 0, scan.side - 1) // 4
                first = scan.scene.slabs[slab].first[middle[:, 1], middle[:, 0]]
                behind = scan.scene.slabs[slab].end[middle[:, 1], middle[:, 0]]
                pieces = numbers[
                    ((vessels.highest < behind) & (vessels.lowest >= first))[numbers]
                ]
            moved = np.array([-sx, sy]) * pixels / scan.side
            a, b = start[pieces] + moved, end[pieces] + moved
            drawn = [(number, tuple(a[at]), tuple(b[at])) for at, number in enumerate(pieces)]
            for below, edge in ((False, float(lines[0])), (True, float(lines[-1] + 1))):
                step = np.array(beside[2:] if below else beside[:2]) * per_fine_pixel
                if not step.any():
                    continue
                near = (np.minimum(a[:, 1], b[:, 1]) <= edge + 4) & (
                    np.maximum(a[:, 1], b[:, 1]) >= edge - 4
                )
                for at in np.flatnonzero(near).tolist():
                    laid = laid_on_a_row(a[at], b[at], edge, step, below, joins)
                    drawn += [(pieces[at], *ends) for ends in laid]
            drawn.sort(key=lambda one: one[0])
            of_pieces = np.array([one[0] for one in drawn], dtype=int)
            ends = [np.array([one[at] for one in drawn]).reshape(-1, 2) for at in (1, 2)]
            held = np.append(of_pieces, -1)[draw(*ends, of_pieces, None)]
            columns = np.flatnonzero((as_read[of_a_scan] == (sx, sy, *beside)).all(axis=1))
            here = np.ix_(lines, columns)
            holder[here] = held[here]
    return holder


def shown_part_by_part(scan: Any) -> Any:
    """The long way round of asking where a scan shows every piece: the shifts of the
    A-scans in turn, the shift of none first, and of each the A-scans that have it. A
    piece is where the first of them shows its middle. One that none of them shows, since
    the drift set two rows apart there, is on the nearer of the two and on the upper where
    both are as near: the same shifts in turn, and of each its rows from the top."""
    vessels, shift = scan.vessels, scan.shifts[0]
    row, column = vessels.row.copy(), vessels.column.copy()
    shown = np.zeros(len(row), dtype=bool)
    shifts = sorted(map(tuple, np.unique(shift.reshape(-1, 2), axis=0).tolist()))
    shifts = sorted(shifts, key=lambda one: one != (0, 0))
    for sx, sy in shifts:
        left = np.flatnonzero(~shown)
        there = vessels.middle[left] + (-sx, sy)
        on_the_field = ((there >= 0) & (there < scan.side)).all(axis=1)
        left, there = left[on_the_field], there[on_the_field]
        reads_so = (shift[there[:, 1] // 4, there[:, 0] // 4] == (sx, sy)).all(axis=1)
        left, there = left[reads_so], there[reads_so]
        column[left], row[left], shown[left] = there[:, 0], there[:, 1], True
    steps = steps_of_a_drift(scan.shot.record, list(range(len(shift))), 4)
    for sx, sy in shifts:
        for piece in np.flatnonzero(~shown).tolist():
            x, y = (vessels.middle[piece] + (-sx, sy)).tolist()
            if not 0 <= x < scan.side:
                continue
            for near in range(max(y // 4 - 1, 0), min(y // 4 + 2, len(shift))):
                if tuple(shift[near, x // 4]) != (sx, sy):
                    continue
                # the fine rows between this row and the one above it, and the one below
                above, below = -steps[near, x // 4, 1], -steps[near + 1, x // 4, 1]
                if 0 < 4 * near - y <= above // 2 or 0 < y - 4 * near - 3 <= (below + 1) // 2:
                    row[piece], column[piece] = min(max(y, 4 * near), 4 * near + 3), x
                    shown[piece] = True
                    break
    reaches = {
        name: vessels.drawable
        & (vessels.highest < slab.end[row // 4, column // 4])
        & (vessels.lowest >= slab.first[row // 4, column // 4])
        for name, slab in scan.scene.slabs.items()
    }
    return vessels._replace(row=row, column=column, in_field=shown, reaches=reaches)


def drifting(name: str, export_pixels: int = 100) -> Preset:
    """A preset with a drift of 3 um from B-scan to B-scan and with two events a volume;
    where a device has two volumes, with a strip along either axis as well."""
    device = small(name, export_pixels=export_pixels)
    strips = (1.0, 1.0) if device.volumes == 2 else (0.0, 0.0)
    more = dataclasses.replace(device.motion, event_rate=2.0, strip_rate=strips)
    return with_drift(dataclasses.replace(device, motion=more), 3.0, 0.5, 0.02)


# A policy that keeps or drops whole vessels of a bed, and asks for their level.
WHOLE_VESSELS = Policy(slab="superficial", kinds=(2, 3), level=1.2, draw="line")


@pytest.mark.parametrize(
    "name, pixels", [("plex_3mm", 100), ("angiovue_3mm", 230), ("angiovue_3mm", 60)]
)
def test_a_scan_in_which_every_b_scan_moved_has_the_labels_of_its_parts(
    name: str, pixels: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With a drift nearly every B-scan is a part of the picture of its own. All parts are
    drawn at one go, each piece in a window of the picture for every part that shows it,
    and the labels are those of the long way round, in which every row is drawn by itself
    out of a drawing of the whole picture: every array to the byte, the lines, the strokes
    and the calibre, the kinds, what the scan can show, and the policies, those among them
    that ask where the scan shows a piece. What lies between two rows that the drift set
    apart is on the nearer of the two, and is not where an event or a strip begins or
    ends. So it is on the grid of the A-scans, on a finer one, where the rows are joined,
    and on one with fewer pixels than A-scans, for events and strips on top of the drift,
    and however few pieces are laid on the picture at a time."""
    eye = little_eye()
    made = build_scene(*eye, sinking_layers(eye[2], 60.0), drifting(name, pixels))
    shot = acquire(made, 4, Acquisition(motion=1.5))
    shift = shot.record["volumes"][0]["shift_px"]
    parts = len(np.unique(shift.reshape(-1, 2), axis=0))
    assert parts > 60 and mostly_displaced(shift)
    # at many borders of rows the drift leaves fine rows of the eye out, and at some an
    # event or a strip sets two rows apart
    steps = steps_of_a_drift(shot.record, list(range(100)), 4)
    assert (steps[..., 1] < 0).any(axis=1).sum() > 20
    assert (shift[1:] != shift[:-1]).any(axis=(1, 2)).sum() > steps.any(axis=(1, 2)).sum()
    slabs = ["superficial", "all"]
    of_the_slabs = {one: rule for one, rule in POLICIES.items() if rule.slab in slabs}
    asked = {**of_the_slabs, "of_whole_vessels": WHOLE_VESSELS}
    found = labels(made, shot, slabs, policies=asked)

    monkeypatch.setattr(lb, "_PAIRS_AT_A_TIME", 700)
    in_batches = labels(made, shot, slabs, policies=asked)
    monkeypatch.setattr(lb, "_in_parts", row_by_row)
    monkeypatch.setattr(lb._Scan, "shown", property(shown_part_by_part))
    the_long_way = labels(made, shot, slabs, policies=asked)

    assert list(found) == list(in_batches) == list(the_long_way)
    for label, array in the_long_way.items():
        assert np.array_equal(found[label], array), label
        assert np.array_equal(in_batches[label], array), label
    marking = [label for label in found if found[label].any()]
    assert {"calibre", "centreline_kind", "policy_large", "of_whole_vessels"} <= set(marking)
    assert found["policy_thin"].any() and found["visible_kind_superficial"].any()


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_3mm"])
def test_the_labels_lie_where_the_seams_have_laid_the_vessels(name: str) -> None:
    """Scans without a drift, an event and a strip, in which the eye makes some steps of its
    own of 30 um along x and 15 um along y in the root mean square, on a device of one volume
    and on one of two, whose volumes have each a walk of their own: the shift of every B-scan,
    a row of the first volume and a column of the second, is the walk of these steps, in whole
    fine pixels. Fine pixel by fine pixel the lumen of every slab, kind and bed is the mean of
    what the volumes read of that of the scan at rest, each where its walk laid the B-scan.
    With one volume every label that a picture can be asked about lies within three tenths of
    a pixel of the picture of its slab, where the labels of the scan at rest lie two pixels
    and more beside it."""
    device = small(name)
    calm = dataclasses.replace(device.motion, event_rate=0.0, strip_rate=(0.0, 0.0))
    device = dataclasses.replace(device, motion=calm)
    made = build_scene(*little_eye(), FLAT, with_seams(device, 8.0, (30.0, 15.0), again=0.25))
    shot = acquire(made, 5, dataclasses.replace(QUIET, motion=1.0))
    shifts = []
    for number, volume in enumerate(shot.record["volumes"]):
        walk = walk_of_the_seams(5, number, 100, 0.08, 0.25, (30.0, 15.0))
        of_lines = np.clip(np.rint(walk / 2.5), -24, 24).astype(int)
        assert 5 <= (np.diff(of_lines, axis=0) != 0).any(axis=1).sum() <= 20
        shift = np.repeat(of_lines[:, None], 100, axis=1)
        shifts.append(shift if number == 0 else shift.transpose(1, 0, 2))
        assert volume["events"] == [] and np.array_equal(volume["shift_px"], shifts[-1])
    assert len(shifts) == device.volumes and shot.record["strips"] == []

    found, at_rest = (labels(made, one, fine=True) for one in (shot, acquire(made, 5, QUIET)))
    of_a_place = [
        label
        for label in found
        if label.endswith("_fine") and label.startswith(("lumen_", "bed_"))
    ]
    assert len(of_a_place) >= 9
    for label in of_a_place:
        reads = [read_through(at_rest[label], shift) for shift in shifts]
        inside = np.logical_and.reduce([one for _, one in reads])
        mean = np.mean([read for read, _ in reads], axis=0, dtype=np.float64)
        assert inside.mean() > 0.9
        np.testing.assert_allclose(found[label][inside], mean[inside], atol=1e-6)
        moved = np.abs(found[label] - at_rest[label]).max() > 0.4
        assert moved or not at_rest[label].any(), label
    if device.volumes == 2:
        return
    (moved,) = ((shift != 0).any(axis=-1) for shift in shifts)
    for label, (a_map, slab) in held_against_a_picture(found, list(device.slabs)).items():
        away, fit = away_from_the_picture(shot.linear[slab], a_map, moved)
        assert away <= 0.3 and fit > 0.25, (label, away, fit)
    not_following = held_against_a_picture(at_rest, list(device.slabs))
    for label in ("lumen_superficial", "centreline_deep", "visible_all", "policy_large"):
        a_map, slab = not_following[label]
        assert away_from_the_picture(shot.linear[slab], a_map, moved)[0] > 2.0, label


@pytest.fixture(scope="module")
def drifting_device() -> Preset:
    """A device of one volume with a drift of the tests' own, on their pattern and without
    events: a break in one of its pictures would be one that the drift made. Its step is
    about that of the preset that has a drift, 0.9 fine pixels."""
    device = small("plex_3mm")
    assert device.volumes == 1
    calm = dataclasses.replace(device.motion, event_rate=0.0)
    return with_drift(dataclasses.replace(device, motion=calm), 2.2, 0.0, 0.02)


def test_a_vessel_along_the_b_scans_keeps_its_line_wherever_the_drift_lays_them(
    drifting_device: Preset,
) -> None:
    """Between two B-scans that the drift set apart lie fine rows of the eye that no A-scan
    has, though the beam of both rows covers them. A level capillary along the B-scans, at
    twelve places and in four scans of each, lies between two rows in some of them: it has
    its line in every column all the same, on the nearer of the two rows, the scan is said
    to show it, and a policy that asks piece by piece for half the level of its ridge
    draws it. Without that rule its line would be gone from the whole picture, where the
    picture has the vessel, and its pieces would be asked beside it, at their place in the
    eye."""
    between, brightness, beside_it = 0, [], []
    for number in range(12):
        y_mm = -0.2 + 0.0329 * number
        made = build_scene(
            *network([vessel((0.0, y_mm), 0.0, 6.5, 50.0)]), FLAT, drifting_device
        )
        # half the level of the ridge in a scan at rest, over what hides a vessel in a scan
        # without noise, which is one grey level
        ridge = acquire(made, 1, QUIET, ["superficial"]).clean["superficial"].max()
        half = 0.5 * float(ridge) / (drifting_device.display.white / 255.0)
        by_piece = Policy(
            slab="superficial", kinds=(3,), whole=False, draw="stroke", level=half
        )
        # the row of the axis on the fine pixels of the field
        axis = (0.5 - y_mm) * 400
        for seed in (1, 2, 3, 4):
            shot = acquire(made, seed, dataclasses.replace(QUIET, motion=1.0))
            found = labels(made, shot, ["superficial"], policies={"by_piece": by_piece})
            read_from = 4 * np.arange(100) - shot.record["volumes"][0]["shift_px"][:, 0, 1]
            away = np.abs(read_from + 2.0 - axis)
            on_line = found["centreline_superficial"] > 0
            assert on_line.any(axis=0).all(), (number, seed)
            rows = np.flatnonzero(on_line.any(axis=1))
            assert away[rows].min() == away.min(), (number, seed)
            assert found["visible_superficial"].any(axis=0).all(), (number, seed)
            assert found["by_piece"].any(axis=0).all(), (number, seed)
            if not ((read_from <= axis) & (axis < read_from + 4)).any():
                assert (away[rows] == away.min()).all()
                between += 1
                # the picture has the vessel there, on the row that has the line
                clean = shot.clean["superficial"]
                brightness.append(clean[rows[0]].mean() / clean.max(axis=0).mean())
                beside_it.append(clean[int(axis) // 4].mean() / clean.max(axis=0).mean())
    assert between >= 4 and min(brightness) > 0.95 and min(beside_it) < 0.4


def test_a_break_that_an_event_makes_stays_a_break() -> None:
    """What an event leaves out of the eye is on no row: where it begins two fine rows
    further down than the row above it ends, a level vessel between the two has no line,
    no stroke and no piece that the scan shows. The same displacement of the same rows
    without an event in the list of the volume is the drift's: the vessel then lies on the
    last row above."""
    device = small("plex_3mm", smooth_px=0.0)
    # the A-scans of the rows from 40 on read two fine rows below their place: the eye
    # has nothing of its fine rows 160 and 161 in the picture
    level = vessel((0.0, 0.5 - 160.9 / 400), 0.0, 6.5, 50.0)
    made = build_scene(*network([level, vessel((0.0, 0.3), 0.0, 6.5, 50.0)]), FLAT, device)
    step = event(40, (0.0, -5.0), 60)
    by_an_event = planted(100, [step])
    by_the_drift = dataclasses.replace(by_an_event, events=())
    strokes = Policy(slab="superficial", kinds=(3,), whole=False, draw="stroke")
    found = {}
    for what, plan in (("event", by_an_event), ("drift", by_the_drift)):
        shot = scan_with(made, 1, QUIET, [plan])
        shift = shot.record["volumes"][0]["shift_px"]
        assert (shift[40:] == (0, -2)).all() and not shift[:40].any()
        found[what] = labels(made, shot, ["superficial"], policies={"strokes": strokes})
    for name in ("centreline_superficial", "strokes"):
        assert not found["event"][name][30:50].any(), name
        assert found["drift"][name][39].all() and not found["drift"][name][41:50].any(), name
        # the other vessel has its line either way
        assert found["event"][name][18:22].any(axis=0).all(), name
    # and so has a strip of rows, on a device whose merged picture has them
    two = small("angiovue_3mm", smooth_px=0.0)
    made = build_scene(*network([level]), FLAT, two)
    still = planted(100)
    moved = scan_with(made, 1, QUIET, [still, still], [strip(0, 40, (0.0, -5.0), 60)])
    assert not labels(made, moved, ["superficial"], policies=False)[
        "centreline_superficial"
    ].any()


@pytest.mark.parametrize("degrees", [90.0, 45.0, 10.0])
def test_a_line_does_not_break_with_the_drift_in_a_picture_of_more_pixels(
    drifting_device: Preset, degrees: float
) -> None:
    """A picture with more pixels than A-scans is resized from them, and has no gap where
    the drift lays two rows apart: the line of one capillary is one part there as in the
    picture with a pixel for an A-scan, however it runs. Where an event sets two rows
    apart, it is two."""
    eight = np.ones((3, 3), dtype=int)
    line = network([vessel((0.003, 0.0), degrees, 6.5, 50.0)])
    steps = []
    for pixels in (100, 341):
        device = dataclasses.replace(drifting_device, export_pixels=pixels)
        made = build_scene(*line, FLAT, device)
        for seed in range(1, 7):
            shot = acquire(made, seed, dataclasses.replace(QUIET, motion=1.0))
            found = labels(made, shot, ["superficial"], policies=False)
            assert ndimage.label(found["centreline_superficial"] > 0, eight)[1] == 1
            shift = shot.record["volumes"][0]["shift_px"][:, 0]
            steps.append(np.abs(np.diff(shift, axis=0)).max(axis=0))
        by_an_event = scan_with(made, 1, QUIET, [planted(100, [event(50, (30.0, 0.0), 50)])])
        found = labels(made, by_an_event, ["superficial"], policies=False)
        assert ndimage.label(found["centreline_superficial"] > 0, eight)[1] == 2
    # the walk of these scans has steps of two and three fine pixels along either axis
    assert np.max(steps, axis=0).min() >= 2 and np.max(steps) == 3


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_3mm"])
def test_a_volume_read_whole_gives_what_it_gives_read_in_parts(
    eye: Tables, name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Of a volume of which more than half of the A-scans are displaced every A-scan
    reads the whole fine grid at its place, in the acquisition and in the labels, and the
    scene keeps nothing for it; of any other volume the displaced A-scans are read in
    parts of the grid, beside what the scene keeps for the rest. Which of the two a scan
    takes changes no picture, no map and no label, to the bit: a scan with a drift, with
    every form of a preset that acts on what an A-scan reads, is taken both ways."""
    made = build_scene(*eye, sinking_layers(eye[2], 60.0), with_every_form(drifting(name)))
    scan = Acquisition(motion=1.5, floaters=1)

    def taken() -> tuple[Shot, dict[str, np.ndarray], int]:
        made.forget_beams()
        shot = acquire(made, 4, scan)
        kept = made.cached_nbytes
        return shot, labels(made, shot, fine=True), kept

    shot, whole, kept = taken()
    assert all(mostly_displaced(volume["shift_px"]) for volume in shot.record["volumes"])
    assert kept == 0 and made.cached_nbytes == 0
    for module in (acquisition, lb):
        monkeypatch.setattr(module, "mostly_displaced", lambda shifts: False)
    in_parts_shot, in_parts, kept = taken()
    assert kept > 0 and made.cached_nbytes > kept
    assert digests(shot, record=True) == digests(in_parts_shot, record=True)
    assert list(whole) == list(in_parts)
    for label, array in whole.items():
        assert np.array_equal(array, in_parts[label]), label


def test_a_volume_is_mostly_displaced_when_more_than_half_of_its_a_scans_are() -> None:
    shift = np.zeros((4, 4, 2), dtype=np.int64)
    assert not mostly_displaced(shift)
    # half of the A-scans are not more than half, along either axis of a shift
    shift[:2, :, 0] = 3
    assert not mostly_displaced(shift)
    shift[2, 1, 1] = -1
    assert mostly_displaced(shift)


def test_the_tiles_of_a_volume_hold_every_a_scan_once_with_its_shift() -> None:
    """The picture of a volume is cut into rectangles of A-scans that read alike: every
    A-scan lies in one tile, which has its shift. The tiles stand band by band from the
    top down and from left to right, neighbours in a band differ, and a band ends where a
    row reads otherwise than the one above it. The tiles of one shift have one number, the
    shift of none the first. A picture with any number of pixels is cut alike into tiles
    of its pixels, each of which is of the A-scan that holds its centre; and where the
    drift alone set two of its rows apart, by less than an A-scan or than a row, the tiles
    at either side know by how much. Held on volumes of rows and of columns that are
    displaced at random, with strips across them, and on one that is not displaced."""
    numbers = np.random.default_rng(12)
    joined = 0
    for trial in range(60):
        scans = int(numbers.integers(1, 14))
        shift = np.zeros((scans, scans, 2), dtype=np.int64)
        if trial:
            of_rows, of_columns = (
                numbers.integers(-2, 3, (scans, 2)) * (numbers.random((scans, 1)) < share)
                for share in ((0.9, 0.2) if trial % 2 else (0.1, 1.0))
            )
            shift = of_rows[:, None, :] + of_columns[None, :, :]
        tiles = lb._tiles(shift)
        count = len(tiles.part)
        assert tiles.still == (not shift.any()) and (not tiles.still or count == 1)
        held = np.zeros((scans, scans), dtype=int)
        for tile in range(count):
            (top, bottom), (left, right) = tiles.rows[tile], tiles.columns[tile]
            held[top:bottom, left:right] += 1
            assert (shift[top:bottom, left:right] == tiles.shift[tile]).all()
        assert (held == 1).all()

        bands = [
            range(first, behind) for first, behind in zip(tiles.band[:-1], tiles.band[1:])
        ]
        assert [tile for band in bands for tile in band] == list(range(count))
        previous = None
        for band in bands:
            assert (tiles.rows[list(band)] == tiles.rows[band[0]]).all()
            assert tiles.columns[band[0], 0] == 0 and tiles.columns[band[-1], 1] == scans
            for one, other in zip(band[:-1], band[1:]):
                assert tiles.columns[one, 1] == tiles.columns[other, 0]
                assert (tiles.shift[one] != tiles.shift[other]).any()
            row = shift[tiles.rows[band[0], 0]]
            assert previous is None or (row != previous).any()
            previous = row
        by_part = {
            int(part): tuple(one) for part, one in zip(tiles.part, tiles.shift.tolist())
        }
        assert sorted(by_part) == list(range(len(set(by_part.values()))))
        assert list(by_part.values()).count((0, 0)) <= 1
        assert (0, 0) not in by_part.values() or by_part[0] == (0, 0)

        assert not tiles.step.any() and not tiles.between.any()
        by_the_drift = numbers.random(scans - 1) < 0.7
        for pixels in (scans, 2 * scans + 3, max(1, scans - 2)):
            of_picture = lb._tiles_of_picture(shift, by_the_drift, pixels)
            of_a_scan = [int((pixel + 0.5) * scans / pixels) for pixel in range(pixels)]
            least = 4 * max(1.0, scans / pixels)
            held = np.zeros((pixels, pixels), dtype=int)
            for tile in range(len(of_picture.part)):
                (top, bottom), (left, right) = of_picture.rows[tile], of_picture.columns[tile]
                assert of_picture.first[tile].tolist() == [left, top]
                assert of_picture.last[tile].tolist() == [right, bottom]
                held[top:bottom, left:right] += 1
                read = shift[np.ix_(of_a_scan[top:bottom], of_a_scan[left:right])]
                sx, sy = of_picture.shift[tile].tolist()
                assert (read == (sx, sy)).all()
                assert of_picture.moved[tile].tolist() == [-sx, sy]
                # the step to the rows beyond the upper and beyond the lower border
                for border, (own, beyond) in enumerate(
                    ((top, top - 1), (bottom - 1, bottom))
                ):
                    step = of_picture.step[tile, border].tolist()
                    between = of_picture.between[tile, border]
                    if not 0 <= beyond < pixels:
                        assert step == [0, 0] and between == 0
                        continue
                    one, other = sorted((of_a_scan[own], of_a_scan[beyond]))
                    for column in range(left, right):
                        there = shift[of_a_scan[beyond], of_a_scan[column]]
                        apart = [sx - int(there[0]), int(there[1]) - sy]
                        if not by_the_drift[one:other].all() or max(map(abs, apart)) >= least:
                            apart = [0, 0]
                        assert step == apart
                    # the upper row reads less far down than the lower begins
                    left_out = step[1] if border == 0 else -step[1]
                    assert between == max(left_out, 0)
                    joined += between > 0
            assert (held == 1).all()
            # a row at a step is a band of its own, with as many rows as its A-scan has
            if of_picture.step.any():
                heads = of_picture.band[:-1]
                assert [of_a_scan[row] for row in of_picture.rows[heads, 0]] == sorted(
                    set(of_a_scan)
                )
    assert joined > 100


def test_the_drawings_of_a_picture_do_not_grow_with_the_number_of_its_parts(
    eye: Tables, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The labels of a scan ask the raster for as many drawings when a hundred B-scans each
    read a place of their own as when none is displaced, and give it no more than a few
    times as many pieces: a piece is drawn for the B-scans that show it, and not for every
    part of the picture."""
    asked: list[int] = []

    def counted(draw: Any) -> Any:
        def drawn(start: np.ndarray, *more: Any, **named: Any) -> np.ndarray:
            asked.append(len(start))
            return draw(start, *more, **named)

        return drawn

    for name in ("lines", "strokes"):
        monkeypatch.setattr(raster, name, counted(getattr(raster, name)))
    made = build_scene(*eye, FLAT, drifting("plex_3mm"))
    calls, pieces, parts = [], [], []
    for amount in (0.0, 1.0):
        shot = acquire(made, 4, Acquisition(motion=amount, tails=0.0))
        asked.clear()
        labels(made, shot)
        calls.append(len(asked))
        pieces.append(sum(asked))
        shift = shot.record["volumes"][0]["shift_px"]
        parts.append(len(np.unique(shift.reshape(-1, 2), axis=0)))
    assert parts[0] == 1 and parts[1] > 70
    assert calls[1] == calls[0] > 10 and pieces[0] < pieces[1] < 6 * pieces[0]


# ----------------------------------------------------------------------------
# through the scan: lines, blinks, shadows, and where a scan left its marks
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm", "plex_3mm"])
def test_the_lines_of_a_picture_that_differ_are_those_that_the_labels_mark(
    eye: Tables, name: str
) -> None:
    """The nominal scan of a device with a blink, and the same scan without motion and
    without the blink: the lines of a picture that differ between the two are those
    that ``bright_lines``, ``dark_lines``, ``blink`` or ``displacement_um`` mark. Every
    B-scan that the labels mark from end to end differs somewhere, and no pixel
    differs that is further from a marked one than the smoothing of the preset
    reaches. On an AngioVue, whose display treats every pixel by itself, the grey
    levels say the same."""
    made = build_scene(*eye, FLAT, small(name))
    reach = int(4.0 * made.preset.smooth_px + 0.5)
    lines_marked = 0
    for seed in (0, 1, 2):
        moving = acquire(made, seed, Acquisition(blinks=1))
        still = acquire(made, seed, Acquisition(motion=0.0))
        found = labels(made, moving, policies=False)
        acted = marked_by_the_record(found)
        assert not marked_by_the_record(labels(made, still, policies=False)).any()
        assert 0.03 < acted.mean() < 0.9, seed
        near = ndimage.maximum_filter(acted, size=2 * reach + 1)
        of_first, of_second = acted.all(axis=1), acted.all(axis=0)
        # a mark is a whole B-scan: a row in the first volume, a column in the second
        assert np.array_equal(acted, of_first[:, None] | of_second[None, :])
        assert made.preset.volumes == 2 or not of_second.any()
        lines_marked += int(of_first.sum() + of_second.sum())
        for slab in made.preset.slabs:
            changed = moving.linear[slab] != still.linear[slab]
            assert not changed[~near].any(), (seed, slab)
            assert changed[of_first].any(axis=1).all(), (seed, slab)
            assert changed[:, of_second].any(axis=0).all(), (seed, slab)
            if name == "angiovue_3mm":
                assert np.array_equal(moving.images[slab][~near], still.images[slab][~near])
    assert reach == 2 and lines_marked > 20


@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
def test_the_labels_of_where_a_scan_left_its_marks_are_the_maps_of_its_record(
    eye: Tables, name: str
) -> None:
    """Nine labels say where an artifact acted, and each is a map of the record of the
    shot: the three masks of where a tail acted, for every slab of which the shot has
    a picture, the bright and the dark lines, the blinks, how far an A-scan read from
    its place and how far apart two volumes read, and the reflectance. A scan with
    three times the motion of a device whose events have bright lines, dark lines and
    none, with two blinks, floaters, a tilt and tails."""
    of_device = dataclasses.replace(
        preset(name).motion,
        bright_share=0.4,
        dark_share=0.4,
        raise_share=0.2,
        raise_mean=0.025,
    )
    made = build_scene(*eye, FLAT, small(name, motion=of_device))
    scan = Acquisition(motion=3.0, blinks=2, floaters=3, tilt=0.2, tails=1.5)
    shot = acquire(made, 2, scan, ["superficial", "deep"])
    record = shot.record

    found = labels(made, shot, ["deep", "all"], policies=False)

    of_scan = {name: of for name, of in OF_THE_RECORD.items() if "<slab>" not in name}
    assert len(of_scan) == 6
    for label, entry in of_scan.items():
        assert found[label].dtype == record[entry].dtype == np.dtype(LABELS[label]["dtype"])
        assert np.array_equal(found[label], record[entry]), label
        assert not np.shares_memory(found[label], record[entry]), label
    # of the two slabs asked for one has a picture: its masks are in the labels
    of_tails = [label for label in found if label.startswith(("replica", "removed_flow"))]
    assert of_tails == ["replica_deep", "replica_left_deep", "removed_flow_deep"]
    for mask in ("replica", "replica_left", "removed_flow"):
        assert found[f"{mask}_deep"].dtype == bool
        assert np.array_equal(found[f"{mask}_deep"], record[mask]["deep"])
    assert found["replica_deep"].sum() > 100
    # every one of the six says something of this scan
    assert found["blink"].any() and (found["dark_lines"] < 1).any()
    assert (found["bright_lines"] > 0).any() and (found["bright_lines"] <= 1).all()
    assert found["displacement_um"].max() > 20.0 and found["reflectance_log10"].min() < -0.2
    assert (found["doubling_um"] > 0).any() == (made.preset.volumes == 2)
    assert not found["bright_lines"][found["blink"]].any()

    # on another grid than that of the A-scans a map is resampled as a share is, and a
    # truth value holds from one half on
    wider = build_scene(*eye, FLAT, small(name, motion=of_device, export_pixels=250))
    shot = acquire(wider, 2, scan, ["deep"])
    resampled = labels(wider, shot, policies=False)
    for label, entry in of_scan.items():
        of_record = shot.record[entry]
        assert resampled[label].shape == (250, 250), label
        assert resampled[label].dtype == of_record.dtype, label
        values = of_record.astype(np.float64)
        assert float(resampled[label].mean()) == pytest.approx(
            float(values.mean()), abs=0.02 * float(np.ptp(values)) + 1e-9
        ), label
        assert resampled[label].min() >= values.min() - 1e-6, label
        assert resampled[label].max() <= values.max() + 1e-6, label
    # 2.5 pixels of the picture to an A-scan: the band of a blink begins where it begins
    band = np.flatnonzero(shot.record["blink"][:, 0])
    rows = np.flatnonzero(resampled["blink"][:, 0])
    assert abs(rows[0] - 2.5 * band[0]) <= 1.5 and abs(len(rows) - 2.5 * len(band)) <= 4
    assert resampled["replica_deep"].shape == (250, 250)


def test_a_dark_line_and_a_blink_take_a_vessel_out_of_what_the_scan_can_show(
    eye: Tables,
) -> None:
    """A B-scan with a dark line shows what its gain leaves of the flow, and a B-scan
    that a blink took shows nothing. Six dark B-scans with a gain of 0.01 and a blink
    over eight, in the nominal scan of a device with one volume: no vessel is in what
    the scan can show there, and no policy that asks every piece or every pixel
    whether it is seen marks one, while the lumens and the lines of the network are
    where they were and the strokes of the large vessels, which are asked for their
    lumen alone, run through. A policy that keeps or drops whole vessels asks the
    whole vessel: one that is seen along most of its course is drawn through the
    lines, as it is drawn through the dark stretches that the speckle leaves. On a
    device with two volumes the second volume has those B-scans as well, at half
    their strength: the wide vessels stay. And the band of a blink has no static
    noise, in the picture and in the level that hides a vessel: what the second
    volume shows of a capillary there stands many times as high above one grey level
    as a capillary stands above the noise anywhere else."""
    dark = [event(line, kind="dark", gain=0.01, width=2) for line in (30, 32, 34)]
    band = [{"line": 60, "lines": 8}]
    inside = (slice(32, 34), slice(62, 66))
    nominal = Acquisition()
    lines_of_whole_vessels = Policy(slab="superficial", kinds=(1, 2, 3))
    asked = {
        **POLICIES,
        "every_pixel_seen": EVERY_PIXEL_SEEN,
        "lines_whole": lines_of_whole_vessels,
        "lines_by_piece": dataclasses.replace(lines_of_whole_vessels, whole=False),
        "far_above_the_level": Policy(
            slab="superficial", kinds=(3,), whole=False, level=10.0, draw="stroke"
        ),
    }
    by_volumes = {}
    for name in ("triton_3mm", "angiovue_3mm"):
        made = build_scene(*eye, FLAT, small(name))
        nothing = [planted() for _ in range(made.preset.volumes)]
        quiet = scan_with(made, 3, nominal, nothing)
        shot = scan_with(made, 3, nominal, [planted(100, dark, band), *nothing[1:]])
        found = labels(made, shot, fine=True, policies=asked)
        still = labels(made, quiet, fine=True, policies=asked)
        by_volumes[made.preset.volumes] = (found, still, shot, quiet)

        assert not found["displacement_um"].any() and not found["bright_lines"].any()
        assert np.array_equal(np.flatnonzero(found["blink"][:, 0]), np.arange(60, 68))
        gain = 0.01 if made.preset.volumes == 1 else 0.505
        assert found["dark_lines"][30:36, 7].tolist() == [np.float32(gain)] * 6
        assert (np.delete(found["dark_lines"], np.arange(30, 36), axis=0) == 1).all()
        # the network is where it was
        for label in found:
            if label.startswith(("lumen", "bed", "calibre", "centreline", "zone_outline")):
                assert np.array_equal(found[label], still[label]), label
        assert np.array_equal(found["zone_superficial"], still["zone_superficial"])
        assert np.array_equal(found["policy_large"], still["policy_large"])
        assert all(found["policy_large"][rows].sum() > 5 for rows in inside)
        # and six rows and more away from the lines the scan shows what it showed
        away = np.ones(100, dtype=bool)
        away[24:42], away[54:74] = False, False
        # (the level of policy_all is counted on the whole picture, lines and all)
        unmoved = ("visible_superficial", "visible_deep", "visible_all", "every_pixel_seen")
        for label in unmoved:
            assert np.array_equal(found[label][away], still[label][away]), label

    found, still, shot, quiet = by_volumes[1]
    assert POLICIES["policy_thick"].seen and not POLICIES["policy_large"].seen
    for rows in inside:
        for slab in ("superficial", "deep", "all"):
            assert still[f"visible_{slab}"][rows].sum() > 25, slab
            assert not found[f"visible_{slab}"][rows].any(), slab
            assert not found[f"visible_kind_{slab}"][rows].any(), slab
        for policy in ("every_pixel_seen", "policy_thick", "lines_by_piece"):
            assert still[policy][rows].sum() > 5, policy
            assert not found[policy][rows].any(), policy
        assert not found["policy_all"][rows].any()
        # the whole vessels that the scan without the lines shows are shown by this
        # scan as well, and drawn as wholes
        through = found["lines_whole"][rows].sum()
        assert through > 0.8 * still["lines_whole"][rows].sum() > 10
    # the pictures say the same: a blink leaves nothing of a B-scan, and a dark line
    # the static noise of its tissue
    picture, before = shot.linear["superficial"], quiet.linear["superficial"]
    assert picture[62:66].max() < 0.01 < before[62:66].mean()
    assert picture[32:34].mean() < 0.6 * before[32:34].mean()
    assert np.array_equal(picture[:24], before[:24])

    found, still, shot, quiet = by_volumes[2]
    for rows in inside:
        wide = np.isin(still["visible_kind_superficial"][rows], (ARTERY, VEIN))
        kinds = found["visible_kind_superficial"][rows][wide]
        assert wide.sum() > 15 and np.isin(kinds, (ARTERY, VEIN)).mean() > 0.6
    in_the_dark = found["visible_superficial"][32:34].sum()
    assert 0 < in_the_dark < still["visible_superficial"][32:34].sum()
    # no noise in the band of the blink: a quarter of its pixels and more are as good
    # as black, where the same scan without the blink has next to no such pixel, and
    # the capillaries stand ten levels high and more there, and nowhere else
    picture, before = shot.linear["superficial"], quiet.linear["superficial"]
    assert (picture[62:66] < 0.001).mean() > 0.25 > 5 * (before[62:66] < 0.001).mean()
    assert found["far_above_the_level"][62:66].sum() > 20
    assert not found["far_above_the_level"][:58].any()
    assert not still["far_above_the_level"].any()
    # a device with one volume has nothing to show in the band
    of_one_volume = by_volumes[1][0]["far_above_the_level"]
    assert not of_one_volume[62:66].any() and not of_one_volume[:58].any()


# The policies of the table for the superficial slab, and with them the strokes of the
# large vessels drawn for that slab: the one rule of the table that does not ask whether
# a vessel is seen.
POLICIES_OF_THE_SLAB = {
    **{name: record for name, record in POLICIES.items() if record.slab == "superficial"},
    "without_asking": dataclasses.replace(POLICIES["policy_large"], slab="superficial"),
}
# A level, in units of the level that hides a vessel, that a capillary of 6.5 um with
# fast blood passes in a scan without static noise, and does not pass with half of its
# flow.
LEVEL_OF_A_CAPILLARY = 60.0


def three_bands() -> Tables:
    """Nine level vessels in a field of 1 mm, three in each third of it from top to
    bottom: two capillaries and an artery of 30 um, which rise by two degrees along x
    and by three and a half pixels over the field. Each lies in one third from end to
    end, so that a whole vessel is under one reflectance."""
    vessels = []
    for top in (0.44, 0.10, -0.22):
        vessels += [
            vessel((0.0, top), 2.0, 6.5, 50.0, speed=2.0),
            vessel((0.0, top - 0.08), 2.0, 6.5, 55.0, speed=2.0),
            vessel((0.0, top - 0.17), 2.0, 30.0, 45.0, kind=ARTERY, speed=5.0),
        ]
    return network(vessels)


@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
def test_what_a_scan_can_show_under_a_shadow_is_what_its_pictures_show_there(
    name: str,
) -> None:
    """The reflectance of a scan takes flow away: on every device under a deep shadow,
    where the signal is masked, and on a device whose flow signal follows the
    reflectance wherever the reflectance of a place falls below that of the scan. A
    reflectance of the test's own in three bands from top to bottom, each with two
    capillaries and an artery of its own: as the median scan, with half of the flow,
    and with none. The labels mark from a grey level on what the mean of sixteen
    pictures has from that level on, band by band. A level in units of the noise that
    a capillary passes with all of its flow, it does not pass with half of it. And
    where no flow is left, nothing is in what the scan can show and no policy that
    asks whether a vessel is seen draws a vessel, while the lumens, the lines and the
    strokes of the large vessels, which are not asked, are where they are in the scan
    of the median reflectance."""
    device = small(name)
    tables = three_bands()
    made = build_scene(*tables, FLAT, device)
    # half of the flow: three quarters of a decade below the median scan on a device
    # that masks its signal from half a decade on, and a factor of two on a device
    # whose flow signal follows the reflectance
    half = -0.75 if device.flow_coupling == 0 else -math.log10(2.0)
    planted_log10 = np.zeros((100, 100))
    planted_log10[34:67], planted_log10[67:] = half, -1.25
    bands = {"whole": slice(2, 30), "half": slice(38, 63), "none": slice(71, 98)}
    left_of_flow = compose.flow_factor(planted_log10, 0.0, device.flow_coupling)
    assert left_of_flow[[10, 50, 90], 0] == pytest.approx([1.0, 0.5, 0.0])

    shots = [
        scan_with(made, seed, CORE, slabs=["superficial"], reflectance=planted_log10)
        for seed in range(16)
    ]
    plain = acquire(made, 0, CORE, ["superficial"])
    of_record = shots[0].record["reflectance_log10"]
    assert np.array_equal(of_record, planted_log10.astype(np.float32))
    with np.errstate(under="ignore"):
        mean = np.mean([shot.linear["superficial"] for shot in shots], axis=0)
    display, white = device.display, shots[0].record["white"]
    grey = grey_levels(mean, display.black, white, display.gamma, display.levels)
    by_grey = {
        f"from_{cut}": Policy(
            slab="superficial",
            kinds=(1, 2, 3),
            whole=False,
            seen=False,
            draw="expected",
            grey=float(cut),
        )
        for cut in (30, 60)
    }
    from_a_level = Policy(slab="superficial", kinds=(3,), level=LEVEL_OF_A_CAPILLARY)
    asked = {**POLICIES_OF_THE_SLAB, **by_grey, "from_a_level": from_a_level}

    found = labels(made, shots[0], ["superficial"], policies=asked)
    of_plain = labels(made, plain, ["superficial"], policies=asked)

    for cut in (30, 60):
        marked = found[f"from_{cut}"]
        for band in ("whole", "half"):
            rows = bands[band]
            assert (grey[rows] >= cut).sum() > 250, (cut, band)
            assert dice(marked[rows], grey[rows] >= cut) > 0.88, (cut, band)
        assert not marked[bands["none"]].any() and not (grey[bands["none"]] >= cut).any()
        # with half of the flow fewer pixels reach a grey level
        assert (
            marked[bands["half"]].sum() < 0.9 * of_plain[f"from_{cut}"][bands["half"]].sum()
        )
        assert np.array_equal(marked[bands["whole"]], of_plain[f"from_{cut}"][bands["whole"]])
    # a level is a level: the capillaries pass it with all of their flow and not with
    # half of it
    assert all(of_plain["from_a_level"][rows].sum() > 150 for rows in bands.values())
    passed = {band: int(found["from_a_level"][rows].sum()) for band, rows in bands.items()}
    assert passed["whole"] > 150 and passed["half"] == passed["none"] == 0
    # where no flow is left: nothing that a scan can show, and no policy that asks
    lost = bands["none"]
    assert of_plain["visible_superficial"][lost].sum() > 500
    assert not found["visible_superficial"][lost].any()
    assert not found["visible_kind_superficial"][lost].any()
    for policy, record in POLICIES_OF_THE_SLAB.items():
        assert of_plain[policy][lost].sum() > 50, policy
        assert record.seen == (not found[policy][lost].any()), policy
        assert np.array_equal(found[policy][bands["whole"]], of_plain[policy][bands["whole"]])
    # the network is where it is, whatever the scan shows of it
    for label in found:
        if label.startswith(("lumen", "bed", "calibre", "centreline", "zone_s", "zone_o")):
            assert np.array_equal(found[label], of_plain[label]), label
    assert np.array_equal(found["without_asking"], of_plain["without_asking"])
    assert np.array_equal(found["reflectance_log10"], of_record)


def test_a_vessel_under_the_shadow_of_a_floater_is_not_in_what_the_scan_can_show(
    eye: Tables,
) -> None:
    """The shadows that the chain draws, in its nominal scan with static noise: twelve
    floaters over the little eye on a device whose flow signal follows the
    reflectance. Under the deep part of a shadow the scan shows a small share of the
    vessels that the same scan shows without floaters, and what it shows there is
    wide; beside the shadows it shows what it showed."""
    made = build_scene(*eye, FLAT, small("plex_3mm"))
    shaded = acquire(made, 5, Acquisition(motion=0.0, floaters=12))
    clear = acquire(made, 5, Acquisition(motion=0.0))
    shadow = shaded.record["reflectance_parts"]["floaters"]
    deep, beside = shadow < -0.5, shadow > -0.002
    assert deep.sum() > 300 and beside.sum() > 500

    asked = {name: POLICIES[name] for name in ("policy_thick", "policy_thin")}
    asked["every_pixel_seen"] = EVERY_PIXEL_SEEN
    found = labels(made, shaded, ["superficial"], policies=asked)
    of_clear = labels(made, clear, ["superficial"], policies=asked)

    assert of_clear["visible_superficial"][deep].mean() > 0.25
    left = (
        found["visible_superficial"][deep].sum() / of_clear["visible_superficial"][deep].sum()
    )
    assert left < 0.4
    capillaries = of_clear["visible_kind_superficial"] == CAPILLARY
    assert capillaries[deep].sum() > 100
    assert (found["visible_kind_superficial"] == CAPILLARY)[deep].sum() < 0.2 * capillaries[
        deep
    ].sum()
    for policy in ("policy_thin", "every_pixel_seen"):
        assert found[policy][deep].sum() < 0.4 * of_clear[policy][deep].sum(), policy
    assert (
        dice(found["visible_superficial"][beside], of_clear["visible_superficial"][beside])
        > 0.97
    )
    # the pictures say the same: under the shadow the scan is darker by far
    assert (
        shaded.linear["superficial"][deep].mean()
        < 0.5 * clear.linear["superficial"][deep].mean()
    )
    for label in ("lumen_superficial", "centreline_superficial", "calibre"):
        assert np.array_equal(found[label], of_clear[label]), label


# Every label of three shots as the labels were before they followed a scan through
# its motion and its reflectance: the shots of the little eye, in the small pattern,
# under the seed 7, in the nominal scan without motion, which has static noise, tails
# and the removal of projections, with every label on the fine grid as well and with
# the five policies, that of all vessels with the numbers that it had then. For each the count of the labels that were made then, one SHA-256
# over the digests of all of them in the order of their names, and the count of the
# pixels of four of them. A scan without motion whose reflectance leaves all of the
# flow has to have these labels to the last bit: the flow factor of such a scan is 1.
#
# A label is a threshold of numbers in floating point, so a numerical library that
# rounds a last digit otherwise can move a pixel of one. Where a digest moves and the
# four counts do not, or by a pixel or two, that is what happened, and the digest is
# then no test for more than one machine; where the counts move, the labels changed.
LABELS_BEFORE_THE_SCAN = {
    "angiovue_3mm": (
        57,
        "1e7445f53b6b5d493dcb7a8cf57dde7f835392cf906d403c6dcbaabf6e2ddb0d",
        (3919, 2222, 1590, 108),
    ),
    "triton_3mm": (
        57,
        "0b9d43d80b44444ad052cab33bf8ceebd60c5464973e8365ac419eb496904f74",
        (3171, 2480, 161, 108),
    ),
    "plex_3mm": (
        67,
        "db12a606e70089b87ef97c38d59cd97ee427845ceb8352c8f39a0144648d09e3",
        (3985, 2582, 1590, 108),
    ),
}
COUNTED_BEFORE_THE_SCAN = ("visible_superficial", "visible_deep", "policy_thin", "zone_all")


def digest_of_labels(found: dict[str, np.ndarray]) -> str:
    """One digest of labels: of their names in rising order, each with the digest of
    its array."""
    whole = hashlib.sha256()
    for name in sorted(found):
        whole.update(f"{name} {digest(found[name])}\n".encode())
    return whole.hexdigest()


@pytest.mark.parametrize("name", list(LABELS_BEFORE_THE_SCAN))
def test_a_scan_without_motion_that_keeps_its_flow_has_the_labels_that_it_had(
    eye: Tables, name: str
) -> None:
    """The labels follow a scan through displaced B-scans, dark lines, blinks and what
    its reflectance leaves of its flow. A scan in which nothing of that happens has
    the labels that it had before: every array, to the last bit. That is so also on a
    device whose flow signal follows the reflectance, in a scan whose level lies below
    that of the median scan: the level is that of the whole scan, which a place is
    held against."""
    count, held, counted = LABELS_BEFORE_THE_SCAN[name]
    made = build_scene(*eye, FLAT, small(name))
    scan = Acquisition(motion=0.0, signal=-0.3 if name == "plex_3mm" else 0.0)
    shot = acquire(made, 7, scan)

    of_then = {**POLICIES, "policy_all": EVERY_PIXEL_SEEN}
    found = labels(made, shot, fine=True, policies=of_then)

    assert not marked_by_the_record(found).any()
    of_flow = compose.flow_factor(
        shot.record["reflectance_log10"], float(np.float32(scan.signal)), 1.0
    )
    assert (of_flow == 1.0).all()

    new = {
        array for pattern in OF_THE_RECORD for array in names_of(pattern, list(made.slabs))
    }
    before = {label: array for label, array in found.items() if label not in new}
    assert len(found) - len(before) == 6 + 3 * len(made.slabs) and len(before) == count
    assert [int(before[label].sum()) for label in COUNTED_BEFORE_THE_SCAN] == list(counted)
    assert digest_of_labels(before) == held, (
        f"The labels of the scan without motion of {name} are not those that it had "
        "before the labels followed a scan, though four of them mark as many pixels: "
        "a rule changed, or a numerical library rounds a number to the other side of "
        "a level (see LABELS_BEFORE_THE_SCAN)."
    )


# ----------------------------------------------------------------------------
# a policy is a record
# ----------------------------------------------------------------------------
# The start values of the policies, stated a second time: what the record of each
# holds beyond what every record holds when nothing is said.
START_VALUES: dict[str, dict[str, Any]] = {
    "policy_all": {
        "slab": "superficial",
        "kinds": (1, 2, 3),
        "whole": False,
        "level": 1.1,
        "level_unit": "sd",
        "draw": "expected",
        "expected_level": 0.91,
        "tag": "read on plex_3mm_export",
    },
    "policy_large": {
        "slab": "all",
        "kinds": (1, 2),
        "whole": False,
        "seen": False,
        "lumen_um": 18.2,
        "draw": "stroke",
        "stroke": (18.89, 0.904, 0.51),
    },
    "policy_thick": {
        "slab": "superficial",
        "kinds": (1, 2),
        "lumen_um": 9.0,
        "draw": "expected",
        "expected_level": 0.5,
    },
    "policy_thin": {
        "slab": "superficial",
        "kinds": (1, 2, 3),
        "level": 2.0,
        "draw": "line",
        "add": ("policy_thick",),
    },
    "policy_deep": {
        "slab": "deep",
        "kinds": (1, 2, 3),
        "level": 1.5,
        "ring_um": 250.0,
        "draw": "line",
    },
}
# What a record holds when nothing is said.
UNSAID = {
    "drawn_only": False,
    "whole": True,
    "seen": True,
    "lumen_um": 0.0,
    "level": 0.0,
    "level_unit": "noise",
    "ring_um": 0.0,
    "draw": "line",
    "stroke": (0.0, 0.0, 0.0),
    "expected_level": 0.5,
    "grey": None,
    "add": (),
    "tag": "start",
}
# The numbers of the policies that rest on a measurement over all pictures of a label
# set, the part that is kept for testing methods among them.
OVER_ALL_PICTURES = [
    ("policy_thin", "level"),
    ("policy_deep", "level"),
    ("policy_deep", "ring_um"),
]


def test_the_table_of_the_policies_holds_the_start_values() -> None:
    assert list(POLICIES) == list(START_VALUES)
    for name, said in START_VALUES.items():
        record = POLICIES[name]
        assert dataclasses.asdict(record) == {**UNSAID, **said}, name
        assert record == Policy(**said) and record.tag == said.get("tag", "start")
    # the union of the thick and the thin label, which the harness scores, is joined by
    # the harness: it is no policy and no label
    assert not any("rose" in name for name in [*POLICIES, *LABELS])
    # the fields of a record in their order, and what each holds when nothing is said
    fields = dataclasses.fields(Policy)
    assert [field.name for field in fields] == ["slab", "kinds", *UNSAID]
    assert {field.name: field.default for field in fields[2:]} == UNSAID
    assert all(field.default is dataclasses.MISSING for field in fields[:2])
    with pytest.raises(dataclasses.FrozenInstanceError):
        POLICIES["policy_all"].expected_level = 0.5  # type: ignore[misc]


def test_a_record_holds_its_values_in_plain_form() -> None:
    record = Policy(
        slab="deep",
        kinds=[np.int8(3), 1],  # type: ignore[arg-type]
        whole=np.bool_(False),  # type: ignore[arg-type]
        lumen_um=9,
        level=np.float32(2.0),  # type: ignore[arg-type]
        stroke=[20, 1, 0],  # type: ignore[arg-type]
        grey=np.int64(120),  # type: ignore[arg-type]
        add=["one"],  # type: ignore[arg-type]
    )
    plain = Policy(
        slab="deep",
        kinds=(3, 1),
        whole=False,
        lumen_um=9.0,
        level=2.0,
        stroke=(20.0, 1.0, 0.0),
        grey=120.0,
        add=("one",),
    )
    assert record == plain and hash(record) == hash(plain)
    for name, value in dataclasses.asdict(record).items():
        assert type(value) is type(getattr(plain, name)), name
    assert all(type(kind) is int for kind in record.kinds)
    assert all(type(number) is float for number in record.stroke)


@pytest.mark.parametrize(
    "field, value",
    [
        ("slab", 3),
        ("slab", "two words"),
        ("kinds", ()),
        ("kinds", (1, 4)),
        ("kinds", (1.5,)),
        ("kinds", "13"),
        ("kinds", 3),
        ("drawn_only", 1),
        ("whole", "yes"),
        ("seen", None),
        ("lumen_um", -1.0),
        ("lumen_um", "9"),
        ("lumen_um", math.nan),
        ("level", math.inf),
        ("level", "2"),
        ("level", True),
        ("level_unit", "grey"),
        ("level_unit", 1),
        ("ring_um", -250.0),
        ("draw", "dots"),
        ("stroke", (18.89, 0.904)),
        ("stroke", (-1.0, 0.9, 0.5)),
        ("stroke", (18.89, "a", 0.5)),
        ("stroke", 2.0),
        ("expected_level", -0.1),
        ("expected_level", None),
        ("grey", 256),
        ("grey", "64"),
        ("add", "policy_thick"),
        ("add", ("policy_thick", 3)),
        ("tag", ""),
        ("tag", "two\nlines"),
        ("tag", 2),
    ],
)
def test_a_record_of_another_kind_in_a_field_is_refused_by_the_name_of_the_field(
    field: str, value: Any
) -> None:
    said = {"slab": "superficial", "kinds": (1, 2), field: value}
    with pytest.raises(ValueError, match=f"Field '{field}' of a Policy takes .*; got "):
        Policy(**said)


def test_every_number_of_a_policy_says_where_it_comes_from() -> None:
    assert list(POLICY_EVIDENCE) == list(POLICIES)
    over_all_pictures = []
    for name, evidence in POLICY_EVIDENCE.items():
        assert tuple(evidence) == NUMBERS_OF_A_POLICY, name
        record = POLICIES[name]
        for field, text in evidence.items():
            # the kind of the number: published, derived, fitted, a start value, assumed
            assert text[:3] in ("P: ", "D: ", "F: ", "E: ", "A: ") and text.endswith(
                "."
            ), text
            if "all pictures of the set" in text:
                over_all_pictures.append((name, field))
            # a number of the labels of ROSE says which labels, of which part, and cites
            if "ROSE" in text:
                assert "Ma et al. 2021, doi:10.5281/zenodo.12775880" in text, (name, field)
                part = ("training folder, pictures 01 to 25", "all pictures of the set")
                assert any(words in text for words in part), (name, field)
            # a number that the record has is named with its value
            value = getattr(record, field)
            if field == "stroke":
                read = record.draw == "stroke"
                assert all(f"{number:g}" in text for number in value) == read, name
            elif field in ("lumen_um", "level", "ring_um"):
                assert (f"{value:g}" in text) and (text.startswith("A: 0:") == (value == 0))
            elif field == "expected_level":
                assert (f"{value:g}" in text) == (record.draw == "expected"), name
            else:
                assert value is None and text.startswith("A: ")
    # the numbers that were chosen against a measurement over a whole label set, its
    # test part among them: each says so, and says which part that is
    assert over_all_pictures == OVER_ALL_PICTURES
    for name, field in OVER_ALL_PICTURES:
        text = POLICY_EVIDENCE[name][field]
        assert text.startswith("E: start value") and "Not fitted" in text
        assert ("regions 31 to 55" in text) or ("its test folder" in text), (name, field)
        assert "no result on the test part is one on unseen pictures" in text
    # the cut and the stroke of the large-vessel label are of another renderer's
    # pictures: no calibration has run for this chain
    assert CALIBRATIONS == ()
    for field in ("lumen_um", "stroke"):
        text = POLICY_EVIDENCE["policy_large"][field]
        assert text.startswith("E: start value") and "OCTA-500 (Li et al. 2024" in text
        assert "the eyes 10301 to 10440" in text
    assert "CALIBRATIONS is empty" in POLICY_EVIDENCE["policy_large"]["lumen_um"]


def test_no_function_of_the_module_names_a_policy() -> None:
    """The code that draws reads a record and nothing else: the names of the policies
    stand in the tables of the module, and in no function, as a word or in a text."""
    names = {*POLICIES, "policy_rose"}
    module = ast.parse(Path(lb.__file__).read_text())
    functions = [
        node
        for node in ast.walk(module)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
    ]
    assert len(functions) > 50
    for function in functions:
        for node in ast.walk(function):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                assert not any(name in node.value for name in names), node.lineno
            elif isinstance(node, ast.Name):
                assert node.id not in names, node.lineno
            elif isinstance(node, ast.Attribute):
                assert node.attr not in names, node.lineno
    # and outside the functions they stand where a table is made
    tables = "\n".join(
        ast.get_source_segment(Path(lb.__file__).read_text(), node) or ""
        for node in module.body
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.Expr))
    )
    assert all(tables.count(f'"{name}"') >= 2 for name in POLICIES)


def test_the_policies_of_a_call_are_the_table_none_or_records_under_names(
    scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    made, shot = scene_of_eye, shot_of_eye
    # the table, which is what a call without a word on policies takes
    assert [name for name in labels_of_eye if name in POLICIES] == list(POLICIES)
    by_table = labels(made, shot, policies=True)
    by_records = labels(made, shot, policies=dict(POLICIES))
    for name in POLICIES:
        assert by_table[name].dtype == bool and by_table[name].any(), name
        assert np.array_equal(by_table[name], labels_of_eye[name]), name
        assert np.array_equal(by_records[name], labels_of_eye[name]), name
        assert f"{name}_fine" not in labels_of_eye
    # none
    for none in (False, {}):
        assert not any(name in labels(made, shot, policies=none) for name in POLICIES)
    # a policy of the table whose slab is not asked for is left out
    upper = labels(made, shot, ["superficial"])
    assert [name for name in upper if name in POLICIES] == [
        "policy_all",
        "policy_thick",
        "policy_thin",
    ]
    assert all(np.array_equal(upper[name], labels_of_eye[name]) for name in upper)
    # the table under other names is drawn by the same code: no name is known to it
    renamed = {
        f"other_{name}": dataclasses.replace(
            record, add=tuple(f"other_{added}" for added in record.add)
        )
        for name, record in POLICIES.items()
    }
    under_other_names = labels(made, shot, policies=renamed)
    assert not any(name in under_other_names for name in POLICIES)
    for name in POLICIES:
        assert np.array_equal(under_other_names[f"other_{name}"], labels_of_eye[name]), name


def test_policies_that_cannot_be_drawn_are_refused(
    scene_of_eye: Scene, shot_of_eye: Shot
) -> None:
    made, shot = scene_of_eye, shot_of_eye
    deep = POLICIES["policy_deep"]
    # given by name for a slab that was not asked for
    with pytest.raises(ValueError, match="'mine' is for the slab 'deep'.*'superficial'"):
        labels(made, shot, ["superficial"], policies={"mine": deep})
    with pytest.raises(ValueError, match="'mine' is for the slab 'retina'"):
        labels(made, shot, policies={"mine": dataclasses.replace(deep, slab="retina")})
    # under a name that is no name of its own
    for name in ("visible_superficial", "calibre", "bed_2", "mine_fine", "two words", ""):
        with pytest.raises(ValueError, match="under a name of its own"):
            labels(made, shot, policies={name: deep})
    with pytest.raises(ValueError, match="under a name of its own"):
        labels(made, shot, policies={3: deep})  # type: ignore[dict-item]
    # what is no record
    with pytest.raises(
        ValueError, match="'mine' is a labels.Policy; got a value of the type dict"
    ):
        labels(made, shot, policies={"mine": dataclasses.asdict(deep)})  # type: ignore[dict-item]
    for other in ("policy_thin", None, 1, ["policy_thin"]):
        with pytest.raises(ValueError, match="policies takes True"):
            labels(made, shot, policies=other)  # type: ignore[arg-type]
    # a policy that adds the vessels of one that is not given
    with pytest.raises(
        ValueError, match="'thin' adds the vessels of the policy 'policy_thick'"
    ):
        labels(made, shot, policies={"thin": POLICIES["policy_thin"]})
    # a stroke wider than the picture
    wide = Policy(
        slab="all", kinds=(1, 2), whole=False, draw="stroke", stroke=(0.0, 30.0, 0.0)
    )
    with pytest.raises(
        ValueError, match="Field 'stroke' of the policy 'mine'.*wider than the 100"
    ):
        labels(made, shot, policies={"mine": wide})
    # a level in SDs of a picture that the shot does not have
    in_sd = Policy(slab="deep", kinds=(3,), level=1.0, level_unit="sd")
    upper_alone = acquire(made, 1, CORE, ["superficial"])
    with pytest.raises(ValueError, match="'mine' counts its level.*no picture of that slab"):
        labels(made, upper_alone, ["deep"], policies={"mine": in_sd})
    assert labels(made, shot, ["deep"], policies={"mine": in_sd})["mine"].dtype == bool


def test_other_start_values_are_drawn_without_another_code(
    monkeypatch: pytest.MonkeyPatch,
    scene_of_eye: Scene,
    shot_of_eye: Shot,
    labels_of_eye: dict[str, np.ndarray],
) -> None:
    """Whoever sets the numbers of a rule changes the table, and nothing that draws:
    the thick label from a lumen of 48 um on has the vein of the little eye, which is
    52 um wide, and no longer its artery of 44 um."""
    tried = dataclasses.replace(POLICIES["policy_thick"], lumen_um=48.0, tag="tried")
    monkeypatch.setitem(POLICIES, "policy_thick", tried)
    mine = Policy(
        slab="deep", kinds=(3,), whole=False, draw="stroke", stroke=(20.0, 0.0, 0.0)
    )
    monkeypatch.setitem(POLICIES, "policy_mine", mine)

    found = labels(scene_of_eye, shot_of_eye)

    thick, before = found["policy_thick"], labels_of_eye["policy_thick"]
    assert not (thick & ~before).any() and 300 < thick.sum() < 0.7 * before.sum()
    kinds = found["visible_kind_superficial"]
    assert (kinds[before] == ARTERY).sum() > 400 and (kinds[before] == VEIN).sum() > 400
    assert (kinds[thick] == VEIN).mean() > 0.95 and (kinds[thick] == ARTERY).sum() < 10
    # a record that was added to the table is drawn with the others
    assert found["policy_mine"].dtype == bool and found["policy_mine"].sum() > 1000
    for name in ("policy_all", "policy_large", "policy_deep"):
        assert np.array_equal(found[name], labels_of_eye[name]), name


# ----------------------------------------------------------------------------
# which vessels a policy chooses: whole vessels
# ----------------------------------------------------------------------------
# Speeds of the red cells that give a capillary all of its signal and an eighth of it,
# mm/s.
FAST, SLOW = 2.0, 0.01


def share_of_each_piece(marked: np.ndarray, start: np.ndarray, end: np.ndarray) -> np.ndarray:
    """For every piece, given by its ends on the grid of a label, the share of its own
    pixels that the label marks; NaN for a piece without a pixel of its own.

    The own pixels of a piece are those whose centres lie within half a pixel of its
    axis and of the axis of no other piece. In a label of strokes one pixel wide they
    are marked when the piece is drawn, and by nothing else."""
    shares = np.linspace(0.0, 1.0, 9)[:, None, None]
    points = (start[None] + shares * (end - start)[None]).reshape(-1, 2)
    centres = pixel_centres(marked.shape).reshape(-1, 2)
    to_an_axis, _ = cKDTree(points).query(centres, distance_upper_bound=1.0)
    near = np.flatnonzero(np.isfinite(to_an_axis))
    away, _ = away_from_pieces(start, end, centres[near])
    own = (away <= 0.5 - 1e-6) & ((away <= 0.5 + 1e-6).sum(axis=1, keepdims=True) == 1)
    count = own.sum(axis=0)
    share = np.full(len(start), math.nan)
    of_own = (own & marked.reshape(-1)[near][:, None]).sum(axis=0)
    np.divide(of_own, count, out=share, where=count > 0)
    return share


def kept(share: np.ndarray, group: np.ndarray) -> dict[int, float]:
    """The share of the pieces of every group that a policy chose, among the pieces
    that the picture shows by themselves; a group is a number from 0 up."""
    shown = np.isfinite(share)
    return {
        int(number): float(share[shown & (group == number)].mean())
        for number in np.unique(group[group >= 0])
    }


@pytest.fixture(scope="module")
def tree() -> tuple[Tables, Scene, Shot]:
    """The tree that forks twice, on a picture of 400 pixels a side: 2.5 um to a pixel,
    so that a stroke one pixel wide shows for every piece of 10 um whether a policy
    chose it. Of its three capillaries the first is fast, the second slow, and the
    third fast and slow in turn, in stretches of three pieces. The vessel that ends
    has a bulge of 40 um over three of its pieces: its lumen is 12 um in the median
    and 14 um in the mean."""
    nodes, segments, meta = forked_tree()
    radius = segments["radius"].to_numpy().copy()
    radius[np.flatnonzero(segments["between_forks"].to_numpy() == 3)[10:13]] = 0.020
    segments = segments.assign(radius=radius)
    strand = segments["strand"].to_numpy()
    speed = np.full(len(segments), math.nan)
    speed[strand == 0] = FAST
    speed[strand == 1] = SLOW
    third = np.flatnonzero(strand == 2)
    speed[third] = np.where((np.arange(len(third)) // 3) % 2 == 0, FAST, SLOW)
    tables = (nodes, segments.assign(speed=speed), meta)
    made = build_scene(*tables, FLAT, small(export_pixels=400))
    return tables, made, acquire(made, 0, CORE)


def choice(tree: tuple[Tables, Scene, Shot], **said: Any) -> np.ndarray:
    """Which pieces of the tree a policy of the superficial slab chooses, read from its
    label of strokes one pixel wide: 1 for a chosen piece, 0 for another, NaN for a
    piece that has no pixel of its own in the picture. No piece is drawn in part."""
    tables, made, shot = tree
    record = Policy(**{"slab": "superficial", "kinds": (1, 2, 3), "draw": "stroke", **said})
    marked = labels(made, shot, ["superficial"], policies={"asked": record})["asked"]
    share = share_of_each_piece(marked, *ends_on_picture(tables, made.preset))
    assert np.isin(share[np.isfinite(share)], (0.0, 1.0)).all()
    return share


def test_a_whole_drawn_vessel_is_the_chain_of_pieces_between_two_forks(
    tree: tuple[Tables, Scene, Shot],
) -> None:
    """The five vessels of the tree stand 195, 172, 185, 144 and 115 times the noise
    high, as wholes: the trunk, the vessel that leaves the field, the one between the
    forks, the one that ends, and the one that tapers from 14 to 6 um."""
    (_, segments, _), made, _ = tree
    vessel_of = segments["between_forks"].to_numpy()
    names = list(TREE_VESSELS)
    assert names == ["trunk", "leaving", "between", "ending", "tapering"]
    # the row of the node table changes every 40 um along a vessel: it names no vessel
    of_tree = segments[segments["tree_segment"] >= 0]
    assert of_tree.groupby("tree_segment").size().max() == PIECES_PER_TREE_SEGMENT
    assert of_tree["tree_segment"].nunique() > 50 > len(TREE_VESSELS)
    shown = np.isfinite(choice(tree, seen=False, whole=False))
    assert all((shown & (vessel_of == number)).sum() >= 25 for number in range(5))

    # with a level a vessel is kept or dropped whole, and as the level rises they go
    # one by one
    left = {
        100.0: {"trunk", "leaving", "between", "ending", "tapering"},
        123.0: {"trunk", "leaving", "between", "ending"},
        150.0: {"trunk", "leaving", "between"},
        178.0: {"trunk", "between"},
        190.0: {"trunk"},
        205.0: set(),
    }
    for level, expected in left.items():
        whole = kept(choice(tree, kinds=(1,), level=level), vessel_of)
        assert set(whole.values()) <= {0.0, 1.0}, level
        assert {names[number] for number, share in whole.items() if share} == expected, level
    # asked piece by piece, the vessel that tapers is cut where its lumen has fallen
    # far enough, and the others near their level in stretches
    by_piece = kept(choice(tree, kinds=(1,), level=123.0, whole=False), vessel_of)
    assert 0.2 < by_piece[4] < 0.8 and by_piece[0] == by_piece[2] == 1.0

    # the cut by the lumen is of a whole vessel too: of the median lumen of its pieces,
    # 10 um for the vessel that tapers and 12 um for the one that ends, bulge or not. A
    # capillary hangs on the node in the middle of the vessel that tapers and ends no
    # chain there: the halves, with medians of 12 and 8 um, would part at both cuts
    by_lumen = {
        cut: kept(choice(tree, kinds=(1,), lumen_um=cut), vessel_of)
        for cut in (9.0, 11.0, 13.0, 25.0)
    }
    assert by_lumen[9.0] == {0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}
    assert by_lumen[11.0] == {0: 1.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 0.0}
    assert by_lumen[13.0] == {0: 1.0, 1: 1.0, 2: 1.0, 3: 0.0, 4: 0.0}
    assert by_lumen[25.0] == {0: 1.0, 1: 0.0, 2: 1.0, 3: 0.0, 4: 0.0}
    by_piece = kept(choice(tree, kinds=(1,), lumen_um=11.0, whole=False), vessel_of)
    assert 0.2 < by_piece[4] < 0.6 and by_piece[3] == 1.0
    assert made.pieces.tree_segment.max() > 50


def test_a_chain_does_not_read_the_rows_of_the_node_table_and_counts_what_the_field_holds(
    tree: tuple[Tables, Scene, Shot],
) -> None:
    (nodes, segments, meta), made, shot = tree
    device = made.preset
    asked = {
        "from_150": Policy(slab="superficial", kinds=(1,), level=150.0, draw="stroke"),
        "from_178": Policy(slab="superficial", kinds=(1,), level=178.0, draw="stroke"),
        "lines": Policy(slab="superficial", kinds=(1, 3), level=150.0),
        "thick": Policy(slab="superficial", kinds=(1,), lumen_um=13.0, draw="expected"),
    }
    before = labels(made, shot, ["superficial"], policies=asked)
    assert all(before[name].sum() > 200 for name in asked)
    assert before["from_178"].sum() < 0.8 * before["from_150"].sum()

    def labels_of(changed: pd.DataFrame) -> dict[str, np.ndarray]:
        other = build_scene(nodes, changed, meta, FLAT, device)
        return labels(other, acquire(other, 0, CORE), ["superficial"], policies=asked)

    # one row for the whole tree, or a row for every piece: the vessels are the same
    drawn = (segments["tree_segment"] >= 0).to_numpy()
    for rows in (np.where(drawn, 1, -1), np.where(drawn, 1 + np.arange(len(segments)), -1)):
        again = labels_of(segments.assign(tree_segment=rows))
        assert all(np.array_equal(again[name], before[name]) for name in asked)

    # the trunk comes from outside the field and one vessel leaves it. Their level is
    # that of their pieces in the field: blood at rest in what lies 60 um and more
    # outside changes no label, where it would take both vessels below 150
    place = nodes[["x", "y"]].to_numpy()
    middle = (place[segments["a"].to_numpy()] + place[segments["b"].to_numpy()]) / 2
    outside = (np.abs(middle) > 0.56).any(axis=1) & drawn
    vessel_of = segments["between_forks"].to_numpy()
    assert (outside & (vessel_of == 0)).sum() > 12 and (outside & (vessel_of == 1)).sum() > 15
    assert set(vessel_of[outside].tolist()) == {0, 1}
    again = labels_of(segments.assign(speed=np.where(outside, 0.0, segments["speed"])))
    assert all(np.array_equal(again[name], before[name]) for name in asked)
    # blood at rest in the field does: the same pieces of the leaving vessel, mirrored
    # to its part in the field
    inside = (vessel_of == 1) & (middle[:, 1] < 0.25)
    again = labels_of(segments.assign(speed=np.where(inside, 0.0, segments["speed"])))
    assert again["from_150"].sum() < 0.8 * before["from_150"].sum()


def test_two_nodes_at_one_place_are_two_nodes(tree: tuple[Tables, Scene, Shot]) -> None:
    """A network may hold two nodes at one place and depth: two vessels that pass
    through one point and do not meet there. Pieces meet at a node where they have its
    number in the node table, which a scene carries for every piece. Two arteries that
    cross at the fovea, each with a node of its own there: by the numbers each is one
    whole vessel, and the first, 30 um wide over more than half of its length and 12
    um over the rest, is kept as a whole by a cut of 20 um on its median lumen. By the
    place of the ends of the pieces, which is all that a record of pieces without the
    numbers has, four pieces would meet at one node, as at a fork: four vessels, of
    which only the half that is 30 um wide passes the cut."""
    device = tree[1].preset
    # the two cross half a pixel of the picture beside the fovea, so that each runs
    # through the centres of a row or of a column of pixels
    beside = 0.00125
    along = beside + 0.010 * np.arange(-30, 31)
    level = np.full(61, beside)
    lumen_of_first = np.where(np.arange(60) < 35, 30.0, 12.0)
    tables = courses(
        [
            course(np.column_stack([along, level]), lumen_of_first, kind=ARTERY, speed=5.0),
            course(np.column_stack([level, along]), 16.0, kind=ARTERY, speed=5.0),
        ]
    )
    nodes, segments, _ = tables
    place = nodes[["x", "y", "depth"]].to_numpy()
    assert len(nodes) == 122 and np.array_equal(place[30], place[91])
    made = build_scene(*tables, FLAT, device)
    shot = acquire(made, 0, CORE)
    assert np.array_equal(made.pieces.nodes, segments[["a", "b"]].to_numpy()[made.pieces.row])
    assert made.pieces.nodes.dtype == np.int64 and not made.pieces.nodes.flags.writeable
    # the four pieces at the crossing end at one place and one depth
    pieces = made.pieces
    at_the_crossing = []
    for node in (30, 91):
        (ends_there,) = np.flatnonzero(pieces.nodes[:, 1] == node)
        (begins_there,) = np.flatnonzero(pieces.nodes[:, 0] == node)
        at_the_crossing.append((*pieces.end[ends_there], pieces.depth_um[ends_there, 1]))
        at_the_crossing.append(
            (*pieces.start[begins_there], pieces.depth_um[begins_there, 0])
        )
    assert len(at_the_crossing) == 4 and len(set(at_the_crossing)) == 1

    cut = Policy(slab="superficial", kinds=(1,), lumen_um=20.0, seen=False, draw="stroke")
    vessel_of = segments["tree_segment"].to_numpy()
    start, end = ends_on_picture(tables, device)

    def kept_whole(scene: Scene) -> dict[int, float]:
        marked = labels(scene, shot, ["superficial"], policies={"asked": cut})["asked"]
        share = share_of_each_piece(marked, start, end)
        assert np.isin(share[np.isfinite(share)], (0.0, 1.0)).all()
        return kept(share, vessel_of)

    assert kept_whole(made) == {0: 1.0, 1: 0.0}
    without_numbers = dataclasses.replace(
        made.without_cache(), pieces=dataclasses.replace(made.pieces, nodes=None)
    )
    by_place = kept_whole(without_numbers)
    assert 0.45 < by_place[0] < 0.55 and by_place[1] == 0.0
    # asked piece by piece, the cut is the same with the numbers and without
    by_piece = dataclasses.replace(cut, whole=False)
    one, other = (
        labels(scene, shot, ["superficial"], policies={"asked": by_piece})["asked"]
        for scene in (made, without_numbers)
    )
    assert np.array_equal(one, other) and one.sum() > 100


def test_a_whole_vessel_of_a_bed_is_the_pieces_of_one_strand(
    tree: tuple[Tables, Scene, Shot],
) -> None:
    """The three capillaries of the tree stand 107, 36 and 58 times the noise high as
    wholes; the slow stretches of the third stand below 40 and its fast ones above 75."""
    (nodes, segments, meta), made, _ = tree
    strand = segments["strand"].to_numpy()
    assert kept(choice(tree, kinds=(3,), level=20.0), strand) == {0: 1.0, 1: 1.0, 2: 1.0}
    assert kept(choice(tree, kinds=(3,), level=48.0), strand) == {0: 1.0, 1: 0.0, 2: 1.0}
    assert kept(choice(tree, kinds=(3,), level=80.0), strand) == {0: 1.0, 1: 0.0, 2: 0.0}
    assert kept(choice(tree, kinds=(3,), level=120.0), strand) == {0: 0.0, 1: 0.0, 2: 0.0}
    # asked piece by piece, the third comes out in dashes
    by_piece = kept(choice(tree, kinds=(3,), level=48.0, whole=False), strand)
    assert by_piece[0] == 1.0 and by_piece[1] < 0.3 and by_piece[2] == 0.5

    # a network whose capillaries have no strand has no whole vessel of a bed: a policy
    # that would keep or drop one is refused, by its name
    unnamed = build_scene(nodes, segments.assign(strand=-1), meta, FLAT, made.preset)
    shot = acquire(unnamed, 0, CORE)
    whole = Policy(slab="superficial", kinds=(1, 3), draw="stroke")
    with pytest.raises(
        ValueError, match="'mine' keeps or drops whole vessels.* 36 of the pieces.*no strand"
    ):
        labels(unnamed, shot, ["superficial"], policies={"mine": whole})
    # asked piece by piece, or of the drawn vessels alone, it has its label
    for said in ({"whole": False}, {"kinds": (1,)}, {"drawn_only": True}):
        record = dataclasses.replace(whole, **said)
        found = labels(unnamed, shot, ["superficial"], policies={"mine": record})
        assert found["mine"].sum() > 500, said


def test_two_records_that_differ_in_one_field_choose_as_the_field_says(
    tree: tuple[Tables, Scene, Shot],
    of_kinds: tuple[Tables, Scene, Shot, dict[str, np.ndarray]],
) -> None:
    (_, segments, _), _, _ = tree
    kind = segments["kind"].to_numpy()
    vessel_of = segments["between_forks"].to_numpy()
    # kinds, and the pieces of the drawn vessels alone
    by_kind = {
        kinds: kept(choice(tree, kinds=kinds, whole=False, seen=False), kind)
        for kinds in ((1, 2, 3), (1,), (2,), (3,), (2, 3))
    }
    assert by_kind[(1, 2, 3)] == {ARTERY: 1.0, CAPILLARY: 1.0}
    assert by_kind[(1,)] == {ARTERY: 1.0, CAPILLARY: 0.0}
    assert by_kind[(2,)] == {ARTERY: 0.0, CAPILLARY: 0.0}
    assert by_kind[(3,)] == by_kind[(2, 3)] == {ARTERY: 0.0, CAPILLARY: 1.0}
    drawn_only = choice(tree, drawn_only=True, whole=False, seen=False)
    assert kept(drawn_only, kind) == {ARTERY: 1.0, CAPILLARY: 0.0}
    # the unit of a level: every vessel of the tree stands more than 100 times the
    # noise high, and 3.1 to 5.5 SDs of the grey of the picture above its mean
    assert set(kept(choice(tree, kinds=(1,), level=4.3), vessel_of).values()) == {1.0}
    in_sd = kept(choice(tree, kinds=(1,), level=4.3, level_unit="sd"), vessel_of)
    assert in_sd == {0: 1.0, 1: 1.0, 2: 1.0, 3: 0.0, 4: 0.0}
    # a level of 0 is no test, in either unit
    for unit in ("noise", "sd"):
        every = kept(choice(tree, kinds=(1,), level=0.0, level_unit=unit), vessel_of)
        assert set(every.values()) == {1.0}, unit

    # seen: the capillary of the five vessels whose blood is at rest is in no picture.
    # Its pieces away from the other vessels are left out, or drawn with seen off
    tables, made, shot, found = of_kinds
    at_rest = (found["centreline_superficial"] == 8.0) & away_from_others_of(
        found, ("bed_1", "bed_3", "bed_4")
    )
    assert at_rest.sum() > 40
    lines = Policy(slab="superficial", kinds=(3,), whole=False)
    by_seen = labels(
        made, shot, policies={"seen": lines, "all": dataclasses.replace(lines, seen=False)}
    )
    assert not by_seen["seen"][at_rest].any() and by_seen["all"][at_rest].all()
    assert by_seen["seen"].sum() > 80 and not (by_seen["seen"] & ~by_seen["all"]).any()
    assert np.array_equal(
        by_seen["all"], np.isin(found["centreline_superficial"], (6.5, 8.0))
    )
    # and a whole vessel: a capillary round the fovea whose blood is at rest stands
    # nowhere above the noise
    resting = build_scene(*ring(speed=0.0), FLAT, small())
    whole = Policy(slab="superficial", kinds=(3,))
    by_seen = labels(
        resting,
        acquire(resting, 0, CORE),
        ["superficial"],
        policies={"seen": whole, "all": dataclasses.replace(whole, seen=False)},
    )
    assert not by_seen["seen"].any() and by_seen["all"].sum() > 150
    assert np.array_equal(by_seen["all"], by_seen["centreline_superficial"] > 0)


def test_a_level_cuts_a_piece_where_it_cuts_a_whole_vessel_of_such_pieces() -> None:
    """A straight capillary along a row of the picture has one level in all its pieces,
    which is then the level of the whole. The cut is found by halving, with the vessel
    asked as a whole, and is the same to within one unit of the noise where every
    piece is asked by itself: at or above the level a vessel is kept."""
    device = small()
    tables = network(
        [
            vessel((0.0, 0.2), 0.0, 6.5, 50.0, speed=2.0),
            vessel((0.0, -0.2), 0.0, 6.5, 50.0, speed=0.05),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    shot = acquire(made, 0, CORE)

    def marked(level: float, whole: bool) -> np.ndarray:
        record = Policy(slab="superficial", kinds=(3,), level=level, whole=whole)
        return labels(made, shot, ["superficial"], policies={"asked": record})["asked"]

    every = marked(1.0, True)
    assert every[:50].sum() >= 100 and every[50:].sum() >= 100
    kept_from, dropped_from = 1.0, 400.0
    while dropped_from - kept_from > 0.05:
        middle = (kept_from + dropped_from) / 2.0
        if marked(middle, True)[:50].any():
            kept_from = middle
        else:
            dropped_from = middle
    assert 70.0 < kept_from < 110.0
    for whole in (True, False):
        below, above = marked(kept_from - 1.0, whole), marked(dropped_from + 1.0, whole)
        assert np.array_equal(below[:50], every[:50]) and not above.any(), whole
        # the vessel with slow blood stands at about half of that level
        assert not below[50:].any() and np.array_equal(marked(30.0, whole), every), whole
        assert not marked(0.7 * kept_from, whole)[50:].any(), whole


def with_picture(shot: Shot, slab: str, picture: np.ndarray) -> Shot:
    """A shot with another picture of one slab in the place of its own."""
    return dataclasses.replace(shot, images={**shot.images, slab: picture})


def test_a_level_in_standard_deviations_reads_two_numbers_of_the_picture_and_no_more(
    tree: tuple[Tables, Scene, Shot],
) -> None:
    _, made, shot = tree
    picture = shot.images["superficial"].astype(np.float64)
    mean, spread = float(picture.mean()), float(picture.std())
    assert 5.0 < mean < 15.0 and 25.0 < spread < 40.0

    def marked(of_shot: Shot, level: float) -> np.ndarray:
        record = Policy(
            slab="superficial", kinds=(1, 3), level=level, level_unit="sd", draw="stroke"
        )
        return labels(made, of_shot, ["superficial"], policies={"asked": record})["asked"]

    # the three capillaries, 0.8, 1.4 and 2.8 SDs above the mean, and the five vessels,
    # 3.1, 4.0, 4.8, 5.1 and 5.5 SDs above it, go one by one as the cut rises
    cuts = (0.4, 1.1, 2.1, 3.5, 4.35, 4.96, 5.32, 6.0)
    at_cut = {cut: marked(shot, cut) for cut in cuts}
    amounts = [int(at_cut[cut].sum()) for cut in cuts]
    assert amounts == sorted(amounts, reverse=True) and len(set(amounts)) == len(cuts)
    assert amounts[-1] == 0

    # a picture with the same mean and the same spread gives the same labels, whatever
    # it shows: the pixels of the picture in another order
    shuffled = (
        np.random.default_rng(5).permutation(picture.reshape(-1)).reshape(picture.shape)
    )
    other = with_picture(shot, "superficial", shuffled)
    assert all(np.array_equal(marked(other, cut), at_cut[cut]) for cut in cuts)
    # a brighter picture moves the cut by its shift in SDs, and one with more contrast
    # divides the cut by its factor
    brighter = with_picture(shot, "superficial", picture + 0.4 * spread)
    assert np.array_equal(marked(brighter, 3.1), at_cut[3.5])
    assert np.array_equal(marked(brighter, 4.92), at_cut[5.32])
    assert not np.array_equal(marked(brighter, 4.96), at_cut[4.96])
    harder = with_picture(shot, "superficial", mean + 1.25 * (picture - mean))
    assert np.array_equal(marked(harder, 3.48), at_cut[4.35])
    # a picture without a spread has no level: nothing is marked
    flat = with_picture(shot, "superficial", np.full(picture.shape, 40.0))
    assert not marked(flat, 1.0).any() and not marked(flat, -1.0).any()


def on_row(row: int, device: Preset) -> float:
    """The y (mm) of the centres of the A-scans of a row of a picture of a preset about
    the origin: a vessel along it has its ridge on that row."""
    return device.field_mm / 2 - (row + 0.5) * device.field_mm / device.a_scans


def black_for(one_grey_level_v: float, white_v: float) -> float:
    """The black at which one grey level above it, of a display with a given white,
    stands at a given level: black + (white - black) / 255."""
    return (one_grey_level_v - white_v / 255.0) / (1.0 - 1.0 / 255.0)


def four_records(slab: str) -> dict[str, Policy]:
    """The records of a slab that ask a vessel as a whole or piece by piece, and whether
    it is seen or not, under the names ``whole_seen`` to ``pieces_all``."""
    whole = Policy(slab=slab, kinds=(3,))
    return {
        "whole_seen": whole,
        "whole_all": dataclasses.replace(whole, seen=False),
        "pieces_seen": dataclasses.replace(whole, whole=False),
        "pieces_all": dataclasses.replace(whole, whole=False, seen=False),
    }


def test_a_vessel_is_seen_from_the_level_that_hides_it_and_not_from_below() -> None:
    """A record that asks whether a vessel is seen keeps it where its ridge stands at
    the level of its place or above, piece by piece as for a whole vessel. A capillary
    along a row of the picture has one ridge in all its pieces. With the black of the
    shot so high that one grey level above it stands at the ridge over 0.7, the vessel
    is expected at 0.7 of the level, give or take the tenth by which the expected ridge
    and the ridge of the picture differ: no record with ``seen`` chooses it, and one
    without does. At the ridge over 1.4 every record chooses it.

    The level is held at the A-scans, and that of an A-scan acts on its own sixteen
    fine pixels and on no other. With a level planted so that it lets the vessel be
    seen in one A-scan of seven, another seventh in every row, the scan can show of
    the vessel what it can show under that level everywhere, cut to those A-scans, on
    the fine grid as in the picture, and a record chooses the pieces in them: the
    level of the A-scan beside, along a row or along a column, would give other
    pieces."""
    device = small()
    made = build_scene(
        *network([vessel((0.0, on_row(30, device)), 0.0, 8.0, 50.0, speed=2.0)]),
        FLAT,
        device,
    )
    shot = acquire(made, 0, QUIET)
    ridge = float(shot.linear["superficial"].max())
    white = device.display.white
    assert 0.6 < ridge < 0.8 and shot.record["white"] == white
    records = four_records("superficial")

    def chosen(share_of_the_level: float) -> dict[str, np.ndarray]:
        moved = with_settings(shot, black_shift=black_for(ridge / share_of_the_level, white))
        assert one_grey_level(device, moved) == pytest.approx(ridge / share_of_the_level)
        return labels(made, moved, ["superficial"], policies=records)

    below, above = chosen(0.7), chosen(1.4)
    line = above["centreline_superficial"] > 0
    assert line.sum() == 100 and np.array_equal(below["centreline_superficial"] > 0, line)
    assert all(np.array_equal(above[name], line) for name in records)
    assert not below["whole_seen"].any() and not below["pieces_seen"].any()
    assert np.array_equal(below["whole_all"], line)
    assert np.array_equal(below["pieces_all"], line)
    # what the scan can show follows the same level
    assert not below["visible_superficial"].any() and above["visible_superficial"].any()

    # a level by A-scan: at the ridge over 1.4 where it lets the vessel be seen, at the
    # ridge over 0.7 where it hides it; one more record draws the pieces that it chooses
    # as wide as they are expected to look
    rows, columns = np.indices((device.a_scans, device.a_scans))
    lets = (rows + 3 * columns) % 7 == 0
    as_expected = dataclasses.replace(records["pieces_seen"], draw="expected")

    def under(where: np.ndarray) -> dict[str, np.ndarray]:
        planted = np.where(where, ridge / 1.4, ridge / 0.7)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(lb, "_level", lambda *_: planted.copy())
            asked = {**records, "as_expected": as_expected}
            return labels(made, shot, ["superficial"], fine=True, policies=asked)

    everywhere, by_a_scan = under(np.ones_like(lets)), under(lets)
    on_fine = np.repeat(np.repeat(lets, FINE_PER_A_SCAN, axis=0), FINE_PER_A_SCAN, axis=1)
    shown = everywhere["visible_superficial_fine"]
    assert np.array_equal(everywhere["as_expected"], line) and shown.sum() > 1000
    assert np.array_equal(by_a_scan["visible_superficial_fine"], shown & on_fine)
    assert np.array_equal(by_a_scan["visible_superficial"], line & lets)
    assert np.array_equal(by_a_scan["as_expected"], line & lets)
    # a seventh of the pieces is chosen, and the vessel as a whole is not
    assert by_a_scan["pieces_seen"].sum() == (line & lets).sum() == 14
    assert not by_a_scan["whole_seen"].any() and np.array_equal(by_a_scan["pieces_all"], line)


def test_the_level_of_a_display_is_one_grey_level_over_its_gain() -> None:
    """The level that hides a vessel in a scan without static noise is one grey level
    above the black of the shot, in the units before the display gain: over the gain.
    With a gain of 2 and one grey level at 1.4 of its ridge, a vessel stands at 1.4 of
    the level; with a gain of a half and one grey level at 0.7 of its ridge, at 0.7 of
    it. Without the division the two would be the other way round."""
    device = small()
    made = build_scene(
        *network([vessel((0.0, on_row(30, device)), 0.0, 8.0, 50.0, speed=2.0)]),
        FLAT,
        device,
    )
    shot = acquire(made, 0, QUIET)
    ridge = float(shot.linear["superficial"].max())
    record = {"asked": Policy(slab="superficial", kinds=(3,), whole=False)}

    def found(display_gain: float, one_grey_over_ridge: float) -> dict[str, np.ndarray]:
        moved = with_settings(
            shot,
            display_gain=display_gain,
            black_shift=black_for(one_grey_over_ridge * ridge, device.display.white),
        )
        level = one_grey_level(device, moved)
        assert level == pytest.approx(one_grey_over_ridge * ridge / display_gain)
        return labels(made, moved, ["superficial"], policies=record)

    bright, dim = found(2.0, 1.4), found(0.5, 0.7)
    assert bright["asked"].sum() == 100 and bright["visible_superficial"].any()
    assert not dim["asked"].any() and not dim["visible_superficial"].any()
    # the same two blacks at a gain of 1: the vessel below the level, and above it
    assert not found(1.0, 1.4)["asked"].any() and found(1.0, 0.7)["asked"].sum() == 100


def test_the_level_has_a_floor_of_a_thousandth_of_the_unit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """One grey level above the black is a level above 0 only while the black is. The
    randomiser shifts the black of a scan to either side, and where it lies a grey
    level or more below 0, as where the white of a display lies next to its black, the
    level would be 0 or below: a vessel whose blood is at rest would then stand at its
    level, and a vessel with flow at a level below 0, which no ratio can be read from.
    So the level is not taken below 0.001 V. With the black at -0.01 V a vessel with
    flow is seen and one at rest is not; and a trace of flow, which a stand-in for the
    composition leaves of the vessel, is seen from 0.001 V on."""
    device = small()
    tables = network(
        [
            vessel((0.0, on_row(30, device)), 0.0, 8.0, 50.0, speed=2.0),
            vessel((0.0, on_row(70, device)), 0.0, 8.0, 50.0, speed=0.0),
        ]
    )
    made = build_scene(*tables, FLAT, device)
    shot = acquire(made, 0, dataclasses.replace(QUIET, black_shift=-0.01))
    assert one_grey_level(device, shot) < -0.004
    records = four_records("superficial")

    found = labels(made, shot, ["superficial"], policies=records)

    lines = found["centreline_superficial"] > 0
    assert lines[30].sum() == lines[70].sum() == 100 and lines.sum() == 200
    for name in ("whole_seen", "pieces_seen"):
        assert np.array_equal(found[name][:50], lines[:50]), name
        assert not found[name][50:].any(), name
    assert np.array_equal(found["whole_all"], lines)
    visible = found["visible_superficial"]
    assert visible[:50].sum() > 100 and not visible[50:].any()

    # a trace of flow: the composition is asked what the reflectance leaves of the flow,
    # and a stand-in leaves so little that the ridge of the picture would stand at
    # 0.0007 V, and then at 0.0014 V
    ridge = float(shot.linear["superficial"].max())
    shape = (device.a_scans, device.a_scans)
    stand_in = types.ModuleType(lb.compose.__name__)
    left_of_the_flow = [1.0]

    def a_trace(log10_reflectance: Any, signal: float, flow_coupling: float) -> np.ndarray:
        return np.full(shape, left_of_the_flow[0])

    stand_in.flow_factor = a_trace  # type: ignore[attr-defined]
    monkeypatch.setattr(lb, "compose", stand_in)
    seen = {}
    for trace_v in (0.0007, 0.0014):
        left_of_the_flow[0] = trace_v / ridge
        seen[trace_v] = labels(made, shot, ["superficial"], policies=records)
    assert not seen[0.0007]["pieces_seen"].any() and not seen[0.0007]["whole_seen"].any()
    assert not seen[0.0007]["visible_superficial"].any()
    assert np.array_equal(seen[0.0014]["pieces_seen"][:50], lines[:50])
    assert np.array_equal(seen[0.0014]["whole_seen"][:50], lines[:50])
    assert not seen[0.0014]["pieces_seen"][50:].any()


def test_a_piece_at_the_level_of_its_record_is_kept_and_its_grey_holds_the_gain_of_its_slab() -> (
    None
):
    """A level in standard deviations is that of the grey that the display gives the
    expected ridge of a vessel in the picture of its slab, and the picture of a slab
    holds its flow gain. The deep slab of the device has a gain above 1. A capillary
    whose ridge is expected near 0.7 V stands that much higher there: a display with
    its white at 0.77 V shows it white, and would show it grey without the gain. So its
    level is that of white, a number that is known to the last digit: a record with
    exactly that level keeps the piece, and one with the next number above it drops
    it. A whole vessel is asked the same where the mean over its pieces is known to the
    last digit as well: at the level 1, which white has in a picture that is half black
    and half white."""
    device = small()
    white = 0.77
    shown = dataclasses.replace(
        device, display=dataclasses.replace(device.display, white=white)
    )
    gain = shown.slabs["deep"].gain
    assert gain == UNDER_NOTICE[shown.name]["slabs.deep.gain"] > 1
    assert shown.display.black == 0.0
    tables = network([vessel((0.0, on_row(30, device)), 0.0, 8.0, 150.0, speed=2.0, bed=3)])
    made = build_scene(*tables, FLAT, shown)
    shot = acquire(made, 0, QUIET)
    of_the_picture = float(shot.linear["deep"].max()) / gain
    # the ridge that the labels expect of a capillary on the centres of a row is that
    # of the picture or up to 7 % less: either is white with the gain and grey without
    assert white / gain < 0.9 * of_the_picture and of_the_picture < 0.95 * white
    picture = shot.images["deep"].astype(np.float64)
    mean, spread = float(picture.mean()), float(picture.std())
    of_white = (255.0 - mean) / spread
    assert picture.max() == 255.0 and spread > 10.0 and of_white > 1.0

    def marked(level: float, whole: bool = False, of_shot: Shot = shot) -> np.ndarray:
        record = Policy(
            slab="deep", kinds=(3,), level=level, level_unit="sd", whole=whole, seen=False
        )
        return labels(made, of_shot, ["deep"], policies={"asked": record})["asked"]

    at_the_level = marked(of_white)
    assert at_the_level.sum() == 100 and at_the_level[30].all()
    assert not marked(float(np.nextafter(of_white, math.inf))).any()
    # the whole vessel has the level of its pieces: kept a hair below it, dropped above
    assert np.array_equal(marked(of_white - 1e-9, whole=True), at_the_level)
    assert not marked(of_white + 1e-9, whole=True).any()
    # and exactly at its level it is kept, as a piece is. The level of a whole vessel is
    # the mean of the levels of its pieces, weighed by their lengths, and where all
    # pieces have one level, as here, the mean need not be that level to the last
    # digit: a length times the level is rounded. At the level 1 it is not rounded, and
    # with a picture that is half black and half white, white stands one standard
    # deviation above the mean
    half_white = np.zeros_like(shot.images["deep"])
    half_white[:, ::2] = 255
    assert (float(half_white.mean()), float(half_white.std())) == (127.5, 127.5)
    in_halves = with_picture(shot, "deep", half_white)
    for whole in (False, True):
        assert np.array_equal(marked(1.0, whole, in_halves), at_the_level), whole
        assert not marked(float(np.nextafter(1.0, math.inf)), whole, in_halves).any(), whole
    # in units of the noise the level of the same vessel is far from that of white
    in_noise = Policy(slab="deep", kinds=(3,), level=of_white, whole=False, seen=False)
    assert labels(made, shot, ["deep"], policies={"asked": in_noise})["asked"].sum() == 100


def test_the_level_of_a_whole_vessel_weighs_its_pieces_by_their_lengths() -> None:
    """A capillary of one strand: 400 um of it in 40 pieces with fast blood, and 200 um
    in 100 pieces of 2 um with blood that is nearly at rest. Two thirds of its length
    are bright and five sevenths of its pieces are dim, so the mean of the levels of
    its pieces is less than half of the mean along its length. The level of the whole
    vessel is the mean along its length: a cut between the two keeps it."""
    device = small()
    y = on_row(30, device)
    fast = np.column_stack([np.linspace(-0.30, 0.10, 41), np.full(41, y)])
    slow = np.column_stack([np.linspace(0.10, 0.30, 101)[1:], np.full(100, y)])
    speed = np.concatenate([np.full(40, 2.0), np.full(100, 0.001)])
    tables = courses([course(np.concatenate([fast, slow]), 8.0, 50.0, speed=speed)])
    lengths_um = 1000.0 * np.hypot(*np.diff(tables[0][["x", "y"]].to_numpy(), axis=0).T)
    assert np.allclose(lengths_um[:40], 10.0) and np.allclose(lengths_um[40:], 2.0)
    made = build_scene(*tables, FLAT, device)
    shot = acquire(made, 0, QUIET)

    # the level of every piece, read from the picture: the pixel of the row that holds
    # it, over one grey level; a pixel holds one piece of 10 um or five of 2 um
    row = shot.linear["superficial"][30].astype(np.float64) / one_grey_level(device, shot)
    bright, dim = row[20:60], row[60:80]
    assert bright.min() > 100.0 and dim[3:].max() < 3.0
    along_the_length = (bright.sum() + dim.sum()) / 60.0
    of_the_pieces = (bright.sum() + 5.0 * dim.sum()) / 140.0
    assert of_the_pieces < 0.5 * along_the_length

    def marked(level: float) -> np.ndarray:
        record = Policy(slab="superficial", kinds=(3,), level=level)
        return labels(made, shot, ["superficial"], policies={"asked": record})["asked"]

    kept = marked(math.sqrt(of_the_pieces * along_the_length))
    assert kept[30, 20:80].all() and kept.sum() == 61
    assert not marked(1.15 * along_the_length).any()
    # asked piece by piece, the same cut leaves the bright stretch alone
    by_piece = Policy(
        slab="superficial",
        kinds=(3,),
        level=math.sqrt(of_the_pieces * along_the_length),
        whole=False,
    )
    pieces = labels(made, shot, ["superficial"], policies={"asked": by_piece})["asked"]
    assert pieces[30, 20:58].all() and not pieces[30, 62:].any()


def under_another(covered_to_mm: float, device: Preset) -> Tables:
    """Two deep capillaries along rows 30 and 70 of the picture of a preset, from x =
    -0.45 to 0.45 mm, and a superficial one of the same lumen and speed above the
    first of them, from its left end to ``covered_to_mm``."""
    upper, lower = on_row(30, device), on_row(70, device)
    return courses(
        [
            course(straight((-0.45, upper), (0.45, upper)), 8.0, 150.0, speed=2.0, bed=3),
            course(straight((-0.45, upper), (covered_to_mm, upper)), 8.0, 50.0, speed=2.0),
            course(straight((-0.45, lower), (0.45, lower)), 8.0, 150.0, speed=2.0, bed=3),
        ]
    )


def test_the_removal_takes_a_whole_vessel_that_lies_under_another_for_most_of_its_length() -> (
    None
):
    """Where the device removes projections from a slab, a vessel is taken for the
    projection of the vessel above it where its ridge does not stand above the residue
    times the weight of the tail times the tails setting of the scan times the value
    of the vessel above. With the residue and the weight of the device, a deep vessel
    under one that is as bright is its own at a tails setting of 1.5, where the product
    is a half, and a projection at 6, where it is 2.

    A record that asks whether a vessel is seen drops a whole vessel that is a
    projection along more than half of its length: with a third of it under the other
    it is kept whole, with two thirds it is dropped. Piece by piece, the pieces under
    the other vessel are dropped. A record that does not ask keeps all of it."""
    device = small()
    assert device.slabs["deep"].removal and not device.slabs["superficial"].removal
    of_a_tail = device.removal_residue * device.tail_weight
    assert 1.5 * of_a_tail == pytest.approx(0.5, abs=0.01) and 6.0 * of_a_tail > 2.0
    assert device.tail_by_calibre_um == 0.0
    records = four_records("deep")
    marked = {}
    for covered, covered_to in (("a third", -0.15), ("two thirds", 0.15)):
        made = build_scene(*under_another(covered_to, device), FLAT, device)
        shot = acquire(made, 0, QUIET)
        for tails in (1.5, 6.0):
            found = labels(made, with_settings(shot, tails=tails), ["deep"], policies=records)
            line = found["centreline_deep"] > 0
            assert line[30].sum() == line[70].sum() == 92 and line.sum() == 184
            # the vessel that lies alone is chosen by every record, at any setting
            assert all(np.array_equal(found[name][50:], line[50:]) for name in records)
            marked[covered, tails] = {name: found[name][30] for name in records}
            for name in ("whole_all", "pieces_all"):
                assert np.array_equal(found[name], line), (covered, tails, name)
    whole, under = line[30], np.arange(100)
    for covered in ("a third", "two thirds"):
        # with light tails nothing is taken for a projection
        assert np.array_equal(marked[covered, 1.5]["whole_seen"], whole), covered
        assert np.array_equal(marked[covered, 1.5]["pieces_seen"], whole), covered
    assert np.array_equal(marked["a third", 6.0]["whole_seen"], whole)
    assert not marked["two thirds", 6.0]["whole_seen"].any()
    # piece by piece: dropped under the other vessel, kept beside it, but for the two
    # pixels at its end over which the smoothing spreads it
    for covered, ends_at in (("a third", 35), ("two thirds", 65)):
        pieces = marked[covered, 6.0]["pieces_seen"]
        assert not pieces[under < ends_at - 2].any(), covered
        assert np.array_equal(pieces[ends_at + 2 :], whole[ends_at + 2 :]), covered


def test_the_labels_of_a_shot_do_not_read_its_noise(
    scene_of_eye: Scene, shot_of_eye: Shot
) -> None:
    """Twenty scans of one scene that differ in their speckle have the same labels,
    array by array. The one label that reads the picture, by a level in SDs of its
    grey, reads its mean and its spread: with one picture in the place of each scan's
    own the twenty are the same, and with its own picture a scan has the label that the
    first scan has at the cut that the two numbers move it to, which is less than 0.05
    SDs away in a picture of 100 pixels a side."""
    made = scene_of_eye
    in_sd = Policy(slab="superficial", kinds=(1, 2, 3), level=1.0, level_unit="sd")
    asked = {**POLICIES, "in_sd": in_sd}
    first = labels(made, shot_of_eye, policies=asked)
    fixed = shot_of_eye.images["superficial"]
    mean, spread = float(fixed.astype(np.float64).mean()), float(
        fixed.astype(np.float64).std()
    )
    assert 500 < first["in_sd"].sum() < 0.9 * (first["centreline_superficial"] > 0).sum()

    moved_by = []
    for seed in range(2, 22):
        shot = acquire(made, seed, CORE)
        assert not np.array_equal(shot.images["superficial"], fixed)
        found = labels(made, shot, policies=asked)
        assert list(found) == list(first)
        for name, array in found.items():
            if name != "in_sd":
                assert np.array_equal(array, first[name]), (seed, name)
        own = shot.images["superficial"].astype(np.float64)
        cut = (in_sd.level * float(own.std()) + float(own.mean()) - mean) / spread
        moved_by.append(abs(cut - in_sd.level))
        at_cut = dataclasses.replace(in_sd, level=cut)
        same = labels(made, shot_of_eye, ["superficial"], policies={"in_sd": at_cut})
        assert np.array_equal(found["in_sd"], same["in_sd"]), seed
        given = with_picture(shot, "superficial", fixed)
        same = labels(made, given, ["superficial"], policies={"in_sd": in_sd})
        assert np.array_equal(same["in_sd"], first["in_sd"]), seed
    assert 0.0 < max(moved_by) < 0.05


# ----------------------------------------------------------------------------
# how a policy draws what it chose
# ----------------------------------------------------------------------------
def stroke_px(record: Policy, lumen_um: np.ndarray | float, pixel_um: float) -> np.ndarray:
    """How wide a policy draws a piece of a lumen as a stroke, in pixels: max(1,
    sqrt(w0^2 + (a d)^2) / pixel - margin)."""
    w0_um, a, margin_px = record.stroke
    across_um = np.sqrt(w0_um**2 + (a * np.asarray(lumen_um, dtype=float)) ** 2)
    return np.maximum(1.0, across_um / pixel_um - margin_px)


def within_strokes(
    start: np.ndarray, end: np.ndarray, width_px: np.ndarray, shape: tuple[int, int]
) -> tuple[np.ndarray, np.ndarray]:
    """For every pixel of a grid, whether its centre lies inside the stroke of one of
    the pieces by more than a millionth of a pixel, and whether it lies inside one or
    on its edge to a millionth: worked out for each pixel and piece by itself."""
    beyond = np.full(shape, math.inf)
    centres = pixel_centres(shape)
    for chunk in np.array_split(np.arange(len(start)), max(1, len(start) // 40)):
        away, _ = away_from_pieces(start[chunk], end[chunk], centres)
        beyond = np.minimum(beyond, (away - width_px[chunk] / 2.0).min(axis=-1))
    return beyond < -1e-6, beyond <= 1e-6


def test_a_policy_marks_no_pixel_that_no_vessel_of_the_network_explains(
    eye: Tables, scene_of_eye: Scene, labels_of_eye: dict[str, np.ndarray]
) -> None:
    found, device = labels_of_eye, scene_of_eye.preset
    _, segments, _ = eye
    start, end = ends_on_picture(eye, device)
    lumen = 2000.0 * segments["radius"].to_numpy()
    wide = segments["kind"].isin((ARTERY, VEIN)).to_numpy()
    # the two labels of lines lie on the centre lines of their slab, one pixel wide
    for name, slab in (("policy_thin", "superficial"), ("policy_deep", "deep")):
        marked = found[name]
        assert marked.sum() > 300 and one_pixel_wide(marked), name
        assert not (marked & ~(found[f"centreline_{slab}"] > 0)).any(), name
    # the two labels of footprints lie within what the picture is expected to show,
    # and that of the thick vessels within two pixels of the lumen of an artery or a vein
    for name in ("policy_all", "policy_thick"):
        assert found[name].sum() > 1000, name
        assert not (found[name] & ~found["visible_superficial"]).any(), name
    of_wide = (found["lumen_artery"] > 0) | (found["lumen_vein"] > 0)
    near_wide = ndimage.binary_dilation(of_wide, iterations=2)
    assert not (found["policy_thick"] & ~near_wide).any()
    # on the device of this scan the level of policy_all leaves few capillaries
    assert (found["policy_all"] & ~near_wide).sum() > 30
    # the label of strokes is the strokes of the artery of 44 um and of the vein of 52
    # um, 3.89 and 4.56 pixels wide, and no pixel more
    large, marked = POLICIES["policy_large"], found["policy_large"]
    width = stroke_px(large, lumen[wide], 10.0)
    assert sorted(set(np.round(width, 2).tolist())) == [3.89, 4.56]
    inside, inside_or_on_edge = within_strokes(start[wide], end[wide], width, marked.shape)
    assert marked[inside].all() and not (marked & ~inside_or_on_edge).any()
    assert marked.sum() > 700


def test_the_piece_of_a_fine_pixel_is_found_only_for_the_slab_of_a_policy_that_reads_it(
    scene_of_eye: Scene,
    shot_of_eye: Shot,
    labels_of_eye: dict[str, np.ndarray],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Which piece a fine pixel of the field belongs to is read by a policy that draws
    what its slab is expected to show, and by nothing else: the lumens of a slab are
    drawn on the fine grid for the slab of such a policy, once however many of them
    read it, and for no other slab. On the grid of the picture every slab is drawn,
    for the kind of a pixel that is visible. The labels are those of before."""
    device = scene_of_eye.preset
    side = FINE_PER_A_SCAN * device.a_scans
    on_picture = [(slab, device.export_pixels) for slab in device.slabs]
    assert side == 4 * device.export_pixels
    drawn_on = lb._drawn_on
    asked: list[tuple[str, int]] = []

    def recorded(scan: Any, slab: str, pixels: int) -> Any:
        asked.append((slab, pixels))
        return drawn_on(scan, slab, pixels)

    monkeypatch.setattr(lb, "_drawn_on", recorded)
    without = labels(scene_of_eye, shot_of_eye, policies=False)
    assert asked == on_picture and not set(POLICIES) & set(without)

    # two policies of the table draw what the superficial slab is expected to show
    asked.clear()
    reading = [name for name, record in POLICIES.items() if record.draw == "expected"]
    assert {POLICIES[name].slab for name in reading} == {"superficial"} and len(reading) == 2
    found = labels(scene_of_eye, shot_of_eye)
    assert asked == [*on_picture, ("superficial", side)]
    for name, array in found.items():
        assert np.array_equal(array, labels_of_eye[name]), name

    asked.clear()
    own = {
        "lines": Policy(slab="superficial", kinds=(1, 2, 3), draw="line"),
        "from_a_grey": Policy(slab="deep", kinds=(1, 2, 3), draw="expected", grey=20.0),
        "at_half_height": Policy(slab="deep", kinds=(1, 2, 3), whole=False, draw="expected"),
    }
    of_own = labels(scene_of_eye, shot_of_eye, policies=own)
    assert asked == [*on_picture, ("deep", side)]
    assert of_own["from_a_grey"].sum() > of_own["at_half_height"].sum() > 2000


def test_the_large_vessels_of_a_phantom_are_marked_from_the_cut_on_as_wide_as_the_record_says() -> (
    None
):
    """Eight straight vessels of 10 to 60 um, side by side and turned by 10 degrees
    from the columns of the picture, 10 um to the pixel. The large-vessel label marks
    those from 18.2 um on, each with a stroke of max(1, sqrt(18.89^2 + (0.904 d)^2) /
    pixel - 0.51) pixels: read here as the area of the stroke over the length of the
    vessel in the picture."""
    lumens = (10.0, 14.0, 18.0, 18.4, 22.0, 30.0, 40.0, 60.0)
    device = small()
    nodes, segments, meta, places = om.parallel_vessels(
        lumens, device.field_mm, 10.0, spacing_um=80.0
    )
    made = build_scene(nodes, segments, meta, FLAT, device)
    found = labels(made, acquire(made, 0, CORE))
    marked, record = found["policy_large"], POLICIES["policy_large"]
    assert sorted(set(segments["kind"].tolist())) == [ARTERY, CAPILLARY]

    centres = pixel_centres(marked.shape)
    per_mm = device.export_pixels / device.field_mm
    place = np.stack(
        [centres[..., 0] / per_mm - 0.5, 0.5 - centres[..., 1] / per_mm], axis=-1
    )
    off_axis_px = np.stack(
        [
            np.abs((place - np.asarray(point)) @ np.asarray(normal)) * per_mm
            for point, _, normal in places
        ]
    )
    nearest = off_axis_px.argmin(axis=0)
    # every vessel crosses the picture from its top to its bottom
    length_px = device.export_pixels / math.cos(math.radians(10.0))
    widths = {}
    for number, lumen in enumerate(lumens):
        of_vessel = marked & (nearest == number)
        if lumen < record.lumen_um:
            assert not of_vessel.any(), lumen
            continue
        widths[lumen] = float(stroke_px(record, lumen, 1000.0 / per_mm))
        assert of_vessel.sum() / length_px == pytest.approx(widths[lumen], abs=0.3), lumen
        assert off_axis_px[number][of_vessel].max() <= widths[lumen] / 2.0 + 1e-6, lumen
    assert {lumen: round(width, 2) for lumen, width in widths.items()} == {
        18.4: 2.01,
        22.0: 2.23,
        30.0: 2.8,
        40.0: 3.57,
        60.0: 5.23,
    }
    # the label does not ask what the picture shows of a vessel: in a scan that shows
    # nothing it is the same
    dark = acquire(made, 0, dataclasses.replace(CORE, display_gain=0.0))
    in_the_dark = labels(made, dark)
    assert np.array_equal(in_the_dark["policy_large"], marked)
    assert not in_the_dark["visible_all"].any() and not in_the_dark["policy_all"].any()


def test_two_records_that_differ_in_one_field_draw_as_the_field_says(
    eye: Tables, scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    made, shot, found = scene_of_eye, shot_of_eye, labels_of_eye
    _, segments, _ = eye
    start, end = ends_on_picture(eye, made.preset)
    lumen = 2000.0 * segments["radius"].to_numpy()
    wide = segments["kind"].isin((ARTERY, VEIN)).to_numpy()
    lines, kinds = found["centreline_superficial"], found["visible_kind_superficial"]
    shape = lines.shape
    of_the_wide = Policy(slab="superficial", kinds=(1, 2), whole=False, seen=False)
    of_all = dataclasses.replace(of_the_wide, kinds=(1, 2, 3), draw="expected")

    def drawn(**records: Policy) -> dict[str, np.ndarray]:
        return labels(made, shot, ["superficial", "deep"], policies=records)

    def with_stroke(*stroke: float) -> Policy:
        return dataclasses.replace(of_the_wide, draw="stroke", stroke=stroke)

    # draw: the lines of the artery and of the vein, strokes of 3 pixels along them, or
    # what the picture is expected to show of them
    by_draw = drawn(
        line=of_the_wide,
        stroke=with_stroke(30.0, 0.0, 0.0),
        expected=dataclasses.replace(of_the_wide, draw="expected"),
    )
    assert np.array_equal(by_draw["line"], np.isin(lines, (44.0, 52.0)))
    inside, inside_or_on_edge = within_strokes(
        start[wide], end[wide], np.full(wide.sum(), 3.0), shape
    )
    assert (
        by_draw["stroke"][inside].all() and not (by_draw["stroke"] & ~inside_or_on_edge).any()
    )
    assert not (by_draw["expected"] & ~found["visible_superficial"]).any()
    assert dice(by_draw["expected"], np.isin(kinds, (ARTERY, VEIN))) > 0.97
    amounts = [int(by_draw[name].sum()) for name in ("line", "stroke", "expected")]
    assert amounts[0] < 0.45 * amounts[1] and amounts[1] < 0.8 * amounts[2]

    # stroke: w0, the share of the lumen, and the margin that is taken off
    by_stroke = drawn(
        narrow=with_stroke(20.0, 0.0, 0.0),
        twice=with_stroke(40.0, 0.0, 0.0),
        by_lumen=with_stroke(0.0, 0.5, 0.0),
        less=with_stroke(40.0, 0.0, 1.0),
        thin=with_stroke(40.0, 0.0, 9.0),
    )
    assert not (by_stroke["narrow"] & ~by_stroke["twice"]).any()
    assert by_stroke["twice"].sum() / by_stroke["narrow"].sum() == pytest.approx(
        2.0, abs=0.15
    )
    by_lumen = stroke_px(with_stroke(0.0, 0.5, 0.0), lumen[wide], 10.0)
    assert sorted(set(np.round(by_lumen, 6).tolist())) == [2.2, 2.6]
    inside, inside_or_on_edge = within_strokes(start[wide], end[wide], by_lumen, shape)
    assert by_stroke["by_lumen"][inside].all()
    assert not (by_stroke["by_lumen"] & ~inside_or_on_edge).any()
    assert np.array_equal(by_stroke["less"], by_draw["stroke"])
    # no stroke is narrower than a pixel
    inside, inside_or_on_edge = within_strokes(
        start[wide], end[wide], np.full(wide.sum(), 1.0), shape
    )
    assert (
        by_stroke["thin"][inside].all() and not (by_stroke["thin"] & ~inside_or_on_edge).any()
    )

    # expected_level and grey: at half height the footprint of every vessel is what a
    # grader of the picture would draw
    by_level = drawn(
        low=dataclasses.replace(of_all, expected_level=0.2),
        half=of_all,
        high=dataclasses.replace(of_all, expected_level=0.8),
        bright=dataclasses.replace(of_all, grey=150.0),
        dim=dataclasses.replace(of_all, grey=60.0),
    )
    assert np.array_equal(by_level["half"], found["visible_superficial"])
    for less, more in (("high", "half"), ("half", "low"), ("bright", "dim")):
        assert not (by_level[less] & ~by_level[more]).any()
        assert by_level[less].sum() < 0.9 * by_level[more].sum(), (less, more)
    # from a grey of 150 on the picture is expected to show its wide vessels alone
    assert np.isin(kinds[by_level["bright"]], (ARTERY, VEIN)).mean() > 0.97
    assert (kinds[by_level["dim"]] == CAPILLARY).sum() > 1000

    # ring_um: the pixels outside the zone that the picture shows, up to a distance
    zone = found["zone_visible_deep"]
    assert 50 < zone.sum() < 500
    of_the_deep = Policy(slab="deep", kinds=(3,), whole=False, seen=False)
    by_ring = drawn(
        everywhere=of_the_deep,
        near=dataclasses.replace(of_the_deep, ring_um=50.0),
        wider=dataclasses.replace(of_the_deep, ring_um=150.0),
    )
    assert np.array_equal(by_ring["everywhere"], found["centreline_deep"] > 0)
    to_the_zone, _ = cKDTree(centres_of(zone)).query(pixel_centres(shape).reshape(-1, 2))
    away_um = 10.0 * to_the_zone.reshape(shape)
    for name, ring_um in (("near", 50.0), ("wider", 150.0)):
        in_the_ring = by_ring["everywhere"] & ~zone & (away_um <= ring_um)
        assert np.array_equal(by_ring[name], in_the_ring), name
    amounts = [int(by_ring[name].sum()) for name in ("near", "wider", "everywhere")]
    assert 20 < amounts[0] < 0.5 * amounts[1] < 0.25 * amounts[2]

    # add: the vessels that another policy chooses are drawn too, as this one draws,
    # and not what that policy adds itself
    clear_strands = Policy(slab="superficial", kinds=(3,), level=105.0)
    arteries = Policy(slab="superficial", kinds=(1,), whole=False)
    veins = Policy(slab="superficial", kinds=(2,), whole=False)
    by_add = drawn(
        strands=clear_strands,
        arteries=arteries,
        veins=veins,
        arteries_and=dataclasses.replace(arteries, add=("strands",)),
        veins_and=dataclasses.replace(veins, add=("arteries_and",)),
        footprints=dataclasses.replace(veins, draw="expected", seen=False, add=("arteries",)),
    )
    assert 300 < by_add["strands"].sum() < 0.7 * (np.isin(lines, (6.0, 6.5))).sum()
    assert set(lines[by_add["strands"]].tolist()) == {6.5}
    assert np.array_equal(by_add["arteries_and"], by_add["arteries"] | by_add["strands"])
    assert np.array_equal(by_add["veins_and"], by_add["veins"] | by_add["arteries"])
    assert np.array_equal(by_add["veins_and"], by_draw["line"])
    assert np.array_equal(by_add["footprints"], by_draw["expected"])


def test_a_ring_holds_nothing_where_the_field_holds_no_zone() -> None:
    device = small()
    lines = Policy(slab="superficial", kinds=(3,), whole=False)
    asked = {"everywhere": lines, "in_a_ring": dataclasses.replace(lines, ring_um=250.0)}
    # a capillary round the fovea: it lies at the edge of the zone that it shows
    made = build_scene(*ring(), FLAT, device)
    found = labels(made, acquire(made, 0, CORE), ["superficial"], policies=asked)
    assert found["zone_visible_superficial"].sum() > 2000
    assert found["everywhere"].sum() > 150
    assert np.array_equal(found["in_a_ring"], found["everywhere"])
    # the same capillary in a field that does not hold the fovea
    made = build_scene(*ring(fovea=(0.9, 0.0)), FLAT, device)
    found = labels(made, acquire(made, 0, CORE), ["superficial"], policies=asked)
    assert not found["zone_visible_superficial"].any()
    assert found["everywhere"].sum() > 150 and not found["in_a_ring"].any()


# ----------------------------------------------------------------------------
# the roles of the format, a picture with more pixels than A-scans, a whole field
# ----------------------------------------------------------------------------
def test_the_drawn_vessels_are_those_of_the_roles_of_the_format_as_they_stand(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The roles of the exchange format may change until a release of the package
    writes networks. The labels find the drawn vessels of a network by the roles that
    the format gives them when the labels are made, under either of two tables, in
    which a capillary of a bed has another number."""
    asked = {
        "drawn": Policy(
            slab="superficial", kinds=(1, 2, 3), drawn_only=True, whole=False, seen=False
        ),
        "arteries": Policy(slab="superficial", kinds=(1,), whole=False, seen=False),
        "from_150": Policy(slab="superficial", kinds=(1, 3), level=150.0),
        "thick": Policy(slab="superficial", kinds=(1,), lumen_um=13.0, draw="expected"),
    }
    under: dict[str, dict[str, np.ndarray]] = {}
    of_a_bed = {}
    for table in ROLE_TABLES:
        with monkeypatch.context() as patch:
            names = with_roles(patch, table)
            nodes, segments, meta = forked_tree()
            assert meta["roles"] == list(names)
            of_a_bed[table] = int(segments["role"][segments["kind"] == CAPILLARY].iloc[0])
            made = build_scene(nodes, segments, meta, FLAT, small())
            under[table] = labels(made, acquire(made, 0, CORE), policies=asked)
    one, other = (under[table] for table in ROLE_TABLES)
    assert len(set(of_a_bed.values())) == 2
    assert list(one) == list(other)
    assert all(np.array_equal(one[name], other[name]) for name in one)
    # the drawn vessels of the tree are its arteries, and its capillaries are not
    assert np.array_equal(one["drawn"], one["arteries"]) and one["drawn"].sum() > 100
    assert one["drawn"].sum() < (one["centreline_superficial"] > 0).sum() - 20
    assert 100 < one["from_150"].sum() < 0.8 * one["drawn"].sum()


def test_a_picture_with_more_pixels_than_a_scans_has_its_labels_on_its_own_grid(
    tree: tuple[Tables, Scene, Shot],
) -> None:
    """A device may export a picture with more pixels than it has A-scans. What is
    drawn piece by piece is then drawn on the pixels of the picture, and what is a map
    of the A-scans is resampled as the picture is."""
    tables, made, shot = tree
    device = made.preset
    assert (device.a_scans, device.export_pixels) == (100, 400)
    found = labels(made, shot, fine=True)
    assert all(array.shape == (400, 400) for array in found.values())
    _, segments, _ = tables
    start, end = ends_on_picture(tables, device)
    lumen = 2000.0 * segments["radius"].to_numpy()

    # lines and the calibre, on pixels of 2.5 um
    lines = found["centreline_superficial"]
    assert one_pixel_wide(lines > 0) and parts_of(lines > 0) == 1
    lines_follow_the_pieces(lines, start, end, lumen)
    # a pixel of the picture is a fine pixel here: it has a calibre where all of it lies
    # over lumen, and none where nothing of it does
    over_lumen = found["lumen_superficial_fine"]
    assert (found["calibre"][over_lumen == 1.0] > 0).all()
    assert not found["calibre"][over_lumen == 0.0].any()
    assert found["calibre"].max() == 40.0 and (over_lumen == 1.0).sum() > 5000
    # a share of the pixels of the A-scans, resampled: about what the fine grid has
    for name in ("lumen_superficial", "lumen_artery", "bed_1"):
        share, fine = found[name], found[f"{name}_fine"]
        assert share.dtype == np.float32 and 0.0 <= share.min() and share.max() <= 1.0
        assert share.mean() == pytest.approx(fine.mean(), rel=0.02), name
        assert np.abs(share - fine).mean() < 0.02, name
    # a truth value likewise
    for name in ("visible_superficial", "zone_visible_superficial"):
        assert found[name].dtype == bool and dice(found[name], found[f"{name}_fine"]) > 0.9
    kinds = found["visible_kind_superficial"]
    assert np.array_equal(kinds > 0, found["visible_superficial"])
    assert set(np.unique(kinds).tolist()) == {0, ARTERY, CAPILLARY}
    assert all(
        found[name].dtype == bool and found[name].any()
        for name in START_VALUES
        if name != "policy_deep"
    )


def chord_px(point_mm: tuple[float, float], degrees: float, device: Preset) -> float:
    """The length, in pixels of the picture, of the part of a straight line through a
    point that lies in the field of a preset about the origin."""
    angle, half = math.radians(degrees), device.field_mm / 2
    spans = []
    for at, along in ((point_mm[0], math.cos(angle)), (point_mm[1], math.sin(angle))):
        if abs(along) > 1e-12:
            spans.append(sorted(((-half - at) / along, (half - at) / along)))
    inside = min(span[1] for span in spans) - max(span[0] for span in spans)
    return inside * device.export_pixels / device.field_mm


def test_the_labels_of_a_whole_field() -> None:
    """The synthetic network of the first check on the whole pattern of an AngioVue: 3
    mm in 304 pixels, capillaries with a strand each, three vessels of 60 um and an
    outline of the zone of 0.3 mm. Its capillaries without strands have no label of a
    policy that keeps or drops whole vessels."""
    device = preset("angiovue_3mm")
    side = device.export_pixels
    tables = gate_network(named=True)
    _, segments, _ = tables
    capillary = (segments["kind"] == CAPILLARY).to_numpy()
    assert set(segments["strand"][~capillary].tolist()) == {-1}
    # a strand is one straight line of the network: its pieces have one direction and
    # one distance from the origin
    place = tables[0][["x", "y"]].to_numpy()
    start_mm, end_mm = place[segments["a"].to_numpy()], place[segments["b"].to_numpy()]
    along = (end_mm - start_mm) / np.hypot(*(end_mm - start_mm).T)[:, None]
    from_origin = start_mm[:, 0] * along[:, 1] - start_mm[:, 1] * along[:, 0]
    of_strand = segments.assign(
        dx=np.round(along[:, 0], 9), dy=np.round(along[:, 1], 9), off=np.round(from_origin, 9)
    )[capillary]
    lines_of_strand = of_strand.groupby("strand")[["dx", "dy", "off"]].nunique()
    assert 60 < len(lines_of_strand) <= 96 and set(lines_of_strand.index) <= set(range(96))
    assert (lines_of_strand.to_numpy() == 1).all()
    assert of_strand.groupby(["dx", "dy", "off"])["strand"].nunique().max() == 1
    made = build_scene(*tables, FLAT, device)
    shots = [acquire(made, seed, CORE) for seed in (0, 1)]

    found = labels(made, shots[0])

    assert all(array.shape == (side, side) for array in found.values())
    lines = found["centreline_superficial"]
    assert set(np.unique(lines).tolist()) == {0.0, 6.5, 60.0} and (lines > 0).sum() > 12000
    # the lines of 96 capillaries cross each other and three wide vessels in some 1,200
    # places. Where three of them meet within a pixel or two, a thinning that breaks no
    # line can leave four pixels in a block: in two places of this network
    on_line = lines > 0
    blocks = on_line[1:, 1:] & on_line[:-1, :-1] & on_line[1:, :-1] & on_line[:-1, 1:]
    assert blocks.sum() <= 4
    per_mm = side / device.field_mm
    in_the_outline = math.pi * (0.30 * per_mm) ** 2
    assert found["zone_outline"].sum() == pytest.approx(in_the_outline, rel=0.02)
    assert (
        found["zone_outline"].sum() < found["zone_superficial"].sum() < 2.5 * in_the_outline
    )
    assert not (found["zone_visible_superficial"] & ~found["zone_superficial"]).any()
    # every vessel of this network stands far above one grey level: the thin label is
    # every line of the slab, and the thick one what the picture shows of the three
    # wide vessels
    assert np.array_equal(found["policy_thin"], lines > 0)
    assert not (found["policy_thick"] & ~found["visible_superficial"]).any()
    wide = np.isin(found["visible_kind_superficial"], (ARTERY, VEIN))
    assert dice(found["policy_thick"], wide) > 0.97
    # the strokes of the three wide vessels, 5.31 pixels wide, over the length of their
    # courses through the field; they cross in two places
    stroke = float(stroke_px(POLICIES["policy_large"], 60.0, 1000.0 / per_mm))
    courses_px = sum(
        chord_px(point, degrees, device)
        for point, degrees in (((0.0, 0.95), 8.0), ((0.0, -0.85), -6.0), ((-1.0, 0.0), 96.0))
    )
    assert 900 < courses_px < 930 and stroke == pytest.approx(5.31, abs=0.005)
    assert found["policy_large"].sum() / courses_px == pytest.approx(stroke, rel=0.03)
    assert not found["policy_deep"].any() and not found["visible_deep"].any()

    # the grey of a picture of 304 pixels a side has nearly the same mean and spread
    # in two scans: a cut of two SDs moves by less than 0.05 of one
    first, second = (shot.images["superficial"].astype(np.float64) for shot in shots)
    cut = (2.0 * second.std() + second.mean() - first.mean()) / first.std()
    assert 0.0 < abs(cut - 2.0) < 0.05

    # the same network without strands
    nameless = build_scene(*gate_network(), FLAT, small())
    shot = acquire(nameless, 0, CORE)
    with pytest.raises(ValueError, match="'policy_thin' keeps or drops whole vessels"):
        labels(nameless, shot)
    without = {name: record for name, record in POLICIES.items() if record.add == ()}
    del without["policy_deep"]
    found = labels(nameless, shot, policies=without)
    assert list(without) == ["policy_all", "policy_large", "policy_thick"]
    assert all(found[name].dtype == bool for name in without)


# ----------------------------------------------------------------------------
# whole fields: what the pictures show above their noise, kinds, and the time
# ----------------------------------------------------------------------------
def without_vessels(tables: Tables, surfaces: Surfaces, device: Preset) -> Scene:
    """The scene of a network with one piece, the one that lies furthest outside the
    field: the tissue of the network under a device, with no vessel in a picture."""
    nodes, segments, meta = tables
    place = nodes[["x", "y"]].to_numpy(dtype=float)
    middle = (place[segments["a"].to_numpy()] + place[segments["b"].to_numpy()]) / 2.0
    away = np.abs(middle - np.asarray(meta["field"]["centre"], dtype=float)).max(axis=1)
    furthest = int(np.argmax(away))
    assert away[furthest] > device.field_mm / 2.0 + 0.25
    empty = build_scene(nodes, segments.iloc[[furthest]], meta, surfaces, device)
    assert not any(empty.counts["lumen_fraction"].values())
    return empty


def kinds_of_what_is_shown(
    found: dict[str, np.ndarray], slab: str, alone: bool = False
) -> dict[int, float]:
    """Of the pixels of what a scan can show of a slab that lie more than half over the
    lumen of an artery, the share that has the kind of an artery, and the same for the
    veins; NaN for a kind without such a pixel. With ``alone`` a pixel that lies more
    than half over the lumen of the other kind as well is left out: where an artery
    and a vein cross, a pixel lies over both and has the kind of the wider."""
    shown, kinds = found[f"visible_{slab}"], found[f"visible_kind_{slab}"]
    over = {ARTERY: found["lumen_artery"] > 0.5, VEIN: found["lumen_vein"] > 0.5}
    shares = {}
    for kind, other in ((ARTERY, VEIN), (VEIN, ARTERY)):
        asked = shown & over[kind] & ~(over[other] & alone)
        shares[kind] = float((kinds[asked] == kind).mean()) if asked.any() else math.nan
    return shares


# What the labels of a cached network are held to on each device: the least Dice of
# what a scan can show with the pixels that stand above the noise, in the superficial
# and in the deep slab, before the display of the device and after what its software
# takes away.
ABOVE_THE_NOISE = {
    "angiovue_3mm": {"linear": (0.90, 0.90), "processed": (0.90, 0.90)},
    "plex_3mm": {"linear": (0.90, 0.90), "processed": (0.83, 0.90)},
}


@pytest.mark.parametrize("name", list(ABOVE_THE_NOISE))
def test_what_a_scan_can_show_is_what_stands_above_the_noise_in_half_of_twenty_scans(
    name: str,
) -> None:
    """On a cached network of 87,000 pieces in a field of 3 mm, in the nominal scan
    without motion: a pixel stands above the noise in a scan when it exceeds the value
    that 97.5 of 100 pixels of the same slab stay below in the scan of the same seed
    without vessels, and it is detected when it does so in half of twenty scans or
    more. The label of what a scan can show is made once, of the network and the
    record of the first scan, and has a Dice of 0.90 or more with what is detected, in
    the superficial and in the deep slab.

    The rule of the label ends at the composition of a picture. The software of a
    PLEX Elite takes the offsets of the rows and a local background away after that,
    which lowers a picture under and beside its vessels: held against pictures after
    those two steps, the label of the superficial slab is the wider one. Of the pixels
    that it marks a quarter does not stand above the noise then, and next to all that
    stand above it are marked.

    On the same network the kinds: of the pixels of what the scan shows at all depths
    that lie more than half over the lumen of an artery, 95 of 100 or more have the
    kind of an artery, and so for the veins, where a pixel that lies as much over the
    other kind is left out. With those pixels counted, as the target is written, it is
    91 to 93 of 100: where an artery and a vein lie over each other a pixel has one
    kind, that of the wider vessel."""
    nodes, segments, meta, layer_grid = cached("mesh_2001_3")
    device = preset(name)
    *tables, surfaces = legacy_network(nodes, segments, meta, layer_grid=layer_grid)
    made = build_scene(*tables, surfaces, device)
    empty = without_vessels((tables[0], tables[1], tables[2]), surfaces, device)
    scan = Acquisition(motion=0.0)
    slabs = ["superficial", "deep"]
    shape = (device.a_scans, device.a_scans)
    above = {
        part: {slab: np.zeros(shape) for slab in slabs} for part in ABOVE_THE_NOISE[name]
    }
    first = None
    for seed in range(1, 21):
        shot = acquire(made, seed, scan, slabs)
        noise = acquire(empty, seed, scan, slabs)
        first = first or shot
        for slab in slabs:
            before = (shot.linear[slab], noise.linear[slab])
            after = tuple(
                processed(
                    picture.astype(np.float64),
                    device.display,
                    scan.processing,
                    made.grid.pitch_um,
                )
                for picture in before
            )
            for part, (picture, of_noise) in (("linear", before), ("processed", after)):
                above[part][slab] += picture > float(np.percentile(of_noise, 97.5))
    assert first is not None

    found = labels(made, first, [*slabs, "all"], policies=False)

    assert made.counts["segments_in_field"] > 80_000
    for part, least in ABOVE_THE_NOISE[name].items():
        for slab, least_dice in zip(slabs, least):
            shown, detected = found[f"visible_{slab}"], above[part][slab] >= 10
            assert 0.15 < detected.mean() < 0.75 and 0.15 < shown.mean() < 0.75
            assert dice(shown, detected) >= least_dice, (part, slab, dice(shown, detected))
    # an artery that the scan shows is labelled an artery, and a vein a vein, in the
    # picture of all depths, where the lumen of a kind is the lumen that is shown
    alone = kinds_of_what_is_shown(found, "all", alone=True)
    assert alone[ARTERY] >= 0.95 and alone[VEIN] >= 0.95, alone
    as_written = kinds_of_what_is_shown(found, "all")
    assert 0.90 <= as_written[ARTERY] < 0.95 and 0.90 <= as_written[VEIN] < 0.95, as_written
    for lumen in ("lumen_artery", "lumen_vein"):
        assert (found["visible_all"] & (found[lumen] > 0.5)).sum() > 5000, lumen
    if name == "plex_3mm":
        shown = found["visible_superficial"]
        detected = above["processed"]["superficial"] >= 10
        assert (
            dice(shown, detected) < dice(shown, above["linear"]["superficial"] >= 10) - 0.05
        )
        assert (shown & detected).sum() > 0.98 * detected.sum()
        assert 0.70 * shown.sum() < (shown & detected).sum() < 0.80 * shown.sum()


def test_an_artery_that_a_scan_shows_is_labelled_an_artery_and_a_vein_a_vein(
    eye: Tables, many_directions: Tables
) -> None:
    """Of the pixels of what a scan can show that lie more than half over the lumen of
    an artery, 95 of 100 or more have the kind of an artery, and so for the veins: a
    kind is that of the vessel of a pixel and no guess by the nearer lumen. In the
    little eye, in the nominal scan of each of three devices and in a scan with six
    times its motion and a blink, where the eye is shown twice in places, and in a
    field with three arteries and three veins in six directions. In these small
    fields an artery and a vein cross within a millimetre: the pixels of a crossing
    lie over both and have the kind of the wider, and are left out here."""
    moving = Acquisition(motion=6.0, blinks=1)
    cases = [
        (eye, PATTERN, name, scan)
        for name in ("angiovue_3mm", "triton_3mm", "plex_3mm")
        for scan in (Acquisition(), moving)
    ]
    cases += [(many_directions, TWO_MM, "angiovue_3mm", moving)]
    counted = 0
    for number, (tables, pattern, name, scan) in enumerate(cases):
        made = build_scene(*tables, FLAT, preset(name, **pattern))
        found = labels(made, acquire(made, 2 + number, scan), policies=False)
        for slab in ("superficial", "all"):
            shares = kinds_of_what_is_shown(found, slab, alone=True)
            assert shares[ARTERY] >= 0.95, (name, number, slab, shares)
            assert shares[VEIN] >= 0.95, (name, number, slab, shares)
        over = found["visible_all"] & (found["lumen_artery"] > 0.5)
        assert over.sum() > 150, (name, number)
        counted += int(over.sum())
    assert counted > 5000


@pytest.mark.parametrize("pixels", [64, 250])
def test_the_labels_of_a_scan_with_motion_have_the_shape_of_its_picture(
    eye: Tables, pixels: int
) -> None:
    """``export_pixels`` of a preset gives the shape of its pictures and of every label,
    with fewer pixels than the device has A-scans and with more, in a scan with
    motion as in one without: a share and a map of the record are resampled, a line
    and a stroke are drawn on the pixels of the picture, part by part, and the fine
    grid has four fine pixels to an A-scan whatever the picture has."""
    device = small(export_pixels=pixels)
    made = build_scene(*eye, FLAT, device)
    shot = acquire(made, 3, Acquisition(motion=6.0, blinks=1))
    assert all(picture.shape == (pixels, pixels) for picture in shot.images.values())
    assert shot.record["displacement_um"].shape == (100, 100)

    found = labels(made, shot, fine=True)

    for label, array in found.items():
        side = 400 if label.endswith("_fine") else pixels
        assert array.shape == (side, side), label
    for pattern, entry in LABELS.items():
        for label in names_of(pattern, list(device.slabs), list(POLICIES)):
            assert found[label].dtype == np.dtype(entry["dtype"]), label
    assert found["displacement_um"].max() > 10.0 and found["blink"].any()
    lines = found["centreline_superficial"] > 0
    assert lines.sum() > 4 * pixels
    # a line lies on the lumen that the scan acquired: it was drawn where the first
    # volume read, on the pixels of this picture
    over_lumen = ndimage.binary_dilation(found["lumen_superficial"] > 0, iterations=1)
    assert (lines & over_lumen).sum() > 0.97 * lines.sum()
    still = labels(made, acquire(made, 3, Acquisition(motion=0.0)))
    assert not np.array_equal(still["centreline_superficial"] > 0, lines)


def test_a_displaced_line_that_holds_no_pixel_of_a_small_picture_draws_nothing(
    eye: Tables,
) -> None:
    """A picture with fewer pixels than A-scans has A-scans that hold the centre of no
    pixel: of 100 rows of A-scans under 60 pixels the row 51. Where such a row alone is
    displaced, the lines, the lumens and the strokes of the picture are drawn part by
    part, and the part of that row has no pixel of its own: they are those of the scan
    that lay still, pixel by pixel. Of a row that holds pixels they are others."""
    made = build_scene(*eye, FLAT, small("plex_3mm", export_pixels=60))
    of_a_pixel = {int((pixel + 0.5) * 100 / 60) for pixel in range(60)}
    assert 51 not in of_a_pixel and 50 in of_a_pixel
    nominal = Acquisition(motion=0.0)
    still = labels(made, scan_with(made, 2, nominal, [planted()]))
    drawn = [
        name
        for name in still
        if name.startswith(("centreline_", "calibre"))
        or name in ("policy_thin", "policy_large")
    ]
    assert len(drawn) > 6
    for row, alike in ((51, True), (50, False)):
        lines = planted(events=[event(row, step_um=(40.0, 30.0), hold=1)])
        shot = scan_with(made, 2, nominal, [lines])
        assert np.flatnonzero(shot.record["displacement_um"].any(axis=1)).tolist() == [row]
        found = labels(made, shot)
        assert all(found[name].shape == (60, 60) for name in found)
        same = [np.array_equal(found[name], still[name]) for name in drawn]
        assert all(same) if alike else not any(same[:4]), row


# Builds the network of 90,000 segments that the cost of a scan is measured on, with a
# strand for every capillary so that every policy can be drawn, scans it as the device
# does and with three times its motion, and makes the labels of each: of the first for
# the first time, when the scene keeps what the labels work out for a beam, and a
# second time, and those of the scan with motion. Prints the pieces of the scene, the
# seconds of the three calls as the time that the processor worked for the process and
# then by the clock, the A-scans that the scan with motion read beside their place, the
# number of the labels, and the peak of the process in MB (nan where the system does
# not keep it).
LABEL_COST_SCRIPT = """
import sys, time
import numpy as np
sys.path.insert(0, sys.argv[3])
import octa_helpers
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.labels import labels
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene

device = PRESETS[sys.argv[1]]
nodes, segments, meta = octa_helpers.dense_network(device, float(sys.argv[2]))
capillary = (segments["kind"] == octa_helpers.CAPILLARY).to_numpy()
line = np.cumsum(np.diff(segments["a"].to_numpy(), prepend=-2) != 1)
segments["strand"] = np.where(capillary, line, -1)
made = build_scene(nodes, segments, meta, octa_helpers.FLAT, device)
nominal = acquire(made, 2, Acquisition(motion=0.0))
moving = acquire(made, 2, Acquisition(motion=3.0))
worked, clock = [time.process_time()], [time.perf_counter()]

def done():
    worked.append(time.process_time())
    clock.append(time.perf_counter())

found = labels(made, nominal)
done()
labels(made, nominal)
done()
labels(made, moving)
done()
displaced = int((moving.record["displacement_um"] > 0).sum())
peak = float("nan")
try:
    with open("/proc/self/status") as status:
        marks = [line.split()[1] for line in status if line.startswith("VmHWM:")]
    peak = float(marks[0]) / 1024.0
except (OSError, IndexError):
    pass
print(made.counts["segments_in_field"], *np.diff(worked), *np.diff(clock), displaced, len(found), peak)
"""


def test_what_the_labels_of_a_scan_cost(capsys: pytest.CaptureFixture[str]) -> None:
    """The labels of a scan of 90,000 segments at 3 mm, every label of the three slabs
    of an AngioVue with the five policies. The seconds are printed, as the time that
    the processor worked for the process and, in brackets, by the clock. More than 15
    s of work for the labels of a scan without motion, the first of a scene, is
    warned of and not failed; the labels of a scan with displaced B-scans take longer
    by what the displaced A-scans read again. The whole process, the scene and three
    scans with it, stays under 1.2 GB."""
    ran = subprocess.run(
        [
            sys.executable,
            "-c",
            LABEL_COST_SCRIPT,
            "angiovue_3mm",
            "0.086",
            str(Path(__file__).parent),
        ],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    )

    in_field, *seconds, displaced, count, peak_mb = (
        float(number) for number in ran.stdout.split()
    )
    (first, second, moving), by_clock = seconds[:3], seconds[3:]

    with capsys.disabled():
        print(
            f"\nangiovue_3mm, {in_field:,.0f} segments, {count:.0f} labels: those of a scan "
            f"without motion in {first:.1f} s ({by_clock[0]:.1f} s by the clock; with what "
            f"the scene keeps for the labels), a second time in {second:.1f} s "
            f"({by_clock[1]:.1f} s), those of a scan with three times the motion of the "
            f"device, in which {displaced:,.0f} A-scans read beside their place, in "
            f"{moving:.1f} s ({by_clock[2]:.1f} s), peak of the process {peak_mb:.0f} MB"
        )
    assert 90_000 <= in_field < 99_000 and len(by_clock) == 3
    assert count == 50 and displaced > 3000
    if first > 15.0:
        warnings.warn(
            f"The labels of a scan of {in_field:,.0f} segments for angiovue_3mm took "
            f"{first:.1f} s of work on one core, and {moving:.1f} s for a scan with "
            "displaced B-scans: more than 15 s.",
            stacklevel=1,
        )
    if math.isnan(peak_mb):
        pytest.skip("This system does not keep the peak of the memory of a process.")
    assert peak_mb < 1024.0 * 1.2
