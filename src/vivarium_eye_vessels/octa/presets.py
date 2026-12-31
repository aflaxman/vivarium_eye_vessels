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

``PRESETS`` holds eight: AngioVue at 3 mm and at 6 mm (the HD pattern), Triton at 3 and
6 mm, PLEX Elite at 3 and 6 mm, and PLEX Elite at 3 mm twice more, for the vessels that this
package builds with side trees: with numbers that were matched to published pictures and with
twenty forms that the first six do not hold (``plex_3mm_matched``, below), and with numbers
that were fitted on scans as the device exports them, with some of these forms
(``plex_3mm_export``, below). Their order is fixed: the number of a preset is its place in
``PRESETS``.

**A notice.** Three of them, ``NONCOMMERCIAL``, are held in a module of their own,
:mod:`~vivarium_eye_vessels.octa.presets_noncommercial`, with their numbers and their
evidence. That module begins with a notice, and the notice goes with those presets:
``NOTICE`` has its words, ``terms(name)`` gives it for a preset that carries it and None
for one that carries none. This module takes the three presets from there and holds
them with the others, so that ``PRESETS`` and ``EVIDENCE`` have them all. What the notice
says, it says itself: nothing here adds to it.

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
``R``  read on a raw volume of a research system. No entry of a preset has this kind:
       none of them holds such a number.

An ``F`` or ``E`` entry names its data set (``Data:``) or its experiment
(``Experiment:``) and the statistic that was matched (``Statistic:``). A number that is
carried from another preset says so. A form that is a field with a default (below) needs
no entry where it is off, and has one for every number of it where a preset holds it.

**None of the presets is fitted but the last.** Every number of the others that a fit of the
instrument is to set is a start value, and its entry says so. The numbers of ``angiovue_3mm``
that were measured on pictures of ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880) were
measured on all 39 scans of that data set. Nine of them are its test folder, on which methods
that were trained on simulated pictures are to be tested: each such number stands as a start
value until it has been measured again on the 30 scans of the training folder, and no number
is to be fitted on the test folder. An entry that sets a rendering against ROSE-1 says which
part of the set it used. ``rests_on_all_scans(name)`` gives the places of a preset whose
numbers are of that kind, and ``NOT_CLAIMED`` what else a preset must not be taken to claim:
each of its lines completes the sentence "A preset does not claim ..." and stands with the
names of the presets that it holds for. ``NOT_CLAIMED_OF_ITS_CUT`` are those of the lines that
hold only with the bounds that a preset gives its two single slabs.

**Forms.** Where the evidence has not decided between two rules of the instrument, a
preset says which of them it holds, as a word or as a number whose 0 means that the
rule is off: the law of one look (``look_law``, one of ``LOOK_LAWS``, with
``speckle_pairs``), the rule by which a lumen is given its looks (``looks_rule``, one of
``LOOKS_RULES``), a weight of the tail that rises with the calibre of the vessel
(``tail_by_calibre_um``) and a scale of the static noise that grows with the tissue
(``scale_per_um`` of a zone). Every preset holds the form with which its numbers were
set: the log-normal law, one look more than the height of a lumen gives, one weight, and
one scale at every thickness of a zone, but for ``plex_3mm_matched`` and
``plex_3mm_export``: the weight of their tails rises with the calibre, and the last has the
Weibull law, with which its speckle was fitted.

Thirty-six more forms are fields with a default at which their rule is off. The first six
presets hold none of them. ``plex_3mm_matched`` has twenty on. ``plex_3mm_export`` has
twenty-eight: of those twenty all but ``clusters``, ``rows``, ``strokes_px``,
``noise_beside_flow``, ``removal_haze``, ``foot_grey``, ``background_wide`` and ``veil``, and
the sixteen that the other has off (``removal_grey``, ``speckle_even``, ``background_from``,
``row_offset_over_um``, ``gain_rule``, ``row_offset_rule``, ``shoulder``, ``removal_power``,
``removal_reach_um``, ``removal_even``, ``removal_wide``, ``removal_noise_near``,
``smooth_across``, ``speckle_across``, ``sharpness`` and the seams):

- ``clusters`` of a zone of the noise, a share and a length in um: that share of the variance
  of its random field changes smoothly over that length, so that the noise is stronger and
  weaker in clusters, as the grain of the dark centre of published pictures is;
- ``rows`` of a zone, a share: that share of the same variance is common to all A-scans of a
  row, so that faint lines run along the B-scans, as in the dark centre of those pictures;
- ``thin_power`` of a zone, a power: the noise is the stronger the less tissue of the zone
  the slab holds;
- ``strokes_px`` of a zone, two lengths in pixels: the random field is the largest of its
  means along short lines of twelve directions, so that the grain is drawn out into short
  strokes, as that of the dark centre of published deep pictures is;
- ``skew`` of a zone of the normal family: its noise leans to bright values;
- ``removal_loss``, a share: where a scan shows a vessel above a slab from which the
  device removes projections, that slab loses so much of its own flow with them;
- ``removal_grey``, a level in V: at the same places the removal leaves a grey, a faint
  copy of what lies above, under the vessels of the slab and between them alike, by the
  calibre of the vessel above where the weight of a tail goes by it;
- ``removal_near``, a level in V and a length in um: that grey is fainter where the slab
  shows little flow of its own about the place, so that none lies in a dark middle;
- ``removal_noise``, a level in V and a share: at the same places the removal takes from
  the static noise of the slab, and leaves what stands of it the rougher;
- ``removal_power``, a number, and ``removal_reach_um``, a length in um: the flow that the
  removal takes from a slab goes by that power of what the scan shows above it, and what the
  scan shows there is evened over that reach before the removal takes flow and noise by it;
- ``removal_noise_near``, a level in V and a length in um: the removal does less to the static
  noise where the slab shows little flow of its own about the place, as in a dark middle;
- ``removal_even``, a share and a length in um: that share of the flow that the removal takes
  from a slab comes back as a soft grey, which goes with the mean of the slab's own flow over
  that reach;
- ``noise_beside_flow``, a number per V and a length in um: what the removal leaves of the
  static noise of a slab is the stronger the more flow the slab shows about the place;
- ``speckle_below``, a number: the speckle of a look in a slab that does not begin at the
  inner surface is so many times that of the preset, and a wide vessel is as bright there;
- ``speckle_even``, two numbers from 0 to 1: where the flow of a slab without its speckle is
  above the first, as over a wide vessel, the speckle evens out, and of its own a place keeps
  the less the nearer that flow is to free flow, but not less than the second as a share;
- ``removal_background``, a share and a length in um: the local background that a slab
  from which the device removes projections loses in the place of the one that the display
  takes from every slab;
- ``removal_wide``, a share and a length in um: the same of the wide background of the display;
- ``removal_haze``, a level in V and a length in um: such a slab has a soft grey about the
  places at which the scan shows vessels above it, faint where it shows little flow;
- ``foot_grey``, a level in V and a length in um: where the venules that drain a bed rise
  from a slab from which the device removes projections, that slab has a soft grey;
- ``background_most`` of the display, a level in V: the local background is the mean of
  the picture held at that level;
- ``background_from`` of the display, a level in V: the local background is the mean of what
  of the picture lies above that level, so that plain noise takes nothing of itself away;
- ``background_wide`` of the display, a share and a length in um: beside its local
  background the picture loses that share of its mean over this wider reach;
- ``row_offset_over_um`` of the display, a length in um: the offset that is taken from a row is
  the mean of the row about the place, over this reach, and not that of the whole row;
- ``row_offset_rule`` of the display, a word: the offset of a row is taken from it as a factor
  on the row, so that what is black in it stays black, and not as a level;
- ``shoulder`` of the display, a number: its curve is straight near the black and bends near
  the white;
- ``gain_rule`` of the display, a word: the gain of a scan moves the white of its display
  alone, and not its noise over the black;
- ``smooth_across``, a number: the blur of a picture beyond the beam is so many times as wide
  across its rows as along them;
- ``gaps``, a record of its own (:class:`Gaps`): where a thin vessel shows no flow
  because no red cell passed in any of its looks;
- ``uneven``, a record of its own (:class:`Uneven`): where they reach down into the slab
  ``deep``, the capillaries of the two deeper beds and the small venules of the deepest one
  give a share of their signal that belongs to the vessel and changes slowly along it, so
  that some of them are bright and others beside them faint;
- ``veil``, a record of its own (:class:`Veil`): a slab from which the device removes
  projections has a faint grey ground in patches where it holds vessels of its own;
- ``speckle_across``, a number: the speckle of neighbouring B-scans of a volume is alike by
  it, and that of B-scans farther apart by far less, as the spots of a beam overlap;
- ``sharpness``, a record of its own (:class:`Sharpness`): a share of the flow of every slab is
  spread over the places about it, and that share changes from row to row and over the field;
- ``speckle_rule``, a word: by which rule the speckle of A-scans farther apart along a row is
  alike, where ``speckle_corr`` says it of neighbours;
- ``drift_um`` of the motion, with ``drift_even`` and ``drift_back``: the eye never lies
  still, and every B-scan of a volume lies a little aside of the one before it;
- ``seam_rate`` of the motion, with ``seam_um`` and ``seam_again``: before some B-scans of a
  volume the eye makes a step of its own, at which a line across the B-scans jumps aside.

The forms are not switches that can be thrown one by one: the speckle of a preset, the
looks that it sees and its overlap constant belong to the law and to the rule that they
were set with. ``preset()`` takes another form without a word; the numbers beside it
then were not set for it. ``digest(preset)`` is one text for the state of a preset,
forms and numbers, by which what was made for its pictures knows them again.

**A preset that was matched to published pictures.** ``plex_3mm_matched`` is ``plex_3mm``
with some of its numbers set anew and with twenty of the forms above. The numbers were looked
for outside this package. Two searches went over the settings of capillary beds and of a
camera together, one against five published pictures of the superficial slab of the device
and one against four of its deep slab, all from the same five articles. Two later ones went
over the camera alone, on finished scans of nine eyes and of four of them: one over the noise
and the display of the superficial slab, and one over the deep slab, what the removal of
projections does to it and the haze that it leaves, its noise, its speckle, its background and
the grey about the feet of the venules, by both pictures of one scan in four of the articles:
where the superficial picture is bright the vessels of the deep one are dimmer, and the gaps
between them are grey. The place at which the two slabs meet was set by how the deep picture
goes with the superficial one at the rim of its dark centre. How far two scans lie apart in
brightness and in speckle was read on the same four pairs, one by one.
Readers, AI vision models, chose how alike the speckle of neighbouring A-scans is, how far the
fine vessels of a deep picture differ in brightness and how that changes along them, its faint
grey ground, the grain of its dark middle, and some
of the numbers of the beds, in rounds in which they put versions of the same eyes in the
order of their likeness to the published pictures. The beds are those that this package builds
with side trees. So the numbers belong to these vessels as much as to the device, and are
no measurement of it, which ``NOT_CLAIMED`` says of the preset. The drift of the eye was
read on the superficial pictures, on their rows against each other. What pictures of the
preset measure beside the published ones, and what readers made of them, is in
``docs/validation.md``, section 7.9. The numbers of the preset stand in one table
(``_SET_ANEW``), and every other number of it is that of ``plex_3mm`` and says so.

**A preset that was fitted on the exports of the device.** ``plex_3mm_export`` is
``plex_3mm_matched`` with the numbers of its look set anew, with eight of its forms off,
with sixteen on that it has off (above), with the Weibull law of a look and with another
place at which its two slabs meet. Published pictures are printed figures, and their
contrast is harder than that of the pictures that the software of the device exports. The
numbers are of two fits and of a last setting, all made outside this package on scans of one
PLEX Elite 9000 at one site (AROMA). The first set thirty numbers of the camera by the
medians of 79 scans over 82 of the rows of ``docs/validation.md``, section 7.8, and four of
them stand as it left them. The second (section 7.12 there) read 73 of those scans, as the
device saves them, and set 31 numbers together by 231 measures of the two slabs, on nominal
scans of eight eyes of the model with side trees. Five rules came with it, because single
looks at the scans, and what readers named, showed what the first fit had left: the offsets
of the rows are read about every place of a row, the speckle evens out over wide vessels, a
look has the Weibull law, the local background is that of what lies above plain noise, and
the gain of a scan moves the white of its display alone. How far two scans of the preset lie
apart was tried until scans of the model lay about as far apart as those do. The last
setting gave 39 of these numbers anew, eleven rules among them that mend plain faults of the
pictures of before: a dark ring about the dark middle, bands under large vessels, black
streaks along rows, and the same sharpness everywhere. It went by single readings of the
same scans and not by one fit of all. Every other number is that of ``plex_3mm_matched``.
``docs/validation.md``, sections 7.11 and 7.12, have what was read beside the scans, on the
eyes of the fits and on others, what is not met, and what readers made of the pictures. The
numbers stand in one table (``_SET_ON_EXPORTS``).

**Where the two slabs meet.** In every preset the deep slab begins where the superficial one
ends, and the two noise zones with them. In ``plex_3mm_matched`` that place lies 16 um above
the published rule of the device (``ZEISS_IPL``), by which ``plex_3mm`` cuts, and in
``plex_3mm_export`` 23 um above it: in the layer model of this package the published place
lies below the deep bed out to some 0.85 mm from the fovea. ``docs/model.md``, section 13.10,
has how much of each bed either slab holds. ``all`` and ``retina`` are cut as those of
``plex_3mm`` are. A preset can give each slab bounds of its own: tissue that then lies between
the two is in neither, and what lies in both is in both.

**What a preset brings to the randomiser.** The scans of a preset are drawn by
:mod:`~vivarium_eye_vessels.octa.randomise` with the numbers of that module. A preset may
bring a number of its own in the place of one of them: ``RANDOMISER[name]`` holds what the
preset ``name`` brings, and ``RANDOMISER_EVIDENCE[name]`` the entries of evidence that hold
for its scans in the place of those of the randomiser. A preset that brings nothing has an
empty entry in both. ``plex_3mm_matched`` brings the spread of the black between its scans, a
small one, so that its black hardly ever falls below 0: it is computed from that black. It
also brings the spread of the speckle, and has one of its own for the gain of a scan
(``display_gain_sd``): both were read on four published pairs of pictures, which differ in
brightness and in grain far more than scans of one clinic do. The least gain that it brings
is that of the darkest of these pairs, and the shape of the motion that of five published
pictures, which move less unequally than the randomiser has it. ``plex_3mm_export`` brings the
spreads of the signal strength, of the speckle, of the static noise and of the black, all
smaller than those of the randomiser, and has a spread of the gain of its own, smaller than
that of ``plex_3mm_matched``. With them scans of the model lie nearly as far apart as the 73
scans of its second fit, in the median over what was read and not measure by measure.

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
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from numbers import Integral, Real
from types import NoneType, UnionType
from typing import Any, NamedTuple, get_args, get_origin, get_type_hints

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, ndtri

from vivarium_eye_vessels.octa import presets_noncommercial, raster
from vivarium_eye_vessels.octa.surfaces import SURFACES

# The laws of one look, a reading of the fluctuating signal of moving blood: a
# log-normal number, or the mean of one to three Weibull variates.
LOOK_LAWS: tuple[str, ...] = ("lognormal", "weibull")
# The rules by which a lumen is given its looks: one look and one more for every 5 um of
# its height, or one for every 5 um of its height and one at the least.
LOOKS_RULES: tuple[str, ...] = ("plus_one", "at_least_one")
# The rules by which the speckle of two A-scans of a row is alike, for neighbours that are
# alike by c: by c^m for A-scans m apart, each made from the one before it, or by c^(m^2),
# as the spots of a Gaussian beam overlap.
SPECKLE_RULES: tuple[str, ...] = ("chain", "beam")
# The rules by which the gain of a scan makes its picture brighter: as a factor on the whole
# picture, its noise with it, or through the white of the display alone, so that what a scan
# shows as black does not go with its gain.
GAIN_RULES: tuple[str, ...] = ("picture", "white")
# The rules by which the offset of a row is taken from it: as an amount that is subtracted
# at every place of the row, or as a factor on the row.
ROW_RULES: tuple[str, ...] = ("amount", "factor")

# The families of the static noise: how the upper tail of one resolution cell falls.
_FAMILIES = ("laplace", "normal")
# The fields of a record that hold one word of a list, each with its list.
_WORDS = {
    "family": _FAMILIES,
    "look_law": LOOK_LAWS,
    "looks_rule": LOOKS_RULES,
    "speckle_rule": SPECKLE_RULES,
    "gain_rule": GAIN_RULES,
    "row_offset_rule": ROW_RULES,
}
# The numbers of a preset that may be infinite: without a limit an A-scan sees every look.
_MAY_BE_INFINITE = ("looks_max",)
# The numbers that a record refuses below 0: what is taken from the radius of every
# lumen, and the forms without a greatest value whose 0 says that their rule is off.
_NOT_BELOW_0 = (
    "scatter_inset_um",
    "tail_by_calibre_um",
    "scale_per_um",
    "clusters",
    "rows",
    "strokes_px",
    "background_most",
    "background_from",
    "background_wide",
    "row_offset_over_um",
    "removal_background",
    "removal_near",
    "removal_noise",
    "noise_beside_flow",
    "removal_haze",
    "foot_grey",
    "drift_um",
    "seam_rate",
    "seam_um",
    "removal_reach_um",
    "removal_noise_near",
    "removal_even",
    "removal_wide",
    "blur_um",
)
# No Gaussian filter of the instrument has a sigma of more pixels of its grid than this:
# the kernel of a filter is as long as its sigma, and a sigma without bound would take
# memory without bound. A record of a preset refuses the two lengths of the forms beyond
# it; the steps that filter refuse every other sigma beyond it.
_MOST_SIGMA_PX = 256.0
# The speckle of neighbours is alike by no more than this where it goes by the overlap of the
# spots of a beam: the weights that make it so would reach over more A-scans than any picture
# has.
_MOST_ALIKE = 0.9999
# The least and the greatest value of the numbers of the forms that have both.
_RANGES: dict[str, tuple[float, float]] = {
    "removal_loss": (0.0, 1.0),
    "removal_grey": (0.0, 1.0),
    "left": (0.0, 1.0),
    "width_px": (0.0, _MOST_SIGMA_PX),
    "drift_even": (0.0, _MOST_SIGMA_PX),
    "drift_back": (0.0, 1.0),
    "seam_again": (0.0, 1.0),
    "shoulder": (0.0, 100.0),
    "removal_power": (0.1, 10.0),
    "smooth_across": (0.0, 10.0),
    "speckle_across": (0.0, _MOST_ALIKE),
    "share": (0.0, 1.0),
    "thin_power": (0.0, 10.0),
    "skew": (0.0, 1.0),
    "speckle_below": (0.0, 10.0),
    "speckle_even": (0.0, 1.0),
    "along_um": (0.0, 2000.0),
    "level": (0.0, 1.0),
    "patches_um": (10.0, 100_000.0),
    "begins": (0.0, 0.99),
    "reach_um": (0.0, 2000.0),
    "lumen": (0.001, 1.0),
    "grain": (0.0, 10.0),
}
# The least and the greatest value of either number of the pairs of an Uneven, with what the
# two are: a share and a power, and a share and a length in um.
_OF_SHARES: dict[str, tuple[tuple[float, float], tuple[float, float], str]] = {
    "capillaries": (
        (0.0, 1.0),
        (0.01, 100.0),
        "a share from 0 to 1 and a power from 0.01 to 100",
    ),
    "venules": (
        (0.0, 1.0),
        (0.01, 100.0),
        "a share from 0 to 1 and a power from 0.01 to 100",
    ),
    "patches": (
        (0.0, 1.0),
        (10.0, 100_000.0),
        "a share from 0 to 1 and a length from 10 to 100,000 um",
    ),
}
# The same of the pairs of a Sharpness: a standard deviation and a length in um.
_OF_SPREADS: dict[str, tuple[tuple[float, float], tuple[float, float], str]] = {
    name: (
        (0.0, 1.0),
        (1.0, 100_000.0),
        "a standard deviation from 0 to 1 and a length from 1 to 100,000 um",
    )
    for name in ("slow_rows", "quick_rows", "places")
}
# The pairs of a preset, a level or a share and a sigma in um, that take a sigma above 0
# beside a first number above 0.
_TAKE_A_SIGMA = (
    "removal_near",
    "foot_grey",
    "noise_beside_flow",
    "removal_haze",
    "removal_noise_near",
    "removal_even",
)
# The numbers of the gaps of thin vessels by which something is divided or raised.
_ABOVE_0 = ("looks", "power", "soft")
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

    Every slab is cut by its own two bounds. Two slabs of a preset share a border where
    the one begins as the other ends; where they do not, the tissue between them is in
    neither, or in both.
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
    above 0 the scale grows with the tissue, to ``scale`` x (1 + ``scale_per_um`` x the
    um of the zone that a slab holds); 0 is one scale at every thickness. A value below
    0 is refused.

    Five more forms of a zone are off at 0. ``clusters`` is a share and a length
    in um: so much of the variance of the random field of the zone belongs to a part that
    changes smoothly over that sigma, so that the noise comes in clusters. ``rows`` is a share:
    so much of that variance all A-scans of a row have in common, so that faint lines run along
    the B-scans. Neither changes the law of the noise at one A-scan, clusters as long as they
    reach over a small part of the field (a tenth of its side or less); the two shares together
    are at most 1, and a share of clusters above 0 comes with a length above 0. With
    ``thin_power`` above 0 the noise is the stronger the less tissue of the zone the slab
    holds: it is multiplied by that thickness over 100 um, held at 10 um and more, to the
    power of minus ``thin_power``, which is 10 at the most. ``strokes_px`` is two sigmas in
    pixels, along a line and across it: with either above 0 the random field is at every
    A-scan the largest of its means under such a Gaussian for twelve directions of the
    line, so that its grain is drawn out into short strokes; the law of the noise at one
    A-scan stays nearly that of the normal numbers. ``skew``, for a zone of the normal
    family alone and 1 at the most, makes x lean to large values: x becomes exp(``skew`` x)
    less its mean and over its spread, and so keeps the mean 0 and the spread 1.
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
    clusters: tuple[float, float] = (0.0, 0.0)
    rows: float = 0.0
    thin_power: float = 0.0
    strokes_px: tuple[float, float] = (0.0, 0.0)
    skew: float = 0.0

    def __post_init__(self) -> None:
        _settle(self)
        if self.skew > 0 and self.family != "normal":
            raise ValueError(
                "Field 'skew' of a Noise is for the family 'normal' alone; got "
                f"{self.skew!r} beside {self.family!r}."
            )
        share, sigma_um = self.clusters
        if share + self.rows > 1:
            raise ValueError(
                "Fields 'clusters' and 'rows' of a Noise take shares from 0 to 1, and no more "
                f"than 1 together; got {self.clusters!r} and {self.rows!r}."
            )
        if share > 0 and not sigma_um > 0:
            raise ValueError(
                "Field 'clusters' of a Noise with a share above 0 takes a sigma above 0; "
                f"got {self.clusters!r}."
            )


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

    ``drift_um`` is a form of the motion: the eye never lies still, and with this number above
    0 every B-scan of a volume lies a little aside of the one before it, in every scan and not
    in events alone. It is the step from one B-scan to the next, root mean square, along each
    of the two axes, in the plan of the nominal scan. The step that the A-scans read is
    longer: an A-scan is displaced by whole fine pixels, a quarter of the distance between two
    A-scans each, and from steps of 0.4 of such a pixel on the step as read is sqrt(step^2 +
    pixel^2 / 6). ``drift_even`` is the number of B-scans over which these steps are evened
    (the sigma of a Gaussian; 0: each step is a number of its own) and ``drift_back`` the
    share of its displacement by which a B-scan is nearer to its place than the one before it,
    as a device brings its beam back that follows the eye. With ``drift_um`` 0, the default,
    there is no drift, and ``drift_even`` moves nothing; ``drift_back`` acts on the seams as
    well. A step below 0, an evening outside 0 to 256 B-scans and a share outside 0 to 1 are
    refused.

    ``seam_rate`` is another form of the motion: with this number above 0 a volume has seams,
    B-scans before which the eye makes a step of its own, along x and along y each a normal
    number whose standard deviations are the two of ``seam_um``, so that a line that runs
    across the B-scans has a jump there. The rest of the volume lies aside with it, and comes
    back by the share ``drift_back`` as from every other step. ``seam_rate`` is the mean
    number of the B-scans of a volume at which a seam begins, and ``seam_again`` the share of
    them after which the next B-scan has one as well. With a ``seam_rate`` of 0, the default,
    there is none, and the two others move nothing. Refused are a rate and a step below 0, a
    share outside 0 to 1 and a rate above 0 whose steps are both 0.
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
    drift_um: float = 0.0
    drift_even: float = 0.0
    drift_back: float = 0.0
    seam_rate: float = 0.0
    seam_um: tuple[float, float] = (0.0, 0.0)
    seam_again: float = 0.0

    def __post_init__(self) -> None:
        _settle(self)
        if self.seam_rate > 0 and max(self.seam_um) == 0:
            raise ValueError(
                "Field 'seam_um' of a Motion takes a step above 0 along x or along y beside "
                f"a seam_rate above 0; got {self.seam_um!r}."
            )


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

    Seven forms of the display stand last, each off unless it is given. With
    ``background_most`` above 0 the mean of the local background is taken of the picture held
    at so many V, so that a wide bright vessel takes less of its own brightness away; 0, the
    default, takes it of the picture as it is. With ``background_from`` above 0 it is the mean
    of what lies above so many V, and 0 where the picture lies below, so that where a picture
    holds noise alone it loses nothing and its grain stays as it is; 0, the default, takes the
    picture from 0 on. ``background_wide`` is a second amount and a second sigma in um: beside
    the local background that share of the mean over this wider reach is subtracted, of the
    same part of the picture; with an amount of 0, the default, nothing is.
    ``row_offset_over_um`` is a sigma in um: with one above 0 the offset of a row is taken at
    every place of it from the mean of the row about that place, under a Gaussian of this
    sigma along the row, and with 0, the default, from the mean of the whole row. Values below
    0 are refused. ``gain_rule`` is a word of ``GAIN_RULES`` and says what the gain of a scan
    does: with "picture", the default, it multiplies the picture before the display, its noise
    with it; with "white" the picture stays as it is and the white of the scan lies nearer to
    its black, by the gain, so that what is above the black is so many times as bright and
    what is black stays black. ``row_offset_rule`` is a word of ``ROW_RULES`` and says how the
    offset of a row is taken from it: with "amount", the default, it is subtracted, from the
    vessels of the row as from the ground between them; with "factor" the row is multiplied by
    1 less the share that the offset is of the mean of the row there, so that what is black in
    the row stays black. ``shoulder`` bends the curve near the white and leaves it straight
    near the black: with a number c above 0 a share x of the way from the black to the white,
    once ``gamma`` has bent it, is shown as x (1 + c) / (1 + c x); 0, the default, shows it as
    it is. A shoulder outside 0 to 100 is refused.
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
    background_most: float = 0.0
    background_from: float = 0.0
    background_wide: tuple[float, float] = (0.0, 0.0)
    row_offset_over_um: float = 0.0
    gain_rule: str = "picture"
    row_offset_rule: str = "amount"
    shoulder: float = 0.0

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Gaps:
    """Where a thin vessel shows no flow because no red cell passed in any of its looks.

    How likely that is follows from the looks of blood at a place: those of the lumen in
    a depth cell, in the two cells above it and in the two below, in the A-scan of the
    3 x 3 about the place that has the most. Of n such looks the share exp(-(n /
    ``looks``)^``power``) of all places is without a red cell, 0.95 at the most, so a
    wide vessel has no gap. Which places of a scan these are, a random field of each
    volume says, standard normal numbers over the A-scans that are correlated over
    ``width_px`` (a sigma, in A-scans): a gap lies where the field stands above its
    quantile at 1 less the share, with an edge that is ``soft`` wide in the standard
    deviations of the field. In the middle of a gap a vessel keeps the share ``left`` of
    its signal.

    Refused are numbers of ``looks``, ``power`` and ``soft`` that are not above 0, a
    ``left`` outside 0 to 1 and a ``width_px`` outside 0 to 256.
    """

    looks: float
    power: float
    left: float
    soft: float
    width_px: float

    def __post_init__(self) -> None:
        _settle(self)


@dataclass(frozen=True)
class Uneven:
    """How much of its signal every small vessel gives that reaches down into the slab ``deep``.

    The number belongs to the tissue: a vessel has it in every scan of an eye, whatever the
    speed of its blood. A capillary of the intermediate or of the deep bed gives at every
    place the share s + (1 - s) u^p of its signal, s and p being the two numbers of
    ``capillaries``, and a small venule of the deep bed the same with those of ``venules``.
    Every other vessel gives all of its own, and so does each of these where the whole of its
    lumen lies above the slab ``deep`` of the preset, which a preset with this record has to
    have. u is a number from 0 to 1, each alike likely,
    that changes slowly along a line of these vessels: at two places of it that lie half of
    ``along_um`` apart it is much the same (the normal numbers behind it go together by 0.69),
    ``along_um`` apart it hardly is (0.20), and from twice that distance on it is another.
    With a power above 1 most of the vessels are faint and few of them bright. A line
    runs on through a junction where two vessels of a bed lie nearly straight behind each
    other (:mod:`~vivarium_eye_vessels.octa.uneven` has the rule and draws the numbers).

    Both are taken times a second share, q + (1 - q) v, q being the first number of
    ``patches``: v is a number from 0 to 1 that changes smoothly with the place in the
    tissue, over about the second number in um, so that the vessels of one patch are
    brighter than those of the next.

    Refused are a share outside 0 to 1, a power outside 0.01 to 100, a length of the patches
    outside 10 to 100,000 um and an ``along_um`` outside 0 to 2,000 um; with 0 every piece of
    a vessel has a number of its own.
    """

    capillaries: tuple[float, float]
    venules: tuple[float, float]
    along_um: float
    patches: tuple[float, float]

    def __post_init__(self) -> None:
        _settle(self)
        _check_pairs(self, "an Uneven", _OF_SHARES)


@dataclass(frozen=True)
class Sharpness:
    """How sharply a scan shows its vessels, which changes with its rows and with the place.

    At every A-scan a share w of the flow of a slab, once its volumes are merged and smoothed,
    is spread over the places about it: the slab shows (1 - w) x flow + w x the mean of that
    flow under a Gaussian. Its sigma is the first number of ``blur_um``, um, in a slab from
    which nothing is removed, and the second in one from which the device removes projections.
    Where w is large the fine vessels of all slabs are faint and wide, and the ground between
    them is grey; the noise is what it is. The share is one map for all slabs of a scan,

        w = ``share`` + m x (a + b + c), held between 0 and 0.8,

    with m the ``motion`` of the scan, and a, b and c random numbers of mean 0: a and b are
    one number for every row of the picture, and c has one for every A-scan. ``slow_rows``,
    ``quick_rows`` and ``places`` are the standard deviation of each and the length in um over
    which it changes, the sigma of the Gaussian under which independent normal numbers are
    laid for it.

    Refused are a ``share`` and a standard deviation outside 0 to 1, a length outside 1 to
    100,000 um and a sigma below 0.
    """

    share: float
    slow_rows: tuple[float, float]
    quick_rows: tuple[float, float]
    places: tuple[float, float]
    blur_um: tuple[float, float]

    def __post_init__(self) -> None:
        _settle(self)
        _check_pairs(self, "a Sharpness", _OF_SPREADS)


@dataclass(frozen=True)
class Veil:
    """A faint grey ground in patches, which a slab from which the device removes projections
    has where it holds vessels of its own, under them and between them alike.

    At every A-scan it is, in units of V, ``level`` x c x h x g:

    - c says where the patches lie, from 0 to 1: max(v - ``begins``, 0) / (1 - ``begins``),
      with v a number from 0 to 1 that changes smoothly with the place in the tissue, over
      about ``patches_um``, and is the same in every scan of an eye
      (:func:`~vivarium_eye_vessels.octa.uneven.smooth_number`);
    - h goes with the vessels that the slab holds about the place, from 0 to 1: 2 m / ``lumen``
      - 1, held between the two, with m the share of the tissue there that lies over lumen
      of the slab, under a Gaussian of the sigma ``reach_um``. So there is no grey where that
      share is half of ``lumen`` or less, as at the edge of a dark middle and in it;
    - g is the grain of the scan: max(1 + ``grain`` x n, 0), n being standard normal numbers
      over the A-scans that are alike over some 0.6 of them.

    Refused are a ``level`` outside 0 to 1, a ``patches_um`` outside 10 to 100,000, a
    ``begins`` outside 0 to 0.99, a ``reach_um`` outside 0 to 2,000, a ``lumen`` outside 0.001
    to 1 and a ``grain`` outside 0 to 10.
    """

    level: float
    patches_um: float
    begins: float
    reach_um: float
    lumen: float
    grain: float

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
    (``speckle_rule``, below, says how it falls for A-scans farther apart) and
    ``speckle_depth_um`` the full width at half maximum of its correlation in depth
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
    logarithm, before a least gain of the randomiser mirrors the lower ones.

    Twenty-two forms stand last, each off unless it is given. ``gaps`` says where a thin
    vessel shows no flow because no red cell passed in any of its looks (:class:`Gaps`; None,
    the default: nowhere). ``removal_loss`` is the share of its own flow that a slab from
    which the device removes projections loses to that removal where the scan shows the
    plateau of a wide vessel above it, and of a dimmer one in proportion (0, the default:
    none). ``removal_grey`` is the level, in V, of the grey that the removal leaves in such a
    slab under the plateau of a wide vessel, and elsewhere in proportion to what the scan
    shows of the vessels above, each times the weight of its tail over that of a vessel of 35
    um where ``tail_by_calibre_um`` is above 0 (0, the default: none). A loss and a grey
    outside 0 to 1 are refused. ``removal_near`` is a level in V and a sigma in um: with a
    level above 0, which takes a sigma above 0, that grey is less in the ratio of the mean of
    the slab's own flow over that reach to that level where the mean is below it (0 and 0, the
    default: it does not hang on the slab). ``removal_noise`` is a level in V and a share:
    under the plateau of a wide vessel the static noise of such a slab is first multiplied by
    1 and the share, and then loses the level and stays above 0, and under a dimmer one in
    proportion (0 and 0, the default: nothing acts on the noise). ``noise_beside_flow`` is a
    number per V and a sigma in um: with a number above 0, which takes a sigma above 0, what
    stands of that noise is multiplied by 1 and the number times the mean of the slab's own
    flow over that reach, in V (0 and 0, the default: it does not hang on the flow).
    ``speckle_below`` multiplies ``speckle_cv`` in every slab that does not begin at the inner
    surface (1, the default: one speckle for all slabs). ``removal_background`` is a share and
    a sigma in um: with a share above 0 a slab from which the device removes projections
    loses, once they are removed, that share of its mean over that reach in the place of the
    ``local_background`` of the display (0 and 0, the default: it loses that one, as every
    slab does). ``removal_haze`` is a level in V and a sigma in um: with a level above 0,
    which takes a sigma above 0, such a slab has a grey of that level times the mean, under a
    Gaussian of that sigma, of what the scan shows of the vessels above it, held at V, and of
    that the share which ``removal_near`` leaves of the other grey (0 and 0, the default:
    none). ``foot_grey`` is a level in V and a sigma in um: with a level above 0, which takes
    a sigma above 0, such a slab has a grey of that level about the foot of every venule that
    rises from it, under a Gaussian of that sigma (0 and 0, the default: none). ``uneven``
    says how much of its signal every small vessel gives that reaches down into the slab
    ``deep`` (:class:`Uneven`; None, the default: all of it), and ``veil`` is a faint grey
    ground in patches that such a slab has where it holds vessels of its own (:class:`Veil`;
    None, the default: none). ``speckle_rule`` is a word of ``SPECKLE_RULES``: with "chain",
    the default, the speckle of A-scans m apart is alike by ``speckle_corr`` to the power m,
    and with "beam" by it to the power m squared, as the spots of a Gaussian beam overlap.
    ``speckle_even`` is a level, as a share of free flow, and a share: with a level above 0 a
    place at which the largest signal of a slab without its speckle is above the level keeps
    of its own speckle the share (1 - signal) / (1 - level), but no less than that share, and
    has for the rest what the speckle makes of the places about it (0 and 0, the default:
    every place has its own).

    The other eight: ``removal_power`` is the power of what the scan shows above, as a share
    of the plateau of a wide vessel, by which ``removal_loss`` is lost (1, the default: in
    proportion), from 0.1 to 10. ``removal_reach_um`` is a sigma in um: with one above 0 that
    loss, and what the removal does to the noise, go by the mean of what the scan shows above
    under a Gaussian of that sigma (0, the default: by its every place).
    ``removal_noise_near`` is a level in V and a sigma in um, as those of ``removal_near``:
    with a level above 0 the removal does to the noise the less the less flow of its own the
    slab shows about the place (0 and 0, the default: that does not count). ``removal_even``
    is a share and a sigma in um: that share of the flow that ``removal_loss`` takes comes
    back without the pattern of its vessels, as a grey that goes with the mean of the slab's
    own flow over that reach (0 and 0, the default: none of it does); a share above 1 is
    refused. ``removal_wide`` is a share and a sigma in um: such a slab loses that share of
    its mean over that reach in the place of the ``background_wide`` of the display (0 and 0,
    the default: it loses that one, as every slab does). ``smooth_across`` is the sigma of the
    blur beyond the beam across the rows of a picture, as a share of ``smooth_px``, which it
    is along them, from 0 to 10 (1, the default: the same). ``speckle_across`` is how alike
    the speckle of neighbouring B-scans of a volume is, along its slow axis: that of B-scans m
    apart is alike by it to the power m squared, from 0 to 0.9999 (0, the default: every
    B-scan has a speckle of its own). ``sharpness`` says how sharply a scan shows its vessels
    in each of its rows (:class:`Sharpness`; None, the default: in all alike).

    Fourteen more forms are fields of the records inside a preset: ``clusters``, ``rows``,
    ``thin_power``, ``strokes_px`` and ``skew`` of a :class:`Noise`, the drift of the eye and
    the seams of the :class:`Motion` (``drift_um``, ``drift_even``, ``drift_back``,
    ``seam_rate``, ``seam_um``, ``seam_again``), and ``background_most``, ``background_from``,
    ``background_wide``, ``row_offset_over_um``, ``gain_rule``, ``row_offset_rule`` and
    ``shoulder`` of the :class:`Display`.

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
    gaps: Gaps | None = None
    removal_loss: float = 0.0
    removal_grey: float = 0.0
    removal_near: tuple[float, float] = (0.0, 0.0)
    removal_noise: tuple[float, float] = (0.0, 0.0)
    removal_background: tuple[float, float] = (0.0, 0.0)
    foot_grey: tuple[float, float] = (0.0, 0.0)
    noise_beside_flow: tuple[float, float] = (0.0, 0.0)
    speckle_below: float = 1.0
    removal_haze: tuple[float, float] = (0.0, 0.0)
    uneven: Uneven | None = None
    veil: Veil | None = None
    speckle_rule: str = "chain"
    speckle_even: tuple[float, float] = (0.0, 0.0)
    removal_power: float = 1.0
    removal_reach_um: float = 0.0
    removal_noise_near: tuple[float, float] = (0.0, 0.0)
    removal_even: tuple[float, float] = (0.0, 0.0)
    removal_wide: tuple[float, float] = (0.0, 0.0)
    smooth_across: float = 1.0
    speckle_across: float = 0.0
    sharpness: Sharpness | None = None

    def __post_init__(self) -> None:
        _settle(self)
        for name in _TAKE_A_SIGMA:
            level, sigma_um = getattr(self, name)
            if level > 0 and sigma_um == 0:
                raise ValueError(
                    f"Field {name!r} of a Preset takes a sigma above 0 beside a level above "
                    f"0; got {(level, sigma_um)!r}."
                )
        if self.removal_even[0] > 1:
            raise ValueError(
                "Field 'removal_even' of a Preset takes a share of the lost flow, from 0 to "
                f"1, and a sigma in um; got {self.removal_even!r}."
            )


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
# the forms
# ----------------------------------------------------------------------------
class Form(NamedTuple):
    """One form of a preset: a rule of the chain, or a number of one, about which the
    evidence has not decided.

    ``place`` is where a preset holds it: a field of a preset, or the way to a field of
    a record inside it as ``EVIDENCE`` names its places, with ``*`` for both zones of
    the noise. ``words`` say what the form is, after its name. ``default`` is the value
    with which it is off, for a form that a preset holds only where it has it on, and
    ``dataclasses.MISSING`` for one that every preset holds.
    """

    place: str
    words: str
    default: Any = dataclasses.MISSING


# Every form of a preset by the name under which the record of a shot and a data set have
# it. What else goes by the forms is made of this table: the forms of a shot, those that a
# digest leaves out, and what the README of a data set says of each.
FORMS: dict[str, Form] = {
    "look_law": Form(
        "look_law", "is the law of one look, a reading of the signal of moving blood"
    ),
    "speckle_pairs": Form(
        "speckle_pairs",
        "is the number of pairs of repeats whose mean a look of the Weibull law is",
    ),
    "looks_rule": Form("looks_rule", "is the rule by which a lumen is given its looks"),
    "speckle_depth_um": Form(
        "speckle_depth_um",
        "is the depth over which the looks are correlated (0: they are not)",
    ),
    "looks_max": Form("looks_max", "is the most looks of blood that an A-scan sees"),
    "tail_by_calibre_um": Form(
        "tail_by_calibre_um",
        "gives the tail of a vessel a weight that rises with its calibre (0: it has one "
        "weight)",
    ),
    "scale_per_um": Form(
        "noise.*.scale_per_um",
        "lets the scale of the static noise grow with the tissue, in the inner and in the "
        "outer zone (0: it does not)",
    ),
    "clusters": Form(
        "noise.*.clusters",
        "is a share of the variance of the random field of the static noise, and a reach in "
        "um: a part of the field that changes smoothly over that reach, by which the noise "
        "comes in clusters, in the inner and in the outer zone",
        (0.0, 0.0),
    ),
    "rows": Form(
        "noise.*.rows",
        "is the share of that variance which all A-scans of a row have in common, by which "
        "faint lines run through the noise along the B-scans",
        0.0,
    ),
    "thin_power": Form(
        "noise.*.thin_power",
        "is the power by which the static noise grows where a slab holds less tissue of the "
        "zone",
        0.0,
    ),
    "strokes_px": Form(
        "noise.*.strokes_px",
        "is the sigma in pixels, along a short line and across it, of the means of which the "
        "random field of the static noise is the largest over twelve directions, by which "
        "its grain is drawn out into strokes",
        (0.0, 0.0),
    ),
    "skew": Form(
        "noise.*.skew",
        "is how far the static noise of a zone of the normal family leans to bright values",
        0.0,
    ),
    "removal_loss": Form(
        "removal_loss",
        "is the share of its own flow that a slab loses to the removal of projections where "
        "the scan shows a wide vessel above it, and less under a dimmer one",
        0.0,
    ),
    "removal_grey": Form(
        "removal_grey",
        "is the level in V of a grey that the removal of projections leaves in a slab where "
        "the scan shows a wide vessel above it, a faint copy of what lies above, under the "
        "vessels of the slab and between them alike, and fainter for a thinner vessel where "
        "the weight of a tail goes by the calibre",
        0.0,
    ),
    "removal_near": Form(
        "removal_near",
        "is the level in V, and the sigma in um, by which that grey goes with what the slab "
        "shows of its own flow about the place: where its mean over that reach is below the "
        "level the grey is less in that ratio",
        (0.0, 0.0),
    ),
    "removal_noise": Form(
        "removal_noise",
        "is the level in V that the static noise of a slab loses to the removal of "
        "projections where the scan shows a wide vessel above it, and the share by which "
        "that noise is multiplied beside 1 before it does, and less of both under a dimmer "
        "one",
        (0.0, 0.0),
    ),
    "noise_beside_flow": Form(
        "noise_beside_flow",
        "is the number per V, and the sigma in um, by which what the removal of projections "
        "leaves of the static noise of a slab grows with the mean of the slab's own flow "
        "about the place",
        (0.0, 0.0),
    ),
    "speckle_below": Form(
        "speckle_below",
        "is how many times the speckle of a look is as strong in a slab that does not begin "
        "at the inner surface",
        1.0,
    ),
    "speckle_even": Form(
        "speckle_even",
        "is the level, as a share of free flow, above which the speckle of a slab evens out, "
        "as over a wide vessel, and the least share of its own speckle that a place keeps "
        "there",
        (0.0, 0.0),
    ),
    "removal_background": Form(
        "removal_background",
        "is a share of its mean over a reach that a slab from which the device removes "
        "projections loses in the place of the local background that the display takes "
        "from every slab",
        (0.0, 0.0),
    ),
    "removal_haze": Form(
        "removal_haze",
        "is the level in V, and the sigma in um, of a soft grey that a slab from which the "
        "device removes projections has about the places at which the scan shows vessels "
        "above it, less where the slab shows little flow of its own",
        (0.0, 0.0),
    ),
    "foot_grey": Form(
        "foot_grey",
        "is the level in V, and the sigma in um, of a soft grey that a slab from which the "
        "device removes projections has about the foot of every venule that rises from it",
        (0.0, 0.0),
    ),
    "background_most": Form(
        "display.background_most",
        "is the level in V at which the picture is held where the mean of its local "
        "background is taken, so that a wide bright vessel takes less of its own "
        "brightness away",
        0.0,
    ),
    "background_from": Form(
        "display.background_from",
        "is the level in V above which the picture counts for the mean of its local "
        "background, so that plain noise takes nothing of itself away",
        0.0,
    ),
    "background_wide": Form(
        "display.background_wide",
        "is a share of its mean over a wider reach that the picture loses beside its local "
        "background",
        (0.0, 0.0),
    ),
    "row_offset_over_um": Form(
        "display.row_offset_over_um",
        "is the sigma in um along a row over which the offset that is taken from the row is "
        "read (0: it is that of the whole row)",
        0.0,
    ),
    "gain_rule": Form(
        "display.gain_rule",
        "is the rule by which the gain of a scan makes its picture brighter: `picture`, as a "
        "factor on the picture and its noise, or `white`, through the white of the display "
        "alone, so that the black of a scan does not go with its gain",
        "picture",
    ),
    "gaps": Form(
        "gaps",
        "says where a thin vessel shows no flow because no red cell passed in any of its "
        "looks",
        None,
    ),
    "uneven": Form(
        "uneven",
        "says how much of its signal every capillary of the two deeper beds and every small "
        "venule of the deepest bed gives where it reaches down into the slab 'deep': a share "
        "that belongs to the vessel, changes slowly along it and is the same in every scan",
        None,
    ),
    "veil": Form(
        "veil",
        "says how strong a faint grey ground in patches is that a slab from which the device "
        "removes projections has where it holds vessels of its own",
        None,
    ),
    "speckle_rule": Form(
        "speckle_rule",
        "is the rule by which the speckle of two A-scans of a row is alike, for neighbours "
        "that are alike by c: `chain`, by c to the power m for A-scans m apart, or `beam`, by "
        "c to the power m squared, as the spots of a Gaussian beam overlap",
        "chain",
    ),
    "drift_um": Form(
        "motion.drift_um",
        "is the step by which the eye lies aside from one B-scan to the next, all through "
        "a scan",
        0.0,
    ),
    "drift_even": Form(
        "motion.drift_even", "is the number of B-scans over which those steps are evened", 0.0
    ),
    "drift_back": Form(
        "motion.drift_back",
        "is the share of the way back to its place that the eye takes at every B-scan",
        0.0,
    ),
    "seam_rate": Form(
        "motion.seam_rate",
        "is the mean number of the B-scans of a volume before which the eye makes a step of "
        "its own, a seam at which a line across the B-scans jumps",
        0.0,
    ),
    "seam_um": Form(
        "motion.seam_um",
        "is the standard deviation in um of that step, along x and along y",
        (0.0, 0.0),
    ),
    "seam_again": Form(
        "motion.seam_again",
        "is the share of those B-scans after which the next one has such a step as well",
        0.0,
    ),
    "row_offset_rule": Form(
        "display.row_offset_rule",
        "is the rule by which the offset of a row is taken from it: `amount`, as a level that "
        "is subtracted, or `factor`, as a factor on the row, so that its black stays black",
        "amount",
    ),
    "shoulder": Form(
        "display.shoulder",
        "is the number by which the curve of the display bends near the white and stays "
        "straight near the black (0: it does not bend there)",
        0.0,
    ),
    "removal_power": Form(
        "removal_power",
        "is the power of what the scan shows above a slab, as a share of the plateau of a "
        "wide vessel, by which the removal of projections takes flow from it",
        1.0,
    ),
    "removal_reach_um": Form(
        "removal_reach_um",
        "is the sigma in um over which what the scan shows above a slab is evened before the "
        "removal of projections takes flow and noise by it (0: it is not)",
        0.0,
    ),
    "removal_noise_near": Form(
        "removal_noise_near",
        "is the level in V, and the sigma in um, by which what the removal of projections does "
        "to the static noise goes with what the slab shows of its own flow about the place: "
        "where its mean over that reach is below the level it does less in that ratio",
        (0.0, 0.0),
    ),
    "removal_even": Form(
        "removal_even",
        "is the share of the flow which the removal of projections takes from a slab that "
        "comes back as a soft grey, and the sigma in um of the mean of the slab's own flow by "
        "which that grey goes",
        (0.0, 0.0),
    ),
    "removal_wide": Form(
        "removal_wide",
        "is a share of its mean over a wider reach that a slab from which the device removes "
        "projections loses in the place of the one that the display takes from every slab",
        (0.0, 0.0),
    ),
    "smooth_across": Form(
        "smooth_across",
        "is the blur beyond the beam across the rows of a picture as a share of that along "
        "them",
        1.0,
    ),
    "speckle_across": Form(
        "speckle_across",
        "is how alike the speckle of neighbouring B-scans of a volume is; that of B-scans m "
        "apart is alike by it to the power m squared (0: every B-scan has its own)",
        0.0,
    ),
    "sharpness": Form(
        "sharpness",
        "says how sharply a scan shows its vessels: the share of the flow that is spread over "
        "the places about it, how far that share changes from row to row and over the field, "
        "and how far the flow is spread",
        None,
    ),
}
# The forms that are off unless a preset has them.
OFF_BY_DEFAULT: tuple[str, ...] = tuple(
    name for name, form in FORMS.items() if form.default is not dataclasses.MISSING
)


def forms_of(preset: Preset) -> dict[str, Any]:
    """The forms of a preset in plain values, by the names of ``FORMS`` and in their
    order. What every zone of the noise has for itself stands as a pair for the two."""
    return {name: _held_at(preset, form.place.split(".")) for name, form in FORMS.items()}


def _held_at(part: Any, place: Sequence[str]) -> Any:
    """What a part of a preset holds at a place, in plain values."""
    if not place:
        return dataclasses.asdict(part) if dataclasses.is_dataclass(part) else part
    first, rest = place[0], place[1:]
    if first != "*":
        return _held_at(getattr(part, first), rest)
    return tuple(_held_at(one, rest) for one in part)


# ----------------------------------------------------------------------------
# what a record may hold
# ----------------------------------------------------------------------------
def _settle(record: Any) -> None:
    """Give every field of a new record its value in plain form, or raise a
    ``ValueError`` that names the field.

    A number becomes a ``float`` or an ``int`` as the field is one, whatever kind of number it
    was given as, a list or an array of two values a tuple, and a mapping of slab rules the
    dict of a preset that cannot be changed. Refused are a value of another kind than the
    field holds (text or a truth value for a number, a fraction for a count, a number for a
    pair, a dict for a record), a pair of another length, a number that is not finite, a name
    that is not known (of a surface, of a noise family, of a law of a look, of a rule of the
    looks, of the speckle, of the gain of a scan or of the offset of a row), a number of pairs
    of a look other than 1, 2 or 3, a number below 0 for the inset of a lumen, for the length
    by which the weight of a tail rises, for the growth of a noise scale, for the clusters,
    the rows and the strokes of a noise, for the level at which a local background holds its
    picture, for the wide background, for the reach over which the offset of a row is read,
    for the background of a slab without its projections, for what its grey and its noise go
    by, for the noise beside its flow, for the grey about a foot, for the step of a drift and
    for the number and the step of the seams, for the reach of a removal, for what it does to
    the noise by the slab's own flow, for what comes back of the flow that it takes, for the
    wide background of such a slab and for the blur of a sharpness (``_NOT_BELOW_0``), and a
    number of the other forms that lies outside its range (``_RANGES``, ``_ABOVE_0``).
    """
    owner = type(record).__name__
    for name, kind in _kinds(type(record)).items():
        value = _as_kind(getattr(record, name), kind, name, owner)
        object.__setattr__(record, name, value)


def _check_pairs(
    record: Any, a_record: str, pairs: Mapping[str, tuple[Any, Any, str]]
) -> None:
    """Refuse a record with a pair of numbers of which one lies outside its range.
    ``pairs`` has the two ranges of every field that holds one, and what the two are."""
    for name, (of_first, of_second, takes) in pairs.items():
        first, second = getattr(record, name)
        fits = of_first[0] <= first <= of_first[1] and of_second[0] <= second <= of_second[1]
        if not fits:
            raise ValueError(
                f"Field {name!r} of {a_record} takes {takes}; got {(first, second)!r}."
            )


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
    if name in _ABOVE_0 and not number > 0:
        raise ValueError(
            f"Field {name!r} of a {owner} takes a number above 0; got {value!r}."
        )
    least, most = _RANGES.get(name, (-math.inf, math.inf))
    if not least <= number <= most:
        raise ValueError(
            f"Field {name!r} of a {owner} takes a number from {least:g} to {most:g}; got "
            f"{value!r}."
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
    zone names a surface, and the family of a noise, the law of a look and the rules of the
    looks, of the speckle, of the gain of a scan and of the offset of a row are each one word
    of a list."""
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
    the grain of a picture and not the brightness of its wide vessels. The unit is of a
    wide vessel under free flow, which has no gap: the gaps of thin vessels do not enter
    it.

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
    looks has no unit: the result is infinite. A correlation over a depth below 0, and
    one over more than 500 um where the unit is computed with it, which no acquisition
    takes either, raise ``ValueError``; so do a speckle and a number of looks below 0
    (:func:`looks_gain`).
    """
    out_of_range = ValueError(
        f"Field 'speckle_depth_um' of the preset {preset.name!r} is "
        f"{preset.speckle_depth_um!r}; the unit V of a picture takes 0 to "
        f"{_MOST_SPECKLE_DEPTH_UM:g} um."
    )
    if preset.speckle_depth_um < 0:
        raise out_of_range
    cv = preset.speckle_cv * speckle
    unit = looks_gain(cv, preset.looks_max, preset.look_law, preset.speckle_pairs)
    if preset.speckle_depth_um > 0 and cv > 0 and 0 < preset.looks_max < math.inf:
        if preset.speckle_depth_um > _MOST_SPECKLE_DEPTH_UM:
            raise out_of_range
        unit = _plateau_of_reference_lumen(
            float(cv),
            preset.look_law,
            preset.speckle_pairs,
            preset.looks_rule,
            preset.looks_max,
            preset.speckle_depth_um,
        )
    return unit


def speckle_of_slab(preset: Preset, name: str, speckle: float = 1.0) -> tuple[float, float]:
    """The coefficient of variation of one look in a slab of an acquisition, and what the flow
    of that slab is multiplied by for it.

    ``speckle`` is the speckle setting of the acquisition. In a slab that does not begin at
    the inner surface the speckle is ``speckle_below`` times that of the preset. The largest of
    many looks is then larger too, and the factor takes that back: a wide vessel under free
    flow reads one V in every slab (:func:`plateau_gain`). Where the two slabs have one
    speckle the factor is 1."""
    cv = preset.speckle_cv * speckle
    if preset.speckle_below == 1.0 or preset.slabs[name].top[0] == SURFACES[0]:
        return cv, 1.0
    own = plateau_gain(preset, speckle * preset.speckle_below)
    return cv * preset.speckle_below, plateau_gain(preset, speckle) / own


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


def _no_such_preset(name: Any) -> str:
    """What is said of a name that ``PRESETS`` does not have, and of what is no name: a
    value of another kind is named by its kind, not written out."""
    if not isinstance(name, str):
        return (
            "A preset is named by a text, one of the names of presets.PRESETS; got a "
            f"value of the type {type(name).__name__}. presets.PRESETS has: {list(PRESETS)}."
        )
    return f"Unknown preset {name!r}. presets.PRESETS has: {list(PRESETS)}."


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
        raise ValueError(_no_such_preset(name))
    unknown = sorted(set(changes) - set(_kinds(Preset)))
    if unknown:
        raise ValueError(
            f"Unknown fields of a preset: {unknown}. presets.Preset has: "
            f"{list(_kinds(Preset))}."
        )
    return dataclasses.replace(PRESETS[name], **changes)


def _digested(value: Any) -> Any:
    """A preset, or a part of one, in the plain values of which its digest is made: the
    fields of a record by their names, without a form of ``OFF_BY_DEFAULT`` that has its
    default. So a preset that leaves a form off has the digest that it had before there
    was such a form, and one that holds it has another."""
    if isinstance(value, Mapping):
        return {name: _digested(part) for name, part in value.items()}
    if isinstance(value, tuple):
        return [_digested(part) for part in value]
    if not dataclasses.is_dataclass(value):
        return value
    return {
        field.name: _digested(getattr(value, field.name))
        for field in dataclasses.fields(value)
        if field.name not in OFF_BY_DEFAULT or getattr(value, field.name) != field.default
    }


def digest(preset: Preset) -> str:
    """One text for the state of a preset: SHA-256 of all its fields, forms and numbers,
    written as JSON with sorted keys. A form that is off by default (``OFF_BY_DEFAULT``) is
    written where it has another value than its default, and left out where it has not.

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
    fields = json.dumps(_digested(preset), sort_keys=True)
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
        raise ValueError(_no_such_preset(name))
    return tuple(place for place, entry in EVIDENCE[name].items() if _ALL_SCANS in entry)


def terms(name: str) -> str | None:
    """The notice that the preset ``name`` carries: ``NOTICE`` for a preset of
    ``NONCOMMERCIAL``, None for a preset that carries none.

    The package follows names. A preset that was made of one of ``PRESETS`` and has
    its name carries what that name carries; what is made of one of ``NONCOMMERCIAL``
    under another name (``dataclasses.replace(made, name=...)``) is no preset that the
    package knows, and is its maker's own to mark. ``ValueError`` is raised for a name
    that ``PRESETS`` does not have, and for what is no name.
    """
    if not isinstance(name, str) or name not in PRESETS:
        raise ValueError(_no_such_preset(name))
    return NOTICE if name in NONCOMMERCIAL else None


# ----------------------------------------------------------------------------
# the presets, number by number
# ----------------------------------------------------------------------------
# The presets in their order. Three of them are held in a module of their own, with
# their numbers and their evidence; the numbers of three others follow here. The last but one
# is one of these with some of its numbers set anew, and the last is that one with some of its
# own set anew; both tables stand below the others.
_NAMES = (
    "angiovue_3mm",
    "angiovue_6mm_hd",
    "triton_3mm",
    "triton_6mm",
    "plex_3mm",
    "plex_6mm",
    "plex_3mm_matched",
    "plex_3mm_export",
)
_OWN = ("angiovue_6mm_hd", "plex_3mm", "plex_6mm")
_MATCHED, _MATCHED_FROM = "plex_3mm_matched", "plex_3mm"
_EXPORT = "plex_3mm_export"
_NO_SLAB = object()
_VALUES: dict[str, dict[str, Any]] = {name: {} for name in _OWN}
_SOURCES: dict[str, dict[str, str]] = {name: {} for name in _OWN}


def _row(place: str, values: tuple[Any, ...], evidence: str | tuple[str, ...]) -> None:
    """Enter one number of the presets of this module: its place in a preset, its value
    in each of the three in the order of ``_OWN``, and where the values come from, in
    one text for all three or in one for each. ``_NO_SLAB`` stands where a preset has no
    such slab."""
    sources = (evidence,) * len(_OWN) if isinstance(evidence, str) else evidence
    for name, value, source in zip(_OWN, values, sources, strict=True):
        if place in _VALUES[name]:
            raise ValueError(f"{place!r} of the preset {name!r} is entered twice.")
        if value is not _NO_SLAB:
            _VALUES[name][place] = value
            _SOURCES[name][place] = source


def _all(value: Any) -> tuple[Any, ...]:
    """One value for the three presets."""
    return (value,) * len(_OWN)


def _by_device(angiovue: Any, plex: Any) -> tuple[Any, ...]:
    """One value for the pattern of the AngioVue and one for both of the PLEX Elite."""
    return (angiovue, plex, plex)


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
    of_forms = {
        name: record(kind, f"{name}.")
        for name, kind in (
            ("gaps", Gaps),
            ("uneven", Uneven),
            ("veil", Veil),
            ("sharpness", Sharpness),
        )
        if any(place.startswith(f"{name}.") for place in values)
    }
    return Preset(
        **{place: value for place, value in values.items() if "." not in place},
        **of_forms,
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
_EDMOND = "the Edmond controls (doi:10.17617/3.06MNJD, CC0 1.0)"
_AROMA = "AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"
_AROMA_3MM = f"{_AROMA}, 109 scans of 3 mm graded Good"
_AROMA_6MM = f"{_AROMA}, 95 scans of 6 mm graded Good"
# A raw volume, on which the law of one look can be read as no exported picture shows
# it. The registry entry of its record names the MIT License (DataCite, read on 5
# December 2026). Forms are named after it, and no number of it is a number of a preset.
_RAW_VOLUME = (
    "a raw OCT volume of one research system (Jie et al., figshare 2026, "
    "doi:10.6084/m9.figshare.30334420.v1; preprint bioRxiv 2026, "
    "doi:10.64898/2026.09.30.755749)"
)
# The pictures of each preset on which numbers were fitted before this chain existed:
# the superficial pictures, and the pictures of both slabs.
_SUPERFICIAL = (f"{_EDMOND}, 80 pictures", _AROMA, _AROMA)
_BOTH_SLABS = (f"{_EDMOND}, 80 superficial and 79 deep pictures", _AROMA, _AROMA)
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
_row("name", _OWN, "A: the name of the preset in this package: device and field.")
_row(
    "device",
    _by_device("optovue_rtvue_xr", "zeiss_plex_elite"),
    _by_device(
        _DEVICE.format(device="an Optovue RTVue XR Avanti with AngioVue")
        + f" The real pictures of this pattern, {_EDMOND}, do not name their device: by "
        "their form they are taken for exports of AngioVue HD 6 mm.",
        _DEVICE.format(device="a Zeiss PLEX Elite 9000"),
    ),
)
_row(
    "field_mm",
    (6.0, 3.0, 6.0),
    f"P: the side of the square field of the scan pattern ({_PATTERNS}).",
)
# What the files of the real pictures of plex_3mm have, and what the documents of their
# set print: the three do not agree. An article is cited without brackets: in brackets
# after a name stands the citation of a data set (the README of an OCTA data set lists
# the real sets behind its numbers by that).
_AROMA_PAPER = "Szwarcberg et al. 2026, doi:10.1159/000551126"
_PLEX_3MM_GRID = (
    f"Read on the files of {_AROMA}: the pictures of 79 scans of 3 mm graded Good are "
    "300 x 300 pixels. The record of the set prints 216 x 216 pixels for a scan of 3 "
    f"mm, and the title of Table 4 of its data paper, {_AROMA_PAPER}, 256 x 256"
)
_row(
    "a_scans",
    (400, 300, 500),
    (
        f"P: the A-scans of a B-scan of the scan pattern ({_PATTERNS}); the real "
        "pictures of the pattern have this grid.",
        f"P: the A-scans of a B-scan of the scan pattern ({_PATTERNS}); the real "
        f"pictures of the pattern have this grid. {_PLEX_3MM_GRID}.",
        f"P: the A-scans of a B-scan of the scan pattern ({_PATTERNS}); the real "
        "pictures of the pattern have this grid.",
    ),
)
_row(
    "b_scans",
    (400, 300, 500),
    "P: the B-scans of a volume: the pattern is square, as a_scans has it.",
)
_ANOTHER_GRID = "A device that exports another grid is preset(name, export_pixels=...)."
_row(
    "export_pixels",
    (400, 300, 500),
    (
        f"D: the real pictures of the pattern have the grid of the acquisition. {_ANOTHER_GRID}",
        "D: the real pictures of the pattern have the grid of the acquisition. "
        f"{_PLEX_3MM_GRID}. {_ANOTHER_GRID}",
        f"D: the real pictures of the pattern have the grid of the acquisition. {_ANOTHER_GRID}",
    ),
)
_row(
    "volumes",
    _by_device(2, 1),
    _by_device(
        f"P: two volumes with crossed fast axes are merged ({_PATTERNS}).",
        f"P: one volume ({_PATTERNS}).",
    ),
)
_row(
    "repeats",
    (2, 4, 2),
    (
        *(f"P: the repeats of a B-scan ({_PATTERNS}). Recorded and not read.",) * 2,
        "A: the repeats of PLEX Elite at 6 mm were not found in the publications. "
        "Recorded and not read.",
    ),
)
_row(
    "interscan_ms",
    _by_device(5.0, 3.5),
    (
        "P: about 5 ms between two repeats of a B-scan on AngioVue (Su 2016): taken "
        "for this pattern as for angiovue_3mm, not derived from its 400 A-scans in a "
        "B-scan.",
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
    _by_device(0.0, 1.0),
    _by_device(
        "A: 0 for the ratio algorithm of Optovue: the flow signal does not follow the "
        "reflectance.",
        "A: 1 for the difference algorithm of Zeiss: the flow signal follows the local "
        "reflectance.",
    ),
)
# --- beam and overlap law ----------------------------------------------------
_row(
    "beam_fwhm_um",
    _all(8.6),
    _by_device(
        "P: Su 2016: the beam of an AngioVue on a bench, full width at half maximum.",
        "A: carried from AngioVue (Su 2016: 8.6 um on a bench); the beam of this device "
        "is not published.",
    ),
)
_row(
    "scan_duty",
    _all(0.85),
    "A: the beam travels 0.85 of a pitch during one A-scan; no measurement settles it.",
)
_row(
    "overlap_b",
    (0.4145, 0.55, 0.3335),
    (
        f"D: overlap_b(pitch) at the pitch of 15.0 um: {_SU_LINE}.",
        f"E: start value. Experiment: {_TWO_EYES}, with a speckle of 0.30. Statistic: "
        f"capillary ridges over V: 0.565 and 0.572 against 0.514 in {_AROMA_3MM}. With "
        "the 0.32 of Su 2016 capillaries are brighter still, as on triton_3mm.",
        f"D: overlap_b(pitch) at the pitch of 12.0 um: {_SU_LINE}.",
    ),
)
# --- speckle and looks -------------------------------------------------------
_row(
    "speckle_cv",
    _by_device(0.45, 0.30),
    (
        f"E: start value, carried from angiovue_3mm. Experiment: {_ONE_EYE}. "
        f"Statistic: {_RIDGES}: 0.503, 0.158 and 0.101 against 0.492, 0.164 and 0.086 "
        f"in {_EDMOND}, 80 pictures.",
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
    _by_device(12.0, 8.0),
    _by_device(
        "E: start value. Experiment: the whole chain on one test eye of 6 mm with its "
        "own layer surfaces, saturated flow, three noise seeds, with 8 and with 12 "
        "looks. Statistic: capillary ridges over V and the grain of wide vessels (CV): "
        "0.54 and 0.112 with 8 looks, 0.50 and 0.100 with 12; real 0.492 and 0.086, "
        f"{_EDMOND}, 80 pictures. Why one device should see 8 looks in one pattern and "
        "12 in another is not explained.",
        f"{_EIGHT_LOOKS} Carried from angiovue_3mm.",
    ),
)
_row(
    "speckle_corr",
    (0.15, 0.5, 0.1),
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
_row("speckle_pairs", (1, 3, 1), (_ONE_PAIR, _SIX_PAIRS, _ONE_PAIR))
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
    _by_device(
        f"F: start value. {_TAIL} In this chain the deep picture of a test eye of 6 mm "
        "reads 0.63 V on wide superficial vessels, as the real pictures do.",
        f"F: start value, carried from angiovue_6mm_hd. {_TAIL}",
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
    _by_device(0.55, 0.26),
    (
        f"F: start value, carried from angiovue_3mm. Data: {_ROSE_ALL}. Statistic: "
        f"{_RESIDUE}. {_EARLIER} Not read while the deep slab of this preset has its "
        "removal off.",
        f"F: start value. Data: {_AROMA}. Statistic: {_RESIDUE}. {_EARLIER}",
        f"F: start value, carried from plex_3mm and too small here. Data: {_AROMA}. "
        f"Statistic: {_RESIDUE}: grey 30 on a test eye of 6 mm against 55 in the 95 "
        "scans of 6 mm graded Good.",
    ),
)
_row(
    "smooth_px",
    (0.5, 0.58, 0.42),
    _fitted(
        "the width at half height of capillary ridges and the edge of wide vessels in "
        "the superficial picture"
    ),
)
# --- slabs -------------------------------------------------------------------
# The manual in which the maker of the PLEX Elite 9000 prints the older slab rule of its
# software, for the sister device. The manual of the PLEX Elite 9000 itself was not seen.
_CIRRUS_MANUAL = "CIRRUS HD-OCT User Manual, Models 500, 5000, 2660021159751 Rev. A 2015-08"
_ILM = ("ILM", 0.0)
_ANGIOVUE_CUT, _ANGIOVUE_END = ("IPL_INL", -9.0), ("OPL_ONL", 9.0)
_ZEISS_CUT, _ZEISS_END = ("ZEISS_IPL", 0.0), ("ZEISS_OPL", 0.0)
_CUT = _by_device(
    "P: Lavia 2019: the default of the AngioVue software. The superficial slab ends, "
    "and the deep one begins, 9 um above the border of inner plexiform and inner "
    "nuclear layer; the deep slab ends 9 um below the border of outer plexiform and "
    "outer nuclear layer.",
    "P: the older rule of the Zeiss software, which its maker prints for the sister "
    f"device ({_CIRRUS_MANUAL}, pages 7-25 to 7-28) and which print gives for the PLEX "
    "Elite 9000 under its Review Software v1.6.0.21130, Hong et al. 2020, "
    "doi:10.1111/aos.14327, and under 'v1.7 (Native seg)', Kleerekooper et al. 2020, "
    "doi:10.3389/fneur.2020.604049: the deep slab ends 110 um above the surface fitted "
    "to the pigment epithelium (ZEISS_OPL), and the superficial slab ends, and the deep "
    "one begins, below the inner surface by 70 % of the thickness from the inner "
    "surface to there (ZEISS_IPL). The letter holds for these two numbers, not for "
    "their use on the real pictures behind this preset. Not established: the manual of "
    f"the PLEX Elite 9000 was not seen; the pictures of {_AROMA} are slabs of the cloud "
    "algorithm Macular Density v0.7.3 of the maker, of which print says both, that it "
    "uses this rule, Garg et al. 2022, doi:10.1016/j.xops.2022.100144, and, in an "
    "article with an author of the maker, that it has a multilayer segmentation, "
    "Aweidah et al. 2024, doi:10.3390/jcm13226879; the record of the set gives its slabs "
    "by names of layers ('superficial, from the top of internal limiting membrane to the "
    "bottom of the inner plexiform layer'; 'deep, from the top of inner plexiform layer to "
    "the bottom of outer plexiform layer') and prints neither number of the rule, nor how "
    "those layers are found; and how far the surface fitted to the pigment epithelium "
    "lies above Bruch's membrane is the share that the layer model assumes.",
)
_FROM_THE_TOP = "A: not read: no vessel lies above a slab that begins at the inner surface."
_row("slabs.superficial.top", _all(_ILM), _CUT)
_row("slabs.superficial.bottom", _by_device(_ANGIOVUE_CUT, _ZEISS_CUT), _CUT)
_row("slabs.superficial.removal", _all(False), _FROM_THE_TOP)
_row(
    "slabs.superficial.gain",
    _all(1.0),
    "A: 1 by definition: V is the plateau of wide vessels of the superficial picture.",
)
_row("slabs.deep.top", _by_device(_ANGIOVUE_CUT, _ZEISS_CUT), _CUT)
_row("slabs.deep.bottom", _by_device(_ANGIOVUE_END, _ZEISS_END), _CUT)
_row(
    "slabs.deep.removal",
    _by_device(False, True),
    _by_device(
        "A: off: the only real pictures of this pattern and slab, the deep pictures of "
        f"{_EDMOND}, were exported without removal of projections. preset() with the "
        "rule replaced gives the other.",
        f"P: on: the record of {_AROMA} gives its deep picture with the projections "
        "removed.",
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
_row(
    "slabs.deep.gain",
    _by_device(1.25, 1.0),
    _by_device(
        f"E: start value, carried from angiovue_3mm. {_GAIN_DATA}Where the deep slab is "
        "the brighter, the deep picture is 1.20 to 1.28 times the picture of both "
        f"complexes; the two gains give 1.25 / 1.05 = 1.19.{_GAIN_FIT}",
        "E: start value. Experiment: an earlier form of the chain with a gain of 1 on "
        "three test networks at 3 mm. Statistic: the capillary ridges of the deep "
        f"picture over V: 0.395, 0.414 and 0.413 against 0.382 in {_AROMA_3MM}.",
    ),
)
_row("slabs.all.top", _all(_ILM), _CUT)
_row("slabs.all.bottom", _by_device(_ANGIOVUE_END, _ZEISS_END), _CUT)
_row("slabs.all.removal", _all(False), _FROM_THE_TOP)
_row(
    "slabs.all.gain",
    _by_device(1.05, 1.0),
    _by_device(
        f"E: start value, carried from angiovue_3mm. {_GAIN_DATA}Where the superficial "
        "slab is the brighter, the picture of both complexes is 1.02 to 1.08 times the "
        "superficial picture, more at higher grey levels, which one gain cannot "
        f"be.{_GAIN_FIT}",
        "A: start value: 1, as the gains of its two slabs. No real picture of this slab "
        f"was measured; {_AROMA} exports the whole retina instead.",
    ),
)
_WHOLE_RETINA_BEGINS = (
    f"P: the slab of the whole retina begins at the inner surface: the record of {_AROMA} "
    "has its slab of the retina from the top of the internal limiting membrane."
)
_WHOLE_RETINA_ENDS = (
    "A: assumed: the surface fitted to the pigment epithelium. No page that was seen "
    f"ends the slab there: the record of {_AROMA} has its slab of the retina reach to "
    "the bottom of Bruch's membrane minus 41 microns, and the older preset of the maker "
    "ends its slab of the whole retina 70 um above the surface fitted to the pigment "
    f"epithelium ({_CIRRUS_MANUAL}, page 7-27)."
)
_row("slabs.retina.top", (_NO_SLAB, _ILM, _ILM), _WHOLE_RETINA_BEGINS)
_row("slabs.retina.bottom", (_NO_SLAB, ("RPE", 0.0), ("RPE", 0.0)), _WHOLE_RETINA_ENDS)
_row("slabs.retina.removal", (_NO_SLAB, False, False), _FROM_THE_TOP)
_row(
    "slabs.retina.gain",
    (_NO_SLAB, 1.0, 1.0),
    "A: 1, as the gains of the other slabs of this device; not fitted.",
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
    """The entries of a number of the noise of one zone, for the three presets."""
    statistic = _ZONE_STATISTIC.format(slab=slab)
    return tuple(
        f"F: start value. Data: {data}. Statistic: {statistic}. {_ZONE_NOTE}"
        + (_WITH_BACKGROUND if name == "plex_3mm" else "")
        for name, data in zip(_OWN, _BOTH_SLABS)
    )


def _zone_growth(nominal_um: int, grows: tuple[bool, ...]) -> tuple[str, ...]:
    """The entries of the growth of K with the thickness of a zone, for the three
    presets: it follows from the fit of the other numbers of the zone."""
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
    _by_device(_ANGIOVUE_CUT, _ZEISS_CUT),
    _ZONE_BOUND.format(slab="superficial"),
)
_row("noise.0.family", _by_device("laplace", "normal"), _zone("superficial"))
_row("noise.0.scale", (0.0422, 0.0549, 0.124), _zone("superficial"))
_row("noise.0.offset", (0.0, 0.1333, 0.2878), _zone("superficial"))
_row("noise.0.cells_min", _by_device(1.19, 1.0), _zone("superficial"))
_row("noise.0.cells_per_um", _by_device(0.053, 0.0), _zone_growth(102, (True, False, False)))
_row("noise.0.corr_fast_px", (0.75, 0.85, 0.4), _zone("superficial"))
_row("noise.0.corr_slow_px", (0.75, 0.6, 0.3), _zone("superficial"))
_ONE_SCALE = (
    "A: 0: off. The scale of the noise of this zone is one number at every thickness of "
    "the zone. A scale that grows with the tissue is an option of the record, and no law "
    "of the instrument."
)
_row("noise.0.scale_per_um", _all(0.0), _ONE_SCALE)
_row("noise.1.top", _by_device(_ANGIOVUE_CUT, _ZEISS_CUT), _ZONE_BOUND.format(slab="deep"))
_row("noise.1.bottom", _by_device(_ANGIOVUE_END, _ZEISS_END), _ZONE_BOUND.format(slab="deep"))
_row("noise.1.family", _by_device("laplace", "normal"), _zone("deep"))
_row("noise.1.scale", (0.0571, 0.0413, 0.0902), _zone("deep"))
_row("noise.1.offset", (0.0, 0.0776, 0.2016), _zone("deep"))
_row("noise.1.cells_min", _by_device(4.32, 1.0), _zone("deep"))
_row("noise.1.cells_per_um", _by_device(0.038, 0.0), _zone_growth(88, (True, False, False)))
_row("noise.1.corr_fast_px", (0.7, 0.7, 0.4), _zone("deep"))
_row("noise.1.corr_slow_px", (0.7, 0.5, 0.3), _zone("deep"))
_row("noise.1.scale_per_um", _all(0.0), _ONE_SCALE)
# --- residual motion ---------------------------------------------------------
_DETECTOR = "counted with the line detector of the measures"
_LINES = "the line events per picture along rows"
# The line events per picture in the real pictures of each preset, along rows and along
# columns, and how many of them are bright lines, dark lines and breaks.
_REAL_LINES = (
    f"{_EDMOND}, 80 pictures: 0.34 along rows (bright 0.17, dark 0.05, breaks 0.12) "
    "and 0.51 along columns (0.30, 0.00, 0.21)",
    f"{_AROMA_3MM}: 0.58 along rows (bright 0.00, dark 0.00, breaks 0.58) and 0.06 "
    "along columns",
    f"{_AROMA_6MM}: 0.54 along rows (bright 0.00, dark 0.00, breaks 0.54) and none "
    "along columns",
)
_row(
    "motion.event_rate",
    (0.45, 0.95, 0.9),
    (
        "E: start value of an earlier form of the chain, not run in this one. Data: "
        f"{_REAL_LINES[0]}. Statistic: {_LINES}.",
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
_row(
    "motion.strip_rate",
    _by_device((0.11, 0.20), (0.0, 0.0)),
    _by_device(
        f"E: start value, not run. Data: {_EDMOND}, 80 pictures. Statistic: breaks per "
        "picture, 0.12 along rows and 0.21 along columns, times the rates over the "
        "breaks found on angiovue_3mm.",
        "A: no strips: with one volume a strip would be an event without a line.",
    ),
)
_RUN_BEFORE = " Run at this value in an earlier form of the chain."
_SHARES = tuple(
    f"E: start value. Data: {real}. Statistic: {_LINES}, by their kind.{note}"
    for real, note in zip(_REAL_LINES, ("", _RUN_BEFORE, ""))
)
_row("motion.bright_share", _by_device(0.5, 0.0), _SHARES)
_row("motion.dark_share", _by_device(0.05, 0.0), _SHARES)
_NOT_READ = "A: not read while {share} is 0; holds the values of angiovue_3mm."
_row(
    "motion.bright_strength",
    _all((0.3, 0.9)),
    _by_device(
        "A: the share of the way to free flow by which a bright line raises a row.",
        _NOT_READ.format(share="bright_share"),
    ),
)
_row(
    "motion.dark_gain",
    _all((0.6, 0.9)),
    _by_device("A: the gain of a dark line.", _NOT_READ.format(share="dark_share")),
)
_row(
    "motion.offset_um",
    _all(30.0),
    "A: the largest offset of the eye in an event, along each axis. The line detector "
    "finds a break from 2 pixels on.",
)
_row("motion.hold_lines", _all((2, 11)), "A: the B-scans for which an offset is held.")
_NO_RAISES = "A: start value: 0, no small raises of single rows on this device."
_row("motion.raise_share", _all(0.0), _NO_RAISES)
_row("motion.raise_mean", _all(0.0), _NO_RAISES)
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
    (0.0, 0.0, 0.045),
    (
        "A: start value: 0, the zero of the signal.",
        f"E: start value: 0 with the local background. {_LOCAL_BACKGROUND}",
        f"F: start value. Data: {_AROMA}, scans of 6 mm. Statistic: the share of black "
        f"pixels between the vessels. {_EARLIER}",
    ),
)
_WHITE_BY_PLATEAU = (
    "F: start value. Data: {data}. Statistic: the grey level of the plateau of wide "
    "vessels in the superficial picture. {earlier} In this chain the plateau of a test "
    "eye stands at grey {rendered}, in the real pictures at {real}."
)
_row(
    "display.white",
    (1.36, 1.08, 1.55),
    (
        _WHITE_BY_PLATEAU.format(
            data=f"{_EDMOND}, 80 pictures", earlier=_EARLIER, rendered=184, real=189
        ),
        "E: start value. Experiment: an earlier form of the chain on three test networks "
        "at 3 mm. Statistic: the white that puts the 99th percentile of the superficial "
        f"picture at its real grey level; real: {_AROMA}, scans of 3 mm.",
        _WHITE_BY_PLATEAU.format(
            data=f"{_AROMA}, scans of 6 mm", earlier=_EARLIER, rendered=158, real=171
        ),
    ),
)
_row(
    "display.white_percentile",
    _all(None),
    "A: none: the white of this preset is one level for every picture (white).",
)
_row(
    "display.white_grey",
    _all(255),
    "A: not read while white_percentile is None; 255 is the grey level at which white "
    "is shown.",
)
_row(
    "display.gamma",
    _all(1.0),
    "A: a straight display; nothing in the real pictures settles a bend.",
)
_row(
    "display.levels",
    _by_device(84, 256),
    _by_device(
        f"F: Data: {_EDMOND}. Statistic: the number of grey levels that the pictures use.",
        "A: every grey level of an 8-bit picture.",
    ),
)
_row("display.jpeg_quality", _all(None), "A: none: no JPEG step.")
_row(
    "display.local_background",
    ((0.0, 0.0), (0.35, 60.0), (0.0, 0.0)),
    (
        "A: start value: none on this device.",
        f"E: start value. {_LOCAL_BACKGROUND}",
        f"E: start value: none. Data: {_AROMA}, scans graded Good. Statistic: the "
        "share of black pixels of the picture, 3.5 % at 6 mm against 20 % at 3 mm; and "
        "the plateau of wide vessels against their width, which falls by 0.015 V per "
        "10 um at 6 mm, as a local background makes it fall: a fit is expected to end "
        "above 0.",
    ),
)
_row(
    "display.row_offset_removal",
    (0.0, 0.65, 0.9),
    _by_device(
        "A: start value: none on this device.",
        f"F: start value. Data: {_AROMA}. Statistic: the share of the variance of the "
        f"picture that lies in whole rows: 0.0003 at 3 mm and 0.0000 at 6 mm. {_EARLIER}",
    ),
)
_PLATEAU_SPREAD = (
    "Statistic: the plateau of wide vessels between the pictures of the device, as the "
    "standard deviation of its logarithm"
)
_row(
    "display_gain_sd",
    _by_device(0.034, 0.063),
    _by_device(
        f"F: carried from angiovue_3mm. Data: {_ROSE_ALL}. {_PLATEAU_SPREAD}: 0.034.",
        f"F: Data: {_AROMA}. {_PLATEAU_SPREAD}: 0.063.",
    ),
)

# ----------------------------------------------------------------------------
# the preset that is plex_3mm with some of its numbers set anew
# ----------------------------------------------------------------------------
# What plex_3mm_matched has in the place of a number of plex_3mm, and the forms that it
# holds and plex_3mm does not, by their places. This is the one table of its numbers:
# every other number of it is that of plex_3mm. They are numbers of the four searches that
# the entries below name, to three digits, but for those that no search looked for (the soft
# edge of the gaps, the offsets of rows and what is left of a tail), for the clusters and the
# rows of the inner noise, which counts set, for the likeness of the speckle of neighbouring
# A-scans and the numbers that go with a brightness of its own for every small vessel, which
# readers chose, for the place at which the two slabs meet and for the drift of the eye.
# Four of its places are one number: where the superficial slab ends the deep one begins, and
# the two noise zones meet there.
_SET_ANEW: dict[str, Any] = {
    "beam_fwhm_um": 12.3,
    "overlap_b": 0.7,
    "speckle_cv": 0.395,
    "speckle_corr": 0.7,
    "looks_max": 12.0,
    "tail_by_calibre_um": 92.3,
    "removal_residue": 0.0,
    "removal_loss": 0.683,
    "removal_near": (0.0952, 94.8),
    "removal_noise": (0.1, 3.16),
    "removal_background": (0.831, 11.7),
    "foot_grey": (0.0095, 90.0),
    "noise_beside_flow": (3.17, 37.4),
    "speckle_rule": "beam",
    "speckle_below": 1.38,
    "removal_haze": (0.0272, 40.1),
    "uneven.capillaries": (0.1, 2.3),
    "uneven.venules": (0.3, 1.5),
    "uneven.along_um": 130.0,
    "uneven.patches": (0.55, 300.0),
    "veil.level": 0.035,
    "veil.patches_um": 350.0,
    "veil.begins": 0.35,
    "veil.reach_um": 200.0,
    "veil.lumen": 0.28,
    "veil.grain": 0.6,
    "smooth_px": 0.571,
    "slabs.superficial.bottom": ("ZEISS_IPL", -16.0),
    "slabs.deep.top": ("ZEISS_IPL", -16.0),
    "slabs.deep.gain": 2.6,
    "noise.0.bottom": ("ZEISS_IPL", -16.0),
    "noise.0.scale": 0.0153,
    "noise.0.offset": 0.0239,
    "noise.0.corr_fast_px": 0.757,
    "noise.0.corr_slow_px": 0.596,
    "noise.0.clusters": (0.03, 54.0),
    "noise.0.rows": 0.09,
    "noise.0.thin_power": 0.192,
    "noise.1.top": ("ZEISS_IPL", -16.0),
    "noise.1.scale": 0.0123,
    "noise.1.offset": 0.0174,
    "noise.1.corr_fast_px": 0.6,
    "noise.1.corr_slow_px": 0.42,
    "noise.1.clusters": (0.0272, 82.9),
    "noise.1.strokes_px": (0.764, 0.066),
    "noise.1.skew": 0.6,
    "motion.drift_um": 1.7,
    "motion.drift_even": 0.0,
    "motion.drift_back": 0.02,
    "display.black": 0.0034,
    "display.white": 0.292,
    "display.gamma": 0.644,
    "display.local_background": (0.711, 12.1),
    "display.row_offset_removal": 0.0,
    "display.background_most": 0.8,
    "display.background_wide": (0.095, 143.0),
    "gaps.looks": 0.4,
    "gaps.power": 1.63,
    "gaps.left": 0.0293,
    "gaps.soft": 0.6,
    "gaps.width_px": 0.965,
    "display_gain_sd": 0.377,
}
# The published pictures against which the search held its own, with what is needed to
# cite them. The names are those by which the README of a data set finds the citation.
_PUBLISHED = (
    "the pictures of Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, "
    "Kawai et al. 2021 and Zheng et al. 2026 (Scientific Reports, "
    "doi:10.1038/s41598-019-57034-1; PLOS ONE 15, no. 9, e0233871, "
    "doi:10.1371/journal.pone.0233871; PLOS ONE 15, no. 3, e0230260, "
    "doi:10.1371/journal.pone.0230260; TVST 10, no. 13, 16, doi:10.1167/tvst.10.13.16; "
    "IOVS 67, no. 10, 16, doi:10.1167/iovs.67.10.16; each published under CC BY 4.0)"
)
_NUMBERS_ALONE = "numbers of those pictures alone, and no picture of them, are in the package"
_BY_THE_SEARCH = (
    "Experiment: a search over the settings of bed and camera together, on pictures of the "
    f"superficial slab. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. Statistic: the greys, the "
    "correlation of the greys, the grain of the dark centre, the brightness along single "
    "capillaries and the lines beside the dark centre of five published pictures of PLEX "
    "Elite 9000 at 3 x 3 mm."
)
_BY_THE_DEEP_SEARCH = (
    "Experiment: a search over the settings of bed and camera together, on pictures of the "
    f"deep slab. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. Statistic: some 250 numbers of the "
    "greys, of the texture between 0.026 and 0.16 mm, of the grain of the dark centre and "
    "its directions, of the brightness and the lines by their distance from the rim of that "
    "centre and of the ground between the vessels, also against the superficial picture, of "
    "four published pairs of pictures of PLEX Elite 9000 at 3 x 3 mm, the superficial and "
    "the deep one of one scan each, from these articles but that of Kawai et al."
)
# The two later searches, over the camera alone: they went over finished scans, of which every
# step before the noise was kept, the one of nine eyes and the other of four of them.
_OF_THE_PAIRS_WITH = (
    "the pairs of pictures, the superficial and the deep one of one scan each, of Sacconi et "
    "al. 2020, Singer et al. 2020, Terheyden et al. 2020 and Zheng et al. 2026"
)
_BY_THE_UPPER_CAMERA = (
    "Experiment: a search over the noise of the inner zone and the display alone, on scans "
    "of the superficial slab of nine eyes of the model with side trees. "
    f"Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: {_NUMBERS_ALONE}. Statistic: the "
    "brightness and the grain of the dark centre of the superficial picture by the distance "
    "from its rim, how alike neighbouring pixels are there, the ground beside wide vessels, "
    "the spectrum of the tissue along and across the rows, the level and the percentiles of "
    "the greys, the lines by their brightness, the share of the variance by wavelength, how "
    "the bright branches fill the field, the waves of the ground between them and the "
    "clusters of the grain, 133 numbers, each as the difference of the means over the spread "
    "of the four pictures."
)
_BY_THE_DEEP_CAMERA = (
    "Experiment: a search over what the removal of projections does to the deep slab, over "
    "the noise of the outer zone and over the background and the speckle of that slab, on "
    "scans of four of nine eyes of the model with side trees. It began from the numbers that "
    "this preset had before, which had been looked for in the same way on eyes with another "
    "deep bed, and went on by steps along the linear answer of the pictures to the numbers "
    f"together. Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: {_NUMBERS_ALONE}. "
    "Statistic: some 500 numbers, each as the difference of the means over the spread of the "
    "four pairs: the greys of the deep picture by the distance from the rim of its dark "
    "centre and by the brightness of the superficial picture at the same place, how the fine "
    "structure of the one goes with that of the other, the share of black and the brightest "
    "greys within the dark centre, its grain, how long and how wide that is and how it hangs "
    "together, the share of the variance by wavelength, the lines by their brightness and "
    "one by one, the shapes of what is brighter than a rank of the greys, and the greys far "
    "from the fovea; and in the search also how the ground between the vessels goes with the "
    "superficial picture and how evenly a line goes on. On all nine eyes the distance by the "
    "500 numbers is 0.87 of those spreads, where the numbers that this preset had before give "
    "1.13 on the same scans. Those numbers and the deep bed of before gave 0.81 together, and "
    "readers, AI vision models, called none of 24 of their pictures real and 7 of 24 of those "
    "of this camera with the deep bed of 27 December, where both lay beside published ones "
    "(docs/validation.md, 7.9): the distance chooses the camera of a bed and does not say how "
    "real a picture looks."
)
# What was done for a number that one count set: no search looked for it.
_BY_A_COUNT = (
    "Experiment: one count on pictures of nine eyes of the model with side trees, with this "
    f"rule and without it, and no search. Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: "
    f"{_NUMBERS_ALONE}. Statistic: that number of the grain within the dark centre."
)
# What readers did who chose a number: the words before and behind what they were shown.
_READERS = (
    "Experiment: four AI vision models put versions of the {slab} picture of each of three "
    "eyes of the model, which differ in {what}, in the order of their likeness to published "
    f"pictures of that slab, made outside this package. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. "
    "Statistic: {found}."
)


# And what more of them did, on more eyes, who chose the numbers of the deep slab that go with
# a brightness of its own for every small vessel.
_EIGHT_READERS = (
    "Experiment: eight AI vision models put versions of the deep picture of each of six eyes "
    "of the model with side trees, 48 orders a comparison, in the order of their likeness to "
    "published pictures of that slab, made outside this package while the deep bed was still "
    f"changed from comparison to comparison (docs/validation.md, 7.9). Data: {_PUBLISHED}, of "
    f"which {_OF_THE_PAIRS_WITH}: {_NUMBERS_ALONE}. Statistic: {{found}}."
)


def _by_readers(slab: str, what: str, found: str) -> str:
    """The end of an entry of a number that readers chose: what they put in order, beside
    which pictures, and what they put before what."""
    return _READERS.format(slab=slab, what=what, found=found)


def _by_eight_readers(found: str) -> str:
    """The end of an entry of a number that eight readers chose on deep pictures: what they
    put before what."""
    return _EIGHT_READERS.format(found=found)


# The one place of the table whose number is of the search over bed and camera on deep
# pictures, and the places of the two searches over the camera alone.
_OF_THE_DEEP_SEARCH = ("looks_max",)
_OF_A_COUNT = ("noise.0.clusters", "noise.0.rows")
_OF_THE_UPPER_CAMERA = (
    "noise.0.scale",
    "noise.0.offset",
    "noise.0.corr_fast_px",
    "noise.0.corr_slow_px",
    "noise.0.clusters",
    "noise.0.rows",
    "noise.0.thin_power",
    "display.black",
    "display.white",
    "display.gamma",
    "display.local_background",
    "display.background_most",
    "display.background_wide",
)
# The numbers of the speckle that readers chose. The two were found apart: along a row the
# speckle was much more alike than across the rows.
_ALIKE = _by_readers(
    "superficial",
    "how alike the speckle of neighbouring A-scans is, along the rows and across them",
    "0.7 for both came before the numbers of the search, 0.857 and 0.511, in ten of twelve "
    "orders and, in a second round, in nine of twelve. What asked for it was counted on deep "
    "pictures: stretches of 0.06 mm that are brighter than 2.2 times the mean of the "
    "picture, a mm^2, are 1.31 times as many along the rows as in the other directions in "
    "four published pictures, 1.7 times with the numbers of the search and 1.38 with 0.6 for "
    "both",
)
_OF_THE_SPECKLE = {
    "speckle_corr": (
        "E: start value. How alike the speckle of neighbouring A-scans of a row is, set anew "
        "together with the constant by which it is alike across the rows (overlap_b), so "
        f"that a picture has fewer bright bars along its rows. {_ALIKE}"
    ),
    "overlap_b": (
        "E: start value. The constant of the overlap law, by which the speckle of "
        "neighbouring rows is alike, set anew together with its likeness along a row "
        f"(speckle_corr), so that a picture has fewer bright bars along its rows. {_ALIKE}"
    ),
}
# The numbers of the noise of the inner zone and of the display, and what asks for them.
_THE_COURSE = (
    "In the published pictures the grain of the dark centre is fainter beside its rim than "
    "in its middle: its mean over that of the tissue is 0.11, 0.13, 0.17, 0.18 and 0.22 "
    "within 40 um of the rim, at 40 to 80, 80 to 130, 130 to 190 and 190 to 260 um. With a "
    "noise that grew with the tissue of the zone, which is thinnest in the middle of the "
    "fovea, and a wide background of 82 um nine eyes of the model went the other way, 0.20, "
    "0.22, 0.21, 0.19 and 0.18; the nine eyes have 0.12, 0.16, 0.19, 0.21 and 0.23. "
)
_THE_GREYS = (
    "What asks for it are the greys of the superficial picture as they are, farther than 0.3 "
    "mm from the rim of its dark centre: their median is 0.83 (0.77 to 0.86) of their mean "
    "in the four pictures, 0.62 (0.60 to 0.65) in nine eyes of the model with the display "
    "that this preset had before and 0.82 (0.79 to 0.84) in the nine eyes, and the lines of "
    "1.3 to 1.8 times the mean have 7.4 (6.7 to 7.8), 5.5 (4.8 to 6.0) and 7.3 (6.6 to 7.7) "
    "mm per mm^2. "
)
_THE_CLUSTERS = (
    "The share of the variance of the static noise of the zone that belongs to a part which "
    "is smooth, and the sigma of that, um. The noise at one place keeps its law, and the "
    "grain of a dark centre comes in clusters. What asks for it is by how much the share of "
    "black within the dark centre goes from window to window of 160 um (the standard "
    "deviation): "
)
_OF_THE_UPPER_NUMBERS = {
    "display.white": f"The white of the display, V, for every slab. {_THE_GREYS}",
    "display.black": f"The black of the display, V, for every slab. {_THE_GREYS}",
    "display.gamma": f"The exponent of the display, for every slab. {_THE_GREYS}",
    "display.local_background": (
        "The share of its mean under a narrow Gaussian that the superficial slab loses, and "
        f"the sigma of that, um. {_THE_GREYS}"
    ),
    "noise.0.scale": f"The scale of the static noise of the inner zone, V. {_THE_COURSE}",
    "noise.0.offset": f"The offset of the static noise of the inner zone, V. {_THE_COURSE}",
    "noise.0.thin_power": (
        "By which power of the tissue that the zone holds at a place its static noise is "
        "fainter there, 1 at 100 um. The tissue is thinnest in the middle of the fovea. That "
        "the grain of the device goes with the tissue is assumed, and what in it does that "
        "was not "
        f"measured. {_THE_COURSE}"
    ),
    "noise.0.clusters": (
        f"{_THE_CLUSTERS}0.044 (0.027 to 0.068) in the four superficial pictures, 0.023 in "
        "nine eyes of the model without it and 0.028 in the nine eyes. Both numbers were set "
        "by the same count on the deep pictures, and the search over the camera held them. "
    ),
    "noise.0.rows": (
        "The share of the variance of that field which all A-scans of a row have in common, "
        "so that faint lines run along the B-scans. What asks for it is one count: of the "
        "variance of the greys 90 um and more inside the rim of the dark centre of the "
        "superficial picture the variance of the means of its rows is 0.12 (0.09 to 0.16) in "
        "the four pictures, 0.06 in nine eyes of the model without it and 0.11 (0.08 to "
        "0.14) in the nine eyes. Readers, AI vision models, had named a grain without "
        "direction as a mark of the simulated picture. "
    ),
    "display.background_wide": (
        "The share of its mean over a wide reach that every slab loses, and the sigma of that, "
        f"um: it makes the picture darker on both sides of the rim of a dark centre. {_THE_COURSE}"
    ),
}
# What was counted on the pairs of published pictures, the superficial and the deep one of one
# scan each, for what the removal of projections does to the deep slab, for the noise of that
# slab and for the grey about the feet of its venules, and what nine eyes of the model give
# beside it: the pictures of the version of the package in which this preset has the numbers
# of the table for the first time. Where an entry says what a rule does, it was taken away by
# itself on the same scans.
_OF_THE_DEEP_CAMERA = {
    "removal_loss": (
        "The share of its flow that the deep slab loses where the superficial one shows the "
        "plateau of a wide vessel, and in proportion to what that one shows elsewhere. What "
        "asks for it is the 97th percentile of the deep picture over its mean, at the places "
        "at which the superficial one has one of seven steps of its brightness, from below "
        "0.05 of its 99.5th percentile to above 0.8 of it: 4.13, 3.93, 3.75, 3.60, 3.46, "
        "3.24 and 2.65 in the mean of the four pairs, and 4.13, 3.90, 3.77, 3.61, 3.45, 3.22 "
        "and 2.84 in that of the nine eyes. Without a loss it rises from step to step. It is "
        "what pictures of one device show, and no finding on what the device does: that it "
        "subtracts a share of the slab above, that a vessel shades what lies under it or "
        "that its removal rejects what it cannot tell from a tail would each look so, and "
        "which of them it is has not been measured. "
    ),
    "removal_near": (
        "The level, V, and the sigma, um, by which what the deep slab has under the vessels "
        "above, a haze (removal_haze) or a copy of them (removal_grey), goes with the flow that "
        "this slab itself shows about the place. The vessels of the superficial slab reach "
        "farther into the avascular zone than those of the deep one. What asks for the rule "
        "is the share of black pixels of the deep picture within its dark centre where the "
        "superficial one has vessels already: 0.44 in the mean of the four pairs, 0.29 in "
        "the nine eyes if the haze, and a grey copy of these vessels that the preset had then "
        "(removal_grey), do not fade, and 0.43 as they do. "
    ),
    "removal_noise": (
        "The level, V, that the static noise of the deep slab loses under a wide vessel "
        "above, and the share by which it is multiplied beside 1 before that. On the scans "
        "of the search, with every other number as it is, the distance of the nine eyes from "
        "the pairs, in units of the spread between the pairs, is 0.87 with this rule, 1.02 "
        "without it and 1.33 with the level alone. "
    ),
    "noise_beside_flow": (
        "By how much, per V of the flow that the deep slab shows about the place, what the "
        "removal leaves of its static noise is the stronger, and the sigma, um, under which "
        "that flow is taken. The superficial slab shows vessels over nearly all of the field "
        "outside the dark centre, so that the removal takes a level from the noise nearly "
        "everywhere there and the ground between the capillaries turns black. What asks for "
        "the rule is that ground: its median over the mean of the picture is 0.18 (0.14 to "
        "0.20) in the four deep pictures, 0.15 in the nine eyes without the rule and 0.17 "
        "(0.12 to 0.20) with it. The haze (removal_haze) fills the same ground, and beside it "
        "the distance of the entries of this search hardly asks for the rule any more (0.88 "
        "without it for 0.87). That tissue is noisier where blood flows beside it is "
        "assumed. "
    ),
    "removal_background": (
        "The share of its mean under a Gaussian that the deep slab loses once the "
        "projections are removed, and the sigma of that, um, in the place of the narrow "
        "background that the display takes from every slab (display.local_background). On "
        "the scans of the search, with every other number as it is, the 97th percentile of "
        "the greys within 0.3 mm outside the dark centre is 3.42 times the mean of the "
        "tissue with the narrow background of the superficial slab, 3.81 times with this one "
        "and 3.73 times in the published pictures. That a device treats its slabs "
        "differently is assumed. "
    ),
    "tail_by_calibre_um": (
        "How fast the weight of the tail of a vessel, and with it the grey copy of the vessel "
        "that the preset had when the number was looked for (removal_grey), rises with its "
        "calibre, um. What asks for it is how alike the "
        "fine structure of the two pictures is in the dark centre of the deep one, as the "
        "correlation of their greys between two blurs, where the superficial one shows "
        "vessels: 0.05 (-0.02 to 0.09) in the four pairs and 0.03 (-0.04 to 0.07) in the "
        "nine eyes. By which law it goes with the calibre, and with which length, these "
        "pictures do not tell; and since what the removal leaves goes with what the slab shows "
        "as well (removal_near), they hardly ask for the rule any more. "
    ),
    "removal_residue": (
        "Nothing is left of the tails of the vessels above. A search had returned 0.112. "
        "What is left of a tail where it lies above the noise has no speckle beside it, and "
        "stands in the dark centre as thin smooth lines, which readers, AI vision models, of "
        "two blind tests named as a mark of the simulated pictures; the published ones have "
        "grain alone there. The later search held this number at 0. "
    ),
    "noise.1.scale": (
        "The scale of the static noise of the outer zone, V. What asks for it is the grain "
        "of the dark centre of the deep picture over the mean of the tissue: 0.124 (0.102 to "
        "0.138) in the four pairs and 0.125 (0.104 to 0.142) in the mean of the nine eyes. "
    ),
    "noise.1.offset": (
        "The offset of the static noise of the outer zone, V. It is 1.4 times the scale, and "
        "a noise that leans to bright values as this one does (skew) goes no farther than 1.5 "
        "of the scale below it: so next to nothing of this noise is cut off at 0, and the "
        "black of a picture comes from the background that the slab loses. What asks for it is "
        "the grey "
        "of the dark centre of the deep picture over the mean of the tissue: 0.187 (0.153 to "
        "0.231) in the four pairs and 0.182 (0.156 to 0.213) in the mean of the nine eyes. "
    ),
    "noise.1.clusters": (
        f"{_THE_CLUSTERS}0.053 (0.043 to 0.074) in the four pairs, 0.029 in the nine eyes "
        "without it and 0.051 with it. "
    ),
    "noise.1.strokes_px": (
        "The sigmas, pixels, along a short line and across it, of the means of which the "
        "random field of the outer zone is the largest over twelve directions of the line. "
        "What asks for it is that the grain of the dark centre of the deep picture is made "
        "of short strokes: of what is brighter there than the 70th, the 80th and the 90th "
        "percentile of the greys the pieces are 1.83, 1.79 and 1.73 times as long as they "
        "are wide in the mean of the four pictures, 1.78, 1.77 and 1.67 times in the nine "
        "eyes and 1.70, 1.62 and 1.53 times in the same eyes with round grains, as this noise "
        "had them once, which eight of eight readers, AI vision models, who "
        "called a deep picture of the model simulated had named. On the scans of the search "
        "the distance of the nine eyes from the pairs is 1.78 without the rule. What in the "
        "device draws its grain out has not been measured. "
    ),
    "foot_grey": (
        "The level, V, and the sigma, um, of a soft grey about every place at which a venule "
        "between the beds comes down into the deep slab, which stands for the haze of the "
        "capillaries that gather there and are finer than an A-scan. What asks for it is the "
        "grey between the vessels at the ten places of a deep picture at which lines gather "
        "most, over that of the field: 1.57, 1.36 and 1.11 within 40 um, at 40 to 80 and at "
        "80 to 120 um in the mean of the four pairs, 1.42, 1.24 and 1.04 in that of the nine "
        "eyes without it and 1.65, 1.42 and 1.15 with it. The later search held the sigma. "
    ),
    "speckle_below": (
        "How many times the speckle of a look is as strong in the deep slab as in the "
        "superficial one. What asks for it is how far a line of the deep picture goes on: of "
        "the lines 1.2 times as bright as the mean of the tissue 0.48 (0.45 to 0.49) of the "
        "length lies in connected pieces of more than 0.6 mm in the four pictures, 0.57 (0.50 "
        "to 0.63) in the nine eyes with one speckle for both slabs and 0.50 (0.42 to 0.58) "
        "with this one. That less light comes back from a deeper slab, so that its speckle is "
        "the stronger, is assumed; a stronger speckle can stand for vessels that change along "
        "their way as well, as some of the deep bed do (deep_sway_sd of the beds). "
    ),
    "removal_haze": (
        "The level, V, and the sigma, um, of a soft grey in the deep slab about the places "
        "where the superficial one shows vessels, which fades with the flow that the deep "
        "slab shows about the place as the copy of the vessels does (removal_near). What asks "
        "for it is the ground between the vessels of the deep picture. Its local 30th "
        "percentile goes with the superficial picture under a Gaussian of 80 um, by a "
        "correlation of 0.52, 0.30, 0.34 and 0.12 in the four pairs, 0.15 in the mean of the "
        "nine eyes without the rule and 0.36 with it; the median of the ground over the mean "
        "of the picture is 0.18 (0.14 to 0.20), 0.12 and 0.17; and that of the greys on the "
        "wide vessels above, over the mean of the tissue, 0.66 (0.65 to 0.67), 0.50 and "
        "0.74. That light scattered in a vessel spreads sideways below it is one thing that "
        "would look so, and which it is has not been measured. "
    ),
}
# The numbers that eight readers chose, or that go with those that they chose: a brightness of
# its own for every small vessel, the grey ground in patches, and what of the camera was set
# with them. Of two of them there is no more than a reason, and one is counted on the beds.
_THE_SHARES = (
    "a share of 0.3 to 1 for every capillary between two junctions, each alike likely, and of "
    "0.4 to 1 for the small venules came before one brightness for all in 39 of 48 orders; "
    "0.2 with the power 1.8, and 0.3 with 1.5 for the venules, came before those in 47 of 48, "
    "and, once the share faded along a line, 0.1 with the power 2.3 before 0.2 with 1.8 in 44 "
    "of 48; 0.05 with 2.8, and 0.25 with 1.7 for the venules, came behind these in 45 of 48. "
    "The signal of the slab was raised with each wider spread (slabs.deep.gain)"
)
_WHOSE_THE_SHARES_ARE = (
    "Deep pictures in which all that reaches down into the deep slab had such a share, the "
    "part of the intermediate bed that lies there as well, came before those in which the deep "
    "bed alone had one in 48 of 48 orders. In pictures of the superficial slab, ordered in the "
    "same way beside published ones of that slab, it is the other way round: one brightness "
    "for the capillaries there came before such shares in 42 of 48 orders, and before weaker "
    "ones, 0.5 with the power 1, in 36 of 48. So what lies above the deep slab gives all of "
    "its signal"
)
_THE_GRAIN = (
    "0.6, 0.42 and a skew of 0.6 together came before 0.517, 0.167 and 0.695, the numbers of a "
    "search over the camera, in 32 of 48 orders. What asked for them was the grain of the dark "
    "centre of the deep picture: 321 grains a mm^2 of 3.03 pixels each in the four published "
    "pictures, 356 of 2.72 with the numbers of the search in six eyes"
)
_THE_PATCHES_OF_GREY = (
    "patches of 200 um that begin at 0.45, with the level 0.03 V, came before patches of 350 "
    "um that begin at 0.35, with 0.035 V, in 22 of 48 orders, so that nothing chose between "
    "them"
)
_OF_THE_DEEP_READERS = {
    "uneven.capillaries": (
        "E: start value. The least share of its signal that a capillary of the two deeper beds "
        "gives, and the power by which most of them are faint: with these numbers one gives "
        "0.37 of its signal in the mean, and half of them less than 0.28. That vessels of one "
        "lumen differ in what they show is what pictures have; why they do was not measured. "
        f"{_by_eight_readers(f'{_THE_SHARES}. {_WHOSE_THE_SHARES_ARE}')}"
    ),
    "uneven.venules": (
        "E: start value. The same two numbers for the small venules of the deep bed, which "
        "with them give 0.58 of their signal in the mean. "
        + _by_eight_readers(
            f"{_THE_SHARES}. Venules of 0.7 to 1 came behind those of 0.3 with the power 1.5 "
            "in 45 of 48 orders"
        )
    ),
    "uneven.along_um": (
        "E: start value. The length within which the share of a vessel fades along its line, "
        "um: half of it apart two places have much the same number, twice of it apart two that "
        "have nothing to do with each other. "
        + _by_eight_readers(
            "a share that faded along a line within some 0.1 mm came before one that every "
            "vessel had from junction to junction in 47 of 48 orders; of two lengths of the "
            "rule as it is 130 um came before 250 um in 37 of 48"
        )
    ),
    "uneven.patches": (
        "E: start value. The least second share, by which the vessels of one patch of the "
        "tissue are fainter than those of the next, and the length over which it changes, um. "
        + _by_eight_readers(
            "such patches came before none in 47 of 48 orders; stronger ones, 0.3 for the "
            "capillaries and 0.6 for the venules over 350 um, came behind these in 30 of 48"
        )
    ),
    "veil.level": (
        "E: start value. How strong the grey ground is where it is whole, V. "
        + _by_eight_readers(
            "this grey came before none in 44 of 48 orders; 0.055 V came behind 0.035 V in all "
            "48, and in an earlier form of the rule 0.02 V came behind it in 40 of 48"
        )
    ),
    "veil.patches_um": (
        "E: start value. The length over which the grey ground changes in the tissue, um. "
        f"{_by_eight_readers(_THE_PATCHES_OF_GREY)}"
    ),
    "veil.begins": (
        "E: start value. Above which part of a number from 0 to 1 that changes smoothly in "
        "the tissue a place has any of the grey ground. "
        f"{_by_eight_readers(_THE_PATCHES_OF_GREY)}"
    ),
    "veil.reach_um": (
        "A: assumed. The sigma under which the vessels of the slab are counted that the grey "
        "ground goes by, um, so that there is none at the edge of the dark centre and in it. "
        "In an earlier form of the rule, in which the grey began 0.75 mm from the fovea and "
        "was whole from 1.15 mm on, it came before none as well. No other length was tried."
    ),
    "veil.lumen": (
        "D: derived from the beds: the share of the tissue that lies over lumen of the deep "
        "slab, under that Gaussian, at which the grey ground is whole. At the places of a "
        "field of 3 mm that lie farther than 1 mm from the fovea it is 0.25 to 0.31 in the "
        "median, in six eyes of the model with side trees."
    ),
    "veil.grain": (
        "A: assumed, so that the grey ground is grained as what the scan shows beside it: "
        "readers, AI vision models, had named smooth grey as a mark of a simulated picture. "
        "No other number was tried."
    ),
    "speckle_rule": (
        "E: start value. By which rule the speckle of A-scans farther apart along a row is "
        "alike. What asks for the beam is how alike the greys of the outer field of the deep "
        "picture are 30 and 40 um apart along the rows: by -0.10 and -0.07 in the mean of the "
        "four published pictures, by -0.03 and -0.01 in two eyes of the model with the chain "
        "and by -0.06 and -0.03 in them with the beam. "
        + _by_eight_readers(
            "the beam came before the chain in 28 of 48 orders, so that readers hardly chose "
            "between them"
        )
    ),
    "gaps.looks": (
        "E: start value. The looks of blood at a place with which 0.37 of such places have no "
        "red cell in any of them: with a smaller number a thin vessel breaks off less often. "
        + _by_eight_readers(
            "0.4 came before 0.578, the number of a search over bed and camera on superficial "
            "pictures, in 38 of 48 orders"
        )
    ),
    "noise.1.corr_fast_px": (
        "E: start value. How far the static noise of the outer zone is alike along the rows, "
        f"pixels. {_by_eight_readers(_THE_GRAIN)}"
    ),
    "noise.1.corr_slow_px": (
        "E: start value. How far that noise is alike across the rows, pixels. "
        f"{_by_eight_readers(_THE_GRAIN)}"
    ),
    "noise.1.skew": (
        "E: start value. How far that noise leans to bright values, so that the grain of the "
        f"dark centre has few bright places above many faint ones. {_by_eight_readers(_THE_GRAIN)}"
    ),
    "slabs.deep.gain": (
        "E: start value. By how much the signal of the deep slab is raised against its noise, "
        "since its small vessels give a third of what they carry (uneven). "
        + _by_eight_readers(
            "when they gave two thirds, a gain of 1.63 came before a display that shows the "
            "same vessels as bright, and the noise with them, in all of 48 orders, and that "
            "display before the one that showed them darker in 38 of 48; 2.1 and then 2.6 went "
            "with the wider spreads of the shares, so that the mean grey of the outer field "
            "stayed what it was"
        )
    ),
}
# What is to be said of a number of the table beside its search.
_BESIDE_THE_SEARCH = {
    "display.row_offset_removal": (
        "The search held this number at 0 and did not look for another: its camera took no "
        "offsets of rows away. "
    ),
    "gaps.soft": "The search held this number where it is and did not look for another. ",
}
# The place at which the two single slabs meet, and the bounds of the noise zones that follow.
_WHERE_THEY_MEET = (
    "The superficial slab ends, and the deep one begins, 16 um above the place that the "
    "published rule of the device gives (ZEISS_IPL), by which plex_3mm cuts. In the layer "
    "model of this package that place lies below the deep bed of an eye out to some 0.85 mm "
    "from the fovea, and 13 um above it the cut crosses the bed at the radius at which the "
    "dark centre of the published deep pictures ends. What asks for a cut there, and not for "
    "a bed that ends, is how the fine structure of the deep picture goes with that of the "
    "superficial one within 0.1 mm outside the rim of the dark centre: the slope of the one "
    "on the other, between two blurs of 6 and 15 um, is 0.29 (0.25 to 0.35) in the four "
    "published pairs and 0.43 (0.16 to 0.65) in the nine eyes with this cut. When the cut "
    "was chosen, on nine eyes with the vessels of that day, it was 0.24 (0.08 to 0.45) with "
    "it, and -0.13 (-0.29 to 0.02) with a deep slab that began 45 um above the rule, a "
    "superficial slab that ended by a border of the layers and a bed that ended at its own "
    "rim, whatever the numbers of the camera. The dark centre of the deep picture has 1.26 "
    "(1.07 to 1.34) mm^2 in the four pairs and 1.26 (1.09 to 1.48) in the nine eyes. So the "
    "rim of that dark centre is taken for the place where the device cuts, and the deep bed "
    "goes on within it and stands in the superficial picture there. Whether the layers of "
    "the model are too thin, or the device cuts otherwise than by the published rule, is not "
    "known. "
)
_OF_THE_CUT = {
    "slabs.superficial.bottom": (
        f"E: start value. {_WHERE_THEY_MEET}Experiment: scans of nine eyes of the model with side "
        f"trees, cut in either way. Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: "
        f"{_NUMBERS_ALONE}. Statistic: that slope, and the size of the two dark centres."
    ),
    "slabs.deep.top": (
        f"E: start value. {_WHERE_THEY_MEET}Experiment: scans of nine eyes of the model with side "
        f"trees, cut in either way. Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: "
        f"{_NUMBERS_ALONE}. Statistic: that slope, and the size of the two dark centres."
    ),
    "noise.0.bottom": (
        "D: the end of the superficial slab of this preset: static noise is drawn once for "
        "the depth zone of that slab and once for that of the deep slab, and every slab "
        "takes of each zone the share that it holds."
    ),
    "noise.1.top": (
        "D: the top of the deep slab of this preset, so that this slab holds the outer zone "
        "whole, as the inner zone is that of the superficial slab."
    ),
}
# The step of the drift was read on the same pictures, on their rows against each other;
# its two other numbers are assumed.
_OF_THE_DRIFT = {
    "motion.drift_um": (
        f"F: start value. Data: {_PUBLISHED}. Statistic: how far a row lies aside of the "
        "mean of the two rows k rows above and below it, as far as the four quarters of the "
        "row have it in common (line_wander of vnv/octa_measures.py), root mean square over "
        "four of the five pictures, those of 2020 and 2026, in pixels of 10 um: 0.068 and "
        "0.085 along the rows for k = 1 and 2, and 0.080, 0.129, 0.127, 0.110 and 0.102 "
        "across them for k = 1 to 5. The columns of the same pictures have nothing in "
        "common. This reading alone gave a step of 2.0 um; the number here is that of the "
        "last search over the settings of the camera. The pictures were read as they stand, "
        "at 300 x 300 pixels, the size of a printed figure. Pictures of plex_3mm_matched come "
        "nearer to those numbers, but for the second, when they are sent through that size, "
        "resized to 1,024, then to 333 and then to 300 pixels: 0.073 and 0.105, and 0.099, "
        "0.144, 0.123, 0.110 and 0.115. As they are exported they give 0.110 and 0.095, and "
        "0.143, 0.172, 0.153, 0.139 and 0.144 (16 nominal scans without an event, of four "
        "eyes with side trees; without the drift such scans give 0.03 to 0.05). So across "
        "the rows they lie within 0.019 pixels of the published ones in the one way, and "
        "farther aside by 0.026 to 0.063 in the other. The fifth picture, that of Kawai "
        "et al. 2021, stands in its article at 234 x 234 pixels of 12.8 um, and its rows lie "
        "about three times as far aside in um: 0.16 and 0.18 of its pixels along them, and "
        "0.24, 0.30, 0.27, 0.25 and 0.23 across them. So scans differ in their drift, and "
        "the numbers of the four are no average of scans."
    ),
    "motion.drift_even": (
        "A: assumed, 0: every step is a number of its own. A search over the settings of the "
        "camera returned an evening over 0.28 B-scans, which evens nothing: the "
        "weights of that Gaussian are 0.9966 for a step and 0.0017 for the one before it and "
        "for the one after it, and by the measure of drift_um pictures with either number "
        "are alike to 0.005 pixels."
    ),
    "motion.drift_back": (
        "A: assumed, so that a drift does not lead ever further away over the lines of a "
        "volume. The rows up to five apart, on which the step of the drift was read, hardly "
        "tell this share from 0."
    ),
}


# How far two scans lie apart in their gain and in their speckle, read on the pairs of
# published pictures, each pair by itself: the first is a number of the preset, the other one
# that it brings to the randomiser (below).
_BY_THE_PAIRS_ONE_BY_ONE = (
    f"Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: {_NUMBERS_ALONE}. Statistic: the "
    "gain, the black, the speckle and the noise of a scan of this preset with which the mean "
    "pictures of four eyes of the model with side trees lie nearest to those of one pair, by "
    "the greys within the dark centre and outside it and by the spectrum, of both slabs "
    "together. "
)
_EXPORTED_APART = (
    " These are pictures of four articles, and how each was exported is not known: the number "
    "is the spread of what is published. Scans that one clinic exports in one way lie closer "
    "together."
)
# The standard deviation of the logarithm of a gain that is drawn with the spread 0.377 and
# mirrored at 0.85: that of a normal number folded at ln 0.85.
_WITH_THE_LEAST_GAIN = "0.25"
_OF_THE_LOOKS = {
    "display_gain_sd": (
        "F: start value. How far the brightness of two scans lies apart, as the standard "
        "deviation of the logarithm of their gain, before the least gain that the preset brings "
        "to the randomiser mirrors the lower ones: with it the gains of drawn scans lie "
        f"{_WITH_THE_LEAST_GAIN} apart. {_BY_THE_PAIRS_ONE_BY_ONE}The gains of the "
        "four pairs are 1.13, 0.85, 1.00 and 2.03 times the nominal one."
        f"{_EXPORTED_APART}"
    )
}


# What the drift does to a number that the preset carries.
_UNDER_THE_DRIFT = {
    "motion.event_rate": (
        " Under the drift of this preset the line detector finds a quarter of these breaks: on "
        "fields of 3 mm at the fovea with side trees (the eyes 11, 12, 2001 and 6001, 12 "
        "nominal scans of each with 48 events in all) 0.35 breaks per picture along rows, "
        "where the same events without the drift give 1.48 and the drift without them none. "
        "So the pictures of this preset have fewer breaks than those for which the rate was "
        "set."
    )
}


# What this preset keeps of the published rule of its device, behind the entries that say
# where that rule is from.
_OF_THE_RULE = (
    " Of this rule the preset has the end of the deep slab and of the slab of both "
    "complexes (ZEISS_OPL) as it is. Where its superficial slab ends and where its deep one "
    "begins have entries of their own."
)
_BESIDE_WHAT_IS_CARRIED = {
    **_UNDER_THE_DRIFT,
    **{
        place: _OF_THE_RULE
        for place, entry in _SOURCES[_MATCHED_FROM].items()
        if entry == _SOURCES[_MATCHED_FROM]["slabs.deep.bottom"]
    },
}


# On which eyes the experiments behind this preset were made: behind every entry that speaks of
# them.
_THE_NINE_EYES = (
    " The nine eyes are those that their seeds gave before 27 December 2026, when the template "
    "of the growth engine began to lean round the fovea."
)
_THE_NINE_EYES_OF_THAT_DAY = (
    " The nine eyes are those that their seeds give since 27 December 2026, with the deep bed "
    "that was set on that day, which is not the one of now, and with one brightness for all "
    "vessels."
)


def _which_nine_eyes(place: str) -> str:
    """Which nine eyes of the model an entry of ``plex_3mm_matched`` means."""
    of_the_deep_slab = place in _OF_THE_DEEP_CAMERA or place.startswith("noise.1.")
    return (
        _THE_NINE_EYES_OF_THAT_DAY
        if of_the_deep_slab or place in _OF_THE_CUT
        else _THE_NINE_EYES
    )


def _matched_evidence(place: str) -> str:
    """Where a number of ``plex_3mm_matched`` comes from: from one of the four searches, from
    a count, from readers, from the place at which its slabs meet, from the rows of the
    pictures, from the pairs of pictures one by one, or from the preset that it was made from,
    whose entry it then has with the words that say so."""
    for of_its_own in (
        _OF_THE_DEEP_READERS,
        _OF_THE_DRIFT,
        _OF_THE_CUT,
        _OF_THE_SPECKLE,
        _OF_THE_LOOKS,
    ):
        if place in of_its_own:
            return of_its_own[place]
    if place in _SET_ANEW:
        found = _BESIDE_THE_SEARCH.get(place, "")
        search = _BY_THE_DEEP_SEARCH if place in _OF_THE_DEEP_SEARCH else _BY_THE_SEARCH
        if place in _OF_THE_UPPER_CAMERA:
            found, search = _OF_THE_UPPER_NUMBERS.get(place, ""), _BY_THE_UPPER_CAMERA
            search = _BY_A_COUNT if place in _OF_A_COUNT else search
        elif place in _OF_THE_DEEP_CAMERA or place.startswith("noise.1."):
            found, search = _OF_THE_DEEP_CAMERA.get(place, ""), _BY_THE_DEEP_CAMERA
        return f"E: start value. {found}{search}"
    if place == "name":
        return "A: the name of the preset in this package: plex_3mm, matched to pictures."
    carried = f"{_SOURCES[_MATCHED_FROM][place]} Carried from {_MATCHED_FROM}."
    return carried + _BESIDE_WHAT_IS_CARRIED.get(place, "")


_VALUES[_MATCHED] = {**_VALUES[_MATCHED_FROM], "name": _MATCHED, **_SET_ANEW}
_SOURCES[_MATCHED] = {
    place: entry + _which_nine_eyes(place) * ("nine eyes" in entry)
    for place, entry in ((name, _matched_evidence(name)) for name in _VALUES[_MATCHED])
}

# ----------------------------------------------------------------------------
# the preset that is plex_3mm_matched with the numbers of its look fitted on exports
# ----------------------------------------------------------------------------
# What plex_3mm_export has in the place of a number of plex_3mm_matched, by its place, to three
# digits: every other number of it is that of plex_3mm_matched, and the forms below are off.
_SET_ON_EXPORTS: dict[str, Any] = {
    "beam_fwhm_um": 19.5,
    "overlap_b": 0.558,
    "look_law": "weibull",
    "speckle_cv": 0.285,
    "speckle_corr": 0.732,
    "speckle_rule": "beam",
    "speckle_below": 1.5,
    "speckle_even": (0.93, 0.0),
    "speckle_across": 0.35,
    "removal_loss": 0.62,
    "removal_power": 1.25,
    "removal_reach_um": 8.0,
    "removal_even": (0.54, 100.0),
    "removal_wide": (0.116, 65.6),
    "removal_grey": 0.0227,
    "removal_noise": (0.229, 2.42),
    "removal_noise_near": (0.0436, 87.4),
    "removal_background": (0.72, 20.2),
    "uneven.capillaries": (0.3, 1.0),
    "uneven.venules": (0.3, 1.0),
    "uneven.along_um": 100.0,
    "uneven.patches": (0.754, 600.0),
    "sharpness.share": 0.16,
    "sharpness.slow_rows": (0.062, 550.0),
    "sharpness.quick_rows": (0.04, 30.0),
    "sharpness.places": (0.045, 640.0),
    "sharpness.blur_um": (18.0, 28.0),
    "smooth_px": 0.59,
    "smooth_across": 0.8,
    "slabs.superficial.bottom": ("ZEISS_IPL", -23.0),
    "slabs.deep.top": ("ZEISS_IPL", -23.0),
    "slabs.deep.gain": 1.34,
    "noise.0.bottom": ("ZEISS_IPL", -23.0),
    "noise.0.scale": 0.023,
    "noise.0.offset": 0.117,
    "noise.0.corr_fast_px": 0.745,
    "noise.0.corr_slow_px": 0.597,
    "noise.0.skew": 0.223,
    "noise.1.top": ("ZEISS_IPL", -23.0),
    "noise.1.scale": 0.0171,
    "noise.1.offset": 0.0805,
    "noise.1.corr_fast_px": 0.74,
    "noise.1.corr_slow_px": 0.578,
    "noise.1.thin_power": 0.336,
    "noise.1.skew": 0.259,
    "motion.seam_rate": 12.0,
    "motion.seam_um": (3.0, 9.0),
    "motion.seam_again": 0.5,
    "display.black": 0.0676,
    "display.white": 0.668,
    "display.gamma": 1.0,
    "display.shoulder": 0.246,
    "display.local_background": (0.697, 21.3),
    "display.background_most": 0.829,
    "display.background_from": 0.111,
    "display.row_offset_removal": 0.825,
    "display.row_offset_over_um": 540.0,
    "display.row_offset_rule": "factor",
    "display.gain_rule": "white",
    "gaps.looks": 0.488,
    "gaps.power": 1.84,
    "gaps.left": 0.213,
    "gaps.soft": 0.642,
    "gaps.width_px": 0.81,
    "display_gain_sd": 0.12,
}
_OFF_ON_EXPORTS = (
    "foot_grey",
    "noise_beside_flow",
    "removal_haze",
    "noise.0.clusters",
    "noise.0.rows",
    "noise.0.thin_power",
    "noise.1.clusters",
    "noise.1.strokes_px",
    *(place for place in _SET_ANEW if place.startswith("veil.")),
    "display.background_wide",
)
# Those of its numbers that stand as the first of its two fits left them, and those that stand as
# the first step of the second did.
_OF_THE_FIRST_FIT = ("gaps.power", "gaps.left", "gaps.soft", "gaps.width_px")
_OF_THE_FIRST_STEP = ("overlap_b", "speckle_below")
_THE_EXPORTS = (
    f"{_AROMA}, the 79 scans of 3 mm of docs/validation.md, section 7.8, by the medians and the "
    "spreads that stand there; no scan was read for the fit"
)
_BY_THE_FIRST_FIT = (
    "F: fitted, with 29 other numbers of the camera together, two of which came out at nothing; "
    "the second fit of this preset held it. Experiment: six steps of least squares, each from "
    "how every row had changed with every number, on nominal scans of the eyes 2001 to 2008 of "
    "the model with side trees as they were before 28 December 2026, one scan of each. Data: "
    f"{_THE_EXPORTS}. Statistic: 82 of the 90 rows that that section has for the superficial "
    "and for the deep slab beside its line events, each as the distance of the mean over the "
    "rendered pictures from the real median in robust standard deviations between the real "
    "scans."
)
_THE_SAVED_SCANS = (
    f"{_AROMA}, 73 of the 79 scans of 3 mm of docs/validation.md, section 7.8, the superficial "
    "and the deep slab as the device saves them"
)
_OF_THE_SECOND_FIT = (
    f"Data: {_THE_SAVED_SCANS}. Statistic: 231 measures of the two slabs, with weights (the "
    "greys and the black of the lines, of the gaps and of the dark middle by the distance "
    "from its outline, the grain of either, its lean to bright values and how alike it is "
    "up to six pixels apart, the width and the evenness of the lines, bright dots, the "
    "power by wavelength along the rows and across them, how unlike squares of 0.3 and of "
    "0.6 mm of one picture are, the greys, the grain and the crest of wide vessels, what "
    "the deep picture shows under them, and, in the superficial one, the bright specks and "
    "the stripes along the rows of its dark middle and how far a row lies aside of the "
    "next: docs/validation.md, section 7.12), each as the distance of the median over the "
    "rendered pictures from that over the real ones in robust standard deviations between "
    "the real scans."
)
_BY_THE_EXPORTS = (
    "F: fitted, with 30 other numbers of the camera together, one of which came out at "
    "nothing. Experiment: three steps of damped least squares, each from how every measure "
    "had changed with every number, on one nominal scan of each of the eyes 459 to 466 of "
    "the model with side trees. They began where four such steps by 223 of the measures had "
    "ended, these where five with the vessels of before had, and those where trials on six "
    "other eyes had led from the numbers of the first fit of this preset. "
    f"{_OF_THE_SECOND_FIT}"
)
_BY_THE_FIRST_STEP = (
    "F: fitted, with 30 other numbers of the camera together, in the first step of the "
    "second fit of this preset, and held in those that followed. Experiment: one step of "
    "damped least squares, from how every measure had changed with every number, on one "
    "nominal scan of each of the eyes 459 to 470 of the model with side trees, with the "
    f"vessels of before and without some of the measures below. {_OF_THE_SECOND_FIT}"
)
# What was chosen on single looks at the same scans, and held while the others were fitted, and
# what the fit brought to nothing.
_CHOSEN_ON_EXPORTS = {
    "look_law": (
        "F: weibull, with the three pairs of plex_3mm, chosen before the second fit of this "
        "preset, which returned its speckle with it. With its numbers deep scans have 12.4 "
        "bright dots a square millimetre (peaks above 2.1 times the median grey of the "
        "lines), and with the log-normal law in the place of this one 21.7; the real ones "
        f"have 9.4 in the median. Data: {_THE_SAVED_SCANS}. Statistic: these dots, beside "
        "nominal scans of the eight eyes of that fit. A law of this kind is also the one "
        f"that {_RAW_VOLUME} shows. Which law the device has is not known."
    ),
    "speckle_rule": (
        "F: beam, chosen before the second fit of this preset, which returned the width of "
        "the beam and the likeness of neighbours with it. With its numbers the greys "
        "between the lines of deep scans that lie two A-scans apart in a row are alike by "
        "0.232, and with the chain by 0.261; those of the real ones are by 0.228 in the "
        f"median. Data: {_THE_SAVED_SCANS}. Statistic: that likeness, beside nominal scans "
        "of the eight eyes of that fit."
    ),
    "speckle_even": (
        "F: the flow, as a share of free flow, above which a place keeps less of its own "
        "speckle, and the least share that it keeps, read between the steps of the second "
        "fit of this preset, whose last ones held them. The grain along the crests of wide "
        "vessels, as the spread of their grey over its mean, is 0.071 in the median of 72 "
        "real superficial scans, and of those of middling width 0.120; with these numbers "
        "it is 0.070 and 0.142, and with the form off 0.129 and 0.163. Data: "
        f"{_THE_SAVED_SCANS}. Statistic: these spreads, beside nominal scans of the eight "
        "eyes of that fit."
    ),
    "display.row_offset_over_um": (
        "F: read before the second fit of this preset, which held it. The power of a "
        "picture along its rows at one cycle in 3 mm, over that at eight to twenty, is 0.32 "
        "and 0.36 in the medians of the real superficial and deep scans. With this length "
        "it is 0.37 in both, and with one offset for a whole row 1.03 and 1.16. Data: "
        f"{_THE_SAVED_SCANS}. Statistic: these shares, beside nominal scans of the eight "
        "eyes of that fit. How the software of the device takes the offsets is not "
        "published."
    ),
    "display.gain_rule": (
        "F: white, chosen beside the second fit of this preset, whose scans were nominal "
        "ones and do not read it. In the real ones the grey of the dark middle of the deep "
        "picture spreads by 2.2 of 255 from scan to scan and goes with that of its lines by "
        "a rank correlation of 0.60. With this rule it does by 2.1 and 0.35, and with the "
        "gain as a factor on the whole picture by 4.2 and 0.76: the correlation lies "
        f"between the two rules, the spread is that of this one. Data: {_THE_SAVED_SCANS}. "
        "Statistic: these spreads and this correlation, beside four drawn scans of each of "
        "the eyes 459 to 466. How the software of the device sets the brightness of a scan "
        "is not published."
    ),
    "uneven.patches": (
        "F: the least share by which the vessels of one patch of the tissue are fainter "
        "than those of the next, of the second fit of this preset, and the length over "
        "which it changes, um, which was read between its steps and held since. The bright "
        "end of the greys of a deep picture, their 95th percentile, differs between its "
        "squares of 0.6 mm by 0.067 of its mean in the median of the real scans. With these "
        "patches it does by 0.066, with patches of 300 um by 0.055, and without any by "
        f"0.038. Data: {_THE_SAVED_SCANS}. Statistic: how unlike such squares of one deep "
        "picture are, beside nominal scans of the eight eyes of that fit. Why the vessels "
        "of one patch of a real picture are fainter was not measured."
    ),
}
# What was set last, over both fits: by its place, what was read for it on the saved scans.
_BY_THE_GREYS = (
    "Set with the black, the white, the shoulder, the gain of the deep slab and the strength of both noise "
    "zones together, by the shares of the pixels in every step of grey of both slabs, in the "
    "field and in the dark middle"
)
_BY_THE_DEEP_LINES = (
    "Set in three steps of least squares with the other numbers of the deep picture alone, on "
    "one scan of each of the eyes 459 to 464, by its greys, its grain, the evenness and the "
    "sharpness of its lines and what is left under large vessels"
)
_BY_THE_BANDS = (
    "Set by trials, on the greys and the share of black across the places that lie under large "
    "superficial vessels and round the rim of the dark middle"
)
_BY_THE_ROWS = (
    "Set by trials, on how the sharpness of a picture changes from row to row and from place "
    "to place"
)
_BY_THE_GRAIN = (
    "Set by trials, on how the grey along the crest of a vessel changes, and how alike it is "
    "in neighbouring rows"
)
_WITH_A_FALSE_READING = (
    "Set by trials, on the grain along the crests of vessels, by a measure in which the two "
    "directions, along a vessel and across it, were later found to be exchanged; readers saw "
    "the pictures with this number, so that it was kept"
)
_BY_THE_SEAMS = (
    "Set by trials, on how far a row of a picture lies aside of the row before it: the real "
    "ones have some sudden steps, and not a drift alone"
)
_SET_LAST = {
    **dict.fromkeys(
        (
            "display.black",
            "display.white",
            "display.shoulder",
            "slabs.deep.gain",
            "noise.0.scale",
            "noise.0.offset",
            "noise.1.scale",
            "noise.1.offset",
        ),
        _BY_THE_GREYS,
    ),
    "display.gamma": (
        "1, a display that is linear up to its shoulder: with it the greys of both slabs came "
        "nearer to the real ones than with 0.87 and no shoulder"
    ),
    "display.row_offset_rule": (
        "factor: with a level taken off every row alike the darkest rows had black streaks, "
        "which the real scans do not have"
    ),
    **dict.fromkeys(
        (
            "noise.1.corr_fast_px",
            "noise.1.corr_slow_px",
            "noise.1.thin_power",
            "noise.1.skew",
            "removal_grey",
            "removal_wide",
            "removal_background",
            "uneven.along_um",
        ),
        _BY_THE_DEEP_LINES,
    ),
    **dict.fromkeys(
        ("uneven.capillaries", "uneven.venules"),
        f"{_BY_THE_DEEP_LINES}, which gave a least share of 0.42; 0.3 was set after it with "
        "the greys, and the power 1 was held",
    ),
    **dict.fromkeys(
        (
            "removal_loss",
            "removal_power",
            "removal_reach_um",
            "removal_even",
            "removal_noise",
            "removal_noise_near",
        ),
        _BY_THE_BANDS,
    ),
    **dict.fromkeys(
        (
            "smooth_px",
            "smooth_across",
            "sharpness.share",
            "sharpness.slow_rows",
            "sharpness.quick_rows",
            "sharpness.places",
            "sharpness.blur_um",
        ),
        _BY_THE_ROWS,
    ),
    "speckle_across": _BY_THE_GRAIN,
    **dict.fromkeys(("speckle_cv", "speckle_below"), _WITH_A_FALSE_READING),
    **dict.fromkeys(
        ("motion.seam_rate", "motion.seam_um", "motion.seam_again"), _BY_THE_SEAMS
    ),
}
_BY_THE_LAST_SETTING = (
    f"Data: {_THE_SAVED_SCANS}. Statistic: that reading. No fit returned all numbers of this "
    "preset together after it was set; as a whole they were shown to readers, beside the "
    "numbers of before and on eyes that nothing was chosen on (docs/validation.md, section "
    "7.12)."
)
_HELD_BY_THE_LAST_SETTING = (
    " The last setting of this preset held it; what is told here of rendered pictures was "
    "measured before that."
)
# The place at which the two single slabs of this preset meet, and the noise zones with them.
_WHERE_THEY_MEET_ON_EXPORTS = (
    "The superficial slab ends, and the deep one begins, 23 um above the place that the "
    "published rule of the device gives (ZEISS_IPL), 7 um higher than in plex_3mm_matched. "
    "At 250 to 300 um outside the rim of the dark middle of the superficial picture 55 % of "
    "the places lie outside the dark middle of the deep one in the median of the real "
    "scans; with this bound 43 % do, and with that of plex_3mm_matched 20 %. The dark "
    "middle of the deep picture has 0.88 mm2 in the median of the real ones, 1.29 with this "
    "bound and 1.44 with the other: the real one is smaller still. "
)
_OF_THE_CUT_ON_EXPORTS = {
    **{
        place: (
            f"F: read before the second fit of this preset, which held it. "
            f"{_WHERE_THEY_MEET_ON_EXPORTS}Data: {_THE_SAVED_SCANS}. Statistic: this share "
            "of the places by their distance from the rim of the dark middle of the "
            "superficial picture, and the size of the dark middle of the deep one."
        )
        for place in ("slabs.superficial.bottom", "slabs.deep.top")
    },
    "noise.0.bottom": _OF_THE_CUT["noise.0.bottom"],
    "noise.1.top": _OF_THE_CUT["noise.1.top"],
}
_BY_THE_SPREAD_OF_EXPORTS = (
    "Tried in three steps, together with the other spreads between scans of this preset, on "
    "drawn scans of each of the eyes 459 to 470 of the model with side trees, three at the "
    "end. With them, with the last numbers of the look and on four scans of each of the "
    "eyes 459 to 466, the robust standard deviation between scans is 0.75 of that between "
    "the real ones in the median of the measures of the deep picture, and 0.84 in that of "
    f"the superficial one. Data: {_THE_SAVED_SCANS}. Statistic: the robust standard "
    "deviation between scans of the measures of shape and grey of docs/validation.md, "
    "section 7.12, over that between the real scans."
)


_BREAKS_ON_EXPORTS = (
    "Under the drift of this preset the line detector finds seven in ten of these breaks: on "
    "fields of 3 mm at the fovea with side trees (the eyes 11, 12, 2001 to 2008 and 6001, 8 "
    "nominal scans of each with 99 events in all) 99 breaks along the rows of 88 superficial "
    "pictures, 1.12 a picture, 116 with a drift of 1.0 um and 140, 1.59 a picture, without one, "
    "where the 79 scans have 0.61 a picture."
)
_CARRIED = f"Carried from {_MATCHED_FROM}."


def _export_evidence(place: str) -> str:
    """Where a number of ``plex_3mm_export`` comes from: from a fit on the exports, from the
    trials of the spreads between scans, or from the preset that it was made from, whose entry
    it then has with the words that say so."""
    if place == "display_gain_sd":
        return (
            "E: start value. How far the brightness of two scans lies apart, as the standard "
            f"deviation of the logarithm of their gain. {_BY_THE_SPREAD_OF_EXPORTS}"
        )
    if place in _SET_LAST:
        return f"E: start value. {_SET_LAST[place]}. {_BY_THE_LAST_SETTING}"
    if place in _CHOSEN_ON_EXPORTS:
        return f"{_CHOSEN_ON_EXPORTS[place]}{_HELD_BY_THE_LAST_SETTING}"
    if place in _OF_THE_CUT_ON_EXPORTS:
        return _OF_THE_CUT_ON_EXPORTS[place]
    if place in _OF_THE_FIRST_FIT:
        return _BY_THE_FIRST_FIT
    if place in _OF_THE_FIRST_STEP:
        return _BY_THE_FIRST_STEP
    if place in _SET_ON_EXPORTS:
        return _BY_THE_EXPORTS
    if place == "speckle_pairs":
        return (
            "A: 3: all six pairs of the four repeats of a B-scan, taken as three independent "
            "ones; which of its pairs the device uses is not known. The law of a look of this "
            "preset reads them, and its speckle was fitted with them."
        )
    if place == "motion.event_rate":
        return f"{_SOURCES[_MATCHED_FROM][place]} {_CARRIED} {_BREAKS_ON_EXPORTS}"
    if place in ("slabs.all.gain", "slabs.retina.gain"):
        return (
            "A: start value: 1. The gain of its deep slab was set on the "
            "scans, and this slab was not in that."
        )
    if place == "name":
        return "A: the name of the preset in this package: plex_3mm, as the device exports."
    carried = _SOURCES[_MATCHED][place]
    return carried if carried.endswith(_CARRIED) else f"{carried} Carried from {_MATCHED}."


_VALUES[_EXPORT] = {
    **{
        place: value
        for place, value in _VALUES[_MATCHED].items()
        if place not in _OFF_ON_EXPORTS
    },
    "name": _EXPORT,
    **_SET_ON_EXPORTS,
}
_SOURCES[_EXPORT] = {place: _export_evidence(place) for place in _VALUES[_EXPORT]}

# ----------------------------------------------------------------------------
# the presets, and the three among them that carry a notice
# ----------------------------------------------------------------------------
_HELD_HERE = (*_OWN, _MATCHED, _EXPORT)
if sorted((*_HELD_HERE, *presets_noncommercial.NAMES)) != sorted(_NAMES):
    raise ValueError(
        f"The presets are {_NAMES}; this module holds the numbers of {_HELD_HERE} "
        "and the module of the presets under a notice those of "
        f"{presets_noncommercial.NAMES}."
    )
# The words of the notice, and the presets that carry it, in the order of the presets.
NOTICE: str = presets_noncommercial.NOTICE
NONCOMMERCIAL: tuple[str, ...] = tuple(
    name for name in _NAMES if name in presets_noncommercial.NAMES
)
PRESETS: dict[str, Preset] = {
    name: _built(
        presets_noncommercial.VALUES[name] if name in NONCOMMERCIAL else _VALUES[name]
    )
    for name in _NAMES
}
EVIDENCE: dict[str, dict[str, str]] = {
    name: dict(
        presets_noncommercial.EVIDENCE[name] if name in NONCOMMERCIAL else _SOURCES[name]
    )
    for name in _NAMES
}
# What a preset brings to the randomiser: numbers with which its scans are drawn in the
# place of those of randomise.PARAMS, and the entries of evidence that hold for its
# scans in the place of those of randomise.EVIDENCE, each by the name of the preset.
RANDOMISER: dict[str, dict[str, float]] = {
    name: dict(presets_noncommercial.RANDOMISER) if name in NONCOMMERCIAL else {}
    for name in _NAMES
}
RANDOMISER_EVIDENCE: dict[str, dict[str, str]] = {
    name: dict(presets_noncommercial.RANDOMISER_EVIDENCE) if name in NONCOMMERCIAL else {}
    for name in _NAMES
}
# The spread of the black between two scans of a device, V: the number of the randomiser
# (randomise.PARAMS), which stands here because one preset has another that follows from it.
_BLACK_SHIFT_SD = 0.01


# What the matched preset brings: a spread with which its own black falls below 0 in one scan
# of a hundred. It is computed from the black that stands in this module. A preset that is made
# of this one with another black, by preset() or by the params of a data set, has the same
# spread unless black_shift_sd is given as well.
_BLACK = PRESETS[_MATCHED].display.black
_OF_THE_BLACK = float(f"{_BLACK / -ndtri(0.01):.3g}")
RANDOMISER[_MATCHED]["black_shift_sd"] = _OF_THE_BLACK
RANDOMISER_EVIDENCE[_MATCHED]["black_shift_sd"] = (
    f"D: derived from the black of the display of this preset, {_BLACK:g} V: the spread with "
    f"which it falls below 0 in one scan of a hundred, {_BLACK:g} / {-ndtri(0.01):.2f} = "
    f"{_OF_THE_BLACK:g} V. A scan whose black lies below 0 has one grey in every place without "
    "a signal and no black pixel. In the published pairs of pictures 42 to 55 % of the pixels "
    "80 um and more inside the rim of the dark centre of the deep picture are black (0 to 2 of "
    f"255), and with the {_BLACK_SHIFT_SD:g} V that the randomiser assumes for every device "
    f"{round(100.0 * float(ndtr(-_BLACK / _BLACK_SHIFT_SD)))} scans of a hundred would have "
    f"none. Data: {_PUBLISHED}, of which {_OF_THE_PAIRS_WITH}: {_NUMBERS_ALONE}. Statistic: "
    "that share. How far the black of two scans of the device lies apart has not been measured."
)
# What the preset of the exports brings: spreads with which its scans lie as far apart as the
# scans on which it was fitted.
RANDOMISER[_EXPORT].update(
    signal_sd=0.01, speckle_sd=0.08, background_sd=0.03, black_shift_sd=0.002
)
RANDOMISER_EVIDENCE[_EXPORT].update(
    (
        name,
        f"E: start value. How far {what} of two scans lies apart. {_BY_THE_SPREAD_OF_EXPORTS}",
    )
    for name, what in (
        ("signal_sd", "the signal strength"),
        ("speckle_sd", "the speckle"),
        ("background_sd", "the static noise"),
        ("black_shift_sd", "the black"),
    )
)
RANDOMISER[_MATCHED]["speckle_sd"] = 0.233
RANDOMISER_EVIDENCE[_MATCHED]["speckle_sd"] = (
    "F: start value. How far the speckle of two scans lies apart, as the standard deviation of "
    f"the logarithm of its strength. {_BY_THE_PAIRS_ONE_BY_ONE}The speckles of the four pairs "
    f"are 1.06, 1.32, 0.84 and 0.80 times the nominal one.{_EXPORTED_APART}"
)
RANDOMISER[_MATCHED]["display_gain_least"] = 0.85
RANDOMISER_EVIDENCE[_MATCHED]["display_gain_least"] = (
    "F: start value. The least gain of the display of a scan over the nominal one; the "
    f"logarithm of a lower one is mirrored at that of this number. {_BY_THE_PAIRS_ONE_BY_ONE}"
    "The gains of the four pairs are 1.13, 0.85, 1.00 and 2.03 times the nominal one, and this "
    "is the least of them. Without it a third of the scans had a lower one, and nine in a "
    "hundred one below 0.6. In two scans with gains of 0.48 and 0.60 the axes of the "
    "superficial vessels 30 to 45 um wide had a mean grey of 170 and 191; in the four published "
    "superficial pictures it is 229 to 253. With it the logarithm of the gain has the mean of "
    f"those of the four pairs, 0.17, and the standard deviation {_WITH_THE_LEAST_GAIN}."
)
RANDOMISER[_MATCHED]["motion_shape"] = 3.0
RANDOMISER_EVIDENCE[_MATCHED]["motion_shape"] = (
    "F: start value. The shape of the gamma number of mean 1 that says how much of the motion "
    f"of the preset a scan has. Data: {_PUBLISHED}: {_NUMBERS_ALONE}. Statistic: how far the "
    "rows of the superficial picture lie aside of each other, one and two rows apart, along "
    "the rows and across them (line_wander of the measures), held against nominal scans of "
    "eight eyes of the model with side trees that had 0 to 4 times the motion of the preset "
    "and were put through the size of a printed figure: the five pictures have 0.68, 1.32, "
    "0.70, 1.05 and 2.99 times that motion, 1.35 times in the mean. By maximum likelihood the "
    "shape is 3.2 with a mean of their own and 2.5 with the mean 1; 3 lies between the two. "
    "With the shape 1 of the randomiser one scan in twenty moved more than any of the five, and "
    "with 3 one in 160. "
    "The authors chose the pictures that they printed; how unequally the scans of a clinic "
    "move is another number."
)

# ----------------------------------------------------------------------------
# what a preset must not be taken to claim
# ----------------------------------------------------------------------------
# Each line completes the sentence "A preset does not claim ..." and stands with the
# presets that it holds for. The lines are what trials of the forms on real pictures
# allow to be said: fits of the numbers of the look on layouts that were traced from
# real pictures, each held against pictures that the fit had not used. Two of the lines
# stand in two wordings: for the presets that carry a notice with the statistics of the
# real pictures, as the module of those presets has them, and for the others without. The
# line on looks_max stands in two as well, since the matched preset has that number of a
# search, and the preset of the exports has it from there.
_ANGIOVUE = ("angiovue_3mm", "angiovue_6mm_hd")
_TRITON = ("triton_3mm", "triton_6mm")
_PLEX = ("plex_3mm", "plex_6mm", _MATCHED)
_WITHOUT_A_NOTICE = _HELD_HERE
_NOT_FITTED = tuple(name for name in _NAMES if name != _EXPORT)
_WITH_THE_FORMS = (_MATCHED, _EXPORT)
_OF_CONTINUITY, _OF_BEADING = presets_noncommercial.NOT_CLAIMED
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
        _NAMES[: _NAMES.index(_MATCHED)],
    ),
    (
        "that the pictures behind it fix looks_max, speckle_depth_um or the weight of the "
        "tail: the first is what one search over many settings together returned, where "
        "fits of that number for other presets returned the whole range that they were "
        "allowed, and the two others were not looked for.",
        _WITH_THE_FORMS,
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
        "that it gives the continuity of a real capillary bed: on layouts that were "
        "traced from real pictures of a Triton every form of the chain is too open, by "
        "its free ends and by the share of the ground that its vessels close, an excess "
        "that goes with the lumen that is given to a traced line, and on networks every "
        "form is too closed.",
        _WITHOUT_A_NOTICE,
    ),
    _OF_CONTINUITY,
    (
        "that 'as beaded as real' is one thing: on the same real eyes of a Triton three "
        "measures of beading give three answers. The beading along a ridge is met, the "
        "beading along whole strands is too high, and a third measure lies between the "
        "two.",
        _WITHOUT_A_NOTICE,
    ),
    _OF_BEADING,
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
        "that its law of a look is what its device does: every preset but plex_3mm_export holds "
        f"the log-normal law, with which its numbers were set, and {_RAW_VOLUME} shows the "
        "Weibull law, which plex_3mm_export has because its saved scans have fewer bright dots "
        "than the other law gives.",
        _NAMES,
    ),
    (
        "that it is fitted: every number is published, derived, assumed or a start "
        "value, and its entry in EVIDENCE says which.",
        _NOT_FITTED,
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
    (
        "that its numbers are a measurement of its device: they were matched to printed "
        "pictures, five of the superficial and four of the deep slab, from five articles, "
        "together with the vessels that this package builds with side trees, and whoever "
        "fits a preset fits it anew.",
        (_MATCHED,),
    ),
    (
        "that its likeness to those pictures says anything of others: its numbers were "
        "chosen for it, on nominal scans of eyes with side trees. Readers, AI vision models, "
        "called 20 of 32 superficial and 9 of 32 deep scans of other such eyes real, and 17 "
        "and 24 of 32 published pictures of the two slabs, and told the deep ones apart. The "
        "vessels of the package have changed since that test (section 7.12 there). Before it "
        "readers gave the finest vessels of pictures that differ from its own in the rim of "
        "the dark middle, in the way of the larger vessels and in how far the net between them "
        "is filled 4.8 on a scale from 1, a web, "
        "to 7, small arteries and veins, where published pictures had 5.1 "
        "(docs/validation.md, section 7.9).",
        (_MATCHED,),
    ),
    (
        "that its slabs are the published ones of its device: the superficial slab ends, and "
        "the deep one begins, 16 um above the place that the published rule gives in the "
        "layer model of this package, because that is what the published pictures ask for "
        "under that model. Whether the model has "
        "its layers too thin or the device cuts otherwise is not known.",
        (_MATCHED,),
    ),
    (
        "that its slabs are the published ones of its device: the superficial slab ends, and "
        "the deep one begins, 23 um above the place that the published rule gives in the "
        "layer model of this package, because under that model the deep vessels of the scans "
        "on which it was fitted begin there. Whether the model has "
        "its layers too thin or the device cuts otherwise is not known.",
        (_EXPORT,),
    ),
    (
        "that either of its two single slabs shows one bed. In fields of 3 mm at the fovea "
        "of eleven eyes with side trees 80 to 89 % of the length of the intermediate bed is "
        "in the superficial slab of plex_3mm_matched, 28 to 38 % in its deep one and 16 to 20 % "
        "in both, where a lumen lies on the border; for plex_3mm_export it is 61 to 70 %, 46 to "
        "56 % and 14 to 17 %. Of the deep bed 3 to 6 % is in the superficial slab of the one, "
        "all of it about the fovea, and 97 to 99 % in its deep one, and for the other it is 1 to "
        "3 % and 99 to 100 % (docs/model.md, section 13.10). The slabs all and retina hold all "
        "beds.",
        _WITH_THE_FORMS,
    ),
    (
        "that its device does what its removal of projections does to the deep slab: that "
        "slab is dimmer where a scan shows a vessel above it, and grey between its own "
        "vessels there, as the deep picture is in four published pairs. Whether the device "
        "subtracts a share of the slab above, a vessel shades what lies under it or the "
        "removal rejects what it cannot tell from a tail, and what leaves the grey, has not "
        "been measured (docs/model.md, section 13.5).",
        _WITH_THE_FORMS,
    ),
    (
        "that its slabs of both complexes and of the whole retina (all, retina) were looked "
        "at: the searches read pictures of the superficial and of the deep slab, and what "
        "this preset holds for the two others alone is what plex_3mm holds.",
        (_MATCHED,),
    ),
    (
        "that the breaks of its events of motion can all be told in its pictures, or are as many "
        "as in real ones: under its drift the line detector finds a part of the breaks that the "
        "same events give without it, a quarter under plex_3mm_matched and seven in ten under "
        "plex_3mm_export, and their rate was set for plex_3mm (docs/model.md, section 13.10).",
        _WITH_THE_FORMS,
    ),
    (
        "that what is said here of every form of the chain, or in the README of a data set "
        "of what its pictures do not show, was found with the forms that this preset has on "
        "and the first six have not, or with tails that go by the calibre: it was found "
        "without them.",
        _WITH_THE_FORMS,
    ),
    (
        "that its fits say anything of scans that were not in them: the numbers of its look were "
        "fitted on the medians of 79 scans of one device at one site, and most of them again on "
        "73 of these scans themselves. Another 30 scans of that "
        "set are kept back for a check and were not read for it, but start values that this "
        "preset carries, those of its events of motion, rest on them as well "
        "(docs/validation.md, sections 7.11 and 7.12).",
        (_EXPORT,),
    ),
    (
        "that its numbers are a measurement of its device: they were fitted together with the "
        "vessels that this package builds with side trees, and what those vessels have too much "
        "or too little of is in the numbers of the camera.",
        (_EXPORT,),
    ),
    (
        "that the deep picture of an eye with side trees is as open as a real one: at equal "
        "length of line closed cells hold 10 to 17 % of its dark ground, where the 79 scans have "
        "5 % (docs/validation.md, section 7.11).",
        (_EXPORT,),
    ),
    (
        "that its slabs of both complexes and of the whole retina (all, retina) were in the "
        "fit: that of the whole retina was read afterwards beside the same scans, and that of "
        "both complexes was not looked at.",
        (_EXPORT,),
    ),
)
# The lines on where a preset cuts its superficial and its deep slab, and on what follows
# for its vessels. They are of the bounds that the preset has: whoever hands on pictures of
# it that were cut otherwise leaves them out.
NOT_CLAIMED_OF_ITS_CUT: tuple[str, ...] = tuple(
    line
    for line, _ in NOT_CLAIMED
    if line.startswith(
        ("that its slabs are the published", "that either of its two single slabs")
    )
)
