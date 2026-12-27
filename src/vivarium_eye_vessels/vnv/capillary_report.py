"""The capillary beds of the model, measured: the ``vnv_capillary_report`` command.

    vnv_capillary_report                                    # eight eyes, seeds 2001 to 2008
    vnv_capillary_report --seeds 2001-2004 --no-far-fields --output-dir out/four
    vnv_capillary_report --seeds 11,12 --field 0,0,1.2 --no-far-fields   # one small field
    vnv_capillary_report --networks DIRECTORY --measured report.json
    vnv_capillary_report --resume                           # go on where a run was cut

or, from Python::

    from vivarium_eye_vessels.vnv import capillary_report

    evaluation = capillary_report.evaluate("out/beds")
    evaluation.summaries["3 mm at the fovea", "every row drawn"]

A field of an eye with its capillary beds is a network
(:mod:`~vivarium_eye_vessels.retina.capillaries`), and
:mod:`~vivarium_eye_vessels.vnv.capillary_anatomy` measures on a network what anatomy
has measured in the retina. This module grows several eyes, builds fields of them,
takes every measurement that a field holds, and writes what it found beside the value
of each quantity (``capillary_anatomy.TARGETS``). In this order:

1. **The measuring functions on networks of another maker.** The pattern of the beds
   was measured on the networks of the generator with which it was built, by a code
   that was written apart from it. Given those networks in the exchange format
   (``--networks``) and the report of that measurement (``--measured``), the functions
   of the package are run on them and their numbers stand beside the numbers that were
   measured, row by row. Where the two differ, a definition differs or a function is
   wrong, and this is read before anything else.
2. **The eyes of the package.** Every eye as a field of 3 mm at the fovea and as one of
   4 mm at (0.5, 0), with every row of its node table drawn, and again with the rule of
   kept segments and stems; with the flow solved. Each quantity is read on the field
   that its definition names. **No field of a report has side trees**, here and in the
   steps below, whatever the default of the beds is (``WITHOUT_SIDE_TREES``): the rows
   were set on beds without them, and several read the drawn vessels or the capillaries
   by their roles, of which a piece of a side tree is neither. For the same reason a
   network that is given and has them is refused (:func:`network_names`).
3. **Reach and cost.** Every field is built a second time with less tissue about it (a
   halo of 0.6 mm), and the place of the innermost vessel that differs says how far
   the rules of the beds reached into what that smaller build saved. That is a reach
   from a halo of 0.6 mm, and no difference between two builds with the halo that a
   field has by default. Whether the default halo holds the rules is asked apart: the
   fields of the first eye are built a third time with a halo that is 0.5 mm wider than
   the default, and what the two builds do not share is counted. With them the time of
   every build, and the memory of one.
4. **The fields away from the fovea**: 6 mm at the fovea, 4.5 mm on the nerve head and
   3 mm far temporal and superior, each under both rules, with what can be measured
   there.
5. **Pictures** of the superficial vessels and of the deep bed alone: the pieces of a
   field projected as lines of their lumen. They are geometry, no images of an
   instrument.

**What these numbers are.** Diagnostics, each with its definition. There is no sum of
them and no count of how many are met, and none is to be made: a row is read by
itself, and a model that is tuned to a table has been fitted to it. A quantity that is
*required* of any network (a count of 0, a ring that is closed) is no measurement of
an eye and is marked so.

**The reading of a row** is of the mean over the eyes against the tolerance of the
target: *inside*; *near*, when the mean lies outside the tolerance by less than the
standard deviation between the eyes; *outside*; *reported*, for a quantity without a
tolerance; *not measured*. Beside it stands the number of single eyes outside the
tolerance. A tolerance is that of ``TARGETS``, said for the mean of eight eyes.
Standard deviations are between eyes (ddof = 1).

**What a network does not allow is not measured.** A place that a field does not hold
(the window at 2 mm nasal in a field of 3 mm) is not measured there, nor a flow on a
network of another maker that was given without one, and ``refused.json`` holds the
reason.

The directory that is written holds ``summary.md``; ``values.csv`` with every number
of every network; ``rows.csv`` with the rows over the eyes of each field and table;
``reach_and_cost.csv``; ``report.json`` with what was run; ``refused.json``;
``pictures/``; and ``networks/`` with what was found of each network, kept as soon as
it is found, so that a run that was cut goes on where it stopped (``--resume``). It
changes no default of the model and writes nothing elsewhere.

**The directory of a run** is made, and a file is put into it, before an eye is grown;
one that cannot take files is refused then. A directory that holds what an earlier run
left is refused unless the run is to go on with it (``--resume``): records and pictures
of other eyes would otherwise stay beside the new summary. A record that an earlier
run kept is taken again only where it was made as this run would make it: with the same
settings, by the same version of the package and by the same code, which is told by
the SHA-256 of the source of the two modules that measure and of the modules that
build a field. The version alone cannot tell two states of an installation in place
apart. A record of other code is measured again, and the run says so.
"""

from __future__ import annotations

import hashlib
import json
import math
import operator
import os
import pickle
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import click
import numpy as np
import pandas as pd
from PIL import Image
from scipy.spatial import cKDTree

from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    capillaries,
    dataset,
    interchange,
    network,
    plexus,
    whatever_numpy_reports,
)
from vivarium_eye_vessels.retina.layers import LAYER_PARAMS, Layers
from vivarium_eye_vessels.vnv import capillary_anatomy as ca

Eye = tuple[dict[str, Any], pd.DataFrame]

CAVEAT = (
    "These numbers are diagnostics, each with its definition. There is no sum of them "
    "and no count of how many are met, and none is to be made: a row is read by itself. "
    "A quantity marked *required* is a condition on any network and no measurement of "
    "an eye. Whether the beds look like those of a retina is not decided here."
)

DEFAULT_SEEDS = tuple(range(2001, 2009))
# Where the command writes unless it is told otherwise: a directory below the working
# directory that the repository does not track (``.gitignore`` names it), because a
# report is data.
DEFAULT_DIRECTORY = "vnv_capillary_report"
# The two rules for what a network draws of the node table, by the value of the
# parameter ``stems``.
EVERY_ROW, STEMS = "every row drawn", "kept segments and stems"
TABLES = {EVERY_ROW: 0, STEMS: 1}
# Every field of a run is built with this parameter of the beds, whatever its default is.
WITHOUT_SIDE_TREES = {"side_trees": 0}
# mm: the halo with which a field is built a second time, to see how far the rules
# reach from it; what the largest such reach is to leave of the halo with which a field
# is built by default; and how much wider than that default the halo is with which the
# fields of the first eye are built a third time
REACH_HALO = 0.6
ROOM_TO_SPARE = 0.1
WIDER_BY = 0.5
# What a run writes into its directory: a directory that holds one of these holds what
# an earlier run left.
WRITTEN = (
    "summary.md",
    "values.csv",
    "rows.csv",
    "reach_and_cost.csv",
    "report.json",
    "refused.json",
    "pictures",
    "networks",
)
# What a build may cost on an idle machine, by the side of the field in mm: seconds and
# GB of memory
REQUIRED_COST = {3.0: (20.0, 1.0), 6.0: (60.0, 2.0)}
# What a field is called that was built on a layer model with a thicker critical
# thickness (:func:`thick_layers`).
THICK = "critical thickness two standard deviations above the mean"
# mm: two pieces are the same when their ends agree so far; two lumens when their radii do
_SAME_PLACE = 1e-6
_SAME_RADIUS = 1e-9
# um per pixel of a picture, and the bed labels that each picture shows
PICTURE_UM = 3.0
PICTURES = {
    "superficial": (interchange.NFL_BED, interchange.SUPERFICIAL),
    "deep": (interchange.DEEP,),
}
_GROWN = (interchange.SUPERFICIAL, interchange.INTERMEDIATE, interchange.DEEP)
_BEDS = {
    interchange.SUPERFICIAL: "superficial",
    interchange.INTERMEDIATE: "intermediate",
    interchange.DEEP: "deep",
}
_RING = (0.5, 1.4)
_BANDS_BEHIND_THE_RING = ((10.0, 30.0), (30.0, 60.0), (60.0, 100.0), (100.0, 150.0))
# mm from the fovea: the rings in which the intermediate bed is followed outward
_OUTWARD = tuple(np.arange(3.5, 9.01, 0.5).round(2).tolist())
# the rings of them in which the length of the bed is given as a share of its plateau
_SHARES_OUTWARD = ("4.5-5", "6-6.5", "7.5-8")
_PERCENT = 100.0


# ----------------------------------------------------------------------------
# fields
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Field:
    """A square field of an eye: its name, its centre (a point in mm, or ``"disc"`` for
    the centre of the nerve head of the eye), its side in mm, and the targets whose
    rows are read on it."""

    name: str
    centre: tuple[float, float] | str
    side: float
    shows: tuple[str, ...]

    def centre_of(self, anatomy: Mapping[str, Any]) -> tuple[float, float]:
        """The centre of the field in an eye with this anatomy, mm."""
        if isinstance(self.centre, str):
            if self.centre != "disc":
                raise ValueError(
                    f"A field lies at a point (x, y) in mm or at 'disc'; got {self.centre!r}."
                )
            return float(anatomy["disc"][0]), float(anatomy["disc"][1])
        return float(self.centre[0]), float(self.centre[1])


# The targets that are read in the window of 1 mm at 2 mm nasal, which a field of 4 mm
# at (0.5, 0) holds and one of 3 mm at the fovea does not; those read at the fovea, in
# the ring about it or over a field of 3 mm; and those of the fields away from it.
_AT_2MM_NASAL = ("A1", "A2", "A3", "A4", "A5", "A10", "M3")
_AWAY = ("C3", "C4", "C5", "C6", "C7", "K1")
_AT_THE_FOVEA = tuple(
    name
    for name in ca.TARGETS
    if name not in _AT_2MM_NASAL and name not in _AWAY and name != "D1"
)


def field_of(text: str) -> Field:
    """The field that a text names, ``"X,Y,SIDE"``: the centre and the side of a square
    in mm. It shows the rows of every target, and what it does not hold is not
    measured there."""
    try:
        x, y, side = (float(part) for part in text.split(","))
    except ValueError:
        raise ValueError(
            f"A field is X,Y,SIDE, its centre and its side in mm; got {text!r}."
        ) from None
    if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(side) and side > 0):
        raise ValueError(
            f"A field has a centre of two finite numbers and a side above 0; got {text!r}."
        )
    return Field(f"{side:g} mm at ({x:g}, {y:g})", (x, y), side, tuple(ca.TARGETS))


def on_the_fine_mesh(fields: Iterable[Field]) -> None:
    """Hold fields to the tissue on which capillary beds are grown, before an eye is
    grown: every field that lies at a point, with its margin, has to lie on the finely
    meshed part of the retina as the growth engine lays it by default
    (``capillaries.check_field``), or ``ValueError`` names the field that does not. A
    field on the nerve head lies where the eye has its disc and is held when it is
    built."""
    of_the_default_eye = {"params": plexus.parameters()}
    for named in fields:
        if not isinstance(named.centre, str):
            capillaries.check_field(of_the_default_eye, named.centre, named.side, None)


def _fields(given: Any, what: str) -> tuple[Field, ...]:
    """Fields of the report as a tuple, or an error that says what they have to be."""
    try:
        listed = tuple(given)
    except TypeError:
        listed = (given,)
    if not all(isinstance(named, Field) for named in listed):
        raise ValueError(
            f"{what} are given as capillary_report.Field, each a name, a centre, a side "
            f"and the targets that it shows (field_of makes one of a text); got {given!r}."
        )
    return listed


FOVEA = Field("3 mm at the fovea", (0.0, 0.0), 3.0, _AT_THE_FOVEA)
NASAL = Field("4 mm at (0.5, 0)", (0.5, 0.0), 4.0, _AT_2MM_NASAL)
WIDE = Field(
    "6 mm at the fovea", (0.0, 0.0), 6.0, ("K1", "H5", "I1", "I2", "H2", "H3", "E1", "H9")
)
DISC = Field("4.5 mm on the nerve head", "disc", 4.5, ("C4", "C5", "C6", "H2", "H3", "E1"))
TEMPORAL = Field("3 mm at (-4.24, 4.24)", (-4.24, 4.24), 3.0, ("C3", "C7", "H2", "H3", "E1"))
FIELDS = (FOVEA, NASAL)
FAR_FIELDS = (WIDE, DISC, TEMPORAL)


# ----------------------------------------------------------------------------
# rows: the numbers of every target, each with its tolerance
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Tolerance:
    """The values that a tolerance takes, ``low`` to ``high`` with both ends, and the
    numbers of the target from which it was made, as they stand in its text."""

    low: float
    high: float
    stated: tuple[str, ...]

    def beyond(self, value: float) -> float:
        """How far a value lies outside the tolerance; 0 inside it."""
        return max(self.low - value, value - self.high, 0.0)

    def words(self) -> str:
        """The tolerance in words."""
        if math.isinf(self.low):
            return f"at most {self.high:.4g}"
        if math.isinf(self.high):
            return f"at least {self.low:.4g}"
        return f"{self.low:.4g} to {self.high:.4g}"


def _stated(text: str) -> float:
    return float(text.replace(",", ""))


def within(value: str, by: str | None = None, percent: str | None = None) -> Tolerance:
    """The tolerance of a value within a distance of it or within a share of it. The
    numbers are given as the text of the target has them."""
    middle = _stated(value)
    if (by is None) == (percent is None):
        raise ValueError("A tolerance about a value is a distance or a share, one of them.")
    if by is not None:
        return Tolerance(middle - _stated(by), middle + _stated(by), (value, by))
    span = abs(middle) * _stated(percent or "0") / _PERCENT
    return Tolerance(middle - span, middle + span, (value, f"{percent} %"))


def between(low: str, high: str) -> Tolerance:
    """The tolerance from one number of the text of a target to another."""
    return Tolerance(_stated(low), _stated(high), (low, high))


def at_most(high: str) -> Tolerance:
    """The tolerance up to a number of the text of a target."""
    return Tolerance(-math.inf, _stated(high), (high,))


def at_least(low: str) -> Tolerance:
    """The tolerance from a number of the text of a target up."""
    return Tolerance(_stated(low), math.inf, (low,))


def answered(word: str) -> Tolerance:
    """The tolerance of a question that an eye answers with 1 where the text of a target
    asks for the word, and with 0 otherwise."""
    return Tolerance(1.0, math.inf, (word,))


@dataclass(frozen=True)
class Row:
    """One number of a target: the target, what the number is, the key under which
    :func:`measure` gives it, its unit and its tolerance (None for a number that is
    reported). ``beside`` marks a number that is no part of the target: another
    reading of the same quantity, or what the number of the target is a share of."""

    target: str
    name: str
    key: str
    unit: str = ""
    tolerance: Tolerance | None = None
    beside: bool = False


def _by_bed(
    target: str,
    unit: str,
    tolerances: Sequence[Tolerance | None],
    beds: Sequence[int] = _GROWN,
    suffix: str = "",
    beside: bool = False,
    note: str = "",
) -> list[Row]:
    """The rows of a target that has one number per bed."""
    return [
        Row(
            target,
            f"bed {bed}{note}",
            f"{target}.bed{bed}{suffix}",
            unit,
            tolerance,
            beside,
        )
        for bed, tolerance in zip(beds, tolerances)
    ]


_NONE3: tuple[None, None, None] = (None, None, None)
_ALL_BEDS = interchange.BEDS
_CHAN = ("21.0", "26.9", "23.6", "21.7")
_DEVICES = tuple(ca.SLAB_RULES)

ROWS: tuple[Row, ...] = (
    *_by_bed("A1", "mm/mm2", [within(v, percent="12") for v in _CHAN], _ALL_BEDS),
    *(
        Row("A2", f"layer {k}", f"A2.layer{k}", "mm/mm2", within(v, percent="12"))
        for k, v in enumerate(_CHAN)
    ),
    *_by_bed(
        "A3",
        "um2",
        [within(v, percent="25") for v in ("4,940", "3,954", "5,424", "6,867")],
        _ALL_BEDS,
    ),
    *_by_bed("A3", "um2", [None] * 4, _ALL_BEDS, ".window", True, ", the window alone"),
    *_by_bed("A4", "", [at_least("0.60"), *[at_least("0.85")] * 3], _ALL_BEDS),
    *_by_bed("A4", "", [None] * 4, _ALL_BEDS, ".share", True, ", the share itself"),
    Row("A5", "mean", "A5.mean", "um", within("6.5", by="0.4")),
    Row("A5", "standard deviation", "A5.sd", "um", within("0.9", by="0.3")),
    *_by_bed("A5", "um", _NONE3, suffix=".mean", beside=True, note=", mean"),
    Row("A6", "share of junctions of four or more", "A6.four_or_more", "", at_most("0.10")),
    Row("A6", "length between junctions", "A6.length_um", "um"),
    Row("A7", "length over chord", "A7.length_over_chord", "", at_least("1.10")),
    *_by_bed("A8", "", _NONE3, note=", spread between the eyes"),
    Row("A8", "the three together, spread between the eyes", "A8.sum"),
    Row("A9", "intermediate over superficial", "A9.ratio"),
    *_by_bed("A10", "per mm2", [at_most("0")] * 3),
    Row("B1", "superficial bed, 0 to 45 um", "B1.bed1", "mm/mm2", between("28", "37")),
    Row("B2", "first 200 um over the plateau", "B2.ratio", "", within("0.78", by="0.08")),
    Row("B3", "300 to 400 um", "B3.300-400", "mm/mm2", within("35", percent="20")),
    Row("B3", "400 to 800 um", "B3.400-800", "mm/mm2", within("46", percent="20")),
    Row("B4", "30 to 300 um outside the zone", "B4.30-300", "cos2"),
    *(
        Row("B4", f"{lo:g} to {hi:g} um", f"B4.{lo:g}-{hi:g}", "cos2")
        for lo, hi in _BANDS_BEHIND_THE_RING
    ),
    Row("C1", "first maximum", "C1.peak1", "um", within("67", by="12")),
    Row("C1", "second maximum", "C1.peak2", "um", within("115", by="12")),
    Row("C1", "third maximum", "C1.peak3", "um", within("157", by="12")),
    Row("C2", "bed 1 to bed 2", "C2.1to2", "um", within("48", by="8")),
    Row("C2", "bed 2 to bed 3", "C2.2to3", "um", within("42", by="8")),
    Row("C3", "below 26 % of the plateau", "C3.below26", "mm", within("6.0", by="0.8")),
    Row("C3", "below 10 % of the plateau", "C3.below10", "mm", within("8.2", by="0.8")),
    Row("C3", "outermost ring that the field holds, to", "C3.followed_to", "mm", beside=True),
    Row("C3", "plateau of the intermediate bed", "C3.plateau", "mm/mm2", beside=True),
    *(
        Row("C3", f"share of the plateau at {ring} mm", f"C3.share.{ring}", beside=True)
        for ring in _SHARES_OUTWARD
    ),
    *(
        Row("C4", f"{extra:g} mm beyond the disc", f"C4.{extra:g}", "um", between("30", "42"))
        for extra in (0.25, 0.5, 0.75, 1.0)
    ),
    Row("C5", "share below the layer", "C5.below", "%", at_most("1")),
    Row("C6", "capillaries on the nerve head", "C6.on_the_head", "mm/mm2", at_least("5")),
    Row("C7", "share of the field with the deep bed", "C7.deep_cover", "", at_least("0.99")),
    Row("C7", "intermediate bed at the centre", "C7.bed2", "mm/mm2"),
    Row("C7", "share of the field with the intermediate bed", "C7.bed2_cover", beside=True),
    Row("D1", "mean area", "D1.mean", "mm2", within("0.278", by="0.025")),
    Row("D1", "standard deviation of the area", "D1.sd", "mm2", between("0.08", "0.12")),
    Row("D2", "acircularity at 10 um", "D2.acircularity", "", between("1.10", "1.22")),
    Row("D2", "axis ratio", "D2.axis_ratio", "", between("1.12", "1.24")),
    Row(
        "D2",
        "interquartile range of the long axis",
        "D2.long_axis_iqr",
        "degrees",
        between("40", "56"),
    ),
    Row("D2", "area of the zone", "D2.area_mm2", "mm2", beside=True),
    Row("D3", "deepest point inside the outline", "D3.deepest_um", "um", at_most("3")),
    Row("D4", "inner retina at the ring", "D4.inner_retina_um", "um", between("62", "72")),
    *_by_bed("D5", "um", [within(v, by="120") for v in ("515", "522", "740")]),
    Row("D6", "eyes with a closed chain (1 is yes)", "D6.chain_closed", "", answered("yes")),
    Row("D6", "pieces of the role off the chain", "D6.off_chain", "pieces"),
    Row("D7", "measured over declared area", "D7.ratio"),
    Row("E1", "bare terminals", "E1.bare", "", at_most("0")),
    Row("E1", "terminals in the field", "E1.terminals", "", beside=True),
    Row("E2", "superficial first", "E2.superficial", "%", within("79", by="7")),
    Row("E2", "intermediate first", "E2.intermediate", "%", within("21", by="7")),
    Row("E2", "deep first", "E2.deep", "%", within("0", by="7")),
    Row("E2", "arterial pathways", "E2.pathways", "", beside=True),
    Row("E3", "inlets not from the intermediate bed", "E3.not_from_bed2", "%", at_most("1")),
    Row("E3", "inlets of the deep bed", "E3.inlets_per_mm2", "per mm2", beside=True),
    Row("E3", "inflow through arterioles", "E3.through_arterioles", "", beside=True),
    Row("E3", "inflow through capillaries", "E3.through_capillaries", "", beside=True),
    Row("E4", "collecting venules", "E4.per_mm2", "per mm2", between("3", "5")),
    Row("E4", "their lumen", "E4.lumen_um", "um", between("15", "21")),
    Row("E5", "venous pathways with deep blood", "E5.share", "%", between("28", "46")),
    Row("E6", "feeding pathways", "E6.feeding", "per mm2", between("7", "13")),
    Row("E6", "draining pathways", "E6.draining", "per mm2", between("7", "13")),
    Row("E7", "draining places per collecting venule", "E7.per_collecting_venule"),
    Row("E7", "collecting venules with one near", "E7.venules_with_one"),
    *(
        Row("E8", f"{lo:g} to {hi:g} um from a foot", f"E8.{lo:g}-{hi:g}", "cos2")
        for lo, hi in ((15, 50), (50, 100), (100, 150), (150, 250))
    ),
    Row("F1", "nodes out of balance", "F1.out_of_balance", "", at_most("0")),
    Row("F1", "largest imbalance over throughput", "F1.largest", "", beside=True),
    Row("F2", "least of the tiles", "F2.least", "", between("0.9", "1.1")),
    Row("F2", "most of the tiles", "F2.most", "", between("0.9", "1.1")),
    Row("F3", "flow per capillary", "F3.flow_pl_s", "pL/s", within("19.9", percent="25")),
    Row("F3", "speed of red cells", "F3.red_cell_speed", "mm/s", between("1.0", "1.6")),
    Row("F3", "flow, by lumen", "F3.flow_pl_s.by_lumen", "pL/s", beside=True),
    Row(
        "F3",
        "speed of red cells, by lumen",
        "F3.red_cell_speed.by_lumen",
        "mm/s",
        beside=True,
    ),
    *_by_bed("F4", "", [at_most("0.90"), at_most("0.90"), at_most("0.95")]),
    *_by_bed(
        "F4", "", _NONE3, suffix=".by_lumen", beside=True, note=", by lumen in the ring"
    ),
    *_by_bed("F5", "%", [at_most("6")] * 3),
    *_by_bed(
        "F5", "%", _NONE3, suffix=".by_lumen", beside=True, note=", by lumen in the ring"
    ),
    Row("F6", "deep over upper", "F6.ratio", "", within("0.7", by="0.15")),
    Row("F6", "by lumen in the ring", "F6.ratio.by_lumen", "", beside=True),
    Row("F7", "between the roots of the trees", "F7.drop", "mmHg"),
    Row("F7", "arterial roots below the solve", "F7.roots_below", ""),
    Row("F7", "highest pressure of a node", "F7.highest", "mmHg"),
    Row("F7", "highest of an arterial root", "F7.highest_root", "mmHg", beside=True),
    Row("F7", "needed at the arterial roots", "F7.needed", "mmHg", beside=True),
    Row("F7", "of the tree there", "F7.tree", "mmHg", beside=True),
    Row("F8", "venous roots that give blood", "F8.share", "%", at_most("1")),
    Row("F8", "ties on veins that give blood", "F8.ties", "%", beside=True),
    Row("F9", "ring over plateau", "F9.ratio", "", at_least("0.6")),
    Row("G1", "crossings among labelled vessels", "G1.crossings", "", between("10", "28")),
    Row("G2", "crossings of 15 um and more", "G2.crossings", "", between("10", "28")),
    Row("G3", "labelled arteries", "G3.arteries"),
    Row("G3", "labelled veins", "G3.veins"),
    Row("G4", "pairs with overlapping lumens", "G4.overlapping", "", at_most("0")),
    Row("G4", "crossings of an artery and a vein", "G4.pairs", "", beside=True),
    Row("G5", "segments not whole", "G5.not_whole", "", at_most("0")),
    Row("G5", "wide pieces of stems", "G5.wide_stem_pieces", "", at_most("0")),
    Row("G5", "segments to keep", "G5.segments", "", beside=True),
    Row("G6", "crossings of drawn pieces of one kind", "G6.crossings", "", at_most("0")),
    Row("G7", "labelled length", "G7.length", "mm/mm2"),
    Row("G8", "drawn pieces of 20 um and more", "G8.from_20um"),
    Row("G8", "drawn pieces under 20 um", "G8.under_20um"),
    Row("H1", "crossings at one depth", "H1.crossings_per_mm2", "per mm2", at_most("0")),
    Row("H1", "length inside a drawn lumen", "H1.inside_mm_per_mm2", "mm/mm2", at_most("0")),
    Row("H2", "drawn length with its wall below", "H2.wall_below_mm", "mm", at_most("0")),
    Row("H3", "length taken out", "H3.removed_share", "%", at_most("0.5")),
    Row("H3", "pieces left standing", "H3.left_standing", "", at_most("0")),
    Row(
        "H5",
        "largest part of bed 1, joined in the field alone",
        "H5.in_the_field_alone",
        "",
        at_least("0.95"),
    ),
    Row(
        "H5",
        "the capillaries of the label, joined through the whole network",
        "H5.largest",
        beside=True,
    ),
    Row("H6", "crossings within a bed", "H6.crossings", "", at_most("10")),
    Row("H7", "superficial with intermediate", "H7.1x2", "", at_most("0")),
    Row("H7", "intermediate with deep", "H7.2x3", "", at_most("0")),
    Row("H7", "superficial with deep", "H7.1x3", "", at_most("0")),
    *_by_bed("H8", "", [at_most("0")] * 3),
    *(
        Row("H9", name.replace("_", " "), f"H9.{name}", "", at_most("0"))
        for name in (
            "blind_ends",
            "islands",
            "on_no_way",
            "arteries_only",
            "veins_only",
            "neither",
        )
    ),
    Row("H9", "length on no way", "H9.on_no_way_mm", "mm", beside=True),
    Row("H9", "vessels that were followed", "H9.vessels", beside=True),
    Row("I1", "arteries of 20 to 70 um", "I1.within_20um", "", at_most("0.10")),
    Row("I1", "plateau beside them", "I1.plateau", "mm/mm2", beside=True),
    *(
        Row("I1", f"arteries of {name} um", f"I1.{name}", beside=True)
        for name in ("20-30", "30-45", "45-70")
    ),
    *(
        Row("I2", f"arteries of {name} um", f"I2.{name}", "um", between("25", "45"))
        for name in ("20-30", "30-45", "45-70")
    ),
    Row("I2", "spread between the classes", "I2.spread", "um", at_most("8")),
    Row("I3", "arterial twigs under 15 um", "I3.half_plateau_um", "um", at_most("5")),
    Row("I4", "kept veins under 45 um", "I4.half_plateau_um", "um", at_most("5")),
    Row("I4", "plateau beside them", "I4.plateau", "mm/mm2", beside=True),
    *(Row("K1", device, f"K1.{device}", "", at_least("0.95")) for device in _DEVICES),
    *(
        Row(
            "K1",
            f"intermediate bed in the superficial slab, {device}",
            f"K1.bed2.{device}",
            beside=True,
        )
        for device in _DEVICES
    ),
    *_by_bed("L1", "cos2", _NONE3),
    *_by_bed("L2", "", _NONE3),
    *_by_bed(
        "L2", "", _NONE3, suffix=".in_order", beside=True, note=", by the order of the table"
    ),
    *_by_bed("L3", "um", _NONE3),
    Row("M1", "length with its centre outside", "M1.centre_outside", "", at_most("0")),
    Row("M1", "length with its lumen outside", "M1.lumen_outside", "", at_most("0")),
    *_by_bed("M2", "degrees", _NONE3),
    Row("M3", "both levels projected", "M3.together"),
    Row("M3", "the upper level alone", "M3.upper"),
    Row("M3", "the lower level alone", "M3.lower"),
)

# The numbers that are taken over the eyes and not in one of them: the spread between
# the eyes of a number of each (standard deviation over mean), or the interquartile
# range. Each is made of the keys that :func:`measure` gives for one network.
OVER_EYES: dict[str, tuple[str, tuple[str, ...]]] = {
    "A8.bed1": ("spread", ("ring.bed1",)),
    "A8.bed2": ("spread", ("ring.bed2",)),
    "A8.bed3": ("spread", ("ring.bed3",)),
    "A8.sum": ("spread", ("ring.bed1", "ring.bed2", "ring.bed3")),
    "D2.long_axis_iqr": ("quartiles", ("D2.long_axis_deg",)),
}

# The rows of the report of the second measurement of the pattern (the numbers of its
# table) that measure what a target measures.
SECOND_MEASUREMENT: dict[str, tuple[int, ...]] = {
    "A1": (0, 1, 2),
    "A3": (10, 11),
    "A4": (15, 16),
    "A5": (7,),
    "A6": (20, 17),
    "A7": (18,),
    "A8": (5,),
    "A9": (3, 55),
    "A10": (12,),
    "B1": (44,),
    "B2": (45,),
    "B3": (46,),
    "B4": (26, 42),
    "D2": (31, 33),
    "D3": (34,),
    "D5": (35,),
    "D6": (37,),
    "D7": (32,),
    "E1": (67,),
    "E3": (53, 83),
    "E4": (47,),
    "E7": (56,),
    "E8": (49,),
    "F1": (73,),
    "F3": (100, 101),
    "F4": (102,),
    "F5": (103,),
    "F6": (104,),
    "F7": (105,),
    "F8": (106,),
    "G4": (72,),
    "H1": (72, 69),
    "H3": (97,),
    "H5": (66, 98),
    "H6": (68, 87),
    "H7": (92,),
    "H8": (93,),
    "H9": (63, 64, 65),
    "I1": (60,),
    "I2": (59,),
    "I3": (61,),
    "I4": (62,),
    "K1": (91,),
    "L1": (27,),
    "L2": (29,),
    "L3": (19,),
    "M1": (89,),
    "M2": (94,),
    "M3": (96,),
}

# Where a function of the package reads a network otherwise than the second measurement
# did, by target: what explains a difference between the two columns of the first table.
READ_OTHERWISE: dict[str, str] = {
    "A1": "The package counts every made piece with the label of a bed; the measurement "
    "counted vessels that are not drawn and thinner than 10 um, and gave its eight eyes "
    "as fields of 4 mm that are not among the networks: here the window is held by the "
    "field of 6 mm of one eye alone.",
    "A3": "The same loops; the eight eyes of the measurement were fields of 4 mm.",
    "A4": "The same two numbers; the eight eyes of the measurement were fields of 4 mm.",
    "A5": "The package takes the capillaries by role in the window at 2 mm nasal; the "
    "measurement took those by lumen in the ring 0.5 to 1.4 mm.",
    "A6": "The share of junctions is the same number. For the length the package "
    "takes the vessels between junctions that the maker of a network names (the column "
    "strand), capillaries by role with a piece in the field, all beds together; the "
    "measurement found the vessels between junctions itself, by lumen, in the ring 0.5 "
    "to 1.4 mm, and gave them by bed.",
    "A7": "All beds together over the field, by role, in the package; by bed in the "
    "ring 0.5 to 1.4 mm, by lumen, in the measurement.",
    "A9": "By role in the package, by lumen in the measurement.",
    "A10": "The eight eyes of the measurement were fields of 4 mm.",
    "D6": "The package asks whether the pieces of the role of the ring hold a closed "
    "chain; the measurement asked whether the vessels that touch the zone are one chain.",
    "E1": "The package counts terminals, a node at which one drawn piece arrives and "
    "none goes on; the measurement counted every end of a drawn vessel.",
    "B2": "Capillaries by role in the package; in the measurement the vessels under 10 "
    "um that are not drawn, which takes the thin arterioles and venules of a bed with "
    "its capillaries.",
    "B3": "As B2: by role in the package, by lumen in the measurement.",
    "D3": "The package measures against the outline that a network declares for the "
    "label of its zone, the polygon through the nodes of the ring; the measurement "
    "against the outline of the layer model on which the ring was laid. In networks "
    "that were written from the files of another generator the polygon runs through "
    "every node of a piece with the role of the ring, grown capillaries that carry the "
    "role among them, which is not the chain in every eye: in two of the eight eyes "
    "the number of this column is of that polygon and not of the zone.",
    "D7": "As D3: the area of another outline.",
    "E3": "The inlets and those from the intermediate and from the superficial bed are "
    "the same numbers. For those by an arteriole between beds or from a drawn artery "
    "the measurement gave 0.19 per mm2, the mean of the one eye that has such an "
    "inlet; over the eight eyes it is 0.02, and the three then add up to the inlets.",
    "F1": "The package looks at the nodes of the field off the kept segments; the "
    "measurement at every free node of its solve, margin and arterial roots included.",
    "F3": "By role in the package; the measurement read by lumen, which stands beside.",
    "F4": "By role over the field in the package; the measurement read by lumen in the "
    "ring 0.5 to 1.4 mm, which stands beside.",
    "F5": "As F4.",
    "F6": "As F4; by lumen the upper beds are the superficial and the intermediate one.",
    "F7": "The pressures that the solve needed are in the description of a network "
    "that the package solved; the measurement had them from its own solve. The highest "
    "pressure of a node is not that of a root: a node of a kept segment carries the "
    "pressure of its tree, and the highest of an arterial root stands beside.",
    "F8": "By venous root with the margin, as the measurement counted.",
    "H1": "The crossings are the same count. The length of the measurement (0.44 mm per "
    "mm2) was of a function that is not in the package, the length of made vessel "
    "beside a drawn lumen; the package measures the centreline inside a drawn lumen.",
    "H3": "The package reads the record of the maker of the network; the measurement "
    "gave the mean of 50 fields.",
    "H5": "The number of the row is read as the measurement read it: every made vessel "
    "of the label joined through the field alone, by length in space. The number "
    "beside it is read otherwise: the capillaries of the label, by role, joined "
    "through the whole network with its margin, by the projected length in the field, "
    "so that it does not hang on where the field was cut.",
    "I1": "The package gives the arteries of 20 to 70 um together, each eye by itself; "
    "the measurement gave the classes, which stand beside.",
    "H9": "The package takes every node within 25 um of the edge of a network as a "
    "node from which a vessel may go on; the measurement took only ends of vessels "
    "there.",
    "K1": "The measurement gave the intermediate bed against two slab borders; the "
    "package gives the deep and the intermediate bed by the slabs of three devices, in "
    "a field of 6 mm.",
    "L2": "The package asks every pair from both of its pieces, which no order of the "
    "table changes; the measurement asked from the piece that stands first in its "
    "table, and that number stands beside.",
    "M2": "The same inclination in the ring.",
}

# The numbers of the second measurement that no function of the package gives again,
# by target: what the number was and why it is not carried.
NOT_CARRIED: dict[str, str] = {
    "L2": "The second measurement gave 0.087 / -0.018 / 0.066 for the three beds. It "
    "asked every pair of neighbours from the piece that stands first in the segment "
    "table, so its answer follows the order of that table. The number of the row is "
    "asked from both pieces of a pair and is the same in every order.",
    "H1": "The second measurement gave a length of 0.44 ± 0.15 mm per mm2. It was taken "
    "with a function that is not in the package; the length of the row is that of the "
    "centrelines of made vessels inside a drawn lumen (`inside_drawn_lumens`).",
    "D3": "The second measurement gave 0.96 ± 0.62 um, against the outline of the layer "
    "model on which the ring was laid. The package measures against the outline that a "
    "network declares, and the networks of the generator declare none: on them the "
    "number hangs on the polygon that their converter draws. On the package's own "
    "builds of the same eight eyes, which declare the chain of the ring, the row read "
    "0.25 ± 0.04 um (0.19 to 0.30), before the template of the growth engine leaned and the "
    "eyes of these seeds became others.",
    "D7": "The second measurement gave 1.008 ± 0.002, the zone of the graph over the "
    "outline of the layer model. As D3: on the package's own builds of the same eight "
    "eyes the row read 0.994 ± 0.001 (0.993 to 0.995), the zone of the graph over the "
    "outline that the network declares.",
}

# What the second measurement read of the pattern, on the eyes on which the pattern
# was set: its reading of each target that it measured.
SECOND_READING: dict[str, str] = {
    "A1": "inside",
    "A3": "bed 1 and bed 3 inside, bed 2 outside",
    "A4": "outside",
    "A5": "inside",
    "A6": "inside",
    "A7": "inside",
    "A8": "inside",
    "A9": "reported",
    "A10": "outside for bed 1",
    "B1": "inside",
    "B2": "near",
    "B3": "inside",
    "B4": "inside",
    "D1": "inside",
    "D2": "near for the acircularity, inside for the axis ratio",
    "D3": "inside",
    "D5": "inside",
    "D6": "inside",
    "D7": "inside",
    "E1": "inside",
    "E3": "inside",
    "E4": "inside",
    "E7": "inside",
    "E8": "inside",
    "F1": "at the bound",
    "F3": "flow inside, speed near",
    "F4": "outside",
    "F5": "outside",
    "F6": "inside",
    "F7": "reported",
    "F8": "outside",
    "G4": "near",
    "H1": "outside",
    "H3": "near",
    "H5": "near",
    "H6": "inside",
    "H7": "outside for superficial with intermediate",
    "H8": "outside",
    "H9": "inside",
    "I1": "inside",
    "I2": "inside",
    "I3": "inside",
    "I4": "inside",
    "L1": "inside",
    "L2": "inside",
    "L3": "reported",
    "M1": "inside",
    "M2": "near",
    "M3": "reported",
}

# The parameters of the beds that were set on a target, with the eyes on which they
# were set: where the eyes of the package are off and those eyes were on, these are
# what was fitted to the row.
SET_ON: dict[str, str] = {
    "A1": "`drive` (the first on eye 6001, the density in the ring; the others on eyes "
    "6001 to 6008), `far` and `far_even` of the two deeper beds (eyes 6001 and 6006: the "
    "length at 2 mm nasal), `seed_c` and `density_noise` (eyes 6001 to 6008), `rpc_more` "
    "for bed 0 (the length at 2 mm nasal)",
    "A3": "`far` and `far_even` of the two deeper beds (the loops of a sparse eye, 6006)",
    "A4": "`life` (set from this target)",
    "A5": "`lumen_base`, `lumen_sd`, `ripple` (set from this target)",
    "A7": "`wobble_deg` of the two deeper beds (set from this target)",
    "A9": "`drive`, as A1",
    "B1": "`foveal_dip` (the rings about the fovea, eye 6001)",
    "B2": "`foveal_dip` (the rings about the fovea, eye 6001)",
    "B3": "`foveal_dip` (the rings about the fovea, eye 6001)",
    "B4": "`ring_spoke_every`, `ring_spoke_lean_deg` (the bands behind the ring, eyes "
    "6001 and 6002); `axis_radial`, `axis_rim_from`, `axis_rim` (hand tracings)",
    "D3": "`ring_warp`, `ring_offset`, `zone_keep_deep` (set from this target; the last "
    "after a fault seen in eye 6104)",
    "E3": "`deep_inlets`; `arms_dcp_foot` (eye 6001)",
    "E4": "`collecting_begins`, `v3` (set from this target)",
    "E8": "`align` of the deep bed, `axis_foot_lean`, the third number of `axis_noise` "
    "(eye 6001: the order towards the foot)",
    "I1": "`sleeve_scale` (eye 6001) and the other `sleeve_*` (set from I1, I3, I4)",
    "I2": "`sleeve_scale` (eye 6001: the width of the zone by the missing length)",
    "I3": "the `sleeve_*` parameters (set from I1, I3, I4)",
    "I4": "the `sleeve_*` parameters (set from I1, I3, I4)",
    "L3": "`cone_deg` of the superficial bed (eye 6001: the length of through vessels)",
    "G1": "`keep_um`, `keep_radii` of the rule of kept segments and stems (start values)",
    "G3": "`keep_um`, `keep_radii` (start values)",
    "G7": "`keep_um`, `keep_radii` (start values)",
    "G8": "`keep_um`, `keep_radii` (start values)",
    "E6": "`stem_give`, `stem_tip_share` (start values)",
    "F3": "with kept segments and stems: `arms_icp_feed`, `arms_icp_drain`, "
    "`arms_dcp_feed`, `landings`, `flow_per_landing`, which are to be set again",
    "F6": "with kept segments and stems: the entries of a stem, as F3",
    "F7": "with kept segments and stems: the entries of a stem, as F3",
}


# ----------------------------------------------------------------------------
# measuring one network
# ----------------------------------------------------------------------------
_Measure = Callable[[ca.Network, pd.DataFrame | None], dict[str, float]]
_MEASURES: dict[str, _Measure] = {}


def _measures(what: str) -> Callable[[_Measure], _Measure]:
    """Enter a function among the measurements of a network, under what it measures."""

    def entered(function: _Measure) -> _Measure:
        _MEASURES[what] = function
        return function

    return entered


def _over(part: float, whole: float) -> float:
    """One number over another, NaN where there is nothing to divide by."""
    part, whole = float(part), float(whole)
    return part / whole if math.isfinite(whole) and whole != 0 else math.nan


def _number(value: Any) -> float:
    """A measured value as a number: NaN for one that is None."""
    return math.nan if value is None else float(value)


def _of_bed(by_bed: pd.DataFrame, bed: int, column: str) -> float:
    """A number of one bed in a table by bed: NaN where the table has no vessel of the
    bed, and therefore no such number."""
    if column not in by_bed or bed not in by_bed.index:
        return math.nan
    return _number(by_bed.loc[bed, column])


def _require_ring(net: ca.Network, ring: tuple[float, float] = _RING) -> None:
    if not net.holds((-ring[1], ring[1], -ring[1], ring[1]), with_margin=False):
        raise ValueError(
            f"The ring from {ring[0]:g} to {ring[1]:g} mm about the fovea does not lie in "
            f"the field of {net.side:g} mm at ({net.centre[0]:g}, {net.centre[1]:g})."
        )


def _require_flow(net: ca.Network) -> None:
    if not np.isfinite(net.flow[net.made]).any():
        raise ValueError("The flow of this network was not solved.")


@_measures("lengths and lumens in the window at 2 mm nasal")
def _in_the_window(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    lengths, lumen = ca.bed_lengths(net), ca.capillary_lumen(net)
    found = {f"A1.bed{bed}": float(lengths.loc[bed, "vessels"]) for bed in _ALL_BEDS}
    found |= {
        "A5.mean": float(lumen.loc[-1, "mean_um"]),
        "A5.sd": float(lumen.loc[-1, "sd_um"]),
    }
    found |= {f"A5.bed{bed}.mean": float(lumen.loc[bed, "mean_um"]) for bed in _GROWN}
    return found


@_measures("lengths by depth in the window at 2 mm nasal")
def _by_depth(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    vessels = ca.depth_layer_lengths(net)["vessels"]
    return {f"A2.layer{k}": float(vessels.iloc[k]) for k in range(len(_ALL_BEDS))}


@_measures("loops in the window at 2 mm nasal")
def _loops(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    found = {}
    for bed in _ALL_BEDS:
        whole, alone = ca.bed_whole_loops(net, bed), ca.bed_loops(net, bed)
        found[f"A3.bed{bed}"] = whole["wall_to_wall"]["mean_um2"]
        found[f"A3.bed{bed}.window"] = alone["wall_to_wall"]["mean_um2"]
        found[f"A4.bed{bed}"] = alone["between_centrelines"]["closedness"]
        found[f"A4.bed{bed}.share"] = whole["between_centrelines"]["share_enclosed"]
        if bed in _GROWN:
            found[f"A10.bed{bed}"] = whole["between_centrelines"]["slivers_per_mm2"]
    levels = ca.loops_by_level(net)
    return found | {f"M3.{name}": levels[name] for name in ("together", "upper", "lower")}


@_measures("junctions and the course of a capillary")
def _course(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    shapes = ca.capillary_shapes(net)
    return {
        "A6.four_or_more": ca.junctions(net)["four_or_more"],
        "A6.length_um": shapes["length_um"],
        "A7.length_over_chord": shapes["length_over_chord"],
    }


@_measures("the beds in the ring 0.5 to 1.4 mm")
def _in_the_ring(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_ring(net)
    ring = ca.lengths_by_eccentricity(net, _RING).iloc[0]
    through, steep = ca.through_vessels(net), ca.inclination(net)
    found = {f"ring.bed{bed}": float(ring[f"bed_{bed}"]) for bed in _GROWN}
    found["A9.ratio"] = _over(found["ring.bed2"], found["ring.bed1"])
    found |= {
        f"L3.bed{bed}": float(through.loc[bed, "length_um_by_length"]) for bed in _GROWN
    }
    found |= {f"M2.bed{bed}": float(steep.loc[bed, "inclination_deg"]) for bed in _GROWN}
    return found


@_measures("lengths about the avascular zone")
def _about_the_zone(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    bands, rings = ca.lengths_about_the_zone(net), ca.lengths_about_the_fovea(net)
    upper, in_rings = bands["bed_1"] + bands["bed_2"], rings["bed_1"] + rings["bed_2"]
    return {
        "B1.bed1": float(bands.loc["0-45", "bed_1"]),
        "B2.ratio": _over(upper["0-200"], upper["400-1000"]),
        "B3.300-400": float(in_rings["300-400"]),
        "B3.400-800": float(in_rings["400-800"]),
    }


@_measures("direction of the superficial capillaries to the radius")
def _to_the_radius(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    outside = ca.direction_to_the_radius(net)
    behind = ca.direction_to_the_radius(net, _BANDS_BEHIND_THE_RING, from_the_zone=True)
    found = {"B4.30-300": float(outside.loc["30-300", "cos2"])}
    return found | {f"B4.{band}": float(cos2) for band, cos2 in behind["cos2"].items()}


@_measures("the avascular zone")
def _zone(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    zone = ca.avascular_zone(net)
    if not zone["closed"]:
        raise ValueError(f"The network has no closed avascular zone: {zone['why']}.")
    circles = ca.bed_zones(net)["largest_circle_um"]
    found = {
        "D2.acircularity": zone["acircularity_10um"],
        "D2.axis_ratio": zone["axis_ratio"],
        "D2.long_axis_deg": zone["long_axis_deg"],
        "D2.area_mm2": zone["area_mm2"],
    }
    found |= {f"D5.bed{bed}": float(circles.loc[bed]) for bed in _GROWN}
    declared = ca.declared_zone(net)
    if declared["declared"]:
        found["D3.deepest_um"] = declared["deepest_inside_um"]
        found["D7.ratio"] = _number(declared["measured_over_declared"])
    return found


@_measures("the terminal ring")
def _terminal_ring(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    if not (net.role == ca.RING).any():
        raise ValueError("The network holds no piece of the terminal ring.")
    ring = ca.terminal_ring(net)
    return {
        "D4.inner_retina_um": ring["inner_retina_um"],
        "D6.chain_closed": float(ring["chain_closed"]),
        "D6.off_chain": float(ring["off_chain"]),
    }


@_measures("the beds in depth at 1 mm temporal")
def _in_depth(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    peaks = ca.highest_peaks(ca.depth_profile_peaks(net)) or ()
    depth = ca.bed_depths(net)["depth_um"]
    found = {f"C1.peak{k + 1}": float(peak) for k, peak in enumerate(peaks)}
    return found | {
        "C2.1to2": float(depth[interchange.INTERMEDIATE] - depth[interchange.SUPERFICIAL]),
        "C2.2to3": float(depth[interchange.DEEP] - depth[interchange.INTERMEDIATE]),
    }


@_measures("the bed of the nerve fibre layer")
def _nerve_fibre_bed(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    bed = ca.nerve_fibre_bed(net)
    found = {f"C4.{extra}": _number(spacing) for extra, spacing in bed["spacing_um"].items()}
    found["C5.below"] = _PERCENT * bed["below_the_layer"]
    found["C6.on_the_head"] = _number(bed["on_the_head"])
    return found


@_measures("the beds at the centre of the field, and their cover")
def _at_the_centre(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    lengths = ca.bed_lengths(net, net.centre, min(1.0, net.side))
    found = {f"centre.bed{bed}": float(lengths.loc[bed, "vessels"]) for bed in _ALL_BEDS}
    found["C7.bed2"] = found[f"centre.bed{interchange.INTERMEDIATE}"]
    found["C7.deep_cover"] = ca.bed_cover(net, interchange.DEEP)
    found["C7.bed2_cover"] = ca.bed_cover(net, interchange.INTERMEDIATE)
    return found


@_measures("the plateau of the beds temporal and superior of the fovea")
def _plateau(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    return {"C3.plateau": ca.plateau_lengths(net)[interchange.INTERMEDIATE]}


@_measures("the intermediate bed outward")
def _outward(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    if math.hypot(*net.centre) < _OUTWARD[0]:
        raise ValueError("The field does not lie 3.5 mm or more from the fovea.")
    rings = ca.lengths_by_eccentricity(net, _OUTWARD)
    return {
        f"outward.{row.from_mm:g}-{row.to_mm:g}": float(row.bed_2)
        for row in rings.itertuples()
    }


@_measures("terminals and first beds")
def _terminals(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    tips, first = ca.bare_tips(net), ca.first_beds(net)
    found = {"E1.bare": tips["bare"], "E1.terminals": tips["tips"]}
    found |= {f"E2.{name}": _PERCENT * first[name] for name in _BEDS.values()}
    return found | {"E2.pathways": float(first["pathways"])}


@_measures("inlets of the deep bed")
def _deep_inlets(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    inflow = ca.deep_bed_inflow(net)
    return {
        "E3.not_from_bed2": _PERCENT * inflow["not_from_the_intermediate_bed"],
        "E3.inlets_per_mm2": inflow["per_mm2"],
        "E3.through_arterioles": inflow["through"]["arterioles"],
        "E3.through_capillaries": inflow["through"]["capillaries"],
    }


@_measures("collecting venules and draining places")
def _venules(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_ring(net)
    venules, places = ca.collecting_venules(net), ca.draining_places(net)
    to_the_feet = ca.direction_to_the_venules(net)["cos2"]
    found = {
        "E4.per_mm2": venules["per_mm2"],
        "E4.lumen_um": venules["lumen_um"],
        "E7.per_collecting_venule": places["per_collecting_venule"],
        "E7.venules_with_one": places["venules_with_one"],
    }
    return found | {f"E8.{band}": float(cos2) for band, cos2 in to_the_feet.items()}


@_measures("pathways of the drawn trees")
def _pathways(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    paths = ca.pathways(net)
    return {
        "E5.share": _PERCENT * paths["draining"]["with_blood_of_the_deep_bed"],
        "E6.feeding": paths["feeding"]["attached_per_mm2"],
        "E6.draining": paths["draining"]["attached_per_mm2"],
    }


@_measures("flow: the balance of the nodes and what the veins are given")
def _balance(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_flow(net)
    balance, tiles = ca.flow_balance(net), ca.delivered_over_nominal(net)["ratio"]
    ties = ca.ties_against_the_flow(net, with_margin=True)
    found = {"F1.out_of_balance": balance["out_of_balance"], "F1.largest": balance["largest"]}
    found |= {"F2.least": float(tiles.min()), "F2.most": float(tiles.max())}
    found["F8.share"] = _PERCENT * ties["vein_roots_giving_share"]
    found["F8.ties"] = _PERCENT * ties["veins_giving_share"]
    return found


@_measures("flow: the capillaries")
def _capillary_flow(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_flow(net)
    flow = ca.capillary_flow(net)
    near, by_lumen = flow["near_the_fovea"], flow["by_lumen"]["near_the_fovea"]
    found = {
        "F3.flow_pl_s": near.get("flow_pl_s", math.nan),
        "F3.red_cell_speed": near.get("red_cell_speed_mm_s", math.nan),
        "F3.flow_pl_s.by_lumen": by_lumen.get("flow_pl_s", math.nan),
        "F3.red_cell_speed.by_lumen": by_lumen.get("red_cell_speed_mm_s", math.nan),
        "F6.ratio": flow["deep_over_upper"],
    }
    for bed in _GROWN:
        found[f"F4.bed{bed}"] = _of_bed(flow["beds"], bed, "sd_over_mean")
        found[f"F5.bed{bed}"] = _PERCENT * _of_bed(flow["beds"], bed, "slow_share")
    return found


@_measures("flow: the capillaries by lumen in the ring 0.5 to 1.4 mm")
def _flow_in_the_ring(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_flow(net)
    _require_ring(net)
    in_the_ring = ca.capillary_flow(net, ring=_RING)["by_lumen"]
    found = {"F6.ratio.by_lumen": in_the_ring["deep_over_upper"]}
    for bed in _GROWN:
        of_beds = in_the_ring["beds"]
        found[f"F4.bed{bed}.by_lumen"] = _of_bed(of_beds, bed, "sd_over_mean")
        found[f"F5.bed{bed}.by_lumen"] = _PERCENT * _of_bed(of_beds, bed, "slow_share")
    return found


@_measures("flow: pressures")
def _pressures(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_flow(net)
    of_trees = ca.pressures(net)
    found = {
        "F7.drop": _number(of_trees["drop"]),
        "F7.highest": _number(of_trees["highest"]),
        "F7.roots_below": _number(of_trees["roots_below"]),
    }
    roots = [
        root
        for root in net.meta.get("flow", {}).get("roots", ())
        if root["vessel"] == ARTERY and root["solved_mmhg"] is not None
    ]
    given = np.array([root["inflow_mm3_s"] for root in roots], dtype=float)
    if len(roots) and given.sum() > 0:
        needed = np.array([root["solved_mmhg"] for root in roots], dtype=float)
        found["F7.highest_root"] = float(needed.max())
        of_tree = np.array([root["tree_mmhg"] for root in roots], dtype=float)
        found["F7.needed"] = float(np.average(needed, weights=given))
        found["F7.tree"] = float(np.average(of_tree, weights=given))
    return found


@_measures("flow: the terminal ring")
def _ring_speed(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_flow(net)
    return {"F9.ratio": ca.ring_speed(net)["ratio"]}


@_measures("crossings of arteries and veins")
def _crossings(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    of_any = ca.artery_vein_crossings(net, np.isin(net.kind, (ARTERY, VEIN)))
    overlapping = ca.overlapping_lumens(net)
    return {
        "G1.crossings": float(len(ca.artery_vein_crossings(net))),
        "G2.crossings": float((of_any["thinner_um"] >= 15.0).sum()),
        "G4.overlapping": overlapping["overlapping"],
        "G4.pairs": overlapping["pairs"],
        "G7.length": ca.labelled_length(net),
    }


@_measures("vessels across the circle of 1.2 mm")
def _across_the_circle(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    labelled = ca.circle_crossings(net)
    wide = ca.circle_crossings(net, 1.2, net.drawn, least_lumen_um=20.0)
    thin = ca.circle_crossings(net, 1.2, net.drawn, under_lumen_um=20.0)
    return {
        "G3.arteries": labelled["arteries"],
        "G3.veins": labelled["veins"],
        "G8.from_20um": wide["arteries"] + wide["veins"],
        "G8.under_20um": thin["arteries"] + thin["veins"],
    }


@_measures("what a network keeps of the node table")
def _kept(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    if table is None:
        raise ValueError("The node table of the eye of this network was not given.")
    kept = ca.segments_kept(net, table)
    return {
        f"G5.{name}": kept[name] for name in ("not_whole", "wide_stem_pieces", "segments")
    }


@_measures("lumens that run through lumens")
def _through_lumens(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    inside = ca.inside_drawn_lumens(net)
    at_one_depth = ca.crossings_without_a_junction(net)["at_one_depth"]
    drawn = ca.crossings_without_a_junction(net, with_margin=True)["crossings"]
    name = _BEDS
    found = {
        "H1.crossings_per_mm2": inside["crossings_per_mm2"],
        "H1.inside_mm_per_mm2": inside["made_mm_per_mm2"],
        "H6.crossings": float(sum(at_one_depth[bed, bed] for bed in name.values())),
        "H7.1x2": float(at_one_depth[name[1], name[2]]),
        "H7.2x3": float(at_one_depth[name[2], name[3]]),
        "H7.1x3": float(at_one_depth[name[1], name[3]]),
        "G6.crossings": float(
            drawn["drawn artery", "drawn artery"] + drawn["drawn vein", "drawn vein"]
        ),
    }
    return found | {
        f"H8.bed{bed}": float(at_one_depth[name[bed], "between beds"]) for bed in _GROWN
    }


@_measures("what blood cannot run through")
def _no_way(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    found = ca.without_a_way(net)
    removed, left = ca.removed_share(net), ca.left_standing(net)
    part = ca.largest_part(net)
    return {
        **{f"H9.{name}": value for name, value in found.items() if name != "vessels"},
        "H9.vessels": found["vessels"],
        "H3.removed_share": _PERCENT * _number(removed),
        "H3.left_standing": _number(left),
        "H5.largest": part["largest"],
        "H5.in_the_field_alone": ca.largest_part(net, in_the_field_alone=True)["largest"],
    }


@_measures("drawn vessels below the inner retina")
def _below(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    return {"H2.wall_below_mm": ca.beyond_the_inner_retina(net)["wall_below_mm"]}


@_measures("the capillary-free zone beside drawn vessels")
def _free_zone(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    zone = ca.free_zone(net)
    widths = {
        name: float(
            zone.loc[f"kept arteries of {name.replace('-', ' to ')} um", "missing_um"]
        )
        for name in ("20-30", "30-45", "45-70")
    }
    known = [width for width in widths.values() if math.isfinite(width)]
    by_class = {
        f"I1.{name}": float(
            zone.loc[f"kept arteries of {name.replace('-', ' to ')} um", "within_20um"]
        )
        for name in widths
    }
    return {
        **by_class,
        "I1.within_20um": float(zone.loc["kept arteries of 20 to 70 um", "within_20um"]),
        "I1.plateau": float(zone.loc["kept arteries of 20 to 70 um", "plateau"]),
        "I4.plateau": float(zone.loc["kept veins under 45 um", "plateau"]),
        **{f"I2.{name}": width for name, width in widths.items()},
        "I2.spread": max(known) - min(known) if len(known) > 1 else math.nan,
        "I3.half_plateau_um": float(
            zone.loc["arterial twigs under 15 um", "half_plateau_um"]
        ),
        "I4.half_plateau_um": float(zone.loc["kept veins under 45 um", "half_plateau_um"]),
    }


@_measures("the beds in the slabs of three devices")
def _slabs(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    _require_ring(net, (1.0, 3.0))
    deep = ca.slab_shares(net, interchange.DEEP)
    intermediate = ca.slab_shares(net, interchange.INTERMEDIATE)
    found = {f"K1.{device}": float(deep.loc[device, "deep"]) for device in _DEVICES}
    return found | {
        f"K1.bed2.{device}": float(intermediate.loc[device, "superficial"])
        for device in _DEVICES
    }


@_measures("direction of the capillaries to the way and to their neighbours")
def _directions(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    to_the_way = ca.direction_to_the_way(net)["cos2"]
    rows = ca.rows_of_capillaries(net, from_both=True)["side_by_side"]
    in_order = ca.rows_of_capillaries(net)["side_by_side"]
    found = {}
    for bed in _GROWN:
        found[f"L1.bed{bed}"] = float(to_the_way[bed])
        found[f"L2.bed{bed}"] = float(rows[bed])
        found[f"L2.bed{bed}.in_order"] = float(in_order[bed])
    return found


@_measures("the intermediate bed within its thickness")
def _thickness(net: ca.Network, table: pd.DataFrame | None) -> dict[str, float]:
    within_it = ca.within_its_thickness(net)
    return {
        "M1.centre_outside": within_it["centre_outside"],
        "M1.lumen_outside": within_it["lumen_outside"],
    }


@dataclass(frozen=True)
class Measured:
    """What was measured on one network: every number by its key, and for each
    measurement that the network did not allow the reason, by what it measures."""

    values: dict[str, float]
    refused: dict[str, str]


def measure(net: ca.Network, table: pd.DataFrame | None = None) -> Measured:
    """Every measurement of the report on one network.

    ``table`` is the node table of the eye of the network, which one measurement
    reads (what the network keeps of it). A measurement of a place that the network
    does not hold, of a flow that it does not have or of a zone that is not closed is
    left out, with its reason; nothing else is caught. What is no network, or no
    table, is refused with ``ValueError``.
    """
    if not isinstance(net, ca.Network):
        raise ValueError(
            "The report measures a network of the exchange format as "
            "capillary_anatomy.network and capillary_anatomy.load give it, a "
            f"capillary_anatomy.Network; got {type(net).__name__}."
        )
    if table is not None and not isinstance(table, pd.DataFrame):
        raise ValueError(
            "The node table of the eye of a network is a DataFrame, as "
            f"network.vessel_network gives it, or None; got {type(table).__name__}."
        )
    values: dict[str, float] = {}
    refused: dict[str, str] = {}
    for what, function in _MEASURES.items():
        try:
            found = function(net, table)
        except ValueError as error:
            refused[what] = str(error)
            continue
        values.update({key: _number(value) for key, value in found.items()})
    return Measured(values, refused)


# ----------------------------------------------------------------------------
# eyes and their fields
# ----------------------------------------------------------------------------
def grown(seed: int) -> Eye:
    """The eye of a seed with the defaults of the engine: its growth state and its
    node table."""
    state = plexus.run(seed)
    return state, network.vessel_network(state, seed)


def _eye(eye: Any) -> Eye:
    """An eye as its growth state and its node table, or an error that says what an
    eye of the report is."""
    pair = isinstance(eye, (tuple, list)) and len(eye) == 2
    if not (pair and isinstance(eye[0], dict) and isinstance(eye[1], pd.DataFrame)):
        raise ValueError(
            "An eye of the report is its growth state and its node table, (state, table) "
            f"as capillary_report.grown gives them; got {type(eye).__name__}."
        )
    return eye[0], eye[1]


@dataclass(frozen=True)
class Built:
    """One field of an eye as it was built: the network, and the seconds that the build
    took."""

    net: ca.Network
    seconds: float


def build(
    eye: Eye,
    centre: tuple[float, float],
    side: float,
    params: Mapping[str, Any] | None = None,
    layers: Layers | None = None,
) -> Built:
    """Build one field of an eye as a network, with its flow. ``eye`` is the growth
    state of a finished eye and its node table, as :func:`grown` gives them, and
    ``params`` are overrides of the parameters of the beds. What ``capillaries.network``
    refuses is refused here in its words."""
    state, table = _eye(eye)
    start = time.perf_counter()
    made = capillaries.network(
        state, table, centre, side, dict(params or {}), layers, flow=True
    )
    return Built(ca.network(*made), time.perf_counter() - start)


_IN_A_PROCESS = """
import json, pickle, resource, sys, time
sys.path[:0] = json.loads(sys.argv[1])
from vivarium_eye_vessels.retina import capillaries
with open(sys.argv[2], "rb") as file:
    state, table, centre, side, params = pickle.load(file)
start = time.perf_counter()
capillaries.network(state, table, centre, side, params)
seconds = time.perf_counter() - start
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
peak_bytes = peak if sys.platform == "darwin" else 1024 * peak
try:
    with open("/proc/self/status") as status:
        marks = [line for line in status if line.startswith("VmHWM:")]
    peak_bytes = 1024 * int(marks[0].split()[1])
except (OSError, IndexError, ValueError):
    pass
print(json.dumps({"seconds": seconds, "peak_bytes": peak_bytes}))
"""


def cost_in_a_process(
    eye: Eye,
    centre: tuple[float, float],
    side: float,
    params: Mapping[str, Any] | None = None,
) -> dict[str, float]:
    """What one field costs in a process of its own, which holds nothing else: the
    ``seconds`` of the build, with the plan of the eye and without its flow, and
    ``peak_bytes``, the most memory that the process held. ``eye`` is the growth state
    of a finished eye and its node table.

    Where the system keeps it, the most memory is the high-water mark of the process
    itself (``VmHWM`` of ``/proc/self/status``). What ``resource.getrusage`` counts
    begins before the program of a process is loaded, and so it is never less than
    what the process that started it held at that moment: after a large field, the
    memory of this process and not that of the field.
    """
    state, table = _eye(eye)
    with tempfile.TemporaryDirectory() as directory:
        given = Path(directory) / "field.pkl"
        with open(given, "wb") as file:
            pickle.dump((state, table, centre, side, dict(params or {})), file)
        run = subprocess.run(
            [sys.executable, "-c", _IN_A_PROCESS, json.dumps(sys.path), str(given)],
            capture_output=True,
            text=True,
            check=False,
        )
    if run.returncode != 0:
        raise RuntimeError(f"A field could not be built in a process: {run.stderr[-2000:]}")
    return dict(json.loads(run.stdout.strip().splitlines()[-1]))


# ----------------------------------------------------------------------------
# the reach of the rules
# ----------------------------------------------------------------------------
def _ends(net: ca.Network) -> np.ndarray:
    """The two ends of every piece, (pieces, 6): the end that comes first by x, then y,
    then depth, and the other."""
    first = np.column_stack([net.x[net.a], net.y[net.a], net.depth[net.a]])
    second = np.column_stack([net.x[net.b], net.y[net.b], net.depth[net.b]])
    apart = first - second
    turn = np.where(
        np.abs(apart[:, 0]) > _SAME_RADIUS,
        apart[:, 0] > 0,
        np.where(np.abs(apart[:, 1]) > _SAME_RADIUS, apart[:, 1] > 0, apart[:, 2] > 0),
    )
    return np.where(turn[:, None], np.hstack([second, first]), np.hstack([first, second]))


@whatever_numpy_reports
def reach(less: ca.Network, default: ca.Network, halo: float) -> dict[str, float]:
    """How far the rules of the beds reached: a field that was built with less tissue
    about it, a halo of ``halo`` mm, against the same field built with more.

    The reach is a reach from the smaller halo: how far inside the box of the smaller
    build the rules still read what lay beyond it. It says nothing of two builds that
    both have more tissue than that; whether a build with the default halo saves what
    a build with a wider one saves is asked by giving these two.

    A piece is the same in both when a piece of the other has both its ends within
    1 nm, and it has the same lumen when the radii agree to 1e-9 mm. For the grown
    beds with the vessels between beds, for the bed of the nerve fibre layer and for
    the drawn vessels: the number of pieces of either network ``without`` the same
    piece in the other, the number of pieces that both have with ``another_lumen``,
    and ``reach_mm``, how far the farthest of all these lies from the edge of the box
    that the smaller build was built on: the distance of its middle from the edge of
    what is saved and the halo. ``reach_mm`` over all of them is the reach of the
    field; NaN where nothing differs, in which case the rules reached less than the
    halo.
    """
    for net in (less, default):
        if not isinstance(net, ca.Network):
            raise ValueError(
                "The reach is taken on two networks, each a capillary_anatomy.Network; "
                f"got {type(net).__name__}."
            )
    a_number = isinstance(halo, (int, float)) and not isinstance(halo, bool)
    if not (a_number and 0.0 <= halo < math.inf):
        raise ValueError(
            "The halo of the smaller of two builds is a distance from 0 mm up; got "
            f"{halo!r}."
        )
    if not (
        np.allclose(less.centre, default.centre)
        and less.side == default.side
        and less.margin == default.margin
    ):
        raise ValueError("The reach is taken on two builds of one field.")
    cx, cy = less.centre
    half = less.side / 2 + less.margin
    classes = {
        "beds": lambda net: net.made & (net.bed != interchange.NFL_BED),
        "nerve_fibre_bed": lambda net: net.made & (net.bed == interchange.NFL_BED),
        "drawn": lambda net: net.drawn,
    }
    found: dict[str, float] = {}
    farthest = -math.inf
    for name, chosen in classes.items():
        without, other_lumen, inside = 0, 0, -math.inf
        for one, other in ((less, default), (default, less)):
            mine, theirs = np.flatnonzero(chosen(one)), np.flatnonzero(chosen(other))
            if len(mine) == 0:
                continue
            to_edge = half - np.maximum(
                np.abs(one.middle[mine, 0] - cx), np.abs(one.middle[mine, 1] - cy)
            )
            if len(theirs):
                apart, partner = cKDTree(_ends(other)[theirs]).query(_ends(one)[mine])
                same = apart <= _SAME_PLACE
                lumen = np.abs(other.radius[theirs][partner] - one.radius[mine])
                another = same & (lumen > _SAME_RADIUS)
            else:
                same = another = np.zeros(len(mine), dtype=bool)
            without += int((~same).sum())
            other_lumen += int(another.sum()) if one is less else 0
            differs = ~same | another
            if differs.any():
                inside = max(inside, float(to_edge[differs].max()))
        found[f"{name}.without"] = float(without)
        found[f"{name}.another_lumen"] = float(other_lumen)
        found[f"{name}.reach_mm"] = inside + halo if math.isfinite(inside) else math.nan
        farthest = max(farthest, inside)
    found["reach_mm"] = farthest + halo if math.isfinite(farthest) else math.nan
    return found


# ----------------------------------------------------------------------------
# pictures
# ----------------------------------------------------------------------------
def picture(
    net: ca.Network, beds: Iterable[int], um_per_pixel: float = PICTURE_UM
) -> np.ndarray:
    """The pieces of a network with some bed labels, projected: white where a lumen
    lies, on black, over the field (uint8, row 0 superior).

    The drawn vessels carry the label of the superficial bed. The picture is drawn by
    ``dataset.rasterise``, by the rule of the masks of a dataset: a pixel is vessel
    when at least half of it lies in a lumen or a centreline runs through it. It is
    geometry and no image of an instrument. A bed label that the format does not
    have (0 to 4), a pixel that is no size above 0 and what is no network are refused
    with ``ValueError``.
    """
    if not isinstance(net, ca.Network):
        raise ValueError(
            "A picture is drawn of a network, a capillary_anatomy.Network; got "
            f"{type(net).__name__}."
        )
    labels = (*interchange.BEDS, interchange.CONNECTING)
    try:
        beds = tuple(operator.index(label) for label in beds)
    except TypeError:
        beds = (-1,)
    if not beds or not all(label in labels for label in beds):
        raise ValueError(
            f"The bed labels of a picture are some of {labels}, the labels of the "
            f"format; got {beds!r}."
        )
    a_number = isinstance(um_per_pixel, (int, float)) and not isinstance(um_per_pixel, bool)
    if not (a_number and 0.0 < um_per_pixel < math.inf):
        raise ValueError(f"A pixel of a picture has a size above 0 um; got {um_per_pixel!r}.")
    chosen = np.isin(net.bed, beds)
    pieces = pd.DataFrame(
        {
            "x0": net.x[net.a[chosen]],
            "y0": net.y[net.a[chosen]],
            "x1": net.x[net.b[chosen]],
            "y1": net.y[net.b[chosen]],
            "radius": net.radius[chosen],
            "vtype": np.full(int(chosen.sum()), ARTERY),
        }
    )
    pixels = max(1, round(1000.0 * net.side / um_per_pixel))
    drawn = dataset.rasterise(pieces, net.centre, net.side, pixels)[ARTERY]
    return np.where(drawn.mask, 255, 0).astype(np.uint8)


# ----------------------------------------------------------------------------
# over the eyes
# ----------------------------------------------------------------------------
def reading(mean: float, spread: float, tolerance: Tolerance | None) -> str:
    """The reading of a number against its tolerance: of the mean over the eyes and
    the standard deviation between them (the module says how)."""
    if not math.isfinite(mean):
        return "not measured"
    if tolerance is None:
        return "reported"
    beyond = tolerance.beyond(mean)
    if beyond == 0:
        return "inside"
    return "near" if math.isfinite(spread) and beyond < spread else "outside"


@whatever_numpy_reports
def over_eyes(values: pd.DataFrame) -> dict[str, float]:
    """The numbers of ``OVER_EYES``, taken over the eyes of a table of values (one
    row per eye): NaN for fewer than two eyes."""
    found = {}
    for key, (how, made_of) in OVER_EYES.items():
        if not all(name in values for name in made_of):
            continue
        of_eyes = values[list(made_of)].sum(axis=1, skipna=False).dropna().to_numpy(float)
        if len(of_eyes) < 2:
            found[key] = math.nan
        elif how == "spread":
            found[key] = _over(of_eyes.std(ddof=1), of_eyes.mean())
        else:
            low, high = np.percentile(of_eyes, [25.0, 75.0])
            found[key] = float(high - low)
    return found


@whatever_numpy_reports
def summarise(
    values: pd.DataFrame,
    targets: Sequence[str] | None = None,
    more: Mapping[str, tuple[float, int]] | None = None,
) -> pd.DataFrame:
    """The rows of some targets (all, by default) over the eyes of a table of values,
    one row per eye and one column per key.

    One row per number, indexed by its key: ``target``, ``name``, ``unit``, ``beside``,
    the ``mean`` over the eyes that have the number, the standard deviation ``sd``
    between them (ddof = 1), ``least`` and ``most``, ``n``, the ``tolerance`` in
    words, ``eyes_outside`` and the ``reading`` (:func:`reading`). A number that is
    taken over the eyes (``OVER_EYES``), or given in ``more`` with the number of eyes
    that it was taken over, has itself as its mean and no spread.
    """
    if not isinstance(values, pd.DataFrame):
        raise ValueError(
            "The rows over eyes are taken of a table of values, a DataFrame with one row "
            f"per eye and one column per key; got {type(values).__name__}."
        )
    over = {
        key: (value, int(values[OVER_EYES[key][1][0]].notna().sum()))
        for key, value in over_eyes(values).items()
    }
    over |= dict(more or {})
    rows = []
    for row in ROWS:
        if targets is not None and row.target not in targets:
            continue
        if row.key in over:
            of_eyes, count = np.array([over[row.key][0]], dtype=float), over[row.key][1]
        else:
            column = values[row.key] if row.key in values else pd.Series(dtype=float)
            of_eyes = column.to_numpy(dtype=float)
            count = int(np.isfinite(of_eyes).sum())
        of_eyes = of_eyes[np.isfinite(of_eyes)]
        mean = float(of_eyes.mean()) if len(of_eyes) else math.nan
        spread = float(of_eyes.std(ddof=1)) if len(of_eyes) > 1 else math.nan
        outside = 0
        if row.tolerance is not None and row.key not in over:
            outside = int(sum(row.tolerance.beyond(value) > 0 for value in of_eyes))
        rows.append(
            {
                "key": row.key,
                "target": row.target,
                "name": row.name,
                "unit": row.unit,
                "beside": row.beside,
                "mean": mean,
                "sd": spread,
                "least": float(of_eyes.min()) if len(of_eyes) else math.nan,
                "most": float(of_eyes.max()) if len(of_eyes) else math.nan,
                "n": count,
                "tolerance": row.tolerance.words() if row.tolerance else "",
                "eyes_outside": outside,
                "reading": reading(mean, spread, row.tolerance),
            }
        )
    return pd.DataFrame(rows).set_index("key")


def zone_of_eyes_not_grown(seeds: Sequence[int]) -> dict[str, float]:
    """The avascular zone that the layer model gives eyes that are not grown: the mean
    and the standard deviation (ddof = 1) of the area of its outline over the eyes of
    the seeds, mm^2, and the number of eyes."""
    areas = np.array(
        [
            ca.outline_measures(Layers.of_seed(int(seed)).zone_outline(720))["area_mm2"]
            for seed in seeds
        ]
    )
    return {
        "D1.mean": float(areas.mean()) if len(areas) else math.nan,
        "D1.sd": float(areas.std(ddof=1)) if len(areas) > 1 else math.nan,
        "eyes": float(len(areas)),
    }


def falls_below(profile: Mapping[str, float], plateau: float) -> dict[str, float]:
    """Where the intermediate bed of a field far from the fovea falls below 26 % and
    below 10 % of its plateau, mm from the fovea: from its length per area in rings
    (the keys ``outward.<from>-<to>`` of a measurement) and the plateau of the same
    eye. NaN where it does not fall so low in the rings that the field holds. With
    them, how far out the rings of the field reach (``C3.followed_to``) and the
    length in three of the rings as a share of the plateau
    (``C3.share.<from>-<to>``), which say how far the bed has fallen where it does
    not fall so low."""
    nothing = {"C3.below26": math.nan, "C3.below10": math.nan, "C3.followed_to": math.nan}
    nothing |= {f"C3.share.{ring}": math.nan for ring in _SHARES_OUTWARD}
    rings = sorted(
        (tuple(map(float, key.split(".", 1)[1].split("-"))), value)
        for key, value in profile.items()
        if key.startswith("outward.") and math.isfinite(value)
    )
    if not rings or not (math.isfinite(plateau) and plateau > 0):
        return nothing
    middle = [(low + high) / 2 for (low, high), _ in rings]
    share = [value / plateau for _, value in rings]
    found = {
        f"C3.below{round(100 * level)}": _number(ca.falls_below(middle, share, level))
        for level in (0.26, 0.10)
    }
    shares = {
        f"C3.share.{ring}": _number(profile.get(f"outward.{ring}")) / plateau
        for ring in _SHARES_OUTWARD
    }
    return nothing | found | shares | {"C3.followed_to": rings[-1][0][1]}


# ----------------------------------------------------------------------------
# networks of another maker, and what was measured on them
# ----------------------------------------------------------------------------
def network_names(directory: str | Path) -> list[str]:
    """The networks of the exchange format that a directory holds: the beginnings of
    the names of their files, in their order. ``capillary_anatomy.load`` reads the
    network of a name in that directory.

    A network that was built with side trees, which its description says under the key
    ``side_trees``, is refused by its name: the rows of a report were set on beds without
    them. Its description alone is read here."""
    found = sorted(Path(directory).glob("*_nodes.parquet"))
    if not found:
        raise ValueError(
            f"{directory} holds no network of the exchange format: no file whose name "
            "ends in _nodes.parquet."
        )
    names = [path.name[: -len("_nodes.parquet")] for path in found]
    for name in names:
        try:
            said = json.loads((Path(directory) / f"{name}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue  # what is wrong with a description the format says where it is loaded
        if isinstance(said, dict) and said.get("side_trees"):
            raise ValueError(
                f"The network {name} of {directory} was built with side trees, as its "
                "description says ('side_trees'). The rows of a report were set on beds "
                "without them, and several would not be of what they name there; the "
                "functions of capillary_anatomy measure such a network one by one."
            )
    return names


def second_measurement(path: str | Path) -> dict[str, list[dict[str, str]]]:
    """What the second measurement of the pattern found, by target: of each row of its
    report (a JSON file with a ``table``) that measures what a target measures, the
    ``quantity`` as it words it, what it ``measured`` on the pattern and its
    ``verdict``."""
    try:
        table = json.loads(Path(path).read_text(encoding="utf-8"))["table"]
        by_number = {int(row["number"]): row for row in table}
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(
            f"{path} is not the report of a measurement: a JSON file with a table whose "
            f"rows have a number ({error})."
        ) from None
    return {
        target: [
            {
                "quantity": str(by_number[number].get("quantity", "")),
                "measured": str(by_number[number].get("combined", "")),
                "verdict": str(by_number[number].get("verdict", "")),
            }
            for number in numbers
            if number in by_number
        ]
        for target, numbers in SECOND_MEASUREMENT.items()
    }


# ----------------------------------------------------------------------------
# the evaluation
# ----------------------------------------------------------------------------
@dataclass
class Evaluation:
    """What one run of the report found.

    ``values`` has one row per network that was measured, indexed by (``field``,
    ``table``, ``eye``), and one column per key; ``summaries`` the rows over the eyes
    for every (field, table), as :func:`summarise` gives them; ``reach_and_cost`` one
    row per field that was built; ``refused`` the measurements that a network did not
    allow, with the reason, by field, table and eye; ``of_another_maker`` the rows
    over the networks of another maker, by their field, and ``measured`` what the
    second measurement found on them; ``zone`` the zone of eyes that are not grown;
    ``pictures`` the pictures by the names of their files; and ``settings`` what was
    run.
    """

    values: pd.DataFrame = field(default_factory=pd.DataFrame)
    summaries: dict[tuple[str, str], pd.DataFrame] = field(default_factory=dict)
    reach_and_cost: pd.DataFrame = field(default_factory=pd.DataFrame)
    refused: dict[str, dict[str, str]] = field(default_factory=dict)
    of_another_maker: dict[str, pd.DataFrame] = field(default_factory=dict)
    measured: dict[str, list[dict[str, str]]] = field(default_factory=dict)
    zone: dict[str, float] = field(default_factory=dict)
    pictures: dict[str, np.ndarray] = field(default_factory=dict)
    settings: dict[str, Any] = field(default_factory=dict)


def _load() -> str:
    """The load of the machine in words, as far as it can be read."""
    try:
        one, five, _ = os.getloadavg()
    except (AttributeError, OSError):
        return "a load that could not be read"
    return (
        f"a load of {one:.1f} over the last minute and {five:.1f} over the last five, "
        f"on {os.cpu_count()} cores"
    )


def _traits(eye: Eye) -> dict[str, float]:
    """The traits of an eye beside which its numbers are read: of its layer model and
    of its calibers."""
    of_layers, calibers = Layers.of_state(eye[0]).traits, eye[0]["anat"]["eye"]
    found = {
        f"trait.{name}": float(of_layers[name]) for name in ("t_crit", "density", "lumen")
    }
    return found | {"trait.caliber": float(calibers["caliber"])}


def thick_layers(eye: Eye) -> Layers:
    """The layer model of an eye with one trait changed: a critical thickness two
    standard deviations above the mean of eyes, where the capillary beds end farthest
    from the fovea and the deeper beds are asked for least far out."""
    mean, spread = LAYER_PARAMS["t_crit"]
    return Layers.of_state(eye[0], {"t_crit": (mean + 2.0 * spread, 0.0)})


def _plain(value: Any) -> Any:
    """A value as a JSON file takes it: None for a number that is not finite."""
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer, str)) or value is None:
        return value if isinstance(value, str) or value is None else int(value)
    number = float(value)
    return number if math.isfinite(number) else None


def _source_digest(files: Iterable[Path]) -> str:
    """The SHA-256 of the source of some modules: of their names and their bytes, in
    the order of their names."""
    digest = hashlib.sha256()
    for path in sorted(files, key=lambda file: file.name):
        digest.update(path.name.encode("utf-8") + b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()


def code_that_measures() -> str:
    """The SHA-256 of the source of the two modules that measure a network: the
    measuring functions and this module. A record of a run carries it, so that a
    record that other code made is not taken for one of this code."""
    return _source_digest([Path(ca.__file__), Path(__file__)])


def code_that_builds() -> str:
    """The SHA-256 of the source of the modules that grow an eye and build a field of
    it: every module of the package ``retina``. A record of a field that the package
    built carries it beside :func:`code_that_measures`."""
    return _source_digest(Path(retina.__file__).parent.glob("*.py"))


# The entries of what a record was made with that name code and not a setting.
_CODE = ("package_version", "measured_by", "built_by")


def _record_file(output: Path | None, name: str) -> Path | None:
    """Where a run keeps what it found of one network."""
    return None if output is None else output / "networks" / f"{_file_name(name)}.json"


def _recorded(
    output: Path | None, name: str, made_with: Mapping[str, Any], resume: bool
) -> tuple[dict[str, Any] | None, str]:
    """What an earlier run kept of one network, where a run is to go on with it and
    the record was made as this run would make it, with its pictures still there;
    None otherwise. With it, why a record that is there is not taken: nothing where
    none is there or the run does not go on with what it finds, else that it was made
    by other code, with other settings, or that its pictures are gone."""
    path = _record_file(output, name)
    if not resume or output is None or path is None or not path.is_file():
        return None, ""
    record = json.loads(path.read_text(encoding="utf-8"))
    kept, asked = record.get("made_with") or {}, _plain(made_with)
    if kept != asked:
        settings = [key for key in {*kept, *asked} if key not in _CODE]
        if all(kept.get(key) == asked.get(key) for key in settings):
            return None, "other code than this run has"
        return None, "other settings than this run has"
    pictures = [output / "pictures" / f"{shown}.png" for shown in record.get("pictures", ())]
    if not all(picture.is_file() for picture in pictures):
        return None, "pictures that are no longer there"
    return dict(record), ""


def _record(output: Path | None, name: str, record: Mapping[str, Any]) -> dict[str, Any]:
    """Keep what was found of one network, so that a run that is cut can go on; returns
    the record as it is read again."""
    text = json.dumps(_plain(record), indent=1, allow_nan=False)
    path = _record_file(output, name)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
    return dict(json.loads(text))


def _numbers(record: Mapping[str, Any]) -> dict[str, float]:
    """The numbers of a record that was read: NaN where it holds None."""
    return {key: _number(value) for key, value in record.items()}


def _of_another_maker(
    evaluation: Evaluation,
    directory: str | Path,
    output: Path | None,
    resume: bool,
    say: Callable[[str], None],
) -> None:
    """Step 1: the measurements of the package on the networks that a directory holds,
    over the networks of each field."""
    by_field: dict[str, dict[str, dict[str, float]]] = {}
    for name in network_names(directory):
        files = sorted(Path(directory).glob(f"{name}[_.]*"))
        made_with = {
            "package_version": network.package_version(),
            "measured_by": code_that_measures(),
            "files": {path.name: path.stat().st_size for path in files},
            "last_change": max(path.stat().st_mtime_ns for path in files),
        }
        kept_as = f"another maker {name}"
        record, why_not = _recorded(output, kept_as, made_with, resume)
        if record is None:
            again = f", which an earlier run kept with {why_not}" if why_not else ""
            say(f"measuring {name} of {directory}{again}")
            net = ca.load(Path(directory) / name)
            found = measure(net)
            record = _record(
                output,
                kept_as,
                {
                    "made_with": made_with,
                    "field": f"{net.side:g} mm at ({net.centre[0]:g}, {net.centre[1]:g})",
                    "values": found.values,
                    "refused": found.refused,
                },
            )
        by_field.setdefault(record["field"], {})[name] = _numbers(record["values"])
        key = f"{record['field']} | networks of another maker | {name}"
        evaluation.refused[key] = record["refused"]
    for of_field, of_networks in by_field.items():
        frame = pd.DataFrame.from_dict(of_networks, orient="index")
        evaluation.of_another_maker[of_field] = summarise(frame)


def prepared_directory(output_directory: str | Path, resume: bool = False) -> Path:
    """The directory of a run, made and ready to be written to, before an eye is grown.

    A path that is no directory, a directory that cannot be made and one that takes no
    file are refused with ``ValueError`` and the reason that the operating system
    gives. So is a directory that holds what an earlier run left (one of ``WRITTEN``),
    unless the run is to go on with it (``resume``): the records and the pictures of
    that run would otherwise stay beside the new summary, and nothing would say which
    is which.
    """
    directory = Path(output_directory)
    left = sorted(name for name in WRITTEN if (directory / name).exists())
    if left and not resume:
        raise ValueError(
            f"The output directory {directory} holds what an earlier run of the report "
            f"left ({', '.join(left)}). Go on with it (--resume, or resume=True), which "
            "takes every record that was made as this run would make it and measures "
            "the others again, or name another directory."
        )
    try:
        directory.mkdir(parents=True, exist_ok=True)
        # a file without a name, which is gone when it is closed
        with tempfile.TemporaryFile(dir=directory):
            pass
    except OSError as error:
        reason = error.strerror or str(error)
        raise ValueError(
            f"The output directory {directory} cannot be made or written to: {reason}."
        ) from None
    return directory


def _seeds(seeds: Any) -> list[int]:
    """The seeds of the eyes of a run as whole numbers, or an error: text is none, so
    that ``"11"`` is not taken for the eyes 1 and 1."""
    try:
        if isinstance(seeds, (str, bytes)):
            raise TypeError
        return [operator.index(seed) for seed in seeds]
    except TypeError:
        raise ValueError(
            "The eyes of a run are given by their seeds, whole numbers from 0 up in a "
            f"list or a tuple (dataset.seed_list reads them from a text); got {seeds!r}."
        ) from None


def _one_field(
    eye: Eye,
    named: Field,
    rule: str,
    layers: Layers | None,
    reach_halo: float | None,
    alone: bool,
    wider_halo: float | None = None,
) -> tuple[dict[str, Any], ca.Network]:
    """One field of an eye, built and measured: its ``values`` and what it ``refused``
    and the row of its ``cost`` with its reach; and the network. ``alone`` asks for
    the build in a process of its own as well, and ``wider_halo`` for a build with
    that halo, against which the build with the default halo is held: the row then
    counts the pieces of either that the other lacks or has with another lumen
    (``wider.differ``) and how deep in what is saved the farthest of them lies, from
    the edge of the box of the default build (``wider.reach_mm``; NaN for none)."""
    centre = named.centre_of(eye[0]["anat"])
    params = {**WITHOUT_SIDE_TREES, "stems": TABLES[rule]}
    built = build(eye, centre, named.side, params, layers)
    found = measure(built.net, eye[1])
    cost: dict[str, Any] = {
        "nodes": built.net.node_count,
        "pieces": built.net.piece_count,
        "seconds": built.seconds,
    }
    if reach_halo is not None:
        less = build(eye, centre, named.side, {**params, "halo": reach_halo}, layers)
        cost |= {"seconds_with_less": less.seconds, **reach(less.net, built.net, reach_halo)}
        del less
    if wider_halo is not None:
        more = build(eye, centre, named.side, {**params, "halo": wider_halo}, layers)
        held = reach(built.net, more.net, capillaries.PARAMS["halo"])
        differ = sum(
            count
            for key, count in held.items()
            if key.endswith((".without", ".another_lumen"))
        )
        cost |= {
            "seconds_with_more": more.seconds,
            "wider.halo": wider_halo,
            "wider.differ": differ,
            "wider.reach_mm": held["reach_mm"],
        }
    if alone:
        by_itself = cost_in_a_process(eye, centre, named.side, params)
        cost |= {
            "seconds_alone": by_itself["seconds"],
            "peak_gb": by_itself["peak_bytes"] / 1e9,
        }
    record = {"values": {**_traits(eye), **found.values}, "refused": found.refused}
    return {**record, "cost": cost}, built.net


def evaluate(
    output_directory: str | Path | None = None,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    fields: Sequence[Field] = FIELDS,
    far_fields: Sequence[Field] = FAR_FIELDS,
    tables: Sequence[str] = (EVERY_ROW, STEMS),
    networks: str | Path | None = None,
    measured: str | Path | None = None,
    reach_halo: float | None = REACH_HALO,
    pictures: int = 2,
    memory: bool = True,
    zone_eyes: int = 300,
    far_eyes: int | None = None,
    resume: bool = False,
    grow: Callable[[int], Eye] | None = None,
    say: Callable[[str], None] = lambda line: None,
) -> Evaluation:
    """Measure the capillary beds of several eyes and, with a directory, write the
    report (:func:`write_report`).

    ``seeds`` are the eyes. Each is built, without side trees, as every field of
    ``fields`` under every rule of ``tables``, and the first ``far_eyes`` of them (all, by
    default) as the ``far_fields``, under every rule as well; the first eye also, under the
    first rule, as every far field that shows the cover of the deeper beds (C7), with a
    critical thickness two standard deviations above the mean (:func:`thick_layers`).
    ``networks`` is a directory with networks of another maker in the exchange
    format and ``measured`` the report of the measurement that was made on them
    (step 1 of the module). ``reach_halo`` is the halo of the second build of every
    field (None: no second build, and no third: with a second build the fields of the
    first eye are also built with a halo that is ``WIDER_BY`` wider than the default,
    and held against their default build); ``pictures`` the number of eyes of which
    pictures are drawn, of the first field and of the first far field; ``memory`` whether the
    fields of the first eye are also built in processes of their own, for the memory
    that a field takes; ``zone_eyes`` the number of eyes that are not grown over which
    the area of the zone is taken (0: none).

    With a directory, what is found of a network is kept there as soon as it is found
    (``networks/``), and with ``resume`` a run goes on with what an earlier run kept
    with the same settings, under the same version of the package and by the same
    code (:func:`code_that_measures`, :func:`code_that_builds`): a network that was
    measured so is not built again, and an eye of which every network was measured is
    not grown; a record that was made otherwise is measured again, and ``say`` is told
    so. ``grow`` gives the eye of a seed (:func:`grown`, by default) and ``say`` is
    told what is being done.

    Refused with ``ValueError`` before an eye is grown: a rule that is none; seeds that
    are no whole numbers; fields that are no ``Field`` or, where the run grows its eyes
    itself, do not lie on the fine mesh on which the beds are grown
    (:func:`on_the_fine_mesh`); and a directory that cannot be written to or that holds
    what an earlier run left, unless the run goes on with it
    (:func:`prepared_directory`).
    """
    unknown = [name for name in tables if name not in TABLES]
    if unknown or not tables:
        raise ValueError(
            f"The rules for what a network draws are {list(TABLES)}; got {list(tables)}."
        )
    rules = list(tables)
    seeds = _seeds(seeds)
    fields = _fields(fields, "The fields of a run")
    far_fields = _fields(far_fields, "The fields of a run away from the fovea")
    if grow is None:
        on_the_fine_mesh((*fields, *far_fields))
    output = None
    if output_directory is not None:
        output = prepared_directory(output_directory, resume)
    evaluation = Evaluation()
    shows = {named.name: list(named.shows) for named in (*fields, *far_fields)}
    measured_by, built_by = code_that_measures(), code_that_builds()
    default_halo = float(capillaries.PARAMS["halo"])
    wider_halo = None if reach_halo is None else default_halo + WIDER_BY
    evaluation.settings = {
        "seeds": seeds,
        "fields": [named.name for named in fields],
        "far_fields": [named.name for named in far_fields],
        "tables": rules,
        **WITHOUT_SIDE_TREES,
        "reach_halo": reach_halo,
        "default_halo": default_halo,
        "wider_halo": wider_halo,
        "package_version": network.package_version(),
        "runs_as_installed": network.runs_as_installed(),
        "measured_by": measured_by,
        "built_by": built_by,
        "load_at_the_start": _load(),
        "shows": shows,
    }
    if measured is not None:
        evaluation.measured = second_measurement(measured)
    if networks is not None:
        _of_another_maker(evaluation, networks, output, resume, say)

    # steps 2 to 5: the eyes of the package, field by field
    values: dict[tuple[str, str, str], dict[str, float]] = {}
    cost: list[dict[str, Any]] = []
    far_count = len(seeds) if far_eyes is None else far_eyes
    for number, seed in enumerate(seeds):
        chosen = [(named, rule, False) for rule in rules for named in fields]
        if number < far_count:
            chosen += [(named, rule, False) for rule in rules for named in far_fields]
            if number == 0:
                chosen += [
                    (named, rules[0], True) for named in far_fields if "C7" in named.shows
                ]
        eye: Eye | None = None
        plateau = math.nan
        for named, rule, thick in chosen:
            name = f"{named.name}, {THICK}" if thick else named.name
            shown = number < pictures and not thick
            shown = shown and named in (*fields[:1], *far_fields[:1])
            made_with = {
                "package_version": network.package_version(),
                "measured_by": measured_by,
                "built_by": built_by,
                **WITHOUT_SIDE_TREES,
                "stems": TABLES[rule],
                "reach_halo": None if thick else reach_halo,
                "wider_halo": wider_halo if number == 0 and not thick else None,
                "alone": memory and number == 0 and rule == rules[0] and not thick,
                "pictures": sorted(PICTURES) if shown else [],
            }
            kept_as = f"eye {seed} {name} {rule}"
            record, why_not = _recorded(output, kept_as, made_with, resume)
            if record is None:
                if why_not:
                    say(
                        f"eye {seed}: {name}, {rule}: an earlier run kept it with "
                        f"{why_not}; it is built and measured again"
                    )
                if eye is None:
                    say(f"eye {seed}: growing")
                    eye = (grow or grown)(seed)
                say(f"eye {seed}: {name}, {rule}")
                found, net = _one_field(
                    eye,
                    named,
                    rule,
                    thick_layers(eye) if thick else None,
                    made_with["reach_halo"],
                    made_with["alone"],
                    made_with["wider_halo"],
                )
                drawn_pictures = []
                for of_beds in made_with["pictures"]:
                    file_name = _file_name(f"eye{seed}_{name}_{rule}_{of_beds}")
                    pixels = picture(net, PICTURES[of_beds])
                    evaluation.pictures[file_name] = pixels
                    drawn_pictures.append(file_name)
                    if output is not None:
                        (output / "pictures").mkdir(parents=True, exist_ok=True)
                        Image.fromarray(pixels).save(output / "pictures" / f"{file_name}.png")
                del net
                record = _record(
                    output,
                    kept_as,
                    {"made_with": made_with, **found, "pictures": drawn_pictures},
                )
            elif output is not None:
                say(f"eye {seed}: {name}, {rule}: as an earlier run found it")
                for file_name in record["pictures"]:
                    with Image.open(output / "pictures" / f"{file_name}.png") as kept:
                        evaluation.pictures[file_name] = np.array(kept)
            of_network = _numbers(record["values"])
            # the plateau of the intermediate bed is that of the wider field of the eye
            plateau = of_network.get("C3.plateau", plateau)
            if any(key.startswith("outward.") for key in of_network):
                of_network |= {"C3.plateau": plateau, **falls_below(of_network, plateau)}
            values[name, rule, f"eye {seed}"] = of_network
            evaluation.refused[f"{name} | {rule} | eye {seed}"] = record["refused"]
            of_cost = {
                key: math.nan if value is None else value
                for key, value in record["cost"].items()
            }
            cost.append({"field": name, "table": rule, "eye": seed, **of_cost})
            if thick and name not in shows:
                shows[name] = ["C7"]
                evaluation.settings["far_fields"].append(name)
    evaluation.reach_and_cost = pd.DataFrame(cost)

    more: dict[str, tuple[float, int]] = {}
    if zone_eyes:
        say(f"the zone of {zone_eyes} eyes that are not grown")
        first = seeds[0] if seeds else DEFAULT_SEEDS[0]
        evaluation.zone = zone_of_eyes_not_grown(range(first, first + zone_eyes))
        more = {key: (evaluation.zone[key], zone_eyes) for key in ("D1.mean", "D1.sd")}
    if values:
        frame = pd.DataFrame.from_dict(values, orient="index")
        frame.index = pd.MultiIndex.from_tuples(frame.index, names=["field", "table", "eye"])
        evaluation.values = frame
        first_field = fields[0].name if fields else ""
        for (name, rule), of_field in frame.groupby(level=["field", "table"], sort=False):
            at_the_first = name == first_field
            evaluation.summaries[name, rule] = summarise(
                of_field.droplevel(["field", "table"]),
                (*shows[name], "D1") if at_the_first else shows[name],
                more if at_the_first else None,
            )
    evaluation.settings["load_at_the_end"] = _load()
    if output is not None:
        write_report(evaluation, output)
    return evaluation


# ----------------------------------------------------------------------------
# writing
# ----------------------------------------------------------------------------
def _file_name(name: str) -> str:
    """A name as the name of a file: letters, digits, points and dashes, and one
    underscore for whatever else stands between them."""
    kept = "".join(letter if letter.isalnum() or letter in ".-" else "_" for letter in name)
    while "__" in kept:
        kept = kept.replace("__", "_")
    return kept.strip("_")


def _told(value: float) -> str:
    """A number in the digits in which the summary gives it."""
    if not math.isfinite(value):
        return "not measured"
    return f"{value:.4g}" if abs(value) >= 100 else f"{value:.3g}"


def _mean_and_spread(row: pd.Series) -> str:
    """The mean of a row with the spread and the span of its eyes."""
    if not math.isfinite(row["mean"]):
        return "not measured"
    text = _told(row["mean"])
    if math.isfinite(row["sd"]):
        text += f" ± {_told(row['sd'])} ({_told(row['least'])} to {_told(row['most'])})"
    return text


def _read(row: pd.Series) -> str:
    """The reading of a row, with the single eyes outside its tolerance."""
    text = str(row["reading"])
    if row["tolerance"] and row["n"] > 1 and math.isfinite(row["sd"]):
        text += f"; {int(row['eyes_outside'])} of {int(row['n'])} outside"
    return text


def _target_lines(name: str) -> list[str]:
    """What a target asks for, as ``TARGETS`` has it."""
    target = ca.TARGETS[name]
    required = " *Required of any network.*" if target.kind == ca.REQUIRED else ""
    source = f" ({target.source})" if target.source else ""
    return [
        f"**{name}.** {target.quantity[0].upper()}{target.quantity[1:]}.{required}",
        "",
        f"Value: {target.value}{source}. Tolerance: {target.tolerance}.",
    ]


def _table_of(name: str, columns: Mapping[str, pd.DataFrame]) -> list[str]:
    """One target as lines of a summary: what it asks for, and a table of its numbers
    with a pair of columns, what was found and its reading, for each given set of
    rows over eyes."""
    of_target = {head: rows[rows["target"] == name] for head, rows in columns.items()}
    heads = [
        f"{head} ({int(rows['n'].max()) if len(rows) else 0})"
        for head, rows in of_target.items()
    ]
    lines = [*_target_lines(name), ""]
    lines.append(
        "| number | tolerance | " + " | ".join(f"{head} | reading" for head in heads) + " |"
    )
    lines.append("|---|---|" + "---|---|" * len(heads))
    numbers: dict[str, pd.Series] = {}
    for rows in of_target.values():
        for key, row in rows.iterrows():
            numbers.setdefault(str(key), row)
    for key, row in numbers.items():
        cells = []
        for rows in of_target.values():
            found = key in rows.index
            cells += (
                [_mean_and_spread(rows.loc[key]), _read(rows.loc[key])] if found else ["", ""]
            )
        label = f"{row['name']}{' (beside)' if row['beside'] else ''}"
        unit = f" [{row['unit']}]" if row["unit"] else ""
        lines.append(f"| {label}{unit} | {row['tolerance']} | " + " | ".join(cells) + " |")
    return [*lines, ""]


def _own_eyes(evaluation: Evaluation, name: str) -> dict[str, pd.DataFrame]:
    """The rows of a target over the networks of the pattern's own eyes: of the field
    with the most networks that have a number of the target; none where no network
    has one."""
    best: tuple[int, str] | None = None
    for of_field, rows in evaluation.of_another_maker.items():
        has = rows[(rows["target"] == name) & rows["mean"].notna()]
        if len(has) and (best is None or int(has["n"].max()) > best[0]):
            best = (int(has["n"].max()), of_field)
    if best is None:
        return {}
    return {f"the pattern's own eyes, {best[1]}": evaluation.of_another_maker[best[1]]}


def _off_where_on(evaluation: Evaluation) -> list[str]:
    """The numbers in which the eyes of the package read near or outside while the
    eyes on which the pattern was measured read inside, each with the parameters that
    were set on its target: in the fields about the fovea, which the pattern's own
    eyes were measured in, with every row drawn, as they were."""
    lines = []
    about_the_fovea = evaluation.settings.get("fields", ())
    for (field_name, rule), rows in evaluation.summaries.items():
        if rule != EVERY_ROW or field_name not in about_the_fovea:
            continue
        for key, row in rows.iterrows():
            if row["beside"] or row["reading"] not in ("near", "outside"):
                continue
            own = _own_eyes(evaluation, row["target"])
            theirs = SECOND_READING.get(row["target"], "")
            if own:
                (rows_of_own,) = own.values()
                on = key in rows_of_own.index and rows_of_own.loc[key, "reading"] == "inside"
                was = "the pattern's own eyes read inside by the same function"
            else:
                on = theirs.startswith("inside")
                was = f"the second measurement of the pattern read: {theirs}"
            if not on:
                continue
            fitted = SET_ON.get(row["target"])
            what_was_set = (
                f"Set on this target: {fitted}."
                if fitted
                else "No parameter is recorded as set on this target."
            )
            lines.append(
                f"- **{row['target']}**, {row['name']} ({field_name}): "
                f"{_mean_and_spread(row)} against {row['tolerance']}, {row['reading']}; "
                f"{was}. {what_was_set}"
            )
    return lines


def _reach_told(value: float, halo: float) -> str:
    """A reach in the words of the summary: under the halo where nothing differed."""
    return _told(value) if math.isfinite(value) else f"under {halo:g}"


def _reach_and_cost_lines(cost: pd.DataFrame, settings: Mapping[str, Any]) -> list[str]:
    """Reach and cost of the builds as lines of a summary. ``settings`` are those of
    the run, of which the halo of the second builds, the default halo and the halo of
    the third builds are read."""
    lines = []
    halo = settings.get("reach_halo")
    default = settings.get("default_halo", capillaries.PARAMS["halo"])
    if halo is not None and "reach_mm" in cost:
        compared = cost[cost["beds.without"].notna()]
        lines += [
            f"Every field was built a second time with a halo of {halo:g} mm, where a "
            f"field has {default:g} mm by default. The reach is the distance from the "
            "edge of that smaller box to the farthest piece of what is saved that the "
            "two builds do not share, or share with another lumen; where the two builds "
            "differ in nothing, the rules reached less than that halo. It is a reach "
            f"from a halo of {halo:g} mm: it says how far the rules read into what a "
            "build with so little tissue about it saves, and it is no difference "
            "between two builds with the default halo.",
            "",
            "| field | table | fields | fields that differ | largest reach (mm) | of the "
            "grown beds | of the bed of the nerve fibre layer | of the drawn vessels | "
            "most pieces without a partner in one field |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for (field_name, rule), group in compared.groupby(["field", "table"], sort=False):
            without = group[["beds.without", "nerve_fibre_bed.without", "drawn.without"]]
            lines.append(
                f"| {field_name} | {rule} | {len(group)} | "
                f"{int(group['reach_mm'].notna().sum())} | "
                f"{_reach_told(group['reach_mm'].max(), halo)} | "
                f"{_reach_told(group['beds.reach_mm'].max(), halo)} | "
                f"{_reach_told(group['nerve_fibre_bed.reach_mm'].max(), halo)} | "
                f"{_reach_told(group['drawn.reach_mm'].max(), halo)} | "
                f"{int(without.sum(axis=1).max())} |"
            )
        lines.append("")
        if compared["reach_mm"].notna().any():
            farthest = compared.loc[compared["reach_mm"].idxmax()]
            largest = float(farthest["reach_mm"])
            lines.append(
                f"The largest reach is {_told(largest)} mm ({farthest['field']}, "
                f"{farthest['table']}, eye {farthest['eye']}). The default halo of "
                f"{default:g} mm is {_told(default - largest)} mm more than that."
            )
            if largest > default - ROOM_TO_SPARE:
                lines.append(
                    f"A reach that comes within {ROOM_TO_SPARE:g} mm of the halo with "
                    "which a field is built by default, or passes it, is a reason to "
                    "raise that halo."
                )
        else:
            lines.append(f"No field differs: every reach is under {halo:g} mm.")
        lines.append("")
    if "wider.differ" in cost and cost["wider.differ"].notna().any():
        held = cost[cost["wider.differ"].notna()]
        wider = float(held["wider.halo"].iloc[0])
        lines += [
            f"Whether the default halo holds the rules: the fields of eye "
            f"{held['eye'].iloc[0]} were built a third time with a halo of {wider:g} mm "
            f"in place of the default {default:g} mm, and the pieces of what is saved "
            "that only one of the two builds has, or that the two have with another "
            "lumen, were counted. A field in which that count is not 0 is a field that "
            "the default halo does not hold.",
            "",
            "| field | table | pieces that differ | the farthest of them, from the edge "
            "of the box of the default build (mm) |",
            "|---|---|---|---|",
        ]
        lines += [
            f"| {row['field']} | {row['table']} | {int(row['wider.differ'])} | "
            + (_told(row["wider.reach_mm"]) if row["wider.differ"] else "none")
            + " |"
            for _, row in held.iterrows()
        ]
        lines.append("")
    required = "; ".join(
        f"a field of {side:g} mm in at most {seconds:g} s and {memory:g} GB"
        for side, (seconds, memory) in REQUIRED_COST.items()
    )
    lines += [
        "The seconds of a build are those of one call in the process of the report, "
        "with the plan of the eye and with the flow. The machine "
        f"was as busy as the load above says. Required on an idle machine: {required}.",
        "",
        "| field | table | builds | seconds, least | median | most | pieces, median |",
        "|---|---|---|---|---|---|---|",
    ]
    for (field_name, rule), group in cost.groupby(["field", "table"], sort=False):
        lines.append(
            f"| {field_name} | {rule} | {len(group)} | {group['seconds'].min():.1f} | "
            f"{group['seconds'].median():.1f} | {group['seconds'].max():.1f} | "
            f"{int(group['pieces'].median())} |"
        )
    lines.append("")
    if "peak_gb" in cost and cost["peak_gb"].notna().any():
        lines += [
            "In a process of its own, which holds nothing else, and without the flow:",
            "",
            "| field | table | eye | seconds | most memory (GB) |",
            "|---|---|---|---|---|",
        ]
        lines += [
            f"| {row.field} | {row.table} | {row.eye} | {row.seconds_alone:.1f} | "
            f"{row.peak_gb:.2f} |"
            for row in cost[cost["peak_gb"].notna()].itertuples()
        ]
        lines.append("")
    return lines


def _made_with(settings: Mapping[str, Any]) -> str:
    """What a summary says of the code that ran: the version that the installation
    of the package records, as far as it is known to be that of the code that ran,
    and the digests of the source by which a record of the run is told from one of
    other code."""
    recorded = settings.get("package_version")
    if recorded == network.NO_VERSION:
        version = "run from its source without an installation, and so without a version"
    elif settings.get("runs_as_installed"):
        version = f"version {recorded}"
    else:
        version = (
            f"its installation records version {recorded}, but the package was installed "
            "in place or run from another copy of its source, so the code that ran may be "
            "newer than that version"
        )
    digests = [
        f"{what} {str(settings[key])[:12]}"
        for key, what in (
            ("measured_by", "measuring modules"),
            ("built_by", "modules of the eye and its beds"),
        )
        if settings.get(key)
    ]
    told = f" (SHA-256 of the source: {'; '.join(digests)})" if digests else ""
    return f"- package: {version}{told}"


def _evaluation(evaluation: Any) -> Evaluation:
    """What a run found, or an error for what is no such thing."""
    if not isinstance(evaluation, Evaluation):
        raise ValueError(
            "A report is written of what a run found, a capillary_report.Evaluation as "
            f"evaluate gives it; got {type(evaluation).__name__}."
        )
    return evaluation


def summary_markdown(evaluation: Evaluation) -> str:
    """The summary of a run: what was run, the functions of the package on the
    networks of another maker, the eyes of the package row by row, reach and cost, the
    fields away from the fovea, and the pictures."""
    settings = _evaluation(evaluation).settings
    shows = settings.get("shows", {})
    lines = [
        "# The capillary beds, measured",
        "",
        CAVEAT,
        "",
        "The reading of a number is of the mean over the eyes against the tolerance of "
        "its target: *inside*; *near*, outside by less than the standard deviation "
        "between the eyes; *outside*; *reported*, without a tolerance; *not measured*. "
        "Beside it stands how many single eyes lie outside the tolerance. A mean is "
        "followed by the standard deviation between the eyes (ddof = 1) and by the "
        "least and the most of them; the number of eyes stands in the head of a "
        "column. A number marked (beside) is no part of its target: another reading of "
        "the same quantity, or what the number of the target is a share of.",
        "",
        "## What was run",
        "",
        f"- eyes: seeds {', '.join(str(seed) for seed in settings.get('seeds', []))}",
        f"- fields: {'; '.join([*settings.get('fields', []), *settings.get('far_fields', [])])}",
        f"- what a network draws of the node table: {'; '.join(settings.get('tables', []))}",
        "- side trees: none, in every field, whatever the default of the beds is",
        _made_with(settings),
        f"- the machine had {settings.get('load_at_the_start')} at the start and "
        f"{settings.get('load_at_the_end')} at the end",
        "",
        "## 1. The measuring functions on the networks of the pattern's own eyes",
        "",
    ]
    if not evaluation.of_another_maker:
        lines += [
            "No networks of another maker were given (`--networks`): this step was not "
            "run. The readings of the second measurement that are named below are those "
            "of its report.",
            "",
        ]
    else:
        lines += [
            "The functions of the package on the networks that the generator of the "
            "pattern saved, as networks of the exchange format, beside what the second "
            "measurement found on the eyes of the same seeds with its own code. A "
            "difference is one of definition, which the line under a table names, or a "
            "fault of a function.",
            "",
        ]
        for name in ca.TARGETS:
            columns = {
                of_field: rows
                for of_field, rows in evaluation.of_another_maker.items()
                if rows.loc[rows["target"] == name, "mean"].notna().any()
            }
            if not columns:
                continue
            lines += _table_of(name, columns)
            for found in evaluation.measured.get(name, ()):
                verdict = f" Its verdict: {found['verdict']}." if found["verdict"] else ""
                lines += [
                    f"Second measurement, \"{found['quantity']}\": {found['measured']}."
                    f"{verdict}",
                    "",
                ]
            if name in READ_OTHERWISE:
                lines += [f"Read otherwise: {READ_OTHERWISE[name]}", ""]
            if name in NOT_CARRIED:
                lines += [f"Not carried: {NOT_CARRIED[name]}", ""]

    lines += ["## 2. The eyes of the package", ""]
    for field_name in settings.get("fields", []):
        of_field = {
            rule: rows
            for (named, rule), rows in evaluation.summaries.items()
            if named == field_name
        }
        if not of_field:
            continue
        lines += [f"### {field_name}", ""]
        for name in ca.TARGETS:
            if not any((rows["target"] == name).any() for rows in of_field.values()):
                continue
            lines += _table_of(name, {**of_field, **_own_eyes(evaluation, name)})
            if name in SECOND_READING:
                lines += [
                    f"Reading of the second measurement of the pattern: "
                    f"{SECOND_READING[name]}.",
                    "",
                ]
            if name in NOT_CARRIED and not evaluation.of_another_maker:
                lines += [f"Not carried: {NOT_CARRIED[name]}", ""]
    lines += ["### Where the eyes of the package read otherwise than the pattern's own", ""]
    lines += _off_where_on(evaluation) or [
        "No number of a target reads near or outside where the pattern's own eyes read "
        "inside."
    ]
    lines += ["", "## 3. Reach and cost", ""]
    if len(evaluation.reach_and_cost):
        lines += _reach_and_cost_lines(evaluation.reach_and_cost, settings)
    lines += ["## 4. The fields away from the fovea", ""]
    for field_name in settings.get("far_fields", []):
        of_field = {
            rule: rows
            for (named, rule), rows in evaluation.summaries.items()
            if named == field_name
        }
        if not of_field:
            continue
        lines += [f"### {field_name}", ""]
        for name in shows.get(field_name, ()):
            lines += _table_of(name, of_field)
    lines += ["## 5. Pictures", ""]
    if evaluation.pictures:
        lines += [
            f"`pictures/` holds {len(evaluation.pictures)} pictures at {PICTURE_UM:g} um "
            "per pixel: the vessels with the labels of the bed of the nerve fibre layer "
            "and of the superficial bed, the drawn vessels among them, and the deep bed "
            "alone, each projected as lines of its lumen. They are geometry, drawn by "
            "the rule of the masks of a dataset, and no images of an instrument.",
            "",
        ]
    else:
        lines += ["No pictures were drawn.", ""]
    lines += [
        "## Files",
        "",
        "`values.csv` holds every number of every network, `rows.csv` the rows over the "
        "eyes of every field and table, `reach_and_cost.csv` every build, `refused.json` "
        "the measurements that a network did not allow, each with its reason, and "
        "`report.json` what was run.",
        "",
    ]
    return "\n".join(lines)


def write_report(evaluation: Evaluation, output_directory: str | Path) -> Path:
    """Write a run as the directory that the module describes; returns the path of
    ``summary.md``. What is no run is refused before the directory is made."""
    evaluation = _evaluation(evaluation)
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    evaluation.values.to_csv(output / "values.csv")
    rows = [
        frame.assign(field=named, table=rule).reset_index()
        for (named, rule), frame in evaluation.summaries.items()
    ]
    rows += [
        frame.assign(field=of_field, table="networks of another maker").reset_index()
        for of_field, frame in evaluation.of_another_maker.items()
    ]
    of_rows = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    of_rows.to_csv(output / "rows.csv", index=False)
    evaluation.reach_and_cost.to_csv(output / "reach_and_cost.csv", index=False)
    record = {
        **evaluation.settings,
        "zone_of_eyes_not_grown": evaluation.zone,
        "second_measurement": evaluation.measured,
        "caveat": CAVEAT,
    }
    for name, held in (("refused.json", evaluation.refused), ("report.json", record)):
        text = json.dumps(_plain(held), indent=1, allow_nan=False)
        (output / name).write_text(text + "\n", encoding="utf-8")
    for name, pixels in evaluation.pictures.items():
        (output / "pictures").mkdir(exist_ok=True)
        Image.fromarray(pixels).save(output / "pictures" / f"{name}.png")
    summary = output / "summary.md"
    summary.write_text(summary_markdown(evaluation), encoding="utf-8")
    return summary


# ----------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------
@click.command()
@click.option(
    "--seeds",
    default=f"{DEFAULT_SEEDS[0]}-{DEFAULT_SEEDS[-1]}",
    show_default=True,
    help="The eyes: seeds and ranges of seeds, separated by commas.",
)
@click.option(
    "--field",
    "fields",
    multiple=True,
    metavar="X,Y,SIDE",
    help="A square field in place of the two that are built by default: its centre and "
    "its side in mm. May be given several times.",
)
@click.option(
    "--networks",
    default=None,
    type=click.Path(exists=True, file_okay=False),
    help="A directory with networks of another maker in the exchange format, on which "
    "the measuring functions are run first.",
)
@click.option(
    "--measured",
    default=None,
    type=click.Path(exists=True, dir_okay=False),
    help="The report of the measurement that was made on those networks (JSON).",
)
@click.option(
    "--far-eyes",
    default=None,
    type=click.IntRange(min=0),
    help="How many of the eyes are also built as the fields away from the fovea. "
    "Default: all.",
)
@click.option("--no-far-fields", is_flag=True, help="Build no field away from the fovea.")
@click.option("--no-reach", is_flag=True, help="Build no field a second time.")
@click.option(
    "--pictures",
    default=2,
    show_default=True,
    type=click.IntRange(min=0),
    help="Of how many eyes pictures are drawn.",
)
@click.option(
    "--zone-eyes",
    default=300,
    show_default=True,
    type=click.IntRange(min=0),
    help="Over how many eyes that are not grown the area of the avascular zone is taken.",
)
@click.option(
    "--resume",
    is_flag=True,
    help="Go on with what an earlier run left in the output directory: a network that "
    "it measured with these settings and with this code of the package is not built "
    "again, and one that other code measured is measured again. Without it a directory "
    "that holds what an earlier run left is refused.",
)
@click.option(
    "--output-dir",
    default=DEFAULT_DIRECTORY,
    show_default=True,
    type=click.Path(),
    help="Where the report is written. The directory is made and tried before an eye "
    "is grown.",
)
def main(
    seeds: str,
    fields: tuple[str, ...],
    networks: str | None,
    measured: str | None,
    far_eyes: int | None,
    no_far_fields: bool,
    no_reach: bool,
    pictures: int,
    zone_eyes: int,
    resume: bool,
    output_dir: str,
) -> None:
    """Grow eyes, build fields of them with their capillary beds, without side trees,
    measure them and write what was found beside the value of every quantity, row by row.

    The numbers are diagnostics: there is no sum of them, and none is to be made.
    """
    far_fields = () if no_far_fields else FAR_FIELDS
    try:
        eyes = dataset.seed_list(seeds)
        chosen = tuple(field_of(text) for text in fields) or FIELDS
        on_the_fine_mesh((*chosen, *far_fields))
        if networks is not None:
            network_names(networks)
        if measured is not None:
            second_measurement(measured)
        prepared_directory(output_dir, resume)
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    evaluation = evaluate(
        output_dir,
        seeds=eyes,
        fields=chosen,
        far_fields=far_fields,
        networks=networks,
        measured=measured,
        reach_halo=None if no_reach else REACH_HALO,
        pictures=pictures,
        zone_eyes=zone_eyes,
        far_eyes=far_eyes,
        resume=resume,
        say=click.echo,
    )
    click.echo(
        f"{len(evaluation.values)} networks measured. Wrote {Path(output_dir) / 'summary.md'}"
    )


if __name__ == "__main__":
    main()
