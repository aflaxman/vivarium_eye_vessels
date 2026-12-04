"""An acquisition of the OCTA instrument: one scan of a scene, and the pictures it gives.

A scene (:mod:`~vivarium_eye_vessels.octa.scene`) is one field of one eye as one device
finds it, before it scans. An acquisition is one scan of that scene: ``acquire(scene,
seed, acquisition)`` takes the cells of the scene through the chain of the instrument
and returns a :class:`Shot`, the exported picture of every slab that was asked for with
what was computed on the way.

    scan = Acquisition(motion=0.0)
    shot = acquire(scene, seed=3, acquisition=scan)
    shot.images["superficial"]          # the exported picture, grey levels 0 to 255
    shot.linear["deep"]                 # the same before the display curve, in units of V
    shot.clean["deep"]                  # the noise-free signal: 1 is free flow
    shot.raw["deep"]                    # the picture before the removal of projections
    shot.record["white"], shot.record["counts"], shot.record["replica"]["deep"]

**The chain.** Each step is a function of this module that another can take the place
of. In the order in which a scan passes through them:

- *The beam and the overlap law* (:func:`cell_under_beam`). In every depth cell that
  holds lumen, a Gaussian beam is laid over the fine grid: of the width of the preset
  with the defocus of the scan (:func:`beam_um`), and wider along the fast axis of the
  volume by the travel of the beam during one A-scan (:func:`beam_sigmas_px`). It gives
  o, the share of the beam that lies over lumen, m, the same weighted by flow, and the
  signal of the cell relative to free flow, s = m / (B (1 - o) + o), with the overlap
  constant B of the preset. Nothing here depends on depth.
- *Sampling* (:func:`cells_at_a_scans`). An A-scan reads each of these maps at its
  centre, as the mean of the four fine pixels that meet there. That gives for every cell
  the signal S, the lumen share O and the looks Phi of the lumen under the beam, in the
  geometry of the volume. A scene keeps them for the width of a beam, so the costly part
  of a scan is done once for all scans with the same beam.
- *The looks that an A-scan sees* (:func:`looks_seen`). A look is one independent
  reading of the fluctuating signal of moving blood. Counted from the top, an A-scan
  sees the first ``looks_max`` looks of blood, each lumen by the share of the beam that
  it fills, and nothing deeper in blood: neither the lower part of a wide lumen nor a
  vessel under it.
- *Speckle* (:func:`speckle_normals`, :func:`largest_look`). In every cell the signal is
  multiplied by the largest of the n looks that are seen there, each a number of mean 1
  by the law of a look of the preset (``look_law``). Under the law that every preset
  holds a look is a log-normal number: for a standard normal z, exp(sd q - sd^2 / 2)
  with q the quantile of N(z)^(1 / n), n whole or a fraction. Under the other law it is
  the mean of one to three Weibull variates, at the same share N(z)^(1 / n). z is
  independent between volumes and, unless the preset gives the speckle a correlation in
  depth, between cells; along the fast axis it is a first-order autoregressive series.
  Every cell of every volume has a generator of its own, named by the seed, the stream,
  the volume and the number of the cell, so that the speckle of a cell does not depend
  on what else a scene holds.
- *Projection* (:func:`project`). The flow of a slab at an A-scan is the largest
  speckled signal over the cells of the slab that the A-scan sees. So a lumen reads, on
  average, the expected largest of its looks times its noise-free signal: that, not the
  overlap law, sets a capillary against a wide vessel. A vessel with ``looks_max`` looks
  or more reads :func:`~vivarium_eye_vessels.octa.presets.plateau_gain` times the
  signal of free flow, which is the unit V of the picture; with a speckle that is
  correlated in depth that unit is lower, because the cells of a lumen then give a
  projection fewer independent values.
- *Tails.* A vessel leaves a copy of itself in every slab below it. The tail of a slab
  that does not begin at the inner surface is a second projection of the cells above
  its top that are seen (:func:`project` with ``above``), with a speckle of its own
  from the stream ``tail``, times the weight of the tail
  (:func:`~vivarium_eye_vessels.octa.compose.tail_weights`) and the tails setting of
  the scan: the copy of a vessel is that share of a picture value which the vessel
  could have had, with a grain of its own.
- *Reflectance.* The flow and the tail of every volume are multiplied by what the
  reflectance of the scan makes of them
  (:func:`~vivarium_eye_vessels.octa.compose.reflectance`,
  :func:`~vivarium_eye_vessels.octa.compose.flow_factor`): signal strength, tilt,
  vignette and the shadows of floaters.
- *Merging and smoothing* (:func:`merged`). The volumes of a device that scans twice,
  with crossed fast axes, are merged by their mean, and a Gaussian of ``smooth_px``
  pixels stands for all blur beyond the beam.
- *Static noise, composition and removal.* Tissue that does not move gives a signal as
  well: every slab has the noise of the two depth zones of the preset, which the slabs
  of a scan share (:func:`~vivarium_eye_vessels.octa.compose.zone_fields`,
  :func:`~vivarium_eye_vessels.octa.compose.static_noise`). A slab shows the largest
  of its flow times the flow gain of its rule, its tail and its noise; where the device
  removes projections, flow is kept where it stands out from what is left of the tail
  (:func:`~vivarium_eye_vessels.octa.compose.composed`).
- *Display and export* (:func:`processed`, :func:`white_of_shot`, :func:`grey_levels`,
  :func:`exported`). The picture in units of V, times the display gain of the scan,
  loses the offsets of its rows and a local background where the software of the device
  takes them away, is mapped from black to white, bent by a gamma, cut to the grey
  levels of the device, resized to the export grid and, where the device writes JPEG
  files, taken through one. The white is a level of the preset, or on a device that
  sets it for every picture the level that puts a percentile of the superficial picture
  at a grey level.

**What this chain does not have yet.** One part of a scan is not in it: motion (events,
strips, blinks, bright lines). ``acquire`` raises ``NotImplementedError`` for a setting
that asks for it, and names it: a scan that it takes has ``motion`` 0 and no blink, as
``Acquisition(motion=0)`` and ``QUIET`` have. :func:`settings_without_a_step` gives
those settings, each with the value at which its step does nothing. The record of a
shot has the entries of that part all the same, with what they hold when nothing of the
kind happened.

**What a step checks.** ``acquire`` is the door: it refuses what is no scene, no seed
and no acquisition, a slab that the preset does not have, and a preset with a number
that the chain cannot compute with, each with a sentence that names it. The steps
behind it trust their caller, who gives them what ``acquire`` would: a step that is
called by itself with a preset, a picture or a number that ``acquire`` would have
refused raises whatever numpy, scipy or Pillow make of it. Three things a step refuses
by itself, because the wrong value would give a wrong array without a word: a beam of a
width below 0 (:func:`beam_sigmas_px`), an overlap constant below 0
(:func:`cell_under_beam`), and a slab that the preset of the scene does not have
(:func:`project`). And two because they would take memory without bound: a speckle that
is correlated over more than 500 um of depth (:func:`speckle_normals`,
:func:`project`), and a Gaussian filter with a sigma of more than 256 pixels of the
grid that it filters, which is refused wherever the chain filters: the beam
(:func:`cell_under_beam`), the smoothing (:func:`merged`) and the local background
(:func:`processed`).

**What a seed fixes.** ``acquire`` is a function of its arguments: the same call gives
the same arrays. A seed is a whole number from 0 up, of any size
(:func:`~vivarium_eye_vessels.octa.randomise.checked_seed`). One slab asked for alone is
the slab that it is together with the others. On a device with a white for every
picture the superficial slab is then computed for the white and not returned.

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
import io
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, NamedTuple, ParamSpec, TypeVar

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.signal import lfilter
from scipy.special import ndtr, ndtri

from vivarium_eye_vessels.octa import compose, raster
from vivarium_eye_vessels.octa.compose import _MOST_SIGMA_PX
from vivarium_eye_vessels.octa.presets import (
    _MOST_SPECKLE_DEPTH_UM,
    LOOK_LAWS,
    PRESETS,
    Display,
    Preset,
    _weibull_quantile,
    plateau_gain,
)
from vivarium_eye_vessels.octa.randomise import (
    QUIET,
    Acquisition,
    checked_seed,
    generator,
)
from vivarium_eye_vessels.octa.scene import FINE_PER_A_SCAN, Cell, Scene

# The index of a depth cell in the key of its random numbers: the number of the cell,
# counted from the inner limiting membrane of the layer model, plus this. A cell above
# that membrane has a number below 0, and a key holds no number below 0.
CELL_KEY = 1000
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
# Where the beam finds less lumen than this in a cell, the lumen there has no looks.
_LEAST_LUMEN = 1e-6
# A number of looks within this of 1 is one look.
_ABOUT_ONE_LOOK = 1e-6
# The largest of n looks is the quantile of u^(1 / n): that number is kept inside these.
_LEAST_QUANTILE, _MOST_QUANTILE = 1e-300, 1.0 - 1e-16
# The trend of the row means of a picture is taken with a Gaussian of this many rows.
_ROW_TREND_ROWS = 15.0
# The slab whose picture gives the white of a device that sets it for every picture.
_WHITE_SLAB = "superficial"
# The surface above which there is no vessel: a slab that begins there has no tail.
_INNER_SURFACE = "ILM"
# The settings of a scan whose step this chain does not have, with the value at which
# that step does nothing and what the step is.
_WITHOUT_A_STEP: dict[str, tuple[float, str]] = {
    "blinks": (0, "blinks"),
    "motion": (0.0, "residual motion"),
}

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
    preset a side, row 0 superior and column 0 at the smallest x. ``linear`` is each
    picture before the display curve, in units of V and times the display gain of the
    scan. ``clean`` is the noise-free signal of the slab, 1 for free flow: the largest
    signal over the cells of the slab that an A-scan sees, in the geometry that was
    acquired, merged and smoothed as the picture is. Both are 32-bit numbers on the
    grid of the exported picture; where that is not the grid of the A-scans they are
    resized as the picture is, and what the resize makes beyond their range is cut off:
    ``linear`` is nowhere below 0 and ``clean`` lies between 0 and 1. ``raw`` holds, for
    every slab from which the device removes projections, the picture of that slab
    before the removal, displayed as the picture is.

    ``record`` says what acted where: the name of the ``preset`` and the fields in
    which it differs from the preset of that name (``preset_changes``); the ``forms``
    with which the picture was made, also where they are those of the preset of that
    name (``look_law``, ``speckle_pairs``, ``looks_rule``, ``speckle_depth_um``,
    ``looks_max``, ``tail_by_calibre_um`` and, for the two noise zones,
    ``scale_per_um``); the ``seed``;
    the settings of the ``acquisition``; the width of the beam (``beam_um``), the
    ``plateau_gain`` of the scan, which is its unit V, and its ``white``; what the
    description of the ``network`` gives of the eye (``seed``, ``anat``, ``traits``);
    for each of the ``volumes`` its ``fast_axis``, its ``events``, the displacement of
    each of its B-scans in fine pixels and in um (``offset_px``, ``offset_um``: along
    x, along y) and its ``blinks``; the ``strips`` of the merged picture; and
    ``counts``. The counts are the ``lumen_fraction`` of each slab (the share of the
    field that lies over lumen in it), ``lumen_outside_slabs`` (the share of the lumen
    under the beam that lies in none of the slabs asked for), ``lumen_unseen`` (the
    share of the lumen of each slab that no A-scan sees, because it lies under
    ``looks_max`` looks of blood), ``segments_without_speed`` and
    ``segments_with_speed_0``. The record also has maps on the grid of the A-scans:
    ``reflectance_log10`` (the logarithm, base 10, of the reflectance of the scan
    relative to the median scan) and under ``reflectance_parts`` the four parts that
    it is the sum of (``signal``, ``vignette``, ``tilt``, ``floaters``); ``rise`` (how
    far a bright line raised a pixel towards free flow), ``line_gain`` (the gain of a
    dark line), ``blink``, ``displacement_um``, ``doubling_um``; and, by slab, three
    masks of where a tail acted: ``replica`` (the copy of a vessel above stands over
    flow and noise before the removal of projections), ``replica_left`` (what the
    removal leaves of it still does) and ``removed_flow`` (the removal took flow of
    the slab itself away).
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
    """The cells of a scene as the A-scans of one volume read them, without a
    displacement: for the cells that hold lumen (``cells``, their numbers from the top
    down) the noise-free ``signal`` relative to free flow, the ``lumen`` share of the
    beam and the ``looks`` of the lumen under the beam, each as 32-bit numbers over
    (cells, rows, columns of a picture)."""

    cells: np.ndarray
    signal: np.ndarray
    lumen: np.ndarray
    looks: np.ndarray


class Projection(NamedTuple):
    """One volume of a scan, slab by slab, at its A-scans: the ``flow`` (the largest
    speckled signal over the cells of the slab that are seen), the same without
    speckle (``clean``), the ``looks`` that are seen in the slab, and two sums over the
    A-scans and the cells of the slab: of the ``lumen`` share of the beam, and of the
    part of it that is ``unseen``. Where a volume is projected for the tails of its
    slabs, the cells of a slab are those above its top."""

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
    reach = [int(_FILTER_SIGMAS * sigma + 0.5) for sigma in sigma_px]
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
@_underflow_is_zero
def cells_at_a_scans(scene: Scene, beam_fwhm_um: float, volume: int) -> Sampled:
    """The cells of a scene as the A-scans of a volume read them under a beam of the
    width ``beam_fwhm_um``, where no B-scan is displaced.

    ``volume`` is 0 for the volume whose fast axis lies along x and 1 for the one whose
    fast axis lies along y. Every map of :func:`cell_under_beam` is read at the centre
    of each A-scan, as the mean of the four fine pixels that meet there; the looks are
    the sampled third map over the sampled lumen share, and 0 where the beam finds
    next to no lumen. The scene keeps the result for the width of the beam: arrays
    that cannot be written to.
    """
    fast = _array_axis_of_fast_axis(volume)

    def read() -> Sampled:
        grid, preset = scene.grid, scene.preset
        across, along = beam_sigmas_px(preset, beam_fwhm_um)
        sigma_px = (across, along) if fast == 1 else (along, across)
        cells = grid.k_top + np.flatnonzero(scene.occupied)
        shape = (len(cells), grid.a_scans, grid.a_scans)
        signal, lumen, looks = (np.zeros(shape, dtype=np.float32) for _ in range(3))
        for number, k in enumerate(cells):
            fine = cell_under_beam(scene.cell(int(k)), sigma_px, preset.overlap_b)
            signal[number] = grid.at_a_scans(fine[0])
            lumen[number] = grid.at_a_scans(fine[1])
            np.divide(
                grid.at_a_scans(fine[2]),
                lumen[number],
                out=looks[number],
                where=lumen[number] > _LEAST_LUMEN,
            )
        return Sampled(cells, signal, lumen, looks)

    return scene.cached(beam_fwhm_um, ("cells at the A-scans", volume), read)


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


def _series_of_cell(
    seed: int, stream: str, volume: int, cell: int, shape: tuple[int, int], corr: float
) -> np.ndarray:
    """The normal numbers of the generator of one cell of one volume, as a stationary
    series along the fast axis of the volume."""
    drawn = generator(seed, stream, volume, int(cell) + CELL_KEY).standard_normal(shape)
    if corr == 0:
        return drawn
    along = _array_axis_of_fast_axis(volume)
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
) -> np.ndarray:
    """The standard normal numbers from which the speckle of one depth cell of one
    volume is made: one for every A-scan, over the rows and columns of a picture.

    They come from the generator of the cell: that of the seed, the stream
    (``"speckle"``), the volume and the number of the cell plus ``CELL_KEY``. Along
    the fast axis of the volume, which for volume 0 runs along the rows of a picture
    and for volume 1 along its columns, they are a stationary series with the
    correlation ``corr`` between neighbours: z[m] = corr z[m - 1] + sqrt(1 - corr^2)
    e[m] with z[0] = e[0]. Along the slow axis they are independent.

    With ``depth_um`` above 0 the speckle is correlated in depth as well: the numbers
    of a cell are then a Gaussian mean, of that full width at half maximum, of the
    series of the cells about it, by their absolute numbers, divided by the root of
    the sum of the squared weights. They are standard normal again, and the same
    whatever cells a scene holds. A ``depth_um`` above 500 um raises ``ValueError``.
    """
    weights = _depth_weights(depth_um)
    reach = len(weights) // 2
    if not reach:
        return _series_of_cell(seed, stream, volume, cell, shape, corr)
    total = np.zeros(shape)
    for k, weight in zip(range(cell - reach, cell + reach + 1), weights):
        total += weight * _series_of_cell(seed, stream, volume, k, shape, corr)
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
    ) -> None:
        self._of = (seed, stream, volume)
        self._shape, self._corr = shape, corr
        self._weights = _depth_weights(depth_um)
        self._series: dict[int, np.ndarray] = {}

    def of_cell(self, cell: int) -> np.ndarray:
        """The normal numbers of a cell, at every A-scan."""
        reach = len(self._weights) // 2
        if not reach:
            return _series_of_cell(*self._of, cell, self._shape, self._corr)
        for held in [k for k in self._series if k < cell - reach]:
            del self._series[held]
        total = np.zeros(self._shape)
        for k, weight in zip(range(cell - reach, cell + reach + 1), self._weights):
            if k not in self._series:
                self._series[k] = _series_of_cell(*self._of, k, self._shape, self._corr)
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
    speckle_cv: float,
    slabs: Sequence[str],
    looks_max: float | None = None,
    stream: str = "speckle",
    above: bool = False,
) -> Projection:
    """One volume of a scan of a scene, projected into the slabs ``slabs``.

    ``sampled`` are the cells as the A-scans of the volume read them
    (:func:`cells_at_a_scans`) and ``speckle_cv`` the speckle of one look in this scan:
    that of the preset times the speckle setting; 0 gives no speckle. From the top
    cell down, the looks that each A-scan sees are counted (:func:`looks_seen`; with
    ``looks_max`` of the preset unless another is given), the signal of the cell is
    multiplied by the largest of them (:func:`largest_look`, on the normal numbers of
    the ``stream`` and by the law of a look of the preset), and each slab keeps the
    largest value over its cells that are seen. A cell belongs to a slab at an A-scan
    as the scene says (``Slab.holds``).

    With ``above`` a slab takes, in the place of its own cells, the cells above its top:
    what the vessels over a slab would show, of which their tail in the slab is made
    (on the stream ``"tail"``, a speckle of its own under the same looks). A slab from
    the inner surface has no cell above its top and takes nothing.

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
    normals = None
    if speckle_cv > 0:
        normals = _Normals(
            seed, stream, volume, shape, preset.speckle_corr, preset.speckle_depth_um
        )
    names = list(dict.fromkeys(slabs))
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
        value = signal
        # the speckle of a cell is drawn where a slab takes a place at which it is seen
        if normals is not None and any((seen & inside).any() for inside in taken.values()):
            value = signal * largest_look(
                normals.of_cell(int(k)),
                are_seen,
                speckle_cv,
                preset.look_law,
                preset.speckle_pairs,
            )
        share_seen = np.ones(shape)
        np.divide(are_seen, of_lumen, out=share_seen, where=of_lumen > 0)
        hidden = under_beam * (1.0 - share_seen)
        for name, inside in taken.items():
            lumen[name] += float(under_beam[inside].sum())
            unseen[name] += float(hidden[inside].sum())
            picked = seen & inside
            if picked.any():
                np.maximum(flow[name], np.where(picked, value, 0.0), out=flow[name])
                np.maximum(clean[name], np.where(picked, signal, 0.0), out=clean[name])
                looks[name] += np.where(picked, are_seen, 0.0)
    if math.isfinite(looks_max):
        for name in names:
            np.minimum(looks[name], looks_max, out=looks[name])
    return Projection(flow, clean, looks, lumen, unseen)


@_underflow_is_zero
def merged(volumes: Sequence[np.ndarray], smooth_px: float) -> np.ndarray:
    """One map of a scan from the maps of its volumes: their mean, smoothed with a
    Gaussian of ``smooth_px`` pixels that repeats the value at the edge. A smoothing
    over more than 256 pixels raises ``ValueError``."""
    _no_longer_filter(smooth_px, "The smoothing of a picture (smooth_px)")
    mean = np.zeros(np.shape(volumes[0]))
    for volume in volumes:
        mean += volume / len(volumes)
    return ndimage.gaussian_filter(mean, smooth_px, mode="nearest")


# ----------------------------------------------------------------------------
# display and export
# ----------------------------------------------------------------------------
@_underflow_is_zero
def processed(
    picture_v: np.ndarray, display: Display, processing: float, pitch_um: float
) -> np.ndarray:
    """A picture in units of V as the software of a device leaves it before the display
    curve: without a share of the offset of each of its rows, and without a share of
    its local background.

    The offset of a row is the mean of the row less the trend of the row means, which
    is taken with a Gaussian of 15 rows; ``row_offset_removal`` x ``processing`` of it
    is subtracted. The local background is the picture under a Gaussian of the sigma of
    ``local_background``, um; its amount x ``processing`` of it is subtracted. Nothing
    falls below 0. ``pitch_um`` is the size of a pixel. A local background over more
    than 256 pixels raises ``ValueError``.
    """
    amount, sigma_um = display.local_background
    if amount * processing > 0:
        _no_longer_filter(sigma_um / pitch_um, "The local background of a display")
    picture = np.asarray(picture_v, dtype=np.float64)
    of_rows = display.row_offset_removal * processing
    if of_rows > 0:
        rows = picture.mean(axis=1)
        trend = ndimage.gaussian_filter1d(rows, _ROW_TREND_ROWS, mode="nearest")
        picture = np.maximum(picture - of_rows * (rows - trend)[:, None], 0.0)
    if amount * processing > 0:
        around = ndimage.gaussian_filter(picture, sigma_um / pitch_um, mode="nearest")
        picture = np.maximum(picture - amount * processing * around, 0.0)
    return picture


def white_of_shot(
    display: Display, black: float, superficial_v: np.ndarray | None = None
) -> float:
    """The level that a shot shows at grey 255, in units of V.

    It is ``white`` of the display, or, where the display sets a white for every
    picture, the level that puts the ``white_percentile`` of the superficial picture
    (``superficial_v``, as it stands before the display curve) at the grey level
    ``white_grey`` above the ``black`` of the shot.
    """
    if display.white_percentile is None:
        return display.white
    if superficial_v is None:
        raise ValueError(
            "A display with a white_percentile takes its white from the picture of the "
            f"slab {_WHITE_SLAB!r}; none was given."
        )
    level = float(np.percentile(superficial_v, display.white_percentile))
    return black + (level - black) * 255.0 / display.white_grey


@_underflow_is_zero
def grey_levels(
    picture_v: np.ndarray, black: float, white: float, gamma: float = 1.0, levels: int = 256
) -> np.ndarray:
    """A picture in units of V as grey levels from 0 to 255, in bytes.

    ``black`` is shown at 0 and ``white`` at 255, with what lies beyond them cut off;
    between them the curve is bent by ``gamma`` and the picture uses ``levels`` grey
    levels at equal steps. A white that is not above the black leaves no range: what
    lies above the black is then white.
    """
    picture = np.asarray(picture_v, dtype=np.float64)
    if white > black:
        shown = np.clip((picture - black) / (white - black), 0.0, 1.0)
    else:
        shown = (picture > black).astype(np.float64)
    if gamma != 1.0:
        shown = shown**gamma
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
    amount, sigma_um = display.local_background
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
            "display.local_background",
            display.local_background,
            amount >= 0 and 0 <= sigma_um <= _MOST_SIGMA_PX * pitch_um,
            f"an amount of 0 or more and a sigma of {widest} of the picture",
        ),
        (
            "display.row_offset_removal",
            display.row_offset_removal,
            display.row_offset_removal >= 0,
            "0 or more",
        ),
    ]
    fields += [
        (f"slabs.{name}.gain", rule.gain, rule.gain >= 0, "0 or more")
        for name, rule in preset.slabs.items()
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


def _check_settings(acquisition: Acquisition) -> None:
    """Refuse a scan that asks for a step that the chain does not have."""
    for name, (off, step) in _WITHOUT_A_STEP.items():
        value = getattr(acquisition, name)
        if value != off:
            raise NotImplementedError(
                f"The chain of the acquisition has no step for {step} yet: it takes "
                f"{name} = {off!r} only, and the acquisition has {name} = {value!r}. "
                "Acquisition(motion=0) and QUIET are scans that it takes."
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


def _forms(preset: Preset) -> dict[str, Any]:
    """The forms of a preset in plain values: the rules of the chain between which the
    evidence has not decided, as the pictures of a shot were made with them."""
    return {
        "look_law": preset.look_law,
        "speckle_pairs": preset.speckle_pairs,
        "looks_rule": preset.looks_rule,
        "speckle_depth_um": preset.speckle_depth_um,
        "looks_max": preset.looks_max,
        "tail_by_calibre_um": preset.tail_by_calibre_um,
        "scale_per_um": tuple(zone.scale_per_um for zone in preset.noise),
    }


def _share(part: float, whole: float) -> float:
    return part / whole if whole > 0 else 0.0


def _where_nothing_moved(scene: Scene) -> dict[str, Any]:
    """The entries of a record for the part of a scan that this chain does not have, as
    they are when nothing of the kind happened: no B-scan was displaced, and no line
    was raised, dimmed or lost."""
    grid = scene.grid
    shape = (grid.a_scans, grid.a_scans)
    volumes = [
        {
            "fast_axis": FAST_AXES[volume],
            "events": [],
            "offset_px": np.zeros((grid.a_scans, 2), dtype=np.int64),
            "offset_um": np.zeros((grid.a_scans, 2)),
            "blinks": [],
        }
        for volume in range(scene.preset.volumes)
    ]
    return {
        "volumes": volumes,
        "strips": [],
        "rise": np.zeros(shape, dtype=np.float32),
        "line_gain": np.ones(shape, dtype=np.float32),
        "blink": np.zeros(shape, dtype=bool),
        "displacement_um": np.zeros(shape, dtype=np.float32),
        "doubling_um": np.zeros(shape, dtype=np.float32),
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
    that make it so, and for a scan with more than 1,000 floaters, by the name of the
    setting. ``NotImplementedError`` is raised for a setting that asks for the part of
    a scan that the chain does not have yet, as the head of the module says: motion
    (``motion``, ``blinks``). The nominal scan has it.
    """
    if not isinstance(scene, Scene):
        raise ValueError(
            "An acquisition is a scan of a Scene (scene.build_scene); got a value of the "
            f"type {type(scene).__name__}."
        )
    seed = checked_seed(seed)
    if acquisition is None:
        acquisition = Acquisition()
    if not isinstance(acquisition, Acquisition):
        raise ValueError(
            "The settings of a scan are an Acquisition (randomise.Acquisition, "
            "randomise.draw) or None for the nominal scan; got a value of the type "
            f"{type(acquisition).__name__}."
        )
    preset, grid = scene.preset, scene.grid
    names = _asked(preset, slabs)
    _check_preset(preset)
    _check_settings(acquisition)
    display = preset.display
    speckle_cv = preset.speckle_cv * acquisition.speckle
    unit = plateau_gain(preset, acquisition.speckle)
    if not 0 < unit < math.inf:
        raise ValueError(
            f"The preset {preset.name!r} sees looks_max = {preset.looks_max} looks, and "
            f"the largest of so many looks with a speckle of {speckle_cv:g} is {unit}: "
            "that is the unit V of a picture, which has to be a number above 0."
        )
    computed = list(names)
    if display.white_percentile is not None and _WHITE_SLAB not in computed:
        computed.append(_WHITE_SLAB)

    width_um = beam_um(preset, acquisition)
    _check_beam(preset, acquisition, width_um)
    shape = (grid.a_scans, grid.a_scans)
    log_reflectance, parts = compose.reflectance(shape, acquisition, seed)
    of_flow = compose.flow_factor(log_reflectance, acquisition.signal, preset.flow_coupling)

    # A slab that does not begin at the inner surface has the tail of the vessels above
    # it: a second projection of the cells above its top, with its weight.
    below = [name for name in computed if preset.slabs[name].top[0] != _INNER_SURFACE]
    weights: dict[str, np.ndarray | float] = {}
    if acquisition.tails > 0:
        weights = {name: compose.tail_weights(scene, name) for name in below}
    with_tail = [name for name in weights if np.any(weights[name] > 0)]
    projections, copies, outside = [], [], []
    for volume in range(preset.volumes):
        sampled = cells_at_a_scans(scene, width_um, volume)
        projections.append(project(scene, sampled, seed, volume, speckle_cv, computed))
        if with_tail:
            copies.append(
                project(
                    scene,
                    sampled,
                    seed,
                    volume,
                    speckle_cv,
                    with_tail,
                    stream="tail",
                    above=True,
                )
            )
        outside.append(_lumen_outside(scene, sampled, names))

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

    before_display, before_removal, noise_free, made = {}, {}, {}, {}
    for name in computed:
        flow = merged(
            [volume.flow[name] * of_flow for volume in projections], preset.smooth_px
        )
        tail = None
        if name in with_tail:
            weight = weights[name] * acquisition.tails
            tail = merged(
                [weight * volume.flow[name] * of_flow for volume in copies], preset.smooth_px
            )
        made[name] = compose.composed(
            flow, tail, noise[name], preset.slabs[name], preset.removal_residue, unit
        )
        before_display[name] = made[name].linear / unit * acquisition.display_gain
        if name in names:
            noise_free[name] = merged(
                [volume.clean[name] for volume in projections], preset.smooth_px
            )
            if preset.slabs[name].removal:
                before_removal[name] = made[name].raw / unit * acquisition.display_gain
    ready = {
        name: processed(picture, display, acquisition.processing, grid.pitch_um)
        for name, picture in before_display.items()
    }
    black = display.black + acquisition.black_shift
    white = white_of_shot(display, black, ready.get(_WHITE_SLAB))

    pixels = preset.export_pixels
    images, linear, clean, raw = {}, {}, {}, {}
    for name in names:
        grey = grey_levels(ready[name], black, white, display.gamma, display.levels)
        images[name] = exported(grey, pixels, display.jpeg_quality)
        linear[name] = _on_export_grid(_in_32_bits(before_display[name]), pixels, least=0.0)
        clean[name] = _on_export_grid(
            _in_32_bits(noise_free[name]), pixels, least=0.0, most=1.0
        )
        if name in before_removal:
            unremoved = processed(
                before_removal[name], display, acquisition.processing, grid.pitch_um
            )
            grey = grey_levels(unremoved, black, white, display.gamma, display.levels)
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
    unmoved = _where_nothing_moved(scene)
    record: dict[str, Any] = {
        "preset": preset.name,
        "preset_changes": _preset_changes(preset),
        "forms": _forms(preset),
        "seed": seed,
        "acquisition": dataclasses.asdict(acquisition),
        "beam_um": width_um,
        "plateau_gain": unit,
        "white": white,
        "network": {
            key: copy.deepcopy(scene.meta.get(key)) for key in ("seed", "anat", "traits")
        },
        "volumes": unmoved.pop("volumes"),
        "strips": unmoved.pop("strips"),
        "reflectance_log10": _in_32_bits(log_reflectance),
        "reflectance_parts": {part: _in_32_bits(values) for part, values in parts.items()},
        **unmoved,
        "replica": {name: made[name].replica for name in names},
        "replica_left": {name: made[name].replica_left for name in names},
        "removed_flow": {name: made[name].removed_flow for name in names},
        "counts": counts,
    }
    return Shot(images=images, linear=linear, clean=clean, raw=raw, record=record)


# ----------------------------------------------------------------------------
# what the chain does not have yet
# ----------------------------------------------------------------------------
def settings_without_a_step() -> dict[str, float | int]:
    """The settings of a scan whose step this chain does not have yet, each with the
    value at which that step does nothing.

    ``acquire`` refuses a scan that has one of them at another value. Whoever has a
    scan with more than the chain takes, such as a scan that the randomiser drew, and
    wants the picture that the chain can make of it, replaces these settings by these
    values and says so with the picture. Where the chain has a step for every setting
    there is nothing to replace.
    """
    return {name: off for name, (off, _) in _WITHOUT_A_STEP.items()}
