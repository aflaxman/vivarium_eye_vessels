"""The parts of the OCTA instrument fit each other.

The presets, the surfaces, the raster, the scene, the randomiser, the composition, the
acquisition and the measures of a picture are each tested by themselves. These tests
hold what one of them hands another: the names by which the measures know a device and a slab, the
published numbers that two modules hold each in its own form, the networks of the bench
against what a preset reads of a network, the layer file of a saved network against the
surfaces, and the geometry. For the last a network of the bench is put on the fine grid
of every preset, drawn by the raster, cut by the slab rule of the preset and read back
with the readings of the bench, which have to find every vessel where the network has
it. The lines and strokes of the raster are thinned and measured as the measures read a
vessel label.

The fine grid of a preset is laid out here a second time (``on_the_fine_grid``): four
fine pixels to an A-scan and eight A-scans beyond the field on every side, column 0 at
the smallest x and row 0 at the greatest y. The scene of a network of the bench has to
lie on that grid, with the cells that the raster draws there, and its pieces have to
carry the flow response of the bench.

A picture is made of a scene and of the settings of one scan, by the acquisition, which
takes both. What the two hand it is held here by its rules (``acquire.beam_um``,
``acquire.CELL_KEY``): the beam of a scan is a width for which a scene keeps what was
computed, and it ends inside the grid on which the scene has drawn the vessels, also in
the scan that the randomiser draws furthest out of focus; a depth cell of a scene gives
the key of its random numbers; the unit of a picture follows the speckle of its scan;
and the acquisition acts on every setting of a scan and takes every scan that the
randomiser draws, as it is drawn. And what the acquisition hands on: its picture of a
network of the bench lies where the bench reads it, and the measures take the pictures
of a shot as they are, those at equal length of line in a region that is found on the
superficial picture. None of this loads Vivarium or the growth engine.

A slab is composed of its flow, of the tail of the vessels above it and of its static
noise. Which slab has a tail follows from the surface at which its rule begins, which a
preset names, a scene cuts and the acquisition asks for; the fields of the noise are
drawn on the keys of the zones as a scene numbers them; and the record of a shot holds
what the level of its noise is computed of at every place, which is what a label of the
vessels that can be seen is drawn against.

Two more seams are those of the forms of a preset and of the roles of a network. A
preset names the law of a look and the rule of the looks by a word, which the raster
and the acquisition take, each from a list of its own; and the unit of a picture with a
speckle that is correlated in depth is computed by the presets with the steps of the
acquisition, on a stream of the randomiser, for a lumen whose cells hold the looks that
the raster gives the cells of such a lumen. The scene and the measures each write a
role into a network that they make, and find it by one lookup, which stands in both
because the measures load nothing of the instrument.

The motion of a scan is drawn from numbers of a preset with two settings of the scan,
and it is laid on the fine grid of a scene: every number of the motion of a preset acts
on what is drawn; a plan is drawn for every scan that the randomiser draws, and the
bound that a plan sets to its events lies far beyond any of them; a B-scan that is
displaced as far as the beam of its scan lets it be still has all of its beam on the
grid, where one that is displaced as far as a scan in focus may be has not; and the
shifts of a plan are what the composition reads the weight of a tail through, by the
one convention of a displacement and within its reach. The acquisition draws that plan
for every scan and writes into the record of the shot what it was; and in the pictures
of a scan in which the eye drifts the measures find its lines to wander.

The labels of a shot are a seam of their own. They are made of the scene and of the
record of the shot, and have to lie where the picture lies, take every shot that the
acquisition makes, of a scan with motion as of one without, say where a scan moved as
its record says it, and be read by the measures as the labels of a public data set
are. On every preset a scan that the randomiser draws with much motion goes that whole
way: its labels of a place are those of the same scan without motion, read through the
shifts of its record. What hides a vessel in them has to be what the composition lays
into the picture: a vessel leaves a label at the background at which the noise of the
pictures reaches its ridge, and at the tails setting from which the record of a shot
marks its flow as removed.

The truth in depth counts what an eye cannot have and its network has. Two of its
counts are made on the graph of a network, where the measures of the capillary beds
make them for a report: the pairs of pieces whose lumens lie through each other where
their axes cross, and the length of the vessels that are not drawn inside the lumen of
a drawn one. The instrument loads nothing of the validation package, so each has the
rule as code of its own, and the two have to be one rule.

A data set is the last seam. It writes the labels of a shot as the arrays of one file
and describes them from the table of the labels: the names and the types that the
table gives for the slabs and the policies of a shot are those of the arrays that the
labels return. And it holds every scan as the randomiser draws it: the acquisition
takes every scan and the labels follow it, so a data set leaves no setting out of a
scan and has no rule by which it would. A run reads what a scan could show before the
labels of the scan are made, and has a scene that keeps much for a beam let go between
the two: that rests on what each of the three steps asks a scene to keep, the
acquisition the cells at its A-scans, what a scan could show nothing of its own, and
the labels their own maps and never those cells.

What a module gives to others is a list of names (``PUBLIC``). A name that a module
marks as its own with an underscore is taken by no other module of the instrument, but
for the few of a second list (``TAKEN_FROM_ANOTHER_MODULE``).
"""

import ast
import dataclasses
import inspect
import math
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from octa_helpers import (
    A_SHARPNESS,
    REPOSITORY,
    ROLE_TABLES,
    SOURCE,
    eye_in_depth,
    gate_network,
    instrument_sources,
    little_eye,
    network,
    roles,
    tables_of_roles,
    vessel,
    with_drift,
    with_seams,
)
from octa_presets_noncommercial import GREATEST_AT_THE_SHAPE, MOTION_SHAPE
from octa_presets_noncommercial import NUMBERS as UNDER_NOTICE
from scipy import ndimage, stats
from scipy.special import ndtri
from skimage.morphology import skeletonize

from vivarium_eye_vessels import octa, vnv
from vivarium_eye_vessels.octa import acquire as chain
from vivarium_eye_vessels.octa import compose
from vivarium_eye_vessels.octa import dataset as ds
from vivarium_eye_vessels.octa import labels as lb
from vivarium_eye_vessels.octa import motion, raster, scene, truth
from vivarium_eye_vessels.octa.acquire import (
    CELL_KEY,
    acquire,
    beam_sigmas_px,
    beam_um,
    cells_at_a_scans,
    speckle_normals,
)
from vivarium_eye_vessels.octa.presets import (
    LOOK_LAWS,
    LOOKS_RULES,
    PRESETS,
    Motion,
    Preset,
    looks_gain,
    overlap_b,
    plateau_gain,
    preset,
)
from vivarium_eye_vessels.octa.randomise import (
    PARAMS,
    QUIET,
    STREAMS,
    Acquisition,
    draw,
    generator,
    parameters,
)
from vivarium_eye_vessels.octa.surfaces import (
    SURFACES,
    flat,
    from_layer_grid,
    slab_bounds,
)
from vivarium_eye_vessels.retina import interchange
from vivarium_eye_vessels.vnv import capillary_anatomy
from vivarium_eye_vessels.vnv import octa_continuity as oc
from vivarium_eye_vessels.vnv import octa_measures as om

FINE_PER_A_SCAN = 4
A_SCANS_BEYOND = 8
# Full width at half maximum of a Gaussian over its sigma.
FWHM_PER_SIGMA = 2.3548
# The longest straight piece that the instrument takes, um: a piece lies in one or two
# depth cells and in one B-scan.
LONGEST_PIECE_UM = 15.0
# The two presets that were made for the vessels with side trees.
FOR_SIDE_TREES = ("plex_3mm_matched", "plex_3mm_export")
# A flat retina, um below the inner limiting membrane: the cut on which a network
# without a layer file is rendered.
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
# How much the layers of the layer file of these tests sink towards positive x, um per mm.
TILT_UM_PER_MM = 10.0
# Side of the grid on which lines and strokes are measured as labels, pixels, the size of
# its pixels in um, and the places within a pixel at which a vessel is laid.
LABEL_SIDE = 240
LABEL_UM = 10.0
LABEL_PLACES = (0.0, 0.2, 0.45, 0.625, 0.85)
# The modules that make a picture of a network. Three of the presets are held in a
# module of their own, of which the presets are made.
OF_A_PICTURE = (
    "presets",
    "presets_noncommercial",
    "surfaces",
    "raster",
    "scene",
    "randomise",
    "uneven",
    "compose",
    "motion",
    "acquire",
)
# The modules that make what is exact of a scene and of a scan: the labels of a picture,
# the rule that draws a piece of vessel as a tube in space, and the truth in depth of a
# scene, which is drawn by that rule.
OF_THE_LABELS = ("labels", "tubes", "truth")
# The module that draws a noisy scan in depth from a truth volume.
OF_A_VOLUME = ("depth_scan",)
# The module that writes pictures and labels as a data set.
OF_A_DATA_SET = ("dataset",)
# What each of them gives to others: the names that it defines without an underscore
# before them, in the order in which it defines them. A name more or a name less is a
# decision about what labels, data sets and reports may build on, and is made here too.
PUBLIC = {
    "presets": (
        "LOOK_LAWS",
        "LOOKS_RULES",
        "SPECKLE_RULES",
        "GAIN_RULES",
        "ROW_RULES",
        "SlabRule",
        "Noise",
        "Motion",
        "Display",
        "Gaps",
        "Uneven",
        "Sharpness",
        "Veil",
        "Preset",
        "Form",
        "FORMS",
        "OFF_BY_DEFAULT",
        "forms_of",
        "overlap_b",
        "looks_gain",
        "plateau_gain",
        "speckle_of_slab",
        "preset",
        "digest",
        "rests_on_all_scans",
        "terms",
        "NOTICE",
        "NONCOMMERCIAL",
        "PRESETS",
        "EVIDENCE",
        "RANDOMISER",
        "RANDOMISER_EVIDENCE",
        "NOT_CLAIMED",
        "NOT_CLAIMED_OF_ITS_CUT",
    ),
    "presets_noncommercial": (
        "NOTICE",
        "NAMES",
        "VALUES",
        "EVIDENCE",
        "NOT_CLAIMED",
        "RANDOMISER",
        "RANDOMISER_EVIDENCE",
    ),
    "surfaces": ("SURFACES", "Surfaces", "from_layer_grid", "flat", "slab_bounds"),
    "raster": (
        "DZ_UM",
        "COVER_FULL",
        "LOOKS_ONE",
        "THINNEST_UM",
        "LINE_STEP_PX",
        "Occupancy",
        "Windows",
        "occupancy",
        "coverage",
        "lines",
        "strokes",
        "values_of",
    ),
    "scene": (
        "FINE_PER_A_SCAN",
        "A_SCANS_BEYOND",
        "MOST_CELLS",
        "CELL_FREE_LAYER_UM",
        "LEAST_LUMEN_FRACTION",
        "SLAB_OF_THE_SHARES",
        "BEAMS_KEPT",
        "FLAT_DEPTHS_UM",
        "Grid",
        "border_um",
        "flow_weight",
        "Pieces",
        "Slab",
        "Zone",
        "Cell",
        "Scene",
        "check_network",
        "legacy_network",
        "build_scene",
        "check_preset",
    ),
    "randomise": (
        "STREAMS",
        "checked_seed",
        "generator",
        "Acquisition",
        "QUIET",
        "POPULATIONS",
        "PARAMS",
        "EVIDENCE",
        "parameters",
        "draw",
    ),
    "uneven": (
        "LEAST_ANGLE_DEG",
        "PIECES_OF_A_DIRECTION",
        "shares",
        "partners",
        "along_lines",
        "smooth_number",
    ),
    "compose": (
        "reflectance",
        "flow_factor",
        "noise_gain",
        "zone_fields",
        "static_noise",
        "tail_weights",
        "Composition",
        "above_about",
        "lost_to_removal",
        "back_from_removal",
        "grey_of_removal",
        "haze_of_removal",
        "share_of_own_flow",
        "rise_beside_flow",
        "noise_after_removal",
        "grey_at_feet",
        "grey_in_patches",
        "grain_of_scan",
        "composed",
    ),
    "motion": (
        "Plan",
        "reach_px",
        "plan",
        "strips_drawn",
        "strips",
        "shifts",
        "texture",
        "rise",
    ),
    "acquire": (
        "CELL_KEY",
        "GAP_REACH_CELLS",
        "FAST_AXES",
        "Shot",
        "Sampled",
        "Projection",
        "beam_um",
        "beam_sigmas_px",
        "ends_of_filter",
        "cell_under_beam",
        "mostly_displaced",
        "PartOfGrid",
        "parts_to_lay_again",
        "cell_in_parts",
        "cells_at_a_scans",
        "looks_about",
        "share_in_gaps",
        "with_gaps",
        "looks_seen",
        "speckle_normals",
        "largest_look",
        "project",
        "evened",
        "merged",
        "share_spread",
        "spread_out",
        "processed",
        "gain_of_picture",
        "white_of_shot",
        "grey_levels",
        "exported",
        "check_scan",
        "check_shot",
        "acquire",
    ),
    "labels": (
        "LABELS",
        "Policy",
        "POLICIES",
        "POLICY_EVIDENCE",
        "CALIBRATIONS",
        "labels",
    ),
    "tubes": (
        "PLACES",
        "MOST_LINES_ACROSS",
        "Tubes",
        "Plane",
        "lines_per_a_scan",
        "lines_inside",
        "check_tubes",
        "shares",
    ),
    "depth_scan": (
        "MOST_A_SCANS",
        "TISSUE",
        "LINES",
        "PARAMS",
        "IN_DEPTH",
        "PLEX_TISSUE",
        "PLEX_BACKGROUND",
        "PLEX_DEPTHS",
        "PLEX_PARAMS",
        "DEVICES",
        "parameters",
        "at_the_depths_of_the_device",
        "expected",
        "scan",
        "ARRAYS",
        "README",
        "OF_THE_DEVICE",
        "arrays_of_a_file",
        "main",
    ),
    "truth": (
        "FIRST_CELL",
        "CELLS",
        "BLOCK_CELLS",
        "MOST_CELLS",
        "UNITS",
        "CROSSING_REACH_UM",
        "VOLUME_TOLERANCE",
        "THIN_LUMEN_UM",
        "INSIDE_PART_UM",
        "FIRST_STRETCH_RADII",
        "FIRST_STRETCH_UM",
        "VOLUMES",
        "depth_axis",
        "tubes_of",
        "volume",
        "check",
        "measures",
        "against_cells",
        "cells",
        "shown",
        "shown_beyond",
        "displaced",
        "crossings",
        "through_each_other",
        "flipped",
        "digest",
    ),
    "dataset": (
        "FORMAT_VERSION",
        "DATASET_STREAMS",
        "FIXATION_SD_MM",
        "TABLES",
        "NETWORK_TABLES",
        "PICTURES",
        "other_files",
        "KNOWN_MISSES",
        "scene_of",
        "write_dataset",
        "check_dictionary",
        "finish_dataset",
        "main",
    ),
}
# A name with an underscore before it is its module's own. These are the few that another
# module of the instrument takes all the same, by the module that takes them and the
# module that has them. The speckle of a scan and the unit of its picture are computed
# with one quantile function for a look that is the mean of Weibull variates, and both
# refuse a speckle that is correlated over more depth than one number says: the
# interface has a name for neither. And every Gaussian filter of the instrument, the
# beam, the smoothing and the local background of the acquisition as the fields of the
# noise of the composition, is refused beyond one and the same number of pixels, which
# is also where the labels refuse the smoothing and the beam of a shot. The presets have
# that number, because a record of a preset refuses the lengths of two forms by it. The
# random field that says where the gaps of a scan lie is made as the composition makes
# the fields of its noise, by one function. And the tissue
# that a slab holds at an A-scan, by which a bright line of the acquisition raises it,
# is counted as the composition counts it for the static noise of the slab: between
# its bounds and not above the inner surface. And the numbers of a scene count the lumen
# of every kind and of every bed drawn by itself: the truth takes of the rule a drawing
# that makes the lumen and no other array over the voxels, where the one drawing of the
# interface lays five arrays on them. How far the filter of a beam reaches, which the
# labels ask of the step that lays the beam, is no name of this list: it is a public
# name of the acquisition (ends_of_filter). One is a number: the spread of the black
# between two scans, which the randomiser takes from the presets, because one of them has
# another that is computed from it. Another is the most that two draws of speckle may be
# alike, by which the presets refuse a form and the acquisition a correlation of its
# beam. What is left are small functions that stand
# once and are read where they are needed: whether a value is a number, the place of a
# uniform number between two limits, and a number for every B-scan of a volume laid over
# a picture.
TAKEN_FROM_ANOTHER_MODULE = {
    ("acquire", "compose"): ("_correlated", "_inner_surface", "_tissue_between"),
    ("acquire", "presets"): (
        "_MOST_ALIKE",
        "_MOST_SIGMA_PX",
        "_MOST_SPECKLE_DEPTH_UM",
        "_weibull_quantile",
    ),
    ("compose", "presets"): ("_MOST_SIGMA_PX",),
    ("labels", "acquire"): ("_along_b_scans",),
    ("labels", "presets"): ("_MOST_SIGMA_PX",),
    ("motion", "randomise"): ("_within",),
    ("randomise", "presets"): ("_BLACK_SHIFT_SD", "_is_number"),
    ("scene", "presets"): ("_is_number",),
    ("truth", "tubes"): ("_lumen_alone",),
}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. The parts have to fit each other there as well."""
    with np.errstate(all="raise"):
        yield


def pitch_um(device: Preset) -> float:
    """The distance between two A-scans of a preset, um."""
    return 1000.0 * device.field_mm / device.a_scans


def border_um(device: Preset) -> float:
    """How far beyond its field a preset reads a network, um: eight A-scans, and three
    sigmas of its beam."""
    return A_SCANS_BEYOND * pitch_um(device) + 3.0 * device.beam_fwhm_um / FWHM_PER_SIGMA


def on_the_fine_grid(
    nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], device: Preset
) -> dict[str, Any]:
    """The pieces of a network as the raster takes them, on the fine grid of a preset
    about the centre of the field of the network."""
    fine_um = pitch_um(device) / FINE_PER_A_SCAN
    beyond = FINE_PER_A_SCAN * A_SCANS_BEYOND
    side = FINE_PER_A_SCAN * device.a_scans + 2 * beyond
    centre_x, centre_y = meta["field"]["centre"]
    place = nodes[["x", "y"]].to_numpy()
    column = (place[:, 0] - (centre_x - device.field_mm / 2)) * 1000.0 / fine_um + beyond
    row = ((centre_y + device.field_mm / 2) - place[:, 1]) * 1000.0 / fine_um + beyond
    depth_um = 1000.0 * nodes["depth"].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    return {
        "start": np.column_stack([column[a], row[a]]),
        "end": np.column_stack([column[b], row[b]]),
        "depth_um": np.column_stack([depth_um[a], depth_um[b]]),
        "radius_um": 1000.0 * segments["radius"].to_numpy() - device.scatter_inset_um,
        "shape": (side, side),
        "fine_um": fine_um,
    }


def of_the_field(on_fine_grid: np.ndarray, device: Preset) -> np.ndarray:
    """A map on the fine grid of a preset as a picture of its field: for every A-scan the
    mean of its block of fine pixels."""
    beyond = FINE_PER_A_SCAN * A_SCANS_BEYOND
    field = on_fine_grid[beyond:-beyond, beyond:-beyond].astype(float)
    blocks = field.reshape(device.b_scans, FINE_PER_A_SCAN, device.a_scans, FINE_PER_A_SCAN)
    return blocks.mean(axis=(1, 3))


def tilted_layer_grid(meta: dict[str, Any], towards: str = "x") -> dict[str, np.ndarray]:
    """A layer grid over field and margin of a network, as the layer file of the exchange
    format holds it: depths in mm on a grid of 20 um, one value for every y, then for
    every x. The layers have the thicknesses of the flat retina and sink towards positive
    x, or towards positive y, under an inner surface that stays where it is."""
    half = meta["field"]["side"] / 2 + meta["field"]["margin"]
    steps = math.ceil(round(2 * half / interchange.GRID_STEP, 6))
    grid: dict[str, np.ndarray] = {}
    for axis, centre in zip("xy", meta["field"]["centre"]):
        grid[axis] = centre - half + interchange.GRID_STEP * np.arange(steps + 1)
    of_every_point = np.meshgrid(grid["x"], grid["y"])["xy".index(towards)]
    for surface, array in zip(SURFACES, interchange.SURFACES):
        tilt = 0.0 if surface == "ILM" else TILT_UM_PER_MM
        depth_um = FLAT_UM[surface] + tilt * of_every_point
        grid[array] = (depth_um / 1000.0).astype(np.float32)
    return grid


# ----------------------------------------------------------------------------
# the package and its modules
# ----------------------------------------------------------------------------
def test_the_package_says_what_each_of_its_modules_holds() -> None:
    directory = Path(octa.__file__).parent
    modules = sorted(path.stem for path in directory.glob("*.py") if path.stem != "__init__")
    named = re.findall(r":mod:`~vivarium_eye_vessels\.octa\.(\w+)`", octa.__doc__ or "")

    assert sorted(set(named)) == modules, (
        "The text of octa/__init__.py has a paragraph for every module of the package: it "
        f"names {sorted(set(named))}, and the package has {modules}."
    )
    assert set(OF_A_PICTURE) <= set(modules)
    # and the validation package names the modules that measure the pictures
    measuring = sorted(path.stem for path in Path(vnv.__file__).parent.glob("octa_*.py"))
    assert "octa_measures" in measuring
    for module in measuring:
        assert f":mod:`~vivarium_eye_vessels.vnv.{module}`" in (vnv.__doc__ or ""), module


def defined_at_the_top(source: Path) -> list[str]:
    """The names that a module defines at its top, in the order in which it defines
    them: its functions, classes and constants, without what it imports."""
    names = []
    for node in ast.parse(source.read_text(encoding="utf-8")).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(node.name)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.append(node.target.id)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                parts = target.elts if isinstance(target, ast.Tuple) else [target]
                names += [part.id for part in parts if isinstance(part, ast.Name)]
    return names


def defined_without_an_underscore(source: Path) -> list[str]:
    """The names that a module defines at its top and does not mark as its own."""
    return [name for name in defined_at_the_top(source) if not name.startswith("_")]


def test_the_names_that_a_module_gives_to_others_are_those_of_a_list() -> None:
    """Whatever a module defines without an underscore, another module, a test or a user
    may build on. The list says which names those are: the records and functions of the
    interface, the steps of the chain, each of which another can take the place of,
    and the constants that are definitions. Where a name stands is part of it: the
    settings of a scan, the streams of random numbers and the check of a seed are the
    randomiser's, which must not load the scene, and the acquisition takes them from
    there."""
    directory = Path(octa.__file__).parent
    assert sorted(PUBLIC) == sorted(
        (*OF_A_PICTURE, *OF_THE_LABELS, *OF_A_VOLUME, *OF_A_DATA_SET)
    )
    for module in PUBLIC:
        found = defined_without_an_underscore(directory / f"{module}.py")
        assert found == list(PUBLIC[module]), (
            f"octa/{module}.py defines {sorted(set(found) - set(PUBLIC[module]))} more "
            f"and {sorted(set(PUBLIC[module]) - set(found))} fewer public names than "
            "the list of this test (or in another order). A name that is the module's "
            "own begins with an underscore; a name for others is added to the list."
        )
    # the acquisition hands on the settings of a scan, and nothing else of the randomiser
    assert chain.Acquisition is Acquisition and chain.QUIET is QUIET
    assert not hasattr(chain, "STREAMS") and "draw" not in vars(chain)
    assert "Acquisition" not in PUBLIC["acquire"] and "STREAMS" in PUBLIC["randomise"]


def own_names_taken(source: Path) -> dict[str, tuple[str, ...]]:
    """The names with an underscore before them that a source takes from modules of the
    package, by the module that defines them: those that it imports by name, and those
    that it reads off a module that it has imported under a name. An import may give
    the package in full or begin with dots, at the place of the source."""
    package = vnv.__name__.split(".")[0]
    root = Path(vnv.__file__).parents[2]
    tree = ast.parse(source.read_text(encoding="utf-8"))
    modules: dict[str, str] = {}
    taken: dict[str, set[str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] == package and alias.asname:
                    modules[alias.asname] = alias.name.split(".")[-1]
        elif isinstance(node, ast.ImportFrom):
            parts = node.module.split(".") if node.module else []
            if node.level:
                home = source.parents[node.level - 1]
            elif parts and parts[0] == package:
                home = root
            else:
                continue
            imported_from = home.joinpath(*parts)
            for alias in node.names:
                if imported_from.is_dir():
                    modules[alias.asname or alias.name] = alias.name
                elif alias.name.startswith("_"):
                    taken.setdefault(imported_from.name, set()).add(alias.name)
    for node in ast.walk(tree):
        read_off_a_module = (
            isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id in modules
        )
        if read_off_a_module and re.fullmatch(r"_(?!_)\w*", node.attr):
            taken.setdefault(modules[node.value.id], set()).add(node.attr)
    return {module: tuple(sorted(names)) for module, names in taken.items()}


def test_a_name_that_is_a_modules_own_is_taken_by_no_other_but_for_those_of_a_list(
    tmp_path: Path,
) -> None:
    """A name with an underscore before it is its module's own: no other module of the
    instrument builds on it. A list gives the few that one other module takes all the
    same, where two modules have to compute with one and the same thing and the
    interface has no name for it: the speckle of a scan and the unit of its picture
    have one quantile function for a look, and one depth beyond which a speckle is not
    correlated; the filters of the acquisition, of the composition and of the labels
    have one width beyond which a filter is refused; the bright lines of the
    acquisition and the static noise of the composition count the tissue of a slab
    alike; a data set leaves out of a scan the settings that the labels cannot follow,
    by the table in which the labels hold them; and the truth in depth counts the lumen
    of a kind or of a bed in a drawing of the rule that makes the lumen alone. A name
    more is a decision, as a public name is, and it is made here."""
    sources = {
        source.stem: source
        for source in (
            *sorted(Path(octa.__file__).parent.glob("*.py")),
            *sorted(Path(vnv.__file__).parent.glob("octa_*.py")),
        )
    }
    assert set(OF_A_PICTURE) < set(sources) and "octa_measures" in sources

    found = {
        (taker, owner): names
        for taker, source in sources.items()
        for owner, names in own_names_taken(source).items()
    }

    assert found == TAKEN_FROM_ANOTHER_MODULE, (
        "A module of the instrument takes names of another module that begin with an "
        f"underscore: {found}; the list of this test has {TAKEN_FROM_ANOTHER_MODULE}. "
        "Such a name is its module's own. One that another module has to take is added "
        "to the list, with the reason, or loses its underscore and joins the public names."
    )
    for (taker, owner), names in TAKEN_FROM_ANOTHER_MODULE.items():
        assert taker != owner and {taker, owner} <= set(sources)
        # each is a name that its module defines, and marks as its own
        assert set(names) <= set(defined_at_the_top(sources[owner])), (owner, names)
        assert all(name.startswith("_") for name in names) and names == tuple(sorted(names))
    # the reading finds a name however it is taken, and leaves alone what is public, what
    # is read off a value and the names that Python itself gives a module
    planted = tmp_path / "planted.py"
    planted.write_text(
        "\n".join(
            [
                "import vivarium_eye_vessels.octa.presets as devices",
                "from vivarium_eye_vessels.octa import raster",
                "from vivarium_eye_vessels.octa import scene as of_scene",
                "from vivarium_eye_vessels.octa.acquire import _FILTER_SIGMAS, beam_um",
                "from vivarium_eye_vessels.octa.scene import Cell",
                "from . import surfaces",
                "from .randomise import _COUNTS, draw",
                "from numpy import _core",
                "def read(cell: Cell) -> None:",
                "    from vivarium_eye_vessels.vnv import octa_measures",
                "    raster._looks, raster.DZ_UM, raster.__name__, cell._fields, Cell._fields",
                "    of_scene._roles_written, devices._weibull_law, devices.PRESETS",
                "    octa_measures._roles_written, beam_um, _FILTER_SIGMAS, _core._x",
                "    surfaces._as_places, surfaces.SURFACES, draw, _COUNTS",
            ]
        ),
        encoding="utf-8",
    )
    assert own_names_taken(planted) == {
        "acquire": ("_FILTER_SIGMAS",),
        "octa_measures": ("_roles_written",),
        "presets": ("_weibull_law",),
        "randomise": ("_COUNTS",),
        "raster": ("_looks",),
        "scene": ("_roles_written",),
        "surfaces": ("_as_places",),
    }


def test_every_function_of_the_instrument_says_what_it_takes_and_what_it_gives() -> None:
    """Type hints on every function and method of the instrument, of its measures, of
    their tests and of what the tests share: one for every argument but ``self`` and
    ``cls``, and one for what comes back. The formatters do not look at hints, so
    without this a function without them would pass every check."""
    sources = instrument_sources()
    assert len(sources) >= 17 and Path(__file__).resolve() in sources
    functions, without = 0, []
    for source in sources:
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            functions += 1
            taken = node.args
            named = [*taken.posonlyargs, *taken.args, *taken.kwonlyargs]
            named += [more for more in (taken.vararg, taken.kwarg) if more is not None]
            bare = [
                argument.arg
                for argument in named
                if argument.annotation is None and argument.arg not in ("self", "cls")
            ]
            if bare or node.returns is None:
                gives = "" if node.returns is not None else ", and what it gives"
                without.append(
                    f"{source.name}:{node.lineno} {node.name}: no hint for {bare}{gives}"
                )
    assert functions > 700
    assert not without, "\n".join(without)


def test_no_test_of_the_instrument_loads_a_test_file() -> None:
    """What several tests share lies in a module that is no test file, and so does what
    a test has a script make in a process of its own. A test file that is loaded by its
    name is loaded a second time, beside the module that pytest collected, and what it
    builds when it is loaded is built twice. So no source of the tests names a test
    file as a module, neither in an import of its own nor in the text of a script."""
    tests = [source for source in instrument_sources() if source.parent.name == "tests"]
    names = {source.stem for source in tests if source.stem.startswith("test_")}
    # beside the test files lie the two modules that they share: the helpers, and the
    # numbers of the presets that carry a notice
    shared = sorted(source.stem for source in tests if source.stem not in names)
    assert len(names) >= 12 and shared == ["octa_helpers", "octa_presets_noncommercial"]
    loaded = re.compile(r"\b(?:import|from)\s+(test_\w+)")
    found = {
        source.name: sorted(names & set(loaded.findall(source.read_text(encoding="utf-8"))))
        for source in tests
    }
    assert not any(found.values()), {name: files for name, files in found.items() if files}
    # the reading finds a test file that is named in an import and in a script
    one, other = sorted(names)[:2]
    planted = f"import {one}\nscript = ['from {other} import network']"
    assert names & set(loaded.findall(planted)) == {one, other}


# ----------------------------------------------------------------------------
# the roles of the exchange format
# ----------------------------------------------------------------------------
def test_the_scene_and_the_measures_find_the_roles_that_they_write_alike() -> None:
    """The scene writes a role into a network that it adapts and the measures into the
    phantoms of the bench: that of a drawn vessel and that of a capillary of a bed.
    Each has the lookup as a function of its own, because the measures load nothing of
    the instrument, and each is given the tables of the format. The two are one text,
    and they find the same roles under the thirteen roles with which the instrument was
    built and under the twelve with which the capillary beds are written."""
    of_scene, of_measures = (
        inspect.getsource(module._roles_written) for module in (scene, om)
    )
    assert of_scene == of_measures
    # three statements under a text that says what is looked up. None names a role or
    # holds the number of one: the only values written out are the 0 of the first role
    # of the node table and the True of the first role that fits
    lookup = ast.parse(of_scene).body[0]
    assert isinstance(lookup, ast.FunctionDef) and len(lookup.body) == 4
    written_out = [node.value for node in ast.walk(lookup) if isinstance(node, ast.Constant)]
    assert [value for value in written_out if isinstance(value, str)] == [
        ast.get_docstring(lookup, clean=False)
    ]
    assert {repr(value) for value in written_out if not isinstance(value, str)} == {
        "0",
        "True",
    }
    for table, written in (("thirteen", (0, 9)), ("twelve", (0, 7))):
        _, kinds, beds = tables_of_roles(table)
        tree_roles = ROLE_TABLES[table]["TREE_ROLES"]
        assert scene._roles_written(tree_roles, kinds, beds) == written, table
        assert om._roles_written(tree_roles, kinds, beds) == written, table
    # and under the tables of the format as they stand, which the helpers of the tests
    # hand to the lookup of the scene
    tables = (interchange.TREE_ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS)
    assert scene._roles_written(*tables) == om._roles_written(*tables) == roles()
    # which are the twelve: the format with which the capillary beds are written is the
    # format of the package, and the thirteen are a table that it no longer has
    in_force = (interchange.ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS)
    assert tables_of_roles("twelve") == in_force != tables_of_roles("thirteen")
    for constant in ("TREE_ROLES", "PATHWAY_ROLES", "RING_ROLE"):
        assert getattr(interchange, constant) == ROLE_TABLES["twelve"][constant], constant
    assert "octa" not in {name.split(".")[-2] for name in imports_of(Path(om.__file__))}


def imports_of(source: Path) -> list[str]:
    """The modules that a source imports, each by its full name with what is taken
    from it: ``from a.b import c`` is ``a.b.c``."""
    found = []
    for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found += [f"{alias.name}." for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            found += [f"{node.module}.{alias.name}" for alias in node.names]
    return found


def test_no_source_of_the_instrument_finds_a_role_by_its_name() -> None:
    """A role of the format may be renamed until a release of the package writes
    networks. A source or a test that looked one up by its name in the list of the
    roles would then fail, or find another role: none does."""
    by_name = re.compile(r"roles[\w'\"\])]*\s*\.\s*index\s*\(", flags=re.IGNORECASE)
    sources = instrument_sources()
    # the sources of the checkout, wherever the package that runs was installed
    assert SOURCE / "octa" / "scene.py" in sources
    assert SOURCE / "vnv" / "octa_measures.py" in sources

    found = {
        source.relative_to(REPOSITORY).as_posix(): by_name.findall(text)
        for source in sources
        if by_name.search(text := source.read_text(encoding="utf-8"))
    }

    assert not found
    # what the pattern sees
    for lookup in (
        "interchange.ROLES" + ".index('stem')",
        "list(meta['roles'])" + ".index(name)",
    ):
        assert by_name.search(lookup), lookup
    assert not by_name.search("fits.index(True)")


# The tests of this file that read sources, and a script that runs tests of a file by
# their names with the package that lies in a given place.
RULES_OF_THE_SOURCES = (
    "test_the_names_that_a_module_gives_to_others_are_those_of_a_list",
    "test_a_name_that_is_a_modules_own_is_taken_by_no_other_but_for_those_of_a_list",
    "test_every_function_of_the_instrument_says_what_it_takes_and_what_it_gives",
    "test_no_test_of_the_instrument_loads_a_test_file",
    "test_no_source_of_the_instrument_finds_a_role_by_its_name",
)
WITH_THE_PACKAGE_OF_A_PLACE = """
import sys
from pathlib import Path

import pytest

import vivarium_eye_vessels

place, file, *names = sys.argv[1:]
loaded_from = Path(vivarium_eye_vessels.__file__).resolve().parent
assert loaded_from == Path(place).resolve(), loaded_from
tests = [f"{file}::{name}" for name in names]
sys.exit(pytest.main(["-q", "-p", "no:cacheprovider", *tests]))
"""


def test_the_rules_of_the_sources_hold_with_a_package_that_lies_outside_the_checkout(
    tmp_path: Path,
) -> None:
    """The tests of a checkout are also run with the package as it is installed, which
    then lies outside the checkout. A test that takes the place of a module that runs
    for a place of the checkout passes from the source and fails there, and so did the
    test of the roles. The tests that read sources are therefore run once more, in a
    process of its own, with a copy of the package that lies elsewhere."""
    elsewhere = tmp_path / "site" / SOURCE.name
    shutil.copytree(SOURCE, elsewhere, ignore=shutil.ignore_patterns("__pycache__"))
    assert REPOSITORY not in elsewhere.parents

    run = subprocess.run(
        [
            sys.executable,
            "-c",
            WITH_THE_PACKAGE_OF_A_PLACE,
            str(elsewhere),
            str(Path(__file__).resolve()),
            *RULES_OF_THE_SOURCES,
        ],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": str(elsewhere.parent)},
    )

    assert run.returncode == 0, run.stdout[-4000:] + run.stderr[-4000:]
    assert f"{len(RULES_OF_THE_SOURCES)} passed" in run.stdout, run.stdout[-2000:]
    # every one of them is a test of this file, so a test that is renamed is not lost
    assert all(callable(globals().get(name)) for name in RULES_OF_THE_SOURCES)


# ----------------------------------------------------------------------------
# the names by which the measures know a device and a slab
# ----------------------------------------------------------------------------
def test_the_measures_know_a_device_by_the_name_of_its_preset() -> None:
    # every preset is a name that the measures know, with an icon or without one
    assert set(om.SLAB_ICONS) < set(PRESETS)
    assert not set(om.SLAB_ICONS) & set(om.WITHOUT_ICON)
    assert [*om.SLAB_ICONS, *om.WITHOUT_ICON] == list(PRESETS)
    for name, (side, (top, bottom), (left, right)) in om.SLAB_ICONS.items():
        device = PRESETS[name]
        # the icon of the slab is that of the exports of an AngioVue, on their own grid
        assert device.name == name and device.device == "optovue_rtvue_xr"
        assert side == device.export_pixels
        assert 0 <= top < bottom <= side and 0 <= left < right <= side
        shape = (device.export_pixels, device.export_pixels)
        assert (~om.valid_mask(device.name, shape)).sum() == (bottom - top) * (right - left)
        # a preset is named, not handed over: as a record it would pass for a device
        # without an icon, and its pictures would keep theirs
        with pytest.raises(ValueError, match="name of a preset as text.*the type Preset"):
            om.valid_mask(device, shape)
    for name, device in PRESETS.items():
        shape = (device.export_pixels, device.export_pixels)
        if name not in om.SLAB_ICONS:
            assert om.valid_mask(name, shape).all()
        # the device of a preset is not its name: two scan patterns share it, whose icons
        # lie at two places, so no icon is known under it. Given in place of the name it
        # is refused, where it would have passed for a device without an icon and left
        # the icon in what is measured; and so is a name that is misspelt
        assert device.device != name and device.device not in om.SLAB_ICONS
        for no_name in (device.device, name.upper(), name.replace("_", "-"), f" {name}"):
            with pytest.raises(ValueError, match="valid_mask does not know a preset"):
                om.valid_mask(no_name, shape)
    # a preset with fields replaced keeps its name; on another grid there is no icon
    larger = preset("angiovue_3mm", export_pixels=608)
    assert larger.name == "angiovue_3mm" and om.valid_mask(larger.name, (608, 608)).all()
    # a preset that is given a name of its own is a device that the measures do not
    # know: whoever measures its pictures says so, with None, and takes them whole
    mine = dataclasses.replace(larger, name="my_device")
    with pytest.raises(ValueError, match="does not know a preset 'my_device'.*give None"):
        om.valid_mask(mine.name, (608, 608))
    assert om.valid_mask(None, (304, 304)).all()


def test_every_preset_has_the_slab_whose_plateau_the_measures_take_for_all() -> None:
    for device in PRESETS.values():
        assert list(device.slabs)[0] == om.SUPERFICIAL
        rule = device.slabs[om.SUPERFICIAL]
        # V is the plateau of the wide vessels of this picture, so its flow has no gain
        assert rule.gain == 1.0 and rule.top == ("ILM", 0.0) and not rule.removal

    # the pictures of a scan go to the measures under the names of the slabs of its preset
    plex = PRESETS["plex_3mm"]
    rows, columns = np.indices((96, 96))
    picture = 40.0 + 30.0 * ((rows // 3 + columns // 5) % 2)
    um = 1000.0 * plex.field_mm / plex.export_pixels
    scan = om.measure_scan({slab: picture + n for n, slab in enumerate(plex.slabs)}, um)

    assert list(scan) == list(plex.slabs) == ["superficial", "deep", "all", "retina"]
    assert {scan[slab]["V"] for slab in scan} == {scan[om.SUPERFICIAL]["V"]}
    assert [scan[slab]["grey_p01"] for slab in scan] == [40.0, 41.0, 42.0, 43.0]
    with pytest.raises(ValueError, match=r"with the slab 'superficial'.*got \['deep'\]"):
        om.measure_scan({"deep": picture}, um)


# ----------------------------------------------------------------------------
# published numbers that two modules hold
# ----------------------------------------------------------------------------
def test_the_flow_response_of_the_bench_is_that_of_the_angiovue_preset() -> None:
    angiovue = PRESETS["angiovue_3mm"]
    decay_per_mm_s = angiovue.flow_alpha_per_ms * angiovue.interscan_ms / angiovue.flow_v_ref
    target = om.BENCH["B8"]

    assert list(target.published) == ["0", "0.1", "0.3", "1"]
    for speed, published in target.published.items():
        response = 1.0 - math.exp(-decay_per_mm_s * float(speed))
        # the target is the rule to two decimals, and the rule passes it with room
        assert published == pytest.approx(response, abs=0.005), speed
        assert target.near(response, speed)
    # the words of the target give the three numbers of the rule
    for number in (angiovue.flow_alpha_per_ms, angiovue.interscan_ms, angiovue.flow_v_ref):
        assert re.search(rf"\b{number:g} (per ms|ms|mm/s)", target.published_in), number

    # A scene weights the pieces of a network by that rule. The bench gives a vessel the
    # speed of its red cells and says so in the description of its networks, where a
    # network of an eye gives the mean over the lumen.
    speeds = [math.nan, *(float(speed) for speed in target.published)]
    nodes, segments, meta, _ = om.parallel_vessels(
        [20.0] * len(speeds), angiovue.field_mm, 10.0, speeds=speeds
    )
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), angiovue)
    pieces = made.pieces
    assert made.cell_free_layer_um == meta["flow"]["cell_free_layer_um"] == 0.0
    assert not [note for note in made.notes if "cell_free_layer_um" in note]
    # the vessel without a speed, over which the bench reads the others, has its full signal
    without_speed = np.isnan(pieces.speed_mm_s)
    assert made.counts["segments_without_speed"] == without_speed.sum() > 100
    assert (pieces.weight[without_speed] == 1.0).all()
    # The description of a phantom says that no flow was solved, because its speeds are
    # given. The scene reads the speed of every piece all the same, and its note counts
    # the pieces that have none.
    assert meta["flow"]["solved"] is False and meta["flow"]["note"] == om.PHANTOM_FLOW_NOTE
    (of_the_flow,) = [note for note in made.notes if "flow['solved'] is False" in note]
    counted = f"{without_speed.sum()} of the {len(pieces)} pieces of the scene have no speed"
    assert counted in of_the_flow and 0 < without_speed.sum() < len(pieces)
    assert "a piece without a speed is rendered with its full signal" in of_the_flow
    for speed, published in target.published.items():
        of_the_vessel = pieces.weight[pieces.speed_mm_s == float(speed)]
        response = 1.0 - math.exp(-decay_per_mm_s * float(speed))
        assert len(of_the_vessel) > 100 and len(set(of_the_vessel.tolist())) == 1, speed
        assert float(of_the_vessel[0]) == pytest.approx(response, rel=1e-12, abs=0.0), speed
        assert target.near(float(of_the_vessel[0]), speed)
    # in a capillary of an eye the same mean speed moves the red cells faster
    in_an_eye = scene.flow_weight(0.1, 0.003, angiovue)
    assert float(in_an_eye) > float(scene.flow_weight(0.1, 0.003, angiovue, 0.0)) + 0.2


def test_the_sigma_of_a_beam_is_one_number_in_the_scene_and_in_the_acquisition() -> None:
    """The border of a scene is eight A-scans and three sigmas of the beam of its preset,
    and the acquisition lays a beam of that sigma over the fine grid. Each of the two
    modules holds the width of a Gaussian at half maximum over its sigma, 2.3548, and
    the two are one number: a beam whose sigma the scene took for another would reach
    further into the network, or less far, than the border says."""
    for device in PRESETS.values():
        fine_um = pitch_um(device) / FINE_PER_A_SCAN
        of_scene = (scene.border_um(device) - A_SCANS_BEYOND * pitch_um(device)) / 3.0
        across, along = beam_sigmas_px(device, device.beam_fwhm_um)
        assert across * fine_um == pytest.approx(of_scene, rel=1e-12)
        assert of_scene == pytest.approx(device.beam_fwhm_um / FWHM_PER_SIGMA, rel=1e-12)
        assert along > across
    # and so is the sigma of a speckle that is correlated in depth, by its reach in
    # cells: four sigmas of 18 um at half maximum are six cells of 5 um
    seed, shape = 3, (2, 3)
    correlated = speckle_normals(seed, "speckle", 0, 40, shape, 0.0, 18.0)
    sigma_cells = 18.0 / FWHM_PER_SIGMA / raster.DZ_UM
    away = np.arange(-6, 7)
    weights = np.exp(-0.5 * (away / sigma_cells) ** 2)
    weights /= math.sqrt(float((weights**2).sum()))
    by_hand = sum(
        weight * speckle_normals(seed, "speckle", 0, 40 + int(k), shape, 0.0)
        for k, weight in zip(away, weights)
    )
    assert int(4.0 * sigma_cells + 0.5) == 6
    assert correlated == pytest.approx(by_hand, rel=1e-12, abs=1e-14)


def test_the_overlap_constant_at_the_sampling_steps_of_the_bench() -> None:
    steps = om.SU_STEPS_UM

    # Su 2016, Table 2: 0.32, 0.47 and 0.63 at the three steps at which the bench reads
    assert [overlap_b(step) for step in steps] == pytest.approx([0.32, 0.47, 0.63], abs=0.01)
    assert overlap_b(steps[0]) == PRESETS["angiovue_3mm"].overlap_b
    assert overlap_b(steps[-1]) == max(overlap_b(step) for step in (*steps, 100.0))
    # a field of the bench is asked of a preset: so many A-scans a side, one volume
    for step in steps:
        field_mm = om.SU_SCANS * step / 1000.0
        chip = preset(
            "angiovue_3mm",
            field_mm=field_mm,
            a_scans=om.SU_SCANS,
            b_scans=om.SU_SCANS,
            export_pixels=om.SU_SCANS,
            volumes=1,
            overlap_b=overlap_b(step),
        )
        assert pitch_um(chip) == pytest.approx(step)
        _, _, meta, _ = om.parallel_vessels([om.SU_WIDTHS_UM[-1]], field_mm, 4.0)
        assert meta["field"]["side"] == field_mm
        assert border_um(chip) < 1000.0 * meta["field"]["margin"]


# ----------------------------------------------------------------------------
# the networks of the bench against what a preset reads of a network
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", list(PRESETS))
def test_a_network_of_the_bench_holds_what_a_preset_reads(name: str) -> None:
    device = PRESETS[name]
    lumens = [*om.MO_LUMENS_UM, om.PLATEAU_LUMEN_UM]
    nodes, segments, meta, _ = om.parallel_vessels(lumens, device.field_mm, 10.0)

    # the network reaches further beyond the field than the instrument reads
    assert meta["field"]["side"] == device.field_mm
    assert (
        border_um(device) < 1000.0 * meta["field"]["margin"] == 1000.0 * om.PHANTOM_MARGIN_MM
    )
    # its pieces are short enough to lie in one or two depth cells
    place = nodes[["x", "y", "depth"]].to_numpy()
    length_um = 1000.0 * np.linalg.norm(place[segments["a"]] - place[segments["b"]], axis=1)
    assert length_um.max() <= 1000.0 * om.PHANTOM_PIECE_MM + 1e-9 < LONGEST_PIECE_UM
    # every lumen is wide enough to be drawn, also as a column of red cells 0.9 um in
    red_cells_um = 1000.0 * segments["radius"].min() - max(device.scatter_inset_um, 0.9)
    assert red_cells_um > raster.THINNEST_UM
    # the vessel that gives the plateau of a field has the looks that an A-scan sees
    looks_under_the_axis = 1.0 + om.PLATEAU_LUMEN_UM / raster.DZ_UM
    assert looks_under_the_axis >= device.looks_max

    # of a field without vessels no instrument reads the one piece that a network has
    empty_nodes, empty_segments, empty_meta = om.empty_field(device.field_mm)
    outside_um = 1000.0 * (np.abs(empty_nodes[["x", "y"]].to_numpy()) - device.field_mm / 2)
    reach_um = border_um(device) + 1000.0 * empty_segments["radius"].max()
    assert outside_um.min() > reach_um
    drawn = raster.occupancy(
        **on_the_fine_grid(empty_nodes, empty_segments, empty_meta, device), k_top=0, cells=40
    )
    assert drawn.counts["off_grid"] == 1 and not drawn.cover.any()


@pytest.mark.parametrize("name", list(PRESETS))
def test_a_vessel_of_the_bench_is_drawn_where_the_bench_reads_it(name: str) -> None:
    device = PRESETS[name]
    # a capillary, and three vessels that are wide against the pixels of every preset
    lumens = [6.5, 45.0, om.PLATEAU_LUMEN_UM, 75.0]
    nodes, segments, meta, places = om.parallel_vessels(lumens, device.field_mm, 10.0)
    interchange.validate(nodes, segments, meta)
    pieces = on_the_fine_grid(nodes, segments, meta, device)
    depth_um = 1000.0 * float(nodes["depth"].iloc[0])
    k_top = math.floor((depth_um - max(lumens) / 2) / raster.DZ_UM) - 2
    k_bottom = math.floor((depth_um + max(lumens) / 2) / raster.DZ_UM) + 3

    cells = raster.occupancy(**pieces, k_top=k_top, cells=k_bottom - k_top)

    counts = cells.counts
    assert counts["pieces"] == len(segments) == counts["drawn"] + counts["off_grid"]
    assert counts["too_thin"] == counts["beyond_depth_axis"] == 0 and counts["drawn"] > 1000
    assert cells.moving is cells.cover  # no vessel of the network has a speed

    # every cell that holds lumen lies in the superficial slab of the preset. The slab of the
    # two presets that were made for the vessels with side trees ends less deep, by a number of
    # a search: it has every cell down to the axes of the vessels, where a vessel covers as
    # much as anywhere
    matched = name in FOR_SIDE_TREES
    top, bottom = slab_bounds(flat(FLAT_UM), device.slabs[om.SUPERFICIAL], 0.0, 0.0)
    cell_centre_um = raster.DZ_UM * (k_top + np.arange(k_bottom - k_top) + 0.5)
    with_lumen = cells.cover.any(axis=(1, 2))
    if matched:
        with_lumen &= cell_centre_um < depth_um + raster.DZ_UM / 2
    in_the_slab = (cell_centre_um >= top) & (cell_centre_um < bottom)
    assert with_lumen.any() and not (with_lumen & ~in_the_slab).any()
    assert np.array_equal(cells.cover[with_lumen].max(axis=0), cells.cover.max(axis=0))

    # the picture of the lumen, read as the bench reads a picture of the field
    picture = of_the_field(cells.cover.max(axis=0), device) / raster.COVER_FULL
    um = pitch_um(device)
    assert picture.shape == (device.export_pixels, device.export_pixels)
    for place, lumen in zip(places, lumens, strict=True):
        profiles, across, spacing = om.profiles_across(
            picture, device.field_mm, *place, 0.5 * lumen + 70.0, 0.5 * device.field_mm
        )
        profile = profiles.mean(axis=0)
        assert spacing == pytest.approx(um)
        # the vessel lies under the line that the bench reads along, to a hundredth of a
        # pixel: half a fine pixel is an eighth
        middle = float((profile * across).sum() / profile.sum())
        assert abs(middle) < 0.01 * um, (lumen, middle)
        # and all of its lumen is there: the area of the profile is the lumen
        assert profile.sum() * (across[1] - across[0]) == pytest.approx(lumen, rel=0.005)
        if lumen >= 3.0 * um:
            read = om.read_profile(profile, across, lumen, um)
            assert read["peak"] == pytest.approx(1.0, abs=0.005)
            assert read["fwhm_um"] == pytest.approx(lumen, abs=0.02 * um)

    # by kind and by bed, straight from the columns of the network
    arguments = [pieces[key] for key in ("start", "end", "radius_um", "shape", "fine_um")]
    by_kind = raster.coverage(*arguments, group=segments["kind"] - 1, groups=3)
    by_bed = raster.coverage(*arguments, group=segments["bed"], groups=5)
    assert [bool(cover.any()) for cover in by_kind] == [True, False, True]
    assert [bool(cover.any()) for cover in by_bed] == [False, True, False, False, False]
    assert np.array_equal(by_bed[interchange.SUPERFICIAL], cells.cover.max(axis=0))
    capillary = of_the_field(by_kind[interchange.CAPILLARY - 1], device) / raster.COVER_FULL
    assert capillary.mean() == pytest.approx(
        6.5 / math.cos(math.radians(10.0)) / (1000.0 * device.field_mm), rel=0.02
    )

    # under its axis the vessel of the plateau has the looks of its height, which are at
    # least those that an A-scan sees by the number of a device
    axis = raster.lines(pieces["start"], pieces["end"], pieces["shape"])
    of_the_plateau = np.isclose(2000.0 * segments["radius"].to_numpy(), om.PLATEAU_LUMEN_UM)
    on_the_axis = raster.values_of(axis, of_the_plateau) & (cells.cover.max(axis=0) > 0)
    looks = cells.looks.sum(axis=0, dtype=float)[on_the_axis] / raster.LOOKS_ONE
    of_one_tube = 1.0 + om.PLATEAU_LUMEN_UM / raster.DZ_UM
    assert on_the_axis.sum() > 200
    assert of_one_tube - 0.2 < looks.min() and looks.mean() < of_one_tube + 1.0
    assert matched or looks.min() >= device.looks_max


# ----------------------------------------------------------------------------
# the layer file of a network and the surfaces
# ----------------------------------------------------------------------------
def test_the_layer_file_of_a_saved_network_gives_its_surfaces(tmp_path: Path) -> None:
    nodes, segments, meta, _ = om.parallel_vessels([20.0, 64.0], 1.0, 10.0)
    layer_grid = tilted_layer_grid(meta)

    interchange.save(tmp_path / "phantom", nodes, segments, meta, layer_grid)
    read_nodes, read_segments, read_meta, read_grid = interchange.load(tmp_path / "phantom")

    assert list(read_grid) == list(interchange.GRID_ARRAYS)
    assert read_meta == meta and len(read_segments) == len(segments)
    of_the_file = from_layer_grid(read_grid)
    # the surfaces of the file are those of the arrays that were saved, at every place
    assert of_the_file.describe() == from_layer_grid(layer_grid).describe()
    assert of_the_file.describe()["surfaces"] == list(SURFACES)
    # everywhere in field and margin, which is as far as a network reaches: the depth of
    # the file in um, sinking along x and not along y
    half = meta["field"]["side"] / 2 + meta["field"]["margin"]
    x, y = np.random.default_rng(4).uniform(-half, half, (2, 300))
    for surface in interchange.SURFACES:
        name = surface.removeprefix("z_").upper()
        sunk_um = 0.0 if name == "ILM" else TILT_UM_PER_MM * x
        # a layer file holds its depths as 32-bit numbers of mm
        assert of_the_file.boundary(name, x, y) == pytest.approx(
            FLAT_UM[name] + sunk_um, abs=1e-4
        ), name
    # the file has every surface that a slab or a noise zone of a preset is cut at, and
    # it reaches further beyond the field than a preset reads
    for device in PRESETS.values():
        assert border_um(device) < 1000.0 * meta["field"]["margin"]
        for rule in (*device.slabs.values(), *device.noise):
            top, bottom = slab_bounds(of_the_file, rule, x, y)
            assert top.shape == bottom.shape == (300,) and (bottom >= top).all()
    top, bottom = slab_bounds(of_the_file, PRESETS["angiovue_3mm"].slabs["superficial"], x, y)
    assert np.array_equal(top, np.zeros(300))
    assert bottom == pytest.approx(FLAT_UM["IPL_INL"] - 9.0 + TILT_UM_PER_MM * x, abs=1e-4)
    with pytest.raises(ValueError, match="lie outside it"):
        of_the_file.boundary("IPL_INL", half + interchange.GRID_STEP, 0.0)
    # the depths of the pieces are counted from the surface that the layers are counted
    # from: the axes of the vessels lie between the inner surface and the first cut
    place = read_nodes[["x", "y"]].to_numpy()
    in_the_square = (np.abs(place) <= half).all(axis=1)
    depth_um = 1000.0 * read_nodes["depth"].to_numpy()[in_the_square]
    assert (depth_um > of_the_file.boundary("ILM", *place[in_the_square].T)).all()
    assert (depth_um < of_the_file.boundary("IPL_INL", *place[in_the_square].T) - 9.0).all()
    # A piece is in a network when its middle lies in field and margin, so one of its
    # ends may lie a few um beyond them, and there the layer file has no surface.
    beyond = np.abs(place[~in_the_square]).max(axis=1) - half
    assert 0 < len(beyond) < 10 and beyond.max() < om.PHANTOM_PIECE_MM / 2
    with pytest.raises(ValueError, match="lie outside it"):
        of_the_file.boundary("ILM", *place[~in_the_square].T)


# ----------------------------------------------------------------------------
# lines and strokes of the raster, measured as a label is measured
# ----------------------------------------------------------------------------
def straight_chain(degrees: float, place: float) -> tuple[np.ndarray, np.ndarray, float]:
    """A straight vessel of 160 pixels in pieces of 1.1 pixels through the middle of the
    grid of the labels, turned by ``degrees`` from the rows towards growing rows and
    moved across itself by ``place`` pixels: the two ends of its pieces as (column,
    row), and its length in pixels. Both its ends are free."""
    angle = math.radians(degrees)
    along = np.array([math.cos(angle), math.sin(angle)])
    middle = LABEL_SIDE / 2 + place * np.array([math.sin(angle), -math.cos(angle)])
    reach = np.arange(-80.0, 80.0 + 1e-9, 1.1)
    points = middle + reach[:, None] * along
    return points[:-1], points[1:], float(reach[-1] - reach[0])


def count_of_a_digital_line(degrees: float) -> float:
    """What the measures count for a line one pixel wide, over the length of the straight
    line that it follows: a step along a row or a column counts 1 and a diagonal step
    sqrt 2, which is 8.2 % too much for a line 22.5 degrees from a row or a column."""
    angle = math.radians(degrees)
    less, more = sorted((abs(math.cos(angle)), abs(math.sin(angle))))
    return more + (math.sqrt(2.0) - 1.0) * less


@pytest.mark.parametrize("method", ["zhang", "lee"])
def test_a_thinned_line_of_the_raster_is_as_long_as_the_measures_count_it(
    method: str,
) -> None:
    """A centre line is the line of the raster, thinned to one pixel by scikit-image, and
    its length is what the measures count for a line label.

    The two methods of ``skeletonize`` differ where a line has a free end and runs along
    the diagonal on which rows and columns grow together. Its line of the raster is two
    pixels thick there, and the default method ("zhang") takes such a line away from its
    free end. Of a straight line of 160 pixels at exactly 45 degrees it leaves half or a
    single pixel at 11 of 16 places within a pixel; half a degree beside the diagonal it
    takes up to 31 pixels of the line, one degree beside it 17, three degrees beside it
    12 and five degrees beside it 7 (measured with scikit-image 0.26.0). A diagonal
    stretch between two other stretches stays whole. "lee" keeps every line. So the
    default method is held here from 10 degrees beside that diagonal on, and "lee" in
    every direction.
    """
    shape = (LABEL_SIDE, LABEL_SIDE)
    directions = (0.0, 10.0, 22.5, 30.0, 35.0, 44.0, 45.0, 46.0, 55.0, 63.4, 90.0)
    directions += (112.5, 134.0, 135.0, 136.0, 170.0)
    if method == "zhang":
        directions = tuple(d for d in directions if abs(d - 45.0) >= 10.0)

    for degrees in directions:
        over_true = []
        for place in LABEL_PLACES:
            start, end, true_px = straight_chain(degrees, place)
            marked = raster.lines(start, end, shape) >= 0
            thinned = skeletonize(marked, method=method).astype(bool)

            # one pixel wide, in one part, and inside the line that was drawn
            blocks = thinned[1:, 1:] & thinned[:-1, :-1] & thinned[1:, :-1] & thinned[:-1, 1:]
            assert not blocks.any(), (degrees, place)
            assert ndimage.label(thinned, structure=np.ones((3, 3)))[1] == 1, (degrees, place)
            assert not (thinned & ~marked).any()
            length_px = om.line_length_px(thinned)
            assert 0.97 < length_px / true_px < 1.09, (degrees, place)
            over_true.append(length_px / true_px)
            # and a label of such lines is measured by that length
            read = om.label_measures(thinned, LABEL_UM, lines=True)
            side_mm = LABEL_SIDE * LABEL_UM / 1000.0
            assert read["length_mm_per_mm2"] == pytest.approx(
                length_px * LABEL_UM / 1000.0 / side_mm**2
            )
            assert read["width_px"] == pytest.approx(thinned.sum() / length_px)
            assert 0.7 < read["width_px"] < 1.01
        # over the places, longer than the vessel by what the steps of a line of pixels add
        assert np.mean(over_true) == pytest.approx(count_of_a_digital_line(degrees), abs=0.02)


def test_a_stroke_of_the_raster_is_read_narrower_by_the_count_of_its_skeleton() -> None:
    """The width of a label is its area over the length of its skeleton. A stroke of the
    raster has the area of its width times its length, with a round end at either side,
    and its skeleton is counted as a line of pixels is: so a stroke that was drawn w
    pixels wide is read up to 8 % narrower, by its direction. (Along the diagonal on
    which rows and columns grow together the measure, which thins by the default method,
    can lose the skeleton of a stroke from its free ends, as that of a line is lost: a
    stroke of 3 pixels is then read up to twice as wide, or has no length at all. No
    stroke is drawn along that diagonal here.)"""
    shape = (LABEL_SIDE, LABEL_SIDE)
    for width_px in (2.3, 3.0, 5.0):
        for degrees in (20.0, 70.0, 100.0, 160.0):
            for place in LABEL_PLACES:
                start, end, true_px = straight_chain(degrees, place)
                covered = raster.strokes(start, end, width_px, shape) >= 0

                with_round_ends = width_px * true_px + math.pi * width_px**2 / 4.0
                assert covered.sum() == pytest.approx(with_round_ends, rel=0.02)
                read = om.label_measures(covered, LABEL_UM)
                expected = with_round_ends / true_px / count_of_a_digital_line(degrees)
                assert read["width_px"] == pytest.approx(expected, rel=0.03), (degrees, place)
                assert 0.9 * width_px < read["width_px"] < width_px


# ----------------------------------------------------------------------------
# the scene of a network of the bench
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", list(PRESETS))
def test_the_scene_of_a_bench_network_lies_on_the_grid_of_these_tests(name: str) -> None:
    device = PRESETS[name]
    lumens = [6.5, 45.0, om.PLATEAU_LUMEN_UM, 75.0]
    nodes, segments, meta, _ = om.parallel_vessels(lumens, device.field_mm, 10.0)
    interchange.validate(nodes, segments, meta)

    # a network of the exchange format is one that the instrument reads
    scene.check_network(nodes, segments, meta)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)

    # the border and the flat retina of these tests are those of the scene
    assert scene.border_um(device) == pytest.approx(border_um(device), rel=1e-12)
    assert dict(scene.FLAT_DEPTHS_UM) == FLAT_UM
    assert (scene.FINE_PER_A_SCAN, scene.A_SCANS_BEYOND) == (FINE_PER_A_SCAN, A_SCANS_BEYOND)
    # the grid, and on it the pieces of the scene, to the last digit
    laid_out = on_the_fine_grid(nodes, segments, meta, device)
    grid, pieces = made.grid, made.pieces
    assert grid.shape == laid_out["shape"] and grid.fine_um == laid_out["fine_um"]
    assert grid.pitch_um == pitch_um(device)
    for of_scene, of_tests in (
        (pieces.start, laid_out["start"]),
        (pieces.end, laid_out["end"]),
        (pieces.depth_um, laid_out["depth_um"]),
        (pieces.drawn_um, laid_out["radius_um"]),
    ):
        assert np.array_equal(of_scene, of_tests[pieces.row])
    assert np.array_equal(pieces.kind, segments["kind"].to_numpy()[pieces.row])
    # a piece of 10 um is short enough for the instrument, and none is too thin
    assert made.counts["segments_too_thin"] == made.counts["segments_outside_depth_axis"] == 0
    # the cells: those that the raster draws on the grid of these tests, with every
    # piece of the network; a scene keeps the pieces that can reach its grid
    lumen_cells = grid.k_top + np.flatnonzero(made.occupied)
    first, last = int(lumen_cells[0]) - 1, int(lumen_cells[-1]) + 1
    drawn = raster.occupancy(**laid_out, k_top=first, cells=last - first + 1)
    assert drawn.counts["drawn"] <= len(pieces) < len(segments)
    assert drawn.counts["beyond_depth_axis"] == 0
    for number, k in enumerate(range(first, last + 1)):
        cell = made.cell(k)
        assert np.array_equal(cell.cover, drawn.cover[number]), k
        assert np.array_equal(cell.looks, drawn.looks[number]), k
        assert cell.moving is cell.cover
    assert not made.cell(first).cover.any() and not made.cell(last).cover.any()
    # no vessel of the bench has a speed: every piece has its full signal, and the
    # description of the bench says that a speed would be that of the red cells
    assert made.counts["segments_without_speed"] == len(pieces)
    assert (pieces.weight == 1.0).all() and made.cell_free_layer_um == 0.0
    assert not [note for note in made.notes if "cell_free_layer_um" in note]
    # the vessels lie in the superficial slab, as a share of every pixel: the reading
    # of these tests is that of the grid of the scene
    lumen = made.slabs[om.SUPERFICIAL].lumen
    assert np.array_equal(lumen, drawn.cover.max(axis=0)[32:-32, 32:-32])
    assert np.array_equal(grid.blocks(lumen), of_the_field(drawn.cover.max(axis=0), device))
    # the deep slab has none of them, in any preset
    centres_um = raster.DZ_UM * (np.arange(first, last + 1) + 0.5)
    deep = made.slabs["deep"]
    reach = drawn.cover[centres_um >= deep.top_um.min()]
    assert np.array_equal(deep.lumen, reach.max(axis=0, initial=0)[32:-32, 32:-32])
    assert not deep.lumen.any()
    covered = sum(lumens) / math.cos(math.radians(10.0)) / (1000.0 * device.field_mm)
    assert made.counts["lumen_fraction"][om.SUPERFICIAL] == pytest.approx(covered, rel=0.01)


def test_a_field_of_the_bench_without_vessels_gives_a_scene_without_lumen() -> None:
    device = PRESETS["triton_6mm"]
    nodes, segments, meta = om.empty_field(device.field_mm)

    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)

    # the one piece that a network has lies beyond what the widest border reads
    assert len(segments) == 1 and made.counts["segments_in_field"] == 0
    assert not made.occupied.any() and made.grid.cells == 43
    assert all(not slab.lumen.any() for slab in made.slabs.values())
    # a phantom says that no flow was solved for it, and the scene says that first; the
    # other notes are of the slabs, each nearly empty
    of_the_flow, *of_the_slabs = made.notes
    assert "flow['solved'] is False" in of_the_flow
    assert [note.split("'")[1] for note in of_the_slabs] == list(device.slabs)
    # and the noise zones of the preset have their thickness everywhere
    inner, outer = made.zones
    assert inner.thickness_um == pytest.approx(FLAT_UM["IPL_INL"] - 9.0)
    assert outer.thickness_um == pytest.approx(FLAT_UM["OPL_ONL"] - FLAT_UM["IPL_INL"] + 18.0)


def test_a_field_of_the_chip_of_the_bench_gives_a_scene() -> None:
    """A channel of the bench is read at three sampling steps, each a preset of its own
    with as many A-scans a side."""
    for step in om.SU_STEPS_UM:
        field_mm = om.SU_SCANS * step / 1000.0
        chip = preset(
            "angiovue_3mm",
            field_mm=field_mm,
            a_scans=om.SU_SCANS,
            b_scans=om.SU_SCANS,
            export_pixels=om.SU_SCANS,
            volumes=1,
            overlap_b=overlap_b(step),
        )
        nodes, segments, meta, _ = om.parallel_vessels([om.SU_WIDTHS_UM[-1]], field_mm, 4.0)

        made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), chip)

        assert made.grid.pitch_um == pytest.approx(step) and made.grid.a_scans == om.SU_SCANS
        assert made.grid.shape == (4 * (om.SU_SCANS + 16),) * 2
        assert scene.border_um(chip) == pytest.approx(8 * step + 3 * 8.6 / FWHM_PER_SIGMA)
        channel = om.SU_WIDTHS_UM[-1] / math.cos(math.radians(4.0)) / (1000.0 * field_mm)
        assert made.counts["lumen_fraction"][om.SUPERFICIAL] == pytest.approx(
            channel, rel=0.01
        )


# ----------------------------------------------------------------------------
# a scan of a scene: what the settings of a scan and a scene hand the acquisition
# ----------------------------------------------------------------------------
def small_pattern(name: str) -> Preset:
    """A preset with a pattern of 100 A-scans a side over 1 mm."""
    return preset(name, field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100)


def test_a_scan_without_defocus_has_the_beam_that_a_scene_always_keeps() -> None:
    """A scene keeps what was computed under a beam for two widths of the beam: that of
    its preset, and one other. The beam of a scan is that of the preset with the defocus
    of the scan. Without defocus it has to be the width of the preset to the last digit,
    or what a scene keeps for the sharp scans would never be found again."""
    for device in PRESETS.values():
        for scan in (Acquisition(), QUIET, *(draw(device, seed, 0.0) for seed in range(3))):
            assert beam_um(device, scan) == device.beam_fwhm_um
            assert (
                float(np.hypot(device.beam_fwhm_um, scan.defocus_um)) == device.beam_fwhm_um
            )
        # and with a defocus the two widths in quadrature
        blurred = dataclasses.replace(QUIET, defocus_um=6.0)
        assert beam_um(device, blurred) == math.hypot(device.beam_fwhm_um, 6.0)

    device = PRESETS["triton_6mm"]
    made = scene.build_scene(*om.empty_field(device.field_mm), flat(FLAT_UM), device)
    assert made.cached_beams == ()
    # the nominal scan, then the scans of a clinic on a wide field: about a quarter of
    # them are out of focus, each by a width of its own
    scans = [Acquisition(), *(draw(made.preset, seed, 1.0, "clinic") for seed in range(60))]
    defocused = [scan for scan in scans if scan.defocus_um > 0]
    assert 5 <= len(defocused) <= 25
    assert len({scan.defocus_um for scan in defocused}) == len(defocused)
    computed: list[float] = []

    def cells_under(width_um: float) -> np.ndarray:
        computed.append(width_um)
        return np.full(3, width_um)

    for scan in scans:
        width_um = beam_um(device, scan)
        kept = made.cached(width_um, "cells", lambda width_um=width_um: cells_under(width_um))
        assert kept[0] == width_um and not kept.flags.writeable
        # two widths at most, and that of the preset stays
        assert made.cached_beams[0] == device.beam_fwhm_um
        assert len(made.cached_beams) <= scene.BEAMS_KEPT == 2
    # what lies under the beam of the preset was computed once for all the sharp scans,
    # and once more for every scan that is out of focus
    assert computed.count(device.beam_fwhm_um) == 1
    assert len(computed) == 1 + len(defocused)
    assert made.cached_beams == (device.beam_fwhm_um, beam_um(device, defocused[-1]))
    # a beam that is out of focus is never taken for the beam of the preset
    assert all(beam_um(device, scan) > device.beam_fwhm_um + 0.5 for scan in defocused)


def test_the_beam_of_a_scan_ends_inside_the_fine_grid_of_a_scene() -> None:
    """A scene draws the vessels on a grid that reaches eight A-scans beyond the field,
    and the acquisition lays the beam of a scan over that grid with a filter that ends
    four sigmas from its centre and finds nothing beyond the grid. Two of the eight
    A-scans are for the beam: the beam of a device, 8.6 um, ends inside them on each of
    the six patterns, with its travel. (The preset that was matched to published
    pictures has a beam of its own.) A scan that is out of focus has a wider beam, which
    needs more room than that. The widest that the randomiser draws still ends inside
    the grid on every preset: an A-scan at the edge of a field reads all the lumen under
    its beam, and a vessel that runs through the field is as bright in the first and in
    the last column of a picture as in the middle."""
    strongest_um = max(PARAMS["defocus_range_um"][1], PARAMS["defocus_strong_range_um"][1])
    beyond = scene.FINE_PER_A_SCAN * scene.A_SCANS_BEYOND
    ends = {}
    for name, device in PRESETS.items():
        sharp, blurred = (
            int(4.0 * max(beam_sigmas_px(device, beam_um(device, scan))) + 0.5)
            for scan in (QUIET, dataclasses.replace(QUIET, defocus_um=strongest_um))
        )
        assert sharp < blurred <= beyond, name
        if name not in FOR_SIDE_TREES:
            assert sharp <= 2 * scene.FINE_PER_A_SCAN < blurred, name
            ends[name] = blurred

    # A vessel of a phantom along x, through field and margin, on the preset on whose
    # fine pixels the beam of a device is the widest. Volume 0 scans fast along x, so that
    # is the direction in which the beam is the wider one.
    device = PRESETS[max(ends, key=lambda name: ends[name])]
    nodes, segments, meta, _ = om.parallel_vessels([45.0], device.field_mm, 90.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    middle = device.a_scans // 2
    for defocus_um in (0.0, strongest_um):
        width_um = beam_um(device, dataclasses.replace(QUIET, defocus_um=defocus_um))
        under_beam = cells_at_a_scans(made, width_um, 0).lumen.max(axis=0)[middle]
        assert under_beam.min() > 0.95 and np.ptp(under_beam) < 1e-6, defocus_um
    # beyond the grid a beam finds nothing: one that is far wider than any that is drawn
    # reads less at the two edges of the field than in its middle
    too_wide = cells_at_a_scans(made, 150.0, 0).lumen.max(axis=0)[middle]
    assert max(too_wide[0], too_wide[-1]) < 0.95 * too_wide[middle]


# ----------------------------------------------------------------------------
# the motion of a scan: what a preset, the randomiser and the beam hand its plan
# ----------------------------------------------------------------------------
def test_every_number_of_the_motion_of_a_preset_acts_on_what_is_drawn() -> None:
    """A preset holds seventeen numbers of the motion of its device. Each of them, changed
    alone, changes what is drawn for a scan, and only what it is a number of: the plan
    of a volume, the strips of the merged picture, or both where it is the size of a
    step and the time for which one is held. A number that changed nothing would be one
    that no step reads, and a number more is given its place here. Two of the three
    numbers of a drift are read where the eye drifts, and two of the three of its seams
    where it has some: the device of this test has both."""
    acts_on = {
        "event_rate": (0.9, {"plan"}),
        "strip_rate": ((0.3, 0.5), {"strips"}),
        "bright_share": (0.2, {"plan"}),
        "dark_share": (0.4, {"plan"}),
        "bright_strength": ((0.3, 0.5), {"plan"}),
        "dark_gain": ((0.2, 0.9), {"plan"}),
        "offset_um": (10.0, {"plan", "strips"}),
        "hold_lines": ((2, 5), {"plan", "strips"}),
        "raise_share": (0.6, {"plan"}),
        "raise_mean": (0.05, {"plan"}),
        "blink_lines": ((3, 5), {"plan"}),
        "drift_um": (0.0, {"plan"}),
        "drift_even": (0.0, {"plan"}),
        "drift_back": (0.0, {"plan"}),
        "seam_rate": (5.0, {"plan"}),
        "seam_um": ((4.0, 9.0), {"plan"}),
        "seam_again": (0.9, {"plan"}),
    }
    assert list(acts_on) == [field.name for field in dataclasses.fields(Motion)]
    # a device with two volumes and every kind of line, given raises, a drift and seams
    of_device = dataclasses.replace(
        PRESETS["angiovue_6mm_hd"].motion, raise_share=0.2, raise_mean=0.015
    )
    device = with_drift(
        dataclasses.replace(PRESETS["angiovue_6mm_hd"], motion=of_device), 1.5, 0.7, 0.05
    )
    device = with_seams(device, 2.0, (4.0, 7.0), 0.5)
    of_device = device.motion

    def drawn(preset: Preset, seed: int) -> dict[str, list[Any]]:
        plans = [motion.plan(preset, seed, volume, 3.0, 2) for volume in (0, 1)]
        of_plans: list[Any] = []
        for one in plans:
            of_plans += [one.offset_um, one.bright, one.gain, one.rise, one.blink]
        return {"plan": of_plans, "strips": list(motion.strips(preset, seed, 3.0))}

    seeds = range(40)
    as_it_is = [drawn(device, seed) for seed in seeds]
    for name, (value, expected) in acts_on.items():
        assert value != getattr(of_device, name), name
        other = dataclasses.replace(
            device, motion=dataclasses.replace(of_device, **{name: value})
        )
        changed = set()
        for seed, before in zip(seeds, as_it_is):
            after = drawn(other, seed)
            changed |= {
                part
                for part in before
                if not all(np.array_equal(a, b) for a, b in zip(before[part], after[part]))
            }
        assert changed == expected, name


def test_a_plan_is_drawn_for_every_scan_that_the_randomiser_draws() -> None:
    """The randomiser gives a scan its motion and its blinks, and the plan of the scan is
    drawn with them. A plan refuses a motion with which a volume would have more events
    than B-scans, because what is drawn for one would have no bound, and one with more seams
    than B-scans. The greatest motion that the randomiser can draw lies far below the first
    on every preset and below the second, so no scan that is drawn is refused its plan. That
    motion is the one of the shape with which the scans of the preset are drawn: the shape
    that the preset brings, or the randomiser's."""
    greatest_with = {
        MOTION_SHAPE: GREATEST_AT_THE_SHAPE,
        1.0: (36.0, 37.0),
        3.0: (14.0, 15.0),
    }
    for device in PRESETS.values():
        shape = parameters(None, device)["motion_shape"]
        greatest = float(stats.gamma.ppf(1.0 - 2.0**-53, shape, scale=1.0 / shape))
        least, most = greatest_with[shape]
        assert least < greatest < most
        rates = (device.motion.event_rate, *device.motion.strip_rate)
        assert max(rates) * greatest < device.b_scans / 8
        for scan in (
            Acquisition(),
            QUIET,
            dataclasses.replace(QUIET, motion=greatest, blinks=1),
            *(draw(device, seed, 1.0, "clinic") for seed in range(40)),
        ):
            for volume in range(device.volumes):
                one = motion.plan(device, 7, volume, scan.motion, scan.blinks)
                assert len(one.bright) == device.b_scans
                assert bool(one.blink.any()) == (scan.blinks > 0 and volume == 0)
                walks = max(device.motion.drift_um, device.motion.seam_rate) * scan.motion > 0
                assert bool(one.events) or walks or not one.offset_um.any()
            rows, columns = motion.strips(device, 7, scan.motion)
            assert rows.shape == columns.shape == (device.a_scans, 2)
        # the scan without motion has a plan in which nothing happens
        still = motion.plan(device, 7, 0, QUIET.motion, QUIET.blinks)
        assert still.events == () and not still.rise.any() and not still.blink.any()
    assert {parameters(None, device)["motion_shape"] for device in PRESETS.values()} == set(
        greatest_with
    )
    with pytest.raises(ValueError, match="events on its 320 lines"):
        motion.plan(PRESETS["triton_6mm"], 7, 0, 10.0 * GREATEST_AT_THE_SHAPE[0], 0)


def test_the_lines_of_a_picture_wander_as_the_eye_drifts_in_its_scan() -> None:
    """The measure of how far the rows of a picture lie aside of each other finds the drift
    of the eye in rendered pictures, and finds none where there is none. In four scans of a
    device of one volume, whose B-scans are the rows of its pictures, in which the eye
    steps aside by 4 um from every B-scan to the next, the rows have a displacement in
    common along them and across them, and the columns have none; in the same scans without
    the drift neither have. A device that merges a volume along the rows with one along the
    columns shows about half as much in both."""
    pattern = {"field_mm": 3.0, "a_scans": 300, "b_scans": 300, "export_pixels": 300}
    tables = gate_network()
    read: dict[tuple[str, float], np.ndarray] = {}
    for name in ("plex_3mm", "angiovue_6mm_hd"):
        device = preset(name, **pattern)
        calm = dataclasses.replace(device.motion, event_rate=0.0, strip_rate=(0.0, 0.0))
        for step_um in (0.0, 4.0):
            drifting = with_drift(dataclasses.replace(device, motion=calm), step_um)
            made = scene.build_scene(*tables, flat(FLAT_UM), drifting)
            squares = np.zeros((2, 2))
            for seed in range(4):
                picture = acquire(made, seed, slabs=["superficial"]).images["superficial"]
                for turned, lines in enumerate((picture, picture.T)):
                    found = om.line_wander(lines, apart=(1,))
                    one = np.array([found["along_px"][0], found["across_px"][0]])
                    squares[turned] += np.sign(one) * one**2 / 4.0
            read[name, step_um] = np.sign(squares) * np.sqrt(np.abs(squares))

    rows, columns = read["plex_3mm", 4.0]
    assert 0.12 < rows[0] < 0.2 and 0.18 < rows[1] < 0.3
    for nothing in (columns, read["plex_3mm", 0.0], read["angiovue_6mm_hd", 0.0]):
        assert np.abs(nothing).max() < 0.06
    for lines in read["angiovue_6mm_hd", 4.0]:
        assert ((0.3 * rows < lines) & (lines < 0.7 * rows)).all()


def test_a_b_scan_displaced_by_its_reach_has_its_beam_on_the_fine_grid_of_a_scene() -> None:
    """A scene draws the vessels on a grid that ends eight A-scans beyond the field, and
    beyond it a beam finds nothing. A B-scan may be displaced as far as the beam of its
    scan leaves room on that grid. In the scan that the randomiser draws furthest out of
    focus, an A-scan at the edge of the field that is displaced by its reach reads all
    the lumen under its beam, as one in the middle does; displaced by the 24 fine pixels
    that a scan in focus may have, it would read less."""
    strongest_um = max(PARAMS["defocus_range_um"][1], PARAMS["defocus_strong_range_um"][1])
    device = PRESETS["triton_3mm"]
    nodes, segments, meta, _ = om.parallel_vessels([45.0], device.field_mm, 90.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    grid, scans = made.grid, device.a_scans
    width_um = beam_um(device, dataclasses.replace(QUIET, defocus_um=strongest_um))
    reach = motion.reach_px(device, width_um)
    assert reach == 16 and motion.reach_px(device, device.beam_fwhm_um) == 24

    # the lumen under the beam on the fine grid, in volume 0: wider along x
    across, along = beam_sigmas_px(device, width_um)
    under_beam = np.zeros(grid.shape, dtype=np.float32)
    for k in grid.k_top + np.flatnonzero(made.occupied):
        lumen = chain.cell_under_beam(made.cell(int(k)), (across, along), device.overlap_b)[1]
        np.maximum(under_beam, lumen, out=under_beam)
    on_the_vessel = int(np.argmax(grid.at_a_scans(under_beam)[:, scans // 2]))

    def read(shift: np.ndarray) -> np.ndarray:
        """The row of A-scans on the vessel, read through the shifts of a volume: at the
        fine column c + sx and the fine row r - sy of each A-scan."""
        columns = grid.margin_px + FINE_PER_A_SCAN * np.arange(scans) + 1
        r = grid.margin_px + FINE_PER_A_SCAN * on_the_vessel + 1 - shift[on_the_vessel, :, 1]
        c = columns + shift[on_the_vessel, :, 0]
        four = under_beam[r, c] + under_beam[r + 1, c] + under_beam[r, c + 1]
        return 0.25 * (four + under_beam[r + 1, c + 1])

    no_strips = (np.zeros((scans, 2)), np.zeros((scans, 2)))
    at_rest = read(np.zeros((scans, scans, 2), dtype=np.int64))
    assert at_rest == pytest.approx(grid.at_a_scans(under_beam)[on_the_vessel], abs=1e-7)
    assert at_rest.min() > 0.95 and np.ptp(at_rest) < 1e-6
    for towards in (1.0, -1.0):
        edge = scans - 1 if towards > 0 else 0
        offset = np.zeros((scans, 2))
        offset[on_the_vessel] = (towards * 30 * grid.fine_um, 0.0)
        by_reach, cut = motion.shifts(grid, 0, offset, no_strips, reach)
        assert (by_reach[on_the_vessel, :, 0] == towards * reach).all() and cut.any()
        assert read(by_reach)[edge] == pytest.approx(at_rest[scans // 2], abs=1e-6)
        # as far as a scan in focus may be displaced, the beam leaves the grid
        too_far, _ = motion.shifts(grid, 0, offset, no_strips, 24)
        assert (too_far[on_the_vessel, :, 0] == towards * 24).all()
        assert read(too_far)[edge] < 0.995 * at_rest[scans // 2]
        assert read(too_far)[scans // 2] == pytest.approx(at_rest[scans // 2], abs=1e-6)


def test_the_weight_of_a_tail_is_read_through_the_shifts_of_a_plan() -> None:
    """A B-scan that is displaced reads everything at the place to which it is displaced:
    its cells, and with them the weight of the tail of the vessel above, where that
    weight follows the calibre. The shifts of a volume are one array, which the plan of
    the motion gives and the composition takes as it is: whole fine pixels along x and
    along y for every A-scan, by one convention, within a reach that ends inside the
    fine grid of a scene. Offsets and strips are planted here: a B-scan that is
    displaced by one A-scan towards greater x has the weights of its right neighbours,
    one that is displaced by two A-scans towards greater y those of the B-scan two
    above it, and one that is displaced beyond the reach those at the reach. The
    B-scans of the first volume are rows, those of the second columns, and a strip
    displaces a row of both alike. And the shifts of every plan that is drawn, also of
    a scan with much motion and out of focus, are taken."""
    device = dataclasses.replace(small_pattern("angiovue_3mm"), tail_by_calibre_um=37.5)
    crossed = network(
        [
            vessel((0.0, 0.2), 0.0, 20.0, 30.0, kind=interchange.ARTERY),
            vessel((0.1, 0.0), 90.0, 44.0, 60.0, kind=interchange.ARTERY),
        ]
    )
    made = scene.build_scene(*crossed, flat(FLAT_UM), device)
    grid, scans = made.grid, device.a_scans
    in_place = compose.tail_weights(made, "deep")
    assert isinstance(in_place, np.ndarray) and in_place.shape == (scans, scans)
    assert len(np.unique(in_place)) > 2 and not np.array_equal(in_place, in_place.T)
    reach = motion.reach_px(device, device.beam_fwhm_um)
    assert reach == 24 and reach % FINE_PER_A_SCAN == 0
    a_scan_um = pitch_um(device)

    offset = np.zeros((scans, 2))
    offset[20:40] = (a_scan_um, 0.0)
    offset[60:70] = (0.0, 2.0 * a_scan_um)
    offset[80:90] = (1e4, -1e4)
    strip_of_rows = np.zeros((scans, 2))
    strip_of_rows[45:50] = (-3.0 * a_scan_um, 0.0)
    strips = (strip_of_rows, np.zeros((scans, 2)))
    beyond = reach // FINE_PER_A_SCAN

    def weights(volume: int) -> np.ndarray:
        shift, cut = motion.shifts(grid, volume, offset, strips, reach)
        assert shift.shape == (scans, scans, 2) and shift.dtype == np.int64
        found = compose.tail_weights(made, "deep", shift)
        assert isinstance(found, np.ndarray)
        # the A-scans that the reach cut are those of the B-scans that were planted so
        of_b_scans = cut.any(axis=1 - volume)
        assert of_b_scans[80:90].all() and of_b_scans.sum() == 10
        return found

    # the first volume: its B-scans are the rows of a picture
    by_rows = weights(0)
    assert np.array_equal(by_rows[20:40, :-1], in_place[20:40, 1:])
    assert np.array_equal(by_rows[60:70], in_place[58:68])
    assert np.array_equal(
        by_rows[80:90, :-beyond], in_place[80 + beyond : 90 + beyond, beyond:]
    )
    assert np.array_equal(by_rows[45:50, 3:], in_place[45:50, :-3])
    at_rest = np.r_[0:20, 40:45, 50:60, 70:80, 90:100]
    assert np.array_equal(by_rows[at_rest], in_place[at_rest])
    # the second volume: its B-scans are the columns, and the strip of the rows 45 to
    # 49 displaces it as it does the first
    by_columns = weights(1)
    off_the_strip = np.r_[0:45, 50:100]
    assert np.array_equal(by_columns[off_the_strip, 20:40], in_place[off_the_strip, 21:41])
    below = off_the_strip[off_the_strip >= 2]
    assert np.array_equal(by_columns[below, 60:70], in_place[below - 2, 60:70])
    assert np.array_equal(
        by_columns[:-beyond, 80:90], in_place[beyond:, 80 + beyond : 90 + beyond]
    )
    at_rest = np.r_[3:20, 40:60, 70:80, 90:100]
    assert np.array_equal(by_columns[45:50][:, at_rest], in_place[45:50][:, at_rest - 3])
    assert np.array_equal(
        by_columns[off_the_strip][:, at_rest], in_place[off_the_strip][:, at_rest]
    )
    assert not np.array_equal(by_rows, by_columns)

    # every plan that is drawn gives shifts that the composition reads, also where
    # they stand at the reach of a scan that is out of focus
    blurred_um = beam_um(device, dataclasses.replace(QUIET, defocus_um=20.0))
    short = motion.reach_px(device, blurred_um)
    assert 0 < short < reach
    at_the_reach = 0
    for seed in range(12):
        both = motion.strips(device, seed, 6.0)
        for volume in range(device.volumes):
            one = motion.plan(device, seed, volume, 6.0, 0)
            for most in (reach, short):
                shift, cut = motion.shifts(grid, volume, one.offset_um, both, most)
                assert np.abs(shift).max() <= most
                at_the_reach += int(cut.any())
                assert compose.tail_weights(made, "deep", shift).shape == (scans, scans)
    assert at_the_reach > 0


def test_a_depth_cell_of_a_scene_gives_the_key_of_its_random_numbers() -> None:
    """A random field of a scan has a generator of its own, made of the seed of the scan,
    the number of its stream, the number of its volume and an index. For the field of a
    depth cell the index is the number of the cell plus 1000: a scene numbers its cells
    from the inner limiting membrane of the layer model, a cell above it has a number
    below 0, and a key holds no number below 0."""
    device = small_pattern("angiovue_3mm")
    # a vessel that rises above the layer model: its lumen reaches from 52 um above the
    # inner limiting membrane to 12 um below it
    nodes, segments, meta, _ = om.parallel_vessels(
        [om.PLATEAU_LUMEN_UM], device.field_mm, 10.0, depth_um=-20.0
    )
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    with_lumen = made.grid.k_top + np.flatnonzero(made.occupied)
    assert with_lumen.tolist() == list(range(-11, 3)) and device.volumes == 2

    seed = 2**64 + 5
    first: dict[tuple[str, int, int], tuple[float, ...]] = {}
    for stream in ("speckle", "tail"):
        for volume in range(device.volumes):
            for k in with_lumen:
                # the number of a cell as a scene gives it: a whole number of numpy
                made_of_it = generator(seed, stream, volume, k + CELL_KEY)
                by_hand = np.random.default_rng(
                    np.random.SeedSequence([seed, STREAMS[stream], volume, 1000 + int(k)])
                )
                first[stream, volume, int(k)] = tuple(made_of_it.random(3))
                assert first[stream, volume, int(k)] == tuple(by_hand.random(3))
    # every cell of every volume has numbers of its own in each stream
    assert len(set(first.values())) == len(first) == 2 * 2 * len(with_lumen)
    # and those are the numbers that the chain takes for the speckle of the cell: of a
    # cell above the membrane too, whose numbers are not those of the cell as far below
    for stream in ("speckle", "tail"):
        for volume in range(device.volumes):
            for k in with_lumen:
                of_the_chain = speckle_normals(seed, stream, volume, int(k), (3, 4), 0.0)
                by_hand = np.random.default_rng(
                    np.random.SeedSequence([seed, STREAMS[stream], volume, 1000 + int(k)])
                ).standard_normal((3, 4))
                assert np.array_equal(of_the_chain, by_hand), (stream, volume, k)
    assert {-2, -1, 1, 2} <= set(with_lumen.tolist())
    for k in (1, 2, 11):
        above, below = (
            speckle_normals(seed, "speckle", 0, cell, (3, 4), 0.0) for cell in (-k, k)
        )
        assert not np.array_equal(above, below), k
    # the number of a cell is also taken as a slab gives its first cell, and it is no
    # key without the 1000
    of_slab = made.slabs["deep"].first[0, 0]
    assert of_slab.dtype == np.int16 and of_slab == 20
    assert tuple(generator(seed, "speckle", 0, of_slab + CELL_KEY).random(3)) == tuple(
        generator(seed, "speckle", 0, 1020).random(3)
    )
    with pytest.raises(ValueError, match="key of a stream holds whole numbers from 0 up"):
        generator(seed, "speckle", 0, with_lumen[0])
    # the two noise zones of a scene are numbered as they stand
    of_zones = [
        tuple(generator(seed, "noise", 0, zone).random(3)) for zone in range(len(made.zones))
    ]
    assert len(set(of_zones)) == 2 and not set(of_zones) & set(first.values())
    # and those are the numbers of which the composition makes the field of a zone: of a
    # zone that is not correlated, they are the field
    white = tuple(
        dataclasses.replace(zone, corr_fast_px=0.0, corr_slow_px=0.0) for zone in device.noise
    )
    uncorrelated = dataclasses.replace(device, noise=(white[0], white[1]))
    of_noise = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), uncorrelated)
    for zone, field in enumerate(compose.zone_fields(of_noise, seed)):
        drawn = generator(seed, "noise", 0, zone).standard_normal((100, 100))
        assert ndtri(field) == pytest.approx(drawn / drawn.std(), abs=1e-6), zone

    # No cell that holds lumen has a key below 0, and none a key that could be taken for
    # the number of a stream: a network holds no lumen above or below the depths, and
    # none wider than the radius, that the instrument reads.
    shallowest_mm, deepest_mm = interchange.DEPTH_RANGE
    highest = math.floor(1000.0 * (shallowest_mm - interchange.WIDEST_RADIUS) / raster.DZ_UM)
    lowest = math.floor(1000.0 * (deepest_mm + interchange.WIDEST_RADIUS) / raster.DZ_UM)
    assert (highest, lowest) == (-100, 340)
    assert 0 <= highest + CELL_KEY and lowest + CELL_KEY < min(STREAMS.values())
    # nor has any other cell of a scene that holds a lumen: it has 200 cells at most
    assert 0 <= highest - scene.MOST_CELLS + CELL_KEY
    assert lowest + scene.MOST_CELLS + CELL_KEY < min(STREAMS.values())
    # and a volume is the first or the second of a preset
    assert {device.volumes for device in PRESETS.values()} == {1, 2}

    # A speckle that is correlated in depth is made of the series of the cells about a
    # cell, four sigmas of the correlation to either side, also of cells that no scene
    # holds. The acquisition takes a correlation over 500 um at most, and over that
    # depth every such cell has a key as well.
    deepest_um = 500.0
    reach = int(4.0 * deepest_um / FWHM_PER_SIGMA / raster.DZ_UM + 0.5)
    assert reach == 170
    assert 0 <= highest - scene.MOST_CELLS - reach + CELL_KEY
    assert lowest + scene.MOST_CELLS + reach + CELL_KEY < min(STREAMS.values())
    for k in (highest - scene.MOST_CELLS, lowest + scene.MOST_CELLS):
        series = speckle_normals(seed, "speckle", 1, k, (2, 3), 0.15, deepest_um)
        assert series.shape == (2, 3) and np.isfinite(series).all()
    speckle_only = Acquisition(background=0.0, tails=0.0, motion=0.0)
    for depth_um in (deepest_um, deepest_um + 1.0):
        correlated = dataclasses.replace(device, speckle_depth_um=depth_um)
        of_vessel = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), correlated)
        if depth_um == deepest_um:
            shot = acquire(of_vessel, seed, speckle_only, [om.SUPERFICIAL])
            assert shot.images[om.SUPERFICIAL].max() > 100
        else:
            with pytest.raises(ValueError, match="'speckle_depth_um' of the preset"):
                acquire(of_vessel, seed, speckle_only, [om.SUPERFICIAL])


def test_the_unit_of_a_picture_follows_the_speckle_of_its_scan() -> None:
    """The level V of a picture is the plateau gain of its acquisition: that of the
    preset with the speckle setting of the scan, so that a scan with more speckle has
    grainier vessels and the same plateau."""
    for device in PRESETS.values():
        nominal = plateau_gain(device)
        assert plateau_gain(device, Acquisition().speckle) == nominal > 1.0
        # the quiet scan has no speckle: its picture is the noise-free signal itself
        assert plateau_gain(device, QUIET.speckle) == 1.0
        for seed in range(4):
            scan = draw(device, seed, 1.0, "clinic")
            unit = plateau_gain(device, scan.speckle)
            # no preset has a speckle that is correlated along depth: the unit is the
            # expected largest of the looks that are seen, by the law of the preset
            assert device.speckle_depth_um == 0.0 and unit == looks_gain(
                device.speckle_cv * scan.speckle,
                device.looks_max,
                device.look_law,
                device.speckle_pairs,
            )
            assert math.isfinite(unit) and (unit > nominal) == (scan.speckle > 1.0)
            # and a scan that is not randomised, at the amount 0, has that of the preset
            assert plateau_gain(device, draw(device, seed, 0.0).speckle) == nominal


def test_a_form_of_a_preset_is_a_word_that_its_step_takes() -> None:
    """A preset names the rule of the looks and the law of a look by a word. The raster
    counts the looks and the acquisition draws them, and neither loads the other's
    list: each takes every word that a preset can hold, and refuses what a preset
    refuses."""
    device = small_pattern("angiovue_3mm")
    nodes, segments, meta, _ = om.parallel_vessels([6.5, 45.0], device.field_mm, 10.0)
    pieces = on_the_fine_grid(nodes, segments, meta, device)
    assert LOOKS_RULES == ("plus_one", "at_least_one") and LOOK_LAWS == (
        "lognormal",
        "weibull",
    )

    looks = {}
    for rule in LOOKS_RULES:
        drawn = raster.occupancy(**pieces, k_top=0, cells=30, looks_rule=rule)
        made = scene.build_scene(
            nodes, segments, meta, flat(FLAT_UM), dataclasses.replace(device, looks_rule=rule)
        )
        looks[rule] = drawn.looks
        for number in range(30):
            assert np.array_equal(made.cell(number).looks, drawn.looks[number]), (
                rule,
                number,
            )
    assert not np.array_equal(looks["plus_one"], looks["at_least_one"])
    no_rules: tuple[Any, ...] = ("plus_two", "", None)
    for unknown in no_rules:
        with pytest.raises(ValueError, match="looks_rule must be one of"):
            raster.occupancy(**pieces, k_top=0, cells=30, looks_rule=unknown)
        with pytest.raises(ValueError, match="Field 'looks_rule' of a Preset takes"):
            preset("angiovue_3mm", looks_rule=unknown)

    normals = np.linspace(-2.0, 2.0, 9)
    seen = np.full(9, 2.3)
    by_law = {}
    for law in LOOK_LAWS:
        by_law[law] = chain.largest_look(normals, seen, 0.45, law, 1)
        assert looks_gain(0.45, 2.3, law, 1) > 1.2
        assert plateau_gain(dataclasses.replace(device, look_law=law)) > 1.6
    assert not np.array_equal(by_law["lognormal"], by_law["weibull"])
    no_laws: tuple[Any, ...] = ("gamma", "", None)
    for unknown in no_laws:
        with pytest.raises(ValueError, match="law of a look is one of"):
            chain.largest_look(normals, seen, 0.45, unknown, 1)
        with pytest.raises(ValueError, match="law of a look is one of"):
            looks_gain(0.45, 2.3, unknown, 1)
        with pytest.raises(ValueError, match="Field 'look_law' of a Preset takes"):
            preset("angiovue_3mm", look_law=unknown)


def test_the_unit_of_a_speckle_that_is_correlated_in_depth_has_a_stream_of_its_own() -> None:
    """With a speckle that is correlated along depth the unit of a picture is a mean
    over the columns of a reference lumen of 60 um. The presets compute it with the
    steps of the acquisition on numbers of the randomiser: those of the stream
    ``plateau`` under the seed 0, with the key of a depth cell. Worked out here from
    the generators themselves. It is a number of the preset and of the speckle of a
    scan, and of no seed."""
    depth_um = 18.0
    device = dataclasses.replace(small_pattern("triton_3mm"), speckle_depth_um=depth_um)
    assert STREAMS["plateau"] == 7009 and device.looks_rule == "plus_one"
    sigma_cells = depth_um / FWHM_PER_SIGMA / raster.DZ_UM
    reach = int(4.0 * sigma_cells + 0.5)
    weights = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma_cells) ** 2)
    weights /= math.sqrt((weights**2).sum())
    columns = (1, 200_000)
    in_a_cell = 1.0 + raster.DZ_UM / 60.0

    def of_cell(cell: int) -> np.ndarray:
        return generator(0, "plateau", 0, cell + CELL_KEY).standard_normal(columns)

    largest, cell = np.zeros(columns), 0
    while device.looks_max - cell * in_a_cell > 0:
        normals = sum(
            weight * of_cell(cell + away)
            for away, weight in zip(range(-reach, reach + 1), weights)
        )
        seen = np.full(columns, min(in_a_cell, device.looks_max - cell * in_a_cell))
        look = chain.largest_look(
            normals, seen, device.speckle_cv, device.look_law, device.speckle_pairs
        )
        largest = np.maximum(largest, look)
        cell += 1

    unit = plateau_gain(device)
    # the looks that an A-scan sees are used up in as many cells as it sees looks
    assert device.looks_max == UNDER_NOTICE[device.name]["looks_max"] == cell
    assert unit == pytest.approx(float(largest.mean()), rel=1e-12)
    assert 1.2 < unit < looks_gain(device.speckle_cv, device.looks_max) - 0.05
    # the unit of a scan is that number, whatever the seed of the scan
    nodes, segments, meta, _ = om.parallel_vessels([6.5, 45.0], device.field_mm, 10.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    speckle_only = Acquisition(background=0.0, tails=0.0, motion=0.0)
    units = {
        acquire(made, seed, speckle_only, [om.SUPERFICIAL]).record["plateau_gain"]
        for seed in (0, 1, 2**64 + 5)
    }
    assert units == {unit}
    # and a scan draws nothing from that stream: the speckle of its cells is another
    of_scan = speckle_normals(0, "speckle", 0, 3, (1, 50), 0.0)
    assert not np.array_equal(of_scan, speckle_normals(0, "plateau", 0, 3, (1, 50), 0.0))


@pytest.mark.parametrize(
    "rule, in_a_cell, in_all",
    [("plus_one", 1.0 + 5.0 / 60.0, 13.0), ("at_least_one", 1.0, 12.0)],
)
def test_a_full_cell_of_the_reference_lumen_has_the_looks_that_the_raster_gives_it(
    rule: str, in_a_cell: float, in_all: float
) -> None:
    """With a speckle that is correlated in depth the unit of a picture is the plateau
    of a reference lumen of 60 um. The presets fill the cells of that lumen with looks
    without asking the raster: 1 + 5 / 60 to a full cell by the rule "plus_one" and 1
    by the rule "at_least_one". The raster is what counts the looks of a scene. Under
    the axis of a level vessel of 60 um it gives every cell that the lumen fills those
    looks, to the hundredth of a look in which it counts. Were the two to count apart,
    a wide vessel would no longer read the unit of its picture, and by less than a
    test of a picture sees: the units of the two rules lie within a hundredth of each
    other."""
    lumen_um, fine_um = 60.0, 2.5
    assert rule in LOOKS_RULES
    # one piece along a row of pixels whose centres lie on its axis, 102.5 um deep: its
    # lumen reaches from 72.5 to 132.5 um, through the cells 14 to 26, and fills 15 to 25
    vessel = {
        "start": np.array([[2.0, 20.5]]),
        "end": np.array([[38.0, 20.5]]),
        "depth_um": np.array([[102.5, 102.5]]),
        "radius_um": np.array([lumen_um / 2]),
        "shape": (41, 40),
        "fine_um": fine_um,
    }

    drawn = raster.occupancy(**vessel, k_top=12, cells=17, looks_rule=rule)

    cover, looks = drawn.cover[:, 20, 20], drawn.looks[:, 20, 20] / raster.LOOKS_ONE
    assert np.flatnonzero(cover).tolist() == list(range(2, 15))
    assert (cover[2:15] == raster.COVER_FULL).all()
    full = looks[3:14]
    assert len(set(full.tolist())) == 1 and abs(full[0] - in_a_cell) <= 0.005
    # the two cells at its ends hold half as much lumen, and half the looks
    assert looks[[2, 14]] == pytest.approx(in_a_cell / 2, abs=0.005)
    assert looks.sum() == pytest.approx(in_all, abs=0.005 * 13)
    # under either rule the looks that an A-scan sees are used up in as many cells of
    # such a column as it sees looks; the unit of a preset is that of its rule, a
    # little apart from that of the other
    device = dataclasses.replace(
        small_pattern("angiovue_3mm"), speckle_depth_um=11.0, looks_rule=rule
    )
    looks = device.looks_max
    assert looks == UNDER_NOTICE[device.name]["looks_max"]
    assert math.ceil(looks / in_a_cell) == looks
    other = dataclasses.replace(device, looks_rule=LOOKS_RULES[1 - LOOKS_RULES.index(rule)])
    assert 0.002 < abs(plateau_gain(device) - plateau_gain(other)) < 0.01


def test_the_acquisition_acts_on_every_setting_of_a_scan() -> None:
    """An ``Acquisition`` holds the settings that the randomiser draws, and the
    acquisition makes the picture of them. A setting that it neither acted on nor
    refused would give, without a word, a scan that is not the scan that was asked for.
    The chain has a step for every setting: each, changed alone, changes a picture, and
    none is refused. One setting changes nothing by itself: the direction of a tilt,
    while there is no tilt. The scan has static noise, through which its signal
    strength acts; and under its seed the plan of the device has an event at the
    motion of the nominal scan, through which the motion acts on a device that has
    neither bright lines nor dark ones."""
    device = small_pattern("plex_3mm")
    nodes, segments, meta, _ = om.parallel_vessels([6.5, 45.0], device.field_mm, 10.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    as_scanned = Acquisition(background=0.5, tails=0.0, motion=0.0)
    changed = {
        "signal": -0.1,
        "display_gain": 1.1,
        "black_shift": 0.05,
        "speckle": 1.2,
        "background": 1.0,
        "defocus_um": 6.0,
        "tilt": 0.2,
        "tilt_angle": 1.0,
        "vignette": 0.1,
        "floaters": 1,
        "blinks": 1,
        "motion": 1.0,
        "tails": 1.0,
        "processing": 0.5,
    }
    settings = [field.name for field in dataclasses.fields(Acquisition)]
    assert list(changed) == settings

    as_it_was = acquire(made, 3, as_scanned)
    acted_on, without_effect = [], []
    for setting in settings:
        scan = dataclasses.replace(as_scanned, **{setting: changed[setting]})
        assert getattr(scan, setting) != getattr(as_scanned, setting), setting
        shot = acquire(made, 3, scan)
        assert shot.record["acquisition"] == dataclasses.asdict(scan), setting
        same = all(
            np.array_equal(shot.images[slab], picture)
            for slab, picture in as_it_was.images.items()
        )
        (without_effect if same else acted_on).append(setting)

    assert without_effect == ["tilt_angle"]
    assert len(acted_on) == len(settings) - 1
    # no table of settings without a step is left, and no reader of one
    assert not hasattr(chain, "settings_without_a_step")
    assert not hasattr(chain, "_WITHOUT_A_STEP")
    assert len(motion.plan(device, 3, 0, 1.0, 0).events) == 1
    # with a tilt its direction acts as well
    tilted = dataclasses.replace(as_scanned, tilt=0.2)
    turned = dataclasses.replace(tilted, tilt_angle=1.0)
    assert not np.array_equal(
        acquire(made, 3, turned).images["all"], acquire(made, 3, tilted).images["all"]
    )


@pytest.mark.parametrize("name", list(PRESETS))
def test_the_acquisition_takes_every_scan_that_the_randomiser_draws(name: str) -> None:
    """The randomiser draws the settings of a scan and the acquisition makes the scan as
    it is drawn: it replaces no setting and refuses none, on every preset with the
    pattern of its device. So for the nominal scan, for scans of a clinic at the full
    amount and of healthy eyes at half of it, and for a scan with every setting at the
    end of the range in which the randomiser draws it, by the spreads of the preset where it
    has its own: the greatest motion that it can draw, with a blink, far out of focus, under a
    deep shadow. So too for one whose signal, speckle, noise, tails, black and brightness lie
    at the other ends, the brightness at the least gain where there is one. The plan of
    the motion of a scan is the plan of its seed at its motion and its blinks, and no
    A-scan is displaced beyond the reach that the beam of the scan leaves it."""
    device = PRESETS[name]
    drawn_by = parameters(None, device)
    shape = drawn_by["motion_shape"]
    greatest = float(stats.gamma.ppf(1.0 - 2.0**-53, shape, scale=1.0 / shape))
    furthest = Acquisition(
        signal=drawn_by["signal_range"][0],
        display_gain=math.exp(4.0 * device.display_gain_sd),
        speckle=math.exp(4.0 * drawn_by["speckle_sd"]),
        background=math.exp(4.0 * drawn_by["background_sd"]),
        black_shift=4.0 * drawn_by["black_shift_sd"],
        defocus_um=max(
            drawn_by["defocus_range_um"][1], drawn_by["defocus_strong_range_um"][1]
        ),
        tilt=drawn_by["tilt_range"][1],
        tilt_angle=2.0,
        vignette=drawn_by["vignette_range"][1],
        floaters=4,
        blinks=1,
        motion=greatest,
        tails=1.0 + 4.0 * drawn_by["tails_sd"],
    )
    other_ends = Acquisition(
        signal=drawn_by["signal_range"][1],
        display_gain=max(1.0 / furthest.display_gain, drawn_by["display_gain_least"]),
        speckle=1.0 / furthest.speckle,
        background=1.0 / furthest.background,
        black_shift=-furthest.black_shift,
        tails=max(0.0, 1.0 - 4.0 * drawn_by["tails_sd"]),
        motion=0.01,
    )
    nodes, segments, meta, _ = om.parallel_vessels([6.5, 45.0], device.field_mm, 10.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    scans = [Acquisition(), furthest, other_ends]
    scans += [draw(device, seed, 1.0, "clinic") for seed in range(3, 6)]
    scans += [draw(device, seed, 0.5, "healthy") for seed in range(6, 8)]
    assert all(scan.motion > 0 for scan in scans) and furthest.motion > 14.0

    displaced, records = 0, []
    for seed, scan in enumerate(scans):
        shot = acquire(made, seed, scan, [om.SUPERFICIAL])
        record = shot.record
        records.append(record)
        assert record["acquisition"] == dataclasses.asdict(scan), (name, seed)
        picture = shot.images[om.SUPERFICIAL]
        assert picture.shape == shot_shape(device) and picture.max() > 100
        assert len(record["volumes"]) == device.volumes
        reach = motion.reach_px(device, record["beam_um"])
        both = motion.strips(device, seed, scan.motion)
        cut = 0
        for volume, of_volume in enumerate(record["volumes"]):
            one = motion.plan(device, seed, volume, scan.motion, scan.blinks)
            assert of_volume["events"] == list(one.events), (name, seed)
            assert of_volume["blinks"] == list(one.blinks)
            shift, beyond = motion.shifts(made.grid, volume, one.offset_um, both, reach)
            assert np.array_equal(of_volume["shift_px"], shift)
            assert np.abs(shift).max() <= reach <= 24
            cut += int(beyond.sum())
        assert record["limited"] == cut
        displaced += int((record["displacement_um"] > 0).any())
    # the scan at the ends of the ranges is one with many events, whose steps are cut at
    # the reach of a beam that is far out of focus, and with the band of a blink
    record = records[scans.index(furthest)]
    assert sum(len(volume["events"]) for volume in record["volumes"]) >= 3
    assert record["limited"] > 0 and record["blink"].any()
    assert (record["displacement_um"] > 0).any() and displaced >= 1
    assert motion.reach_px(device, record["beam_um"]) < 24


def test_a_slab_has_a_tail_unless_it_begins_at_the_inner_surface() -> None:
    """The vessels above a slab leave their tails in it. A preset says by the surface
    at which the rule of a slab begins whether anything can lie above it; a scene gives
    a slab from the inner surface every cell above its top; and the acquisition
    projects a tail for the slabs that begin elsewhere. The inner surface is the first
    of the surfaces, and every preset has slabs of both kinds."""
    inner = SURFACES[0]
    assert inner == "ILM" and chain._INNER_SURFACE == inner
    nominal_without_motion = Acquisition(motion=0.0)
    for name, of_list in PRESETS.items():
        device = small_pattern(name)
        from_inner = [slab for slab, rule in device.slabs.items() if rule.top[0] == inner]
        below = [slab for slab in device.slabs if slab not in from_inner]
        assert from_inner and below == ["deep"], name
        assert om.SUPERFICIAL in from_inner
        # a wide vessel that rises above the inner surface, and a capillary beside it
        nodes, segments, meta, _ = om.parallel_vessels(
            [6.5, om.PLATEAU_LUMEN_UM], device.field_mm, 10.0, depth_um=20.0
        )
        made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
        assert made.grid.k_top < 0
        record = acquire(made, 2, nominal_without_motion).record
        for slab in device.slabs:
            assert made.slabs[slab].holds(made.grid.k_top).all() == (slab in from_inner)
            assert record["replica"][slab].any() == (slab in below), (name, slab)
            weight = compose.tail_weights(made, slab)
            if device.tail_by_calibre_um == 0:
                assert weight == of_list.tail_weight == device.tail_weight
                continue
            # by the calibre a slab from the inner surface has no vessel above it, and in
            # the slab below the wide vessel weighs more than the capillary
            assert name in FOR_SIDE_TREES and weight.min() == 0.0
            weights = np.unique(weight.round(9))
            assert len(weights) == (1 if slab in from_inner else 3)
        # the picture before the removal is there for the slabs from which the device
        # removes projections, which are slabs with a tail
        removing = [slab for slab, rule in device.slabs.items() if rule.removal]
        assert set(removing) <= set(below)
        assert list(acquire(made, 2, nominal_without_motion).raw) == removing


def test_the_record_of_a_shot_holds_what_the_level_of_its_noise_is_computed_of() -> None:
    """A label of the vessels that can be seen is drawn against the level that the
    static noise of a place stays below in 97.5 of 100 scans. Whoever draws it has the
    scene and the record of the shot, and needs no more: the composition gives the
    level from the reflectance and the background setting of the record, in units of V,
    on the grid of the A-scans. On a field without vessels the picture of a slab with
    one zone lies at or below it at that share of its pixels, also in a scan with a
    tilt, a vignette and the shadows of floaters; and the reflectance of the record
    lies as the picture does, its tilt falling towards greater x."""
    device = PRESETS["angiovue_3mm"]
    made = scene.build_scene(*om.empty_field(device.field_mm), flat(FLAT_UM), device)
    scan = Acquisition(
        signal=-0.05, background=1.2, tilt=0.15, vignette=0.1, floaters=2, motion=0.0
    )
    below = {slab: 0.0 for slab in device.slabs}
    seeds = range(1, 7)

    for seed in seeds:
        shot = acquire(made, seed, scan)
        record = shot.record
        gain = compose.noise_gain(record["reflectance_log10"])
        for slab in device.slabs:
            level = compose.static_noise(
                made, (0.975, 0.975), slab, 1.0, gain, record["acquisition"]["background"]
            )
            assert level.shape == shot.linear[slab].shape and (level > 0.0).all()
            in_v = shot.linear[slab] / record["acquisition"]["display_gain"]
            below[slab] += float((in_v <= level).mean()) / len(seeds)
    # the noise of a scan is that of its own fields at its own reflectance, in the unit
    # of its picture
    fields = compose.zone_fields(made, seed)
    for slab in device.slabs:
        noise = compose.static_noise(made, fields, slab, record["plateau_gain"], gain, 1.2)
        assert shot.linear[slab] * record["plateau_gain"] == pytest.approx(
            noise, rel=1e-5, abs=1e-8
        )
    assert below[om.SUPERFICIAL] == pytest.approx(0.975, abs=0.003)
    assert below["deep"] == pytest.approx(0.975, abs=0.003)
    assert 0.95 < below["all"] < 0.975
    tilt = record["reflectance_parts"]["tilt"]
    assert (np.diff(made.grid.x_mm()) > 0).all() and (np.diff(tilt, axis=1) < 0).all()
    assert not np.diff(tilt, axis=0).any()
    assert gain.min() >= 0.55 and gain.max() < 1.0


# ----------------------------------------------------------------------------
# a picture of the acquisition: where it lies, and what the measures make of it
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", list(PRESETS))
def test_the_picture_of_a_bench_network_lies_where_the_bench_reads_it(name: str) -> None:
    """An A-scan reads the cells at its centre, and row 0 of a picture is its superior
    edge: in the noise-free picture of every preset a vessel of the bench lies under the
    line that the bench reads along, to a two-hundredth of a pixel, and is about as wide
    as its lumen. (Read one fine pixel off the centre, a picture lies an eighth of a
    pixel beside its labels; mirrored or turned, a vessel that is tilted against the
    grid is smeared over the line.) The bench puts its vessels in the order of their
    list from the side of the smallest x, and column 0 of a picture has the smallest x:
    the first vessel is the left one, with the place that the bench gives for it. A
    preset with gaps is taken without them: they take single places out of a thin
    vessel, and the middle of what is left is not the middle of the vessel. And the two
    presets that were made for the vessels with side trees are held to the places alone: how
    wide and how bright they show a vessel goes with numbers that a search has found and may
    find anew."""
    device = dataclasses.replace(PRESETS[name], gaps=None)
    of_a_device = name not in FOR_SIDE_TREES
    lumens = [6.5, 45.0]
    nodes, segments, meta, places = om.parallel_vessels(lumens, device.field_mm, 10.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)

    shot = acquire(made, 0, QUIET, [om.SUPERFICIAL])

    um = pitch_um(device)
    picture = shot.clean[om.SUPERFICIAL]
    assert picture.shape == shot.images[om.SUPERFICIAL].shape == (device.export_pixels,) * 2
    # the capillary, the first of the list, is in the left half of the picture and the
    # wide vessel in the right half, where their places say they are
    left, right = np.hsplit(picture, 2)
    assert places[0][0][0] < 0.0 < places[1][0][0]
    assert 0.0 < left.sum() < right.sum() and left.max() < right.max()
    if of_a_device:
        assert left.sum() < 0.3 * right.sum() and left.max() < 0.9 * right.max()
    for place, lumen in zip(places, lumens, strict=True):
        profiles, across, spacing = om.profiles_across(
            picture, device.field_mm, *place, 0.5 * lumen + 70.0, 0.5 * device.field_mm
        )
        profile = profiles.mean(axis=0)
        assert spacing == pytest.approx(um)
        middle = float((profile * across).sum() / profile.sum())
        assert abs(middle) < 0.005 * um, (lumen, middle)
        # and beside it the picture shows nothing
        assert profile[np.abs(across) > 0.5 * lumen + 65.0].max() < 0.01
    if of_a_device:
        read = om.read_profile(profile, across, lumens[-1], um)
        # the wide vessel has its full signal where the pixels are small against it, and
        # under the beam and the smoothing of the preset its width at half height is a
        # little more than its lumen
        assert (0.99 if um < 11.0 else 0.9) < read["peak"] < 1.001
        assert lumens[-1] + 3.0 < read["fwhm_um"] < lumens[-1] + 8.0
    # the exported picture is the display of that signal: from black to the white of
    # the preset, or, on a device that sets its white by a percentile of each picture,
    # to a white that this picture of two vessels reaches
    shown = shot.images[om.SUPERFICIAL].astype(float)
    white = shot.record["white"]
    if device.display.white_percentile is None:
        assert white == pytest.approx(device.display.white, rel=1e-12)
        if of_a_device:
            assert np.corrcoef(shown.ravel(), picture.ravel())[0, 1] > 0.99
    else:
        percentile, grey = device.display.white_percentile, device.display.white_grey
        assert white == pytest.approx(
            np.percentile(picture, percentile) * 255.0 / grey, rel=1e-6
        )
        assert (picture >= white).sum() > 100 and shown[picture >= white].min() > 220.0
        assert shown[picture == 0.0].max() < 30.0


@pytest.mark.parametrize("towards", ["x", "y"])
def test_the_acquisition_cuts_a_slab_where_the_layer_file_puts_its_surfaces(
    towards: str,
) -> None:
    """The surfaces of a layer file reach the acquisition through the slabs of a scene,
    A-scan by A-scan. Under layers that sink across the field by 10 um per mm, a thin
    level vessel 102.5 um deep, whose lumen lies in one depth cell, crosses the bound
    between the superficial and the deep slab of an AngioVue: it is in the deep picture
    where the bound lies above the centre of its cell, in the superficial picture where
    the bound lies below it, and it changes pictures at the A-scan at which the layer
    file says so. (Were the slabs of a scene turned or mirrored against its A-scans,
    the vessel would change pictures elsewhere, or nowhere; under flat surfaces that
    could not be seen.)"""
    device = small_pattern("angiovue_3mm")
    along_x = towards == "x"
    nodes, segments, meta, _ = om.parallel_vessels(
        [4.0], device.field_mm, 90.0 if along_x else 0.0, depth_um=102.5
    )
    surfaces = from_layer_grid(tilted_layer_grid(meta, towards))
    made = scene.build_scene(nodes, segments, meta, surfaces, device)
    grid = made.grid
    assert (grid.k_top + np.flatnonzero(made.occupied)).tolist() == [20]

    shot = acquire(made, 0, QUIET)

    # The bound lies 102 um deep in the middle of the field and 10 um deeper for every
    # mm towards positive x, or y: below the centre of the cell, at 102.5 um, from 0.05
    # mm on. Along x that is from column 55 on, along y in the rows up to 44.
    place_mm = grid.x_mm() if along_x else grid.y_mm()
    in_superficial = place_mm > 0.05
    assert np.flatnonzero(in_superficial).tolist() == (
        list(range(55, 100)) if along_x else list(range(45))
    )
    in_deep_slab = made.slabs["deep"].holds(20)
    expected = ~in_superficial[None, :] if along_x else ~in_superficial[:, None]
    assert np.array_equal(in_deep_slab, np.broadcast_to(expected, in_deep_slab.shape))
    # the smoothing of a picture reaches two A-scans beyond the place of the change
    wholly_above = (
        ndimage.minimum_filter1d(in_superficial.astype(int), 5, mode="nearest") == 1
    )
    wholly_below = (
        ndimage.maximum_filter1d(in_superficial.astype(int), 5, mode="nearest") == 0
    )
    assert (wholly_above.sum(), wholly_below.sum()) == (43, 53)

    def along_the_vessel(slab: str) -> np.ndarray:
        """The picture of a slab along the vessel: the mean of the two lines of
        A-scans between which its axis runs."""
        picture = shot.clean[slab]
        return picture[49:51].mean(axis=0) if along_x else picture[:, 49:51].mean(axis=1)

    upper, lower, both = (along_the_vessel(slab) for slab in ("superficial", "deep", "all"))
    assert both.min() > 0.2
    assert upper[wholly_above].min() > 0.2 and not upper[wholly_below].any()
    assert lower[wholly_below].min() > 0.2 and not lower[wholly_above].any()


def test_the_measures_take_the_pictures_of_a_shot() -> None:
    """The pictures of a shot go to the measures under the names of their slabs, with
    the mask of the preset by its name. The level V that the measures read, the median
    grey of the cores of the wide vessels, is the unit of the picture: a wide vessel
    reads one V on average, and the median of its speckle lies a little under that."""
    device = PRESETS["angiovue_3mm"]
    lumens = [6.5, 6.5, 45.0, om.PLATEAU_LUMEN_UM, 6.5, 6.5, 55.0, 6.5]
    nodes, segments, meta, _ = om.parallel_vessels(lumens, device.field_mm, 10.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    um = pitch_um(device)
    valid = om.valid_mask(device.name, (device.export_pixels, device.export_pixels))
    in_v = {}

    for scan in (QUIET, Acquisition(background=0.0, tails=0.0, motion=0.0)):
        shot = acquire(made, 4, scan)
        pictures = {slab: picture.astype(np.float32) for slab, picture in shot.images.items()}
        read = om.measure_scan(pictures, um, valid)

        assert list(read) == list(shot.images) == list(device.slabs)
        assert {read[slab]["V"] for slab in read} == {read[om.SUPERFICIAL]["V"]}
        in_v[scan.speckle] = read[om.SUPERFICIAL]["V"] / 255.0 * shot.record["white"]
        # no vessel of the bench lies in the deep slab: its picture is black
        assert not shot.images["deep"].any() and read["deep"]["grey_p99"] == 0.0
    # without speckle the plateau is the signal of free flow, to a grey level of the
    # display
    assert in_v[0.0] == pytest.approx(1.0, abs=0.01)
    assert 0.94 < in_v[1.0] < 1.0


def test_the_measures_at_equal_length_take_the_pictures_of_a_shot() -> None:
    """The pictures of a shot go to the measures at equal length of line as they are,
    with the size of an exported pixel. The region in which a bed is measured is found
    on the superficial picture, under the mask of the preset, and serves every slab. A
    net of capillaries 120 um apart about a zone of 0.3 mm is read at the cut that
    leaves 15 mm of line per mm2. The slab that holds no vessel is black, and of a
    black picture nothing is read but its white."""
    device = PRESETS["angiovue_3mm"]
    made = scene.build_scene(*gate_network(), flat(FLAT_UM), device)
    shot = acquire(made, 4, Acquisition(background=0.0, tails=0.0, motion=0.0))
    um = 1000.0 * device.field_mm / device.export_pixels
    superficial = shot.images[om.SUPERFICIAL]
    valid = om.valid_mask(device.name, superficial.shape)

    region = oc.parafovea(superficial, um, valid)
    read = {slab: oc.continuity(picture, um, region) for slab, picture in shot.images.items()}

    # the region: the ring from 0.5 to 1.4 mm about the zone, which lies in the middle
    # of the field, under the mask of the preset and without the wide vessels
    rows, columns = np.nonzero(region)
    middle = (device.export_pixels - 1) / 2
    from_the_middle_mm = np.hypot(rows - middle, columns - middle) * um / 1000.0
    assert 0.48 < from_the_middle_mm.min() and from_the_middle_mm.max() < 1.42
    assert not (region & ~valid).any() and (~valid).any()
    wide = om.wide_vessels(superficial.astype(float), um, valid)
    assert wide is not None and wide["mask"].sum() > 5000
    assert not (wide["mask"] & region).any()
    ring_mm2 = math.pi * (1.4**2 - 0.5**2)
    assert 0.8 < region.sum() * um * um * 1e-6 / ring_mm2 < 0.9
    # every slab is read in it, by the names of the dictionary of the measures
    assert list(read) == list(shot.images) == list(device.slabs)
    assert all(list(numbers) == list(oc.QUANTITIES) for numbers in read.values())
    for slab in (om.SUPERFICIAL, "all"):
        numbers = read[slab]
        assert all(np.isfinite(value) for value in numbers.values()), slab
        assert numbers["W"] == np.percentile(shot.images[slab], 99.0)
        assert oc.LENGTH_CUTS[0] < numbers["cut"] < oc.LENGTH_CUTS[-1]
        assert numbers["line_mm_per_mm2"] == pytest.approx(oc.LINE_MM_PER_MM2, rel=0.06)
    # no vessel of the network lies in the deep slab
    assert not shot.images["deep"].any() and read["deep"]["W"] == 0.0
    assert all(np.isnan(value) for name, value in read["deep"].items() if name != "W")
    # these measures load nothing of the instrument either
    assert not [name for name in imports_of(Path(oc.__file__)) if ".octa." in name]


def test_a_picture_is_made_without_vivarium_and_without_the_growth_engine() -> None:
    """The instrument takes a network as tables. A process that has built a scene, drawn
    a scan and made its picture as the scan was drawn, with static noise, tails and
    displaced B-scans, has loaded no Vivarium, no component and nothing of the growth
    engine: of its package the exchange format alone, whose lists a scene checks a
    network against. So nothing of the instrument can read or advance the generator of
    an eye."""
    directory = Path(octa.__file__).parent
    assert all((directory / f"{module}.py").is_file() for module in OF_A_PICTURE)
    script = "\n".join(
        [
            "import dataclasses, importlib, sys",
            "import pandas as pd",
            f"for module in {OF_A_PICTURE!r}:",
            "    importlib.import_module('vivarium_eye_vessels.octa.' + module)",
            "from vivarium_eye_vessels.octa import acquire, presets, randomise",
            "from vivarium_eye_vessels.octa import scene, surfaces",
            "device = presets.preset(",
            "    'plex_3mm', field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100",
            ")",
            "nodes = pd.DataFrame({'x': [-0.2, 0.2], 'y': [0.0, 0.1], 'depth': [0.04, 0.05]})",
            "piece = {'a': 0, 'b': 1, 'radius': 0.01, 'kind': 1, 'bed': 1}",
            f"piece['role'] = {interchange.TREE_ROLES[0]}",
            "piece.update({'speed': 2.0, 'strand': -1, 'tree_segment': 0})",
            "segments = pd.DataFrame([piece])",
            "field = {'centre': [0.0, 0.0], 'side': 1.0, 'margin': 0.4}",
            "meta = {'format_version': 1, 'seed': 3, 'field': field, 'anat': {}}",
            "meta['avascular_zone'] = {'outline_mm': None}",
            "flat = surfaces.flat(dict(scene.FLAT_DEPTHS_UM))",
            "made = scene.build_scene(nodes, segments, meta, flat, device)",
            "assert made.cell(8).cover.any() and made.pieces.weight[0] > 0.99",
            "scan = randomise.draw(made.preset, 7, 1.0, 'clinic')",
            "randomise.generator(7, 'speckle', 0, 1008).random(3)",
            "shot = acquire.acquire(made, 7, scan)",
            "assert shot.record['acquisition'] == dataclasses.asdict(scan)",
            "assert shot.images['superficial'].max() > 100",
            "assert shot.images['deep'].any() and shot.record['replica']['deep'].any()",
            "assert (shot.record['displacement_um'] > 0).any()",
            "loaded = sorted(name for name in sys.modules if 'vivarium' in name)",
            "print('\\n'.join(loaded))",
        ]
    )

    loaded = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.split()

    package = "vivarium_eye_vessels"
    assert set(loaded) == {
        package,
        f"{package}.octa",
        *(f"{package}.octa.{module}" for module in OF_A_PICTURE),
        f"{package}.retina",
        f"{package}.retina.interchange",
    }


# ----------------------------------------------------------------------------
# the labels of a shot
# ----------------------------------------------------------------------------
def a_row_of_a_scans(device: Preset, row: int) -> float:
    """The y, in mm, of the centres of the A-scans of a row of a picture of a preset
    about the origin."""
    return device.field_mm / 2 - (row + 0.5) * pitch_um(device) / 1000.0


def test_the_labels_take_every_shot_that_the_acquisition_makes() -> None:
    """The acquisition has a step for every setting of a scan and takes every scan, and
    the labels follow every one of them by the record of its shot: the nominal scan of
    a device, with its motion, that scan changed in each of its settings alone, a blink
    and more motion among them, the scan without motion, and the scans that the
    randomiser draws, as they are drawn. Every shot has the same labels by their names,
    on the grid of its picture, and where the eye moved or a blink took a B-scan the
    labels say so as the record does. A table of settings that the labels cannot
    follow, which they had while they refused a scan with motion, is gone."""
    assert not hasattr(lb, "_WITHOUT_A_STEP")
    # a number that the labels and the acquisition each hold, because the labels read
    # the cells under the beam as the acquisition reads them; the widest filter that
    # either takes is one number, which both have from the composition; and how far
    # the filter of a beam reaches is asked of the step that lays the beam
    assert lb._LEAST_LUMEN == chain._LEAST_LUMEN
    assert lb._MOST_SIGMA_PX is chain._MOST_SIGMA_PX is compose._MOST_SIGMA_PX
    assert lb.ends_of_filter is chain.ends_of_filter and "ends_of_filter" in PUBLIC["acquire"]
    assert (lb.FINE_PER_A_SCAN, lb.A_SCANS_BEYOND) == (FINE_PER_A_SCAN, A_SCANS_BEYOND)

    device = small_pattern("triton_3mm")
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, 30)), 0.0, 6.5, 55.0),
            vessel((0.1, 0.0), 80.0, 40.0, 45.0, kind=interchange.ARTERY),
            vessel((0.0, a_row_of_a_scans(device, 70)), 0.0, 6.5, 150.0, bed=3),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    nominal = Acquisition()
    changed = {
        "signal": -0.1,
        "display_gain": 1.1,
        "black_shift": 0.05,
        "speckle": 1.2,
        "background": 0.5,
        "defocus_um": 6.0,
        "tilt": 0.2,
        "tilt_angle": 1.0,
        "vignette": 0.1,
        "floaters": 1,
        "blinks": 1,
        "motion": 3.0,
        "tails": 0.5,
        "processing": 0.5,
    }
    assert list(changed) == [field.name for field in dataclasses.fields(Acquisition)]
    scans = [nominal, Acquisition(motion=0.0)]
    for setting, value in changed.items():
        assert getattr(nominal, setting) != value, setting
        scans.append(dataclasses.replace(nominal, **{setting: value}))
    scans += [draw(device, seed, 1.0, "clinic") for seed in range(3)]
    names: list[str] = []
    displaced, with_a_blink = 0, 0
    for scan in scans:
        # the acquisition takes every one of them, and so do the labels
        shot = acquire(made, 5, scan)
        found = lb.labels(made, shot)
        names = names or list(found)
        assert list(found) == names and set(lb.POLICIES) <= set(found)
        assert all(label.shape == shot_shape(device) for label in found.values())
        # the wide vessel is drawn in every one of them
        assert found["visible_superficial"].sum() > 300 and found["policy_large"].any()
        # and what moved is in the labels as it is in the record
        record = shot.record
        for label, entry in (("displacement_um", "displacement_um"), ("blink", "blink")):
            assert np.array_equal(found[label], record[entry]), label
        displaced += bool(record["displacement_um"].any())
        with_a_blink += bool(record["blink"].any())
        assert bool(record["blink"].any()) == (scan.blinks > 0)
    assert len(scans) == 19 and displaced >= 10 and with_a_blink >= 1
    assert not lb.labels(made, acquire(made, 5, scans[1]))["displacement_um"].any()


def read_through(fine_map: np.ndarray, shift: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A map of the fine pixels of a field as the A-scans of one volume read it, by the
    one convention of a displacement: an A-scan with the shift (sx, sy) reads sx fine
    columns to the right of its place and sy fine rows above it, and each of its sixteen
    fine pixels with it. Also the fine pixels that read inside the field."""
    side = fine_map.shape[0]
    rows, columns = np.indices((side, side))
    of_a_scan = np.ones((FINE_PER_A_SCAN, FINE_PER_A_SCAN), dtype=np.int64)
    at_row = rows - np.kron(shift[..., 1], of_a_scan)
    at_column = columns + np.kron(shift[..., 0], of_a_scan)
    inside = (at_row >= 0) & (at_row < side) & (at_column >= 0) & (at_column < side)
    return fine_map[np.clip(at_row, 0, side - 1), np.clip(at_column, 0, side - 1)], inside


@pytest.mark.parametrize("name", list(PRESETS))
def test_the_labels_of_a_drawn_scan_lie_where_each_of_its_a_scans_read(name: str) -> None:
    """The whole way of a scan with motion, on every preset: the randomiser draws its
    settings, the acquisition takes it with the motion of its seed and writes into the
    record of the shot what moved, and the labels are made of the scene and of that
    record. Held with two scans of healthy eyes, of those that the randomiser draws for
    twelve seeds the one with the most motion and the first with a blink. Each has a
    picture of every slab of its preset and its labels on the grid of the pictures, and
    the labels of where the scan left its marks are the maps of its record. A label that
    is a function of the place, the lumen of a slab, of a kind and of a bed, is fine
    pixel by fine pixel the label of the same scan without motion at the place that the
    A-scan read by the shifts of the record, and on a device with two volumes the mean
    of what the two read: under the flat layers of these tests that holds for the lumen
    of a slab as well. Where A-scans were displaced, the label of the scan without
    motion does not lie on that of the scan."""
    device = small_pattern(name)
    made = scene.build_scene(*little_eye(), flat(FLAT_UM), device)
    drawn = [(seed, draw(device, seed, 1.0, "healthy")) for seed in range(12)]
    restless = max(drawn, key=lambda one: one[1].motion)
    with_a_blink = next(one for one in drawn if one[1].blinks > 0)
    assert restless[1].motion > 2.0 and restless[0] != with_a_blink[0]
    fine_side = FINE_PER_A_SCAN * device.a_scans
    of_the_record = {
        "displacement_um": "displacement_um",
        "doubling_um": "doubling_um",
        "blink": "blink",
        "dark_lines": "line_gain",
        "bright_lines": "rise",
        "reflectance_log10": "reflectance_log10",
    }
    displaced = 0
    for seed, scan in (restless, with_a_blink):
        shot = acquire(made, seed, scan)
        record = shot.record
        assert record["acquisition"] == dataclasses.asdict(scan), (name, seed)
        assert list(shot.images) == list(device.slabs)
        found = lb.labels(made, shot, fine=True)
        assert set(lb.POLICIES) <= set(found)
        for label, array in found.items():
            on_fine_grid = label.endswith("_fine")
            shape = (fine_side, fine_side) if on_fine_grid else shot_shape(device)
            assert array.shape == shape, label
        # where the scan left its marks, the labels say what its record says
        for label, entry in of_the_record.items():
            assert np.array_equal(found[label], record[entry]), (seed, label)
        for slab in device.slabs:
            for mask in ("replica", "replica_left", "removed_flow"):
                assert np.array_equal(found[f"{mask}_{slab}"], record[mask][slab]), (
                    mask,
                    slab,
                )
        assert bool(found["blink"].any()) == (scan.blinks > 0)

        shifts = [of_volume["shift_px"] for of_volume in record["volumes"]]
        moved = np.logical_or.reduce([(shift != 0).any(axis=-1) for shift in shifts])
        assert np.array_equal(found["displacement_um"] > 0, moved)
        displaced += int(moved.sum())
        # the same scan of an eye that holds still
        still = acquire(made, seed, dataclasses.replace(scan, motion=0.0, blinks=0))
        of_still = lb.labels(made, still, fine=True, policies=False)
        assert not of_still["displacement_um"].any() and not of_still["blink"].any()
        of_a_place = [
            label
            for label in found
            if label.endswith("_fine") and label.startswith(("lumen_", "bed_", "no_flow"))
        ]
        assert len(of_a_place) == len(device.slabs) + 9
        beside = 0
        for label in of_a_place:
            through = [read_through(of_still[label], shift) for shift in shifts]
            inside = np.logical_and.reduce([within for _, within in through])
            read = sum(there.astype(np.float64) for there, _ in through) / len(through)
            assert np.allclose(found[label][inside], read[inside], rtol=0.0, atol=1e-6), (
                seed,
                label,
            )
            beside += not np.array_equal(found[label], of_still[label])
        assert beside >= 7 if moved.any() else beside == 0, (seed, beside)
    assert displaced >= 1000


@pytest.mark.parametrize("name", ["angiovue_3mm", "triton_3mm", "plex_3mm"])
def test_the_labels_draw_a_vessel_where_it_stands_above_the_noise_of_the_pictures(
    name: str,
) -> None:
    """The level that hides a vessel in a scan is that of its static noise: the labels
    ask the composition for the level that the noise of a place stays below in 97.5 of
    100 scans, in units of V, for the background and the reflectance of the scan. Here
    it is held against the pictures themselves. A wide vessel and a capillary lie along
    rows of A-scans, in a preset that does not smooth, so that the ridge of the quiet
    picture is the ridge that the labels expect. The level of the pictures is read
    where no vessel lies, over some scans. The background at which that level reaches
    the ridge of a vessel is the background at which the vessel leaves the label, to a
    twentieth: in the superficial slab, whose noise is that of the inner zone, and in
    the slab of both zones, which has the higher of their two levels and a flow gain of
    its own. A scan with a weaker signal has less noise, by the line of the
    composition, and shows the vessel again. The wide vessel is asked in scans with
    speckle, whose pictures have another unit, and the capillary in scans without."""
    device = dataclasses.replace(small_pattern(name), smooth_px=0.0)
    rows = {"wide": 70, "thin": 25}
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, rows["thin"])), 0.0, 6.5, 55.0),
            vessel(
                (0.0, a_row_of_a_scans(device, rows["wide"])),
                0.0,
                40.0,
                45.0,
                kind=interchange.ARTERY,
            ),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    quiet = acquire(made, 0, QUIET)
    away = np.ones(shot_shape(device), dtype=bool)
    away[rows["thin"] - 6 : rows["thin"] + 7] = away[
        rows["wide"] - 10 : rows["wide"] + 11
    ] = False
    noise: dict[str, list[np.ndarray]] = {slab: [] for slab in (om.SUPERFICIAL, "deep")}
    for seed in range(1, 7):
        shot = acquire(made, seed, Acquisition(tails=0.0, motion=0.0))
        assert shot.record["plateau_gain"] > 1.2
        for slab, values in noise.items():
            values.append(shot.linear[slab][away].astype(np.float64))
    of_zone = {
        slab: float(np.percentile(np.concatenate(noise[slab]), 97.5)) for slab in noise
    }
    assert 0.15 < min(of_zone.values()) < max(of_zone.values()) < 0.35
    # a slab of one zone has the level of that zone, and the slab of both the higher one
    level = {om.SUPERFICIAL: of_zone[om.SUPERFICIAL], "all": max(of_zone.values())}

    for slab, of_pictures in level.items():
        for vessel_name, speckle in (("wide", 1.0), ("thin", 0.0)):
            along = (rows[vessel_name], slice(20, 80))
            ridge = quiet.linear[slab][along].astype(np.float64)
            assert np.ptp(ridge) < 1e-6 and ridge[0] > (0.9 if vessel_name == "wide" else 0.6)
            reaches_the_ridge = float(ridge[0]) / of_pictures

            def drawn(background: float, signal: float = 0.0) -> np.ndarray:
                scan = Acquisition(
                    signal=signal,
                    speckle=speckle,
                    background=background,
                    tails=0.0,
                    motion=0.0,
                )
                found = lb.labels(made, acquire(made, 3, scan), [slab], policies=False)
                return found[f"visible_{slab}"]

            case = (name, slab, vessel_name)
            assert drawn(0.95 * reaches_the_ridge)[along].all(), case
            hidden = drawn(1.05 * reaches_the_ridge)
            near = slice(rows[vessel_name] - 3, rows[vessel_name] + 4)
            assert not hidden[near].any(), case
            # a tenth of a decade less signal: 0.7836 of the noise
            assert drawn(1.05 * reaches_the_ridge, signal=-0.1)[along].all(), case
            assert not drawn(1.05 * reaches_the_ridge / 0.7836, signal=-0.1)[near].any(), case


@pytest.mark.parametrize("rise_um, loss", [(0.0, 0.0), (37.5, 0.0), (0.0, 0.6)])
def test_the_labels_drop_a_vessel_where_the_removal_takes_its_flow(
    rise_um: float, loss: float
) -> None:
    """In a slab from which the device removes projections the composition keeps the
    flow that stands out from what is left of the tail above it, and marks in the record
    of the shot where it took flow away. The labels ask the same of the values that they
    expect, with the weight of the tail that the composition gives them: one number, or
    by the calibre of the vessel above. A deep capillary lies right under a vessel of
    20 um and another alone, along rows of A-scans, in a preset that does not smooth and
    in scans without speckle, so that a picture is what the labels expect. The tails
    setting up to which the flow of the capillary stands out is read from two pictures:
    of the flow alone, and of the tail alone. Where the slab loses a share of its flow to the
    removal, that is the flow less the share, by the picture of the vessel above, and the
    capillary goes at weaker tails. Just below that setting the record marks no flow as
    removed and the capillary is in the label of the deep slab; just above it the
    record marks its whole course and the label has dropped it. The capillary that lies
    alone is drawn in both."""
    device = dataclasses.replace(
        small_pattern("angiovue_3mm"),
        smooth_px=0.0,
        tail_by_calibre_um=rise_um,
        removal_loss=loss,
    )
    rule = device.slabs["deep"]
    assert rule.removal and rule.gain > 0
    tail_alone = dataclasses.replace(
        device,
        slabs={**device.slabs, "deep": dataclasses.replace(rule, gain=0.0, removal=False)},
    )
    under, lone = (35, slice(20, 80)), (80, slice(20, 80))
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, under[0])), 0.0, 20.0, 40.0),
            vessel((0.0, a_row_of_a_scans(device, under[0])), 0.0, 6.5, 150.0, bed=3),
            vessel((0.0, a_row_of_a_scans(device, lone[0])), 0.0, 6.5, 150.0, bed=3),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    of_tail = scene.build_scene(*tables, flat(FLAT_UM), tail_alone)
    scan = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    without_tails = dataclasses.replace(scan, tails=0.0)

    flow = acquire(made, 1, without_tails, ["deep"]).linear["deep"] / rule.gain
    tail = acquire(of_tail, 1, scan, ["deep"]).linear["deep"].astype(np.float64)
    assert np.ptp(flow[under]) < 1e-6 and flow[under][0] == pytest.approx(flow[lone][0])
    assert np.ptp(tail[under]) < 1e-6 and tail[under][0] > 0.3 and not tail[lone].any()
    weight = compose.tail_weights(made, "deep")
    if rise_um:
        assert isinstance(weight, np.ndarray) and 0.3 < weight[under].max() < 0.5
    else:
        assert weight == device.tail_weight
    above = acquire(made, 1, scan, ["superficial"]).linear["superficial"][under][0]
    left = 1.0 - loss * min(float(above), 1.0)
    stands_out_up_to = float(
        left * flow[under][0] / (device.removal_residue * tail[under][0])
    )
    assert (0.8 if loss else 2.0) < stands_out_up_to < (1.5 if loss else 4.0)

    labels_of = {}
    for tails in (0.0, 0.98 * stands_out_up_to, 1.02 * stands_out_up_to):
        shot = acquire(made, 1, dataclasses.replace(scan, tails=tails))
        found = lb.labels(made, shot, policies=False)
        drawn, removed = found["visible_deep"], shot.record["removed_flow"]["deep"]
        labels_of[tails] = found
        assert drawn[lone].all() and not removed[lone].any(), tails
        if tails < stands_out_up_to:
            assert drawn[under].all() and not removed.any(), tails
            assert not shot.record["replica_left"]["deep"][under].any()
        else:
            assert not drawn[under[0] - 3 : under[0] + 4].any() and removed[under].all()
            assert shot.record["replica_left"]["deep"][under].all()
        # the vessel above is in the label of its own slab whatever its tail does
        assert found["visible_superficial"][under].all()
    # the tails of a scan change what a picture shows of a vessel, not where its lumen is
    for name in ("lumen_deep", "centreline_deep", "calibre", "zone_deep"):
        assert np.array_equal(
            labels_of[0.0][name], labels_of[1.02 * stands_out_up_to][name]
        ), name


@pytest.mark.parametrize("name", ["angiovue_3mm", "plex_3mm"])
@pytest.mark.parametrize("flow", [1.0, 0.6])
def test_the_labels_expect_of_a_slab_what_the_removal_leaves_of_it(
    name: str, flow: float
) -> None:
    """Where a slab loses a share of its flow to the removal of projections, the labels ask
    the composition how much, by the value that they expect of the vessels above. A deep
    vessel runs along a column under a wider one that lies along a row, in a preset that sees
    both and does not smooth, and in scans without speckle and without noise, so that a
    picture is what the labels expect. Read from the pictures, what is left of the deep
    vessel where the two cross is 1 - 0.5 x a of what it shows elsewhere, a the value of the
    vessel above: half of it under one with its full flow, and some 0.7 of it under one whose
    blood is so slow that it shows about 0.6 of that. In a scan whose black lies so that one
    grey level above it is 3 % below that value, the crossing is in the label of the slab,
    and where it is 3 % above it the crossing is not; the rest of the vessel is in both."""
    device = dataclasses.replace(
        small_pattern(name),
        smooth_px=0.0,
        looks_max=40.0,
        removal_loss=0.5,
    )
    assert device.slabs["deep"].removal
    speed = math.nan
    if flow < 1.0:
        by_speed = device.flow_alpha_per_ms * device.interscan_ms / device.flow_v_ref
        speed = -math.log(1.0 - flow) / by_speed
    row, column, elsewhere = 35, 60, 70
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, row)), 0.0, 40.0, 50.0, speed=speed),
            vessel((-a_row_of_a_scans(device, column), 0.0), 90.0, 20.0, 170.0, bed=3),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    scan = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    shot = acquire(made, 1, scan)
    picture, above = shot.linear["deep"], float(shot.linear["superficial"][row, column])
    at_the_crossing = float(picture[row, column])
    share_left = at_the_crossing / float(picture[elsewhere, column])
    assert above == pytest.approx(flow, abs=0.05)
    assert share_left == pytest.approx(1.0 - 0.5 * above, abs=0.005)
    for share, shows in ((0.97, True), (1.03, False)):
        black = (255.0 * share * at_the_crossing - device.display.white) / 254.0
        settings = dataclasses.replace(scan, black_shift=black - device.display.black)
        shot = acquire(made, 1, settings)
        found = lb.labels(made, shot, ["deep"], policies=False)["visible_deep"]
        assert found[row, column] == shows, share
        assert found[elsewhere, column], share


def test_the_labels_of_a_shot_lie_where_its_picture_lies() -> None:
    """Three vessels that no turn and no mirror of the field takes into each other. What
    a grader would draw of a scan without speckle is where its picture is bright, the
    lumen and the lines are where the picture has its ridges, and a label that is
    turned or mirrored is somewhere else."""
    device = preset("angiovue_3mm", field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100)
    tables = network(
        [
            vessel((0.2, 0.3), 20.0, 30.0, 45.0, kind=interchange.ARTERY),
            vessel((-0.3, -0.1), 75.0, 7.0, 50.0),
            vessel((0.1, -0.35), 110.0, 38.0, 50.0, kind=interchange.ARTERY),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    shot = acquire(made, 0, QUIET)

    found = lb.labels(made, shot)

    picture = shot.linear["superficial"]
    bright = picture >= 0.3

    def dice(one: np.ndarray, other: np.ndarray) -> float:
        return 2.0 * float((one & other).sum()) / float(one.sum() + other.sum())

    drawn = found["visible_superficial"]
    assert drawn.sum() > 800 and dice(drawn, bright) > 0.9
    for moved in (drawn.T, drawn[::-1], drawn[:, ::-1], drawn[::-1, ::-1], drawn.T[::-1]):
        assert dice(moved, bright) < 0.5
    # the lumen lies under the bright pixels and the lines on the ridges
    assert (found["lumen_superficial"][picture >= 0.6] > 0).mean() > 0.97
    on_line = found["centreline_superficial"] > 0
    assert on_line.sum() > 250 and (picture[on_line] >= 0.3).mean() > 0.97
    assert not (found["policy_thin"] & ~on_line).any() and found["policy_thin"].sum() > 250
    # and a pixel of a wide vessel has its kind
    kinds = found["visible_kind_superficial"]
    assert set(np.unique(kinds).tolist()) == {0, interchange.ARTERY, interchange.CAPILLARY}
    wide = found["calibre"] >= 30.0
    assert (kinds[wide & drawn] == interchange.ARTERY).all() and (wide & drawn).sum() > 400


def test_the_measures_read_the_labels_of_a_policy() -> None:
    """A label of the instrument is measured as the labels of a public data set are,
    by one function of the measures. A label of strokes of 3.57 pixels reads a little
    narrower, as every stroke does by the count of its skeleton; a label of lines has
    the length of its vessels, as the count of a digital line gives it; and the labels
    of the policies stand in the order of the amounts that the public sets have."""
    device = preset("angiovue_3mm", field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100)
    um = pitch_um(device)
    lumens = [40.0, 6.5, 40.0, 6.5, 40.0]
    nodes, segments, meta, _ = om.parallel_vessels(lumens, device.field_mm, 10.0, 45.0)
    made = scene.build_scene(nodes, segments, meta, flat(FLAT_UM), device)
    found = lb.labels(
        made, acquire(made, 0, Acquisition(background=0.0, tails=0.0, motion=0.0))
    )

    w0_um, a, margin_px = lb.POLICIES["policy_large"].stroke
    stroke_px = math.hypot(w0_um, a * 40.0) / um - margin_px
    large = om.label_measures(found["policy_large"], um)
    assert stroke_px == pytest.approx(3.57, abs=0.005)
    assert 0.9 * stroke_px < large["width_px"] < 1.0 * stroke_px
    # five vessels cross a field of 1 mm at 10 degrees: 5.08 mm of line in 1 mm2
    true_mm = len(lumens) * device.field_mm / math.cos(math.radians(10.0))
    thin = om.label_measures(found["policy_thin"], um, lines=True)
    assert 0.97 * true_mm < thin["length_mm_per_mm2"] < 1.09 * true_mm
    assert large["length_mm_per_mm2"] == pytest.approx(0.6 * true_mm, rel=0.06)
    # every policy of the table gives the measures a mask of the picture
    fractions = {}
    for name, record in lb.POLICIES.items():
        mask = found[name]
        assert mask.dtype == bool and mask.shape == shot_shape(device), name
        fractions[name] = om.label_measures(mask, um, lines=record.draw == "line")["fraction"]
    # lines mark less than footprints, whichever vessels they are of
    of_lines = fractions["policy_thin"]
    assert min(fractions["policy_all"], fractions["policy_thick"]) > of_lines > 0
    assert fractions["policy_deep"] == 0.0


def shot_shape(device: Preset) -> tuple[int, int]:
    """The shape of an exported picture of a preset."""
    return (device.export_pixels, device.export_pixels)


def test_every_preset_has_the_slabs_of_the_policies() -> None:
    """The start values of the policies are for the pictures of three slabs, which every
    preset has under these names: a call for all pictures of a preset gives the label
    of every policy of the table."""
    of_the_policies = {record.slab for record in lb.POLICIES.values()}
    assert of_the_policies == {om.SUPERFICIAL, "deep", "all"}
    for name, device in PRESETS.items():
        assert of_the_policies <= set(device.slabs), name
        for record in lb.POLICIES.values():
            assert set(record.add) <= set(lb.POLICIES), name
    # and the dictionary of the labels names a label by its slab: every name that a
    # slab of a preset gives is a word of its own
    patterns = [pattern for pattern in lb.LABELS if "<slab>" in pattern]
    assert len(patterns) == 9
    for device in PRESETS.values():
        names = [
            pattern.replace("<slab>", slab) for pattern in patterns for slab in device.slabs
        ]
        assert len(set(names)) == len(names) and not set(names) & set(lb.POLICIES)


def test_the_labels_are_made_without_vivarium_and_without_the_growth_engine() -> None:
    """As a picture is: a process that has loaded the modules of a picture and of the
    labels, every one of the two lists, and has made the labels of a shot with static
    noise, tails, displaced B-scans and a blink, has loaded the exchange format beside
    them and nothing else of the package."""
    of_both = (*OF_A_PICTURE, *OF_THE_LABELS)
    script = "\n".join(
        [
            "import importlib, sys",
            "import pandas as pd",
            f"for module in {of_both!r}:",
            "    importlib.import_module('vivarium_eye_vessels.octa.' + module)",
            "from vivarium_eye_vessels.octa import acquire, labels, presets, randomise",
            "from vivarium_eye_vessels.octa import scene, surfaces",
            "device = presets.preset(",
            "    'plex_3mm', field_mm=1.0, a_scans=100, b_scans=100, export_pixels=100",
            ")",
            "nodes = pd.DataFrame({'x': [-0.2, 0.2], 'y': [0.0, 0.1], 'depth': [0.04, 0.05]})",
            "piece = {'a': 0, 'b': 1, 'radius': 0.01, 'kind': 1, 'bed': 1}",
            f"piece['role'] = {interchange.TREE_ROLES[0]}",
            "piece.update({'speed': 2.0, 'strand': -1, 'tree_segment': 0})",
            "segments = pd.DataFrame([piece])",
            "field = {'centre': [0.0, 0.0], 'side': 1.0, 'margin': 0.4}",
            "meta = {'format_version': 1, 'seed': 3, 'field': field, 'anat': {}}",
            "meta['avascular_zone'] = {'outline_mm': None}",
            "flat = surfaces.flat(dict(scene.FLAT_DEPTHS_UM))",
            "made = scene.build_scene(nodes, segments, meta, flat, device)",
            "with_motion = randomise.Acquisition(motion=3.0, blinks=1)",
            "shot = acquire.acquire(made, 7, with_motion)",
            "noisy = (shot.images['deep'] > 0).mean() > 0.5",
            "assert noisy and shot.record['replica']['deep'].any()",
            "assert (shot.record['displacement_um'] > 0).any()",
            "found = labels.labels(made, shot)",
            "assert found['blink'].any() and (found['displacement_um'] > 0).any()",
            "assert found['policy_large'].sum() > 50 and found['visible_all'].sum() > 50",
            "assert not found['zone_superficial'].any()",
            "loaded = sorted(name for name in sys.modules if 'vivarium' in name)",
            "print('\\n'.join(loaded))",
        ]
    )

    loaded = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.split()

    package = "vivarium_eye_vessels"
    assert set(loaded) == {
        package,
        f"{package}.octa",
        *(f"{package}.octa.{module}" for module in (*OF_A_PICTURE, *OF_THE_LABELS)),
        f"{package}.retina",
        f"{package}.retina.interchange",
    }


# ----------------------------------------------------------------------------
# the truth in depth and the measures of the capillary beds: one rule in two places
# ----------------------------------------------------------------------------
def test_the_truth_and_the_measures_of_the_beds_count_lumens_through_lumens_alike() -> None:
    """Where two lumens lie through each other, a drawing has one lumen, as at a
    junction, so the truth in depth counts them on the graph of a network: the pairs of
    pieces without a node in common that cross at one depth, and the length of the
    vessels that are not drawn inside the lumen of a drawn one. Those are the two counts
    with which the measures of the capillary beds read a network for their report. The
    truth has the rule as code of its own, because the instrument loads nothing of the
    validation package, and counts over the field that it is given, where the measures
    count over the field of the network. On a network whose field is that of the truth
    the two give the same numbers, and they hold the lengths and the lumens of the
    rule alike. The eye is that of the helpers: meshes of four beds whose lines cross
    without a node, and five drawn vessels through which they pass."""
    assert truth._PART_MM == capillary_anatomy._PART == truth.INSIDE_PART_UM / 1000.0
    assert truth._CROSSING_PART_MM == capillary_anatomy._CROSSING_PART
    of_the_measures = capillary_anatomy._HOST_CLASSES
    assert [low for low, _ in of_the_measures[1:]] == list(truth._HOST_LUMENS_UM)
    assert [high for _, high in of_the_measures[:-1]] == list(truth._HOST_LUMENS_UM)
    assert (truth.FIRST_STRETCH_RADII, truth.FIRST_STRETCH_UM) == (1.2, 5.0)
    of_the_rule = inspect.getsource(capillary_anatomy.inside_drawn_lumens)
    assert "(along > 1.2 * radius + 0.005)" in of_the_rule and "limit=0.5" in of_the_rule
    assert truth._FIRST_STRETCH_MM == 0.005 and truth._FOLLOWED_MM == 0.5

    nodes, segments, meta, grid = eye_in_depth()
    held = meta["field"]["side"] / 2 + meta["field"]["margin"]
    counted = []
    for centre, side in (((0.0, 0.0), 1.0), ((0.0, 0.0), 0.5), ((0.125, -0.0625), 0.5)):
        of_truth = truth.through_each_other(nodes, segments, meta, centre, side)

        # the same network as one of that field, for the measures
        margin = held - side / 2 - max(abs(centre[0]), abs(centre[1]))
        field = {**meta["field"], "centre": list(centre), "side": side, "margin": margin}
        net = capillary_anatomy.network(nodes, segments, {**meta, "field": field}, grid)
        pairs = capillary_anatomy.crossings_without_a_junction(net)["at_one_depth"]
        inside = capillary_anatomy.inside_drawn_lumens(net)

        assert of_truth["pairs_through_each_other"] == int(pairs.sum()), (centre, side)
        assert of_truth["length_mm_in_drawn_lumen"] == pytest.approx(
            inside["made_mm"], rel=1e-9
        ), (centre, side)
        counted.append(tuple(of_truth.values()))
    # the eye has faults of both kinds, and a smaller field has fewer of them
    assert counted[0][0] > counted[1][0] > 50 and counted[0][1] > counted[1][1] > 0.5
    assert counted[2] != counted[1]
    # and the truth loads nothing of the measures: the rule stands in it a second time
    assert not [name for name in imports_of(Path(truth.__file__)) if ".vnv" in name]


# ----------------------------------------------------------------------------
# a data set: the labels of a shot as a file, and the scans that it can hold
# ----------------------------------------------------------------------------
def test_the_data_dictionary_of_a_data_set_describes_every_label_of_a_shot() -> None:
    """A data set writes the labels of a shot as the arrays of one file and describes
    that file from the table of the labels. For the slabs and the policies of a shot
    the entries of the table give the names of the arrays that the labels return, each
    once, each with the type of its array; and a label is there a second time on the
    fine grid exactly where its entry says so. A truth value is the one type that a
    file holds as another: as bytes."""
    device = small_pattern("plex_3mm")
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, 30)), 0.0, 6.5, 55.0),
            vessel((0.1, 0.0), 80.0, 40.0, 45.0, kind=interchange.ARTERY),
            vessel((0.0, a_row_of_a_scans(device, 70)), 0.0, 6.5, 150.0, bed=3),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    shot = acquire(made, 5, Acquisition(motion=0.0))
    records = {
        name: ds._plain(dataclasses.asdict(record)) for name, record in lb.POLICIES.items()
    }

    found = lb.labels(made, shot, fine=True)
    described = ds._labels_described(list(device.slabs), records)

    assert list(device.slabs) == ["superficial", "deep", "all", "retina"]
    on_picture = [name for name in found if not name.endswith("_fine")]
    assert sorted(on_picture) == sorted(described) and len(on_picture) == len(described) == 59
    for name, entry in described.items():
        assert found[name].dtype.name == entry["dtype"], name
        assert ds._stored_as(entry) == (
            "uint8" if entry["dtype"] == "bool" else entry["dtype"]
        )
        assert (f"{name}_fine" in found) == (entry["fine"] == "yes"), name
        if entry["fine"] == "yes":
            assert found[f"{name}_fine"].dtype.name == entry["dtype"], name
    # the labels of the policies are described by their own entries of the table, and a
    # record that is not the table's by the entry of a policy under a name of its own
    assert all(described[name] == lb.LABELS[name] for name in lb.POLICIES)
    other = {**records["policy_thin"], "level": 3.0, "tag": "mine"}
    of_others = ds._labels_described(["superficial"], {"policy_thin": other, "mine": other})
    assert of_others["policy_thin"] == of_others["mine"] != lb.LABELS["policy_thin"]
    assert of_others["mine"]["definition"] == lb.LABELS["<policy>"]["definition"]
    # a slab that is not rendered has no label: the dictionary of such a scan is shorter
    assert len(ds._labels_described(["superficial"], {})) == 59 - 5 - 3 * 9


def test_a_data_set_renders_every_scan_as_the_randomiser_draws_it() -> None:
    """The acquisition has a step for every setting of a scan, and the labels follow
    every one. So a data set leaves no setting out of a scan: it has no table of
    settings to put at the value at which a step does nothing, and reads none from
    the labels. A scan that the randomiser draws with its motion, and one that it
    draws with a blink, is taken by the acquisition and by the labels as it is drawn.
    The entry of a run and the column of a row that name the settings which were not
    rendered are parts of the format of a data set: they stay, and are empty."""
    assert not hasattr(lb, "_WITHOUT_A_STEP")
    assert not hasattr(ds, "_settings_without_a_step")
    assert "not_rendered" not in {field.name for field in dataclasses.fields(ds._Run)}
    columns = [column.name for column in ds.TABLES["scans.parquet"][1]]
    assert "settings_not_rendered" in columns

    device = small_pattern("angiovue_3mm")
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, 30)), 0.0, 6.5, 55.0),
            vessel((0.1, 0.0), 80.0, 40.0, 45.0, kind=interchange.ARTERY),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    with_a_blink = next(
        scan for scan in (draw(device, seed) for seed in range(200)) if scan.blinks
    )
    for scan in (draw(device, 0), with_a_blink):
        assert scan.motion > 0
        as_drawn = acquire(made, 3, scan)
        assert as_drawn.record["acquisition"] == dataclasses.asdict(scan)
        found = lb.labels(made, as_drawn, policies=False)
        assert found["visible_superficial"].sum() > 300
        assert found["blink"].any() == (scan.blinks > 0)
        assert np.array_equal(found["displacement_um"], as_drawn.record["displacement_um"])


@pytest.mark.parametrize(
    "of_a_scan",
    [{}, {"speckle_across": 0.4, "sharpness": A_SHARPNESS}],
    ids=["as it is", "with a speckle across the B-scans and a sharpness"],
)
def test_each_step_of_a_scan_asks_a_scene_to_keep_its_own_and_nothing_else(
    monkeypatch: pytest.MonkeyPatch, of_a_scan: dict[str, Any]
) -> None:
    """A run of a data set takes a scan in three steps that ask a scene to keep
    something for the beam of the scan: the acquisition, what the scan could show in
    depth, and the labels. It reads what the scan could show before the labels, and
    has a scene that keeps much let go of everything between the two and after them:
    that order is held where a run is made (``tests/test_octa_dataset.py``), and the
    steps are taken by hand here. It makes nothing twice only as long as each step
    asks for its own: the acquisition has the scene keep the cells of every volume at
    the A-scans, and they are all that the scene keeps for beams when the acquisition
    is done, which is the size by which a run decides; what the scan could show reads
    those cells and has nothing kept; and the labels have their own maps kept and
    never ask for the cells, so they are made of a scene that has let go as of one
    that has not. The speckle, alike between B-scans or not, and the sharpness of a scan
    are the scan's own: with a device that has both a scene is asked for the same and
    keeps nothing of either."""
    device = dataclasses.replace(small_pattern("angiovue_6mm_hd"), **of_a_scan)
    tables = network(
        [
            vessel((0.0, a_row_of_a_scans(device, 30)), 0.0, 6.5, 55.0),
            vessel((0.1, 0.0), 80.0, 40.0, 45.0, kind=interchange.ARTERY),
            vessel((0.0, a_row_of_a_scans(device, 70)), 0.0, 6.5, 150.0, bed=3),
        ]
    )
    made = scene.build_scene(*tables, flat(FLAT_UM), device)
    asked: list[Any] = []
    ask = scene.Scene.cached

    def recorded(self: scene.Scene, width_um: float, name: Any, make: Any) -> Any:
        asked.append((width_um, name))
        return ask(self, width_um, name, make)

    monkeypatch.setattr(scene.Scene, "cached", recorded)
    volumes = range(device.volumes)
    in_focus = Acquisition(motion=3.0, blinks=1)
    # a scan in which B-scans of both volumes are displaced: both read through a copy
    seed = next(
        seed
        for seed in range(100)
        if all(
            motion.plan(device, seed, volume, 3.0, 1).offset_um.any() for volume in volumes
        )
    )
    for scan in (in_focus, dataclasses.replace(in_focus, defocus_um=9.0)):
        made.forget_beams()
        asked.clear()
        width = beam_um(device, scan)
        of_the_acquisition = [(width, ("cells at the A-scans", volume)) for volume in volumes]
        shot = acquire(made, seed, scan)
        assert asked == of_the_acquisition and device.volumes == 2
        # all that the scene keeps for beams then: three maps of the A-scans for every
        # depth cell with lumen and every volume, and the numbers of those cells
        of_volumes = [cells_at_a_scans(made, width, volume) for volume in volumes]
        kept = [array for sampled in of_volumes for array in sampled]
        cells = int(np.count_nonzero(made.occupied))
        by_shape = device.volumes * (3 * 4 * cells * device.a_scans**2 + 8 * cells)
        assert made.cached_nbytes == sum(array.nbytes for array in kept) == by_shape > 0
        assert all(shift.any() for shift in (v["shift_px"] for v in shot.record["volumes"]))

        asked.clear()
        could = truth.shown(made, shot, truth.FIRST_CELL, truth.CELLS)
        assert truth.shown_beyond(made, shot, truth.FIRST_CELL, truth.CELLS) == 0
        assert could["shown"].any() and asked == of_the_acquisition
        assert made.cached_nbytes == by_shape

        made.forget_beams()
        asked.clear()
        found = lb.labels(made, shot, fine=True)
        assert set(asked) == {(width, ("labels: what the A-scans see", v)) for v in volumes}
        assert made.cached_beams == (width,) and made.cached_nbytes > 0
        # and they are the labels of the scene that had let go of nothing
        acquire(made, seed, scan)
        again = lb.labels(made, shot, fine=True)
        assert list(again) == list(found)
        assert all(np.array_equal(again[name], found[name]) for name in found)
