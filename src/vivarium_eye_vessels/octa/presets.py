"""Presets of the OCTA instrument: one device, scan pattern and export software as numbers.

A preset says everything about a device that the instrument model needs and that does
not depend on a single scan: the scan pattern, the constants of the signal law, speckle
and looks, static noise, tails and their removal, the rates of residual motion, the rules
by which the software cuts its slabs, and the display. It is a frozen record of numbers
and names. It holds no array and reads no file.

    angiovue = PRESETS["angiovue_3mm"]
    zeiss = preset("plex_3mm", export_pixels=1024)       # the same device, another export
    EVIDENCE["plex_3mm"]["display.white"]                # where a number comes from
    plateau_gain(angiovue)                               # the unit V of its pictures

``PRESETS`` holds six: AngioVue at 3 mm and at 6 mm (the HD pattern), Triton at 3 and
6 mm, PLEX Elite at 3 and 6 mm. Their order is fixed: the number of a preset is its place
in ``PRESETS``.

**Units.** Lengths are um unless a name ends in ``_mm`` or ``_px`` (pixels of the
picture: one A-scan). Offsets of a slab are um, positive downward. Times are ms. A level
of brightness is in units of V: the level at which a picture shows the plateau of its
wide vessels, which is :func:`plateau_gain` times the signal of free flow.

**Evidence.** ``EVIDENCE[name][place]`` says where a number of the preset ``name`` comes
from. ``place`` is the field of ``Preset``, or the way to a number inside it:
``display.white``, ``motion.event_rate``, ``noise.0.scale`` (0 the inner zone, 1 the
outer), ``slabs.deep.gain``. An entry begins with the kind of the number and a colon:

``P``  published;
``D``  derived, from published numbers or from other numbers of the preset;
``F``  fitted on real pictures, or read from them;
``E``  a start value from an experiment, to be fitted;
``A``  assumed;
``R``  read on a raw volume of a research system. No entry of the six presets has this
       kind: none of them holds such a number.

An ``F`` or ``E`` entry names its data set (``Data:``) or its experiment
(``Experiment:``) and the statistic that was matched (``Statistic:``). A number that is
carried from another preset says so.

**None of the presets is fitted.** Every number that a fit of the instrument is to set
is a start value, and its entry says so. The numbers of ``angiovue_3mm`` that were
measured on pictures of ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880) were
measured on all 39 scans of that data set. Nine of them are its test folder, on which
methods that were trained on simulated pictures are to be tested: each such number
stands as a start value until it has been measured again on the 30 scans of the
training folder, and no number is to be fitted on the test folder. An entry that sets a
rendering against ROSE-1 says which part of the set it used.
``rests_on_all_scans(name)`` gives the places of a preset whose numbers are of that
kind, and ``NOT_CLAIMED`` what else a preset must not be taken to claim: each of its
lines completes the sentence "A preset does not claim ..." and stands with the names of
the presets that it holds for.

**Forms.** Where the evidence has not decided between two rules of the instrument, a
preset says which of them it holds, as a word or as a number whose 0 means that the
rule is off: the law of one look (``look_law``, one of ``LOOK_LAWS``, with
``speckle_pairs``), the rule by which a lumen is given its looks (``looks_rule``, one of
``LOOKS_RULES``), a weight of the tail that rises with the calibre of the vessel
(``tail_by_calibre_um``) and a scale of the static noise that grows with the tissue
(``scale_per_um`` of a zone). Every preset holds the form with which its numbers were
set: the log-normal law, one look more than the height of a lumen gives, one weight and
one scale. The forms are not switches that can be thrown one by one: the speckle of a
preset, the looks that it sees and its overlap constant belong to the law and to the
rule that they were set with. ``preset()`` takes another form without a word; the
numbers beside it then were not set for it. ``digest(preset)`` is one text for the
state of a preset, forms and numbers, by which what was made for its pictures knows
them again.

A new device is ``preset(name, **changes)`` of the nearest one, or a new entry of
``PRESETS`` with its entries in ``EVIDENCE``.
"""

from __future__ import annotations

import dataclasses
import functools
import hashlib
import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from numbers import Integral, Real
from types import NoneType, UnionType
from typing import Any, get_args, get_origin, get_type_hints

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtri

from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.surfaces import SURFACES

# The laws of one look, a reading of the fluctuating signal of moving blood: a
# log-normal number, or the mean of one to three Weibull variates.
LOOK_LAWS: tuple[str, ...] = ("lognormal", "weibull")
# The rules by which a lumen is given its looks: one look and one more for every 5 um of
# its height, or one for every 5 um of its height and one at the least.
LOOKS_RULES: tuple[str, ...] = ("plus_one", "at_least_one")

# The families of the static noise: how the upper tail of one resolution cell falls.
_FAMILIES = ("laplace", "normal")
# The fields of a record that hold one word of a list, each with its list.
_WORDS = {"family": _FAMILIES, "look_law": LOOK_LAWS, "looks_rule": LOOKS_RULES}
# The numbers of a preset that may be infinite: without a limit an A-scan sees every look.
_MAY_BE_INFINITE = ("looks_max",)
# The numbers that a record refuses below 0: what is taken from the radius of every
# lumen, and the two forms whose 0 says that their rule is off.
_NOT_BELOW_0 = ("scatter_inset_um", "tail_by_calibre_um", "scale_per_um")
# The most pairs of repeats whose mean one look of the Weibull law can be.
_MOST_PAIRS = 3
# The overlap constant of Su 2016, Table 2: its value up to a sampling step (um), its
# rise per um of step beyond, and its greatest value.
_OVERLAP_B = (0.32, 11.5, 0.027, 0.63)
# Points of the unit interval over which the expected largest look is averaged.
_GAIN_POINTS = 200001
# The shape of a Weibull variate is looked for between these: a coefficient of variation
# of 370,000 at the one end and of 0.00013 at the other.
_WEIBULL_SHAPES = (0.05, 1e4)
# The mean of two or of three Weibull variates has its distribution from a table: so
# many nodes for each variate, by the number of variates.
_WEIBULL_NODES = {2: 1024, 3: 128}
# The lumen whose plateau is the unit of a picture with speckle that is correlated in
# depth, um, and the columns over which that plateau is averaged.
_REFERENCE_LUMEN_UM = 60.0
_REFERENCE_COLUMNS = 200000
# The speckle of a cell is correlated over no more depth than this, um: the chain makes
# the numbers of a cell from those of the cells four sigmas to either side of it, and
# every one of them has to have a key.
_MOST_SPECKLE_DEPTH_UM = 500.0


# ----------------------------------------------------------------------------
# the records
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class SlabRule:
    """How a device cuts one slab: from a surface to a surface, each with an offset.

    ``top`` and ``bottom`` are a name of ``surfaces.SURFACES`` and an offset in um
    (positive is deeper). ``removal`` says whether the device removes the projections
    of the vessels above from this slab. ``gain`` is a factor on the flow that lies in
    the slab itself, and on nothing else: not on its noise and not on its tails.
    """

    top: tuple[str, float]
    bottom: tuple[str, float]
    removal: bool
    gain: float

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Noise:
    """Static noise of one depth zone, as the largest of K values of one family.

    The zone lies between ``top`` and ``bottom``, each a surface and an offset in um.
    One value is ``offset + scale x`` in units of V, x a number with median 0 whose
    upper tail is that of the ``family`` ("laplace" or "normal"). K is ``cells_min``
    where the zone has no thickness and grows by ``cells_per_um`` for every um of it.
    ``corr_fast_px`` and ``corr_slow_px`` are the sigmas of the Gaussian that correlates
    the noise along a row of the picture (along a B-scan of the first volume) and along
    a column (across those B-scans). ``scale_per_um`` is a form of the zone: with it
    above 0 the scale grows with the tissue, to ``scale`` x (1 + ``scale_per_um`` x
    thickness of the zone in um); 0, which every preset holds, is one scale at every
    thickness. A value below 0 is refused.
    """

    top: tuple[str, float]
    bottom: tuple[str, float]
    family: str
    scale: float
    offset: float
    cells_min: float
    cells_per_um: float
    corr_fast_px: float
    corr_slow_px: float
    scale_per_um: float = 0.0

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Motion:
    """What tracking and re-scanning leave of the movement of the eye.

    ``event_rate`` is the mean number of events in one volume: an offset of the eye of
    up to ``offset_um`` per axis that is held for ``hold_lines`` B-scans (least and
    most). A share ``bright_share`` of the events begins with a bright line that
    raises the B-scan by a share in ``bright_strength`` of the way to free flow, a
    share ``dark_share`` with a dark line whose gain lies in ``dark_gain``, and the
    rest with no line. ``strip_rate`` is the mean number of strips of the merged
    picture, runs of lines that are displaced in both volumes alike: along rows, then
    along columns. A share ``raise_share`` of all B-scans is raised a little, by an
    exponential number of mean ``raise_mean``. A blink covers ``blink_lines`` B-scans
    (least and most).
    """

    event_rate: float
    strip_rate: tuple[float, float]
    bright_share: float
    dark_share: float
    bright_strength: tuple[float, float]
    dark_gain: tuple[float, float]
    offset_um: float
    hold_lines: tuple[int, int]
    raise_share: float
    raise_mean: float
    blink_lines: tuple[int, int]

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Display:
    """From the signal in units of V to the grey levels of the exported picture.

    ``black`` is shown at grey 0 and ``white`` at grey 255. With ``white_percentile``
    the white is set for every picture instead: that percentile of the superficial
    picture is shown at the grey level ``white_grey``, and ``white`` is not read.
    ``gamma`` bends the curve, ``levels`` is the number of grey levels that the picture
    uses, and ``jpeg_quality`` the quality of a JPEG step (None: no such step).
    ``local_background`` is an amount and a sigma in um: that share of a Gaussian mean
    of the picture is subtracted from it; (0, 0) subtracts nothing.
    ``row_offset_removal`` is the share of the offset of each row of the picture that
    the software takes away.
    """

    black: float
    white: float
    white_percentile: float | None
    white_grey: int
    gamma: float
    levels: int
    jpeg_quality: int | None
    local_background: tuple[float, float]
    row_offset_removal: float

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Preset:
    """One device, scan pattern and export software, in the order of the chain.

    The pattern: ``field_mm`` is the side of the square field, ``a_scans`` and
    ``b_scans`` its grid, ``export_pixels`` the side of the exported picture,
    ``volumes`` the number of volumes that are merged (2: one with the fast axis along
    x, one along y), ``repeats`` the repeats of a B-scan (recorded, not read) and
    ``interscan_ms`` the time between two of them. ``device`` is the name of the
    device in the description of a data set.

    The signal: ``scatter_inset_um`` is taken from the radius of every lumen before it
    is drawn (0 or more). A vessel whose red cells move at the speed v reads ``1 -
    exp(-flow_alpha_per_ms interscan_ms v / flow_v_ref)`` of its saturated signal, and
    ``flow_coupling`` is the power with which the flow signal follows the local
    reflectance. ``beam_fwhm_um`` is the width of the beam, ``scan_duty`` the share of
    a pitch that it travels during one A-scan and ``overlap_b`` the constant B of the
    overlap law. ``speckle_cv`` is the coefficient of variation of one look,
    ``speckle_corr`` its correlation between neighbouring A-scans along the fast axis
    and ``speckle_depth_um`` the full width at half maximum of its correlation in depth
    (0: none). ``look_law`` is the law of one look, a word of ``LOOK_LAWS``:
    "lognormal", or "weibull", the mean of ``speckle_pairs`` Weibull variates (1, 2 or
    3; not read under the other law). ``looks_max`` is the number of looks of blood
    that an A-scan sees, counted from the top (it may be infinite), and ``looks_rule``
    the rule by which a lumen is given its looks, a word of ``LOOKS_RULES``: "plus_one",
    one look and one more for every 5 um of its height, or "at_least_one", one for
    every 5 um of its height and one at the least.

    The picture: ``tail_weight`` is the brightness of the copy of a vessel in a deeper
    slab as a share of the vessel's own. With ``tail_by_calibre_um`` above 0 that
    weight rises with the calibre of the vessel, with this length in um as the scale
    of the rise; 0 is one weight for every vessel. ``removal_residue`` is the share of
    the copy which the removal of projections leaves, ``smooth_px`` the sigma of the
    blur beyond the beam. ``slabs`` holds the rule of every slab by its name, ``noise``
    the static noise of the inner and of the outer depth zone, ``motion`` and
    ``display`` the two records of those names, and ``display_gain_sd`` the spread
    between scans of a gain before the display, as the standard deviation of its
    logarithm.

    The slabs cannot be changed in place; :func:`preset` gives a preset with others.
    """

    name: str
    device: str
    field_mm: float
    a_scans: int
    b_scans: int
    export_pixels: int
    volumes: int
    repeats: int
    interscan_ms: float
    beam_fwhm_um: float
    scan_duty: float
    overlap_b: float
    scatter_inset_um: float
    flow_alpha_per_ms: float
    flow_v_ref: float
    flow_coupling: float
    speckle_cv: float
    speckle_corr: float
    speckle_depth_um: float
    look_law: str
    speckle_pairs: int
    looks_max: float
    looks_rule: str
    tail_weight: float
    tail_by_calibre_um: float
    removal_residue: float
    smooth_px: float
    slabs: Mapping[str, SlabRule]
    noise: tuple[Noise, Noise]
    motion: Motion
    display: Display
    display_gain_sd: float

    def __post_init__(self) -> None:
        _settle(self)


class _Slabs(dict[str, SlabRule]):
    """The slab rules of a preset by the names of their slabs: a dict that cannot be
    changed, so that a preset is the same whoever has held it."""

    def _refuse(self, *args: Any, **kwargs: Any) -> None:
        raise TypeError(
            "The slabs of a preset cannot be changed. preset(name, slabs={...}) gives a "
            "preset with other slabs."
        )

    __setitem__ = __delitem__ = __ior__ = _refuse
    clear = pop = popitem = setdefault = update = _refuse

    def __hash__(self) -> int:
        return hash(frozenset(self.items()))

    def __reduce__(self) -> tuple[type, tuple[dict[str, SlabRule]]]:
        return type(self), (dict(self),)


# ----------------------------------------------------------------------------
# what a record may hold
# ----------------------------------------------------------------------------
def _settle(record: Any) -> None:
    """Give every field of a new record its value in plain form, or raise a
    ``ValueError`` that names the field.

    A number becomes a ``float`` or an ``int`` as the field is one, whatever kind of
    number it was given as, a list or an array of two values a tuple, and a mapping of
    slab rules the dict of a preset that cannot be changed. Refused are a value of
    another kind than the field holds (text or a truth value for a number, a fraction
    for a count, a number for a pair, a dict for a record), a pair of another length,
    a number that is not finite, a name that is not known (of a surface, of a noise
    family, of a law of a look, of a rule of the looks), a number of pairs of a look
    other than 1, 2 or 3, and a number below 0 for the inset of a lumen, for the
    length by which the weight of a tail rises and for the growth of a noise scale.
    """
    owner = type(record).__name__
    for name, kind in _kinds(type(record)).items():
        value = _as_kind(getattr(record, name), kind, name, owner)
        object.__setattr__(record, name, value)


@functools.cache
def _kinds(record_type: type) -> dict[str, Any]:
    """The kind of thing that every field of a record holds, by the name of the field."""
    return get_type_hints(record_type)


def _as_kind(value: Any, kind: Any, name: str, owner: str) -> Any:
    """``value`` as the kind of thing that the field ``name`` of an ``owner`` holds."""
    if isinstance(kind, UnionType):
        if value is None:
            return None
        (kind,) = (choice for choice in get_args(kind) if choice is not NoneType)
        return _as_kind(value, kind, name, owner)
    if dataclasses.is_dataclass(kind):
        if not isinstance(value, kind):
            raise ValueError(
                f"Field {name!r} of a {owner} takes a {kind.__name__}; got {value!r}. "
                f"dataclasses.replace changes single numbers of a {kind.__name__}."
            )
        return value
    if get_origin(kind) is Mapping:
        return _as_slabs(value, name, owner)
    if get_origin(kind) is tuple:
        kinds = get_args(kind)
        in_order = isinstance(value, (tuple, list)) or (
            isinstance(value, np.ndarray) and value.ndim == 1
        )
        if not in_order or len(value) != len(kinds):
            raise ValueError(
                f"Field {name!r} of a {owner} takes {len(kinds)} values, {_words(kind)}; "
                f"got {value!r}."
            )
        entries = (_as_kind(entry, part, name, owner) for entry, part in zip(value, kinds))
        return _known(tuple(entries), kind, name, owner)
    if kind is bool:
        if not isinstance(value, (bool, np.bool_)):
            raise ValueError(
                f"Field {name!r} of a {owner} takes True or False; got {value!r}."
            )
        return bool(value)
    if kind is str:
        if not isinstance(value, str):
            raise ValueError(f"Field {name!r} of a {owner} takes text; got {value!r}.")
        return _known(value, kind, name, owner)
    return _as_number(value, kind, name, owner)


def _is_number(value: Any) -> bool:
    """Whether a value is a number, which a truth value is not."""
    return isinstance(value, Real) and not isinstance(value, (bool, np.bool_))


def _as_number(value: Any, kind: type, name: str, owner: str) -> float | int:
    """A value as the whole number or the number that a field holds."""
    is_number = _is_number(value)
    whole = is_number and (isinstance(value, Integral) or float(value).is_integer())
    if kind is int:
        if not whole:
            raise ValueError(
                f"Field {name!r} of a {owner} takes a whole number; got {value!r}."
            )
        if name == "speckle_pairs" and not 1 <= int(value) <= _MOST_PAIRS:
            raise ValueError(
                f"Field {name!r} of a {owner} takes 1, 2 or 3, the pairs of repeats whose "
                f"mean one look of the law 'weibull' is; got {value!r}."
            )
        return int(value)
    number = float(value) if is_number else math.nan
    if math.isnan(number) or (math.isinf(number) and name not in _MAY_BE_INFINITE):
        finite = "" if name in _MAY_BE_INFINITE else "finite "
        raise ValueError(
            f"Field {name!r} of a {owner} takes a {finite}number; got {value!r}."
        )
    if name in _NOT_BELOW_0 and number < 0:
        raise ValueError(
            f"Field {name!r} of a {owner} takes a number of 0 or more; got {value!r}."
        )
    return number


def _as_slabs(value: Any, name: str, owner: str) -> _Slabs:
    """The slab rules of a preset by the names of their slabs, closed to change."""
    if not isinstance(value, Mapping) or not value:
        raise ValueError(
            f"Field {name!r} of a {owner} takes a dict with the SlabRule of every slab "
            f"by its name, one slab or more; got {value!r}."
        )
    for slab, rule in value.items():
        if not isinstance(slab, str) or not re.fullmatch(r"\w+", slab, flags=re.ASCII):
            raise ValueError(
                "The name of a slab is a word of letters, digits and underscores, as "
                f"it is part of the names of files and labels; got {slab!r}."
            )
        if not isinstance(rule, SlabRule):
            raise ValueError(
                f"The slab {slab!r} of field {name!r} of a {owner} takes a SlabRule; "
                f"got {rule!r}."
            )
    return _Slabs(value)


def _known(value: Any, kind: Any, name: str, owner: str) -> Any:
    """The value, unless it holds a name that is not known: the bound of a slab or of a
    zone names a surface, and the family of a noise, the law of a look and the rule of
    the looks are each one word of a list."""
    if kind == tuple[str, float] and value[0] not in SURFACES:
        raise ValueError(
            f"Field {name!r} of a {owner} begins with the name of a surface; got "
            f"{value[0]!r}. surfaces.SURFACES has: {list(SURFACES)}."
        )
    if kind is str and name in _WORDS and value not in _WORDS[name]:
        raise ValueError(
            f"Field {name!r} of a {owner} takes one of {list(_WORDS[name])}; got {value!r}."
        )
    return value


def _words(kind: Any) -> str:
    """A pair of a record in words: what its two values are."""
    first, second = get_args(kind)
    if first is str:
        return "the name of a surface and an offset in um"
    if dataclasses.is_dataclass(first):
        return f"the {first.__name__} of the inner and of the outer zone"
    return "two whole numbers" if second is int else "two numbers"


# ----------------------------------------------------------------------------
# the functions of a preset
# ----------------------------------------------------------------------------
def overlap_b(pitch_um: float) -> float:
    """The constant B of the overlap law for a sampling step of ``pitch_um``.

    B is the light that static tissue scatters, relative to blood. Su 2016 (Table 2)
    measured 0.32, 0.47 and 0.63 at steps of 11.5, 17.4 and 23.0 um on an AngioVue:
    this is 0.32 up to 11.5 um, 0.027 more for every um beyond, and never above 0.63.
    """
    if not _is_number(pitch_um) or not pitch_um > 0:
        raise ValueError(f"A sampling step is a length in um above 0; got {pitch_um!r}.")
    least, from_um, per_um, most = _OVERLAP_B
    return float(min(most, least + per_um * max(0.0, pitch_um - from_um)))


def looks_gain(
    speckle_cv: float, looks: float, law: str = "lognormal", pairs: int = 1
) -> float:
    """Expected largest of ``looks`` independent looks at flowing blood.

    A look is one reading of the fluctuating signal of moving blood: a number of mean
    1 with the coefficient of variation ``speckle_cv``, by the ``law`` of the preset. A
    lumen that an A-scan sees with n looks reads, on average, this many times its
    noise-free signal. ``looks`` may be a fraction. One look gives 1 to four digits (the
    mean is taken over 200,001 points), a speckle of 0 gives 1 and no look gives 0.

    Under the law "lognormal" a look is a log-normal number, and ``pairs`` is not read.
    With a speckle of 0.45: 1.24, 1.29, 1.74 and 1.89 for 2, 2.3, 8 and 12 looks. Under
    the law "weibull" a look is the mean of ``pairs`` independent Weibull variates (1,
    2 or 3), each with the coefficient of variation ``speckle_cv`` x sqrt(``pairs``),
    so that their mean has ``speckle_cv``. With a speckle of 0.60 and one pair: 1.40,
    1.96 and 2.13 for 2.3, 8 and 12 looks. A speckle does not carry from one law to the
    other: the same number gives another largest look.

    ``ValueError`` is raised for a speckle or a number of looks that is no number of 0
    or more, for a law that ``LOOK_LAWS`` does not have, for pairs other than 1, 2 or
    3, and under the law "weibull" for a speckle so near 0, or so large, that no
    Weibull variate has it.
    """
    for value in (speckle_cv, looks):
        if not _is_number(value) or not value >= 0:
            raise ValueError(
                "The speckle of a look and a number of looks are numbers of 0 or more; "
                f"got a speckle of {speckle_cv!r} and {looks!r} looks."
            )
    pairs = _checked_pairs(law, pairs)
    if looks == 0:
        return 0.0
    if speckle_cv == 0:
        return 1.0
    if law == "lognormal":
        return _expected_largest(float(speckle_cv), float(looks))
    return _expected_largest_weibull(float(speckle_cv), float(looks), pairs)


def _checked_pairs(law: Any, pairs: Any) -> int:
    """The pairs of a look as a whole number, or a ``ValueError`` for a law of a look
    that is not known and for pairs other than 1, 2 or 3."""
    if not isinstance(law, str) or law not in LOOK_LAWS:
        raise ValueError(f"The law of a look is one of {list(LOOK_LAWS)}; got {law!r}.")
    whole = isinstance(pairs, Integral) and not isinstance(pairs, (bool, np.bool_))
    if not whole or not 1 <= pairs <= _MOST_PAIRS:
        raise ValueError(
            f"A look is the mean of 1, 2 or 3 pairs of repeats; got pairs = {pairs!r}."
        )
    return int(pairs)


@functools.lru_cache(maxsize=4096)
def _expected_largest(cv: float, looks: float) -> float:
    """Mean of the largest of ``looks`` log-normal numbers of mean 1 and coefficient of
    variation ``cv``: the largest of n numbers has the distribution function F^n, so
    its quantile at u is that of one number at u^(1 / n)."""
    if math.isinf(looks) or math.isinf(cv):
        return math.inf
    sd = math.sqrt(math.log(1.0 + cv * cv))
    u = (np.arange(_GAIN_POINTS) + 0.5) / _GAIN_POINTS
    with np.errstate(all="ignore"):
        largest = np.exp(sd * ndtri(u ** (1.0 / looks)) - 0.5 * sd * sd)
    return float(np.mean(largest))


@functools.lru_cache(maxsize=4096)
def _expected_largest_weibull(cv: float, looks: float, pairs: int) -> float:
    """Mean of the largest of ``looks`` numbers that are each the mean of ``pairs``
    Weibull variates, of mean 1 and coefficient of variation ``cv``: as for the
    log-normal law, the quantile of one number at u^(1 / n)."""
    if math.isinf(looks) or math.isinf(cv):
        return math.inf
    u = (np.arange(_GAIN_POINTS) + 0.5) / _GAIN_POINTS
    with np.errstate(all="ignore"):
        largest = _weibull_quantile(u ** (1.0 / looks), cv, pairs)
    return float(np.mean(largest))


def _weibull_shape(cv: float) -> float:
    """The shape k of the Weibull variate that has the coefficient of variation ``cv``:
    Gamma(1 + 2 / k) / Gamma(1 + 1 / k)^2 - 1 = cv^2."""

    def excess(log_shape: float) -> float:
        inverse = math.exp(-log_shape)
        ratio = math.lgamma(1.0 + 2.0 * inverse) - 2.0 * math.lgamma(1.0 + inverse)
        return math.expm1(ratio) - cv * cv

    least, most = (math.log(shape) for shape in _WEIBULL_SHAPES)
    if not excess(least) > 0.0 > excess(most):
        raise ValueError(
            f"No Weibull variate has the coefficient of variation {cv!r}: under the law "
            "'weibull' the speckle of one of the pairs of a look lies between 0.0002 "
            "and 100,000, or the speckle is 0."
        )
    return math.exp(brentq(excess, least, most, xtol=1e-14))


def _weibull_variate(share: np.ndarray, shape: float) -> np.ndarray:
    """The quantile of a Weibull variate of mean 1 and of the given shape at shares of
    0 to 1: (-ln(1 - u))^(1 / k) / Gamma(1 + 1 / k)."""
    return (-np.log1p(-share)) ** (1.0 / shape) / math.gamma(1.0 + 1.0 / shape)


@functools.lru_cache(maxsize=2)
def _weibull_law(cv: float, pairs: int) -> tuple[float, np.ndarray | None, np.ndarray | None]:
    """What the quantile function of one look of the law "weibull" is made of: the
    shape of each of its variates and, for the mean of two or three of them, a table
    of its distribution: the shares of all looks that lie below its values, and the
    values in rising order.

    The table needs no random number. Each variate is taken at the nodes u = (1 -
    cos(pi (i + 0.5) / M)) / 2 with the weights pi sin(pi (i + 0.5) / M) / (2 M), the
    mean of the variates at every pair or triple of nodes has the product of their
    weights, and below a value lies the weight of all smaller values and half of its
    own. A table of three variates has two million values. The laws of the two pairs
    of speckle and number of variates that were asked for last are kept, because the
    speckle of a scan is another number in every scan.
    """
    shape = _weibull_shape(cv * math.sqrt(pairs))
    if pairs == 1:
        return shape, None, None
    nodes = _WEIBULL_NODES[pairs]
    angle = np.pi * (np.arange(nodes) + 0.5) / nodes
    weight = np.pi * np.sin(angle) / (2.0 * nodes)
    with np.errstate(under="ignore"):
        of_one = _weibull_variate((1.0 - np.cos(angle)) / 2.0, shape)
        values, weights = of_one, weight
        for _ in range(pairs - 1):
            values = np.add.outer(values, of_one).ravel()
            weights = np.multiply.outer(weights, weight).ravel()
        values /= pairs
        order = np.argsort(values, kind="stable")
        values = values[order]
        weights = weights[order]
        del order
        below = np.cumsum(weights)
        total = float(below[-1])
        below -= 0.5 * weights
        below /= total
    for array in (below, values):
        array.flags.writeable = False
    return shape, below, values


def _weibull_quantile(share: np.ndarray, cv: float, pairs: int) -> np.ndarray:
    """The quantile function of one look of the law "weibull" at shares of 0 to 1: of
    a number of mean 1 and coefficient of variation ``cv`` that is the mean of
    ``pairs`` independent Weibull variates.

    For one variate it is the closed form; for two or three the inverse of the table
    of :func:`_weibull_law`, linear between its values, which ends at the mean of the
    variates at their last node. Pairs other than 1, 2 or 3 raise ``ValueError``.
    """
    shape, below, values = _weibull_law(cv, _checked_pairs("weibull", pairs))
    if below is None:
        return _weibull_variate(share, shape)
    return np.interp(share, below, values)


def plateau_gain(preset: Preset, speckle: float = 1.0) -> float:
    """The unit V of an acquisition: the expected largest of the looks that an A-scan
    sees of a wide vessel.

    A vessel with at least ``looks_max`` looks under the beam reads this many times the
    signal of free flow, on average, after the projection. Noise, black and white of a
    preset are given in this unit. ``speckle`` is the speckle setting of the
    acquisition, a factor on ``speckle_cv``: V follows it, so that the setting changes
    the grain of a picture and not the brightness of its wide vessels.

    Where the speckle of the depth cells is independent (``speckle_depth_um`` 0) it is
    ``looks_gain(speckle_cv x speckle, looks_max, look_law, speckle_pairs)``. Looks that
    are correlated from cell to cell give a projection fewer independent values, and
    their largest is lower. With ``speckle_depth_um`` above 0 the unit is therefore the
    mean, over 200,000 A-scans, of the largest speckle over the cells of a lumen of 60
    um from its top down: each cell is full of blood and holds 1 + 5 / 60 looks by the
    rule "plus_one" and 1 look by the rule "at_least_one", and the A-scan sees of them
    what ``looks_max`` leaves, cell after cell, until nothing is left. The speckle of
    the cells is that of the chain, on the normal numbers of the stream "plateau". The
    value is kept for the numbers that it was made of. A preset without a limit on the
    looks has no unit: the result is infinite. A correlation over more than 500 um,
    which no acquisition takes, raises ``ValueError``.
    """
    cv = preset.speckle_cv * speckle
    unit = looks_gain(cv, preset.looks_max, preset.look_law, preset.speckle_pairs)
    if preset.speckle_depth_um > 0 and cv > 0 and 0 < preset.looks_max < math.inf:
        if preset.speckle_depth_um > _MOST_SPECKLE_DEPTH_UM:
            raise ValueError(
                f"Field 'speckle_depth_um' of the preset {preset.name!r} is "
                f"{preset.speckle_depth_um!r}; the unit V of a picture takes 0 to "
                f"{_MOST_SPECKLE_DEPTH_UM:g} um."
            )
        unit = _plateau_of_reference_lumen(
            float(cv),
            preset.look_law,
            preset.speckle_pairs,
            preset.looks_rule,
            preset.looks_max,
            preset.speckle_depth_um,
        )
    return unit


@functools.lru_cache(maxsize=256)
def _plateau_of_reference_lumen(
    cv: float, law: str, pairs: int, rule: str, looks_max: float, depth_um: float
) -> float:
    """The mean over the A-scans of a reference column of the largest speckle over its
    cells, for a speckle that is correlated in depth.

    Cell j of the column, counted from the top of the lumen, holds p looks, of which an
    A-scan sees min(p, ``looks_max`` - j p); the column ends where nothing is left. The
    normal numbers of cell j are those of the chain for the seed 0, the stream
    "plateau", volume 0 and the cell j, without a correlation along the fast axis and
    with the correlation in depth, so that the cells about the column give their
    numbers as in a scan. One cell stands in memory at a time. More cells than a scene
    can hold raise ``ValueError``.
    """
    # The acquisition imports this module: its steps are taken when they are needed.
    from vivarium_eye_vessels.octa import acquire, scene

    in_a_cell = 1.0
    if rule == "plus_one":
        in_a_cell += raster.DZ_UM / _REFERENCE_LUMEN_UM
    if looks_max > scene.MOST_CELLS * in_a_cell:
        raise ValueError(
            f"With a speckle that is correlated in depth (speckle_depth_um = {depth_um:g}) "
            "the unit V of a picture is the plateau of a column of blood that holds "
            f"looks_max = {looks_max:g} looks, which is taller than the "
            f"{scene.MOST_CELLS} depth cells that a scene has at most."
        )
    shape = (1, _REFERENCE_COLUMNS)
    largest = np.zeros(shape)
    cell = 0
    while looks_max - cell * in_a_cell > 0.0:
        seen = np.full(shape, min(in_a_cell, looks_max - cell * in_a_cell))
        normals = acquire.speckle_normals(0, "plateau", 0, cell, shape, 0.0, depth_um)
        np.maximum(largest, acquire.largest_look(normals, seen, cv, law, pairs), out=largest)
        cell += 1
    return float(largest.mean())


def preset(name: str | None = None, /, **changes: Any) -> Preset:
    """The preset ``name`` of ``PRESETS`` with the given fields replaced.

    ``changes`` are fields of ``Preset`` with their new values; the preset of
    ``PRESETS`` stays as it is. A record inside a preset is replaced whole:
    ``display=dataclasses.replace(PRESETS[name].display, white=1.2)``, or
    ``slabs={**PRESETS[name].slabs, "deep": rule}``. The name may also be given as
    ``name=...``. The preset that comes back has the name of the one it was made
    from, by which the measures know its device: ``dataclasses.replace(made,
    name=...)`` gives it another.

    ``ValueError`` is raised, with a message that names the entry, for a name that
    ``PRESETS`` does not have, for a second name among the changes, for a field that
    ``Preset`` does not have, for a value of another kind than the field holds, for a
    form that is not one of its words and for a pair of another length. A form may be
    replaced as any field may: the numbers of the preset were set with the form that
    it had, and no number of it is fitted for another.
    """
    if "name" in changes:
        if name is not None:
            raise ValueError(
                f"A preset that is made of {name!r} keeps that name; got name = "
                f"{changes['name']!r} among the fields to replace. "
                "dataclasses.replace(made, name=...) gives a preset another name."
            )
        name = changes.pop("name")
    if not isinstance(name, str) or name not in PRESETS:
        raise ValueError(f"Unknown preset {name!r}. presets.PRESETS has: {list(PRESETS)}.")
    unknown = sorted(set(changes) - set(_kinds(Preset)))
    if unknown:
        raise ValueError(
            f"Unknown fields of a preset: {unknown}. presets.Preset has: "
            f"{list(_kinds(Preset))}."
        )
    return dataclasses.replace(PRESETS[name], **changes)


def digest(preset: Preset) -> str:
    """One text for the state of a preset: SHA-256 of all its fields, forms and numbers,
    written as JSON with sorted keys.

    Two presets have the same digest exactly when every field of the one is that of the
    other, in this process and in any other. What is made for the pictures of a preset,
    such as the calibration of a label, records it and knows by it whether a preset is
    still the one that it was made for. ``ValueError`` is raised for what is no
    ``Preset``.
    """
    if not isinstance(preset, Preset):
        raise ValueError(
            f"A digest is that of a Preset; got a value of the type {type(preset).__name__}."
        )
    fields = json.dumps(dataclasses.asdict(preset), sort_keys=True)
    return hashlib.sha256(fields.encode("utf-8")).hexdigest()


def rests_on_all_scans(name: str) -> tuple[str, ...]:
    """The places of the preset ``name`` whose numbers rest on statistics of all 39
    scans of ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880), by what
    ``EVIDENCE`` says of them, in the order of the preset.

    Nine of those scans are the test folder of the set. Until such a number has been
    measured again on the training folder, a result on that test folder is not one on
    unseen pictures for a method that was trained on pictures of the preset. A preset
    that carries such a number from ``angiovue_3mm`` has its place as well.
    ``ValueError`` is raised for a name that ``PRESETS`` does not have.
    """
    if not isinstance(name, str) or name not in EVIDENCE:
        raise ValueError(f"Unknown preset {name!r}. presets.PRESETS has: {list(PRESETS)}.")
    return tuple(place for place, entry in EVIDENCE[name].items() if _ALL_SCANS in entry)


# ----------------------------------------------------------------------------
# the six presets, number by number
# ----------------------------------------------------------------------------
_NAMES = (
    "angiovue_3mm",
    "angiovue_6mm_hd",
    "triton_3mm",
    "triton_6mm",
    "plex_3mm",
    "plex_6mm",
)
_NO_SLAB = object()
_VALUES: dict[str, dict[str, Any]] = {name: {} for name in _NAMES}
_SOURCES: dict[str, dict[str, str]] = {name: {} for name in _NAMES}


def _row(place: str, values: tuple[Any, ...], evidence: str | tuple[str, ...]) -> None:
    """Enter one number of the presets: its place in a preset, its value in each of the
    six in the order of ``_NAMES``, and where the values come from, in one text for
    all six or in one for each. ``_NO_SLAB`` stands where a preset has no such slab."""
    sources = (evidence,) * len(_NAMES) if isinstance(evidence, str) else evidence
    for name, value, source in zip(_NAMES, values, sources, strict=True):
        if place in _VALUES[name]:
            raise ValueError(f"{place!r} of the preset {name!r} is entered twice.")
        if value is not _NO_SLAB:
            _VALUES[name][place] = value
            _SOURCES[name][place] = source


def _all(value: Any) -> tuple[Any, ...]:
    """One value for the six presets."""
    return (value,) * len(_NAMES)


def _by_device(angiovue: Any, triton: Any, plex: Any) -> tuple[Any, ...]:
    """One value for both patterns of each device."""
    return (angiovue, angiovue, triton, triton, plex, plex)


def _built(values: dict[str, Any]) -> Preset:
    """The preset whose numbers stand at the places of ``values``."""

    def record(kind: type, prefix: str) -> Any:
        return kind(
            **{
                place.removeprefix(prefix): value
                for place, value in values.items()
                if place.startswith(prefix)
            }
        )

    slabs = dict.fromkeys(
        place.split(".")[1] for place in values if place.startswith("slabs.")
    )
    return Preset(
        **{place: value for place, value in values.items() if "." not in place},
        slabs={slab: record(SlabRule, f"slabs.{slab}.") for slab in slabs},
        noise=(record(Noise, "noise.0."), record(Noise, "noise.1.")),
        motion=record(Motion, "motion."),
        display=record(Display, "display."),
    )


# The real pictures, with what is needed to cite them. A number measured on ROSE-1 names
# the part of the set; the words for the whole set are those by which
# ``rests_on_all_scans`` finds such a number.
_ROSE = "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)"
_ALL_SCANS = "all 39 scans"
_ROSE_ALL = (
    f"{_ROSE}, {_ALL_SCANS}, of which 9 are its test folder: the number stands as a "
    "start value until it is measured again on the 30 scans of the training folder"
)
_ROSE_TRAINING = f"{_ROSE}, training folder, 30 scans"
_UT_FSOCTA = "UT-FSOCTA (doi:10.5281/zenodo.6476639, for non-commercial research)"
_EDMOND = "the Edmond controls (doi:10.17617/3.06MNJD, CC0 1.0)"
_OCTAGON = (
    "OCTAGON (Diaz et al. 2019, doi:10.1371/journal.pone.0212364; "
    "doi:10.5281/zenodo.24341401, CC BY-NC 4.0)"
)
_AROMA = "AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"
_AROMA_3MM = f"{_AROMA}, 109 scans of 3 mm graded Good"
_AROMA_6MM = f"{_AROMA}, 95 scans of 6 mm graded Good"
# A raw volume, on which the law of one look can be read as no exported picture shows
# it. Its record states no licence: forms are named after it, and no number of it is a
# number of a preset.
_RAW_VOLUME = (
    "a raw OCT volume of one research system (Jie et al., figshare 2026, "
    "doi:10.6084/m9.figshare.30334420.v1; preprint bioRxiv 2026, "
    "doi:10.64898/2026.09.30.755749)"
)
# The pictures of each preset on which numbers were fitted before this chain existed:
# the superficial pictures, and the pictures of both slabs.
_SUPERFICIAL = (
    _ROSE_ALL,
    f"{_EDMOND}, 80 pictures",
    f"{_OCTAGON}, 36 eyes",
    f"{_OCTAGON}, 36 eyes",
    _AROMA,
    _AROMA,
)
_BOTH_SLABS = (
    f"{_ROSE_ALL}; and {_UT_FSOCTA}",
    f"{_EDMOND}, 80 superficial and 79 deep pictures",
    f"{_OCTAGON}, 36 eyes",
    f"{_OCTAGON}, 36 eyes",
    _AROMA,
    _AROMA,
)
_EARLIER = "Fitted in an earlier form of the chain and carried over."
_PATTERNS = "Li 2018, Table 1; Munk 2017; Lim 2018; Kraker 2020; Kamalipour 2021"
# Renderings of the chain at the start values, which are set against the medians of the
# real pictures.
_TWO_EYES = (
    "the whole chain at these start values on two test eyes with their own layer "
    "surfaces, saturated flow, three noise seeds"
)
_ONE_EYE = (
    "the whole chain at these start values on one test eye of 6 mm with its own layer "
    "surfaces, saturated flow, three noise seeds"
)
_FOUR_PAIRS = (
    "the whole chain on one test eye with its own layer surfaces, saturated flow, two "
    "to three noise seeds, at four pairs of speckle and overlap constant"
)
_RIDGES = (
    "capillary ridges over V, their beading (CV along a ridge) and the grain of wide "
    "vessels (CV)"
)
_SU_LINE = (
    "the line through Su 2016, Table 2 (0.32, 0.47 and 0.63 at steps of 11.5, 17.4 and "
    "23.0 um)"
)


def _fitted(statistic: str) -> tuple[str, ...]:
    """The entries of a number that was fitted on the superficial pictures of each
    preset, before this chain existed."""
    return tuple(
        f"F: start value. Data: {data}. Statistic: {statistic}. {_EARLIER}"
        for data in _SUPERFICIAL
    )


# --- the scan pattern --------------------------------------------------------
_DEVICE = "A: the name of the device, {device}, in the description of a data set."
_row("name", _NAMES, "A: the name of the preset in this package: device and field.")
_row(
    "device",
    _by_device("optovue_rtvue_xr", "topcon_triton", "zeiss_plex_elite"),
    (
        _DEVICE.format(device="an Optovue RTVue XR Avanti with AngioVue"),
        _DEVICE.format(device="an Optovue RTVue XR Avanti with AngioVue")
        + f" The real pictures of this pattern, {_EDMOND}, do not name their device: by "
        "their form they are taken for exports of AngioVue HD 6 mm.",
        *(_DEVICE.format(device="a Topcon DRI OCT Triton"),) * 2,
        *(_DEVICE.format(device="a Zeiss PLEX Elite 9000"),) * 2,
    ),
)
_row(
    "field_mm",
    (3.0, 6.0, 3.0, 6.0, 3.0, 6.0),
    f"P: the side of the square field of the scan pattern ({_PATTERNS}).",
)
_row(
    "a_scans",
    (304, 400, 320, 320, 300, 500),
    f"P: the A-scans of a B-scan of the scan pattern ({_PATTERNS}); the real pictures "
    "of the pattern have this grid.",
)
_row(
    "b_scans",
    (304, 400, 320, 320, 300, 500),
    "P: the B-scans of a volume: the pattern is square, as a_scans has it.",
)
_row(
    "export_pixels",
    (304, 400, 320, 320, 300, 500),
    "D: the real pictures of the pattern have the grid of the acquisition. A device "
    "that exports another grid is preset(name, export_pixels=...).",
)
_row(
    "volumes",
    (2, 2, 1, 1, 1, 1),
    _by_device(
        f"P: two volumes with crossed fast axes are merged ({_PATTERNS}).",
        f"P: one volume ({_PATTERNS}).",
        f"P: one volume ({_PATTERNS}).",
    ),
)
_row(
    "repeats",
    (2, 2, 4, 4, 4, 2),
    (
        *(f"P: the repeats of a B-scan ({_PATTERNS}). Recorded and not read.",) * 5,
        "A: the repeats of PLEX Elite at 6 mm were not found in the publications. "
        "Recorded and not read.",
    ),
)
_row(
    "interscan_ms",
    (5.0, 5.0, 3.7, 3.7, 3.5, 3.5),
    (
        "P: about 5 ms between two repeats of a B-scan on AngioVue (Su 2016).",
        "P: about 5 ms between two repeats of a B-scan on AngioVue (Su 2016): taken "
        "for this pattern as for angiovue_3mm, not derived from its 400 A-scans in a "
        "B-scan.",
        *("D: from the A-scan rate of 100 kHz and the 320 A-scans of a B-scan.",) * 2,
        "D: from the A-scan rate of the device and the 300 A-scans of a B-scan.",
        "D: the value of plex_3mm, where it follows from the A-scan rate and 300 "
        "A-scans in a B-scan; not derived from the 500 of this pattern.",
    ),
)
# --- lumen and flow ----------------------------------------------------------
_row(
    "scatter_inset_um",
    _all(0.0),
    "A: 0 draws the lumen as the network gives it. Whether the lumen scatters or the "
    "column of red cells, 0.9 um less in radius, is not decided by the pictures; the "
    "lumen is the simpler reading.",
)
_row(
    "flow_alpha_per_ms",
    _all(2.0),
    "P: Hwang 2023: the decay rate of the signal of the superficial and intermediate "
    "capillaries, about 2 per ms.",
)
_row(
    "flow_v_ref",
    _all(1.3),
    "A: the speed of red cells in mm/s at which a capillary is taken to have the decay "
    "rate flow_alpha_per_ms: an adaptive-optics speed of red cells from another study "
    "than the decay rate. No published link from decay rate to speed was found.",
)
_row(
    "flow_coupling",
    _by_device(0.0, 0.0, 1.0),
    _by_device(
        "A: 0 for the ratio algorithm of Optovue: the flow signal does not follow the "
        "reflectance.",
        "A: 0 for the ratio algorithm of Topcon: the flow signal does not follow the "
        "reflectance.",
        "A: 1 for the difference algorithm of Zeiss: the flow signal follows the local "
        "reflectance.",
    ),
)
# --- beam and overlap law ----------------------------------------------------
_BEAM_CARRIED = (
    "A: carried from AngioVue (Su 2016: 8.6 um on a bench); the beam of this device is "
    "not published."
)
_row(
    "beam_fwhm_um",
    _all(8.6),
    _by_device(
        "P: Su 2016: the beam of an AngioVue on a bench, full width at half maximum.",
        _BEAM_CARRIED,
        _BEAM_CARRIED,
    ),
)
_row(
    "scan_duty",
    _all(0.85),
    "A: the beam travels 0.85 of a pitch during one A-scan; no measurement settles it.",
)
_row(
    "overlap_b",
    (0.32, 0.4145, 0.50, 0.51575, 0.55, 0.3335),
    (
        "P: Su 2016, Table 2, at the sampling step of 11.5 um of an AngioVue.",
        f"D: overlap_b(pitch) at the pitch of 15.0 um: {_SU_LINE}.",
        f"E: start value. Experiment: {_FOUR_PAIRS}. Statistic: capillary ridges over V "
        "and the grain of wide vessels (CV): 0.525 and 0.079 with 0.50 and a speckle of "
        "0.30, 0.589 and 0.087 with the 0.32 of Su 2016 and the same speckle; real "
        f"0.513 and 0.062, {_OCTAGON}, 36 eyes at 3 mm.",
        f"D: overlap_b(pitch) at the pitch of 18.75 um: {_SU_LINE}.",
        f"E: start value. Experiment: {_TWO_EYES}, with a speckle of 0.30. Statistic: "
        f"capillary ridges over V: 0.565 and 0.572 against 0.514 in {_AROMA_3MM}. With "
        "the 0.32 of Su 2016 capillaries are brighter still, as on triton_3mm.",
        f"D: overlap_b(pitch) at the pitch of 12.0 um: {_SU_LINE}.",
    ),
)
# --- speckle and looks -------------------------------------------------------
_row(
    "speckle_cv",
    _by_device(0.45, 0.30, 0.30),
    (
        "E: start value. Experiment: the core of the chain on three test networks "
        f"without static noise, 16 seeds; and {_TWO_EYES}. Statistic: {_RIDGES}: 0.543 "
        "to 0.548, 0.154 to 0.161 and 0.113 to 0.117 on the networks, 0.549 and 0.611, "
        "0.156 and 0.152, 0.112 and 0.115 on the eyes, against 0.563, 0.176 and 0.099 "
        f"in {_ROSE_TRAINING}. The value was first chosen against the same statistics "
        f"of {_ROSE_ALL}.",
        f"E: start value, carried from angiovue_3mm. Experiment: {_ONE_EYE}. "
        f"Statistic: {_RIDGES}: 0.503, 0.158 and 0.101 against 0.492, 0.164 and 0.086 "
        f"in {_EDMOND}, 80 pictures.",
        f"E: start value. Experiment: {_FOUR_PAIRS}. Statistic: {_RIDGES}: 0.525, 0.141 "
        "and 0.079 at 0.30 with an overlap constant of 0.50; 0.578, 0.164 and 0.118 at "
        f"0.45 with 0.32; real 0.513, 0.159 and 0.062, {_OCTAGON}, 36 eyes at 3 mm. No "
        "pair that was run has the real beading and the real grain together.",
        f"E: start value, carried from triton_3mm. Experiment: {_ONE_EYE}. Statistic: "
        f"{_RIDGES}: 0.556, 0.137 and 0.079 against 0.512, 0.151 and 0.053 in "
        f"{_OCTAGON}, 36 eyes at 6 mm.",
        f"E: start value. Experiment: {_TWO_EYES}. Statistic: {_RIDGES}: 0.565 and "
        "0.572, 0.152 and 0.147, 0.107 and 0.102 against 0.514, 0.171 and 0.076 in "
        f"{_AROMA_3MM}.",
        f"E: start value, carried from plex_3mm. Experiment: {_ONE_EYE}. Statistic: "
        f"{_RIDGES}: 0.693, 0.164 and 0.142 against 0.718, 0.173 and 0.107 in "
        f"{_AROMA_6MM}.",
    ),
)
_EIGHT_LOOKS = (
    "E: start value. Experiment: straight vessels of 30 to 100 um in a flat retina, "
    "8 seeds. Statistic: the brightness along the axis of a vessel over the plateau "
    "gain: 0.95 at 30 um and 1.00 from 40 um on with the first 8 looks seen, rising "
    "from 0.94 to 1.21 without a limit; and the brightness over these vessels in a "
    "slab that begins 50 um under the inner surface: 0, against 0.84 to 1.08 without a "
    "limit."
)
_row(
    "looks_max",
    (8.0, 12.0, 8.0, 8.0, 8.0, 8.0),
    (
        _EIGHT_LOOKS,
        "E: start value. Experiment: the whole chain on one test eye of 6 mm with its "
        "own layer surfaces, saturated flow, three noise seeds, with 8 and with 12 "
        "looks. Statistic: capillary ridges over V and the grain of wide vessels (CV): "
        "0.54 and 0.112 with 8 looks, 0.50 and 0.100 with 12; real 0.492 and 0.086, "
        f"{_EDMOND}, 80 pictures. Why one device should see 8 looks in one pattern and "
        "12 in another is not explained.",
        *(f"{_EIGHT_LOOKS} Carried from angiovue_3mm.",) * 4,
    ),
)
_row(
    "speckle_corr",
    (0.15, 0.15, 0.15, 0.15, 0.5, 0.1),
    _fitted(
        "the autocorrelation at 1 px of the grain along rows on the wide vessels of the "
        "superficial picture"
    ),
)
_row(
    "speckle_depth_um",
    _all(0.0),
    "E: start value: 0 leaves the speckle of the depth cells independent. Experiment: "
    "an earlier form of the chain on three test networks at 3 mm with a speckle that "
    "is correlated over 18 um of depth. Statistic: capillary ridges over V and their "
    "beading came nearer to the real pictures of AngioVue (0.557 to 0.561; 0.177 to "
    "0.182) and the grain of wide vessels moved away from them (0.134 to 0.146). "
    "Independent cells are the simpler choice.",
)
# --- the forms of the look ---------------------------------------------------
_row(
    "look_law",
    _all("lognormal"),
    "A: lognormal, the law with which every number of this preset was set. It is not the "
    f"law that {_RAW_VOLUME} shows: there one look has the law of a Weibull variate, or "
    "of the mean of a few. A preset moves to that law only together with its speckle, "
    "the looks that it sees and its overlap constant, which are to be fitted together.",
)
_ONE_PAIR = (
    "D: 1: the one pair that the two repeats of a B-scan give. Not read under the law "
    "lognormal."
)
_SIX_PAIRS = (
    "A: 3: all six pairs of the four repeats of a B-scan, taken as three independent "
    "ones; which of its pairs the device uses is not known. Not read under the law "
    "lognormal."
)
_row(
    "speckle_pairs",
    (1, 1, 3, 3, 3, 1),
    (_ONE_PAIR, _ONE_PAIR, _SIX_PAIRS, _SIX_PAIRS, _SIX_PAIRS, _ONE_PAIR),
)
_row(
    "looks_rule",
    _all("plus_one"),
    "A: plus_one: a lumen has one look and one more for every 5 um of its height, the "
    "rule with which every number of this preset was set. Which of the two rules is "
    "right is open.",
)
# --- tails, removal, blur ----------------------------------------------------
_TAIL = (
    f"Data: {_EDMOND}, 80 pairs of a superficial and a deep picture that were exported "
    "without removal of projections. Statistic: the brightness of the copy of a wide "
    "superficial vessel in the deep picture over that of the vessel itself: median "
    f"0.61, quartiles 0.52 to 0.66. {_EARLIER}"
)
_row(
    "tail_weight",
    _all(0.61),
    (
        f"F: start value, carried from angiovue_6mm_hd. {_TAIL}",
        f"F: start value. {_TAIL} In this chain the deep picture of a test eye of 6 mm "
        "reads 0.63 V on wide superficial vessels, as the real pictures do.",
        *(f"F: start value, carried from angiovue_6mm_hd. {_TAIL}",) * 4,
    ),
)
_row(
    "tail_by_calibre_um",
    _all(0.0),
    "A: 0: off. The tail of every vessel has one weight, tail_weight, whatever the "
    "calibre of the vessel; that weight and the residue of the removal were set so.",
)
_RESIDUE = "the grey level on wide superficial vessels in the deep picture"
_row(
    "removal_residue",
    _by_device(0.55, 0.48, 0.26),
    (
        f"F: start value. Data: {_ROSE_ALL}. Statistic: {_RESIDUE}. {_EARLIER}",
        f"F: start value, carried from angiovue_3mm. Data: {_ROSE_ALL}. Statistic: "
        f"{_RESIDUE}. {_EARLIER} Not read while the deep slab of this preset has its "
        "removal off.",
        *(
            f"F: start value. Data: {_OCTAGON}, 36 eyes. Statistic: {_RESIDUE}. "
            f"{_EARLIER}",
        )
        * 2,
        f"F: start value. Data: {_AROMA}. Statistic: {_RESIDUE}. {_EARLIER}",
        f"F: start value, carried from plex_3mm and too small here. Data: {_AROMA}. "
        f"Statistic: {_RESIDUE}: grey 30 on a test eye of 6 mm against 55 in the 95 "
        "scans of 6 mm graded Good.",
    ),
)
_row(
    "smooth_px",
    (0.5, 0.5, 0.55, 0.55, 0.58, 0.42),
    _fitted(
        "the width at half height of capillary ridges and the edge of wide vessels in "
        "the superficial picture"
    ),
)
# --- slabs -------------------------------------------------------------------
_ILM = ("ILM", 0.0)
_ANGIOVUE_CUT, _ANGIOVUE_END = ("IPL_INL", -9.0), ("OPL_ONL", 9.0)
_ZEISS_CUT, _ZEISS_END = ("ZEISS_IPL", 0.0), ("ZEISS_OPL", 0.0)
_BY_LAVIA = (
    "P: Lavia 2019: the default of the AngioVue software. The superficial slab ends, "
    "and the deep one begins, 9 um above the border of inner plexiform and inner "
    "nuclear layer; the deep slab ends 9 um below the border of outer plexiform and "
    "outer nuclear layer."
)
_NOT_BY_TOPCON = (
    "A: the cut of AngioVue, not the published one of Topcon (2.6 um below the inner "
    "limiting membrane; 15.6 and 70.2 um below the border of inner plexiform and inner "
    "nuclear layer). With the published offsets the deep picture of a test network has "
    "a density of 0.20 and a skeleton of 12.4 mm/mm2 where the real ones have 0.40 and "
    f"20.7 ({_OCTAGON}, 36 eyes at 3 mm); with the cut of AngioVue three test networks "
    "have 0.39 to 0.45 and 20.7 to 22.9. A decision against a published number, and "
    "open."
)
_BY_ZEISS = (
    "P: the rule of the Zeiss software, as the record of AROMA gives it: the deep slab "
    "ends 110 um above the surface fitted to the pigment epithelium (ZEISS_OPL), and "
    "the superficial slab ends, and the deep one begins, at 0.7 of that depth "
    "(ZEISS_IPL)."
)
_CUT = _by_device(_BY_LAVIA, _NOT_BY_TOPCON, _BY_ZEISS)
_FROM_THE_TOP = "A: not read: no vessel lies above a slab that begins at the inner surface."
_row("slabs.superficial.top", _all(_ILM), _CUT)
_row(
    "slabs.superficial.bottom",
    _by_device(_ANGIOVUE_CUT, _ANGIOVUE_CUT, _ZEISS_CUT),
    _CUT,
)
_row("slabs.superficial.removal", _all(False), _FROM_THE_TOP)
_row(
    "slabs.superficial.gain",
    _all(1.0),
    "A: 1 by definition: V is the plateau of wide vessels of the superficial picture.",
)
_row("slabs.deep.top", _by_device(_ANGIOVUE_CUT, _ANGIOVUE_CUT, _ZEISS_CUT), _CUT)
_row("slabs.deep.bottom", _by_device(_ANGIOVUE_END, _ANGIOVUE_END, _ZEISS_END), _CUT)
_REMOVED = "A: on: the real deep pictures of this pattern have their projections removed."
_REMOVED_BY_RECORD = (
    "P: on: the record of AROMA gives its deep picture with the projections removed."
)
_row(
    "slabs.deep.removal",
    (True, False, True, True, True, True),
    (
        _REMOVED,
        "A: off: the only real pictures of this pattern and slab, the deep pictures of "
        f"{_EDMOND}, were exported without removal of projections. preset() with the "
        "rule replaced gives the other.",
        _REMOVED,
        _REMOVED,
        _REMOVED_BY_RECORD,
        _REMOVED_BY_RECORD,
    ),
)
_GAIN_DATA = (
    f"Data: {_ROSE_ALL}. Statistic: the grey level of the same structures in two "
    "pictures of one scan. "
)
_GAIN_FIT = (
    " To be fitted on the brightness of the capillary ridges of the slab over that of "
    "the superficial slab of the same scan."
)
_DEEP_GAIN = (
    f"{_GAIN_DATA}Where the deep slab is the brighter, the deep picture is 1.20 to 1.28 "
    "times the picture of both complexes; the two gains give 1.25 / 1.05 = 1.19."
    f"{_GAIN_FIT}"
)
_COMBINED_GAIN = (
    f"{_GAIN_DATA}Where the superficial slab is the brighter, the picture of both "
    "complexes is 1.02 to 1.08 times the superficial picture, more at higher grey "
    f"levels, which one gain cannot be.{_GAIN_FIT}"
)
_row(
    "slabs.deep.gain",
    _by_device(1.25, 1.25, 1.0),
    (
        f"E: start value. {_DEEP_GAIN}",
        f"E: start value, carried from angiovue_3mm. {_DEEP_GAIN}",
        *(
            "E: start value, as that of AngioVue. Experiment: an earlier form of the "
            "chain with this gain on three test networks at 3 mm. Statistic: the "
            "capillary ridges of the deep picture over V: 0.632, 0.667 and 0.651 "
            f"against 0.624 in {_OCTAGON}, 36 eyes at 3 mm.",
        )
        * 2,
        *(
            "E: start value. Experiment: an earlier form of the chain with a gain of 1 "
            "on three test networks at 3 mm. Statistic: the capillary ridges of the "
            "deep picture over V: 0.395, 0.414 and 0.413 against 0.382 in "
            f"{_AROMA_3MM}.",
        )
        * 2,
    ),
)
_row("slabs.all.top", _all(_ILM), _CUT)
_row("slabs.all.bottom", _by_device(_ANGIOVUE_END, _ANGIOVUE_END, _ZEISS_END), _CUT)
_row("slabs.all.removal", _all(False), _FROM_THE_TOP)
_row(
    "slabs.all.gain",
    _by_device(1.05, 1.05, 1.0),
    (
        f"E: start value. {_COMBINED_GAIN}",
        f"E: start value, carried from angiovue_3mm. {_COMBINED_GAIN}",
        *(
            "E: start value, carried from angiovue_3mm: no real picture of this slab "
            f"of a Triton was measured. {_COMBINED_GAIN}",
        )
        * 2,
        *(
            "A: start value: 1, as the gains of its two slabs. No real picture of this "
            "slab was measured; AROMA exports the whole retina instead.",
        )
        * 2,
    ),
)
_WHOLE_RETINA = (
    "P: the slab of the whole retina as AROMA exports it, from the inner surface to "
    "the surface fitted to the pigment epithelium. Not rendered yet."
)
_ZEISS_ONLY = (_NO_SLAB,) * 4
_row("slabs.retina.top", (*_ZEISS_ONLY, _ILM, _ILM), _WHOLE_RETINA)
_row("slabs.retina.bottom", (*_ZEISS_ONLY, ("RPE", 0.0), ("RPE", 0.0)), _WHOLE_RETINA)
_row("slabs.retina.removal", (*_ZEISS_ONLY, False, False), _FROM_THE_TOP)
_row(
    "slabs.retina.gain",
    (*_ZEISS_ONLY, 1.0, 1.0),
    "A: 1, as the gains of the other slabs of this device; not fitted and not rendered.",
)
# --- static noise of the inner and of the outer zone -------------------------
_ZONE_BOUND = (
    "D: the bound of the {slab} slab of this preset: static noise is drawn once for the "
    "depth zone of the superficial slab and once for that of the deep slab, and every "
    "slab takes of each zone the share that it holds."
)
_ZONE_STATISTIC = (
    "the avascular zone of the {slab} picture: its mean, SD and skewness, its share of "
    "black pixels and the fall of that share towards the edge of the zone, and its "
    "autocorrelation at 1 px along rows and along columns"
)
_ZONE_NOTE = (
    "Fitted for each slab of an earlier form of the chain, behind another display, and "
    "carried over to the zone of that slab."
)
_WITH_BACKGROUND = " Of the fit with a local background, which this chain has as well."


def _zone(slab: str) -> tuple[str, ...]:
    """The entries of a number of the noise of one zone, for the six presets."""
    statistic = _ZONE_STATISTIC.format(slab=slab)
    return tuple(
        f"F: start value. Data: {data}. Statistic: {statistic}. {_ZONE_NOTE}"
        + (_WITH_BACKGROUND if name == "plex_3mm" else "")
        for name, data in zip(_NAMES, _BOTH_SLABS)
    )


def _zone_growth(nominal_um: int, grows: tuple[bool, ...]) -> tuple[str, ...]:
    """The entries of the growth of K with the thickness of a zone, for the six presets:
    it follows from the fit of the other numbers of the zone."""
    growing = (
        "From the fit of the other numbers of this zone on these pictures: its cells "
        "where the slab has its full thickness, less its cells in the pit (cells_min), "
        f"over the nominal thickness of the zone outside the pit, {nominal_um} um."
    )
    level = (
        "The fit of the other numbers of this zone on these pictures has as many cells "
        "in the pit as where the slab has its full thickness."
    )
    return tuple(
        f"D: start value{'' if grown else ': 0'}. Data: {data}. {growing if grown else level}"
        for grown, data in zip(grows, _BOTH_SLABS, strict=True)
    )


_row("noise.0.top", _all(_ILM), _ZONE_BOUND.format(slab="superficial"))
_row(
    "noise.0.bottom",
    _by_device(_ANGIOVUE_CUT, _ANGIOVUE_CUT, _ZEISS_CUT),
    _ZONE_BOUND.format(slab="superficial"),
)
_row("noise.0.family", _by_device("laplace", "laplace", "normal"), _zone("superficial"))
_row("noise.0.scale", (0.0381, 0.0422, 0.062, 0.0602, 0.0549, 0.124), _zone("superficial"))
_row("noise.0.offset", (0.0, 0.0, 0.0, 0.0, 0.1333, 0.2878), _zone("superficial"))
_row("noise.0.cells_min", (1.91, 1.19, 0.68, 1.14, 1.0, 1.0), _zone("superficial"))
_row(
    "noise.0.cells_per_um",
    (0.046, 0.053, 0.058, 0.054, 0.0, 0.0),
    _zone_growth(102, (True, True, True, True, False, False)),
)
_row("noise.0.corr_fast_px", (0.6, 0.75, 0.55, 0.55, 0.85, 0.4), _zone("superficial"))
_row("noise.0.corr_slow_px", (0.6, 0.75, 0.55, 0.55, 0.6, 0.3), _zone("superficial"))
_ONE_SCALE = (
    "A: 0: off. The scale of the noise of this zone is one number at every thickness of "
    "the zone. A scale that grows with the tissue is an option of the record, and no law "
    "of the instrument."
)
_row("noise.0.scale_per_um", _all(0.0), _ONE_SCALE)
_row(
    "noise.1.top",
    _by_device(_ANGIOVUE_CUT, _ANGIOVUE_CUT, _ZEISS_CUT),
    _ZONE_BOUND.format(slab="deep"),
)
_row(
    "noise.1.bottom",
    _by_device(_ANGIOVUE_END, _ANGIOVUE_END, _ZEISS_END),
    _ZONE_BOUND.format(slab="deep"),
)
_row("noise.1.family", _by_device("laplace", "laplace", "normal"), _zone("deep"))
_row("noise.1.scale", (0.0586, 0.0571, 0.0366, 0.0376, 0.0413, 0.0902), _zone("deep"))
_row("noise.1.offset", (0.0, 0.0, 0.0, 0.0, 0.0776, 0.2016), _zone("deep"))
_row("noise.1.cells_min", (5.94, 4.32, 14.0, 14.0, 1.0, 1.0), _zone("deep"))
_row(
    "noise.1.cells_per_um",
    (0.036, 0.038, 0.0, 0.0, 0.0, 0.0),
    _zone_growth(88, (True, True, False, False, False, False)),
)
_row("noise.1.corr_fast_px", (0.55, 0.7, 0.55, 0.55, 0.7, 0.4), _zone("deep"))
_row("noise.1.corr_slow_px", (0.55, 0.7, 0.55, 0.55, 0.5, 0.3), _zone("deep"))
_row("noise.1.scale_per_um", _all(0.0), _ONE_SCALE)
# --- residual motion ---------------------------------------------------------
_DETECTOR = "counted with the line detector of the measures"
_LINES = "the line events per picture along rows"
# The line events per picture in the real pictures of each preset, along rows and along
# columns, and how many of them are bright lines, dark lines and breaks.
_REAL_LINES = (
    f"{_ROSE_TRAINING}: 0.30 along rows (bright 0.10, dark 0.00, breaks 0.20) and 0.30 "
    "along columns (0.07, 0.00, 0.23)",
    f"{_EDMOND}, 80 pictures: 0.34 along rows (bright 0.17, dark 0.05, breaks 0.12) "
    "and 0.51 along columns (0.30, 0.00, 0.21)",
    f"{_OCTAGON}, 36 eyes at 3 mm: 0.97 along rows (bright 0.78, dark 0.17, breaks "
    "0.17) and 0.06 along columns",
    f"{_OCTAGON}, 36 eyes at 6 mm: 1.31 along rows (bright 1.19, dark 0.42, breaks "
    "0.06) and 0.03 along columns",
    f"{_AROMA_3MM}: 0.58 along rows (bright 0.00, dark 0.00, breaks 0.58) and 0.06 "
    "along columns",
    f"{_AROMA_6MM}: 0.54 along rows (bright 0.00, dark 0.00, breaks 0.54) and none "
    "along columns",
)
_TOO_MANY = (
    "Known to give too many bright lines: an earlier form of the chain with the start "
    "values of triton_3mm had 1.40 of them per picture where the real pictures have "
    "0.78, 0.66 from events and 0.74 from the small raises of single rows, which the "
    "detector counts as lines as well. The raises are to be fitted before the events."
)
_row(
    "motion.event_rate",
    (0.35, 0.45, 1.0, 1.4, 0.95, 0.9),
    (
        "E: start value. Experiment: nominal acquisitions of one test network at this "
        f"rate, {_DETECTOR}. Statistic: bright lines per picture along rows and along "
        f"columns: 0.085 and 0.095 against 0.10 and 0.07 in {_ROSE_TRAINING}.",
        "E: start value of an earlier form of the chain, not run in this one. Data: "
        f"{_REAL_LINES[1]}. Statistic: {_LINES}.",
        "E: start value of an earlier form of the chain. Data: "
        f"{_REAL_LINES[2]}. Statistic: {_LINES}. {_TOO_MANY}",
        "E: start value of an earlier form of the chain, not run in this one. Data: "
        f"{_REAL_LINES[3]}. Statistic: {_LINES}. {_TOO_MANY}",
        "E: start value. Experiment: nominal acquisitions of one test network in an "
        f"earlier form of the chain at a rate of 0.6, {_DETECTOR}. Statistic: breaks "
        f"per picture along rows: 0.365 found against 0.58 in {_AROMA_3MM}; the rate "
        "is 0.6 times real over found.",
        "E: start value. Experiment: nominal acquisitions of one test network of 3 mm "
        f"in an earlier form of the chain at a rate of 0.6, {_DETECTOR}. Statistic: "
        f"breaks per picture along rows: 0.365 found against 0.54 in {_AROMA_6MM}; the "
        "rate is 0.6 times real over found.",
    ),
)
_ONE_VOLUME = "A: no strips: with one volume a strip would be an event without a line."
_row(
    "motion.strip_rate",
    ((0.18, 0.22), (0.11, 0.20), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0)),
    (
        "E: start value. Experiment: nominal acquisitions of one test network with "
        f"strips at rates of 0.4 along rows and 0.3 along columns, {_DETECTOR}. "
        "Statistic: breaks per picture: 0.44 and 0.315 found against 0.20 and 0.23 in "
        f"{_ROSE_TRAINING}; the rates are those that were run times real over found.",
        f"E: start value, not run. Data: {_EDMOND}, 80 pictures. Statistic: breaks per "
        "picture, 0.12 along rows and 0.21 along columns, times the rates over the "
        "breaks found on angiovue_3mm.",
        *(_ONE_VOLUME,) * 4,
    ),
)
_RUN_BEFORE = " Run at this value in an earlier form of the chain."
_SHARES = tuple(
    f"E: start value. Data: {real}. Statistic: {_LINES}, by their kind.{note}"
    for real, note in zip(_REAL_LINES, (_RUN_BEFORE, "", _RUN_BEFORE, "", _RUN_BEFORE, ""))
)
_row("motion.bright_share", (0.3, 0.5, 0.7, 0.8, 0.0, 0.0), _SHARES)
_row("motion.dark_share", (0.0, 0.05, 0.15, 0.25, 0.0, 0.0), _SHARES)
_NOT_READ = "A: not read while {share} is 0; holds the values of angiovue_3mm."
_BRIGHT_ROWS = (
    f"F: Data: {_OCTAGON}, 36 eyes. Statistic: the bright rows of a picture and the "
    f"rows that step up by more than a number of grey levels. {_EARLIER}"
)
_row(
    "motion.bright_strength",
    ((0.3, 0.9), (0.3, 0.9), (0.15, 1.0), (0.15, 0.85), (0.3, 0.9), (0.3, 0.9)),
    _by_device(
        "A: the share of the way to free flow by which a bright line raises a row.",
        _BRIGHT_ROWS,
        _NOT_READ.format(share="bright_share"),
    ),
)
_row(
    "motion.dark_gain",
    _all((0.6, 0.9)),
    (
        "A: the gain of a dark line. Not read while dark_share is 0.",
        *("A: the gain of a dark line.",) * 3,
        *(_NOT_READ.format(share="dark_share"),) * 2,
    ),
)
_row(
    "motion.offset_um",
    _by_device(30.0, 12.0, 30.0),
    "A: the largest offset of the eye in an event, along each axis. The line detector "
    "finds a break from 2 pixels on.",
)
_row("motion.hold_lines", _all((2, 11)), "A: the B-scans for which an offset is held.")
_NO_RAISES = "A: start value: 0, no small raises of single rows on this device."
_RAISES = (
    f"F: start value, known not to be met. Data: {_OCTAGON}, 36 eyes. Statistic: the "
    "rows that step up by more than 10, 15 and 20 grey levels, and the share of the "
    "variance in whole rows: with the fitted mean of 0.03 the rows vary twice too much "
    f"(0.021 against 0.010 of the variance), hence 0.02. {_EARLIER} The line detector "
    "counts these rows as bright lines."
)
_row(
    "motion.raise_share",
    (0.0, 0.0, 0.3, 0.8, 0.0, 0.0),
    _by_device(_NO_RAISES, _RAISES, _NO_RAISES),
)
_row(
    "motion.raise_mean",
    (0.0, 0.0, 0.02, 0.02, 0.0, 0.0),
    _by_device(_NO_RAISES, _RAISES, _NO_RAISES),
)
_row("motion.blink_lines", _all((3, 12)), "A: the B-scans that a blink covers.")
# --- display -----------------------------------------------------------------
_LOCAL_BACKGROUND = (
    "Experiment: an earlier form of the chain on three test networks at 3 mm, without "
    "the noise of the zones. Statistic: the share of black pixels of the picture, "
    "0.000 without a local background, 0.21 with 0.35 times a Gaussian of 60 um and "
    "0.36 with 0.6 times; and the gap beside a ridge, 0.120, 0.07 to 0.10 and 0.036 V; "
    f"real 0.20 and 0.073, {_AROMA}, scans of 3 mm. With the noise of the zones the "
    "share of black pixels is half the real one: to be fitted together with the noise."
)
_row(
    "display.black",
    (0.0, 0.0, 0.0, 0.0, 0.0, 0.045),
    (
        *("A: start value: 0, the zero of the signal.",) * 4,
        f"E: start value: 0 with the local background. {_LOCAL_BACKGROUND}",
        f"F: start value. Data: {_AROMA}, scans of 6 mm. Statistic: the share of black "
        f"pixels between the vessels. {_EARLIER}",
    ),
)
_WHITE_BY_PERCENTILE = (
    "E: start value. Experiment: an earlier form of the chain on three test networks "
    "at 3 mm. Statistic: the white that puts the 99th percentile of the superficial "
    "picture at its real grey level; real: "
)
_WHITE_BY_PLATEAU = (
    "F: start value. Data: {data}. Statistic: the grey level of the plateau of wide "
    "vessels in the superficial picture. {earlier} In this chain the plateau of a test "
    "eye stands at grey {rendered}, in the real pictures at {real}."
)
_WHITE_PER_PICTURE = (
    "A: not read: the white of this preset is set for every picture "
    "(white_percentile). Holds the value of angiovue_3mm."
)
_row(
    "display.white",
    (1.30, 1.36, 1.30, 1.30, 1.08, 1.55),
    (
        f"{_WHITE_BY_PERCENTILE}{_ROSE_ALL}.",
        _WHITE_BY_PLATEAU.format(
            data=f"{_EDMOND}, 80 pictures", earlier=_EARLIER, rendered=184, real=189
        ),
        _WHITE_PER_PICTURE,
        _WHITE_PER_PICTURE,
        f"{_WHITE_BY_PERCENTILE}{_AROMA}, scans of 3 mm.",
        _WHITE_BY_PLATEAU.format(
            data=f"{_AROMA}, scans of 6 mm", earlier=_EARLIER, rendered=158, real=171
        ),
    ),
)
_ONE_WHITE = "A: none: the white of this preset is one level for every picture (white)."
_row(
    "display.white_percentile",
    (None, None, 99.0, 99.0, None, None),
    _by_device(
        _ONE_WHITE,
        "E: start value. Experiment: the chain with the signal and the noise of "
        "triton_3mm behind three displays. Statistic: the share of pixels at grey 238 "
        "to 241 and above 241: 0.18 % and 0.88 % with the 99th percentile of a picture "
        "at grey 240, 0.91 % and 1.81 % with a ceiling at 240; real 0.26 % and 0.89 %, "
        f"{_OCTAGON}, the 36 superficial pictures of 3 mm.",
        _ONE_WHITE,
    ),
)
_NO_PERCENTILE = (
    "A: not read while white_percentile is None; 255 is the grey level at which white "
    "is shown."
)
_row(
    "display.white_grey",
    (255, 255, 240, 240, 255, 255),
    _by_device(
        _NO_PERCENTILE,
        f"F: Data: {_OCTAGON}, the 36 pictures of each field. Statistic: the grey level "
        "of the plateau of wide vessels and of the 99th percentile of a picture: 239, "
        "and 238 to 241 in every picture.",
        _NO_PERCENTILE,
    ),
)
_row(
    "display.gamma",
    _all(1.0),
    "A: a straight display; nothing in the real pictures settles a bend.",
)
_GREY_LEVELS = "Statistic: the number of grey levels that the pictures use."
_row(
    "display.levels",
    (84, 84, 256, 256, 256, 256),
    (
        f"F: Data: {_ROSE_ALL}. {_GREY_LEVELS}",
        f"F: Data: {_EDMOND}. {_GREY_LEVELS}",
        *("A: every grey level of an 8-bit picture.",) * 4,
    ),
)
_row(
    "display.jpeg_quality",
    (None, None, 75, 75, None, None),
    _by_device(
        "A: none: no JPEG step.",
        f"F: Data: {_OCTAGON}. Statistic: the quantisation tables of its picture files.",
        "A: none: no JPEG step.",
    ),
)
_row(
    "display.local_background",
    ((0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0), (0.35, 60.0), (0.0, 0.0)),
    (
        *("A: start value: none on this device.",) * 4,
        f"E: start value. {_LOCAL_BACKGROUND}",
        f"E: start value: none. Data: {_AROMA}, scans graded Good. Statistic: the "
        "share of black pixels of the picture, 3.5 % at 6 mm against 20 % at 3 mm; and "
        "the plateau of wide vessels against their width, which falls by 0.015 V per "
        "10 um at 6 mm, as a local background makes it fall: a fit is expected to end "
        "above 0.",
    ),
)
_ROW_REMOVAL = (
    f"F: start value. Data: {_AROMA}. Statistic: the share of the variance of the "
    f"picture that lies in whole rows: 0.0003 at 3 mm and 0.0000 at 6 mm. {_EARLIER}"
)
_row(
    "display.row_offset_removal",
    (0.0, 0.0, 0.0, 0.0, 0.65, 0.9),
    _by_device(
        "A: start value: none on this device.",
        "A: start value: none on this device.",
        _ROW_REMOVAL,
    ),
)
_PLATEAU_SPREAD = (
    "Statistic: the plateau of wide vessels between the pictures of the device, as the "
    "standard deviation of its logarithm"
)
_row(
    "display_gain_sd",
    _by_device(0.034, 0.0, 0.063),
    (
        f"F: Data: {_ROSE_ALL}. {_PLATEAU_SPREAD}: 0.034.",
        f"F: carried from angiovue_3mm. Data: {_ROSE_ALL}. {_PLATEAU_SPREAD}: 0.034.",
        *(
            "D: 0: the white of this preset is set for every picture, so a gain before "
            "the display changes no picture. Between the pictures of OCTAGON the "
            "plateau varies by 0.013.",
        )
        * 2,
        *(f"F: Data: {_AROMA}. {_PLATEAU_SPREAD}: 0.063.",) * 2,
    ),
)

PRESETS: dict[str, Preset] = {name: _built(_VALUES[name]) for name in _NAMES}
EVIDENCE: dict[str, dict[str, str]] = _SOURCES

# ----------------------------------------------------------------------------
# what a preset must not be taken to claim
# ----------------------------------------------------------------------------
# Each line completes the sentence "A preset does not claim ..." and stands with the
# presets that it holds for. The lines are what trials of the forms on real pictures
# allow to be said: fits of the numbers of the look on layouts that were traced from
# real pictures, each held against pictures that the fit had not used.
_ANGIOVUE = ("angiovue_3mm", "angiovue_6mm_hd")
_TRITON = ("triton_3mm", "triton_6mm")
_PLEX = ("plex_3mm", "plex_6mm")
NOT_CLAIMED: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "that pictures chose its count of looks: fits with either rule of the looks on "
        "layouts of real pictures did not decide between the two.",
        _NAMES,
    ),
    (
        "that looks_max, speckle_depth_um or the weight of the tail were fitted on "
        "pictures: a fit that was given one of the first two to find returned the whole "
        "range that it was allowed, and no deep picture was rendered for the third.",
        _NAMES,
    ),
    (
        "that smooth_px is pinned by the edge of wide vessels, or by the width of "
        "capillary ridges on a layout that was traced from a picture: traced from a "
        "rendering, such a layout gives ridges 0.55 um narrower than the true layout "
        "does, and traced from a real region 1.3 um narrower than a layout of that "
        "region that was drawn by hand.",
        _NAMES,
    ),
    (
        "that its overlap constant is a constant of the device to better than a factor "
        "of 2: a fitted constant moves by a factor of 1.3 to 1.7 for every um of lumen "
        "that is given to a traced capillary, and with the kind of layout by a factor "
        "of up to 2. The 0.32 of angiovue_3mm is a published number (Su 2016), which is "
        "another thing than a number that these pictures support.",
        _NAMES,
    ),
    (
        "that its speckle_cv was fitted free of the smoothing (0.1 to 0.25 of it hangs "
        "on what the soft edge of a vessel is taken for), of the overlap constant or of "
        "the correlation along depth that it was fitted with.",
        _NAMES,
    ),
    (
        "that it gives the continuity of a real capillary bed: on layouts traced from "
        f"pictures of {_OCTAGON} every form of the chain is too open (3 to 6 free ends "
        "per mm too many; a closed share of 0.03 to 0.05 for a real 0.064), an excess "
        "that goes with the lumen that is given to a traced line, and on networks every "
        "form is too closed.",
        _NAMES,
    ),
    (
        "that 'as beaded as real' is one thing: on the same eyes of a Triton three "
        "measures of beading give three answers. The beading along a ridge is met (from "
        "0.7 standard deviations of the real pictures below them to 0.1 above), the "
        "beading along whole strands is 3.3 to 3.6 standard deviations too high and a "
        f"third measure 0.4 to 0.8 ({_OCTAGON}).",
        _NAMES,
    ),
    (
        f"that the grain of wide vessels is known to 0.02: in {_ROSE_TRAINING}, it is "
        "0.097 on 20 scans and 0.116 on the other 10, or 0.104 on 25 and 0.098 on the "
        "other five, and that difference turned the order of the two laws of a look "
        "between the two halves of the set.",
        _ANGIOVUE,
    ),
    (
        "that scale_per_um is physics, or that a mask on weak signal or a black point "
        "would do its work in the family of the static noise.",
        _NAMES,
    ),
    (
        "that its law of a look is what its device does: every preset holds the "
        f"log-normal law, with which its numbers were set, and {_RAW_VOLUME} shows the "
        "Weibull law.",
        _NAMES,
    ),
    (
        "that it is fitted: every number is published, derived, assumed or a start "
        "value, and its entry in EVIDENCE says which.",
        _NAMES,
    ),
    (
        f"that the test folder of {_ROSE} is unseen by a method that was trained on its "
        f"pictures: numbers of the preset rest on statistics of {_ALL_SCANS} of that "
        "set, nine of which are its test folder (rests_on_all_scans gives their places).",
        (*_ANGIOVUE, *_TRITON),
    ),
    (
        "that its slabs are the published ones of its device: they are cut as those of "
        "an AngioVue.",
        _TRITON,
    ),
    ("any number as supported by a fit on real pictures.", _PLEX),
)
