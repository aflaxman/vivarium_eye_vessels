"""An acquisition of the OCTA instrument: one scan of a scene, and the pictures it gives.

A scene (:mod:`~vivarium_eye_vessels.octa.scene`) is one field of one eye as one device
finds it, before it scans. An acquisition is one scan of that scene: ``acquire(scene,
seed, acquisition)`` takes the cells of the scene through the chain of the instrument
and returns a :class:`Shot`, the exported picture of every slab that was asked for with
what was computed on the way.

    shot = acquire(scene, seed=3)       # the nominal scan of the device
    shot.images["superficial"]          # the exported picture, grey levels 0 to 255
    shot.linear["deep"]                 # the same before the display curve, in units of V
    shot.clean["deep"]                  # the noise-free signal: 1 is free flow
    shot.raw["deep"]                    # the picture before the removal of projections
    shot.record["white"], shot.record["counts"], shot.record["replica"]["deep"]
    shot.record["volumes"][0]["shift_px"]    # where every A-scan of the first volume read

**The chain.** Each step is a function of this module that another can take the place
of, or of the two modules that it calls. In the order in which a scan passes through
them:

- *The motion of the scan* (:mod:`~vivarium_eye_vessels.octa.motion`). What the
  movement of the eye leaves in a scan is drawn before a cell is read: for every volume
  the plan of its events, its raises, its blinks and, for a preset with a drift of the
  eye or with seams, how far these lay every B-scan from its place, and for the merged picture
  of a device with two volumes its strips. Together they give every A-scan of a volume a
  shift in whole fine pixels, limited to the reach that the beam of the scan leaves it
  on the fine grid of the scene.
- *The beam and the overlap law* (:func:`cell_under_beam`). In every depth cell that
  holds lumen, a Gaussian beam is laid over the fine grid: of the width of the preset
  with the defocus of the scan (:func:`beam_um`), and wider along the fast axis of the
  volume by the travel of the beam during one A-scan (:func:`beam_sigmas_px`). It gives
  o, the share of the beam that lies over lumen, m, the same weighted by flow, and the
  signal of the cell relative to free flow, s = m / (B (1 - o) + o), with the overlap
  constant B of the preset. Nothing here depends on depth.
- *Sampling* (:func:`cells_at_a_scans`). An A-scan reads each of these maps at its
  centre, as the mean of the four fine pixels that meet there; an A-scan with a shift
  (sx, sy) reads them sx fine columns to the right of its own place and sy fine rows
  above it. That gives for every cell the signal S, the lumen share O and the looks
  Phi of the lumen under the beam, in the geometry that the volume acquired. A scene
  keeps them for the scan without a displacement and the width of a beam, so the costly
  part of a scan is done once for all scans with the same beam; for the A-scans that
  are displaced the maps are laid under the beam again, in the parts of the fine grid
  that those A-scans read and nowhere else. A volume that is mostly displaced
  (:func:`mostly_displaced`), as nearly every volume of a preset with a drift is, reads
  the maps of the whole grid once, each A-scan at its place, and the scene keeps nothing
  of it. What is displaced is the place at which the cells are read: the bounds of the
  slabs and of the noise zones are those of the A-scan where it stands in the picture.
- *The gaps of thin vessels* (:func:`with_gaps`), for a preset that has ``gaps``. A look
  shows flow where red cells pass, and a thin vessel shows none at a place where none
  passed in any of its looks. The share of all places at which that is so falls with
  the looks of blood that a vessel has about the place (:func:`share_in_gaps`), and one
  random field over the A-scans of a volume says at which places it is so: there the
  signal of a cell is multiplied by what the gaps leave. The slab that holds a cell, the
  tail of that cell in the slabs below and the noise-free map are all made of what is
  left. The lumen and its looks stay as they are.
- *The looks that an A-scan sees* (:func:`looks_seen`). A look is one independent
  reading of the fluctuating signal of moving blood. Counted from the top, an A-scan
  sees the first ``looks_max`` looks of blood, each lumen by the share of the beam that
  it fills, and nothing deeper in blood: neither the lower part of a wide lumen nor a
  vessel under it.
- *Speckle* (:func:`speckle_normals`, :func:`largest_look`). In every cell the signal is
  multiplied by the largest of the n looks that are seen there, each a number of mean 1 by the
  law of a look of the preset (``look_law``). Under the law that every preset but
  ``plex_3mm_export`` holds a look is a log-normal number: for a standard normal z, exp(sd q -
  sd^2 / 2) with q the quantile of N(z)^(1 / n), n whole or a fraction. Under the other law it
  is the mean of one to three Weibull variates, at the same share N(z)^(1 / n). z is
  independent between volumes and, unless the preset gives the speckle a correlation in depth,
  between cells; along the fast axis the z of neighbouring A-scans are alike by the
  ``speckle_corr`` c of the preset, and those of A-scans m apart by its ``speckle_rule``: by
  c^m, a first-order autoregressive series, or by c^(m^2), as the spots of a Gaussian beam
  overlap. The z of neighbouring B-scans are independent, or, under a preset with a
  ``speckle_across``, alike by that number, and those of B-scans m apart by its power m^2.
  Every cell of every volume has a generator of its own, named by the seed, the stream, the
  volume and the number of the cell, so that the speckle of a cell does not depend on what
  else a scene holds. Under a preset with a ``speckle_below`` the looks of a slab that does
  not begin at the inner surface have so many times the spread
  (:func:`~vivarium_eye_vessels.octa.presets.speckle_of_slab`), from the same normal numbers.
- *Projection* (:func:`project`). The flow of a slab at an A-scan is the largest
  speckled signal over the cells of the slab that the A-scan sees. So a lumen reads, on
  average, the expected largest of its looks times its noise-free signal: that, not the
  overlap law, sets a capillary against a wide vessel. A vessel with ``looks_max`` looks
  or more reads :func:`~vivarium_eye_vessels.octa.presets.plateau_gain` times the
  signal of free flow, which is the unit V of the picture; with a speckle that is
  correlated in depth that unit is lower, because the cells of a lumen then give a
  projection fewer independent values. The flow and the tail of a slab with a speckle of its
  own are multiplied by the unit V of the picture over the one that belongs to that speckle,
  so that a wide vessel reads one V in every slab.
- *The smooth face of a wide vessel* (:func:`evened`), for a preset that has a
  ``speckle_even``. The blood of a wide vessel changes the light so fast that the signal is
  near its most in every look, and the vessel is smooth in a picture where a capillary is
  grainy. Where the largest signal of a slab without its speckle is above the level of the
  form, a place keeps a share of its own speckle, the less the nearer that signal is to free
  flow, and has for the rest what the speckle makes of the places about it. So the vessel
  keeps its brightness and its profile. It is done in every volume, on the flow of a slab, on
  its tail and on what the scan shows of the vessels above it.
- *Tails.* A vessel leaves a copy of itself in every slab below it. The tail of a slab
  that does not begin at the inner surface is a second projection of the cells above
  its top that are seen (:func:`project` with ``above``), with a speckle of its own
  from the stream ``tail``, times the weight of the tail
  (:func:`~vivarium_eye_vessels.octa.compose.tail_weights`) and the tails setting of
  the scan: the copy of a vessel is that share of a picture value which the vessel
  could have had, with a grain of its own. The cells above the top of a slab are all of
  them, also those that no other slab shows because it ends higher.
- *Reflectance.* The flow and the tail of every volume are multiplied by what the
  reflectance of the scan makes of them
  (:func:`~vivarium_eye_vessels.octa.compose.reflectance`,
  :func:`~vivarium_eye_vessels.octa.compose.flow_factor`): signal strength, tilt,
  vignette and the shadows of floaters.
- *Dark lines and blinks.* In every volume the flow and the tail of a B-scan are
  multiplied by the gain of its dark line, and are nothing in a B-scan that a blink
  took. The B-scans of the first volume are the rows of a picture, those of the second
  its columns.
- *Merging and smoothing* (:func:`merged`). The volumes of a device that scans twice, with
  crossed fast axes, are merged by their mean, and a Gaussian of ``smooth_px`` pixels stands
  for all blur beyond the beam; across the rows of the picture it has the share
  ``smooth_across`` of that. So a line or a displaced B-scan of one of two volumes shows at
  half weight over what the other volume has there.
- *Sharp rows and others* (:func:`share_spread`, :func:`spread_out`), for a preset that has a
  ``sharpness``. A share of the flow of a slab is spread over the places about it. The share
  is one map for all slabs of a scan and changes from row to row and over the field: where it
  is large the fine vessels are faint and wide. The noise-free map has it as well.
- *Static noise, composition and removal.* Tissue that does not move gives a signal as
  well: every slab has the noise of the two depth zones of the preset, which the slabs
  of a scan share (:func:`~vivarium_eye_vessels.octa.compose.zone_fields`,
  :func:`~vivarium_eye_vessels.octa.compose.static_noise`), and none in the band of a
  blink. A slab shows the largest of its flow times the flow gain of its rule, its tail
  and its noise; where the device removes projections, flow is kept where it stands out
  from what is left of the tail (:func:`~vivarium_eye_vessels.octa.compose.composed`).
- *What a slab loses to the removal*, for a preset that has ``removal_loss``. A slab from
  which the device removes projections, and which has a tail, loses a share of its flow where
  the scan shows a vessel above it
  (:func:`~vivarium_eye_vessels.octa.compose.lost_to_removal`). What the scan shows there is
  one more projection of the cells above the top of the slab (:func:`project` with ``above``),
  with the speckle of these cells themselves, the stream ``speckle``: the numbers that they
  have in the picture of a slab above, not those of the tail. It is under the reflectance and
  the dark lines of its volume, merged and smoothed as a flow is. The slab before the removal
  loses nothing, and in a scan whose tails are off, where there is nothing to remove, no slab
  does. Under a preset with a ``removal_noise`` the static noise of the slab loses a level
  there as well, and is rougher
  (:func:`~vivarium_eye_vessels.octa.compose.noise_after_removal`), by the same projection and
  under the same conditions. With a ``removal_reach_um`` the loss and the noise go by the mean
  of that projection about the place (:func:`~vivarium_eye_vessels.octa.compose.above_about`),
  with a ``removal_power`` the loss by its power, and with a ``removal_noise_near`` the noise
  changes where the slab shows flow of its own
  (:func:`~vivarium_eye_vessels.octa.compose.share_of_own_flow`). Under one with a
  ``noise_beside_flow`` what then stands of the noise is the stronger the more flow the slab
  itself shows about the place (:func:`~vivarium_eye_vessels.octa.compose.rise_beside_flow`),
  its merged and smoothed flow before any loss.
- *What comes back of the loss*, for a preset that has a ``removal_even``. A share of the flow
  that the slab loses stands in it as a soft grey, by the mean of its own flow about the place
  (:func:`~vivarium_eye_vessels.octa.compose.back_from_removal`): under a wide vessel the slab
  is darker than beside it, and not black. It is added once the slab is composed.
- *What the removal leaves grey*, for a preset that has ``removal_grey``. Such a slab
  has a grey under the vessels above it, a faint copy of them, which is added once the
  slab is composed (:func:`~vivarium_eye_vessels.octa.compose.grey_of_removal`). Where
  the tails of the preset go by the calibre it is fainter for a thinner vessel, by the
  weight of the tail there. It goes by the same projection as the loss, so that a preset
  with either has one projection more and not two, and it lies where the loss acts and
  nowhere else: not on the slab before the removal, and not in a scan whose tails are
  off. Under a preset with a ``removal_near`` it is fainter where the slab shows little flow
  of its own about the place
  (:func:`~vivarium_eye_vessels.octa.compose.share_of_own_flow`).
- *A haze under the vessels above*, for a preset that has a ``removal_haze``. Such a slab has
  a soft grey about the places at which the scan shows vessels above it
  (:func:`~vivarium_eye_vessels.octa.compose.haze_of_removal`), by the same projection as the
  loss and under the same conditions, times the share that a ``removal_near`` leaves. It is
  laid on where the next one is.
- *A soft grey about the feet of rising venules*, for a preset that has a ``foot_grey``. A
  slab from which the device removes projections has it where the venules that drain a bed
  rise from it (:func:`~vivarium_eye_vessels.octa.compose.grey_at_feet`), in every scan. A
  volume has it where its A-scans read, under the reflectance and the dark lines as a flow
  is, and it is merged and smoothed as a flow. It is laid on in the last step but one, when
  the display has taken its backgrounds, before what is left below 0 becomes 0.
- *A faint grey ground in patches*, for a preset that has a ``veil``. Such a slab has it in
  patches of the tissue, the same in every scan of an eye
  (:func:`~vivarium_eye_vessels.octa.compose.grey_in_patches`), times the grain of the scan
  (:func:`~vivarium_eye_vessels.octa.compose.grain_of_scan`). It is added to the grey about
  the feet and goes the way of that one from there on.
- *Bright lines.* Movement between the repeats of a B-scan makes tissue that does not
  move look like flow. Every value of a slab below that of free flow, one V, rises
  towards it by the share that the bright lines and the raises of the scan have at the
  A-scan (:func:`~vivarium_eye_vessels.octa.motion.rise`), times what the slab holds of
  tissue there: the tissue between its bounds over 50 um, and 1 from 50 um on, counted
  from the inner surface down as the composition counts it for the static noise.
  Nothing rises in the band of a blink. The lines are laid on after the smoothing, so
  a line is one pixel sharp, and on the slab before the removal of projections as on
  the slab after it.
- *Display and export* (:func:`processed`, :func:`white_of_shot`, :func:`grey_levels`,
  :func:`exported`). The picture in units of V, times the display gain of the scan
  (:func:`gain_of_picture`; with the ``gain_rule`` "white" of the display the gain moves the
  white alone, below), loses the offsets of its rows and a local background where the software
  of the device takes them away (with ``background_most`` of the display above 0 the
  background of the picture held at so many V, with ``background_from`` that of what lies
  above so many V, and with ``background_wide`` a second one over a wider reach, and with
  ``row_offset_over_um`` the offset of a row is read about every place of it, and with the
  ``row_offset_rule`` "factor" taken from it as a factor; a slab without its projections
  loses, under a preset that has a ``removal_background``, that in the place of the first, and
  under one that has a ``removal_wide`` that in the place of the second), is mapped from black
  to white, bent by a gamma and by a ``shoulder``, cut to the grey levels of the device,
  resized to the export grid and, where the device writes JPEG files, taken through one. The
  white is a level of the preset, or on a device that sets it for every picture the level that
  puts a percentile of the superficial picture at a grey level; with the ``gain_rule`` "white"
  it lies as far above the black of the scan as that, divided by the gain. To the software a
  row that is darker than the rows about it is a row with an offset: where it takes the
  offsets of rows away, as under ``plex_3mm`` and ``plex_6mm``, the band of a blink is 0
  before the display and grey in the exported picture.

**The forms.** Thirty-six of the things above and of a scene are forms of a preset that are
off unless it has them (:mod:`~vivarium_eye_vessels.octa.presets`): ``clusters``, ``rows``,
``thin_power``, ``strokes_px`` and ``skew`` of the noise, the drift of the eye (``drift_um``
of the motion) and its seams (``seam_rate``), ``gaps``, ``removal_loss``, ``removal_grey``,
``removal_near``, ``removal_noise``, ``noise_beside_flow``, ``speckle_below``,
``speckle_even``, ``speckle_rule``, ``removal_background``, ``removal_haze``, ``foot_grey``,
``veil``, ``removal_power``, ``removal_reach_um``, ``removal_noise_near``, ``removal_even``,
``removal_wide``, ``smooth_across``, ``speckle_across``, ``sharpness``, ``background_most``,
``background_from``, ``background_wide``, ``row_offset_over_um``, ``row_offset_rule``,
``gain_rule`` and ``shoulder`` of the display, and ``uneven``, which acts on the signal of the
pieces of a scene. A form that is off leaves every array as it is, to the last bit.
``record["forms"]`` says which of them the pictures of a shot were made with.

**Which scans.** ``acquire`` takes every scan: the nominal scan of the device,
``Acquisition()``, which has the motion of the preset, and every scan that the randomiser
draws. ``Acquisition(motion=0)`` is the nominal scan without motion, and without a drift where
the preset has one, ``Acquisition(background=0, tails=0, motion=0)`` the scan with speckle and
nothing else, and ``QUIET`` the scan that shows the noise-free signal, but for what is the
preset's and no setting of a scan: the gaps of thin vessels, which every scan of a preset with
``gaps`` has, and its noise-free signal as well, the share of the flow that every scan of a
preset with a ``sharpness`` spreads, the same at every place of a scan without motion, which
the noise-free signal has too, and the greys of a slab that hang on no vessel above it, about
the feet of venules and in patches, which every picture under a preset with a ``foot_grey`` or
a ``veil`` has, where no blood flows too (``clean`` and ``linear`` do not have them). What
moved is in the record of a shot: the events and blinks of every volume, the strips, the
displacement of every B-scan, the shift of every A-scan, and maps of where a line was raised,
dimmed or lost.

**What a step checks.** ``acquire`` is the door: it refuses what is no scene, no seed and no
acquisition, a slab that the preset does not have, and a preset with a number that the chain
cannot compute with, each with a sentence that names it. :func:`check_scan` is the same door
without a scene: it says of a preset, a seed and the settings of a scan whether the chain
takes that scan, before a network is read or a picture made. The steps behind the door trust
their caller, who gives them what ``acquire`` would: a step that is called by itself with a
preset, a picture or a number that ``acquire`` would have refused raises whatever numpy, scipy
or Pillow make of it. Four things a step refuses by itself, because the wrong value would give
a wrong array without a word: a beam of a width below 0 (:func:`beam_sigmas_px`), an overlap
constant below 0 (:func:`cell_under_beam`), shifts that are not whole fine pixels for every
A-scan or that read beyond the fine grid of the scene (:func:`cells_at_a_scans`), and a slab
that the preset of the scene does not have (:func:`project`). And two because they would take
memory without bound: a speckle that is correlated over more than 500 um of depth
(:func:`speckle_normals`, :func:`project`), and a Gaussian filter with a sigma of more than
256 pixels of the grid that it filters, which is refused wherever the chain filters: the beam
(:func:`cell_under_beam`), the smoothing (:func:`merged`), the map and the blur of a sharpness
(:func:`share_spread`, :func:`spread_out`) and the backgrounds of a display
(:func:`processed`). The plan of the motion has refusals of its own, which ``acquire`` hands
on: a number of the motion of a preset with which no plan can be drawn, a scan with more
events, strips or blinks than it has lines, and a drift or a seam with steps that no A-scan
could follow.

**What a seed fixes.** ``acquire`` is a function of its arguments: the same call gives the
same arrays. A seed is a whole number from 0 up, of any size
(:func:`~vivarium_eye_vessels.octa.randomise.checked_seed`). It fixes the plan of the motion
of every volume and the strips, the speckle of every cell, the places of the gaps, how sharp
its rows and places are, the noise of every zone, the grain of a grey ground in patches, the
texture of the bright lines and the places of the shadows, each from a generator of its own: a
setting that switches one of them off leaves the others as they were. So what the scan of a
seed shows before its display (``linear``) is what the same scan shows without motion, in
every line that is neither displaced nor raised, dimmed or taken by a blink, and that the
smoothing does not reach from a line that is. The gaps of a preset carry a displacement one
line further: those of an A-scan follow from the looks of blood of the A-scans beside it in
the picture, those of a displaced line among them. A scan with a drift or with seams has
hardly a line that is not displaced, and under a preset with a ``sharpness`` the motion
changes every row: what such a scan has in common with the scan without motion are the random
numbers of its speckle, of its noise and of its gaps.

One slab asked for alone is the slab that it is together with the others. On a device
with a white for every picture the superficial slab is then computed for the white and
not returned.

**Another grid for the export.** Where ``export_pixels`` of a preset is not the number
of its A-scans, the picture of grey levels is resized to it (bicubic), and so are
``linear`` and ``clean``, so that all three lie on one grid. A bicubic resize overshoots
beside an edge. The grey levels are cut to 0 and 255 by their type; ``linear`` is cut at
0, below which no picture has a value, and ``clean`` at 0 and 1, the signal of free
flow.

``Acquisition`` and ``QUIET`` are those of
:mod:`~vivarium_eye_vessels.octa.randomise`. Lengths are um unless a name ends in
``_mm`` or ``_px``; a level of brightness is in units of V unless it is a signal, which
is relative to free flow.
"""

from __future__ import annotations

import copy
import dataclasses
import functools
import hashlib
import io
import math
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple, ParamSpec, TypeVar

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.signal import lfilter
from scipy.special import ndtr, ndtri

from vivarium_eye_vessels.octa import compose, motion, raster
from vivarium_eye_vessels.octa.compose import (
    _correlated,
    _inner_surface,
    _tissue_between,
)
from vivarium_eye_vessels.octa.presets import (
    _MOST_ALIKE,
    _MOST_SIGMA_PX,
    _MOST_SPECKLE_DEPTH_UM,
    LOOK_LAWS,
    PRESETS,
    SPECKLE_RULES,
    Display,
    Gaps,
    Preset,
    Sharpness,
    _weibull_quantile,
    forms_of,
    plateau_gain,
    speckle_of_slab,
)
from vivarium_eye_vessels.octa.randomise import (
    QUIET,
    Acquisition,
    checked_seed,
    generator,
)
from vivarium_eye_vessels.octa.scene import (
    FINE_PER_A_SCAN,
    Cell,
    Grid,
    Scene,
    check_preset,
)

# The index of a depth cell in the key of its random numbers: the number of the cell,
# counted from the inner limiting membrane of the layer model, plus this. A cell above
# that membrane has a number below 0, and a key holds no number below 0.
CELL_KEY = 1000
# The looks of blood by which a thin vessel has gaps in a depth cell are those of the
# cell and of so many cells above and below it.
GAP_REACH_CELLS = 2
# The arrays of a scene by which its vessels are known again: their places and depths,
# their lumens and flow weights, and what the network calls them.
_OF_A_PIECE = (
    "start",
    "end",
    "depth_um",
    "radius_um",
    "weight",
    "kind",
    "bed",
    "role",
    "strand",
)
# Along which axis of the eye each volume of a scan has its fast axis: the B-scans of
# the first are the rows of a picture, those of the second its columns.
FAST_AXES = ("x", "y")

# Full width at half maximum of a Gaussian over its sigma.
_FWHM_PER_SIGMA = 2.3548
# The travel of the beam during an A-scan is a box; a Gaussian of the same variance
# takes its place.
_BOX_TO_SIGMA = math.sqrt(12.0)
# A Gaussian filter ends this many sigmas from its centre.
_FILTER_SIGMAS = 4.0
# The speckle of a beam: A-scans that are alike by less than the first number have nothing
# in common, and a weight below the second, over the greatest, is left out.
_NOT_ALIKE, _LEAST_WEIGHT = 1e-12, 1e-4
# Where the beam finds less lumen than this in a cell, the lumen there has no looks.
_LEAST_LUMEN = 1e-6
# A number of looks within this of 1 is one look.
_ABOUT_ONE_LOOK = 1e-6
# The largest of n looks is the quantile of u^(1 / n): that number is kept inside these.
_LEAST_QUANTILE, _MOST_QUANTILE = 1e-300, 1.0 - 1e-16
# No more than this share of all places lies in a gap, however little blood is there.
_MOST_IN_GAPS = 0.95
# No more than this share of the flow of a slab is spread over the places about it.
_MOST_SPREAD = 0.8
# A level that changes over a length is drawn at places so many to the sigma of that length.
_PLACES_PER_SIGMA = 8
# The trend of the row means of a picture is taken with a Gaussian of this many rows.
_ROW_TREND_ROWS = 15.0
# Under the ``row_offset_rule`` "factor" the mean of a row counts as this at the least, in
# units of V, and the row is multiplied by no less and no more than these.
_LEAST_ROW_MEAN, _ROW_FACTORS = 1e-6, (0.2, 5.0)
# The places about a place whose speckle stands for its own over a wide vessel, under a preset
# with a ``speckle_even``: a Gaussian of this sigma, in A-scans, some two spots of a beam wide.
_EVEN_A_SCANS = 1.5
# The slab whose picture gives the white of a device that sets it for every picture.
_WHITE_SLAB = "superficial"
# The least gain of a scan by which the white of its display is divided.
_LEAST_GAIN = 1e-6
# The surface above which there is no vessel: a slab that begins there has no tail.
_INNER_SURFACE = "ILM"
# A bright line raises a slab by its whole share where the slab holds this much tissue,
# um, and by less in proportion where it holds less.
_TISSUE_OF_A_FULL_RISE_UM = 50.0
# The displacement of a B-scan is written into a record as a whole number of fine
# pixels: no more of them than such a number holds.
_MOST_WHOLE_PX = 2.0**62

_Arguments = ParamSpec("_Arguments")
_Result = TypeVar("_Result")


def _underflow_is_zero(
    function: Callable[_Arguments, _Result],
) -> Callable[_Arguments, _Result]:
    """The function, computed the same however numpy is set to report a number that is
    too small to hold. Vivarium makes numpy raise on one for the whole process; far from
    every lumen and deep in the lower tail of the speckle such a number is meant to
    be 0."""

    @functools.wraps(function)
    def computed(*args: _Arguments.args, **kwargs: _Arguments.kwargs) -> _Result:
        with np.errstate(under="ignore"):
            return function(*args, **kwargs)

    return computed


@_underflow_is_zero
def _in_32_bits(values: np.ndarray) -> np.ndarray:
    """A map as 32-bit numbers, as a shot holds it. What is too small for such a
    number, as the shadow of a floater is far from it, is the least that one can be,
    or 0."""
    return values.astype(np.float32)


def _no_longer_filter(sigma_px: float, what: str) -> None:
    """Refuse a Gaussian filter with a sigma of more pixels than a filter of the chain
    may have: its kernel is as long as its sigma, and takes memory with it."""
    if sigma_px > _MOST_SIGMA_PX:
        raise ValueError(
            f"{what} is a Gaussian with a sigma of no more than {_MOST_SIGMA_PX:g} "
            f"pixels of the grid that it filters; got {sigma_px!r}."
        )


# ----------------------------------------------------------------------------
# what a scan returns
# ----------------------------------------------------------------------------
@dataclass(frozen=True, eq=False)
class Shot:
    """What one scan of a scene returns, by the names of the slabs that were asked for.

    ``images`` are the exported pictures: grey levels as bytes, ``export_pixels`` of the
    preset a side, row 0 superior and column 0 at the smallest x. ``linear`` is each picture
    before the display curve, in units of V and times the display gain of the scan. ``clean``
    is the noise-free signal of the slab, 1 for free flow: the largest signal over the cells
    of the slab that an A-scan sees, in the geometry that was acquired, merged, smoothed and
    spread as the picture is, and the removal of projections neither takes something from it
    nor leaves a grey in it. Both are 32-bit numbers on the grid of the exported picture;
    where that is not the grid of the A-scans they are resized as the picture is, and what the
    resize makes beyond their range is cut off: ``linear`` is nowhere below 0 and ``clean``
    lies between 0 and 1. ``raw`` holds, for every slab from which the device removes
    projections, the picture of that slab before the removal, displayed as the picture is.

    ``record`` says what acted where: the name of the ``preset`` and the fields in which it
    differs from the preset of that name (``preset_changes``); the ``forms`` with which the
    picture was made, also where they are those of the preset of that name (``look_law``,
    ``speckle_pairs``, ``looks_rule``, ``speckle_depth_um``, ``looks_max``,
    ``tail_by_calibre_um``, ``scale_per_um``, ``clusters``, ``rows``, ``thin_power``,
    ``strokes_px`` and ``skew`` for the two noise zones, ``background_most``,
    ``background_from``, ``background_wide``, ``row_offset_over_um``, ``row_offset_rule``,
    ``gain_rule``, ``shoulder``, ``gaps``, which is None for a preset without them,
    ``drift_um``, ``drift_even``, ``drift_back``, ``seam_rate``, ``seam_um``, ``seam_again``,
    ``removal_loss``, ``removal_grey``, ``removal_near``, ``removal_noise``,
    ``noise_beside_flow``, ``speckle_below``, ``speckle_even``, ``speckle_rule``,
    ``removal_background``, ``removal_haze``, ``removal_power``, ``removal_reach_um``,
    ``removal_noise_near``, ``removal_even``, ``removal_wide``, ``smooth_across``,
    ``speckle_across``, ``foot_grey``, ``uneven``, ``veil`` and ``sharpness``, which are None
    for a preset without them); the ``seed``; the settings of the ``acquisition``; the width
    of the beam (``beam_um``), the ``plateau_gain`` of the scan, which is its unit V, and its
    ``white``; what the description of the ``network`` gives of the eye (``seed``, ``anat``,
    ``traits``); the ``field`` that was scanned (``centre_mm``: x and y, ``field_mm``,
    ``a_scans``) and ``scene_sha256``, one text for the vessels that can reach it, for the
    depths of its slabs and noise zones and for the feet of its soft grey, by which and by the
    preset :func:`check_shot` knows the scene again; the motion of the scan; maps of what
    acted where; and ``counts``. The counts are the ``lumen_fraction`` of each slab (the share
    of the field that lies over lumen in it), ``lumen_outside_slabs`` (the share of the lumen
    under the beam that lies in none of the slabs asked for), ``lumen_unseen`` (the share of
    the lumen of each slab that no A-scan sees, because it lies under ``looks_max`` looks of
    blood), ``segments_without_speed`` and ``segments_with_speed_0``.

    Of the motion the record has, for each of the ``volumes``: its ``fast_axis``; its
    ``events`` and its ``blinks`` as they were drawn
    (:class:`~vivarium_eye_vessels.octa.motion.Plan`); the displacement of each of its B-scans
    by its events, by the drift of the eye and by its seams together, without the strips, in
    um and rounded to whole fine pixels (``offset_um``, ``offset_px``: along x, along y); and
    ``shift_px``, the shift with which every A-scan of the volume read its cells: whole fine
    pixels along x and along y, of the shape (rows, columns, 2), the offset of its B-scan and
    the strips of its row and of its column together, rounded and limited to the reach of the
    scan. An A-scan with the shift (sx, sy) read the fine grid sx fine columns to the right of
    its own place and sy fine rows above it. ``strips`` lists the strips of the merged picture
    as they were drawn, and ``limited`` is the number of A-scans, counted in every volume,
    whose shift the reach cut: 0 where every A-scan read as far from its place as the plan
    asked.

    The maps lie on the grid of the A-scans: ``reflectance_log10`` (the logarithm, base 10, of
    the reflectance of the scan relative to the median scan) and under ``reflectance_parts``
    the four parts that it is the sum of (``signal``, ``vignette``, ``tilt``, ``floaters``);
    ``rise`` (the share by which the bright lines and the raises of the scan lift a value
    below that of free flow towards it, in a slab that holds 50 um of tissue or more; 0 in the
    band of a blink); ``line_gain`` (the gain of the dark lines: the mean over the volumes of
    the gain of the B-scan of the A-scan, 1 where none is dimmed); ``blink`` (whether a blink
    took the B-scan); ``displacement_um`` (how far from its own place the A-scan read, the
    greater of the two volumes); ``doubling_um`` (how far apart the two volumes of a device
    read for the A-scan: 0 where a strip displaces both alike, and on a device with one
    volume); and, by slab, three masks of where a tail acted: ``replica`` (the copy of a
    vessel above stands over flow and noise before the removal of projections),
    ``replica_left`` (what the removal leaves of it still does) and ``removed_flow`` (the
    removal took flow of the slab itself away, all of it). What a slab loses to the removal in
    part is in no mask: ``lost_to_removal`` has the share, 0 to 1, for every slab that can
    lose one under a preset with ``removal_loss``, and is empty in the record of any other
    scan. ``grey_of_removal`` has, in units of V and before the display gain of the scan, the
    grey that was added to such a slab under a preset with ``removal_grey``, by what the slab
    shows of its own flow where the preset has a ``removal_near``, and is empty in any other.
    ``back_from_removal`` has likewise what comes back of the loss under a preset with a
    ``removal_even``, and ``share_spread`` the share of the flow of every slab that the scan
    spread over the places about it, None for a preset without a ``sharpness``. The haze under
    the vessels above and the grey about the feet of rising venules are laid on after the
    backgrounds of the display: they are in ``images`` and in no other map of a shot.
    """

    images: dict[str, np.ndarray]
    linear: dict[str, np.ndarray]
    clean: dict[str, np.ndarray]
    raw: dict[str, np.ndarray]
    record: dict[str, Any]

    def __repr__(self) -> str:
        return (
            f"Shot(preset={self.record['preset']!r}, seed={self.record['seed']}, "
            f"slabs={list(self.images)})"
        )


class Sampled(NamedTuple):
    """The cells of a scene as the A-scans of one volume read them, each at the place
    to which it is displaced: for the cells that hold lumen (``cells``, their numbers
    from the top down) the noise-free ``signal`` relative to free flow, the ``lumen``
    share of the beam and the ``looks`` of the lumen under the beam, each as 32-bit
    numbers over (cells, rows, columns of a picture)."""

    cells: np.ndarray
    signal: np.ndarray
    lumen: np.ndarray
    looks: np.ndarray


class Projection(NamedTuple):
    """One volume of a scan, slab by slab, at its A-scans: the ``flow`` (the largest speckled
    signal over the cells of the slab that are seen), the same without speckle (``clean``),
    the ``looks`` that are seen in the slab, and two sums over the A-scans and the cells of
    the slab: of the ``lumen`` share of the beam, and of the part of it that is ``unseen``.
    Where a volume is projected for the tails of its slabs, or for what the removal of
    projections takes from them and leaves in them, the cells of a slab are those above its
    top."""

    flow: dict[str, np.ndarray]
    clean: dict[str, np.ndarray]
    looks: dict[str, np.ndarray]
    lumen: dict[str, float]
    unseen: dict[str, float]


# ----------------------------------------------------------------------------
# the beam and the overlap law
# ----------------------------------------------------------------------------
def beam_um(preset: Preset, acquisition: Acquisition) -> float:
    """The width of the beam of a scan, um, full width at half maximum: the beam of the
    preset with the defocus of the scan, added in quadrature.

    Without defocus it is the width of the preset to the last digit, the width for
    which a scene always keeps what was computed.
    """
    return math.hypot(preset.beam_fwhm_um, acquisition.defocus_um)


def beam_sigmas_px(preset: Preset, beam_fwhm_um: float) -> tuple[float, float]:
    """The sigmas of a beam of the width ``beam_fwhm_um`` on the fine grid of a preset,
    in fine pixels: across the fast axis of a volume, and along it.

    Along the fast axis the beam travels ``scan_duty`` pitches during an A-scan: a box
    of that length, in whose place a Gaussian of the same variance is taken. A width
    below 0 raises ``ValueError``.
    """
    if not beam_fwhm_um >= 0:
        raise ValueError(
            f"The width of a beam is a number of um, 0 or more; got {beam_fwhm_um!r}."
        )
    fine_um = 1000.0 * preset.field_mm / preset.a_scans / FINE_PER_A_SCAN
    across = float(beam_fwhm_um) / _FWHM_PER_SIGMA / fine_um
    travel = preset.scan_duty * FINE_PER_A_SCAN / _BOX_TO_SIGMA
    return across, float(np.hypot(across, travel))


def _array_axis_of_fast_axis(volume: int) -> int:
    """The axis of an array over (rows, columns) along which a volume scans fast: the
    B-scans of volume 0 are the rows of a picture, those of volume 1 its columns."""
    if volume not in (0, 1):
        raise ValueError(f"A scan has the volumes 0 and 1; got {volume!r}.")
    return 1 if volume == 0 else 0


def _under_gaussian(fine_map: np.ndarray, sigma_px: tuple[float, float]) -> np.ndarray:
    """A map of the fine grid under a Gaussian beam, with nothing beyond the grid."""
    return ndimage.gaussian_filter(fine_map, sigma_px, mode="constant")


def ends_of_filter(sigma_px: tuple[float, float]) -> tuple[int, int]:
    """How many pixels from its centre the filter of a beam ends along each of its two
    axes: beyond that the beam finds nothing of what lies there.

    ``sigma_px`` are the two sigmas of the beam (:func:`beam_sigmas_px`), in the order
    of the axes of the grid. Whatever lays a part of a grid under the beam again takes
    this many pixels about the part, as :func:`cell_under_beam` does about the lumen of
    a cell.
    """
    return (
        int(_FILTER_SIGMAS * sigma_px[0] + 0.5),
        int(_FILTER_SIGMAS * sigma_px[1] + 0.5),
    )


@_underflow_is_zero
def cell_under_beam(
    cell: Cell, sigma_px: tuple[float, float], overlap_b: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One depth cell of a scene under a beam, as three maps of the fine grid: the
    signal of the cell relative to free flow, the share of the beam that lies over
    lumen, and that share times the looks of the lumen.

    ``sigma_px`` are the two sigmas of the beam in fine pixels, in the order of the axes
    of the grid: the first from row to row (along y), the second from column to column
    (along a row of the grid, x). With o the lumen share and m the same weighted by
    flow, the signal is m / (B (1 - o) + o), B the overlap constant ``overlap_b``: the
    law of Su 2016 where every vessel has its full flow. The third map over the second
    is the mean number of looks of the lumen that the beam covers. The maps are 32-bit
    numbers, and 0 wherever the beam reaches no lumen of the cell. An overlap constant
    below 0 raises ``ValueError``: with it the signal of a cell would not be a share of
    free flow. So does a beam with a sigma of more than 256 fine pixels, whose filter
    would take memory with its width.
    """
    if not overlap_b >= 0:
        raise ValueError(
            "The overlap constant is the light that static tissue scatters, relative to "
            f"blood: 0 or more; got {overlap_b!r}."
        )
    _no_longer_filter(max(sigma_px), "The beam of a scan on the fine grid")
    shape = cell.cover.shape
    signal, lumen, looks = (np.zeros(shape, dtype=np.float32) for _ in range(3))
    rows, columns = (np.flatnonzero(cell.cover.any(axis=axis)) for axis in (1, 0))
    if not len(rows):
        return signal, lumen, looks
    # Beyond the reach of the filter from the nearest lumen every map is 0: the part
    # of the grid within that reach is all that has to be filtered.
    reach = ends_of_filter(sigma_px)
    part = (
        slice(max(int(rows[0]) - reach[0], 0), int(rows[-1]) + reach[0] + 1),
        slice(max(int(columns[0]) - reach[1], 0), int(columns[-1]) + reach[1] + 1),
    )
    cover = cell.cover[part].astype(np.float32) / raster.COVER_FULL
    over_lumen = _under_gaussian(cover, sigma_px)
    if cell.moving is cell.cover:
        moving = over_lumen
    else:
        moving = _under_gaussian(
            cell.moving[part].astype(np.float32) / raster.COVER_FULL, sigma_px
        )
    static = overlap_b * (1.0 - over_lumen) + over_lumen
    np.divide(moving, static, out=signal[part], where=static > 0)
    lumen[part] = over_lumen
    looks[part] = _under_gaussian(
        cover * (cell.looks[part].astype(np.float32) / raster.LOOKS_ONE), sigma_px
    )
    return signal, lumen, looks


# ----------------------------------------------------------------------------
# sampling
# ----------------------------------------------------------------------------
def _places_read(grid: Grid, shifts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Where the A-scans of a volume read the fine grid of a scene through their shifts:
    for every A-scan the first of the two fine rows and the first of the two fine
    columns that meet at the place to which it is displaced.

    An A-scan with the shift (sx, sy) reads sx fine columns to the right of its own
    place and sy fine rows above it. ``ValueError`` is raised for shifts that are not
    whole numbers for every A-scan, and for one that reads beyond the grid."""
    scans, f = grid.a_scans, FINE_PER_A_SCAN
    given = np.asarray(shifts)
    if given.shape != (scans, scans, 2) or given.dtype.kind not in "iu":
        raise ValueError(
            "The shifts of a volume are whole fine pixels along x and along y for every "
            f"A-scan, of the shape {(scans, scans, 2)}; got an array of the type "
            f"{given.dtype} and the shape {given.shape}."
        )
    moved = given.astype(np.int64)
    before_centre = grid.margin_px + f * np.arange(scans) + f // 2 - 1
    rows = before_centre[:, None] - moved[..., 1]
    columns = before_centre[None, :] + moved[..., 0]
    least = min(int(rows.min()), int(columns.min()))
    if least < 0 or max(int(rows.max()), int(columns.max())) + 1 >= grid.side_px:
        raise ValueError(
            "A shift of a volume reads the cells beyond the fine grid of the scene, "
            f"which reaches {grid.margin_px} fine pixels beyond the field on every side."
        )
    return rows, columns


def mostly_displaced(shifts: np.ndarray) -> bool:
    """Whether more than half of the A-scans of a volume are displaced, by the shifts of
    the volume (:func:`~vivarium_eye_vessels.octa.motion.shifts`).

    The few B-scans that an event displaces are read in the parts of the fine grid that
    they need, beside what a scene keeps for the scan without a displacement. Of a
    volume that is mostly displaced, as nearly every volume of a scan with a drift is,
    next to nothing would be read of what is kept: its A-scans read the whole grid,
    once, each at its place. The acquisition and the labels ask this of a volume, and
    what they give is the same either way.
    """
    moved = (np.asarray(shifts) != 0).any(axis=-1)
    return 2 * int(np.count_nonzero(moved)) > moved.size


class PartOfGrid(NamedTuple):
    """Some displaced A-scans of a volume, with the part of the fine grid of a scene that
    has to lie under the beam for what they read.

    ``row`` and ``column`` name the A-scans in the picture, and ``rows`` and ``columns``
    are the fine rows and the fine columns of the part.
    """

    row: np.ndarray
    column: np.ndarray
    rows: slice
    columns: slice


def _runs(lines: np.ndarray) -> list[np.ndarray]:
    """Lines in rising order as runs of neighbours."""
    if not len(lines):
        return []
    return np.split(lines, np.flatnonzero(np.diff(lines) > 1) + 1)


def parts_to_lay_again(
    grid: Grid, shifts: np.ndarray, read_px: tuple[int, int], reach_px: tuple[int, int]
) -> list[PartOfGrid]:
    """The displaced A-scans of a volume in groups, each with the part of the fine grid
    that has to lie under the beam for it; none for a volume without a displaced A-scan.

    ``shifts`` is the shift of every A-scan of the volume. ``read_px`` says at which of
    its four fine pixels along either axis an A-scan is read, by the first and the one
    after the last: the acquisition reads the two that meet at its centre, (1, 3), and
    the labels read all four, (0, 4). A part has ``reach_px`` fine pixels more on every
    side, from row to row and from column to column: with as many as the filter of the
    beam reaches (:func:`ends_of_filter`) the maps are there what they are on the whole
    grid.

    Displaced B-scans and strips are runs of rows or of columns: the rows of which more
    than half is displaced are grouped by runs of neighbours, and what else is
    displaced by runs of neighbouring columns.
    """
    moved = (shifts != 0).any(axis=-1)
    whole_rows = 2 * moved.sum(axis=1) > moved.shape[1]
    groups = []
    for run in _runs(np.flatnonzero(whole_rows)):
        of_run, column = np.nonzero(moved[run])
        groups.append((run[of_run], column))
    rest = moved & ~whole_rows[:, None]
    for run in _runs(np.flatnonzero(rest.any(axis=0))):
        row, of_run = np.nonzero(rest[:, run])
        groups.append((row, run[of_run]))
    parts = []
    for row, column in groups:
        first_row = grid.margin_px + FINE_PER_A_SCAN * row - shifts[row, column, 1]
        first_column = grid.margin_px + FINE_PER_A_SCAN * column + shifts[row, column, 0]
        rows, columns = (
            slice(
                max(int(first.min()) + read_px[0] - reach, 0),
                int(first.max()) + read_px[1] + reach,
            )
            for first, reach in zip((first_row, first_column), reach_px)
        )
        parts.append(PartOfGrid(row, column, rows, columns))
    return parts


def cell_in_parts(
    scene: Scene, k: int, parts: Sequence[PartOfGrid], sigma_px: tuple[float, float]
) -> Iterator[tuple[np.ndarray, tuple[np.ndarray, np.ndarray, np.ndarray]] | None]:
    """The depth cell ``k`` of a scene in some parts of the fine grid, one after the other
    as they are asked for: its cover there, and its three maps under the beam
    (:func:`cell_under_beam`); None for a part in which the cell has no lumen."""
    cell = scene.cell(k)
    for part in parts:
        at = part.rows, part.columns
        cover = cell.cover[at]
        if not cover.any():
            yield None
            continue
        moving = cover if cell.moving is cell.cover else cell.moving[at]
        of_part = Cell(cover, moving, cell.looks[at])
        yield cover, cell_under_beam(of_part, sigma_px, scene.preset.overlap_b)


def _at_centres(fine_map: np.ndarray, rows: np.ndarray, columns: np.ndarray) -> np.ndarray:
    """A map of the fine grid at A-scans: the mean of the four fine pixels that meet at
    the centre of each, of which ``rows`` and ``columns`` give the first row and the
    first column. It is the reading of ``Grid.at_a_scans``, at places that are given."""
    return 0.25 * (
        fine_map[rows, columns]
        + fine_map[rows + 1, columns]
        + fine_map[rows, columns + 1]
        + fine_map[rows + 1, columns + 1]
    )


def _read_displaced(
    scene: Scene,
    still: Sampled,
    sigma_px: tuple[float, float],
    shifts: np.ndarray,
    rows: np.ndarray,
    columns: np.ndarray,
) -> Sampled:
    """The cells of a volume with its displaced A-scans read at their places: those of
    the scan without a displacement (``still``), and for the A-scans that are displaced
    the maps of every cell under the beam, laid again in the parts of the fine grid
    that those A-scans read."""
    centre = FINE_PER_A_SCAN // 2
    parts = parts_to_lay_again(
        scene.grid, shifts, (centre - 1, centre + 1), ends_of_filter(sigma_px)
    )
    signal, lumen, looks = map(np.array, (still.signal, still.lumen, still.looks))
    for number, k in enumerate(still.cells):
        for part, laid in zip(parts, cell_in_parts(scene, int(k), parts, sigma_px)):
            here = number, part.row, part.column
            if laid is None:
                signal[here] = lumen[here] = looks[here] = 0.0
                continue
            _, fine = laid
            at = (
                rows[part.row, part.column] - part.rows.start,
                columns[part.row, part.column] - part.columns.start,
            )
            under_beam = _at_centres(fine[1], *at)
            signal[here] = _at_centres(fine[0], *at)
            lumen[here] = under_beam
            looks[here] = np.divide(
                _at_centres(fine[2], *at),
                under_beam,
                out=np.zeros_like(under_beam),
                where=under_beam > _LEAST_LUMEN,
            )
    for array in (signal, lumen, looks):
        array.flags.writeable = False
    return Sampled(still.cells, signal, lumen, looks)


@_underflow_is_zero
def cells_at_a_scans(
    scene: Scene, beam_fwhm_um: float, volume: int, shifts: np.ndarray | None = None
) -> Sampled:
    """The cells of a scene as the A-scans of a volume read them under a beam of the
    width ``beam_fwhm_um``.

    ``volume`` is 0 for the volume whose fast axis lies along x and 1 for the one whose
    fast axis lies along y. Every map of :func:`cell_under_beam` is read at the centre
    of each A-scan, as the mean of the four fine pixels that meet there; the looks are
    the sampled third map over the sampled lumen share, and 0 where the beam finds
    next to no lumen. The scene keeps the result for the width of the beam.

    ``shifts`` gives the place at which every A-scan of a volume with displaced B-scans
    reads (:func:`~vivarium_eye_vessels.octa.motion.shifts`): whole fine pixels along x
    and along y, of the shape (rows, columns, 2). An A-scan with the shift (sx, sy)
    reads the maps at the fine column c + sx and the fine row r - sy of its own place
    (r, c). The A-scans without a shift have what the scene keeps for the scan without
    a displacement, and the maps are computed again only in the parts of the fine grid
    that the others read: the arrays are those of the maps of the whole grid, read
    through the shifts. Of a volume that is mostly displaced (:func:`mostly_displaced`)
    every A-scan reads the maps of the whole grid so, and the scene keeps nothing of it.
    Without ``shifts``, and where no A-scan is displaced, the result is what the scene
    keeps.

    The arrays cannot be written to. ``ValueError`` is raised for a volume that is
    neither 0 nor 1, for shifts of another shape or kind, and for a shift that reads
    beyond the fine grid of the scene.
    """
    fast = _array_axis_of_fast_axis(volume)
    read_at = None if shifts is None else _places_read(scene.grid, shifts)

    def sigmas() -> tuple[float, float]:
        across, along = beam_sigmas_px(scene.preset, beam_fwhm_um)
        return (across, along) if fast == 1 else (along, across)

    def read(at_a_scans: Callable[[np.ndarray], np.ndarray]) -> Sampled:
        grid, preset = scene.grid, scene.preset
        sigma_px = sigmas()
        cells = grid.k_top + np.flatnonzero(scene.occupied)
        shape = (len(cells), grid.a_scans, grid.a_scans)
        signal, lumen, looks = (np.zeros(shape, dtype=np.float32) for _ in range(3))
        for number, k in enumerate(cells):
            fine = cell_under_beam(scene.cell(int(k)), sigma_px, preset.overlap_b)
            signal[number] = at_a_scans(fine[0])
            lumen[number] = at_a_scans(fine[1])
            np.divide(
                at_a_scans(fine[2]),
                lumen[number],
                out=looks[number],
                where=lumen[number] > _LEAST_LUMEN,
            )
        return Sampled(cells, signal, lumen, looks)

    if read_at is not None and mostly_displaced(shifts):
        displaced = read(lambda fine_map: _at_centres(fine_map, *read_at))
        for array in (displaced.signal, displaced.lumen, displaced.looks):
            array.flags.writeable = False
        return displaced
    still = scene.cached(
        beam_fwhm_um,
        ("cells at the A-scans", volume),
        lambda: read(scene.grid.at_a_scans),
    )
    if read_at is None or not np.any(shifts):
        return still
    return _read_displaced(scene, still, sigmas(), np.asarray(shifts), *read_at)


# ----------------------------------------------------------------------------
# the gaps of thin vessels
# ----------------------------------------------------------------------------
def _most_about(a_map: np.ndarray, step_px: int) -> np.ndarray:
    """The largest value of a map over the 3 x 3 places about each of its pixels that
    lie ``step_px`` pixels apart, of those that lie on the map."""
    for axis in (0, 1):
        rolled = np.moveaxis(a_map, axis, 0)
        most = np.array(rolled)
        np.maximum(most[step_px:], rolled[:-step_px], out=most[step_px:])
        np.maximum(most[:-step_px], rolled[step_px:], out=most[:-step_px])
        a_map = np.moveaxis(most, 0, axis)
    return a_map


def looks_about(blood: Sequence[np.ndarray], per_a_scan_px: int = 1) -> np.ndarray:
    """The looks of blood by which a vessel has gaps, at every pixel of a map of one depth
    cell: with ``blood`` and ``per_a_scan_px`` as :func:`share_in_gaps` takes them, the sum of
    the maps in the A-scan of the 3 x 3 about the place that has the most."""
    looks = np.zeros(blood[0].shape)
    for of_cell in blood:
        looks += of_cell
    return _most_about(looks, per_a_scan_px)


def _blood_near(sampled: Sampled, k: int) -> list[np.ndarray]:
    """The looks of blood in the cell ``k`` of a volume and in those that lie no more than
    ``GAP_REACH_CELLS`` above or below it, at every A-scan: each a map."""
    near = np.flatnonzero(np.abs(sampled.cells - k) <= GAP_REACH_CELLS)
    return [sampled.lumen[m].astype(np.float64) * sampled.looks[m] for m in near]


@_underflow_is_zero
def share_in_gaps(
    blood: Sequence[np.ndarray], gaps: Gaps, per_a_scan_px: int = 1
) -> np.ndarray:
    """The share of all places of a depth cell at which a vessel shows no flow because
    no red cell passed in any of its looks, at every pixel of a map.

    ``blood`` are the looks of blood, the lumen share of the beam times the looks of
    that lumen, of the cell itself and of the cells that lie no more than
    ``GAP_REACH_CELLS`` = 2 above or below it, each as a map of one shape. With n their
    sum in the A-scan of the 3 x 3 about the place that has the most, the share is
    exp(-(n / ``looks``)^``power``) of the
    :class:`~vivarium_eye_vessels.octa.presets.Gaps`, and 0.95 at the most.
    ``per_a_scan_px`` is the number of pixels of the map from one A-scan to the next: 1
    for the A-scans themselves, more on a finer grid.
    """
    with np.errstate(over="ignore"):
        fallen = (looks_about(blood, per_a_scan_px) / gaps.looks) ** gaps.power
    return np.minimum(np.exp(-fallen), _MOST_IN_GAPS)


@_underflow_is_zero
def with_gaps(sampled: Sampled, gaps: Gaps, seed: int, volume: int) -> Sampled:
    """The cells of a volume as its A-scans read them, with the signal that the gaps of
    thin vessels leave.

    ``sampled`` are the cells of the volume (:func:`cells_at_a_scans`). One random field
    over its A-scans says where its gaps lie, for every cell alike: standard normal
    numbers of the generator of the seed, the stream ``gaps`` and the key (``volume``,
    0), under a Gaussian of ``width_px`` that is wrapped at the edges, divided by their
    standard deviation. In a cell in which the share p of all places has no red cell
    (:func:`share_in_gaps`) the gap at a place is

        clip((field - quantile of the normal law at 1 - p) / ``soft`` + 0.5, 0, 1)

    and the signal there is multiplied by 1 - (1 - ``left``) x gap. The lumen and its
    looks stay as they are: a vessel without a red cell is a vessel all the same, and
    what lies in its shadow stays there. The arrays cannot be written to.
    """
    shape = sampled.signal.shape[1:]
    normals = generator(seed, "gaps", volume, 0).standard_normal(shape)
    field = _correlated(normals, gaps.width_px)
    signal = np.empty_like(sampled.signal)
    for number, k in enumerate(sampled.cells):
        share = share_in_gaps(_blood_near(sampled, k), gaps)
        # the quantile at 1 - p is that at p with the other sign, and keeps the digits
        # that 1 - p loses where a wide vessel has next to no gap
        with np.errstate(over="ignore", divide="ignore"):
            gap = np.clip((field + ndtri(share)) / gaps.soft + 0.5, 0.0, 1.0)
        signal[number] = sampled.signal[number] * (1.0 - (1.0 - gaps.left) * gap)
    signal.flags.writeable = False
    return sampled._replace(signal=signal)


# ----------------------------------------------------------------------------
# looks and speckle
# ----------------------------------------------------------------------------
@_underflow_is_zero
def looks_seen(
    lumen: np.ndarray, looks: np.ndarray, above: np.ndarray, looks_max: float
) -> np.ndarray:
    """The looks of one depth cell that an A-scan sees, at every A-scan.

    ``lumen`` is the share of the beam over lumen in the cell and ``looks`` the looks
    of that lumen; their product is the looks of blood in the cell. ``above`` is the
    sum of the looks of blood in the cells above. An A-scan sees the first
    ``looks_max`` looks of blood: all the looks of the cell where fewer lie above it
    with its own, none where ``looks_max`` or more lie above, and in between the part
    that is left. Without a limit (``looks_max`` infinite) every look is seen.
    """
    blood = lumen.astype(np.float64) * looks
    share = np.zeros_like(blood)
    if math.isfinite(looks_max):
        np.divide(looks_max - above, blood, out=share, where=blood > 0)
        np.clip(share, 0.0, 1.0, out=share)
    else:
        share[blood > 0] = 1.0
    return looks * share


def _depth_weights(depth_um: float) -> np.ndarray:
    """The weights with which the normal numbers of the cells about a cell make up its
    own, for a speckle that is correlated in depth with the full width at half maximum
    ``depth_um``: a Gaussian that ends four sigmas from its centre, divided by the root
    of the sum of its squares. One weight of 1 where a cell stands alone. A width above
    the 500 um that an acquisition takes at most raises ``ValueError``: the weights of
    a width without bound would take memory without bound."""
    if depth_um > _MOST_SPECKLE_DEPTH_UM:
        raise ValueError(
            "The speckle of a cell is correlated over no more than "
            f"{_MOST_SPECKLE_DEPTH_UM:g} um of depth (speckle_depth_um); got {depth_um!r}."
        )
    sigma_cells = depth_um / _FWHM_PER_SIGMA / raster.DZ_UM
    reach = int(_FILTER_SIGMAS * sigma_cells + 0.5)
    if not reach:
        return np.ones(1)
    away = np.arange(-reach, reach + 1)
    weights = np.exp(-0.5 * (away / sigma_cells) ** 2)
    return weights / math.sqrt(float((weights * weights).sum()))


@functools.lru_cache(maxsize=8)
def _beam_weights(corr: float) -> np.ndarray:
    """The weights of a mean over independent standard normal numbers by which numbers m
    apart are alike by ``corr`` ^ (m^2), and standard normal again.

    The likeness by the distance has a spectrum that is above 0 everywhere for a ``corr``
    below 1, and the weights are the numbers whose spectrum is the root of it. They are the
    same on either side and are left out from where they are below a ten-thousandth
    of the greatest. A ``corr`` above ``_MOST_ALIKE`` raises ``ValueError``: the weights of a
    likeness without bound would take memory without bound."""
    if corr > _MOST_ALIKE:
        raise ValueError(
            f"The speckle of neighbours is alike by no more than {_MOST_ALIKE:g} along a row "
            "under the rule 'beam' (speckle_corr), and between B-scans (speckle_across); got "
            f"{corr!r}."
        )
    if corr == 0:
        return np.ones(1)
    # so many numbers in a circle that those half a circle apart have nothing in common
    half = math.ceil(math.sqrt(math.log(_NOT_ALIKE) / math.log(corr))) + 32
    away = np.arange(2 * half)
    away = np.minimum(away, 2 * half - away)
    with np.errstate(under="ignore"):
        alike = np.exp(math.log(corr) * away.astype(np.float64) ** 2)
        root = np.sqrt(np.maximum(np.fft.rfft(alike).real, 0.0))
        weights = np.fft.irfft(root, 2 * half)[:half]
    reach = int(np.flatnonzero(np.abs(weights) >= _LEAST_WEIGHT * weights[0])[-1])
    weights = np.concatenate([weights[reach:0:-1], weights[: reach + 1]])
    return weights / math.sqrt(float((weights * weights).sum()))


def _series_of_cell(
    seed: int,
    stream: str,
    volume: int,
    cell: int,
    shape: tuple[int, int],
    corr: float,
    rule: str = "chain",
    across: float = 0.0,
) -> np.ndarray:
    """The normal numbers of the generator of one cell of one volume, as a stationary
    series along the fast axis of the volume, by the ``rule`` of the speckle, and alike by
    ``across`` between neighbouring B-scans, as the spots of a beam overlap."""
    along = _array_axis_of_fast_axis(volume)
    if across > 0:
        weights = _beam_weights(float(across))
        beside = len(weights) // 2
        wider = tuple(n + 2 * beside * (axis != along) for axis, n in enumerate(shape))
        series = _series_of_cell(seed, stream, volume, cell, wider, corr, rule)
        series = ndimage.correlate1d(series, weights, axis=1 - along, mode="constant")
        return np.take(series, range(beside, beside + shape[1 - along]), axis=1 - along)
    numbers = generator(seed, stream, volume, int(cell) + CELL_KEY)
    if rule == "beam":
        weights = _beam_weights(float(corr))
        reach = len(weights) // 2
        wider = tuple(n + 2 * reach * (axis == along) for axis, n in enumerate(shape))
        drawn = numbers.standard_normal(wider)
        held = [slice(None), slice(None)]
        held[along] = slice(reach, reach + shape[along])
        return ndimage.correlate1d(drawn, weights, axis=along, mode="constant")[tuple(held)]
    if rule != "chain":
        raise ValueError(
            f"The rule of the speckle is one of {list(SPECKLE_RULES)}; got {rule!r}."
        )
    drawn = numbers.standard_normal(shape)
    if corr == 0:
        return drawn
    fresh = math.sqrt(1.0 - corr * corr)
    first = np.take(drawn, [0], axis=along)
    series, _ = lfilter([fresh], [1.0, -corr], drawn, axis=along, zi=(1.0 - fresh) * first)
    return series


def speckle_normals(
    seed: int,
    stream: str,
    volume: int,
    cell: int,
    shape: tuple[int, int],
    corr: float,
    depth_um: float = 0.0,
    rule: str = "chain",
    across: float = 0.0,
) -> np.ndarray:
    """The standard normal numbers from which the speckle of one depth cell of one
    volume is made: one for every A-scan, over the rows and columns of a picture.

    They come from the generator of the cell: that of the seed, the stream
    (``"speckle"``), the volume and the number of the cell plus ``CELL_KEY``. Along
    the fast axis of the volume, which for volume 0 runs along the rows of a picture
    and for volume 1 along its columns, they are a stationary series with the
    correlation ``corr`` between neighbours, and by the ``rule`` "chain" with corr^m
    between A-scans m apart: z[m] = corr z[m - 1] + sqrt(1 - corr^2) e[m] with z[0] =
    e[0]. By the rule "beam" it is corr^(m^2): every number is a weighted mean of
    independent ones about it, of which as many lie beyond both ends of a row as the
    weights reach. Along the slow axis they are independent, or, with ``across`` above 0,
    alike by across^(m^2) between B-scans m apart, in the same way.

    With ``depth_um`` above 0 the speckle is correlated in depth as well: the numbers
    of a cell are then a Gaussian mean, of that full width at half maximum, of the
    series of the cells about it, by their absolute numbers, divided by the root of
    the sum of the squared weights. They are standard normal again, and the same
    whatever cells a scene holds. A ``depth_um`` above 500 um, a ``rule`` that is none, an
    ``across`` above 0.9999 and, by the rule "beam", a ``corr`` above it raise ``ValueError``.
    """
    weights = _depth_weights(depth_um)
    reach = len(weights) // 2
    if not reach:
        return _series_of_cell(seed, stream, volume, cell, shape, corr, rule, across)
    total = np.zeros(shape)
    for k, weight in zip(range(cell - reach, cell + reach + 1), weights):
        total += weight * _series_of_cell(seed, stream, volume, k, shape, corr, rule, across)
    return total


class _Normals:
    """The normal numbers of the speckle of one volume, cell by cell from the top: those
    of :func:`speckle_normals`, with the series of a cell made once where the speckle
    is correlated in depth."""

    def __init__(
        self,
        seed: int,
        stream: str,
        volume: int,
        shape: tuple[int, int],
        corr: float,
        depth_um: float,
        rule: str,
        across: float,
    ) -> None:
        self._of = (seed, stream, volume)
        self._as = (shape, corr, rule, across)
        self._shape = shape
        self._weights = _depth_weights(depth_um)
        self._series: dict[int, np.ndarray] = {}

    def of_cell(self, cell: int) -> np.ndarray:
        """The normal numbers of a cell, at every A-scan."""
        reach = len(self._weights) // 2
        if not reach:
            return _series_of_cell(*self._of, cell, *self._as)
        for held in [k for k in self._series if k < cell - reach]:
            del self._series[held]
        total = np.zeros(self._shape)
        for k, weight in zip(range(cell - reach, cell + reach + 1), self._weights):
            if k not in self._series:
                self._series[k] = _series_of_cell(*self._of, k, *self._as)
            total += weight * self._series[k]
        return total


@_underflow_is_zero
def largest_look(
    normals: np.ndarray,
    looks: np.ndarray,
    speckle_cv: float,
    law: str = "lognormal",
    pairs: int = 1,
) -> np.ndarray:
    """The speckle of a cell: at every A-scan the largest of its looks, each a number
    of mean 1 with the coefficient of variation ``speckle_cv``, by the ``law`` of one
    look.

    ``normals`` are standard normal numbers and ``looks`` the looks that are seen, a
    whole number or a fraction. The largest of n numbers has the distribution function
    F^n, so the quantile of the largest at N(z) is that of one number at N(z)^(1 / n).
    Under the law "lognormal" the result is exp(sd q - sd^2 / 2) with q that quantile
    of the normal distribution and sd^2 = ln(1 + ``speckle_cv``^2); one look gives
    q = z, and ``pairs`` is not read. Under the law "weibull" it is the quantile, at
    N(z)^(1 / n), of the mean of ``pairs`` Weibull variates (1, 2 or 3). Where no look
    is seen the number means nothing. A law that is neither raises ``ValueError``.
    """
    if law == "lognormal":
        sd = math.sqrt(math.log(1.0 + speckle_cv * speckle_cv))
        quantile = np.array(normals, dtype=np.float64)
        several = (looks > 0) & (np.abs(looks - 1.0) > _ABOUT_ONE_LOOK)
        if several.any():
            of_one = np.clip(ndtr(quantile[several]), _LEAST_QUANTILE, 1.0)
            with np.errstate(over="ignore"):
                of_largest = of_one ** (1.0 / looks[several])
            quantile[several] = ndtri(np.clip(of_largest, _LEAST_QUANTILE, _MOST_QUANTILE))
        return np.exp(sd * quantile - 0.5 * sd * sd)
    if law != "weibull":
        raise ValueError(f"The law of a look is one of {list(LOOK_LAWS)}; got {law!r}.")
    share = ndtr(np.asarray(normals, dtype=np.float64))
    if speckle_cv == 0:
        return np.ones(share.shape)
    several = (looks > 0) & (np.abs(looks - 1.0) > _ABOUT_ONE_LOOK)
    if several.any():
        of_one = np.clip(share[several], _LEAST_QUANTILE, 1.0)
        with np.errstate(over="ignore"):
            share[several] = of_one ** (1.0 / looks[several])
    np.clip(share, _LEAST_QUANTILE, _MOST_QUANTILE, out=share)
    return _weibull_quantile(share, float(speckle_cv), pairs)


# ----------------------------------------------------------------------------
# projection, merging and smoothing
# ----------------------------------------------------------------------------
@_underflow_is_zero
def project(
    scene: Scene,
    sampled: Sampled,
    seed: int,
    volume: int,
    speckle_cv: float | Mapping[str, float],
    slabs: Sequence[str],
    looks_max: float | None = None,
    stream: str = "speckle",
    above: bool = False,
) -> Projection:
    """One volume of a scan of a scene, projected into the slabs ``slabs``.

    ``sampled`` are the cells as the A-scans of the volume read them
    (:func:`cells_at_a_scans`) and ``speckle_cv`` the speckle of one look in this scan: that
    of the preset times the speckle setting, or for every slab by its name one of its own
    (``presets.speckle_of_slab``); 0 gives no speckle. From the top cell down, the looks that
    each A-scan sees are counted (:func:`looks_seen`; with ``looks_max`` of the preset unless
    another is given), the signal of the cell is multiplied by the largest of the looks
    (:func:`largest_look`, on the normal numbers of the ``stream`` and by the law of a look of
    the preset), and each slab keeps the largest value over its cells that are seen. A cell
    belongs to a slab at an A-scan as the scene says (``Slab.holds``).

    With ``above`` a slab takes, in the place of its own cells, the cells above its top:
    what the vessels over a slab would show, of which their tail in the slab is made (on
    the stream ``"tail"``, a speckle of its own under the same looks), and what they do
    show in the scan, by which the slab loses a share of its flow to the removal of
    projections and is left with a copy (on the stream ``"speckle"``, that of the cells
    themselves). A slab from the inner surface has no cell above its top and takes
    nothing.

    Under a preset with a ``speckle_even`` the flow that is returned has it (:func:`evened`).

    Where a slab has no cell that is seen, everything is 0. A slab that is named twice
    is one slab, and one that the preset of the scene does not have raises
    ``ValueError``.
    """
    grid, preset = scene.grid, scene.preset
    shape = (grid.a_scans, grid.a_scans)
    for name in slabs:
        if not isinstance(name, str) or name not in scene.slabs:
            raise ValueError(_no_such_slab(preset, name))
    if looks_max is None:
        looks_max = preset.looks_max
    names = list(dict.fromkeys(slabs))
    cv_of = {
        name: speckle_cv[name] if isinstance(speckle_cv, Mapping) else speckle_cv
        for name in names
    }
    normals = None
    if any(cv > 0 for cv in cv_of.values()):
        normals = _Normals(
            seed,
            stream,
            volume,
            shape,
            preset.speckle_corr,
            preset.speckle_depth_um,
            preset.speckle_rule,
            preset.speckle_across,
        )
    flow, clean, looks = ({name: np.zeros(shape) for name in names} for _ in range(3))
    lumen, unseen = ({name: 0.0 for name in names} for _ in range(2))
    blood_above = np.zeros(shape)
    for number, k in enumerate(sampled.cells):
        under_beam = sampled.lumen[number].astype(np.float64)
        of_lumen = sampled.looks[number]
        are_seen = looks_seen(under_beam, of_lumen, blood_above, looks_max)
        blood_above += under_beam * of_lumen
        seen = are_seen > 0
        signal = sampled.signal[number].astype(np.float64)
        taken = {}
        for name in names:
            slab = scene.slabs[name]
            taken[name] = int(k) < slab.first if above else slab.holds(int(k))
        value_at = dict.fromkeys(cv_of.values(), signal)
        # the speckle of a cell is drawn where a slab takes a place at which it is seen
        if normals is not None and any((seen & inside).any() for inside in taken.values()):
            drawn = normals.of_cell(int(k))
            value_at = {
                cv: signal
                * largest_look(drawn, are_seen, cv, preset.look_law, preset.speckle_pairs)
                for cv in value_at
            }
        share_seen = np.ones(shape)
        np.divide(are_seen, of_lumen, out=share_seen, where=of_lumen > 0)
        hidden = under_beam * (1.0 - share_seen)
        for name, inside in taken.items():
            lumen[name] += float(under_beam[inside].sum())
            unseen[name] += float(hidden[inside].sum())
            picked = seen & inside
            if picked.any():
                value = value_at[cv_of[name]]
                np.maximum(flow[name], np.where(picked, value, 0.0), out=flow[name])
                np.maximum(clean[name], np.where(picked, signal, 0.0), out=clean[name])
                looks[name] += np.where(picked, are_seen, 0.0)
    if math.isfinite(looks_max):
        for name in names:
            np.minimum(looks[name], looks_max, out=looks[name])
    if preset.speckle_even[0] > 0 and normals is not None:
        flow = {name: evened(flow[name], clean[name], preset.speckle_even) for name in names}
    return Projection(flow, clean, looks, lumen, unseen)


@_underflow_is_zero
def evened(
    flow: np.ndarray, clean: np.ndarray, speckle_even: tuple[float, float]
) -> np.ndarray:
    """The flow of a slab in one volume, ``flow``, with a speckle that evens out over wide
    vessels. ``clean`` is the same flow without speckle, 1 for free flow, and
    ``speckle_even`` the level and the least share of the preset.

    Where ``clean`` is above the level a place keeps of its own speckle the share (1 -
    clean) / (1 - level), but no less than the least one. For the rest it has the speckle of
    the places about it: ``clean`` times the mean of the flow over the mean of ``clean``, both
    under a Gaussian of 1.5 A-scans. Every other place stays as it is.
    """
    level, least = speckle_even
    wide = clean > level
    if not wide.any():
        return flow
    own = np.maximum((1.0 - clean[wide]) / (1.0 - level), least)
    of_flow, of_clean = (
        ndimage.gaussian_filter(one, _EVEN_A_SCANS, mode="nearest")[wide]
        for one in (flow, clean)
    )
    result = flow.copy()
    result[wide] = own * flow[wide] + (1.0 - own) * clean[wide] * (of_flow / of_clean)
    return result


@_underflow_is_zero
def merged(
    volumes: Sequence[np.ndarray], smooth_px: float, across: float = 1.0
) -> np.ndarray:
    """One map of a scan from the maps of its volumes: their mean, smoothed with a Gaussian of
    ``smooth_px`` pixels along the rows, and of ``across`` times as many across them, that
    repeats the value at the edge. A smoothing over more than 256 pixels raises
    ``ValueError``."""
    sigma_px = (smooth_px * across, smooth_px)
    _no_longer_filter(max(sigma_px), "The smoothing of a picture (smooth_px, smooth_across)")
    mean = np.zeros(np.shape(volumes[0]))
    for volume in volumes:
        mean += volume / len(volumes)
    return ndimage.gaussian_filter(mean, sigma_px, mode="nearest")


# ----------------------------------------------------------------------------
# how sharply a scan shows its vessels
# ----------------------------------------------------------------------------
def _level_that_changes(
    normals: np.random.Generator, shape: tuple[int, ...], sigma_px: float
) -> np.ndarray:
    """A random level over ``shape``, one axis or two, that changes over a length: independent
    standard normal numbers of a generator under a Gaussian of ``sigma_px`` pixels, times what
    gives them unit variance again over all that could be drawn, not over the one that is. So
    a level that changes over more than the picture is wide is one number in it, and another
    in another scan. They are drawn at some eight places to a sigma, or at every pixel, over
    four sigmas more than the picture on every side, and read between them in proportion."""
    step = max(int(sigma_px / _PLACES_PER_SIGMA), 1)
    sigma = sigma_px / step
    beyond = int(_FILTER_SIGMAS * sigma) + 2
    drawn = normals.standard_normal(tuple((n - 1) // step + 2 + 2 * beyond for n in shape))
    alone = np.zeros(2 * beyond + 1)
    alone[beyond] = 1.0
    weights = ndimage.gaussian_filter1d(alone, sigma, mode="constant")
    level = ndimage.gaussian_filter(drawn, sigma, mode="constant")
    level /= math.sqrt(float((weights * weights).sum())) ** len(shape)
    places = [beyond + np.arange(n) / step for n in shape]
    return ndimage.map_coordinates(level, np.meshgrid(*places, indexing="ij"), order=1)


@_underflow_is_zero
def share_spread(
    sharpness: Sharpness, shape: tuple[int, int], pitch_um: float, seed: int, motion: float
) -> np.ndarray:
    """The share of the flow of every slab that a scan spreads over the places about it, at
    every A-scan of a picture of the ``shape`` (rows, columns), 0 to 0.8.

    It is the ``share`` of the :class:`~vivarium_eye_vessels.octa.presets.Sharpness` and,
    times the ``motion`` setting of the scan, three random levels: one for every row that
    changes slowly, one for every row that changes quickly, and one for every place. Each is
    standard normal numbers of the generator of the seed, the stream ``sharpness`` and the key
    0, 1 or 2, under a Gaussian of its length in um (``pitch_um`` is the distance between two
    A-scans), of the standard deviation that the record gives it over all scans. A length over
    more than 256 A-scans raises ``ValueError``.
    """
    levels = []
    for part, name in enumerate(("slow_rows", "quick_rows", "places")):
        spread, over_um = getattr(sharpness, name)
        _no_longer_filter(over_um / pitch_um, f"What a sharpness.{name} changes over")
        over = shape if name == "places" else shape[:1]
        of_part = generator(seed, "sharpness", part)
        levels.append(spread * _level_that_changes(of_part, over, over_um / pitch_um))
    slow, quick, of_places = levels
    moved = (slow + quick)[:, None] + of_places
    return np.clip(sharpness.share + motion * moved, 0.0, _MOST_SPREAD)


@_underflow_is_zero
def spread_out(
    flow: np.ndarray, share: np.ndarray, sigma_um: float, pitch_um: float
) -> np.ndarray:
    """The flow of a slab, merged and smoothed, of which a ``share`` (:func:`share_spread`)
    lies spread over the places about it: 1 less the share of ``flow``, and the share of its
    mean under a Gaussian of ``sigma_um``, which repeats the value at the edge. ``pitch_um``
    is the distance between two places of the maps. A sigma over more than 256 of them raises
    ``ValueError``."""
    sigma_px = sigma_um / pitch_um
    _no_longer_filter(sigma_px, "The blur of a sharpness (sharpness.blur_um)")
    about = ndimage.gaussian_filter(flow, sigma_px, mode="nearest")
    return (1.0 - share) * flow + share * about


# ----------------------------------------------------------------------------
# the motion of a scan
# ----------------------------------------------------------------------------
class _Moved(NamedTuple):
    """What the movement of the eye leaves in one scan of a scene: the plan of every
    volume (``plans``) and the strips of the merged picture as they were drawn
    (``strips``); for every volume the shift of each of its A-scans in whole fine
    pixels (``shifts``) and whether the reach of the scan cut it (``cut``); the
    A-scans that a blink took (``blink``); and the share by which the bright lines and
    the raises of the scan lift a value below that of free flow towards it (``rise``:
    nothing in the band of a blink, and None for a scan in which no B-scan has a
    bright line or a raise)."""

    plans: list[motion.Plan]
    strips: tuple[dict[str, Any], ...]
    shifts: list[np.ndarray]
    cut: list[np.ndarray]
    blink: np.ndarray
    rise: np.ndarray | None


def _along_b_scans(of_b_scans: np.ndarray, volume: int) -> np.ndarray:
    """A number for every B-scan of a volume as an array that lies over a picture: one
    for every row in the first volume, whose B-scans are the rows, and one for every
    column in the second."""
    return of_b_scans[:, None] if volume == 0 else of_b_scans[None, :]


def _motion_of_scan(
    scene: Scene, seed: int, acquisition: Acquisition, width_um: float
) -> _Moved:
    """The motion of the scan of a seed: the plan of each of its volumes and the strips
    of its merged picture, drawn by the motion of the preset with the ``motion`` and
    the ``blinks`` of the scan, and what they come to at every A-scan. A shift is
    limited to the reach that a beam of the width ``width_um`` leaves on the fine grid
    of the scene. In a scan without motion and without a blink no B-scan is displaced,
    raised, dimmed or lost."""
    preset, grid = scene.preset, scene.grid
    shape = (grid.a_scans, grid.a_scans)
    volumes = range(preset.volumes)
    plans = [
        motion.plan(preset, seed, volume, acquisition.motion, acquisition.blinks)
        for volume in volumes
    ]
    drawn = motion.strips_drawn(preset, seed, acquisition.motion)
    of_lines = motion.strips(preset, seed, acquisition.motion)
    reach = motion.reach_px(preset, width_um)
    shifts, cut = [], []
    blink = np.zeros(shape, dtype=bool)
    for volume, plan in enumerate(plans):
        shift, beyond = motion.shifts(grid, volume, plan.offset_um, of_lines, reach)
        shifts.append(shift)
        cut.append(beyond)
        blink |= _along_b_scans(plan.blink, volume)
    rise = None
    if any(plan.bright.any() or plan.rise.any() for plan in plans):
        textures = [motion.texture(shape, seed, volume) for volume in volumes]
        rise = np.where(blink, 0.0, motion.rise(plans, textures))
    return _Moved(plans, drawn, shifts, cut, blink, rise)


def _left_of_lines(plan: motion.Plan, volume: int) -> np.ndarray | None:
    """What the dark lines and the blinks of a volume leave of its flow and of its
    tails, as a factor that lies along the B-scans of the volume over a picture: the
    gain of the dark line of a B-scan, and 0 where a blink took it. None where no
    B-scan is dimmed or lost."""
    left = np.where(plan.blink, 0.0, plan.gain)
    if (left == 1.0).all():
        return None
    return _along_b_scans(left, volume)


def _dimmed(of_volume: np.ndarray, left: np.ndarray | None) -> np.ndarray:
    """A map of one volume with what its dark lines and blinks leave of it."""
    return of_volume if left is None else of_volume * left


def _tissue_of_slab_um(scene: Scene, name: str) -> np.ndarray:
    """The thickness of the tissue that a slab holds at every A-scan, um: what lies
    between its bounds at or below the inner surface, as the composition counts the
    tissue of a slab for its static noise."""
    slab = scene.slabs[name]
    top, bottom = _tissue_between(slab.top_um, slab.bottom_um, _inner_surface(scene))
    return bottom - top


def _raised(level: np.ndarray, share: np.ndarray, free_flow: float) -> np.ndarray:
    """A slab with its bright lines: every value below that of free flow is raised
    towards it by its share of the way, and a value at or above it stays."""
    return np.where(level < free_flow, level + share * (free_flow - level), level)


# ----------------------------------------------------------------------------
# display and export
# ----------------------------------------------------------------------------
@_underflow_is_zero
def processed(
    picture_v: np.ndarray,
    display: Display,
    processing: float,
    pitch_um: float,
    grey_v: np.ndarray | None = None,
) -> np.ndarray:
    """A picture in units of V as the software of a device leaves it before the display
    curve: without a share of the offset of each of its rows, and without a share of
    its local background.

    The offset of a row is the mean of the row less the trend of the row means, which is taken
    with a Gaussian of 15 rows; ``row_offset_removal`` x ``processing`` of it is subtracted.
    With ``row_offset_over_um`` above 0 the mean at a place is that of the row about it, under
    a Gaussian of this sigma, um, and so is the trend. Under the ``row_offset_rule`` "factor"
    nothing is subtracted: the row is multiplied by 1 less the share that the same amount is
    of its mean there, by a fifth at the least and by five at the most. The local background
    is the picture under a Gaussian of the sigma of ``local_background``, um; its amount x
    ``processing`` of it is subtracted. With an amount of ``background_wide`` above 0 that
    amount x ``processing`` of the same picture under a Gaussian of the sigma of
    ``background_wide`` is subtracted as well. With ``background_most`` above 0 both are
    Gaussians of the picture held at so many V, so that a wide vessel that is brighter takes
    less of its own brightness away; and with ``background_from`` above 0 of what lies above
    so many V, so that noise below this level takes nothing of itself away. ``grey_v`` is a
    grey in units of V that is laid on when both are taken. Nothing falls below 0 then, so
    that where a grey lies more is left of the ground between vessels. ``pitch_um`` is the
    size of a pixel. A background over more than 256 pixels raises ``ValueError``.
    """
    backgrounds = [
        (amount * processing, sigma_um / pitch_um, f"The {what} background of a display")
        for what, (amount, sigma_um) in (
            ("local", display.local_background),
            ("wide", display.background_wide),
        )
        if amount * processing > 0
    ]
    for _, sigma_px, what in backgrounds:
        _no_longer_filter(sigma_px, what)
    picture = np.asarray(picture_v, dtype=np.float64)
    of_rows = display.row_offset_removal * processing
    if of_rows > 0:
        rows = picture.mean(axis=1, keepdims=True)
        if display.row_offset_over_um > 0:
            along_px = display.row_offset_over_um / pitch_um
            _no_longer_filter(along_px, "The offset of a row of a display")
            rows = ndimage.gaussian_filter1d(picture, along_px, axis=1, mode="reflect")
        trend = ndimage.gaussian_filter1d(rows, _ROW_TREND_ROWS, axis=0, mode="nearest")
        if display.row_offset_rule == "factor":
            taken = of_rows * (rows - trend) / np.maximum(rows, _LEAST_ROW_MEAN)
            picture = picture * np.clip(1.0 - taken, *_ROW_FACTORS)
        else:
            picture = np.maximum(picture - of_rows * (rows - trend), 0.0)
    if backgrounds:
        most_v = display.background_most
        held = np.minimum(picture, most_v) if most_v > 0 else picture
        if display.background_from > 0:
            held = np.maximum(held - display.background_from, 0.0)
        for share, sigma_px, _ in backgrounds:
            around = ndimage.gaussian_filter(held, sigma_px, mode="nearest")
            picture = picture - share * around
    if grey_v is not None:
        picture = picture + grey_v
    if backgrounds:
        picture = np.maximum(picture, 0.0)
    return picture


def _display_of_slab(preset: Preset, name: str) -> Display:
    """The display of a slab as it is shown, without the projections that the device removes
    from it: that of the preset, and for such a slab under a preset with a
    ``removal_background`` one that has this in the place of its ``local_background``, and
    under one with a ``removal_wide`` that in the place of its ``background_wide``. A slab
    before the removal has the display of the preset.
    """
    if not preset.slabs[name].removal:
        return preset.display
    in_place_of = {
        "local_background": preset.removal_background,
        "background_wide": preset.removal_wide,
    }
    others = {field: taken for field, taken in in_place_of.items() if taken[0] > 0}
    return dataclasses.replace(preset.display, **others)


def gain_of_picture(display: Display, gain: float) -> float:
    """The factor by which the ``gain`` of a scan multiplies its picture before the display:
    that gain, or 1 under the ``gain_rule`` "white", with which it moves the white of the
    display alone (:func:`white_of_shot`)."""
    return 1.0 if display.gain_rule == "white" else gain


def white_of_shot(
    display: Display,
    black: float,
    superficial_v: np.ndarray | None = None,
    gain: float = 1.0,
) -> float:
    """The level that a shot shows at grey 255, in units of V.

    It is ``white`` of the display, or, where the display sets a white for every
    picture, the level that puts the ``white_percentile`` of the superficial picture
    (``superficial_v``, as it stands before the display curve) at the grey level
    ``white_grey`` above the ``black`` of the shot. Under the ``gain_rule`` "white" what lies
    between the ``black`` of the shot and that level is divided by the ``gain`` of the scan,
    of which a millionth is the least that counts; under the rule "picture" the gain is not
    read here, since the picture has it.
    """
    if display.white_percentile is None:
        white = display.white
    elif superficial_v is None:
        raise ValueError(
            "A display with a white_percentile takes its white from the picture of the "
            f"slab {_WHITE_SLAB!r}; none was given."
        )
    else:
        level = float(np.percentile(superficial_v, display.white_percentile))
        white = black + (level - black) * 255.0 / display.white_grey
    if display.gain_rule == "white":
        return black + (white - black) / max(gain, _LEAST_GAIN)
    return white


@_underflow_is_zero
def grey_levels(
    picture_v: np.ndarray,
    black: float,
    white: float,
    gamma: float = 1.0,
    levels: int = 256,
    shoulder: float = 0.0,
) -> np.ndarray:
    """A picture in units of V as grey levels from 0 to 255, in bytes.

    ``black`` is shown at 0 and ``white`` at 255, with what lies beyond them cut off;
    between them the curve is bent by ``gamma`` and by a ``shoulder``, with which a share x of
    the way is shown as x (1 + c) / (1 + c x), c the shoulder, and the picture uses ``levels``
    grey levels at equal steps. A white that is not above the black leaves no range: what
    lies above the black is then white.
    """
    picture = np.asarray(picture_v, dtype=np.float64)
    if white > black:
        shown = np.clip((picture - black) / (white - black), 0.0, 1.0)
    else:
        shown = (picture > black).astype(np.float64)
    if gamma != 1.0:
        shown = shown**gamma
    if shoulder > 0:
        shown = shown * (1.0 + shoulder) / (1.0 + shoulder * shown)
    if levels < 256:
        shown = np.round(shown * (levels - 1)) / (levels - 1)
    return np.round(255.0 * shown).astype(np.uint8)


def _on_export_grid(
    a_scan_map: np.ndarray,
    export_pixels: int,
    least: float | None = None,
    most: float | None = None,
) -> np.ndarray:
    """A map of the A-scans on the grid of the exported picture: itself, or resized
    (bicubic) where the picture has another number of pixels.

    A bicubic resize overshoots beside an edge. With ``least`` or ``most``, what the
    resize makes is cut back to the range that the map can have."""
    if a_scan_map.shape == (export_pixels, export_pixels):
        return a_scan_map
    size = (export_pixels, export_pixels)
    resized = np.array(Image.fromarray(a_scan_map).resize(size, Image.Resampling.BICUBIC))
    if least is not None or most is not None:
        np.clip(resized, least, most, out=resized)
    return resized


def exported(grey: np.ndarray, export_pixels: int, jpeg_quality: int | None) -> np.ndarray:
    """A picture of grey levels as a device writes it: resized to ``export_pixels`` a
    side (bicubic) where that is not the number of its A-scans, and taken through a
    JPEG file of the quality ``jpeg_quality`` and back where the device writes one."""
    picture = _on_export_grid(grey, export_pixels)
    if jpeg_quality is None:
        return picture
    file = io.BytesIO()
    Image.fromarray(picture).convert("RGB").save(file, "JPEG", quality=jpeg_quality)
    file.seek(0)
    return np.array(Image.open(file).convert("L"))


# ----------------------------------------------------------------------------
# what is refused
# ----------------------------------------------------------------------------
def _check_preset(preset: Preset) -> None:
    """Refuse a preset with a number that the chain cannot compute with."""
    display = preset.display
    percentile, quality = display.white_percentile, display.jpeg_quality
    pitch_um = 1000.0 * preset.field_mm / preset.a_scans
    widest = f"0 to {_MOST_SIGMA_PX:g} pixels"
    fields = [
        ("volumes", preset.volumes, preset.volumes in (1, 2), "1 or 2"),
        ("overlap_b", preset.overlap_b, preset.overlap_b >= 0, "0 or more"),
        ("scan_duty", preset.scan_duty, preset.scan_duty >= 0, "0 or more"),
        ("flow_coupling", preset.flow_coupling, preset.flow_coupling >= 0, "0 or more"),
        ("speckle_cv", preset.speckle_cv, preset.speckle_cv >= 0, "0 or more"),
        (
            "speckle_corr",
            preset.speckle_corr,
            0 <= preset.speckle_corr < 1,
            "0 or more and below 1",
        ),
        (
            "speckle_corr",
            preset.speckle_corr,
            preset.speckle_rule != "beam" or preset.speckle_corr <= _MOST_ALIKE,
            f"no more than {_MOST_ALIKE:g} under the speckle_rule 'beam'",
        ),
        (
            "speckle_depth_um",
            preset.speckle_depth_um,
            0 <= preset.speckle_depth_um <= _MOST_SPECKLE_DEPTH_UM,
            f"0 to {_MOST_SPECKLE_DEPTH_UM:g} um",
        ),
        ("looks_max", preset.looks_max, preset.looks_max > 0, "a number above 0"),
        ("tail_weight", preset.tail_weight, preset.tail_weight >= 0, "0 or more"),
        (
            "removal_residue",
            preset.removal_residue,
            preset.removal_residue >= 0,
            "0 or more",
        ),
        ("smooth_px", preset.smooth_px, 0 <= preset.smooth_px <= _MOST_SIGMA_PX, widest),
        (
            "smooth_across",
            preset.smooth_across,
            0 <= preset.smooth_across * preset.smooth_px <= _MOST_SIGMA_PX,
            f"a share with which smooth_px comes to {widest}",
        ),
        (
            "removal_reach_um",
            preset.removal_reach_um,
            0 <= preset.removal_reach_um <= _MOST_SIGMA_PX * pitch_um,
            f"a sigma of {widest} of the picture",
        ),
        ("export_pixels", preset.export_pixels, preset.export_pixels >= 1, "1 or more"),
        ("display.gamma", display.gamma, display.gamma > 0, "a number above 0"),
        ("display.levels", display.levels, 2 <= display.levels <= 256, "2 to 256"),
        (
            "display.white_percentile",
            percentile,
            percentile is None or 0 < percentile <= 100,
            "None or a percentile above 0, up to 100",
        ),
        (
            "display.white_grey",
            display.white_grey,
            1 <= display.white_grey <= 255,
            "a grey level from 1 to 255",
        ),
        (
            "display.jpeg_quality",
            quality,
            quality is None or 1 <= quality <= 100,
            "None or a quality from 1 to 100",
        ),
        (
            "display.row_offset_removal",
            display.row_offset_removal,
            display.row_offset_removal >= 0,
            "0 or more",
        ),
        (
            "display.row_offset_over_um",
            display.row_offset_over_um,
            0 <= display.row_offset_over_um <= _MOST_SIGMA_PX * pitch_um,
            f"a sigma of {widest} of the picture",
        ),
    ]
    for place, background in (
        ("display.local_background", display.local_background),
        ("display.background_wide", display.background_wide),
        ("removal_background", preset.removal_background),
        ("removal_near", preset.removal_near),
        ("noise_beside_flow", preset.noise_beside_flow),
        ("removal_haze", preset.removal_haze),
        ("removal_noise_near", preset.removal_noise_near),
        ("removal_even", preset.removal_even),
        ("removal_wide", preset.removal_wide),
        *((f"noise.{n}.clusters", zone.clusters) for n, zone in enumerate(preset.noise)),
    ):
        fits = background[0] >= 0 and 0 <= background[1] <= _MOST_SIGMA_PX * pitch_um
        takes = f"an amount of 0 or more and a sigma of {widest} of the picture"
        fields.append((place, background, fits, takes))
    fields += [
        (f"slabs.{name}.gain", rule.gain, rule.gain >= 0, "0 or more")
        for name, rule in preset.slabs.items()
    ]
    lengths_um: list[tuple[str, Any, float]] = []
    if preset.veil is not None:
        lengths_um.append(("veil.reach_um", preset.veil.reach_um, preset.veil.reach_um))
    if preset.sharpness is not None:
        for name in ("slow_rows", "quick_rows", "places"):
            pair = getattr(preset.sharpness, name)
            lengths_um.append((f"sharpness.{name}", pair, pair[1]))
        blur_um = preset.sharpness.blur_um
        lengths_um.append(("sharpness.blur_um", blur_um, max(blur_um)))
    fields += [
        (place, value, um <= _MOST_SIGMA_PX * pitch_um, f"a sigma of {widest} of the picture")
        for place, value, um in lengths_um
    ]
    for number, zone in enumerate(preset.noise):
        fields += [
            (
                f"noise.{number}.{name}",
                getattr(zone, name),
                getattr(zone, name) >= 0,
                "0 or more",
            )
            for name in ("scale", "cells_min", "cells_per_um")
        ]
        fields += [
            (
                f"noise.{number}.{name}",
                getattr(zone, name),
                0 <= getattr(zone, name) <= _MOST_SIGMA_PX,
                widest,
            )
            for name in ("corr_fast_px", "corr_slow_px")
        ]
        fields.append(
            (
                f"noise.{number}.strokes_px",
                zone.strokes_px,
                0 <= min(zone.strokes_px) and max(zone.strokes_px) <= _MOST_SIGMA_PX,
                f"two sigmas of {widest}",
            )
        )
    for name, value, fits, takes in fields:
        if not fits:
            raise ValueError(
                f"Field {name!r} of the preset {preset.name!r} is {value!r}; an "
                f"acquisition takes {takes}."
            )
    if percentile is not None and _WHITE_SLAB not in preset.slabs:
        raise ValueError(
            f"The display of the preset {preset.name!r} sets its white for every picture "
            f"by the picture of the slab {_WHITE_SLAB!r} (white_percentile), which the "
            f"preset does not have. Its slabs: {list(preset.slabs)}."
        )


def _check_beam(preset: Preset, acquisition: Acquisition, width_um: float) -> None:
    """Refuse a scan whose beam is wider on the fine grid than a filter of the chain
    may be, by the numbers that make it so wide."""
    sigma_px = max(beam_sigmas_px(preset, width_um))
    if sigma_px > _MOST_SIGMA_PX:
        raise ValueError(
            f"The beam of this scan has a sigma of {sigma_px:g} fine pixels along its "
            f"fast axis: field 'beam_fwhm_um' of the preset {preset.name!r} is "
            f"{preset.beam_fwhm_um!r} and its field 'scan_duty' {preset.scan_duty!r}, "
            f"and setting 'defocus_um' of the acquisition is {acquisition.defocus_um!r}. "
            f"An acquisition takes a beam of {_MOST_SIGMA_PX:g} fine pixels at most."
        )


def _asked(preset: Preset, slabs: Sequence[str] | None) -> list[str]:
    """The names of the slabs that were asked for, each once, in the order given: by
    default every slab of the preset."""
    if slabs is None:
        return list(preset.slabs)
    if isinstance(slabs, str) or not isinstance(slabs, Sequence) or not len(slabs):
        raise ValueError(
            "The slabs of an acquisition are a list of names of slabs of the preset, "
            f"one or more, or None for all of them; got {slabs!r}. The preset "
            f"{preset.name!r} has: {list(preset.slabs)}."
        )
    for name in slabs:
        if not isinstance(name, str) or name not in preset.slabs:
            raise ValueError(_no_such_slab(preset, name))
    return list(dict.fromkeys(slabs))


def _no_such_slab(preset: Preset, name: Any) -> str:
    """What is said of a slab that a preset does not have."""
    return (
        f"The preset {preset.name!r} has no slab {name!r}. Its slabs: {list(preset.slabs)}."
    )


# ----------------------------------------------------------------------------
# the record
# ----------------------------------------------------------------------------
def _preset_changes(preset: Preset) -> dict[str, Any]:
    """The fields in which a preset differs from the preset of its name, with their
    values in plain form; every field where no preset has that name."""
    fields = dataclasses.asdict(preset)
    fields["slabs"] = dict(fields["slabs"])
    if preset.name not in PRESETS:
        return fields
    known = dataclasses.asdict(PRESETS[preset.name])
    return {name: value for name, value in fields.items() if value != known[name]}


def _digest_of_scene(scene: Scene) -> str:
    """One text for the vessels of a scene and for the depths of its layers as far as its
    pictures follow them: SHA-256 of the arrays of its pieces, of the bounds of its slabs
    and of its noise zones and, under a preset with a ``foot_grey``, of the feet in the
    slabs that have it, those beside the field among them. The scene keeps it."""

    def made() -> str:
        text = hashlib.sha256()
        arrays = [getattr(scene.pieces, name) for name in _OF_A_PIECE]
        for part in (*scene.slabs.values(), *scene.zones):
            arrays += [part.top_um, part.bottom_um]
        if scene.preset.foot_grey[0] > 0:
            rules = scene.preset.slabs
            arrays += [slab.feet for name, slab in scene.slabs.items() if rules[name].removal]
        for array in arrays:
            text.update(np.ascontiguousarray(array).tobytes())
        return text.hexdigest()

    return scene.kept("the digest of the vessels and of the layers", made)


def _places_apart(one: Any, other: Any, place: str = "") -> list[str]:
    """Where two presets, or two parts of them, in plain values differ: the places as
    ``presets.EVIDENCE`` names them, each with the two values if they are short."""
    if isinstance(one, Mapping) and isinstance(other, Mapping):
        names = list({**one, **other})
        parts = [(name, one.get(name), other.get(name)) for name in names]
    elif all(isinstance(value, (list, tuple)) for value in (one, other)):
        if list(one) == list(other):
            return []
        if len(one) != len(other) or not any(isinstance(part, Mapping) for part in one):
            return [f"{place} ({tuple(one)!r} and {tuple(other)!r})"]
        parts = [(number, *both) for number, both in enumerate(zip(one, other))]
    else:
        short = not isinstance(one, Mapping) and not isinstance(other, Mapping)
        return (
            [] if one == other else [f"{place} ({one!r} and {other!r})" if short else place]
        )
    return [
        found
        for name, mine, theirs in parts
        for found in _places_apart(mine, theirs, f"{place}.{name}" if place else str(name))
    ]


def _share(part: float, whole: float) -> float:
    return part / whole if whole > 0 else 0.0


def _record_of_motion(grid: Grid, moved: _Moved) -> dict[str, Any]:
    """The entries of a record for the motion of a scan: what was drawn for every volume
    and for the merged picture, the shift with which every A-scan read, and maps of
    where a line was raised, dimmed or lost and how far an A-scan was displaced. In a
    scan without motion and without a blink the lists are empty, no shift is other than
    0, and the maps hold what they hold where nothing happened."""
    shape = (grid.a_scans, grid.a_scans)
    volumes = []
    for volume, (plan, shift) in enumerate(zip(moved.plans, moved.shifts)):
        whole = np.rint(plan.offset_um / grid.fine_um)
        volumes.append(
            {
                "fast_axis": FAST_AXES[volume],
                "events": [dict(event) for event in plan.events],
                "offset_px": np.clip(whole, -_MOST_WHOLE_PX, _MOST_WHOLE_PX).astype(np.int64),
                "offset_um": np.array(plan.offset_um),
                "blinks": [dict(blink) for blink in plan.blinks],
                "shift_px": shift,
            }
        )
    gain = np.zeros(shape)
    for volume, plan in enumerate(moved.plans):
        gain += _along_b_scans(plan.gain, volume) / len(moved.plans)
    far = [np.hypot(shift[..., 0], shift[..., 1]) for shift in moved.shifts]
    apart = np.zeros(shape)
    if len(moved.shifts) == 2:
        between = moved.shifts[0] - moved.shifts[1]
        apart = np.hypot(between[..., 0], between[..., 1])
    return {
        "volumes": volumes,
        "strips": [dict(strip) for strip in moved.strips],
        "rise": _in_32_bits(np.zeros(shape) if moved.rise is None else moved.rise),
        "line_gain": _in_32_bits(gain),
        "blink": moved.blink,
        "displacement_um": _in_32_bits(grid.fine_um * np.maximum.reduce(far)),
        "doubling_um": _in_32_bits(grid.fine_um * apart),
        "limited": sum(int(beyond.sum()) for beyond in moved.cut),
    }


def _lumen_outside(scene: Scene, sampled: Sampled, names: Sequence[str]) -> float:
    """The share of the lumen under the beam of a volume, summed over cells and
    A-scans, that lies in none of the slabs ``names``."""
    total = outside = 0.0
    for number, k in enumerate(sampled.cells):
        under_beam = sampled.lumen[number]
        in_a_slab = np.zeros(under_beam.shape, dtype=bool)
        for name in names:
            in_a_slab |= scene.slabs[name].holds(int(k))
        total += float(under_beam.sum(dtype=np.float64))
        outside += float(under_beam[~in_a_slab].sum(dtype=np.float64))
    return _share(outside, total)


# ----------------------------------------------------------------------------
# one scan
# ----------------------------------------------------------------------------
def _settled(
    preset: Preset,
    seed: Any,
    acquisition: Any,
    slabs: Sequence[str] | None,
) -> tuple[int, Acquisition, list[str], float, float]:
    """What a scan is made with, checked: its seed, its settings, the names of the slabs
    that were asked for, the unit V of its pictures and the width of its beam in um.
    ``ValueError`` names what is no seed, no acquisition and no slab of the preset, a
    number of the preset that the chain cannot compute with, a speckle of the deeper slabs
    with which no look can be drawn, and a beam that is wider than a filter of the chain may
    be."""
    seed = checked_seed(seed)
    if acquisition is None:
        acquisition = Acquisition()
    if not isinstance(acquisition, Acquisition):
        raise ValueError(
            "The settings of a scan are an Acquisition (randomise.Acquisition, "
            "randomise.draw) or None for the nominal scan; got a value of the type "
            f"{type(acquisition).__name__}."
        )
    names = _asked(preset, slabs)
    _check_preset(preset)
    speckle_cv = preset.speckle_cv * acquisition.speckle
    unit = plateau_gain(preset, acquisition.speckle)
    if not 0 < unit < math.inf:
        raise ValueError(
            f"The preset {preset.name!r} sees looks_max = {preset.looks_max} looks, and "
            f"the largest of so many looks with a speckle of {speckle_cv:g} is {unit}: "
            "that is the unit V of a picture, which has to be a number above 0."
        )
    for name in names:
        try:
            _, for_speckle = speckle_of_slab(preset, name, acquisition.speckle)
        except ValueError as error:
            raise ValueError(_no_look_below(preset, name, str(error))) from None
        if not 0 < for_speckle < math.inf:
            of_the_flow = f"Its flow would be multiplied by {for_speckle}."
            raise ValueError(_no_look_below(preset, name, of_the_flow))
    width_um = beam_um(preset, acquisition)
    _check_beam(preset, acquisition, width_um)
    return seed, acquisition, names, unit, width_um


def _no_look_below(preset: Preset, name: str, why: str) -> str:
    """What is said of a slab for whose speckle no scan can be made."""
    return (
        f"The preset {preset.name!r} has speckle_below = {preset.speckle_below}, and with so "
        f"many times the speckle of the preset ({preset.speckle_cv}) the slab {name!r} has no "
        f"looks that a scan could show. {why}"
    )


def check_scan(
    preset: Preset,
    seed: int,
    acquisition: Acquisition | None = None,
    slabs: Sequence[str] | None = None,
) -> None:
    """Refuse the scan of a seed that :func:`acquire` would refuse for its preset or for
    its settings, with the same ``ValueError``, without a scene and without a picture.

    ``preset`` is the preset whose scenes are to be scanned, ``seed`` the seed of the
    scan, ``acquisition`` its settings (by default those of the nominal scan) and
    ``slabs`` the slabs that are wanted (by default all of the preset). A call that
    returns says that the chain takes this scan of every scene that can be built for
    the preset. What is computed on the way is what a scan computes before it reads a
    cell: the unit V of its pictures, the plan of the motion of every volume and the
    strips. That takes milliseconds and a few megabytes, whatever the pattern of the
    preset: no picture is made, and no shadow of a floater is laid. The milliseconds
    are those of the presets. With a speckle that is correlated in depth
    (``speckle_depth_um`` above 0, which no preset has) the unit is a mean over 200,000
    A-scans, computed for the speckle setting of the scan, and every scan that the
    randomiser draws has a setting of its own: about 0.6 to 0.7 s and 12 MB a scan,
    measured on a copy of ``plex_3mm`` with 20 um.

    ``ValueError`` is raised for what is no preset and for a preset whose pattern
    cannot be laid out (:func:`~vivarium_eye_vessels.octa.scene.check_preset`), and
    then for everything that :func:`acquire` refuses but for what is no scene: what is
    no seed and no acquisition, a slab that the preset does not have, a number of the
    preset that the chain cannot compute with, a beam that is wider than a filter of
    the chain may be, a scan whose plan cannot be drawn and a scan with more than 1,000
    floaters. Whoever makes many scans, as a data set does, asks this of each before
    the first is taken.
    """
    check_preset(preset)
    seed, acquisition, _, _, _ = _settled(preset, seed, acquisition, slabs)
    for volume in range(preset.volumes):
        motion.plan(preset, seed, volume, acquisition.motion, acquisition.blinks)
    motion.strips_drawn(preset, seed, acquisition.motion)
    # the step that lays the shadows of the floaters refuses too many of them before it
    # lays one: it is asked for a picture of one A-scan
    compose.reflectance((1, 1), acquisition, seed)


def check_shot(scene: Scene, shot: Shot) -> None:
    """Refuse a shot that is no scan of a scene: a ``ValueError`` names everything in
    which the scene that was scanned is another than the one that is given.

    The record of a shot says of what it is a scan: the preset, by its name and by the
    fields in which it differs from the preset of that name; the centre of the field; the
    eye, by the seed of its network; and by ``scene_sha256`` the vessels that can reach
    the field and the depths of the slabs and of the noise zones. Whatever reads a scene
    by the record of a shot asks this first, as the labels do and what a scan could show in
    depth: read by the record of another scan it would give arrays that say nothing, and
    not a word of it. A scene that is built again from the same tables, surfaces, preset
    and centre is the same scene.
    """
    record, preset = shot.record, scene.preset
    try:
        name, changes = record["preset"], dict(record["preset_changes"])
        centre_mm = tuple(float(part) for part in record["field"]["centre_mm"])
        seed, digest = record["network"]["seed"], record["scene_sha256"]
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(
            "The record of the shot does not say of which scene it is a scan: an "
            "acquisition writes its 'preset', its 'preset_changes', the 'centre_mm' of its "
            "'field', the 'seed' of its 'network' and its 'scene_sha256' "
            f"({type(error).__name__}: {error})."
        ) from error
    apart = []
    if name != preset.name:
        apart.append(
            f"it was made with the preset {name!r}, and the scene has {preset.name!r}"
        )
    else:
        known = dataclasses.asdict(PRESETS[name]) if name in PRESETS else {}
        places = _places_apart({**known, **changes}, dataclasses.asdict(preset))
        if places:
            more = [f"{len(places) - 6} more"] if len(places) > 6 else []
            apart.append(
                f"it was made with a preset {name!r} that is another than that of the "
                f"scene: {', '.join(places[:6] + more)}"
            )
    of_scene = tuple(float(part) for part in scene.grid.centre_mm)
    if centre_mm != of_scene:
        apart.append(
            f"its field lies about {centre_mm} mm, and that of the scene about {of_scene}"
        )
    if seed != scene.meta.get("seed"):
        apart.append(
            f"its network is of the eye of the seed {seed!r}, and that of the scene of the "
            f"seed {scene.meta.get('seed')!r}"
        )
    if not apart and digest != _digest_of_scene(scene):
        apart.append(
            "its network has other vessels in the field than that of the scene, or its "
            "layers lie at other depths"
        )
    if apart:
        raise ValueError(f"The shot is not a scan of this scene: {'; '.join(apart)}.")


def acquire(
    scene: Scene,
    seed: int,
    acquisition: Acquisition | None = None,
    slabs: Sequence[str] | None = None,
) -> Shot:
    """One scan of a scene: the pictures of its slabs, and what was computed on the way.

    ``seed`` names the scan: a whole number from 0 up, of any size, which fixes every
    random number of it. ``acquisition`` holds the settings of the scan, by default
    those of the nominal scan, ``Acquisition()``. ``slabs`` names the slabs of the
    preset of the scene whose pictures are wanted, by default all of them. The scene is
    not changed, but for what it keeps for the beam of the scan.

    ``ValueError`` is raised for what is no scene, no seed and no acquisition, for a
    slab that the preset does not have (the message names the slabs that it has), for
    a preset with a number that the chain cannot compute with, by the name of its
    field, for a beam that is wider than a filter of the chain may be, by the numbers
    that make it so, for a scan with more than 1,000 floaters, by the name of the
    setting, and for a scan whose plan cannot be drawn: with a number of the motion of
    the preset that no plan takes, by the name of its field, or with more events,
    strips or blinks than the scan has lines, by what makes them so many.
    """
    if not isinstance(scene, Scene):
        raise ValueError(
            "An acquisition is a scan of a Scene (scene.build_scene); got a value of the "
            f"type {type(scene).__name__}."
        )
    preset, grid = scene.preset, scene.grid
    seed, acquisition, names, unit, width_um = _settled(preset, seed, acquisition, slabs)
    display = preset.display
    computed = list(names)
    if display.white_percentile is not None and _WHITE_SLAB not in computed:
        computed.append(_WHITE_SLAB)
    # the speckle of every slab, and what its flow is multiplied by for it
    speckle_cv, for_speckle = {}, {}
    for name in computed:
        speckle_cv[name], for_speckle[name] = speckle_of_slab(
            preset, name, acquisition.speckle
        )

    shape = (grid.a_scans, grid.a_scans)
    moved = _motion_of_scan(scene, seed, acquisition, width_um)
    log_reflectance, parts = compose.reflectance(shape, acquisition, seed)
    of_flow = compose.flow_factor(log_reflectance, acquisition.signal, preset.flow_coupling)

    # A slab that does not begin at the inner surface has the tail of the vessels above
    # it: a second projection of the cells above its top, with its weight, which a
    # volume reads where its A-scans read.
    below = [name for name in computed if preset.slabs[name].top[0] != _INNER_SURFACE]
    weights: dict[str, list[np.ndarray | float]] = {}
    if acquisition.tails > 0:
        weights = {
            name: [compose.tail_weights(scene, name, shift) for shift in moved.shifts]
            for name in below
        }
    with_tail = [
        name
        for name, of_volumes in weights.items()
        if any(np.any(weight > 0) for weight in of_volumes)
    ]
    # A slab with a tail, from which projections are removed, loses a share of its flow where
    # the scan shows a vessel above it, or is left with a copy there, under a preset that
    # says so: the same cells once more, with the speckle that is their own, for the two.
    of_noise_taken = max(preset.removal_noise) > 0
    has_haze = preset.removal_haze[0] > 0
    acts = preset.removal_loss > 0 or preset.removal_grey > 0 or of_noise_taken or has_haze
    acted_on = [name for name in with_tail if acts and preset.slabs[name].removal]
    # The greys of such a slab that hang on nothing above it: about its feet, and in patches.
    has_ground = preset.foot_grey[0] > 0 or preset.veil is not None
    of_ground: dict[str, list[np.ndarray]] = {
        name: [] for name in computed if has_ground and preset.slabs[name].removal
    }
    with_veil = bool(of_ground) and preset.veil is not None
    grain = compose.grain_of_scan(scene, seed) if with_veil else None
    flows: dict[str, list[np.ndarray]] = {name: [] for name in computed}
    tails: dict[str, list[np.ndarray]] = {name: [] for name in with_tail}
    vessels_above: dict[str, list[np.ndarray]] = {name: [] for name in acted_on}
    # what is left of them as a grey, where the tail of a vessel goes by its calibre
    by_calibre = preset.removal_grey > 0 and preset.tail_by_calibre_um > 0
    copies: dict[str, list[np.ndarray]] = {name: [] for name in acted_on if by_calibre}
    projections, outside = [], []
    for volume in range(preset.volumes):
        sampled = cells_at_a_scans(scene, width_um, volume, moved.shifts[volume])
        if preset.gaps is not None:
            sampled = with_gaps(sampled, preset.gaps, seed, volume)
        of_volume = project(scene, sampled, seed, volume, speckle_cv, computed)
        projections.append(of_volume)
        outside.append(_lumen_outside(scene, sampled, names))
        # the dark line of a B-scan dims its flow and its tail, and a blink takes both
        left = _left_of_lines(moved.plans[volume], volume)
        for name in computed:
            of_slab = for_speckle[name] * of_volume.flow[name]
            flows[name].append(_dimmed(of_slab * of_flow, left))
        for name, of_volumes in of_ground.items():
            ground = compose.grey_at_feet(scene, name, moved.shifts[volume])
            if grain is not None:
                ground += grain * compose.grey_in_patches(scene, name, moved.shifts[volume])
            of_volumes.append(_dimmed(ground * of_flow, left))
        if with_tail:
            above = project(
                scene, sampled, seed, volume, speckle_cv, with_tail, stream="tail", above=True
            )
            for name in with_tail:
                weight = for_speckle[name] * weights[name][volume] * acquisition.tails
                tails[name].append(_dimmed(weight * above.flow[name] * of_flow, left))
        if acted_on:
            # what the scan shows of them it shows in the slab above, with the speckle there
            cv = preset.speckle_cv * acquisition.speckle
            above = project(scene, sampled, seed, volume, cv, acted_on, above=True)
            for name in acted_on:
                vessels_above[name].append(_dimmed(above.flow[name] * of_flow, left))
            for name in copies:
                share = weights[name][volume] / preset.tail_weight
                copies[name].append(share * vessels_above[name][-1])
        # with displaced A-scans the cells of a volume are a copy of what the scene
        # keeps: it stands neither beside that of the next volume nor beside the pictures
        del sampled

    noise = {name: np.zeros(shape) for name in computed}
    if acquisition.background > 0:
        fields = compose.zone_fields(scene, seed)
        of_noise = compose.noise_gain(log_reflectance)
        noise = {
            name: compose.static_noise(
                scene, fields, name, unit, of_noise, acquisition.background
            )
            for name in computed
        }
        if moved.blink.any():
            noise = {name: np.where(moved.blink, 0.0, level) for name, level in noise.items()}

    spread = None
    if preset.sharpness is not None:
        spread = share_spread(
            preset.sharpness, shape, grid.pitch_um, seed, acquisition.motion
        )

    def smoothed(maps: Sequence[np.ndarray]) -> np.ndarray:
        """A map of the scan from those of its volumes."""
        return merged(maps, preset.smooth_px, preset.smooth_across)

    def as_shown(maps: Sequence[np.ndarray], name: str) -> np.ndarray:
        """The flow of a slab as the scan shows it, from that of every volume."""
        if spread is None:
            return smoothed(maps)
        sigma_um = preset.sharpness.blur_um[1 if preset.slabs[name].removal else 0]
        return spread_out(smoothed(maps), spread, sigma_um, grid.pitch_um)

    flow_of = {name: as_shown(flows[name], name) for name in computed}
    lost, grey_left, noise_left, haze, back = {}, {}, {}, {}, {}
    for name, of_volumes in vessels_above.items():
        shown_above = smoothed(of_volumes)
        about = compose.above_about(shown_above, preset.removal_reach_um, grid.pitch_um)
        if preset.removal_loss > 0:
            lost[name] = compose.lost_to_removal(
                about, preset.removal_loss, unit, preset.removal_power
            )
            if preset.removal_even[0] > 0:
                back[name] = compose.back_from_removal(
                    flow_of[name],
                    lost[name],
                    preset.removal_even,
                    preset.slabs[name].gain,
                    grid.pitch_um,
                )
        if of_noise_taken:
            near = None
            if preset.removal_noise_near[0] > 0:
                near = compose.share_of_own_flow(
                    flow_of[name],
                    preset.removal_noise_near,
                    unit,
                    grid.pitch_um,
                    "removal_noise_near",
                )
            noise_left[name] = compose.noise_after_removal(
                noise[name], about, preset.removal_noise, unit, near
            )
        if has_haze:
            haze[name] = compose.haze_of_removal(
                shown_above, preset.removal_haze, unit, grid.pitch_um
            )
        if preset.removal_grey > 0:
            if name in copies:
                shown_above = smoothed(copies[name])
            grey_left[name] = compose.grey_of_removal(shown_above, preset.removal_grey, unit)

    gain = gain_of_picture(display, acquisition.display_gain)
    laid_on = {name: smoothed(of_volumes) * gain for name, of_volumes in of_ground.items()}

    by_flow = preset.noise_beside_flow[0] > 0
    before_display, before_removal, noise_free, made = {}, {}, {}, {}
    for name in computed:
        flow = flow_of[name]
        for left in (grey_left, haze):
            if name in left and preset.removal_near[0] > 0:
                left[name] = left[name] * compose.share_of_own_flow(
                    flow, preset.removal_near, unit, grid.pitch_um
                )
        if name in haze:
            laid_on[name] = laid_on.get(name, 0.0) + haze[name] * gain
        tail = smoothed(tails[name]) if name in with_tail else None
        if by_flow and name in with_tail and preset.slabs[name].removal:
            noise_left[name] = noise_left.get(name, noise[name]) * compose.rise_beside_flow(
                flow, preset.noise_beside_flow, unit, grid.pitch_um
            )
        made[name] = compose.composed(
            flow,
            tail,
            noise[name],
            preset.slabs[name],
            preset.removal_residue,
            unit,
            lost.get(name),
            noise_left.get(name),
        )
        shown, unremoved = made[name].linear, made[name].raw
        if name in back:
            shown = shown + back[name]
        if name in grey_left:
            shown = shown + unit * grey_left[name]
        if moved.rise is not None:
            # a bright line raises what lies below free flow, by less in a thin slab
            tissue_um = _tissue_of_slab_um(scene, name)
            share = moved.rise * np.minimum(1.0, tissue_um / _TISSUE_OF_A_FULL_RISE_UM)
            shown, unremoved = _raised(shown, share, unit), _raised(unremoved, share, unit)
        before_display[name] = shown / unit * gain
        if name in names:
            noise_free[name] = as_shown([of.clean[name] for of in projections], name)
            if preset.slabs[name].removal:
                before_removal[name] = unremoved / unit * gain
    ready = {
        name: processed(
            picture,
            _display_of_slab(preset, name),
            acquisition.processing,
            grid.pitch_um,
            laid_on.get(name),
        )
        for name, picture in before_display.items()
    }
    black = display.black + acquisition.black_shift
    white = white_of_shot(display, black, ready.get(_WHITE_SLAB), acquisition.display_gain)

    pixels = preset.export_pixels
    images, linear, clean, raw = {}, {}, {}, {}
    curve = (display.gamma, display.levels, display.shoulder)
    for name in names:
        grey = grey_levels(ready[name], black, white, *curve)
        images[name] = exported(grey, pixels, display.jpeg_quality)
        linear[name] = _on_export_grid(_in_32_bits(before_display[name]), pixels, least=0.0)
        clean[name] = _on_export_grid(
            _in_32_bits(noise_free[name]), pixels, least=0.0, most=1.0
        )
        if name in before_removal:
            unremoved = processed(
                before_removal[name], display, acquisition.processing, grid.pitch_um
            )
            grey = grey_levels(unremoved, black, white, *curve)
            raw[name] = exported(grey, pixels, display.jpeg_quality)

    volumes = len(projections)
    counts = {
        "lumen_fraction": {name: scene.counts["lumen_fraction"][name] for name in names},
        "lumen_outside_slabs": sum(outside) / volumes,
        "lumen_unseen": {
            name: sum(_share(v.unseen[name], v.lumen[name]) for v in projections) / volumes
            for name in names
        },
        "segments_without_speed": scene.counts["segments_without_speed"],
        "segments_with_speed_0": scene.counts["segments_with_speed_0"],
    }
    with np.errstate(under="ignore"):
        back_in_v = {name: _in_32_bits(back[name] / unit) for name in names if name in back}
    of_motion = _record_of_motion(grid, moved)
    record: dict[str, Any] = {
        "preset": preset.name,
        "preset_changes": _preset_changes(preset),
        "forms": forms_of(preset),
        "seed": seed,
        "acquisition": dataclasses.asdict(acquisition),
        "beam_um": width_um,
        "plateau_gain": unit,
        "white": white,
        "network": {
            key: copy.deepcopy(scene.meta.get(key)) for key in ("seed", "anat", "traits")
        },
        "field": {
            "centre_mm": tuple(float(part) for part in grid.centre_mm),
            "field_mm": float(grid.field_mm),
            "a_scans": int(grid.a_scans),
        },
        "scene_sha256": _digest_of_scene(scene),
        "volumes": of_motion.pop("volumes"),
        "strips": of_motion.pop("strips"),
        "reflectance_log10": _in_32_bits(log_reflectance),
        "reflectance_parts": {part: _in_32_bits(values) for part, values in parts.items()},
        **of_motion,
        "replica": {name: made[name].replica for name in names},
        "replica_left": {name: made[name].replica_left for name in names},
        "removed_flow": {name: made[name].removed_flow for name in names},
        "lost_to_removal": {name: _in_32_bits(lost[name]) for name in names if name in lost},
        "grey_of_removal": {
            name: _in_32_bits(grey_left[name]) for name in names if name in grey_left
        },
        "back_from_removal": back_in_v,
        "share_spread": None if spread is None else _in_32_bits(spread),
        "counts": counts,
    }
    return Shot(images=images, linear=linear, clean=clean, raw=raw, record=record)
