"""Labels of the OCTA instrument: what a shot shows of the vessels that it was made of.

A picture of the instrument comes with its truth. ``labels(scene, shot)`` gives, for one
scan of a scene (:mod:`~vivarium_eye_vessels.octa.acquire`), a dictionary of arrays on
the grid of the exported picture: where the lumens of the network lie, where their axes
run, where the avascular zone is, what of all that the picture is expected to show, and
what the graders of a public label set would have marked.

    shot = acquire(scene, seed, Acquisition(motion=0.0))
    made = labels(scene, shot)
    made["lumen_superficial"]           # share of every pixel over lumen in the slab
    made["centreline_deep"]             # lumen diameter on lines one pixel wide, um
    made["visible_superficial"]         # what a grader of the picture would draw
    made["policy_thin"]                 # the label of one public set, by its record
    labels(scene, shot, fine=True)["lumen_all_fine"]         # four times finer
    LABELS["visible_<slab>"]["definition"]

**The principle.** A label is drawn from the truth of the simulation and never detected
in the picture. The exact labels are geometry: the lumens and the axes of the network,
with the occupancy and the slab bounds that the picture was made with. ``visible`` is
the truth less what this scan cannot show: it compares the value that the picture is
expected to have at a place, which is a function of the network, the scene and the
settings of the scan and never of the noise that was drawn, with the level below which
a picture hides a vessel. A policy label is the truth, chosen and drawn as the graders
of one public label set choose and draw. Its rule may read the expected picture value,
the level of a place and, where it says so, the mean and the spread of the grey of the
picture, to choose among true vessels and to give a stroke its width; it marks no pixel
that no true vessel explains. A rule that reads a picture and nothing else is no label
of this module.

**Grids.** A label is first a map on the fine grid of the field, four fine pixels to an
A-scan in each axis, in the frame of the eye. A share (``float32``, 0 to 1) is reduced
to the picture by the mean of the sixteen fine pixels of each A-scan, and a truth value
is that mean at or above one half; where a preset exports another number of pixels than
it has A-scans, the reduced map is resampled bilinearly. With ``fine=True`` such a label
is returned on the fine grid as well, under ``<name>_fine``. A line, a stroke and a
calibre are drawn on the grid of the picture itself: each piece of the network between
its two ends, by :func:`~vivarium_eye_vessels.octa.raster.lines` and
:func:`~vivarium_eye_vessels.octa.raster.strokes`. Lines are thinned to one pixel once
all pieces are drawn (``skimage.morphology.skeletonize`` with the method "lee", which
keeps the free end of a line that runs along a diagonal); where several vessels cross
in one place, a thinning that breaks no line can leave a block of two by two pixels.
These labels, the kinds and the policy labels have no fine form. Row 0 of a label is
the superior edge and column 0 has the smallest x, as in the picture.

**The labels** (``LABELS`` has the type, the unit and the definition of each; in a name
``<slab>`` stands for the name of a slab and ``<n>`` for a bed, 0 to 4):

- ``lumen_<slab>``: the share of the pixel over lumen in the slab. A vessel is in the
  label of every slab that its lumen reaches, also where no A-scan sees it there.
  ``lumen_artery``, ``lumen_vein``, ``lumen_capillary``, ``bed_<n>`` and ``no_flow`` are
  the same for the pieces of one kind, of one bed and for those whose blood is at rest,
  at every depth.
- ``calibre``: the lumen diameter of the widest vessel whose lumen holds the centre of
  the pixel. ``centreline_<slab>``: the lumen diameter on the centre lines of the
  vessels whose lumen reaches the slab, and ``centreline_kind`` the kind on the centre
  lines of all vessels; where lines meet the widest vessel has the pixel.
- ``zone_<slab>``: the avascular zone of the slab, grown from the centre of the fovea
  through the tissue that is free of lumen. ``zone_outline``: the inside of the outline
  that the network gives for its zone.
- ``visible_<slab>``, ``visible_kind_<slab>`` and ``zone_visible_<slab>``: what a
  grader of the picture would draw, the kind of the vessel there, and the zone as it
  can be outlined on the picture.
- one label for every policy, under the name of the policy.

Where a label asks which vessel a pixel belongs to, the answer is the widest piece
whose lumen holds the centre of the pixel or whose centre line passes through it, and
for a pixel that no piece has, the piece of the nearest pixel that one has. A pixel
inside a wide lumen is therefore that of the wide vessel, also where a capillary
crosses it.

A piece reaches a slab when, at the A-scan that holds its middle, one of the depth cells
of its lumen belongs to the slab. A piece that is too thin to be drawn is in no label.
The lumen diameter of a label is that of the network; where a lumen lies is decided
with the radius that is drawn, as in the picture.

**What a grader of the picture would draw.** For a slab, on the fine grid, under the
beam of the shot: c, the largest noise-free signal over the cells of the slab that an
A-scan sees, and n, the looks that it sees there, are worked out for every volume as
the acquisition works them out at the A-scans. The expected picture value is e, the
mean over the volumes of c times the expected largest of n looks
(:func:`~vivarium_eye_vessels.octa.presets.looks_gain`, by the law of a look of the
preset and with the speckle of the scan, read from a table at steps of 0.05 looks: up
to ``looks_max``, or, for a preset that sees more than 16 looks, as far as the scan
sees looks), over the unit V of the shot, smoothed as the picture is. The level theta
is what hides a vessel at a place: the level that the static noise of the slab stays
below there in 97.5 of 100 scans, and not below one grey level above the black of the
shot, before its display gain. The level of the noise is that of the composition
(:func:`~vivarium_eye_vessels.octa.compose.static_noise`, with a number in the place of
each of its random fields), for the background setting and the reflectance of the scan
as the record of the shot has them; a fine pixel has the level of its A-scan. The ridge
of a pixel is e at the nearest pixel of a centre line of the slab. With g the flow gain
of the slab,

    seen     g x ridge >= theta, and in a slab from which the device removes
             projections also ridge > what the removal compares it with: the residue
             times the weight of the tail times the tails setting of the scan times
             the expected value of the cells above the slab at the same place
    visible  seen and g x e >= max(theta, 0.5 x g x ridge)

so a vessel is drawn if its ridge is expected to stand above the level, and as wide as
its expected cross-section is at half height. The weight of the tail is that of the
composition (:func:`~vivarium_eye_vessels.octa.compose.tail_weights`): one number, or
by the calibre of the vessel above. The label does not follow what the software of a
device takes away after the composition (row offsets, a local background). Nor does
the expected value follow the reflectance of a scan yet, as the level of its noise
does: where the reflectance takes flow away, under the deep shadow of a floater on
every device and wherever the reflectance of a place falls on a device whose flow
signal follows it, a vessel is drawn as if its flow were whole. The level is not taken
below a thousandth of V, where the black of a shot lies a grey level or more below 0.

**Policies are data.** A :class:`Policy` is a record of words and numbers that says
which vessels the graders of one label set mark and how they draw them, and the code
that draws reads nothing else of a policy: no function of this module knows a policy by
its name. ``POLICIES`` holds the start values of five, ``POLICY_EVIDENCE`` says of every
number of each where it comes from, and ``labels(..., policies={"mine": record})`` draws
any other record. A record is read in five steps:

1. *Candidates*: the pieces of the ``kinds`` named that reach the ``slab``; with
   ``drawn_only`` those of the drawn vessels alone.
2. *Vessels*: with ``whole`` the candidates are grouped into whole vessels. A piece of
   a bed belongs to its ``strand``. A drawn vessel has no name in a network: it is the
   chain of drawn pieces between two nodes at which other than two drawn pieces meet,
   a fork or an end. Pieces of the beds that hang on a node end no chain, and a chain
   that leaves what the scene holds ends there.
3. *Choice*: ``lumen_um``, a least lumen diameter; then ``seen``: the level of the
   vessel in units of the noise is at least 1, and in a slab with removal the clause
   of the removal holds along more than half of its length; then ``level``, in its
   unit. The level of a piece is g x e / theta at the fine pixel that holds its
   middle, and that of a whole vessel the mean over its pieces in the field, weighted
   by their lengths in the plane; its lumen is the median over those pieces. In the
   unit "sd" the level is the grey level that the display of the shot gives g x e, in
   standard deviations of the grey of the picture of the slab above its mean: two
   numbers of the picture as it was drawn, and nothing else of it.
4. *Drawing*: "line", the pixels of the thinned centre lines of the slab whose piece
   was chosen; "stroke", the chosen pieces as strokes, a piece of the lumen d drawn
   max(1, sqrt(w0^2 + (a d)^2) / pixel - margin) pixels wide; "expected", the pixels
   that are seen and stand at ``expected_level`` of their ridge or more (or, with
   ``grey``, at that grey level of the display or more), where they belong to a chosen
   piece. ``ring_um`` keeps the pixels outside ``zone_visible_<slab>`` and within that
   distance of it.
5. *Added policies*: what the policies of ``add`` choose, each by its own record, is
   drawn with the rest, as this policy draws.

None of the five rules has been fitted for this chain, and none has been used to train
a method: they are start values. The cut and the width curve of ``policy_large`` are
those of a calibration that was made for the pictures of another renderer;
``CALIBRATIONS`` holds the calibrations that were run for pictures of this chain, and it
is empty.

**What is refused.** ``labels`` raises ``ValueError``, with a sentence that names the
entry, for what is no scene and no shot, for a shot that was not made of the scene, for
a slab that the preset does not have, and for a preset or a beam with a filter that an
acquisition does not take either: a smoothing of more than 256 pixels of the picture,
or a beam with a sigma of more than 256 fine pixels. Of the policies it refuses one
that is no record or stands under the name of another label, one whose slab was not
asked for, one that adds a policy that was not given, one whose stroke is wider than
the picture, one that counts its level in standard deviations of a picture that the
shot does not have, one that keeps or drops whole vessels in a network whose pieces of
the beds have no strand, and every policy in a scene of a network from before the
exchange format had a version. It raises ``NotImplementedError`` for a shot with
motion or a blink: the displacement of a B-scan and the band of a blink are steps that
the labels do not have yet, and the acquisition takes no such scan either.

Lengths are um unless a name ends in ``_mm`` or ``_px``; a level of brightness is in
units of V, the level at which a picture shows the plateau of its wide vessels.
"""

from __future__ import annotations

import functools
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from numbers import Integral, Real
from typing import Any, NamedTuple

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.morphology import skeletonize

from vivarium_eye_vessels.octa import compose, raster
from vivarium_eye_vessels.octa.acquire import (
    FAST_AXES,
    Shot,
    beam_sigmas_px,
    beam_um,
    cell_under_beam,
    grey_levels,
    looks_seen,
)
from vivarium_eye_vessels.octa.compose import _MOST_SIGMA_PX
from vivarium_eye_vessels.octa.presets import Preset, looks_gain, plateau_gain
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import A_SCANS_BEYOND, FINE_PER_A_SCAN, Scene
from vivarium_eye_vessels.retina import interchange

# The surface from which a slab takes every depth cell above its top as well.
_INNER_SURFACE = "ILM"
# Where the beam finds less lumen than this in a cell, the lumen there has no looks.
_LEAST_LUMEN = 1e-6
# The gain of the looks is read from a table at steps of this many looks. For a preset
# that sees no more looks than the second number the table reaches ``looks_max``, and
# for one that sees more, as far as the A-scans of a shot see looks.
_GAIN_STEP = 0.05
_LOOKS_TABLED = 16.0
# A fine pixel is free of lumen where less than this share of it lies over lumen.
_FREE_BELOW = 0.25
# What is taken from the edge of the free tissue before the zone is grown from the
# fovea, um: for the zone of the network, and for the zone that a picture shows.
_ZONE_EROSION_UM = 15.0
_VISIBLE_ZONE_EROSION_UM = 30.0
# A vessel is drawn as wide as its expected cross-section is at this share of its ridge.
_HALF_HEIGHT = 0.5
# The level of the static noise at a place is the value that it stays below in this
# share of the scans.
_NOISE_SHARE = 0.975
# The level that hides a vessel is not taken below this, in units of V.
_LEAST_LEVEL_V = 1e-3
# The kinds of vessel, the units of a level and the ways of drawing that a policy names.
_KINDS = tuple(interchange.KIND_NAMES)
_LEVEL_UNITS = ("noise", "sd")
_DRAWINGS = ("line", "stroke", "expected")
# The settings of a scan for which the labels have no step, with the value at which
# that step does nothing and what the step is.
_WITHOUT_A_STEP: dict[str, tuple[float, str]] = {
    "motion": (0.0, "the displacement of a B-scan"),
    "blinks": (0, "the band of a blink"),
}


# ----------------------------------------------------------------------------
# the data dictionary of the labels
# ----------------------------------------------------------------------------
_SHARE = "share of the pixel, 0 to 1"
_TRUTH = "True or False"
_EACH_SLAB = "each slab that was asked for: its name stands for <slab>"
_NO_SLAB = "none: one array for all depths"
_IN_THE_SLAB = (
    "A piece reaches a slab when, at the A-scan that holds its middle, a depth cell of "
    "its lumen belongs to the slab."
)


def _entry(dtype: str, unit: str, slabs: str, fine: bool, definition: str) -> dict[str, str]:
    """One entry of ``LABELS``."""
    return {
        "dtype": dtype,
        "unit": unit,
        "definition": definition,
        "slabs": slabs,
        "fine": "yes" if fine else "no",
    }


# For every label its type, its unit, its definition, the slabs that it exists for and
# whether it has a form on the fine grid (``<name>_fine``, of the same type). In a name
# ``<slab>`` stands for the name of a slab of the preset, ``<n>`` for a bed, 0 to 4, and
# ``<policy>`` for the name under which a policy was given. The labels of the policies
# of ``POLICIES`` are entered below that table, each under its own name.
LABELS: dict[str, dict[str, str]] = {
    "lumen_<slab>": _entry(
        "float32",
        _SHARE,
        _EACH_SLAB,
        True,
        "How much of the pixel lies over lumen in the slab: the largest cover of a "
        "depth cell of the slab, with the lumens and the slab bounds that the picture "
        "is made with. A vessel is in the label of every slab that its lumen reaches, "
        "also where no A-scan sees it there.",
    ),
    "lumen_artery": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of an artery (kind 1), at any depth.",
    ),
    "lumen_vein": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a vein (kind 2), at any depth.",
    ),
    "lumen_capillary": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a capillary (kind 3), at any depth.",
    ),
    "bed_<n>": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a vessel of the bed <n>, at any "
        "depth: 0 the bed of the nerve fibre layer, 1 the superficial, 2 the "
        "intermediate and 3 the deep bed, 4 a vessel between beds.",
    ),
    "no_flow": _entry(
        "float32",
        _SHARE,
        _NO_SLAB,
        True,
        "How much of the pixel lies over the lumen of a vessel whose blood is at rest "
        "(a speed of exactly 0), at any depth. Such a vessel gives no signal.",
    ),
    "calibre": _entry(
        "float32",
        "um",
        _NO_SLAB,
        False,
        "The lumen diameter of the widest vessel whose lumen holds the centre of the "
        "pixel; 0 outside every lumen.",
    ),
    "centreline_<slab>": _entry(
        "float32",
        "um",
        _EACH_SLAB,
        False,
        "Lines along the axes of the vessels whose lumen reaches the slab, thinned to "
        "one pixel: on a line the lumen diameter of its vessel, of the widest where "
        "lines meet, and 0 elsewhere. Where several vessels cross in one place the "
        f"thinning can leave a block of two by two pixels. {_IN_THE_SLAB}",
    ),
    "centreline_kind": _entry(
        "uint8",
        "1 artery, 2 vein, 3 capillary; 0 no line",
        _NO_SLAB,
        False,
        "The kind of the vessel on the centre lines of all vessels, thinned to one "
        "pixel as those of a slab are; where lines meet, that of the widest vessel.",
    ),
    "zone_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_SLAB,
        True,
        "The avascular zone of the slab. Tissue is free where less than a quarter of a "
        "fine pixel lies over lumen of the slab; the zone is the part of the free "
        "tissue that stays connected to the centre of the fovea when 15 um are taken "
        "from its edge, with those 15 um given back. The border of the field is an "
        "edge of the free tissue. Empty where the field does not hold the centre of "
        "the fovea.",
    ),
    "zone_outline": _entry(
        "bool",
        _TRUTH,
        _NO_SLAB,
        True,
        "The inside of the outline that the network gives for its avascular zone (the "
        "polygon of its terminal ring); empty where the network gives none.",
    ),
    "visible_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_SLAB,
        True,
        "What a grader of the picture would draw: the vessels of the slab whose ridge "
        "is expected to stand above the level that hides a vessel in this scan, each "
        "as wide as its expected cross-section is at half height. Computed from the "
        "network and the settings of the scan, not from the picture.",
    ),
    "visible_kind_<slab>": _entry(
        "uint8",
        "1 artery, 2 vein, 3 capillary; 0 not visible",
        _EACH_SLAB,
        False,
        "At a pixel of visible_<slab> the kind of the piece that the pixel belongs to: "
        "of the widest piece whose lumen holds the centre of the pixel or whose centre "
        "line passes through it, and where there is none, of the piece that has the "
        "nearest pixel; 0 where the slab shows no vessel.",
    ),
    "zone_visible_<slab>": _entry(
        "bool",
        _TRUTH,
        _EACH_SLAB,
        True,
        "The avascular zone as it can be outlined on the picture of the slab: the "
        "rule of zone_<slab> on the pixels that are not visible, with 30 um taken "
        "from the edge and given back, because an opening that is narrower than the "
        "meshes are wide is closed by eye.",
    ),
}


# ----------------------------------------------------------------------------
# a policy: the rule of a public label set, as data
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Policy:
    """Which vessels the graders of one label set mark in a picture and how they draw
    them, as words and numbers. The head of the module says how a record is read.

    ``slab`` is the slab whose picture the label is for and ``kinds`` the kinds of
    vessel that may be marked (1 artery, 2 vein, 3 capillary). With ``drawn_only``
    only the drawn vessels of a network are candidates, not those of its beds. With
    ``whole`` the cut and the level are those of a whole vessel, which is kept or
    dropped as one; without it they are asked of each piece. ``seen`` asks that the
    slab is expected to show the vessel. ``lumen_um`` is the least lumen diameter (0:
    no cut) and ``level`` the least level (0: no test), in the ``level_unit``: "noise",
    the expected ridge over the level that hides a vessel at its place, or "sd", the
    grey level of the expected ridge in standard deviations of the grey of the picture
    above its mean. ``ring_um`` keeps only the pixels outside the visible zone of the
    slab and within that distance of it (0: everywhere; a field without a zone has no
    ring).

    ``draw`` says how the chosen vessels are drawn: as a "line" one pixel wide, as a
    "stroke", or as "expected", as wide as they are expected to look. ``stroke`` holds
    w0 (um), a and a margin (pixels): a piece of the lumen d is drawn max(1,
    sqrt(w0^2 + (a d)^2) / pixel - margin) pixels wide. ``expected_level`` is the share
    of its ridge from which a pixel is marked, and ``grey`` in its place the grey level
    of the display from which it is. ``add`` names policies whose chosen vessels are
    drawn too, as this policy draws. ``tag`` names the state of the rule: a rule that
    is changed after it has been scored on real pictures gets another.

    The record cannot be changed; ``dataclasses.replace`` gives another. ``ValueError``
    is raised, with the name of the field, for a value of another kind than the field
    holds, for a word that is not one of its list and for a number that the field
    cannot be.
    """

    slab: str
    kinds: tuple[int, ...]
    drawn_only: bool = False
    whole: bool = True
    seen: bool = True
    lumen_um: float = 0.0
    level: float = 0.0
    level_unit: str = "noise"
    ring_um: float = 0.0
    draw: str = "line"
    stroke: tuple[float, float, float] = (0.0, 0.0, 0.0)
    expected_level: float = 0.5
    grey: float | None = None
    add: tuple[str, ...] = ()
    tag: str = "start"

    def __post_init__(self) -> None:
        _settle(self)


def _is_number(value: Any) -> bool:
    """Whether a value is a finite number, which a truth value is not."""
    number = isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
    return number and math.isfinite(value)


def _is_word(value: Any) -> bool:
    """Whether a value is text of letters, digits and underscores."""
    return isinstance(value, str) and re.fullmatch(r"\w+", value, flags=re.ASCII) is not None


def _in_a_row(value: Any) -> bool:
    """Whether a value is a tuple, a list or an array of one axis."""
    return isinstance(value, (tuple, list)) or (
        isinstance(value, np.ndarray) and value.ndim == 1
    )


def _settle(record: Policy) -> None:
    """Give every field of a new policy its value in plain form, or raise a
    ``ValueError`` that names the field."""

    def refuse(name: str, takes: str) -> ValueError:
        return ValueError(
            f"Field {name!r} of a Policy takes {takes}; got {getattr(record, name)!r}."
        )

    def put(name: str, value: Any) -> None:
        object.__setattr__(record, name, value)

    if not _is_word(record.slab):
        raise refuse("slab", "the name of a slab, a word of letters, digits and underscores")
    kinds = record.kinds
    if not _in_a_row(kinds) or not len(kinds):
        raise refuse("kinds", "a tuple of kinds of vessel, one or more")
    for kind in kinds:
        whole = isinstance(kind, Integral) and not isinstance(kind, (bool, np.bool_))
        if not whole or kind not in _KINDS:
            raise refuse("kinds", "kinds of vessel: 1 (artery), 2 (vein), 3 (capillary)")
    put("kinds", tuple(int(kind) for kind in kinds))
    for name in ("drawn_only", "whole", "seen"):
        if not isinstance(getattr(record, name), (bool, np.bool_)):
            raise refuse(name, "True or False")
        put(name, bool(getattr(record, name)))
    for name in ("lumen_um", "ring_um", "expected_level"):
        value = getattr(record, name)
        if not _is_number(value) or value < 0:
            raise refuse(name, "a finite number of 0 or more")
        put(name, float(value))
    if not _is_number(record.level):
        raise refuse("level", "a finite number")
    put("level", float(record.level))
    for name, words in (("level_unit", _LEVEL_UNITS), ("draw", _DRAWINGS)):
        value = getattr(record, name)
        if not isinstance(value, str) or value not in words:
            raise refuse(name, f"one of {list(words)}")
    stroke = record.stroke
    if not _in_a_row(stroke) or len(stroke) != 3 or not all(map(_is_number, stroke)):
        raise refuse("stroke", "three finite numbers: w0 in um, a, and a margin in pixels")
    if stroke[0] < 0 or stroke[1] < 0:
        raise refuse("stroke", "a w0 and an a of 0 or more")
    put("stroke", tuple(float(number) for number in stroke))
    if record.grey is not None:
        if not _is_number(record.grey) or not 0 <= record.grey <= 255:
            raise refuse("grey", "None or a grey level from 0 to 255")
        put("grey", float(record.grey))
    added = record.add
    if not _in_a_row(added) or not all(_is_word(name) for name in added):
        raise refuse("add", "a tuple of names of policies")
    put("add", tuple(str(name) for name in added))
    tag = record.tag
    if not isinstance(tag, str) or not tag.strip() or "\n" in tag:
        raise refuse("tag", "one line of text that names the state of the rule")


# The start values of five policies, by the names of their labels: every vessel that
# the superficial picture shows, as the tracings of Giarratano et al. have them; the
# large vessels, as the labels of OCTA-500 have them; and the thick label, the thin
# lines and the lines of the deep picture of ROSE-1. None is fitted for this chain.
POLICIES: dict[str, Policy] = {
    "policy_all": Policy(
        slab="superficial",
        kinds=(1, 2, 3),
        whole=False,
        draw="expected",
        expected_level=0.7,
    ),
    "policy_large": Policy(
        slab="all",
        kinds=(1, 2),
        whole=False,
        seen=False,
        lumen_um=18.2,
        draw="stroke",
        stroke=(18.89, 0.904, 0.51),
    ),
    "policy_thick": Policy(
        slab="superficial",
        kinds=(1, 2),
        lumen_um=9.0,
        draw="expected",
        expected_level=0.5,
    ),
    "policy_thin": Policy(
        slab="superficial",
        kinds=(1, 2, 3),
        level=2.0,
        draw="line",
        add=("policy_thick",),
    ),
    "policy_deep": Policy(
        slab="deep",
        kinds=(1, 2, 3),
        level=1.5,
        ring_um=250.0,
        draw="line",
    ),
}

# The label sets, with what is needed to cite them. A number that was measured on the
# labels of ROSE-1 names the part of the set. Measurements over a whole set include the
# part of it that is kept for testing methods: the words for that are those by which
# such a number is found.
_ROSE = "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)"
_ROSE_TRAINING = f"{_ROSE}, training folder, pictures 01 to 25"
_GIARRATANO = (
    "the traced regions of Giarratano et al. 2020 (doi:10.1167/tvst.9.13.5, CC BY 4.0)"
)
_OCTA_500 = (
    "OCTA-500 (Li et al. 2024, doi:10.1016/j.media.2024.103092), 3 mm, the eyes 10301 "
    "to 10440, 140 pictures"
)
_KREITNER = "Kreitner et al. 2024 (IEEE Trans Med Imaging 43:2061-73)"
_ALL_PICTURES = "all pictures of the set"
_UNTIL_MEASURED_AGAIN = (
    "the number stands as a start value until that is measured again on the training "
    "part alone, and no result on the test part is one on unseen pictures for a method "
    "that was taught this label"
)
_NOT_RUN = "Not fitted, and not run in this chain."
_NO_CUT = "A: 0: no cut by the lumen."
_NO_TEST = "A: 0: no test of the level beyond that the slab is expected to show the vessel."
_NO_RING = "A: 0: the label covers the whole picture."
_NOT_READ = "A: not read while draw is {draw!r}."

# Where every number of every policy comes from, in the form of the evidence of the
# presets: the kind of the number (``P`` published, ``D`` derived, ``F`` fitted on real
# labels or read from them, ``E`` a start value, to be fitted, ``A`` assumed), its
# value, and for a number that rests on a label set the set, its part, its citation and
# the count of its pictures. A number that rests on a measurement over a whole set,
# test part included, says so with the words "all pictures of the set".
POLICY_EVIDENCE: dict[str, dict[str, str]] = {
    "policy_all": {
        "lumen_um": _NO_CUT,
        "level": _NO_TEST,
        "ring_um": _NO_RING,
        "stroke": _NOT_READ.format(draw="expected"),
        "expected_level": (
            f"E: start value: 0.7. {_NOT_RUN} Chosen for a label whose stroke, its area "
            f"over the length of its skeleton, is that of {_GIARRATANO}: 1.6 pixels "
            f"over {_ALL_PICTURES}, 55 regions, of which the regions 31 to 55 are kept "
            f"for testing: {_UNTIL_MEASURED_AGAIN}. The regions 1 to 21 have a stroke "
            "of 1.69 pixels, a skeleton of 26.06 mm/mm2 and a label on 0.434 of their "
            "pixels."
        ),
        "grey": (
            "A: none: a pixel is marked by expected_level. The other value of the "
            f"record, a grey level of 64, is the level from which {_GIARRATANO}, "
            "regions 1 to 21, mark a pixel of the exported picture; it has not been "
            "run either."
        ),
    },
    "policy_large": {
        "lumen_um": (
            "E: start value: 18.2 um, the cut of a calibration that was made for the "
            "pictures of another renderer and not for this chain. Statistic: the lumen "
            "from which the label 'arteries and veins from this lumen on', read back "
            "from rendered pictures, is half marked where the graders' label is: at a "
            "ridge that stands 1.61 standard deviations of the grey of the picture "
            f"above its mean. Data for the graders' number: {_OCTA_500}. No "
            "calibration has been run for pictures of this chain (CALIBRATIONS is "
            "empty), and the cut is not known to be right for any of them."
        ),
        "level": "A: 0: no test of the level: the label does not change with a scan.",
        "ring_um": _NO_RING,
        "stroke": (
            "E: start value: 18.89 um and 0.904, the width at half height that a "
            "vessel of a lumen shows in the pictures of that other renderer, by the "
            "same calibration, fitted from a lumen of 15 um on. F: the margin, 0.51 "
            f"pixels. Data: {_OCTA_500}. Statistic: the median, over 37,895 pieces of "
            "the graders' own skeletons, of the width that a vessel shows at half "
            "height less the stroke of the graders."
        ),
        "expected_level": _NOT_READ.format(draw="stroke"),
        "grey": _NOT_READ.format(draw="stroke"),
    },
    "policy_thick": {
        "lumen_um": (
            f"P: start value: 9 um, the lumen from which {_KREITNER} take a vessel "
            f"into the thick label of ROSE-1. {_NOT_RUN} To be fitted to the length of "
            f"the graders' label. Data: {_ROSE_TRAINING}: a skeleton of 6.21 mm/mm2."
        ),
        "level": _NO_TEST,
        "ring_um": _NO_RING,
        "stroke": _NOT_READ.format(draw="expected"),
        "expected_level": (
            f"E: start value: 0.5, the width of a vessel at half height. {_NOT_RUN} To "
            f"be fitted to the stroke of the graders' label. Data: {_ROSE_TRAINING}: a "
            "stroke of 2.57 pixels and a label on 0.157 of the pixels."
        ),
        "grey": "A: none: a pixel is marked by expected_level.",
    },
    "policy_thin": {
        "lumen_um": _NO_CUT,
        "level": (
            f"E: start value: 2.0. {_NOT_RUN} Chosen against the amount of line in the "
            f"thin labels of {_ROSE}: 9.36 mm/mm2 over {_ALL_PICTURES}, 39 pictures, "
            f"nine of which are its test folder: {_UNTIL_MEASURED_AGAIN}. To be fitted "
            "to the amount of line off the thick label. Data: "
            f"{_ROSE_TRAINING}: 10.0 mm/mm2 of lines, 4.5 of them off the thick label."
        ),
        "ring_um": _NO_RING,
        "stroke": _NOT_READ.format(draw="line"),
        "expected_level": _NOT_READ.format(draw="line"),
        "grey": _NOT_READ.format(draw="line"),
    },
    "policy_deep": {
        "lumen_um": _NO_CUT,
        "level": (
            f"E: start value: 1.5. {_NOT_RUN} Chosen against the amount of line in the "
            f"labels of the deep pictures of {_ROSE}: 1.10 mm/mm2 over {_ALL_PICTURES}, "
            f"39 pictures, nine of which are its test folder: {_UNTIL_MEASURED_AGAIN}. "
            f"Data for the fit: {_ROSE_TRAINING}: 1.12 mm/mm2 of lines."
        ),
        "ring_um": (
            f"E: start value: 250 um. {_NOT_RUN} Chosen against the ring in which the "
            f"labels of the deep pictures of {_ROSE} lie: their pixels are 25, 47 and "
            "63 pixels from the centre of the picture at their 5th, 50th and 95th "
            f"percentile, over {_ALL_PICTURES}, 39 pictures, nine of which are its "
            f"test folder: {_UNTIL_MEASURED_AGAIN}. To be fitted to how the label thins "
            f"out with the distance from the zone. Data: {_ROSE_TRAINING}: of the "
            "centre lines that a picture shows, 0.89 are marked within 3 pixels of "
            "the zone, 0.46 at 20 to 25 pixels and 0.06 at 30 to 40 pixels."
        ),
        "stroke": _NOT_READ.format(draw="line"),
        "expected_level": _NOT_READ.format(draw="line"),
        "grey": _NOT_READ.format(draw="line"),
    },
}

# The calibrations of the cut and of the width curve of the large-vessel label that
# were run for pictures of this chain, each a record of the preset (its digest), the
# slab and the pixel size of those pictures, the networks, the eyes, the cut and the
# stroke that it gave, what it reported, and the version of the package. None has run.
CALIBRATIONS: tuple[dict[str, Any], ...] = ()

_WHAT_A_POLICY_MARKS = {
    "policy_all": (
        "every vessel that the picture is expected to show, as wide as it is expected "
        "to look: the rule for the tracings of Giarratano et al. 2020"
    ),
    "policy_large": (
        "the arteries and veins from one lumen on, as strokes whose width follows the "
        "lumen: the rule for the labels of OCTA-500"
    ),
    "policy_thick": (
        "the wider arteries and veins, as wide as they are expected to look: the rule "
        "for the thick label of ROSE-1"
    ),
    "policy_thin": (
        "lines one pixel wide along the vessels that stand clearly above the noise, "
        "and along those of the thick label: the rule for the thin label of ROSE-1"
    ),
    "policy_deep": (
        "lines one pixel wide along the clear vessels of a ring about the avascular "
        "zone: the rule for the labels of the deep pictures of ROSE-1"
    ),
}
LABELS["<policy>"] = _entry(
    "bool",
    _TRUTH,
    "the slab of its record",
    False,
    "The label of a policy that was given under a name of its own: the vessels that its "
    "record chooses, drawn from the network as the record says.",
)
LABELS.update(
    {
        name: _entry(
            "bool",
            _TRUTH,
            f"{record.slab}: the slab of the record",
            False,
            f"A label by a policy: {_WHAT_A_POLICY_MARKS[name]}. Drawn from the network "
            f"by the record POLICIES[{name!r}], whose numbers are start values.",
        )
        for name, record in POLICIES.items()
    }
)


# ----------------------------------------------------------------------------
# what the labels need of the pieces of a scene
# ----------------------------------------------------------------------------
class _Vessels(NamedTuple):
    """The pieces of a scene as the labels read them, as arrays over the pieces.

    ``drawable`` says whether a piece is drawn at all and ``drawn`` whether it is a
    drawn vessel of the network, not a vessel of a bed. ``lumen_um`` is its lumen
    diameter and ``length_um`` its length in the plane. ``row`` and ``column`` name
    the fine pixel of the field that holds its middle, or the nearest one where the
    middle lies outside the field, and ``in_field`` says which it is. ``vessel`` is
    the number of the whole vessel that the piece belongs to: a chain of drawn pieces
    or a strand, and -1 for a piece of a bed without a strand. ``reaches`` says for
    every slab of the preset whether the lumen of the piece reaches it.
    """

    drawable: np.ndarray
    drawn: np.ndarray
    lumen_um: np.ndarray
    length_um: np.ndarray
    row: np.ndarray
    column: np.ndarray
    in_field: np.ndarray
    vessel: np.ndarray
    reaches: Mapping[str, np.ndarray]


def _chains(scene: Scene, drawn: np.ndarray) -> np.ndarray:
    """The number of the chain of every drawn piece of a scene, and -1 for the others.

    A chain is a run of drawn pieces between two nodes at which other than two drawn
    pieces meet. A scene does not keep the numbers of the nodes of its pieces: a node
    is known here by the place and the depth of an end of a piece, which a scene
    computes from the node and which are therefore the same numbers for every piece
    that ends at it.
    """
    pieces = scene.pieces
    index = np.flatnonzero(drawn)
    chain = np.full(len(pieces), -1, dtype=np.int64)
    if not len(index):
        return chain
    ends = np.concatenate(
        [
            np.column_stack([pieces.start[index], pieces.depth_um[index, 0]]),
            np.column_stack([pieces.end[index], pieces.depth_um[index, 1]]),
        ]
    )
    _, node = np.unique(ends, axis=0, return_inverse=True)
    node = node.reshape(-1)
    piece = np.tile(np.arange(len(index)), 2)
    passes = np.bincount(node)[node] == 2
    in_order = np.argsort(node[passes], kind="stable")
    joined = piece[passes][in_order].reshape(-1, 2)
    links = coo_matrix(
        (np.ones(len(joined), dtype=np.int8), (joined[:, 0], joined[:, 1])),
        shape=(len(index), len(index)),
    )
    chain[index] = connected_components(links, directed=False)[1]
    return chain


def _vessels(scene: Scene, tree_roles: tuple[int, ...]) -> _Vessels:
    """What the labels need of the pieces of a scene, with the roles ``tree_roles`` as
    those of the drawn vessels."""
    grid, pieces = scene.grid, scene.pieces
    in_field = FINE_PER_A_SCAN * grid.a_scans
    drawable = pieces.drawn_um > raster.THINNEST_UM
    drawn = np.isin(pieces.role, tree_roles)
    along = (pieces.end - pieces.start) * grid.fine_um
    middle = np.floor((pieces.start + pieces.end) / 2.0 - grid.margin_px).astype(np.int64)
    inside = ((middle >= 0) & (middle < in_field)).all(axis=1)
    middle = np.clip(middle, 0, in_field - 1)
    column, row = middle[:, 0], middle[:, 1]

    chain = _chains(scene, drawn)
    chains = int(chain.max()) + 1 if len(chain) else 0
    named = ~drawn & (pieces.strand >= 0)
    vessel = chain.copy()
    if named.any():
        _, strand = np.unique(pieces.strand[named], return_inverse=True)
        vessel[named] = chains + strand.reshape(-1)

    depth = pieces.depth_um.mean(axis=1)
    radius = np.maximum(pieces.drawn_um, 0.0)
    highest = np.floor((depth - radius) / raster.DZ_UM)
    lowest = np.floor((depth + radius) / raster.DZ_UM)
    scan = (row // FINE_PER_A_SCAN, column // FINE_PER_A_SCAN)
    reaches = {
        name: drawable & (highest < slab.end[scan]) & (lowest >= slab.first[scan])
        for name, slab in scene.slabs.items()
    }
    return _Vessels(
        drawable=drawable,
        drawn=drawn,
        lumen_um=2.0 * pieces.radius_um,
        length_um=np.sqrt((along * along).sum(axis=1)),
        row=row,
        column=column,
        in_field=inside,
        vessel=vessel,
        reaches=reaches,
    )


def _cover_by_group(scene: Scene) -> dict[str, np.ndarray]:
    """How much of every pixel of the fine grid lies over lumen at any depth, times
    255: for the pieces of each kind (``kind``: three maps), of each bed (``bed``:
    five) and for the pieces whose blood is at rest (``no_flow``)."""
    grid, pieces = scene.grid, scene.pieces
    kinds, beds = len(_KINDS), len(interchange.BEDS) + 1
    group = (pieces.kind.astype(np.intp) - 1) + kinds * pieces.bed.astype(np.intp)
    cover = raster.coverage(
        pieces.start,
        pieces.end,
        pieces.drawn_um,
        grid.shape,
        grid.fine_um,
        group,
        kinds * beds,
    ).reshape(beds, kinds, *grid.shape)
    at_rest = pieces.speed_mm_s == 0
    no_flow = raster.coverage(
        pieces.start[at_rest],
        pieces.end[at_rest],
        pieces.drawn_um[at_rest],
        grid.shape,
        grid.fine_um,
    )[0]
    return {"kind": cover.max(axis=0), "bed": cover.max(axis=1), "no_flow": no_flow}


# ----------------------------------------------------------------------------
# what an A-scan sees of a slab, on the fine grid
# ----------------------------------------------------------------------------
def _on_fine_grid(a_scan_map: np.ndarray) -> np.ndarray:
    """A map of the A-scans of a field on the fine grid of the scene: every fine pixel
    with the value of its A-scan, and beyond the field with that of the nearest one."""
    padded = np.pad(a_scan_map, A_SCANS_BEYOND, mode="edge")
    return np.repeat(np.repeat(padded, FINE_PER_A_SCAN, axis=0), FINE_PER_A_SCAN, axis=1)


def _cells_of_parts(
    scene: Scene,
) -> tuple[dict[Any, Any], dict[Any, tuple[np.ndarray, np.ndarray]]]:
    """The runs of depth cells that the labels read: for every slab of the preset its
    own cells, and for a slab that does not begin at the inner surface the cells above
    its top as well, under ``("above", name)``.

    Returns the key of the run of each, and by key the first cell of a run and the
    first cell below it at every A-scan. Two runs of the same cells have one key: the
    cells above the deep slab of a device are those of its superficial slab.
    """
    top = np.full((scene.grid.a_scans, scene.grid.a_scans), scene.grid.k_top, dtype=np.int16)
    key_of: dict[Any, Any] = {}
    runs: dict[Any, tuple[np.ndarray, np.ndarray]] = {}

    def enter(part: Any, first: np.ndarray, end: np.ndarray) -> None:
        key = (first.tobytes(), end.tobytes())
        key_of[part] = key
        runs.setdefault(key, (first, end))

    for name, slab in scene.slabs.items():
        enter(name, slab.first, slab.end)
        if scene.preset.slabs[name].top[0] != _INNER_SURFACE:
            enter(("above", name), top, slab.first)
    return key_of, runs


def _seen(
    scene: Scene, beam_fwhm_um: float, volume: int
) -> dict[Any, tuple[np.ndarray, np.ndarray]]:
    """What the A-scans of one volume would see of every slab at every fine pixel,
    under a beam of the width ``beam_fwhm_um`` and without a displacement.

    For every slab of the preset, and under ``("above", name)`` for the cells above a
    slab that does not begin at the inner surface, two maps of the fine grid: the
    largest noise-free signal over the cells that are seen, and the looks that are
    seen in them, not above ``looks_max``. They are worked out cell by cell from the
    top as the projection of the acquisition works them out at the A-scans, with the
    cells of a slab at a fine pixel those of its A-scan.
    """
    grid, preset = scene.grid, scene.preset
    across, along = beam_sigmas_px(preset, beam_fwhm_um)
    sigma_px = (across, along) if FAST_AXES[volume] == "x" else (along, across)
    key_of, runs = _cells_of_parts(scene)
    bounds = {
        key: (int(first.min()), int(first.max()), int(end.min()), int(end.max()))
        for key, (first, end) in runs.items()
    }
    fine = {
        key: (_on_fine_grid(first), _on_fine_grid(end))
        for key, (first, end) in runs.items()
        if bounds[key][0] != bounds[key][1] or bounds[key][2] != bounds[key][3]
    }
    signal = {key: np.zeros(grid.shape, dtype=np.float32) for key in runs}
    looks = {key: np.zeros(grid.shape, dtype=np.float32) for key in runs}
    above = np.zeros(grid.shape)
    for k in (grid.k_top + np.flatnonzero(scene.occupied)).tolist():
        of_cell, lumen, weighted = cell_under_beam(scene.cell(k), sigma_px, preset.overlap_b)
        of_lumen = np.zeros_like(weighted)
        np.divide(weighted, lumen, out=of_lumen, where=lumen > _LEAST_LUMEN)
        are_seen = looks_seen(lumen, of_lumen, above, preset.looks_max)
        above += lumen.astype(np.float64) * of_lumen
        seen = are_seen > 0
        if not seen.any():
            continue
        for key in runs:
            least_first, most_first, least_end, most_end = bounds[key]
            if k < least_first or k >= most_end:
                continue
            picked = seen
            if not (most_first <= k < least_end):
                first, end = fine[key]
                picked = seen & (first <= k) & (k < end)
            np.maximum(signal[key], np.where(picked, of_cell, 0.0), out=signal[key])
            looks[key] += np.where(picked, are_seen, 0.0)
    if math.isfinite(preset.looks_max):
        for key in runs:
            np.minimum(looks[key], preset.looks_max, out=looks[key])
    return {part: (signal[key], looks[key]) for part, key in key_of.items()}


def _tabled_up_to(most_seen: float, looks_max: float) -> float:
    """The number of looks up to which the gain of the looks is tabled for maps whose
    A-scans see ``most_seen`` looks at most: ``looks_max`` for a preset that sees few
    looks, and for one that sees more, what is seen, as a whole number of looks. So a
    preset that sees nearly every look that there is has a table as long as its
    vessels are deep, and not one of ``looks_max`` over the step entries."""
    if looks_max <= _LOOKS_TABLED:
        return float(looks_max)
    return float(min(looks_max, max(_LOOKS_TABLED, math.ceil(most_seen))))


@functools.lru_cache(maxsize=8)
def _gain_table(
    cv: float, law: str, pairs: int, looks_max: float
) -> tuple[np.ndarray, np.ndarray]:
    """The expected largest of n looks, for n from 0.05 to ``looks_max`` at steps of
    0.05 with ``looks_max`` as the last: the numbers of looks, and the gains."""
    count = int(math.floor(looks_max / _GAIN_STEP + 1e-9))
    looks = np.round(_GAIN_STEP * np.arange(1, count + 1), 10)
    if not len(looks) or looks[-1] < looks_max:
        looks = np.append(looks, looks_max)
    gains = np.array([looks_gain(cv, float(n), law, pairs) for n in looks])
    for array in (looks, gains):
        array.flags.writeable = False
    return looks, gains


# ----------------------------------------------------------------------------
# one shot of a scene, as the labels read it
# ----------------------------------------------------------------------------
class _OfSlab(NamedTuple):
    """One slab of one shot on the fine pixels of the field.

    ``gain`` is the flow gain of the slab. ``expected`` is the picture value that its
    flow is expected to have, in units of V and before that gain, and ``level`` the
    level that hides a vessel. ``removed`` is the level that the removal of
    projections compares a vessel with, None for a slab without removal. ``nearest``
    holds for every pixel the place, in the flattened map, of the nearest pixel of a
    centre line of the slab, lines that are not thinned; None where the slab has no
    line. ``owner`` is the piece that every pixel belongs to, -1 where the slab has no
    piece.
    """

    gain: float
    expected: np.ndarray
    level: np.ndarray
    removed: np.ndarray | None
    nearest: np.ndarray | None
    owner: np.ndarray


class _Drawn(NamedTuple):
    """Some pieces of a scene on a grid over the field. ``on_line`` holds the number of
    the piece on every pixel that a centre line passes through, lines that are not
    thinned, and -1 elsewhere. ``owner`` holds for every pixel the piece that it
    belongs to, -1 everywhere where there is no piece."""

    on_line: np.ndarray
    owner: np.ndarray


@dataclass(frozen=True, eq=False)
class _Scan:
    """One shot of a scene with what the labels have worked out of it so far."""

    scene: Scene
    shot: Shot
    acquisition: Acquisition
    vessels: _Vessels
    slabs: dict[str, _OfSlab]

    @property
    def side(self) -> int:
        """Fine pixels along one side of the field."""
        return FINE_PER_A_SCAN * self.scene.grid.a_scans

    @property
    def pixels(self) -> int:
        """Pixels along one side of the exported picture."""
        return self.scene.preset.export_pixels

    @property
    def pixel_um(self) -> float:
        """Size of a pixel of the exported picture, um."""
        return 1000.0 * self.scene.preset.field_mm / self.pixels

    @property
    def black(self) -> float:
        """The level that the shot shows at grey 0, in units of V."""
        return self.scene.preset.display.black + self.acquisition.black_shift

    def as_acquired(self, fine_map: np.ndarray) -> np.ndarray:
        """A map of the fine grid of the scene as the scan acquired it, over the field
        alone. No B-scan of the scan was displaced: every place was read where it is."""
        margin = self.scene.grid.margin_px
        return fine_map[..., margin:-margin, margin:-margin]

    def ends(self, per_fine_pixel: float) -> tuple[np.ndarray, np.ndarray]:
        """The two ends of every piece of the scene as the scan acquired them, as
        (column, row) on a grid over the field that has ``per_fine_pixel`` pixels to a
        fine pixel."""
        pieces, margin = self.scene.pieces, self.scene.grid.margin_px
        return (pieces.start - margin) * per_fine_pixel, (
            pieces.end - margin
        ) * per_fine_pixel

    def grey(self, values_v: np.ndarray) -> np.ndarray:
        """The grey levels that the display of the shot gives to levels in units of V
        that stand before its display gain, as numbers from 0 to 255. The display is
        that of the picture without what the software of a device takes away."""
        display = self.scene.preset.display
        shown = np.asarray(values_v, dtype=np.float64) * self.acquisition.display_gain
        white = float(self.shot.record["white"])
        return grey_levels(shown, self.black, white, display.gamma, display.levels).astype(
            np.float64
        )


def _static_noise_level(scan: _Scan, slab: str) -> np.ndarray:
    """The level that the static noise of a slab stays below in 97.5 of 100 scans, at
    every A-scan and in units of V: the static noise of the composition with constants
    in the place of its random fields, for the reflectance and the background setting
    of the scan as the record of the shot has them."""
    scene, record = scan.scene, scan.shot.record
    shape = (scene.grid.a_scans, scene.grid.a_scans)
    fields = [np.full(shape, _NOISE_SHARE) for _ in scene.zones]
    gain = compose.noise_gain(record["reflectance_log10"])
    return compose.static_noise(scene, fields, slab, 1.0, gain, scan.acquisition.background)


def _tail_weight(scan: _Scan, slab: str) -> np.ndarray | float:
    """The weight of the tail of the vessels above a slab, at every A-scan or as one
    number: that of the composition, without a displacement."""
    return compose.tail_weights(scan.scene, slab, None)


def _level(scan: _Scan, slab: str) -> np.ndarray:
    """The level that hides a vessel of a slab at every A-scan, in units of V before
    the display gain: the level of the static noise, and not below one grey level
    above the black of the shot."""
    grid, gain = scan.scene.grid, scan.acquisition.display_gain
    shape = (grid.a_scans, grid.a_scans)
    if gain == 0:
        return np.full(shape, math.inf)
    white = float(scan.shot.record["white"])
    one_grey_level = (scan.black + (white - scan.black) / 255.0) / gain
    level = np.full(shape, max(one_grey_level, _LEAST_LEVEL_V))
    if scan.acquisition.background > 0:
        np.maximum(level, _static_noise_level(scan, slab), out=level)
    return level


def _per_fine_pixel(a_scan_map: np.ndarray) -> np.ndarray:
    """A map of the A-scans of the field on the fine pixels of the field."""
    return np.repeat(np.repeat(a_scan_map, FINE_PER_A_SCAN, axis=0), FINE_PER_A_SCAN, axis=1)


def _of_slab(scan: _Scan, name: str) -> _OfSlab:
    """One slab of a shot as the labels read it, worked out once for a call."""
    if name in scan.slabs:
        return scan.slabs[name]
    scene, record, acquisition = scan.scene, scan.shot.record, scan.acquisition
    preset, grid = scene.preset, scene.grid
    rule = preset.slabs[name]
    cv = preset.speckle_cv * acquisition.speckle
    unit = float(record["plateau_gain"])
    beam = float(record["beam_um"])
    removal = rule.removal and rule.top[0] != _INNER_SURFACE and acquisition.tails > 0

    def expected(part: Any) -> np.ndarray:
        of_volumes = []
        for volume in range(preset.volumes):
            seen = scene.cached(
                beam,
                ("labels: what the A-scans see", volume),
                lambda volume=volume: _seen(scene, beam, volume),
            )
            of_volumes.append([scan.as_acquired(fine_map) for fine_map in seen[part]])
        table = None
        if cv > 0:
            most_seen = max(float(looks.max()) for _, looks in of_volumes)
            table = _gain_table(
                float(cv),
                preset.look_law,
                preset.speckle_pairs,
                _tabled_up_to(most_seen, preset.looks_max),
            )
        total = np.zeros((scan.side, scan.side))
        for signal, looks in of_volumes:
            total += signal if table is None else signal * np.interp(looks, *table)
        total /= preset.volumes * unit
        sigma = FINE_PER_A_SCAN * preset.smooth_px
        return ndimage.gaussian_filter(total, sigma, mode="nearest").astype(np.float32)

    removed = None
    if removal:
        weight = _tail_weight(scan, name)
        if isinstance(weight, np.ndarray):
            weight = _per_fine_pixel(weight)
        removed = (preset.removal_residue * acquisition.tails * weight) * expected(
            ("above", name)
        )

    drawn = _drawn_on(scan, scan.vessels.reaches[name], scan.side)
    nearest = None
    if (drawn.on_line >= 0).any():
        rows, columns = ndimage.distance_transform_edt(
            drawn.on_line < 0, return_distances=False, return_indices=True
        )
        nearest = (rows.astype(np.int64) * scan.side + columns).astype(np.int32)
    made = _OfSlab(
        gain=float(rule.gain),
        expected=expected(name),
        level=_per_fine_pixel(_level(scan, name)).astype(np.float32),
        removed=removed,
        nearest=nearest,
        owner=drawn.owner,
    )
    scan.slabs[name] = made
    return made


def _seen_pixels(of_slab: _OfSlab) -> tuple[np.ndarray, np.ndarray]:
    """For every fine pixel of the field the expected value on the nearest centre line
    of the slab, its ridge, and whether a vessel with that ridge is seen: whether the
    ridge stands above the level and, where projections are removed, above what the
    removal compares it with at the same place."""
    if of_slab.nearest is None:
        nothing = np.zeros(of_slab.expected.shape, dtype=np.float32)
        return nothing, np.zeros(of_slab.expected.shape, dtype=bool)
    ridge = of_slab.expected.reshape(-1)[of_slab.nearest]
    seen = of_slab.gain * ridge >= of_slab.level
    if of_slab.removed is not None:
        seen &= ridge > of_slab.removed.reshape(-1)[of_slab.nearest]
    return ridge, seen


def _visible(of_slab: _OfSlab, share: float = _HALF_HEIGHT) -> np.ndarray:
    """The fine pixels at which a slab is expected to show a vessel: where the vessel
    of the nearest centre line is seen, and the expected value stands above the level
    and at ``share`` of the ridge of that vessel or more."""
    ridge, seen = _seen_pixels(of_slab)
    flow = of_slab.gain * of_slab.expected
    return seen & (flow >= np.maximum(of_slab.level, share * of_slab.gain * ridge))


# ----------------------------------------------------------------------------
# from the fine grid and from the pieces to the picture
# ----------------------------------------------------------------------------
def _on_export_grid(a_scan_map: np.ndarray, pixels: int) -> np.ndarray:
    """A map of the A-scans on the grid of the exported picture, as 32-bit numbers:
    itself, or resampled bilinearly where the picture has another number of pixels."""
    made = np.ascontiguousarray(a_scan_map, dtype=np.float32)
    if made.shape == (pixels, pixels):
        return made
    return np.array(Image.fromarray(made).resize((pixels, pixels), Image.Resampling.BILINEAR))


def _share(scan: _Scan, fine_map: np.ndarray) -> np.ndarray:
    """A map of the fine pixels of the field as the share of every pixel of the
    picture: the mean of the sixteen fine pixels of each A-scan."""
    return _on_export_grid(scan.scene.grid.blocks(fine_map), scan.pixels)


def _put(
    out: dict[str, np.ndarray], scan: _Scan, name: str, fine_map: np.ndarray, fine: bool
) -> None:
    """Enter a label that is first a map of the fine pixels of the field: a share as a
    share, a truth value as a share of one half or more, and with ``fine`` the map
    itself as well."""
    share = _share(scan, fine_map)
    out[name] = share >= 0.5 if fine_map.dtype == bool else share
    if fine:
        out[f"{name}_fine"] = fine_map.copy()


def _lines_on(scan: _Scan, chosen: np.ndarray, pixels: int) -> np.ndarray:
    """The centre lines of the pieces ``chosen`` of a scene, as the scan acquired them,
    on a grid over the field that has ``pixels`` pixels a side: for every pixel the
    number of the piece whose line passes through it, of the widest where several do,
    and -1 where none does. The lines are not thinned."""
    start, end = scan.ends(pixels / scan.side)
    index = np.flatnonzero(chosen)
    on_line = raster.lines(
        start[index], end[index], (pixels, pixels), rank=scan.vessels.lumen_um[index]
    )
    return np.append(index, -1)[on_line].astype(np.int32)


def _drawn_on(scan: _Scan, chosen: np.ndarray, pixels: int) -> _Drawn:
    """The pieces ``chosen`` of a scene, as the scan acquired them, on a grid over the
    field that has ``pixels`` pixels a side: their centre lines, and the piece that
    every pixel belongs to.

    A pixel belongs to the widest piece whose lumen holds its centre or whose centre
    line passes through it; a pixel that no piece has belongs to the piece of the
    nearest pixel that one has. So a pixel inside a wide lumen is that of the wide
    vessel, also where the line of a capillary passes over it.
    """
    per_fine_pixel = pixels / scan.side
    start, end = scan.ends(per_fine_pixel)
    index = np.flatnonzero(chosen)
    shape = (pixels, pixels)
    lumen = scan.vessels.lumen_um[index]
    numbers = np.append(index, -1)
    on_line = raster.lines(start[index], end[index], shape, rank=lumen)
    pixel_um = scan.scene.grid.fine_um / per_fine_pixel
    width_px = 2.0 * scan.scene.pieces.drawn_um[index] / pixel_um
    in_lumen = raster.strokes(start[index], end[index], width_px, shape, rank=lumen)
    rank = np.append(lumen, -math.inf)
    held = np.where(rank[in_lumen] >= rank[on_line], in_lumen, on_line)
    owner = numbers[held]
    if (held >= 0).any() and not (held >= 0).all():
        rows, columns = ndimage.distance_transform_edt(
            held < 0, return_distances=False, return_indices=True
        )
        owner = owner[rows, columns]
    return _Drawn(numbers[on_line].astype(np.int32), owner.astype(np.int32))


def _thinned(on_line: np.ndarray) -> np.ndarray:
    """What is left of centre lines when they are thinned to one pixel."""
    return skeletonize(on_line >= 0, method="lee").astype(bool)


def _zone(free: np.ndarray, fovea: tuple[int, int] | None, erosion_px: int) -> np.ndarray:
    """The part of the free pixels that stays connected to the pixel ``fovea`` (row,
    column) when ``erosion_px`` pixels are taken from the edge of what is free, with
    those pixels given back inside what is free. Nothing where the fovea is not on the
    grid, or not in what is left."""
    zone = np.zeros(free.shape, dtype=bool)
    if fovea is None:
        return zone
    cross = ndimage.generate_binary_structure(2, 1)
    core = ndimage.binary_erosion(free, structure=cross, iterations=erosion_px)
    parts, _ = ndimage.label(core)
    if not parts[fovea]:
        return zone
    grown = ndimage.binary_dilation(
        parts == parts[fovea], structure=cross, iterations=erosion_px
    )
    return grown & free


def _fovea(scan: _Scan) -> tuple[int, int] | None:
    """The fine pixel of the field that holds the centre of the fovea, as (row,
    column), or None where the field does not hold it or the network names none."""
    grid = scan.scene.grid
    place = scan.scene.meta["anat"].get("fovea")
    try:
        x, y = (float(part) for part in place)
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(x) and math.isfinite(y)):
        return None
    row = math.floor(float(grid.row(y)) - grid.margin_px)
    column = math.floor(float(grid.column(x)) - grid.margin_px)
    if not (0 <= row < scan.side and 0 <= column < scan.side):
        return None
    return row, column


def _inside(scan: _Scan, polygon_mm: Any) -> np.ndarray:
    """The fine pixels of the field whose centres lie inside a closed polygon of
    points (x, y) in mm, by the rule of even and odd."""
    grid, side = scan.scene.grid, scan.side
    points = np.asarray(polygon_mm, dtype=np.float64)
    column = grid.column(points[:, 0]) - grid.margin_px
    row = grid.row(points[:, 1]) - grid.margin_px
    crossings = np.zeros((side, side + 1), dtype=np.int32)
    for number in range(len(points)):
        (x0, y0), (x1, y1) = (
            (column[at], row[at]) for at in (number, (number + 1) % len(points))
        )
        if y0 == y1:
            continue
        low, high = min(y0, y1), max(y0, y1)
        first = max(math.ceil(low - 0.5), 0)
        last = min(math.ceil(high - 0.5), side)
        if first >= last:
            continue
        centres = np.arange(first, last) + 0.5
        crossed = x0 + (centres - y0) * (x1 - x0) / (y1 - y0)
        beyond = np.clip(np.ceil(crossed - 0.5), 0, side).astype(np.int64)
        np.add.at(crossings, (np.arange(first, last), beyond), 1)
    return (np.cumsum(crossings[:, :side], axis=1) % 2).astype(bool)


# ----------------------------------------------------------------------------
# the labels of a policy
# ----------------------------------------------------------------------------
def _medians(group: np.ndarray, value: np.ndarray, groups: int) -> np.ndarray:
    """The median of the values of every group, NaN for a group without a value."""
    order = np.lexsort((value, group))
    group, value = group[order], value[order]
    first = np.searchsorted(group, np.arange(groups), side="left")
    count = np.searchsorted(group, np.arange(groups), side="right") - first
    median = np.full(groups, np.nan)
    some = count > 0
    lower = first[some] + (count[some] - 1) // 2
    upper = first[some] + count[some] // 2
    median[some] = 0.5 * (value[lower] + value[upper])
    return median


def _picture_statistics(scan: _Scan, name: str, slab: str) -> tuple[float, float]:
    """The mean and the standard deviation of the grey of the picture of a slab."""
    if slab not in scan.shot.images:
        raise ValueError(
            f"The policy {name!r} counts its level in standard deviations of the grey of "
            f"the picture of the slab {slab!r} (level_unit 'sd'), and the shot has no "
            f"picture of that slab. Its pictures: {list(scan.shot.images)}."
        )
    picture = np.asarray(scan.shot.images[slab], dtype=np.float64)
    return float(picture.mean()), float(picture.std())


def _chosen(scan: _Scan, name: str, record: Policy) -> np.ndarray:
    """The pieces of a scene that a policy chooses in a shot, by its own record and
    without the policies that it adds: a truth value for every piece."""
    vessels, pieces = scan.vessels, scan.scene.pieces
    of_slab = _of_slab(scan, record.slab)
    candidates = vessels.reaches[record.slab] & np.isin(pieces.kind, record.kinds)
    if record.drawn_only:
        candidates &= vessels.drawn
    place = (vessels.row, vessels.column)
    before_gain = of_slab.expected[place].astype(np.float64)
    in_noise = of_slab.gain * before_gain / of_slab.level[place]
    clause = None
    if record.seen and of_slab.removed is not None:
        clause = before_gain > of_slab.removed[place]
    level = None
    if record.level != 0:
        level = in_noise
        if record.level_unit == "sd":
            mean, spread = _picture_statistics(scan, name, record.slab)
            if spread == 0:
                return np.zeros(len(pieces), dtype=bool)
            level = (scan.grey(of_slab.gain * before_gain) - mean) / spread

    if not record.whole:
        chosen = candidates.copy()
        if record.lumen_um > 0:
            chosen &= vessels.lumen_um >= record.lumen_um
        if record.seen:
            chosen &= in_noise >= 1.0
        if clause is not None:
            chosen &= clause
        if level is not None:
            chosen &= level >= record.level
        return chosen

    nameless = candidates & (vessels.vessel < 0)
    if nameless.any():
        raise ValueError(
            f"The policy {name!r} keeps or drops whole vessels (whole), and "
            f"{int(nameless.sum())} of the pieces of the beds that it could mark have "
            "no strand, the name of a whole vessel of a bed: the network gives none "
            "(strand -1). A policy with whole=False asks each piece by itself."
        )
    counted = candidates & vessels.in_field
    group, weight = vessels.vessel[counted], vessels.length_um[counted]
    groups = int(vessels.vessel.max()) + 1 if len(vessels.vessel) else 0
    length = np.bincount(group, weight, groups)
    in_field = length > 0

    def over_the_vessel(values: np.ndarray) -> np.ndarray:
        total = np.bincount(group, weight * values[counted], groups)
        return np.divide(total, length, out=np.zeros(groups), where=in_field)

    keep = in_field.copy()
    if record.lumen_um > 0:
        lumen = _medians(group, vessels.lumen_um[counted], groups)
        keep &= np.nan_to_num(lumen, nan=-math.inf) >= record.lumen_um
    if record.seen:
        keep &= over_the_vessel(in_noise) >= 1.0
    if clause is not None:
        keep &= over_the_vessel(clause.astype(np.float64)) > 0.5
    if level is not None:
        keep &= over_the_vessel(level) >= record.level
    chosen = candidates.copy()
    chosen[candidates] = keep[vessels.vessel[candidates]]
    return chosen


def _stroke_px(scan: _Scan, name: str, record: Policy, chosen: np.ndarray) -> np.ndarray:
    """The width in pixels of the picture with which a policy draws each of the pieces
    that it chose: max(1, sqrt(w0^2 + (a d)^2) / pixel - margin) for the lumen d."""
    w0_um, a, margin_px = record.stroke
    lumen = scan.vessels.lumen_um[chosen]
    width = np.maximum(
        1.0, np.sqrt(w0_um * w0_um + (a * lumen) ** 2) / scan.pixel_um - margin_px
    )
    if len(width) and float(width.max()) > scan.pixels:
        raise ValueError(
            f"Field 'stroke' of the policy {name!r} is {record.stroke!r}: it draws a "
            f"vessel of {float(lumen.max()):g} um {float(width.max()):g} pixels wide, "
            f"wider than the {scan.pixels} pixels of the picture."
        )
    return width


def _policy_label(
    scan: _Scan,
    name: str,
    policies: Mapping[str, Policy],
    lines: Mapping[str, tuple[np.ndarray, np.ndarray]],
    zone_visible: np.ndarray,
) -> np.ndarray:
    """The label of one policy on the grid of the exported picture.

    ``lines`` holds for a slab the piece on every pixel of its centre lines and what
    is left of the lines when they are thinned, and ``zone_visible`` is the zone that
    the picture of the slab of the policy shows.
    """
    record = policies[name]
    chosen = _chosen(scan, name, record)
    for added in record.add:
        chosen |= _chosen(scan, added, policies[added])
    shape = (scan.pixels, scan.pixels)
    if record.draw == "line":
        piece, thinned = lines[record.slab]
        label = thinned & np.append(chosen, False)[piece]
    elif record.draw == "stroke":
        start, end = scan.ends(scan.pixels / scan.side)
        width = _stroke_px(scan, name, record, chosen)
        label = raster.strokes(start[chosen], end[chosen], width, shape) >= 0
    else:
        of_slab = _of_slab(scan, record.slab)
        if of_slab.nearest is None:
            label = np.zeros(shape, dtype=bool)
        else:
            if record.grey is None:
                marked = _visible(of_slab, record.expected_level)
            else:
                _, seen = _seen_pixels(of_slab)
                flow = of_slab.gain * of_slab.expected
                marked = seen & (flow >= of_slab.level) & (scan.grey(flow) >= record.grey)
            label = _share(scan, marked & np.append(chosen, False)[of_slab.owner]) >= 0.5
    if record.ring_um > 0:
        if not zone_visible.any():
            return np.zeros(shape, dtype=bool)
        away_um = ndimage.distance_transform_edt(~zone_visible) * scan.pixel_um
        label &= ~zone_visible & (away_um <= record.ring_um)
    return label


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def _settings(scene: Scene, shot: Shot) -> Acquisition:
    """The settings of the scan of a shot, from its record; ``ValueError`` for a shot
    that was not made of the scene, and ``NotImplementedError`` for one with a setting
    for which the labels have no step."""
    preset, record = scene.preset, shot.record
    try:
        acquisition = Acquisition(**record["acquisition"])
        made_with = (
            record["preset"],
            float(record["beam_um"]),
            float(record["plateau_gain"]),
            float(record["white"]),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(
            "The record of the shot does not say how the shot was made: labels reads "
            "its 'preset', 'acquisition', 'beam_um', 'plateau_gain' and 'white'. "
            f"({type(error).__name__}: {error})"
        ) from error
    of_scene = (
        preset.name,
        beam_um(preset, acquisition),
        plateau_gain(preset, acquisition.speckle),
    )
    if not 0 < of_scene[2] < math.inf:
        raise ValueError(
            f"The preset {preset.name!r} sees looks_max = {preset.looks_max} looks: a "
            "scan with speckle then has no unit V, and labels cannot be made for it."
        )
    same = made_with[0] == of_scene[0] and all(
        math.isclose(one, other, rel_tol=1e-9, abs_tol=0.0)
        for one, other in zip(made_with[1:3], of_scene[1:])
    )
    shape = (preset.export_pixels, preset.export_pixels)
    if not same or any(np.shape(picture) != shape for picture in shot.images.values()):
        raise ValueError(
            "The shot is not a scan of this scene: its record names the preset "
            f"{made_with[0]!r} with a beam of {made_with[1]:g} um and a unit V of "
            f"{made_with[2]:g}, and the scene has the preset {of_scene[0]!r}, which "
            f"gives a scan with these settings a beam of {of_scene[1]:g} um, a unit V "
            f"of {of_scene[2]:g} and pictures of {shape[0]} pixels a side."
        )
    for name, (off, step) in _WITHOUT_A_STEP.items():
        value = getattr(acquisition, name)
        if value != off:
            raise NotImplementedError(
                f"The labels have no step for {step} yet: they take a shot with "
                f"{name} = {off!r} only, and this shot was made with {name} = {value!r}."
            )
    return acquisition


def _check_filters(scene: Scene, beam_fwhm_um: float) -> None:
    """Refuse a preset or a beam with a filter that an acquisition does not take either:
    the smoothing of a picture, and the beam of the shot, with a sigma of more pixels
    than a Gaussian filter of the instrument may have. No shot of the acquisition is
    refused here; a shot that is given with another scene of its name can be. What the
    labels expect of a picture is smoothed on the fine grid, with four times as many
    of its pixels."""
    preset = scene.preset
    smooth = preset.smooth_px
    if not 0 <= smooth <= _MOST_SIGMA_PX:
        raise ValueError(
            f"Field 'smooth_px' of the preset {preset.name!r} is {smooth!r}; the labels "
            f"take what an acquisition takes: 0 to {_MOST_SIGMA_PX:g} pixels."
        )
    widest = max(beam_sigmas_px(preset, beam_fwhm_um))
    if widest > _MOST_SIGMA_PX:
        raise ValueError(
            f"The beam of the shot is {beam_fwhm_um:g} um wide (beam_fwhm_um and "
            f"scan_duty of the preset {preset.name!r}, with the defocus_um of the "
            f"scan), a sigma of {widest:g} fine pixels along its fast axis; the labels "
            f"take what an acquisition takes: {_MOST_SIGMA_PX:g} fine pixels at the most."
        )


def _asked(preset: Preset, shot: Shot, slabs: Sequence[str] | None) -> list[str]:
    """The names of the slabs that labels are asked for, each once: by default those
    of the pictures of the shot, in the order of the preset."""
    if slabs is None:
        return [name for name in preset.slabs if name in shot.images]
    if isinstance(slabs, str) or not isinstance(slabs, Sequence) or not len(slabs):
        raise ValueError(
            "The slabs of the labels are a list of names of slabs of the preset, one or "
            f"more, or None for those of the pictures of the shot; got {slabs!r}. The "
            f"preset {preset.name!r} has: {list(preset.slabs)}."
        )
    for name in slabs:
        if not isinstance(name, str) or name not in preset.slabs:
            raise ValueError(
                f"The preset {preset.name!r} has no slab {name!r}. Its slabs: "
                f"{list(preset.slabs)}."
            )
    return list(dict.fromkeys(slabs))


def _label_names(names: Sequence[str]) -> set[str]:
    """The names of the labels that are no policy labels, for the slabs asked for."""
    found = set()
    for pattern, entry in LABELS.items():
        if "<slab>" in pattern:
            found |= {pattern.replace("<slab>", name) for name in names}
        elif "<n>" in pattern:
            found |= {
                pattern.replace("<n>", str(bed)) for bed in range(len(interchange.BEDS) + 1)
            }
        elif entry["slabs"] == _NO_SLAB:
            found.add(pattern)
    return found


def _policies_asked(
    policies: Mapping[str, Policy] | bool, scene: Scene, names: Sequence[str]
) -> tuple[dict[str, Policy], dict[str, Policy]]:
    """The policies whose labels are made, and all the records by which they are made:
    those of the table whose slab was asked for, or those of a mapping."""
    if isinstance(policies, (bool, np.bool_)):
        known = dict(POLICIES) if policies else {}
        of_preset = scene.preset.slabs
        asked = {
            name: record
            for name, record in known.items()
            if record.slab in names
            and all(
                added not in known or known[added].slab in of_preset for added in record.add
            )
        }
    elif isinstance(policies, Mapping):
        known = asked = dict(policies)
        taken = _label_names(names)
        for name, record in asked.items():
            if not _is_word(name) or name in taken or name.endswith("_fine"):
                raise ValueError(
                    f"A policy is given under a name of its own, a word of letters, "
                    f"digits and underscores that is no name of another label; got "
                    f"{name!r}."
                )
            if not isinstance(record, Policy):
                raise ValueError(
                    f"The policy {name!r} is a labels.Policy; got a value of the type "
                    f"{type(record).__name__}."
                )
            if record.slab not in names:
                raise ValueError(
                    f"The policy {name!r} is for the slab {record.slab!r}, which is not "
                    f"among the slabs that labels are asked for: {list(names)}."
                )
    else:
        raise ValueError(
            "policies takes True for the policies of labels.POLICIES, False for none, "
            f"or a dict of names and labels.Policy records; got {policies!r}."
        )
    for name, record in asked.items():
        for added in record.add:
            if added not in known or known[added].slab not in scene.preset.slabs:
                raise ValueError(
                    f"The policy {name!r} adds the vessels of the policy {added!r}, "
                    "which is not among the policies given, or is for a slab that the "
                    f"preset {scene.preset.name!r} does not have."
                )
    if asked and scene.legacy:
        raise ValueError(
            "No policy label can be made for this scene: its network is of before the "
            "exchange format had a version (scene.legacy_network), and its pieces have "
            "no strand, the name of a whole vessel of a bed, which a policy keeps or "
            "drops. labels(..., policies=False) gives every other label."
        )
    return asked, known


# ----------------------------------------------------------------------------
# the labels of a shot
# ----------------------------------------------------------------------------
def labels(
    scene: Scene,
    shot: Shot,
    slabs: Sequence[str] | None = None,
    fine: bool = False,
    policies: Mapping[str, Policy] | bool = True,
) -> dict[str, np.ndarray]:
    """The labels of one shot of a scene, by their names, on the grid of the exported
    picture: what the network holds there, what the picture is expected to show of it,
    and what the graders of a label set would mark.

    ``shot`` is a scan of ``scene`` (:func:`~vivarium_eye_vessels.octa.acquire.acquire`).
    ``slabs`` names the slabs of the preset for which labels are wanted, by default
    those of the pictures of the shot. With ``fine`` every label that is a share or a
    truth value of a place is returned on the fine grid of the field as well, four
    times the A-scans a side, under ``<name>_fine``. ``policies`` is True for the
    policies of ``POLICIES`` (those whose slab was asked for), False for none, or a
    dict of names and :class:`Policy` records, each of which gives a label under its
    name. ``LABELS`` describes every label; the head of the module says how each is
    made.

    The arrays are the caller's own. Neither the scene nor the shot is changed, but
    for what the scene keeps for the beam of the shot. Of a shot the labels read its
    record and not its noise: two scans of a scene with the same settings have the
    same labels, but for what the seed of a scan puts into its record (where the
    shadows of its floaters lie, which lower the level of its noise, and the white of
    a device that sets it for every picture) and for a policy that counts its level in
    standard deviations of the grey of the picture.

    ``ValueError`` is raised for what is no scene and no shot, for a shot that was not
    made of the scene, for a slab that the preset does not have (the message names the
    slabs that it has), and for policies that cannot be drawn, as the head of the
    module lists them. ``NotImplementedError`` is raised for a shot with motion or a
    blink.
    """
    if not isinstance(scene, Scene):
        raise ValueError(
            "Labels are those of a shot of a Scene (scene.build_scene); got a value of "
            f"the type {type(scene).__name__} for the scene."
        )
    if not isinstance(shot, Shot):
        raise ValueError(
            "Labels are those of a Shot of a scene (acquire.acquire); got a value of "
            f"the type {type(shot).__name__} for the shot."
        )
    if not isinstance(fine, (bool, np.bool_)):
        raise ValueError(f"fine takes True or False; got {fine!r}.")
    acquisition = _settings(scene, shot)
    _check_filters(scene, float(shot.record["beam_um"]))
    names = _asked(scene.preset, shot, slabs)
    asked, known = _policies_asked(policies, scene, names)

    tree_roles = tuple(int(role) for role in interchange.TREE_ROLES)
    with np.errstate(under="ignore"):
        vessels = scene.kept(
            ("labels: the pieces", tree_roles), lambda: _vessels(scene, tree_roles)
        )
        scan = _Scan(scene, shot, acquisition, vessels, {})
        out: dict[str, np.ndarray] = {}
        _exact(out, scan, names, bool(fine))
        kind_of = np.append(scene.pieces.kind, 0).astype(np.uint8)
        drawn = {name: _drawn_on(scan, vessels.reaches[name], scan.pixels) for name in names}
        lines = {name: (drawn[name].on_line, _thinned(drawn[name].on_line)) for name in names}
        for name in names:
            on_line, thinned = lines[name]
            lumen_um = np.append(vessels.lumen_um, 0.0)[on_line]
            out[f"centreline_{name}"] = np.where(thinned, lumen_um, 0.0).astype(np.float32)
        of_all = _lines_on(scan, vessels.drawable, scan.pixels)
        out["centreline_kind"] = np.where(_thinned(of_all), kind_of[of_all], 0).astype(
            np.uint8
        )

        fovea = _fovea(scan)
        zone_visible = {}
        for name in names:
            free = scene.slabs[name].lumen < _FREE_BELOW * raster.COVER_FULL
            erosion = max(1, round(_ZONE_EROSION_UM / scene.grid.fine_um))
            _put(out, scan, f"zone_{name}", _zone(free, fovea, erosion), bool(fine))
        outline = scene.meta["avascular_zone"]["outline_mm"]
        inside = np.zeros((scan.side, scan.side), dtype=bool)
        if outline is not None:
            inside = _inside(scan, outline)
        _put(out, scan, "zone_outline", inside, bool(fine))

        for name in names:
            visible = _visible(_of_slab(scan, name))
            _put(out, scan, f"visible_{name}", visible, bool(fine))
            out[f"visible_kind_{name}"] = np.where(
                out[f"visible_{name}"], kind_of[drawn[name].owner], 0
            ).astype(np.uint8)
            erosion = max(1, round(_VISIBLE_ZONE_EROSION_UM / scene.grid.fine_um))
            _put(
                out, scan, f"zone_visible_{name}", _zone(~visible, fovea, erosion), bool(fine)
            )
            zone_visible[name] = out[f"zone_visible_{name}"]

        for name, record in asked.items():
            out[name] = _policy_label(scan, name, known, lines, zone_visible[record.slab])
    return out


def _exact(out: dict[str, np.ndarray], scan: _Scan, names: Sequence[str], fine: bool) -> None:
    """Enter the labels that are geometry alone: the lumen of every slab asked for, of
    every kind and of every bed, the vessels without flow, and the calibre."""
    scene, vessels = scan.scene, scan.vessels
    full = np.float32(raster.COVER_FULL)
    for name in names:
        lumen = scene.slabs[name].lumen.astype(np.float32) / full
        _put(out, scan, f"lumen_{name}", lumen, fine)
    cover = scene.kept(
        "labels: the cover of every kind and bed", lambda: _cover_by_group(scene)
    )
    by_name = {
        **{
            f"lumen_{interchange.KIND_NAMES[kind]}": cover["kind"][number]
            for number, kind in enumerate(_KINDS)
        },
        **{f"bed_{bed}": cover["bed"][bed] for bed in range(len(cover["bed"]))},
        "no_flow": cover["no_flow"],
    }
    for name, of_group in by_name.items():
        _put(out, scan, name, scan.as_acquired(of_group).astype(np.float32) / full, fine)

    start, end = scan.ends(scan.pixels / scan.side)
    index = np.flatnonzero(vessels.drawable)
    width_px = 2.0 * scene.pieces.drawn_um[index] / scan.pixel_um
    lumen_um = vessels.lumen_um[index]
    widest = raster.strokes(
        start[index], end[index], width_px, (scan.pixels, scan.pixels), rank=lumen_um
    )
    out["calibre"] = raster.values_of(widest, lumen_um.astype(np.float32))
