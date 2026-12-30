"""How open and how broken the capillary bed of an en face OCTA picture is, measured at
equal length of line by one code for real and rendered pictures.

The closed cells of a bed, counted at a fixed share of the white of a picture, are a
switch on brightness: a picture whose capillaries are a little dimmer shows fewer lines
at that cut, and so fewer closed cells. The measures of this module do not hang on one
threshold. They follow the centre lines of everything line-like in a picture, whatever
its brightness, and read the picture at the cut that leaves a given length of line. ::

    from vivarium_eye_vessels.vnv import octa_continuity as oc
    from vivarium_eye_vessels.vnv import octa_measures as om

    valid = om.valid_mask("angiovue_3mm", superficial.shape)
    region = oc.parafovea(superficial, pixel_um=9.87, valid=valid)
    bed = oc.continuity(superficial, pixel_um=9.87, valid=region)
    bed["closed_share"]    # of the dark ground, at the cut that leaves 15 mm/mm2 of line

``QUANTITIES`` says what every number of such a result is.

A picture is a 2-D array of grey levels (0 to 255), ``um`` the size of its pixels in
micrometres and ``region`` the mask of the pixels in which the bed is measured. Nothing
here knows whether a picture is the export of a device or a rendering, and nothing here
opens a file. Lengths are in um unless a name ends in ``_px``.

**Definitions.**

white W
    The 99th percentile of the grey of the whole picture. A cut c is the grey c W.
closed share
    Of the dark ground of the whole picture (the pixels below a cut), the share that
    lies in closed cells: 4-connected dark components that do not touch the frame and
    whose area is ``CELL_LEAST_UM2`` to ``CELL_MOST_UM2``.
crest
    The centre line of anything line-like or dot-like: a pixel of the picture smoothed
    with a Gaussian of ``CREST_SIGMA_UM`` that is a maximum across the line, thinned to
    one pixel. An end is joined to the nearest crest within three pixels where the
    picture does not dip by more than a fifth on the way, because lines merge before
    they meet. There is no cut on brightness: noise has crests too.
crest brightness
    The grey of the picture smoothed with half a pixel, on the crest pixel.
line set S(c)
    The crest pixels at least c W bright, without twigs of one or two pixels at a
    junction: what a tracer that cuts at c would draw. Its length counts 1 for a step
    to one of the four neighbours, sqrt 2 for a diagonal step and one pixel more for
    every connected piece, so that a lone pixel is one pixel long.
free end
    A pixel of S(c) with one neighbour in S(c); a lone pixel has two.
piece
    A connected part of S(c). The share of the largest piece is its length over that of
    all pieces.
strand
    A crest followed along its course, straight on through junctions and crossings: at
    a fork the branch that turns it least, and none if that turn is more than
    ``TURN_LIMIT_DEG``. A strand runs through the dim stretches of a line.
run, gap
    Along a strand, a stretch whose brightness stays at or above the cut, and a stretch
    below the cut between two runs of the same strand. The run weighted by length is
    the run that holds a random point of the visible line; the depth of a gap is its
    mean brightness over that of the two runs beside it.
ahead of an end
    The nearest pixel of S(c) in a cone of ``AHEAD_CONE_DEG`` about the direction in
    which a line arrives at its free end, at least 1.5 pixels and at most 30, 60 or 80
    um away. The same search sideways is the control: how often a line lies there by
    chance.
alignment
    In blocks of 300 um, the length of the mean of exp(2 i angle) over the pixels of
    S(c), every strand with the direction of its long axis in the block; 1 where all
    are parallel. "Between" leaves out the pairs of pixels of one strand.
links, spurs, islands
    The stretches of S(c) between its forks, by how they hang in the net: a link has a
    fork at both ends, a spur at one, an island at none.
spacing
    From a pixel of S(c) along the normal to the line, the distance to the next pixel
    of S(c), on each side, within 120 um.
beading along strands
    On the strands of 17 pixels and more that are at least 0.3 W bright on average: the
    brightness less its running mean over 9 pixels, without the four pixels at either
    end; its SD over the mean brightness, and its autocorrelation at 1 to 6 pixels.
floor
    The 20th percentile of the lightly smoothed picture in a window of 5 x 5 pixels,
    which is the level of the gaps beside each place; its median over the region, over
    W. Grain of the floor: the robust SD of the picture less its 3 x 3 median over the
    darker half of the region, over W. Specks: 8-connected pieces of the bright phase
    of fewer than 4 pixels, per mm2.
equal length of line
    The cut for a length of line is the c at which S(c) has that length per area,
    looked for on the cuts ``LENGTH_CUTS`` and between two of them along a straight
    line; everything "at that cut" is then measured at that very cut.
    ``LINE_MM_PER_MM2`` is the length at which real pictures were read.

**Where a bed is measured.** W and the closed share are of the whole picture, as a
viewer of a tile sees them; the crests, the line set, the strands, the floor and the
beading are read inside the region. Real pictures of a scan were read in
:func:`parafovea`, which is found on the superficial picture of the scan and serves
every slab of it, and a small cut-out was read whole. Whoever holds renderings against
real pictures gives both the same region.

**Known biases and limits**, the same for real and rendered pictures because both have
the same grid of pixels. A line that ends shows its end half a width beyond the end of
its axis at a cut of half its brightness, so a run is longer and a gap shorter than the
axis by one width. A crest on a grid of pixels is up to 8 % longer than the line it
follows. Two parallel lines nearer than about 30 um give one crest. In a bed with
meshes of 80 um the free ends do not see a gap of a few pixels in the wall of a mesh:
what is left of the wall beside the gap is a stub of a pixel or two at a junction and
is taken off as a twig. There a free end is a wall that the cut leaves alone at a
junction. A strand ends at some crossings of a net where the line goes on, so the run
weighted by length reads short there, by 4 to 9 % in a square net. Noise breaks crests
where the picture does not dip: a noise of 0.05 W gave a net with planted gaps a tenth
to a half more free ends than it has. A smooth line that is turned against the grid
reads a beading of 0.03 to 0.07, and below 0.01 along the rows or the columns. And the
cut for a length of line is exact only where the length falls evenly with the cut:
``line_mm_per_mm2`` of a result says what the line set has at the cut that was found.
Where the line set is longer than was asked for at every cut of ``LENGTH_CUTS``, the
cut is the last of them; where it is shorter at every one, there is no cut.

**What is refused, and what is NaN.** :func:`continuity`, :func:`parafovea` and
:func:`trace` are the doors of the module for a picture: each refuses, with a
``ValueError`` that names the argument, a picture that is no 2-D array of finite
numbers, a size of a pixel or a length of line that is not above 0 and a mask of another
shape than the picture; the tracer also a cut and a least length that are no finite
numbers of 0 or more. :func:`tracing_measures` and :func:`agreement` are the doors for a
drawing, which may come from anywhere: a drawing is a 2-D array of truth values, or of 0
and 1, and a grey picture is none; the size of a pixel is a finite number above 0, a
region has the shape of its drawing, a margin is a whole number of 0 or more, two
drawings that are compared have one shape, and a tolerance is a finite number of 0 or
more. Whatever finds crests (:func:`continuity`, :func:`trace`, :func:`crests`) also
refuses pixels of more than 80 um, which the Gaussian of 10 um does not span, and pixels
so small that the Gaussian of 20 um, which reaches 80 um to either side, is longer than
the shorter side of the picture: a picture of 304 pixels a side is read with pixels of
more than 0.53 um, and one with pixels of 10 um has at least 17 pixels a side. Ever
smaller pixels would take memory without bound. The other functions trust their caller.
What a picture does not have is NaN and no error: the numbers at the cut where no cut
leaves the length of line, the beading where no strand is long and bright enough, and
everything but W for a region without a pixel and for a picture whose white is 0.

**The tracer.** :func:`trace` is the line set at one cut, ``TRACER_CUT``, and
:func:`tracing_measures` measures any drawing of lines, a hand tracing among them, as a
drawing with one pen. These numbers are diagnostics, each with its own definition, and no
score is made of them. They depend on the network and on the instrument together, and one
preset, ``plex_3mm_export``, was fitted on them, in the first of its two fits and among other
measures (``docs/validation.md``, section 7.11).
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Sequence
from typing import Any, ParamSpec, TypeVar

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

from vivarium_eye_vessels.vnv.octa_measures import (
    WIDE_SMOOTH_PX,
    Quantity,
    avascular_zone,
    robust_sd,
    upsample_bicubic,
    vessel_mask,
    wide_vessels,
)

# The length of line at which a picture is read, mm of line per mm2.
LINE_MM_PER_MM2 = 15.0
# The cuts, as shares of W, at which the length of the line set is taken when the cut
# for a length of line is looked for.
LENGTH_CUTS = (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75)
# The cuts of the curve of the closed share, and those at which specks are counted.
CURVE_CUTS = (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7)
SPECK_CUTS = (0.3, 0.4, 0.5)
# Shares of bright pixels at which the closed share is read as well.
BRIGHT_SHARES = (0.2, 0.3, 0.4, 0.5)
# The area of a closed cell: 12 to 3,000 pixels of a tile of 4.69 um a pixel, the window
# in which closed cells were first counted.
CELL_LEAST_UM2 = 265.0
CELL_MOST_UM2 = 66000.0
CREST_SIGMA_UM = 10.0
CREST_CURVATURE = 0.002  # of W per pixel^2: only keeps flat ground from counting
WELD_REACH_PX = 3.2
WELD_KEEP = 0.8
WELD_LEAST_RATIO = 0.5
TURN_LIMIT_DEG = 55.0
AHEAD_CONE_DEG = 30.0
AHEAD_REACH_UM = (30.0, 60.0, 80.0)
# The beading is read on the strands that are at least so bright on average, as a share
# of W: the brightness less its running mean over a window, and its autocorrelation up
# to a lag. A strand is long enough for it when what is left of it without half a window
# at either end is more than two pixels longer than the longest lag: from 17 pixels on.
BEAD_LEAST_MEAN = 0.3
BEAD_WINDOW_PX = 9
BEAD_LAGS = 6
BEAD_LEAST_PX = 2 * (BEAD_WINDOW_PX // 2) + BEAD_LAGS + 3
# A block of the alignment counts from so many pixels of line, and the next line across
# is looked for within this distance.
ALIGNMENT_LEAST_PX = 15
SPACING_REACH_UM = 120.0
FOUR = ndimage.generate_binary_structure(2, 1)
EIGHT = np.ones((3, 3), dtype=bool)

# The tracer: the cut of its line set, as a share of W, and the length below which it
# drops a piece. Both were chosen once, by the agreement of its centre lines with those
# of the hand tracings at a tolerance of one pixel, on the cut-outs 1 to 21 of
# Giarratano et al. 2020 (doi:10.1167/tvst.9.13.5), which are the part of that set on
# which methods are trained; they are the same for every picture of every device.
TRACER_CUT = 0.25
TRACER_LEAST_UM = 0.0
# The pen with which a tracing is drawn again: the strokes of the hand tracings are 1.7
# pixels wide.
PEN = np.ones((2, 2), dtype=bool)

# The parafovea, um from the centre of the avascular zone, and what is left out of it:
# the frame of the picture, the wide vessels with a margin and the zone with a margin.
PARAFOVEA_UM = (500.0, 1400.0)
FRAME_PX = 4
WIDE_MARGIN_UM = 30.0
ZONE_MARGIN_UM = 20.0

# How far a Gaussian filter reaches to either side, in its SDs.
_FILTER_SIGMAS = 4.0

_Arguments = ParamSpec("_Arguments")
_Result = TypeVar("_Result")


def _whatever_numpy_reports(
    function: Callable[_Arguments, _Result],
) -> Callable[_Arguments, _Result]:
    """The function, computed the same however numpy is set to report a division by zero
    or an invalid number. Vivarium makes numpy raise on them for the whole process; a
    measure gives NaN for what cannot be read, as it did when real pictures were read."""

    @functools.wraps(function)
    def computed(*args: _Arguments.args, **kwargs: _Arguments.kwargs) -> _Result:
        with np.errstate(all="ignore"):
            return function(*args, **kwargs)

    return computed


def _is_size(value: Any) -> bool:
    """Whether a value is one finite number above 0."""
    number = isinstance(value, (int, float, np.integer, np.floating))
    return number and not isinstance(value, bool) and bool(0 < value < np.inf)


def _checked(
    picture: Any, pixel_um: Any, valid: Any, named: str = "picture"
) -> tuple[np.ndarray, np.ndarray]:
    """A picture as the measures read it, and its region: the picture as an array of
    64-bit numbers, and the mask that was given, or one that holds every pixel.

    ``ValueError`` is raised, with the name of the argument, for a picture that is no
    2-D array of finite numbers, for a size of a pixel that is no finite number above
    0, and for a mask that is not of the shape of the picture."""
    try:
        img = np.asarray(picture, dtype=float)
    except (TypeError, ValueError):
        img = np.zeros(0)
    if img.ndim != 2 or not img.size:
        shape = getattr(picture, "shape", None)
        given = (
            f"a value of the type {type(picture).__name__}"
            if shape is None
            else f"an array of the shape {tuple(shape)}"
        )
        raise ValueError(
            f"A picture ({named}) is a 2-D array of grey levels, rows by columns; got "
            f"{given}."
        )
    if not np.isfinite(img).all():
        raise ValueError(
            f"A picture ({named}) holds grey levels, which are finite numbers; "
            f"{int((~np.isfinite(img)).sum())} of its pixels are NaN or infinite."
        )
    if not _is_size(pixel_um):
        raise ValueError(
            "The size of a pixel (pixel_um) is a number of micrometres above 0; got "
            f"{pixel_um!r}."
        )
    if valid is None:
        return img, np.ones(img.shape, dtype=bool)
    mask = np.asarray(valid)
    if mask.shape != img.shape:
        raise ValueError(
            f"The mask of a picture (valid) has the shape of the picture, {img.shape}; got "
            f"{mask.shape}."
        )
    return img, mask.astype(bool, copy=False)


def _is_amount(value: Any) -> bool:
    """Whether a value is one finite number of 0 or more."""
    number = isinstance(value, (int, float, np.integer, np.floating))
    return number and not isinstance(value, bool) and bool(0 <= value < np.inf)


def _checked_drawing(drawing: Any, named: str) -> np.ndarray:
    """A drawing as its measures read it: a 2-D array of truth values.

    ``ValueError`` is raised, with the name of the argument, for what is no 2-D array
    and for an array that holds anything but truth values, or 0 and 1: a grey picture
    is no drawing, and its lines are those of :func:`trace` or :func:`centre_lines`."""
    try:
        given = np.asarray(drawing)
    except (TypeError, ValueError):
        given = np.zeros(0)
    if given.ndim != 2 or not given.size:
        shape = getattr(drawing, "shape", None)
        what = (
            f"a value of the type {type(drawing).__name__}"
            if shape is None
            else f"an array of the shape {tuple(shape)}"
        )
        raise ValueError(
            f"A drawing ({named}) is a 2-D array of truth values, rows by columns, true "
            f"on its lines; got {what}."
        )
    if given.dtype.kind not in "biuf":
        raise ValueError(
            f"A drawing ({named}) holds truth values, or 0 and 1; got an array of the "
            f"type {given.dtype}."
        )
    if given.dtype == bool:
        return given
    other = ~np.isin(given, (0, 1))
    if other.any():
        raise ValueError(
            f"A drawing ({named}) holds truth values, or 0 and 1; {int(other.sum())} of "
            f"its pixels hold another value (an array of the type {given.dtype}). The "
            "lines of a grey picture are drawn first (trace, centre_lines)."
        )
    return given.astype(bool)


def _checked_scale(um: float, shape: tuple[int, ...], named: str) -> None:
    """Refuse a size of a pixel at which the crests of a picture cannot be found.

    The crests are found with two Gaussians, of ``CREST_SIGMA_UM`` and of twice that,
    each of which reaches ``_FILTER_SIGMAS`` of its SDs to either side, rounded to
    whole pixels. ``ValueError`` is raised, with the name of the argument, where the
    narrower one does not reach the neighbours of a pixel, which leaves no second
    derivative to speak of, and where the wider one is longer than the shorter side of
    the picture: with ever smaller pixels it would take memory without bound."""
    narrow_um = _FILTER_SIGMAS * CREST_SIGMA_UM
    wide_um = _FILTER_SIGMAS * 2.0 * CREST_SIGMA_UM
    most = 2.0 * narrow_um
    if not 0 < um <= most:
        raise ValueError(
            f"The size of a pixel ({named}) is above 0 and at most {most:g} um: the "
            f"Gaussian of {CREST_SIGMA_UM:g} um that finds the crests of a picture has to "
            f"reach the neighbours of a pixel; got {um!r}."
        )
    side = min(shape)
    length = 2 * int(wide_um / um + 0.5) + 1
    if length > side:
        least = wide_um / ((side - 1) // 2 + 0.5)
        serves = (
            f"A picture of that side is read with pixels of more than {least:.4g} um."
            if least < most
            else "No size of a pixel serves a picture that small."
        )
        raise ValueError(
            f"The crests of a picture are found with a Gaussian of {2.0 * CREST_SIGMA_UM:g} "
            f"um, which at {um!r} um a pixel ({named}) is {length} pixels long: longer than "
            f"the shorter side of the picture, {side} pixels. {serves}"
        )


@_whatever_numpy_reports
def white(img: np.ndarray, valid: np.ndarray | None = None) -> float:
    """The white W of a picture: the 99th percentile of its grey, or of the grey of the
    pixels of ``valid``."""
    return float(np.percentile(img if valid is None else img[valid], 99.0))


# ----------------------------------------------------------------------------
# closed cells
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def closed_cells(
    bright: np.ndarray,
    um: float,
    least_um2: float = CELL_LEAST_UM2,
    most_um2: float = CELL_MOST_UM2,
    detail: bool = False,
) -> dict[str, Any]:
    """The closed cells of the ground of a picture, the ground being what is not
    ``bright``: 4-connected pieces of it that do not touch the frame and whose area lies
    between the two limits.

    Gives the ``share`` of the ground that lies in them, their number ``per_mm2`` of the
    picture, the median diameter of the circle of their area (``median_diameter_um``),
    their ``median_area_um2`` and the share of the picture that is ground
    (``ground_share``). With ``detail`` also their ``areas_um2``, the median of their
    elongation (long axis over short axis, by second moments, of the first 4,000) and
    the share of them that are more than twice as long as wide.
    """
    ground = ~np.asarray(bright, dtype=bool)
    total = int(ground.sum())
    area_mm2 = ground.size * um * um * 1e-6
    out: dict[str, Any] = {
        "share": 0.0,
        "per_mm2": 0.0,
        "median_diameter_um": float("nan"),
        "ground_share": float(total / ground.size),
    }
    if total == 0:
        return out
    labels, count = ndimage.label(ground, structure=FOUR)
    if count == 0:
        return out
    size = np.bincount(labels.ravel(), minlength=count + 1).astype(float)
    frame = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    closed = (size * um * um >= least_um2) & (size * um * um <= most_um2)
    closed[frame] = False
    closed[0] = False
    areas = size[closed] * um * um
    out["share"] = float(size[closed].sum() / total)
    out["per_mm2"] = float(closed.sum() / area_mm2)
    if areas.size:
        out["median_diameter_um"] = float(np.median(2.0 * np.sqrt(areas / np.pi)))
        out["median_area_um2"] = float(np.median(areas))
    if detail and areas.size:
        longs = []
        objects = ndimage.find_objects(labels)
        for k in np.nonzero(closed)[0][:4000]:
            rows, cols = np.nonzero(labels[objects[k - 1]] == k)
            if len(rows) < 3:
                continue
            y, x = rows - rows.mean(), cols - cols.mean()
            sxx, syy, sxy = (x * x).mean() + 1 / 12, (y * y).mean() + 1 / 12, (x * y).mean()
            common = np.hypot((sxx - syy) / 2, sxy)
            longs.append(
                np.sqrt(((sxx + syy) / 2 + common) / max((sxx + syy) / 2 - common, 1e-9))
            )
        out["areas_um2"] = areas
        if longs:
            out["median_elongation"] = float(np.median(longs))
            out["share_elongation_over_2"] = float(np.mean(np.array(longs) > 2.0))
    return out


@_whatever_numpy_reports
def closed_share_curves(
    img: np.ndarray, um: float, w: float | None = None, region: np.ndarray | None = None
) -> dict[str, Any]:
    """The closed share of a picture against the cut, and what a fixed cut makes of it.

    Over the cuts ``CURVE_CUTS`` (``cuts``), as lists: the closed share (``closed``),
    the same after a closing of the bright phase by one pixel and by two
    (``closed_close1``, ``closed_close2``) and for the picture smoothed with one pixel
    (``closed_smooth1``), the share of bright pixels of the region (``bright_share``),
    the closed cells per mm2 and their median diameter. Then the picture as a viewer
    enlarges it, twice and bicubic, cut at 0.4 of the white of the enlarged picture
    (``enlarged_closed`` and three numbers more); the closed share at the cuts that make
    the shares ``BRIGHT_SHARES`` of the region bright (``closed_at_fraction``, with and
    without a closing); and of the curve its greatest value, its mean over the cuts
    from 0.25 to 0.6 and the largest cut at which half of the ground is still closed
    (``cut_of_half_closed``).
    """
    img = np.asarray(img, dtype=float)
    w = white(img) if w is None else w
    out: dict[str, Any] = {"W": w, "cuts": list(CURVE_CUTS)}
    smooth = ndimage.gaussian_filter(img, 1.0)
    plain, close1, close2, smoothed = [], [], [], []
    bright_share, cells_per_mm2, diameter = [], [], []
    disc2 = ndimage.iterate_structure(FOUR, 2)
    for c in CURVE_CUTS:
        bright = img >= c * w
        m = closed_cells(bright, um)
        plain.append(m["share"])
        cells_per_mm2.append(m["per_mm2"])
        diameter.append(m["median_diameter_um"])
        bright_share.append(float(bright.mean() if region is None else bright[region].mean()))
        close1.append(
            closed_cells(ndimage.binary_closing(bright, structure=EIGHT), um)["share"]
        )
        close2.append(
            closed_cells(ndimage.binary_closing(bright, structure=disc2), um)["share"]
        )
        smoothed.append(closed_cells(smooth >= c * w, um)["share"])
    out.update(
        {
            "closed": plain,
            "closed_close1": close1,
            "closed_close2": close2,
            "closed_smooth1": smoothed,
            "bright_share": bright_share,
            "cells_per_mm2": cells_per_mm2,
            "cell_diameter_um": diameter,
        }
    )
    big = np.clip(upsample_bicubic(img, 2), 0.0, 255.0)
    bright = big >= 0.4 * white(big)
    enlarged = closed_cells(bright, um / 2.0)
    out["enlarged_closed"] = enlarged["share"]
    out["enlarged_cells_per_mm2"] = enlarged["per_mm2"]
    out["enlarged_cell_diameter_um"] = enlarged["median_diameter_um"]
    out["enlarged_closed_close1"] = closed_cells(
        ndimage.binary_closing(bright, structure=EIGHT), um / 2.0
    )["share"]
    pool = img if region is None else img[region]
    at_fraction, at_fraction_close1 = [], []
    for f in BRIGHT_SHARES:
        bright = img > float(np.quantile(pool, 1.0 - f))
        at_fraction.append(closed_cells(bright, um)["share"])
        at_fraction_close1.append(
            closed_cells(ndimage.binary_closing(bright, structure=EIGHT), um)["share"]
        )
    out.update(
        {
            "fractions": list(BRIGHT_SHARES),
            "closed_at_fraction": at_fraction,
            "closed_at_fraction_close1": at_fraction_close1,
        }
    )
    out["closed_max"] = float(np.max(plain))
    out["closed_mean_over_cuts"] = float(
        np.mean([p for c, p in zip(CURVE_CUTS, plain) if 0.25 <= c <= 0.6])
    )
    out["cut_of_half_closed"] = crossing_down(np.array(CURVE_CUTS), np.array(plain), 0.5)
    return out


@_whatever_numpy_reports
def crossing_down(x: np.ndarray, y: np.ndarray, level: float) -> float:
    """The largest x at which y, given on rising x, is still at or above ``level``, by a
    straight line to the next x; the last x where y is still there at the end, and NaN
    where y never reaches the level."""
    above = np.nonzero(y >= level)[0]
    if above.size == 0:
        return float("nan")
    i = int(above[-1])
    if i == len(x) - 1:
        return float(x[i])
    f = (y[i] - level) / max(y[i] - y[i + 1], 1e-12)
    return float(x[i] + f * (x[i + 1] - x[i]))


# ----------------------------------------------------------------------------
# crests and strands
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def neighbour_table(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The pixels of a set of lines one pixel wide and, for each, the pixels it is
    joined to: its rows, its columns and a table (pixels, 8) of the numbers of the
    joined pixels, -1 for none.

    Two pixels are joined if they are neighbours along a row or a column (the first
    four columns of the table, steps of length 1), or diagonal neighbours that no pixel
    joins round the corner (the last four, steps of length sqrt 2).
    """
    s = np.pad(np.asarray(mask, dtype=bool), 1)
    rows, cols = np.nonzero(s)
    n = len(rows)
    index = np.full(s.shape, -1, dtype=np.int64)
    index[rows, cols] = np.arange(n)
    table = np.full((n, 8), -1, dtype=np.int64)
    for k, (dr, dc) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        table[:, k] = index[rows + dr, cols + dc]
    for k, (dr, dc) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        round_the_corner = s[rows + dr, cols] | s[rows, cols + dc]
        table[:, 4 + k] = np.where(round_the_corner, -1, index[rows + dr, cols + dc])
    return rows - 1, cols - 1, table


@_whatever_numpy_reports
def stretches_of(table: np.ndarray, degree: np.ndarray) -> np.ndarray:
    """The number, from 1, of the stretch of every pixel of a set of lines: the pixels
    between forks that hang together by the joins of the neighbour table; 0 for the
    pixels of a fork, which have three joins or more."""
    n = len(table)
    plain = degree <= 2
    src = np.repeat(np.arange(n), 8)
    dst = table.ravel()
    ok = dst >= 0
    ok[ok] &= plain[src[ok]] & plain[dst[ok]]
    graph = coo_matrix(
        (np.ones(int(ok.sum()), dtype=np.int8), (src[ok], dst[ok])), shape=(n, n)
    )
    _, labels = connected_components(graph, directed=False)
    labels = labels + 1
    labels[~plain] = 0
    return labels


def _hessian(img: np.ndarray, sigma: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Second derivatives of a picture under a Gaussian of ``sigma`` pixels: along rows
    twice, along rows and columns, along columns twice."""
    return (
        ndimage.gaussian_filter(img, sigma, order=(2, 0), truncate=_FILTER_SIGMAS),
        ndimage.gaussian_filter(img, sigma, order=(1, 1), truncate=_FILTER_SIGMAS),
        ndimage.gaussian_filter(img, sigma, order=(0, 2), truncate=_FILTER_SIGMAS),
    )


def _across(
    hrr: np.ndarray, hrc: np.ndarray, hcc: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The eigenvalues of a field of second derivatives, the low one and the high one,
    and the unit vector (row, column) of the low one: the direction across a bright
    line."""
    half = 0.5 * (hcc + hrr)
    root = np.sqrt((0.5 * (hcc - hrr)) ** 2 + hrc**2)
    theta = 0.5 * np.arctan2(2.0 * hrc, hcc - hrr)
    return half - root, half + root, np.cos(theta), -np.sin(theta)


@_whatever_numpy_reports
def crests(
    img: np.ndarray,
    um: float,
    region: np.ndarray | None = None,
    w: float | None = None,
    welded: bool = True,
) -> dict[str, np.ndarray]:
    """The crests of a picture inside ``region``: the ``crest`` pixels, the
    ``brightness`` of the picture on them (the picture smoothed with half a pixel), the
    ``angle`` of the line through each pixel (radians, 0 along a row, from +column
    towards +row), the unit vector across it (``across_r``, ``across_c``) and the
    ``curvature`` across it.

    A crest pixel is a maximum of the picture smoothed with ``CREST_SIGMA_UM`` across
    the line, with a curvature across of at least ``CREST_CURVATURE`` W per pixel^2,
    which is far below that of any line that a cut of 0.2 W keeps. The direction across
    is that of the lowest curvature of the picture smoothed with twice that scale where
    it shows a line there (a curvature across of at least twice that along), else that
    of the picture smoothed with ``CREST_SIGMA_UM``: a bright bead on a line then gives
    no crest across the line. Ends that are no ends are joined (:func:`weld`) unless
    ``welded`` is false.

    ``ValueError`` is raised for pixels of more than 80 um, which the Gaussian that
    finds the crests does not span, and for pixels so small that the wider of the two
    Gaussians is longer than the shorter side of the picture.
    """
    img = np.asarray(img, dtype=float)
    _checked_scale(um, img.shape, "um")
    w = white(img) if w is None else w
    sigma = CREST_SIGMA_UM / um
    hrr, hrc, hcc = _hessian(img, sigma)
    _, _, ar1, ac1 = _across(hrr, hrc, hcc)
    low2, high2, ar2, ac2 = _across(*_hessian(img, 2.0 * sigma))
    sure = (low2 < 0.0) & (np.abs(high2) < 0.5 * np.abs(low2))
    ar, ac = np.where(sure, ar2, ar1), np.where(sure, ac2, ac1)
    bend = hrr * ar * ar + 2.0 * hrc * ar * ac + hcc * ac * ac
    smooth = ndimage.gaussian_filter(img, sigma, truncate=_FILTER_SIGMAS)
    rr, cc = np.indices(img.shape, dtype=float)
    ahead = ndimage.map_coordinates(smooth, [rr + ar, cc + ac], order=1, mode="nearest")
    behind = ndimage.map_coordinates(smooth, [rr - ar, cc - ac], order=1, mode="nearest")
    crest = (bend < -CREST_CURVATURE * w) & (smooth >= ahead) & (smooth >= behind)
    if region is not None:
        crest &= region
    crest = skeletonize(crest)
    bright = ndimage.gaussian_filter(img, 0.5)
    if welded:
        crest = weld(crest, bright)
        if region is not None:
            crest &= region
    return {
        "crest": crest,
        "brightness": bright,
        "angle": np.arctan2(ac, -ar),
        "across_r": ar,
        "across_c": ac,
        "curvature": -bend,
    }


@_whatever_numpy_reports
def weld(mask: np.ndarray, bright: np.ndarray) -> np.ndarray:
    """A set of crests with the joins where a line only seems to end.

    A free end is joined by a straight line to the nearest other crest pixel within
    ``WELD_REACH_PX`` that does not lie behind it, if the picture does not dip on the
    way (its brightness along the join stays at or above ``WELD_KEEP`` times the dimmer
    of the two pixels) and the end is at least ``WELD_LEAST_RATIO`` times as bright as
    the pixel it is joined to: a crest of the floor that ends beside a line is no
    branch of it. Crests stop two or three pixels short of a junction and of a crossing
    at a sharp angle, where two lines merge into one blob; without the joins every such
    place would count as two ends.
    """
    rows, cols, table = neighbour_table(mask)
    n = len(rows)
    if n == 0:
        return mask
    degree = (table >= 0).sum(axis=1)
    ends = np.nonzero(degree <= 1)[0]
    if len(ends) == 0:
        return mask
    pos = np.stack([rows, cols], axis=1).astype(float)
    # the direction in which a line leaves its end, from the pixel up to three steps
    # back; none for a lone pixel, which may be joined any way
    has = degree[ends] == 1
    back = np.where(has, table[ends].max(axis=1), ends)
    prev, cur = ends.copy(), back.copy()
    for _ in range(2):
        t = table[cur]
        onward = (t >= 0) & (t != prev[:, None]) & (t != cur[:, None])
        single = (onward.sum(axis=1) == 1) & has
        nxt = np.where(onward, t, -1).max(axis=1)
        prev = np.where(single, cur, prev)
        cur = np.where(single, nxt, cur)
    d = pos[ends] - pos[cur]
    norm = np.hypot(d[:, 0], d[:, 1])
    d = d / np.maximum(norm, 1e-9)[:, None]
    pairs = cKDTree(pos[ends]).sparse_distance_matrix(
        cKDTree(pos), WELD_REACH_PX + 1e-6, output_type="coo_matrix"
    )
    i, j, dist = pairs.row, pairs.col, pairs.data
    ok = dist >= 1.5
    i, j, dist = i[ok], j[ok], dist[ok]
    delta = pos[j] - pos[ends[i]]
    forward = (delta * d[i]).sum(axis=1) / dist
    ok = (forward >= -0.2) | (norm[i] == 0)
    i, j, dist, delta = i[ok], j[ok], dist[ok], delta[ok]
    if len(i) == 0:
        return mask
    b_end, b_other = bright[rows[ends[i]], cols[ends[i]]], bright[rows[j], cols[j]]
    lowest = np.full(len(i), np.inf)
    for t in (0.25, 0.5, 0.75):
        along = ndimage.map_coordinates(
            bright,
            [rows[ends[i]] + t * delta[:, 0], cols[ends[i]] + t * delta[:, 1]],
            order=1,
            mode="nearest",
        )
        lowest = np.minimum(lowest, along)
    ok = (lowest >= WELD_KEEP * np.minimum(b_end, b_other)) & (
        b_end >= WELD_LEAST_RATIO * b_other
    )
    i, j, dist, delta = i[ok], j[ok], dist[ok], delta[ok]
    if len(i) == 0:
        return mask
    order = np.lexsort((dist, i))
    nearest = order[np.r_[True, i[order][1:] != i[order][:-1]]]
    out = mask.copy()
    for t in np.linspace(0.0, 1.0, 9):
        r = np.rint(rows[ends[i[nearest]]] + t * delta[nearest, 0]).astype(int)
        q = np.rint(cols[ends[i[nearest]]] + t * delta[nearest, 1]).astype(int)
        out[r, q] = True
    return skeletonize(out)


@_whatever_numpy_reports
def strands(mask: np.ndarray, brightness: np.ndarray | None = None) -> list[np.ndarray]:
    """The pixels of a set of lines one pixel wide as strands: ordered (n, 2) arrays of
    (row, column).

    A strand starts at the brightest pixel that is in no strand yet and is followed
    both ways. Along a plain stretch it follows the crest wherever that goes. Near a
    fork it looks three steps ahead along every way open to it and takes the way that
    turns it least, the turn being the angle between its course over the last four
    pixels and the straight line to the pixel three steps on; if that is more than
    ``TURN_LIMIT_DEG``, the strand ends there. A pixel within two steps of a fork may
    be passed by every strand that arrives, so a line that crosses or joins another is
    not cut by it; every other pixel is in one strand.
    """
    rows, cols, table = neighbour_table(mask)
    n = len(rows)
    if n == 0:
        return []
    joined = [row[row >= 0].tolist() for row in table]
    degree = np.array([len(j) for j in joined])
    fork = degree >= 3
    zone = fork.copy()
    for _ in range(2):
        grown = zone.copy()
        for q in np.nonzero(zone)[0].tolist():
            grown[joined[q]] = True
        zone = grown
    # plain pixels that a strand holds, and every pixel that a strand has passed
    visited = np.zeros(n, dtype=bool)
    used = np.zeros(n, dtype=bool)
    limit = np.cos(np.radians(TURN_LIMIT_DEG))
    pos = np.stack([rows, cols], axis=1).astype(float)
    order = (
        np.arange(n)
        if brightness is None
        else np.argsort(-brightness[rows, cols], kind="stable")
    )

    def open_ways(cur: int, own: set[int], seen: tuple[int, ...]) -> list[int]:
        return [
            q
            for q in joined[cur]
            if q not in own and q not in seen and (zone[q] or not visited[q])
        ]

    def best_way(here: int, own: set[int], ref: np.ndarray) -> tuple[int, float]:
        """The first step of the way, up to three steps long, that turns the strand
        least, and the cosine of that turn; ways that go on for three steps come before
        ways that end earlier."""
        best_first, best_cos, best_depth = -1, -2.0, 0
        ref_norm = max(float(np.hypot(*ref)), 1e-9)
        stack = [(q, q, 1, (here, q)) for q in open_ways(here, own, (here,))]
        while stack:
            cur, first, depth, seen = stack.pop()
            nexts = open_ways(cur, own, seen) if depth < 3 else []
            if nexts:
                stack.extend((q, first, depth + 1, seen + (q,)) for q in nexts)
                continue
            v = pos[cur] - pos[here]
            cosine = float(v @ ref) / (max(float(np.hypot(*v)), 1e-9) * ref_norm)
            if depth > best_depth or (depth == best_depth and cosine > best_cos):
                best_first, best_cos, best_depth = first, cosine, depth
        return best_first, best_cos

    def follow(start: int, heading: np.ndarray | None, own: set[int]) -> list[int]:
        path = [start]
        here = start
        while True:
            options = open_ways(here, own, ())
            if not options:
                break
            ref = pos[here] - pos[path[max(0, len(path) - 5)]] if len(path) >= 2 else heading
            if ref is None or (len(options) == 1 and not zone[here] and not zone[options[0]]):
                pick = options[0]
            else:
                pick, cosine = best_way(here, own, ref)
                if pick < 0 or cosine < limit:
                    break
            if not zone[pick]:
                visited[pick] = True
            used[pick] = True
            own.add(pick)
            path.append(pick)
            here = pick
        return path

    out = []
    # first the plain pixels, then what is left near forks: short pieces between two forks
    for near_forks in (False, True):
        for start in order.tolist():
            if used[start] or fork[start] or (zone[start] and not near_forks):
                continue
            visited[start] = True
            used[start] = True
            own = {start}
            forward = follow(start, None, own)
            if len(forward) >= 2:
                heading = pos[forward[0]] - pos[forward[min(4, len(forward) - 1)]]
                backward = follow(start, heading, own)
                path = backward[:0:-1] + forward
            else:
                path = forward
            idx = np.asarray(path, dtype=np.int64)
            out.append(np.stack([rows[idx], cols[idx]], axis=1))
    return out


@_whatever_numpy_reports
def strand_image(strand_list: Sequence[np.ndarray], shape: tuple[int, int]) -> np.ndarray:
    """The number, from 1, of the strand of every pixel, 0 where there is none; a pixel
    that strands share has the number of the first of them."""
    out = np.zeros(shape, dtype=np.int64)
    for k in range(len(strand_list) - 1, -1, -1):
        path = strand_list[k]
        out[path[:, 0], path[:, 1]] = k + 1
    return out


@_whatever_numpy_reports
def runs_and_gaps(
    strand_list: Sequence[np.ndarray], brightness: np.ndarray, level: float, um: float
) -> dict[str, np.ndarray]:
    """The ``runs`` of the strands at or above ``level`` and the ``gaps`` below it
    between two runs of one strand, as lengths in um (a stretch of n pixels is as long
    as its steps and one pixel), and for every gap its mean brightness over that of the
    two runs beside it (``gap_depths``)."""
    run_lengths, gap_lengths, gap_depths = [], [], []
    for path in strand_list:
        b = brightness[path[:, 0], path[:, 1]]
        on = b >= level
        if not on.any():
            continue
        step = np.hypot(*np.diff(path, axis=0).T) if len(path) > 1 else np.zeros(0)
        edges = np.flatnonzero(np.diff(np.r_[False, on, False].astype(np.int8)))
        # run k holds the pixels starts[k] to ends[k] - 1
        starts, ends = edges[::2], edges[1::2]
        for s, e in zip(starts, ends):
            run_lengths.append((step[s : e - 1].sum() + 1.0) * um)
        for k in range(len(starts) - 1):
            s, e = ends[k], starts[k + 1]
            gap_lengths.append((step[s : e - 1].sum() + 1.0) * um)
            beside = np.r_[b[starts[k] : ends[k]], b[starts[k + 1] : ends[k + 1]]]
            gap_depths.append(float(b[s:e].mean() / max(beside.mean(), 1e-9)))
    return {
        "runs": np.asarray(run_lengths),
        "gaps": np.asarray(gap_lengths),
        "gap_depths": np.asarray(gap_depths),
    }


@_whatever_numpy_reports
def summarise_runs(
    found: dict[str, np.ndarray], area_mm2: float, um: float
) -> dict[str, float]:
    """The runs and gaps of a picture (:func:`runs_and_gaps`) in a few numbers: runs
    per mm2, their mean, their median and the run that holds a random point of the
    visible line (``run_weighted_um``), the shares of the visible length in runs under
    30 and 60 um and over 150 um, gaps per run, the mean and the median of the gaps,
    the shares of the gaps that are one pixel long and under 30 um, and the median
    depth of a gap. A number of something that the picture does not have is left out."""
    runs, gaps = found["runs"], found["gaps"]
    out = {"runs_per_mm2": float(len(runs) / area_mm2) if area_mm2 > 0 else float("nan")}
    if len(runs):
        total = runs.sum()
        out.update(
            {
                "run_mean_um": float(runs.mean()),
                "run_median_um": float(np.median(runs)),
                "run_weighted_um": float((runs * runs).sum() / total),
                "run_share_under_30um": float(runs[runs < 30.0].sum() / total),
                "run_share_under_60um": float(runs[runs < 60.0].sum() / total),
                "run_share_over_150um": float(runs[runs > 150.0].sum() / total),
            }
        )
    out["gaps_per_run"] = float(len(gaps) / max(len(runs), 1))
    if len(gaps):
        out.update(
            {
                "gap_mean_um": float(gaps.mean()),
                "gap_median_um": float(np.median(gaps)),
                "gap_share_one_pixel": float(np.mean(gaps < 1.5 * um)),
                "gap_share_under_30um": float(np.mean(gaps < 30.0)),
                "gap_depth_median": float(np.median(found["gap_depths"])),
            }
        )
    return out


@_whatever_numpy_reports
def beading(
    strand_list: Sequence[np.ndarray], brightness: np.ndarray, w: float
) -> dict[str, float]:
    """How the brightness varies along the lines, and over what length.

    Of the strands of at least ``BEAD_LEAST_PX`` pixels whose mean brightness is at
    least ``BEAD_LEAST_MEAN`` of ``w``, the brightness less its running mean over
    ``BEAD_WINDOW_PX`` pixels, without half a window at either end of a strand: its SD
    over the mean brightness (``bead_cv``) and its autocorrelation at 1 to
    ``BEAD_LAGS`` pixels (``bead_r1`` and so on), pooled over the strands, with the
    number of strands and of pixels that were read (``bead_strands``,
    ``bead_pixels``). White speckle gives an autocorrelation near zero from two pixels
    on; beads as long as the beam or longer do not. ``bead_length_px`` is the lag at
    which the autocorrelation falls below 0.2.
    """
    lags = BEAD_LAGS
    kernel = np.ones(BEAD_WINDOW_PX) / BEAD_WINDOW_PX
    half = BEAD_WINDOW_PX // 2
    cov = np.zeros(lags + 1)
    count = np.zeros(lags + 1)
    total_mean, used, pixels = 0.0, 0, 0
    for path in strand_list:
        if len(path) < BEAD_LEAST_PX:
            continue
        b = brightness[path[:, 0], path[:, 1]]
        if b.mean() < BEAD_LEAST_MEAN * w:
            continue
        rest = (b - np.convolve(b, kernel, mode="same"))[half:-half]
        for lag in range(lags + 1):
            cov[lag] += float((rest[: len(rest) - lag] * rest[lag:]).sum())
            count[lag] += len(rest) - lag
        total_mean += float(b[half:-half].sum())
        pixels += len(rest)
        used += 1
    out: dict[str, float] = {"bead_strands": used, "bead_pixels": int(pixels)}
    if used == 0 or cov[0] <= 0:
        return out
    var = cov[0] / count[0]
    r = (cov / np.maximum(count, 1)) / var
    out["bead_cv"] = float(np.sqrt(var) / (total_mean / pixels))
    for lag in range(1, lags + 1):
        out[f"bead_r{lag}"] = float(r[lag])
    below = np.nonzero(r < 0.2)[0]
    if below.size:
        k = int(below[0])
        out["bead_length_px"] = float(k - 1 + (r[k - 1] - 0.2) / max(r[k - 1] - r[k], 1e-12))
    return out


# ----------------------------------------------------------------------------
# the line set at a cut
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def prune_twigs(mask: np.ndarray) -> np.ndarray:
    """A set of lines one pixel wide without its twigs: a free end that lies one or two
    steps from a junction is taken off, with the pixel between. Such twigs are what a
    bright bead leaves beside a line."""
    rows, cols, table = neighbour_table(mask)
    if len(rows) == 0:
        return mask
    degree = (table >= 0).sum(axis=1)
    ends = np.nonzero(degree == 1)[0]
    if len(ends) == 0:
        return mask
    n1 = table[ends].max(axis=1)
    drop = np.zeros(len(rows), dtype=bool)
    drop[ends[degree[n1] >= 3]] = True
    via = np.nonzero(degree[n1] == 2)[0]
    t = table[n1[via]]
    n2 = np.where((t >= 0) & (t != ends[via][:, None]), t, -1).max(axis=1)
    two = degree[n2] >= 3
    drop[ends[via][two]] = True
    drop[n1[via][two]] = True
    out = mask.copy()
    out[rows[drop], cols[drop]] = False
    return out


@_whatever_numpy_reports
def line_set(
    crest: dict[str, np.ndarray],
    level: float,
    region: np.ndarray | None,
    um: float,
    margin_px: int = 2,
    units: np.ndarray | None = None,
) -> dict[str, Any]:
    """The measures of the line set at a grey ``level`` (:func:`set_measures`): the
    crest pixels of :func:`crests` that are at least that bright, twigs taken off,
    inside ``region``."""
    lines = crest["crest"] & (crest["brightness"] >= level)
    if region is not None:
        lines &= region
    return set_measures(prune_twigs(lines), region, um, margin_px, units)


@_whatever_numpy_reports
def set_measures(
    lines: np.ndarray,
    region: np.ndarray | None,
    um: float,
    margin_px: int = 2,
    units: np.ndarray | None = None,
) -> dict[str, Any]:
    """The measures of any set of lines one pixel wide, a line set or the skeleton of a
    tracing, inside ``region`` shrunk by ``margin_px``, so that what the edge of the
    region cuts is not counted as an end.

    The area that is measured (``area_mm2``) and the ``pixels`` of the set; its length
    per area, its free ends per mm of line and per mm2, the pixels of its junctions per
    mm; of its pieces their number per mm2, the share of the largest, the shares of the
    length in pieces under 60 um and over 300 um and the piece that holds a random
    point of the line; and how the stretches between forks hang in the net, as shares
    of the length: in links (a fork at both ends), spurs (at one) and islands (at
    none), in links under 60 um, and the median length of a link. ``_set`` holds the
    arrays that :func:`ahead_of_ends`, :func:`alignment` and :func:`spacing` read;
    ``units`` gives every pixel the number of its strand (:func:`strand_image`) where
    the alignment is to be that of strands.
    """
    inner = np.ones(lines.shape, dtype=bool) if region is None else region
    if margin_px > 0:
        inner = ndimage.binary_erosion(
            inner, structure=EIGHT, iterations=margin_px, border_value=0
        )
    rows, cols, table = neighbour_table(lines)
    n = len(rows)
    area_mm2 = float(inner.sum() * um * um * 1e-6)
    out: dict[str, Any] = {"area_mm2": area_mm2, "pixels": int(n)}
    if n == 0 or area_mm2 <= 0:
        out.update(
            {"length_mm_per_mm2": 0.0, "ends_per_mm": float("nan"), "ends_per_mm2": 0.0}
        )
        return out
    inside = inner[rows, cols]
    degree = (table >= 0).sum(axis=1)
    labels, count = ndimage.label(lines, structure=EIGHT)
    piece = labels[rows, cols]
    # every pixel has half of each of its joins, and every piece one pixel more
    straight = (table[:, :4] >= 0).sum(axis=1) * 0.5
    diagonal = (table[:, 4:] >= 0).sum(axis=1) * 0.5 * np.sqrt(2.0)
    per_pixel = straight + diagonal
    piece_length = np.bincount(piece, weights=per_pixel, minlength=count + 1)[1:] + 1.0
    piece_inside = (
        np.bincount(piece, weights=inside.astype(float), minlength=count + 1)[1:] > 0
    )
    length_px = float(per_pixel[inside].sum() + piece_inside.sum())
    ends = int(((degree == 1) & inside).sum() + 2 * ((degree == 0) & inside).sum())
    length_mm = length_px * um * 1e-3
    out["length_mm_per_mm2"] = float(length_mm / area_mm2)
    out["ends_per_mm"] = float(ends / length_mm) if length_mm > 0 else float("nan")
    out["ends_per_mm2"] = float(ends / area_mm2)
    out["junction_pixels_per_mm"] = (
        float(((degree >= 3) & inside).sum() / length_mm) if length_mm > 0 else float("nan")
    )
    lengths_um = piece_length[piece_inside] * um
    total = lengths_um.sum()
    if total > 0:
        out["pieces_per_mm2"] = float(len(lengths_um) / area_mm2)
        out["largest_piece_share"] = float(lengths_um.max() / total)
        out["piece_share_under_60um"] = float(lengths_um[lengths_um < 60.0].sum() / total)
        out["piece_share_over_300um"] = float(lengths_um[lengths_um > 300.0].sum() / total)
        out["piece_weighted_um"] = float((lengths_um**2).sum() / total)
    stretch = stretches_of(table, degree)
    if (degree >= 3).any():
        fork_mask = np.zeros_like(lines)
        fork_mask[rows[degree >= 3], cols[degree >= 3]] = True
        cluster_labels, _ = ndimage.label(fork_mask, structure=EIGHT)
        cluster = cluster_labels[rows, cols]
        src = np.repeat(np.arange(n), 8)
        dst = table.ravel()
        pair = (dst >= 0) & (stretch[src] > 0)
        pair[pair] &= cluster[dst[pair]] > 0
        touching = np.unique(
            np.stack([stretch[src[pair]], cluster[dst[pair]]], axis=1), axis=0
        )
        attached = np.bincount(touching[:, 0], minlength=int(stretch.max()) + 1)
    else:
        attached = np.zeros(int(stretch.max()) + 1, dtype=np.int64)
    in_stretch = inside & (stretch > 0)
    weight = np.bincount(
        stretch[in_stretch], weights=per_pixel[in_stretch] + 1e-9, minlength=len(attached)
    )
    weight[0] = 0.0
    # a stretch that the edge of the region cuts is left out
    weight[np.bincount(stretch[~inside], minlength=len(attached)) > 0] = 0.0
    if weight.sum() > 0:
        px = np.bincount(stretch[stretch > 0], minlength=len(attached)).astype(float)
        link = attached >= 2
        out["share_in_links"] = float(weight[link].sum() / weight.sum())
        out["share_in_spurs"] = float(weight[attached == 1].sum() / weight.sum())
        out["share_in_islands"] = float(weight[attached == 0].sum() / weight.sum())
        out["share_in_short_links"] = float(
            weight[link & (px * um < 60.0)].sum() / weight.sum()
        )
        if link.any() and weight[link].sum() > 0:
            out["link_median_um"] = float(np.median(px[link & (weight > 0)]) * um)
    out["_set"] = {
        "rows": rows,
        "cols": cols,
        "table": table,
        "degree": degree,
        "inside": inside,
        "mask": lines,
        "piece": piece,
        "stretch": stretch if units is None else units[rows, cols],
    }
    return out


@_whatever_numpy_reports
def ahead_of_ends(
    crest: dict[str, np.ndarray],
    lines: dict[str, Any],
    um: float,
    target: np.ndarray | None = None,
) -> dict[str, float]:
    """Whether a line goes on beyond its free end.

    For the free ends of a line set (:func:`line_set`): the share of them with line
    ahead, in the cone of ``AHEAD_CONE_DEG`` about the direction in which the line
    arrives, within each of the reaches ``AHEAD_REACH_UM``
    (``ahead_within_<reach>um``); the share of the searches to either side that find
    line (``side_within_<reach>um``: what lies there by chance); and of the gaps to
    what lies ahead within the widest reach their median and the share under 20 um.
    With ``target``, a line set of another slab of the same scan, the search is made
    among its pixels: does the line go on in the other slab?
    """
    s = lines.get("_set")
    if s is None:
        return {}
    rows, cols, table = s["rows"], s["cols"], s["table"]
    degree, inside, piece = s["degree"], s["inside"], s["piece"]
    pos = np.stack([rows, cols], axis=1).astype(float)
    ends = np.nonzero((degree == 1) & inside)[0]
    lone = np.nonzero((degree == 0) & inside)[0]
    # the direction in which a line arrives at its end: from the pixel up to three
    # steps back, or the angle of the line there, pointed at the end
    prev, cur = ends.copy(), table[ends].max(axis=1)
    for _ in range(2):
        t = table[cur]
        onward = (t >= 0) & (t != prev[:, None])
        single = onward.sum(axis=1) == 1
        nxt = np.where(onward, t, -1).max(axis=1)
        prev = np.where(single, cur, prev)
        cur = np.where(single, nxt, cur)
    d_end = pos[ends] - pos[cur]
    a_anchor = crest["angle"][rows[cur], cols[cur]]
    v_anchor = np.stack([np.sin(a_anchor), np.cos(a_anchor)], axis=1)
    v_anchor *= np.where((v_anchor * d_end).sum(axis=1) >= 0, 1.0, -1.0)[:, None]
    far = np.hypot(d_end[:, 0], d_end[:, 1]) >= 1.9
    d_end = np.where(far[:, None], v_anchor, d_end)
    a = crest["angle"][rows[lone], cols[lone]]
    v = np.stack([np.sin(a), np.cos(a)], axis=1)
    who = np.concatenate([ends, lone, lone])
    d = np.concatenate([d_end, v, -v], axis=0)
    out: dict[str, float] = {"ends_tested": int(len(who))}
    if len(who) == 0:
        return out
    d = d / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    reach = max(AHEAD_REACH_UM) / um
    if target is None:
        other, other_piece, least = pos, piece, 1.5
    else:
        other = np.stack(np.nonzero(target), axis=1).astype(float)
        other_piece, least = np.full(len(other), -1), 0.0
        if len(other) == 0:
            return out
    pairs = cKDTree(pos[who]).sparse_distance_matrix(
        cKDTree(other), reach + 1e-6, output_type="coo_matrix"
    )
    i, j, dist = pairs.row, pairs.col, pairs.data
    keep = dist >= least
    i, j, dist = i[keep], j[keep], np.maximum(dist[keep], 1e-9)
    delta = other[j] - pos[who[i]]
    cos_cone = np.cos(np.radians(AHEAD_CONE_DEG))
    forward = (delta * d[i]).sum(axis=1) / dist
    normal = np.stack([-d[:, 1], d[:, 0]], axis=1)
    lateral = (delta * normal[i]).sum(axis=1) / dist
    own = (other_piece[j] == piece[who[i]]) & (dist <= 5.0)
    ahead_d = np.full(len(who), np.inf)
    np.minimum.at(ahead_d, i[forward >= cos_cone], dist[forward >= cos_cone])
    side_a, side_b = np.full(len(who), np.inf), np.full(len(who), np.inf)
    pick = (lateral >= cos_cone) & ~own
    np.minimum.at(side_a, i[pick], dist[pick])
    pick = (lateral <= -cos_cone) & ~own
    np.minimum.at(side_b, i[pick], dist[pick])
    side_d = np.concatenate([side_a, side_b])
    for r in AHEAD_REACH_UM:
        out[f"ahead_within_{r:g}um"] = float(np.mean(ahead_d <= max(r / um, 1.5)))
        out[f"side_within_{r:g}um"] = float(np.mean(side_d <= max(r / um, 1.5)))
    finite = ahead_d[np.isfinite(ahead_d)]
    if finite.size:
        out["gap_ahead_median_um"] = float(np.median(finite - 1.0) * um)
        out["gap_ahead_share_under_20um"] = float(np.mean((finite - 1.0) * um < 20.0))
    return out


@_whatever_numpy_reports
def alignment(
    crest: dict[str, np.ndarray],
    lines: dict[str, Any],
    um: float,
    block_um: float = 300.0,
) -> dict[str, float]:
    """How parallel the lines of a line set are, in blocks of ``block_um``.

    ``alignment`` is the length of the mean of exp(2 i angle) over the pixels of the
    line set, summed over the ``blocks`` that hold at least ``ALIGNMENT_LEAST_PX`` of
    them. It is not zero for a bed without order, because a block holds few stretches
    of line. ``alignment_between`` leaves out the terms of a stretch with itself, so it
    measures how parallel different stretches of a block are and is zero without
    order: the square root of the mean of cos 2 (difference of angle) over the pairs of
    pixels of different stretches, and minus the root where that mean is below 0. A
    stretch is a strand where :func:`line_set` was given the strands, else the line
    between two junctions, and its direction is that of its long axis inside the
    block. Empty where no block holds enough of the line set.
    """
    s = lines.get("_set")
    if s is None or len(s["rows"]) == 0:
        return {}
    keep = s["inside"] & (s["stretch"] > 0)
    rows, cols, stretch = s["rows"][keep], s["cols"][keep], s["stretch"][keep]
    if len(rows) == 0:
        return {}
    theta_px = crest["angle"][rows, cols]
    block = max(4, int(round(block_um / um)))
    key = (rows // block).astype(np.int64) * 100000 + (cols // block)
    blocks, b_index = np.unique(key, return_inverse=True)
    groups, g_index = np.unique(
        b_index.astype(np.int64) * (int(stretch.max()) + 1) + stretch, return_inverse=True
    )
    ng = np.bincount(g_index).astype(float)
    # the direction of a stretch inside its block: its long axis, by second moments;
    # the mean direction of its pixels where it has fewer than three
    mr, mc = np.bincount(g_index, weights=rows) / ng, np.bincount(g_index, weights=cols) / ng
    dr, dc = rows - mr[g_index], cols - mc[g_index]
    srr = np.bincount(g_index, weights=dr * dr) / ng
    scc = np.bincount(g_index, weights=dc * dc) / ng
    src = np.bincount(g_index, weights=dr * dc) / ng
    axis = 0.5 * np.arctan2(2.0 * src, scc - srr)
    zp = np.exp(2j * theta_px)
    mean_px = 0.5 * np.angle(
        np.bincount(g_index, weights=zp.real) + 1j * np.bincount(g_index, weights=zp.imag)
    )
    theta_g = np.where(ng >= 3, axis, mean_px)
    zg = ng * np.exp(2j * theta_g)
    block_of_group = np.zeros(len(groups), dtype=np.int64)
    block_of_group[g_index] = b_index
    zb = np.bincount(
        block_of_group, weights=zg.real, minlength=len(blocks)
    ) + 1j * np.bincount(block_of_group, weights=zg.imag, minlength=len(blocks))
    nb = np.bincount(block_of_group, weights=ng, minlength=len(blocks))
    good = nb >= ALIGNMENT_LEAST_PX
    if not good.any():
        return {}
    plain = float(np.abs(zb[good]).sum() / nb[good].sum())
    self_pairs = np.bincount(block_of_group, weights=ng**2, minlength=len(blocks))
    numerator = float((np.abs(zb[good]) ** 2 - self_pairs[good]).sum())
    denominator = float((nb[good] ** 2 - self_pairs[good]).sum())
    between = numerator / denominator if denominator > 0 else float("nan")
    return {
        "alignment": plain,
        "alignment_between": (
            float(np.sign(between) * np.sqrt(abs(between)))
            if np.isfinite(between)
            else float("nan")
        ),
        "blocks": int(good.sum()),
    }


@_whatever_numpy_reports
def spacing(
    crest: dict[str, np.ndarray], lines: dict[str, Any], um: float
) -> dict[str, float]:
    """The distance from the pixels of a line set to the next line across, on both
    sides: the first pixel of the set that is met on the normal, at least 1.5 pixels
    away, measured along the normal. The share of the searches that meet none within
    ``SPACING_REACH_UM``, and of the others the median, the first quartile and the
    share under 30 um."""
    s = lines.get("_set")
    if s is None or len(s["rows"]) == 0:
        return {}
    rows, cols = s["rows"][s["inside"]], s["cols"][s["inside"]]
    if len(rows) == 0:
        return {}
    mask = np.pad(s["mask"], 1)
    nr, nc = crest["across_r"][rows, cols], crest["across_c"][rows, cols]
    h, w = s["mask"].shape
    # no line lies further off than the picture is long
    reach_px = min(SPACING_REACH_UM / um, float(np.hypot(h, w)))
    found = []
    for sign in (1.0, -1.0):
        first = np.full(len(rows), np.inf)
        for k in np.arange(1.5, reach_px + 0.01, 0.5):
            pr, pc = rows + sign * k * nr, cols + sign * k * nc
            r0, c0 = np.floor(pr).astype(int), np.floor(pc).astype(int)
            best = np.full(len(rows), np.inf)
            for dr in (0, 1):
                for dc in (0, 1):
                    r, q = r0 + dr, c0 + dc
                    ok = (r >= 0) & (r < h) & (q >= 0) & (q < w)
                    hit = np.zeros(len(rows), dtype=bool)
                    hit[ok] = mask[r[ok] + 1, q[ok] + 1]
                    along_normal = sign * ((r - rows) * nr + (q - cols) * nc)
                    best = np.where(
                        hit & (along_normal >= 1.5), np.minimum(best, along_normal), best
                    )
            new = np.isfinite(best) & ~np.isfinite(first)
            first[new] = best[new]
        found.append(first)
    d = np.concatenate(found)
    seen = np.isfinite(d)
    out = {"spacing_none_within_reach": float(1.0 - seen.mean())}
    if seen.any():
        d_um = d[seen] * um
        out.update(
            {
                "spacing_median_um": float(np.median(d_um)),
                "spacing_q25_um": float(np.quantile(d_um, 0.25)),
                "spacing_share_under_30um": float(np.mean(d_um < 30.0)),
            }
        )
    return out


# ----------------------------------------------------------------------------
# the floor
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def floor_measures(
    img: np.ndarray,
    region: np.ndarray | None,
    w: float,
    um: float,
) -> dict[str, float]:
    """The floor between the lines of a picture, inside ``region``, over ``w``.

    ``floor_level``: the median of the 20th percentile of the lightly smoothed picture
    in windows of 5 x 5 pixels, with its 10th and 90th percentile; four percentiles of
    the grey itself and the share of pixels at grey 0 or 1 (``black_share``);
    ``floor_grain``: the robust SD of the picture less its 3 x 3 median over the darker
    half of the region; and for each of the cuts ``SPECK_CUTS`` the specks per mm2:
    8-connected pieces of the bright phase of fewer than 4 pixels.
    """
    img = np.asarray(img, dtype=float)
    region = np.ones(img.shape, dtype=bool) if region is None else region
    s = ndimage.gaussian_filter(img, 0.5)
    valley = ndimage.percentile_filter(s, 20, size=5, mode="nearest")
    g = img[region]
    out = {
        "floor_level": float(np.median(valley[region]) / w),
        "floor_level_p10": float(np.percentile(valley[region], 10) / w),
        "floor_level_p90": float(np.percentile(valley[region], 90) / w),
        "grey_p05": float(np.percentile(g, 5) / w),
        "grey_p25": float(np.percentile(g, 25) / w),
        "grey_p50": float(np.percentile(g, 50) / w),
        "grey_p75": float(np.percentile(g, 75) / w),
        "black_share": float(np.mean(g <= 1.0)),
    }
    rest = img - ndimage.median_filter(img, size=3, mode="nearest")
    dark = region & (s <= np.median(s[region]))
    # as a number of numpy, so that a white of 0, that of a black picture, gives NaN
    grain = np.float64(robust_sd(rest[dark])) if dark.any() else np.float64("nan")
    out["floor_grain"] = float(grain / w)
    area_mm2 = region.sum() * um * um * 1e-6
    for c in SPECK_CUTS:
        labels, count = ndimage.label((img >= c * w) & region, structure=EIGHT)
        specks = 0.0
        if count:
            size = np.bincount(labels.ravel(), minlength=count + 1)[1:]
            specks = float(np.sum(size < 4) / area_mm2)
        out[f"specks_per_mm2_{c:g}"] = specks
    return out


# ----------------------------------------------------------------------------
# one picture at equal length of line
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def cut_for_length(
    crest: dict[str, np.ndarray],
    w: float,
    region: np.ndarray | None,
    um: float,
    units: np.ndarray | None = None,
    line_mm_per_mm2: float = LINE_MM_PER_MM2,
) -> tuple[float, dict[float, float]]:
    """The cut, as a share of ``w``, at which the line set of a picture is
    ``line_mm_per_mm2`` long, and the lengths of the line set at the cuts
    ``LENGTH_CUTS``, between two of which the cut is found along a straight line.

    NaN where the line set is shorter than that at the lowest of the cuts; the highest
    of the cuts where it is still that long there.
    """
    lengths = np.array(
        [
            line_set(crest, cut * w, region, um, units=units)["length_mm_per_mm2"]
            for cut in LENGTH_CUTS
        ]
    )
    cut = crossing_down(np.array(LENGTH_CUTS), lengths, line_mm_per_mm2)
    return cut, dict(zip(LENGTH_CUTS, lengths.tolist()))


def _quantities() -> dict[str, Quantity]:
    """Every number that :func:`continuity` gives, by its name."""
    at_the_cut = "at the cut for the length of line that was asked for: "
    rows = [
        ("W", "grey", "the white of the whole picture: the 99th percentile of its grey"),
        (
            "cut",
            "W",
            "the cut at which the line set of the region has the length of line that was "
            "asked for, 15 mm/mm2 unless another is given; NaN where the picture has less "
            "line than that at a cut of 0.15 W",
        ),
        (
            "line_mm_per_mm2",
            "mm/mm2",
            at_the_cut + "the length of the line set per area of the region, which is "
            "the length asked for where the length falls evenly with the cut",
        ),
        (
            "closed_share",
            "share of the dark ground",
            at_the_cut + "the dark ground of the whole picture that lies in closed "
            "cells of 265 to 66,000 um2",
        ),
        (
            "ends_per_mm",
            "per mm",
            at_the_cut + "free ends of the line set per mm of its length",
        ),
        (
            "run_weighted_um",
            "um",
            at_the_cut + "the run along a strand that holds a random point of the "
            "visible line",
        ),
        (
            "gap_depth",
            "ratio",
            at_the_cut + "the mean brightness of a gap between two runs of a strand "
            "over that of the two runs, median over the gaps",
        ),
        (
            "largest_piece_share",
            "share of length",
            at_the_cut + "the length of the largest connected piece of the line set "
            "over that of all its pieces",
        ),
        (
            "floor_level",
            "W",
            "the level of the gaps between the lines: the median over the region of the "
            "20th percentile of the lightly smoothed picture in windows of 5 x 5 pixels",
        ),
        (
            "strand_beading_cv",
            "",
            "beading along strands: the SD of the brightness less its running mean over "
            "9 pixels, over the mean brightness, on the strands of 17 pixels and more "
            "that are at least 0.3 W bright",
        ),
    ]
    return {name: Quantity(unit, meaning) for name, unit, meaning in rows}


QUANTITIES: dict[str, Quantity] = _quantities()


@_whatever_numpy_reports
def continuity(
    picture: np.ndarray,
    pixel_um: float,
    valid: np.ndarray | None = None,
    line_mm_per_mm2: float = LINE_MM_PER_MM2,
) -> dict[str, float]:
    """How open and how broken the capillary bed of a picture is, at equal length of
    line: the numbers of ``QUANTITIES``.

    ``valid`` is the region in which the bed is measured, every pixel where none is
    given: the crests, the line set, the strands, the floor and the beading are read
    inside it, and W and the closed share are of the whole picture. The cut is the one
    that leaves ``line_mm_per_mm2`` of line in the region. What a picture does not have
    is NaN: every number at the cut where no cut leaves that much line, the beading
    where no strand is long and bright enough, and everything but W for a region
    without a pixel and for a picture whose white is 0.

    ``ValueError`` is raised for a picture that is no 2-D array of finite numbers, for
    a size of a pixel or a length of line that is not above 0, for a mask of another
    shape than the picture, and for a size of a pixel at which the crests of the
    picture cannot be found: above 80 um, or so small that the Gaussian of 20 um is
    longer than the shorter side of the picture.
    """
    img, region = _checked(picture, pixel_um, valid)
    _checked_scale(pixel_um, img.shape, "pixel_um")
    if not _is_size(line_mm_per_mm2):
        raise ValueError(
            "The length of line at which a picture is read (line_mm_per_mm2) is a number "
            f"of mm per mm2 above 0; got {line_mm_per_mm2!r}."
        )
    w = white(img)
    out = dict.fromkeys(QUANTITIES, float("nan"))
    out["W"] = w
    if not region.any() or not w > 0:
        return out
    crest = crests(img, pixel_um, region, w)
    strand_list = strands(crest["crest"], crest["brightness"])
    units = strand_image(strand_list, img.shape)
    cut, _ = cut_for_length(crest, w, region, pixel_um, units, line_mm_per_mm2)
    out["cut"] = cut
    if np.isfinite(cut):
        level = cut * w
        lines = line_set(crest, level, region, pixel_um, units=units)
        runs = summarise_runs(
            runs_and_gaps(strand_list, crest["brightness"], level, pixel_um),
            lines["area_mm2"],
            pixel_um,
        )
        out["line_mm_per_mm2"] = lines["length_mm_per_mm2"]
        out["closed_share"] = closed_cells(img >= level, pixel_um)["share"]
        out["ends_per_mm"] = lines.get("ends_per_mm", float("nan"))
        out["run_weighted_um"] = runs.get("run_weighted_um", float("nan"))
        out["gap_depth"] = runs.get("gap_depth_median", float("nan"))
        out["largest_piece_share"] = lines.get("largest_piece_share", float("nan"))
    out["floor_level"] = floor_measures(img, region, w, pixel_um)["floor_level"]
    out["strand_beading_cv"] = beading(strand_list, crest["brightness"], w).get(
        "bead_cv", float("nan")
    )
    return {name: float(value) for name, value in out.items()}


@_whatever_numpy_reports
def parafovea(
    superficial: np.ndarray, pixel_um: float, valid: np.ndarray | None = None
) -> np.ndarray:
    """The region in which the capillary bed of a scan is measured: the parafovea, the
    same tissue in every slab and on every device.

    It is found on the superficial picture of the scan and serves all its slabs: the
    pixels of ``valid`` between 0.5 and 1.4 mm from the centre of the avascular zone
    (``PARAFOVEA_UM``), without those within ``FRAME_PX`` of the frame, within
    ``WIDE_MARGIN_UM`` of a wide vessel and within ``ZONE_MARGIN_UM`` of the zone.
    Wide vessels and zone are those of the fixed rules of
    :mod:`~vivarium_eye_vessels.vnv.octa_measures`; where they find no zone, the
    distance is counted from the middle of the picture.

    ``ValueError`` is raised for a picture that is no 2-D array of finite numbers, for
    a size of a pixel that is not above 0 and for a mask of another shape than the
    picture.
    """
    img, valid = _checked(superficial, pixel_um, valid, "superficial")
    if not valid.any():
        return np.zeros(img.shape, dtype=bool)
    wide = wide_vessels(img, pixel_um, valid)
    if wide is not None:
        v = wide["V"]
    else:
        v = float(np.percentile(ndimage.gaussian_filter(img, WIDE_SMOOTH_PX)[valid], 99.5))
    zone = avascular_zone(vessel_mask(img, valid, v), pixel_um, valid)
    exclude = np.zeros(img.shape, dtype=bool)
    exclude[:FRAME_PX] = exclude[-FRAME_PX:] = True
    exclude[:, :FRAME_PX] = exclude[:, -FRAME_PX:] = True
    if wide is not None and wide["mask"].any():
        exclude |= ndimage.distance_transform_edt(~wide["mask"]) * pixel_um < WIDE_MARGIN_UM
    row, col = img.shape[0] // 2, img.shape[1] // 2
    if zone["ok"]:
        exclude |= ndimage.binary_dilation(
            zone["region"], iterations=max(1, int(round(ZONE_MARGIN_UM / pixel_um)))
        )
        row, col = zone["row"], zone["col"]
    rr, cc = np.indices(img.shape)
    radius_um = np.hypot(rr - row, cc - col) * pixel_um
    ring = (radius_um >= PARAFOVEA_UM[0]) & (radius_um <= PARAFOVEA_UM[1])
    return valid & ~exclude & ring


# ----------------------------------------------------------------------------
# the tracer, and the measures of a tracing
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def remove_short(lines: np.ndarray, um: float, least_um: float) -> np.ndarray:
    """A set of lines one pixel wide without its pieces shorter than ``least_um``, the
    length of a piece being its pixels times the size of a pixel."""
    if least_um <= 0:
        return lines
    labels, count = ndimage.label(lines, structure=EIGHT)
    if count == 0:
        return lines
    keep = np.bincount(labels.ravel(), minlength=count + 1) * um >= least_um
    keep[0] = False
    return keep[labels]


@_whatever_numpy_reports
def trace(
    picture: np.ndarray,
    pixel_um: float,
    valid: np.ndarray | None = None,
    w: float | None = None,
    cut: float = TRACER_CUT,
    least_um: float = TRACER_LEAST_UM,
    crest: dict[str, np.ndarray] | None = None,
) -> np.ndarray:
    """The tracer's drawing of a picture: a set of centre lines one pixel wide.

    It is the line set of the picture at one cut: the crest pixels inside ``valid``
    (ends joined where the picture does not dip, twigs of one or two pixels taken off)
    whose brightness is at least ``cut`` of the white of the picture, without the
    pieces shorter than ``least_um``. Cut and least length are the same for every
    picture, real or rendered, of every device. ``w`` gives another white than the
    picture's own, and ``crest`` the crests of the picture where they are known
    already (:func:`crests`). A picture whose white is 0 has no line.

    ``ValueError`` is raised for what :func:`continuity` refuses of a picture, of the
    size of a pixel and of a mask, and for a cut and a least length that are no finite
    numbers of 0 or more.
    """
    img, region = _checked(picture, pixel_um, valid)
    _checked_scale(pixel_um, img.shape, "pixel_um")
    if not _is_amount(cut):
        raise ValueError(
            "The cut of the tracer (cut) is a share of the white of the picture, a "
            f"finite number of 0 or more; got {cut!r}."
        )
    if not _is_amount(least_um):
        raise ValueError(
            "The least length of a piece of the tracer (least_um) is a finite number of "
            f"micrometres of 0 or more; got {least_um!r}."
        )
    w = white(img) if w is None else w
    if not w > 0:
        return np.zeros(img.shape, dtype=bool)
    if crest is None:
        crest = crests(img, pixel_um, region, w)
    lines = crest["crest"] & (crest["brightness"] >= cut * w) & region
    return remove_short(prune_twigs(lines), pixel_um, least_um)


@_whatever_numpy_reports
def centre_lines(mask: np.ndarray) -> np.ndarray:
    """The centre lines of a hand tracing, or of any mask: its skeleton without twigs
    of one or two pixels."""
    return prune_twigs(skeletonize(np.asarray(mask, dtype=bool)))


@_whatever_numpy_reports
def redraw(lines: np.ndarray) -> np.ndarray:
    """A set of lines drawn with a pen of 2 x 2 pixels."""
    return ndimage.binary_dilation(lines, structure=PEN)


@_whatever_numpy_reports
def tracing_measures(
    lines: np.ndarray, um: float, region: np.ndarray | None = None, margin_px: int = 2
) -> dict[str, float]:
    """A tracing measured as a drawing with one pen: a hand tracing, the tracer's
    drawing, the mask of a filter, each as its centre lines.

    The numbers of :func:`set_measures` for the lines inside ``region``; and for the
    lines drawn again with a pen of 2 x 2 pixels, over the whole picture: the share
    that is drawn, the cells that the drawing closes, of any size, per mm2, the share
    of the picture and of the ground that lies in them, and the median and the mean of
    their areas and the median of their elongation where there are any.

    ``ValueError`` is raised, with the name of the argument, for lines that are no 2-D
    array of truth values or of 0 and 1 (a grey picture is no drawing), for a size of a
    pixel that is no finite number above 0, for a region of another shape than the
    drawing and for a margin that is no whole number of 0 or more.
    """
    lines = _checked_drawing(lines, "lines")
    if not _is_size(um):
        raise ValueError(
            f"The size of a pixel (um) is a number of micrometres above 0; got {um!r}."
        )
    if region is not None:
        region = np.asarray(region)
        if region.shape != lines.shape:
            raise ValueError(
                "The region of a drawing (region) has the shape of the drawing, "
                f"{lines.shape}; got {region.shape}."
            )
        region = region.astype(bool, copy=False)
    whole = isinstance(margin_px, (int, np.integer)) and not isinstance(margin_px, bool)
    if not whole or margin_px < 0:
        raise ValueError(
            "The margin inside the region (margin_px) is a whole number of pixels, 0 or "
            f"more; got {margin_px!r}."
        )
    measured = set_measures(lines, region, um, margin_px)
    out = {name: value for name, value in measured.items() if not name.startswith("_")}
    drawn = redraw(lines)
    cells = closed_cells(drawn, um, least_um2=0.0, most_um2=1e12, detail=True)
    area_um2 = lines.size * um * um
    areas = cells.get("areas_um2", np.zeros(0))
    out["drawn_fraction"] = float(drawn.mean())
    out["cells_per_mm2"] = float(len(areas) / (area_um2 * 1e-6))
    out["share_of_picture_in_cells"] = float(areas.sum() / area_um2)
    out["share_of_ground_in_cells"] = float(cells["share"])
    if len(areas):
        out["cell_area_median_um2"] = float(np.median(areas))
        out["cell_area_mean_um2"] = float(areas.mean())
        out["cell_elongation_median"] = float(cells.get("median_elongation", float("nan")))
    return out


@_whatever_numpy_reports
def agreement(a: np.ndarray, b: np.ndarray, tolerance_px: float) -> dict[str, float]:
    """How far two sets of lines agree: the share of the pixels of ``a`` within the
    tolerance of ``b`` (``a_in_b``), the reverse (``b_in_a``) and their harmonic mean
    (``f1``); NaN where either set is empty.

    ``ValueError`` is raised, with the name of the argument, for a set that is no 2-D
    array of truth values or of 0 and 1, for two sets of two shapes and for a tolerance
    that is no finite number of 0 or more.
    """
    a, b = _checked_drawing(a, "a"), _checked_drawing(b, "b")
    if a.shape != b.shape:
        raise ValueError(
            "Two drawings that are compared (a, b) lie on one grid; got the shapes "
            f"{a.shape} and {b.shape}."
        )
    if not _is_amount(tolerance_px):
        raise ValueError(
            "The tolerance of an agreement (tolerance_px) is a finite number of pixels, "
            f"0 or more; got {tolerance_px!r}."
        )
    if not a.any() or not b.any():
        return {"a_in_b": float("nan"), "b_in_a": float("nan"), "f1": float("nan")}
    to_b = ndimage.distance_transform_edt(~b)
    to_a = ndimage.distance_transform_edt(~a)
    p = float((to_b[a] <= tolerance_px).mean())
    r = float((to_a[b] <= tolerance_px).mean())
    return {"a_in_b": p, "b_in_a": r, "f1": float(2 * p * r / max(p + r, 1e-12))}
