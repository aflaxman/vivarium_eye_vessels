"""The labels of the OCTA instrument: what is refused, the labels that are geometry, what
a grader of the picture would draw, and the policies of the public label sets.

A label is drawn from the network and never detected in the picture. So what a label
has to be is worked out here a second time from the tables of the network, with code of
the tests' own: the lumen of a slab from the cells of the scene, a calibre and a stroke
from the distance of every pixel to every piece, the inside of an outline by counting
crossings, the reach of a slab from the depth and the radius of a piece. Where a label
is a line, it is held by what a line is: thinned to one pixel, in one part, on the axes
of its pieces and as long as the measures count it. What a grader would draw is held
against the pictures themselves: the picture of a scan without speckle, read at half
the height of its ridges, and the mean of the pictures of sixteen scans with speckle.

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

The shots of these tests are of the scan with speckle and nothing else (``CORE``) or of
the scan that shows the noise-free signal (``QUIET``), in which the level that hides a
vessel is the black of the display. A scan with static noise or tails asks two things
of the composition of a picture, the level of the static noise at a place and the
weight of a tail: what the labels ask, and what they make of the answers, is held here
against a stand-in in the place of the composition, whose answers are planted. That
the answers of the composition itself are those of the pictures is held where the
parts of the instrument are held against each other (``tests/test_octa_package.py``).
The chain has the motion of a scan and the labels do not follow it yet: a shot whose
record says that its scan had some is made by hand here, to show that it is refused.

Nothing is downloaded, and the one file that is read is the source of the module.
"""

import ast
import dataclasses
import inspect
import math
import types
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
    digests,
    fingerprint,
    forked_tree,
    gate_network,
    little_eye,
    network,
    roles,
    vessel,
    with_roles,
)
from scipy import ndimage
from scipy.spatial import cKDTree

from vivarium_eye_vessels.octa import labels as lb
from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.acquire import Shot, acquire, grey_levels
from vivarium_eye_vessels.octa.labels import (
    CALIBRATIONS,
    LABELS,
    POLICIES,
    POLICY_EVIDENCE,
    Policy,
    labels,
)
from vivarium_eye_vessels.octa.presets import Preset, preset
from vivarium_eye_vessels.octa.randomise import QUIET
from vivarium_eye_vessels.octa.scene import Scene, build_scene, legacy_network
from vivarium_eye_vessels.octa.surfaces import SURFACES, Surfaces, from_layer_grid
from vivarium_eye_vessels.retina import interchange
from vivarium_eye_vessels.vnv import octa_measures as om

FINE_PER_A_SCAN = 4
A_SCANS_BEYOND = 8
# Height of a depth cell, um.
CELL_UM = 5.0
# The numbers of a policy, each of which has its evidence.
NUMBERS_OF_A_POLICY = ("lumen_um", "level", "ring_um", "stroke", "expected_level", "grey")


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
    """A shot whose record says that it was made with other settings: the pictures are
    those of the shot, which is how a shot can be shown to be refused, or read as the
    chain will make it once it has the step."""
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
    assert list(LABELS)[14:] == ["<policy>", *POLICIES]
    types = {name: entry["dtype"] for name, entry in LABELS.items()}
    assert {name for name, dtype in types.items() if dtype == "uint8"} == {
        "centreline_kind",
        "visible_kind_<slab>",
    }
    assert types["calibre"] == types["centreline_<slab>"] == "float32"
    assert LABELS["calibre"]["unit"] == LABELS["centreline_<slab>"]["unit"] == "um"
    # a line, a stroke, a kind and a label of a policy are drawn for the pixels of the
    # picture: they have no form on the fine grid
    without_fine = {name for name, entry in LABELS.items() if entry["fine"] == "no"}
    assert without_fine == {
        "calibre",
        "centreline_<slab>",
        "centreline_kind",
        "visible_kind_<slab>",
        "<policy>",
        *POLICIES,
    }
    for name, record in POLICIES.items():
        assert LABELS[name]["dtype"] == "bool" and LABELS[name]["slabs"].startswith(
            record.slab
        )
        assert f"POLICIES[{name!r}]" in LABELS[name]["definition"]
        assert "start values" in LABELS[name]["definition"]


def test_the_labels_of_a_shot_are_those_of_its_pictures(
    scene_of_eye: Scene, shot_of_eye: Shot, labels_of_eye: dict[str, np.ndarray]
) -> None:
    """Without a list of slabs the labels are those of the slabs of which the shot has
    pictures. A slab that is asked for alone has the labels that it has with the
    others, and a label that belongs to no slab is the same whatever slabs are asked
    for."""
    by_slab = [name for name in labels_of_eye if name.endswith(("_deep", "_deep_fine"))]
    assert len(by_slab) == 11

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
        # the cells above the deep slab are those of the superficial slab: one pair of maps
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
    others = {
        "preset 'triton_3mm'": build_scene(*eye, FLAT, small("triton_3mm")),
        "pictures of 80 pixels": build_scene(*eye, FLAT, small(export_pixels=80)),
        "a beam of 12 um": build_scene(*eye, FLAT, small(beam_fwhm_um=12.0)),
        "a unit V of 1.47": build_scene(*eye, FLAT, small(speckle_cv=0.3)),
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


@pytest.mark.parametrize(
    "setting, value, step",
    [
        ("motion", 1.0, "the displacement of a B-scan"),
        ("blinks", 1, "the band of a blink"),
    ],
)
def test_a_shot_with_a_setting_whose_step_the_labels_do_not_have_is_refused(
    scene_of_eye: Scene, shot_of_eye: Shot, setting: str, value: float, step: str
) -> None:
    """The chain takes a scan with motion, and the labels do not follow one yet. They
    have their own list of what they cannot follow: a label that lay beside a displaced
    B-scan, or in the band of a blink, would be wrong without a word."""
    assert getattr(CORE, setting) == 0
    with pytest.raises(
        NotImplementedError, match=f"no step for {step}.*{setting} = {value!r}"
    ):
        labels(scene_of_eye, with_settings(shot_of_eye, **{setting: value}))
    assert set(lb._WITHOUT_A_STEP) == {"motion", "blinks"}


def test_a_filter_that_an_acquisition_does_not_take_is_refused(eye: Tables) -> None:
    """Two numbers set the width of a filter of the labels: the smoothing of a picture
    and the width of the beam. The labels take what an acquisition takes, a Gaussian
    with a sigma of up to 256 pixels of the grid that the acquisition filters, and
    refuse a wider one by its name before an array is made. The acquisition makes no
    shot with such a filter, so the shot is one of another scene of the same name, or
    has a record that was written by hand."""
    like = acquire(build_scene(*eye, FLAT, small()), 1, QUIET, ["deep"])
    for smooth in (256.5, 1e9):
        made = build_scene(*eye, FLAT, small(smooth_px=smooth))
        with pytest.raises(
            ValueError, match=f"'smooth_px' of the preset.*{smooth!r}.*0 to 256 pixels"
        ):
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
    """A shot of a preset that smooths its pictures with a sigma of 256 pixels, and a
    shot under a beam with a sigma of 256 fine pixels, both of which the acquisition
    makes, have their labels. The lumen, the lines and the strokes of the large vessels
    are where they are under any filter; what a grader would draw of such a picture is
    another matter, and no vessel is drawn under a beam that leaves next to nothing of
    it."""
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
    assert list(without) == list(labels(made, shot, policies={})) and len(without) == 30
    # the network is the little eye: but for the labels of the policies it has its labels
    of_eye = labels(build_scene(*eye, FLAT, small()), shot, policies=False)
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
    assert level == pytest.approx(1.3 / 255.0)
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
    that sees 8 looks the table ends there. One that sees ten million has no table of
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
    assert set(tabled_up_to) == {8.0}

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
        assert level == pytest.approx(shift + (1.3 - shift) / 255.0)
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
# the two steps that the labels ask of the composition of a picture
# ----------------------------------------------------------------------------
def test_the_labels_ask_the_composition_for_the_noise_level_and_for_the_tails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What the labels ask of the composition of a picture, and what they make of its
    answers, held against a stand-in that has the signatures of the composition and
    answers of the test's own: the level of the static noise at every A-scan, below
    which no vessel is drawn, and the weight of a tail, with which the removal of
    projections takes a vessel that lies under another out of the label of the deep
    slab. The record of the shot is that of a quiet scan with the two settings written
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

    stand_in = types.ModuleType("vivarium_eye_vessels.octa.compose")
    for function in (noise_gain, static_noise, tail_weights):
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
        drawn[50:], without["visible_superficial"][50:]
    )
    assert not found["visible_kind_superficial"][:50].any()

    # the weight of a tail: asked for the slab from which projections are removed, for
    # a scan whose B-scans are not displaced
    tails = [call for call in asked if call[0] == "tail_weights"]
    assert len(tails) == 1 and tails[0][1] is made and tails[0][2:] == ("deep", None)
    # the deep vessel under the superficial one is taken for its projection where the
    # tail is heavy, and is drawn where it is light; the one that lies alone is drawn
    deep = found["visible_deep"]
    assert not deep[25:35, :48].any() and deep[29:31, 52:].any(axis=0).all()
    assert np.array_equal(deep[50:], without["visible_deep"][50:])
    assert np.array_equal(deep[:, 52:], without["visible_deep"][:, 52:])
    # nothing of this changes a label that is geometry
    for name in ("lumen_deep", "centreline_deep", "zone_deep", "calibre"):
        assert np.array_equal(found[name], without[name]), name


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
        "draw": "expected",
        "expected_level": 0.7,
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
    ("policy_all", "expected_level"),
    ("policy_thin", "level"),
    ("policy_deep", "level"),
    ("policy_deep", "ring_um"),
]


def test_the_table_of_the_policies_holds_the_start_values() -> None:
    assert list(POLICIES) == list(START_VALUES)
    for name, said in START_VALUES.items():
        record = POLICIES[name]
        assert dataclasses.asdict(record) == {**UNSAID, **said}, name
        assert record == Policy(**said) and record.tag == "start"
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
    assert (found["policy_all"] & ~near_wide).sum() > 1000
    # the label of strokes is the strokes of the artery of 44 um and of the vein of 52
    # um, 3.89 and 4.56 pixels wide, and no pixel more
    large, marked = POLICIES["policy_large"], found["policy_large"]
    width = stroke_px(large, lumen[wide], 10.0)
    assert sorted(set(np.round(width, 2).tolist())) == [3.89, 4.56]
    inside, inside_or_on_edge = within_strokes(start[wide], end[wide], width, marked.shape)
    assert marked[inside].all() and not (marked & ~inside_or_on_edge).any()
    assert marked.sum() > 700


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
    """The roles of the exchange format may change until the capillary beds are
    written. The labels find the drawn vessels of a network by the roles that the
    format gives them when the labels are made, under either of two tables, in which
    a capillary of a bed has another number."""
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
