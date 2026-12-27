"""Measurements on an exported en face OCTA picture, by one code for real and rendered ones.

A picture is a 2-D array of grey levels (0 to 255), ``um`` the size of its pixels in
micrometres and ``valid`` a mask of the pixels that belong to it. Nothing here knows
whether a picture is the export of a device or a rendering, and nothing here opens a
file: whoever calls reads the pictures and chooses the mask (:func:`valid_mask`, by the
device, for real and rendered pictures alike). A deeper slab is read against the
superficial picture of its scan, which is handed over as two things: its plateau and its
avascular zone. ::

    from vivarium_eye_vessels.vnv import octa_measures as om

    valid = om.valid_mask("angiovue_3mm", superficial.shape)
    scan = om.measure_scan({"superficial": superficial, "deep": deep}, um=9.87, valid=valid)
    scan["superficial"]["ridge_brightness_rel"]    # capillary ridges over the plateau
    scan["deep"]["pair_copy_of_wide_vessels"]      # what the deep slab copies of the trunks

``QUANTITIES`` says what every number of such a result is.

**Definitions** (lengths in um unless a name ends in ``_px``).

plateau V
    Median grey of the cores of wide vessels. A wide vessel is a connected bright
    structure (the lightly smoothed picture above the level half way between the
    picture's median and V) that survives an opening with a disc of the diameter
    ``WIDE_UM`` (at least ``WIDE_PX`` pixels) and whose skeleton is at least
    ``WIDE_LENGTH_UM`` long; its core are the pixels at least half that diameter inside
    it. Every brightness is given as a share of the V of the superficial picture of the
    scan, also in deeper slabs.
vessel mask
    One fixed rule: the picture smoothed with a Gaussian of ``MASK_SMOOTH_PX`` pixel,
    above ``MASK_LEVEL`` V, specks of fewer than 4 pixels removed. Density, skeleton
    length per area, the distance of background pixels to the nearest vessel and the
    area of the avascular zone are read from this mask.
avascular zone
    Centre: the point of the central part of the picture that is farthest from the
    vessel mask. Inscribed radius R: that distance. Area: the vessel-free region round
    the centre that a disc of the radius max(``ZONE_DISC_UM``, ``ZONE_DISC_SHARE`` R)
    can reach from it, so that gaps in the bordering capillaries narrower than the disc
    do not let the zone out. It is found only if 45 um < R < ``ZONE_LARGEST_UM``. The
    grey levels of the background are read inside ``ZONE_INNER`` R, and the ring round
    the zone is the pixels between one and two R from the centre.
wide-vessel profile
    Mean of the grey profiles across a vessel over 100 um of its course: width at half
    height, width of the edge from 10 to 90 % of the step, plateau. Grain: the
    coefficient of variation of the grey along the centre line over pieces of 240 um
    after a straight line is taken off.
ridge
    Centre line of a thin bright line: second derivative across it (Gaussian derivative,
    sigma 1 pixel) below -``RIDGE_CURVATURE`` V, a local maximum across, line-like, at
    least ``RIDGE_LENGTH_UM`` long, away from wide vessels, zone and border. Beading:
    the coefficient of variation of the grey along a ridge. Gap: the darkest value
    within 60 um beside a ridge.
copy
    Of the wide vessels of the superficial picture in a deeper slab: (deep on the vessel
    - deep beside it) / (superficial on the vessel - superficial beside it). "On" is the
    cores of the wide vessels, "beside" the pixels 40 to 100 um from their outline.
line event
    A row or column that is brighter or darker than its neighbours by more than 5 robust
    SDs and 0.03 V in more than 65 % of its pixels, or a break in the correlation of
    consecutive lines by more than 6 robust SDs and 0.15 (:func:`line_events`).
wander of the lines
    How far a row lies aside of the mean of the rows k above and k below it, as far as
    parts of the row that hold separate tissue have it in common (:func:`line_wander`).
    It is read by itself and is none of ``QUANTITIES``.

**Known biases**, the same for real and rendered pictures because both have the same
grid of pixels: profiles are read with bilinear interpolation, which for lines at random
phase to the grid acts like a triangle filter with an SD of one pixel / sqrt 6; the
brightness of a ridge is the mean grey of the pixels nearest to its centre line, which
lie up to half a pixel beside it, and reads 3 to 5 % under the true peak; a skeleton on
a grid of pixels is up to 8 % longer than the line it follows; grain over pieces of 24
pixels is low for slow grain. They cancel in a comparison and not in an absolute number.

**What is refused.** The module has three doors, and each refuses what it cannot read
with a ``ValueError`` that names the argument: :func:`measure_picture` and
:func:`measure_scan` (a picture that is no 2-D array of numbers, a size of a pixel that
is not above 0, a mask of another shape than the picture, a scan without its superficial
picture or with slabs of several shapes), :func:`line_wander` (such a picture, distances
between rows that are no whole numbers above 0 or that the picture has no room for, and
parts of a row that are fewer than two or too narrow), and the phantoms of the bench
(:func:`parallel_vessels`, :func:`empty_field`: a lumen or a field that is not above 0,
no vessel, speeds for another number of vessels). :func:`valid_mask` refuses a name that
it does not know. The measuring functions behind the doors trust their caller.

**Tolerance.** :func:`spread`, :func:`near` and :func:`rate_near` hold the one rule by
which a rendered number is compared with the real pictures of a set. These numbers are
diagnostics, each with its own definition; no score is made of them.

**Beyond one picture.** :func:`label_measures` measures a vessel label, public or
rendered, by one definition, and :func:`grey_by_label` reads a picture on and off one;
:func:`wide_vessel_pieces` and :func:`width_slope` give the plateau of wide vessels
against their width over the pictures of a set; :class:`LumenLookup`,
:func:`in_situ_rows` and :func:`in_situ_summary` compare what a rendering shows with the
lumen that the network has under it, which exists for a rendering only;
:func:`parallel_vessels` and the functions after it are the bench: phantoms of straight
vessels, the readings of the published bench studies (``BENCH``) and the loops that take
a renderer as a function.
"""

from __future__ import annotations

import functools
import warnings
from collections import deque
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from math import gamma as gamma_function
from typing import Any, ParamSpec, TypeVar

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage.filters import threshold_otsu
from skimage.morphology import skeletonize

from vivarium_eye_vessels.retina import ARTERY, interchange

WIDE_UM = 35.0  # least apparent width of a wide vessel
WIDE_PX = 3.2  # and never fewer pixels than this
WIDE_LENGTH_UM = 250.0
WIDE_SMOOTH_PX = 0.7  # the light smoothing under which wide vessels are looked for
MASK_LEVEL = 0.35  # of V: the fixed rule of the vessel mask
MASK_SMOOTH_PX = 0.5
ZONE_DISC_UM = 30.0
ZONE_DISC_SHARE = 0.3
ZONE_LARGEST_UM = 600.0
ZONE_INNER = 0.6
ZONE_RING = (1.0, 2.0)  # inscribed radii from the centre of the zone
RIDGE_CURVATURE = 0.05  # of V per pixel^2
RIDGE_LENGTH_UM = 60.0
EIGHT = np.ones((3, 3), dtype=bool)

# Mo et al. 2016 read pictures of about 1.3 um per pixel: an export enlarged about 8 times.
MO_FACTOR = 8

SPECTRUM_EDGES = (0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.5, 15.0, 20.0, 25.0, 30.0, 40.0, 60.0)

SUPERFICIAL = "superficial"  # the slab of a scan whose plateau and zone the others take
REGION_PX = 91  # side of the cut-outs of Giarratano et al.

# What is taken out of a picture where the export of an AngioVue stamps the icon of the slab
# into it: name of the preset (``octa.presets.PRESETS``) -> (side of the picture in pixels,
# which is the ``export_pixels`` of that preset, rows, columns). In the 30 scans of the
# training folder of ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880) the icon lies in
# rows 273 to 296 and columns 7 to 21 of 304, and 4 pixels round it go with it. In the 159
# pictures of the control eyes of the Behcet study on Edmond (Yildiz 2025,
# doi:10.17617/3.06MNJD) it lies in rows 358 to 389 and columns 10 to 29 of 400: what is
# taken out begins with its first row and reaches 6 pixels beside it and to the lower edge.
SLAB_ICONS: dict[str, tuple[int, tuple[int, int], tuple[int, int]]] = {
    "angiovue_3mm": (304, (269, 301), (3, 26)),
    "angiovue_6mm_hd": (400, (358, 400), (4, 36)),
}
# The presets whose exports carry no icon. With those of ``SLAB_ICONS`` they are the
# names that :func:`valid_mask` knows: every name of ``octa.presets.PRESETS``.
WITHOUT_ICON: tuple[str, ...] = (
    "triton_3mm",
    "triton_6mm",
    "plex_3mm",
    "plex_6mm",
    "plex_3mm_matched",
    "plex_3mm_export",
)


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


@contextmanager
def _nan_of_nothing() -> Iterator[None]:
    """Within it the mean, median or SD of values that are all NaN, or of no value, is NaN
    without a word: numpy warns there, and what could not be read is meant to be NaN."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        yield


# ----------------------------------------------------------------------------
# small tools
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def robust_sd(x: np.ndarray) -> float:
    """1.4826 times the median distance of the values from their median; NaN of none."""
    x = np.asarray(x, dtype=float)
    return float(1.4826 * np.median(np.abs(x - np.median(x)))) if x.size else float("nan")


@_whatever_numpy_reports
def open_disc(mask: np.ndarray, radius_px: float) -> tuple[np.ndarray, np.ndarray]:
    """Opening with a Euclidean disc: the opened mask, and its core, the pixels that lie
    more than the radius inside the mask."""
    core = ndimage.distance_transform_edt(mask) > radius_px
    if not core.any():
        return np.zeros_like(mask, dtype=bool), core
    return (ndimage.distance_transform_edt(~core) <= radius_px) & mask, core


@_whatever_numpy_reports
def line_length_px(lines: np.ndarray) -> float:
    """Length in pixels of lines one pixel wide, such as a skeleton or a centre-line label.

    A step to one of the four neighbours counts 1 and a diagonal step sqrt 2; a diagonal
    step is not counted where two straight steps already join the pixels.
    """
    s = np.asarray(lines, dtype=bool)
    straight = (s[:, :-1] & s[:, 1:]).sum() + (s[:-1, :] & s[1:, :]).sum()
    down_right = s[:-1, :-1] & s[1:, 1:] & ~s[:-1, 1:] & ~s[1:, :-1]
    down_left = s[:-1, 1:] & s[1:, :-1] & ~s[:-1, :-1] & ~s[1:, 1:]
    return float(straight + np.sqrt(2.0) * (down_right.sum() + down_left.sum()))


@_whatever_numpy_reports
def trace_paths(skeleton: np.ndarray, least: int = 2) -> list[np.ndarray]:
    """The pieces of a skeleton between junctions and ends, each as an ordered (n, 2) array
    of (row, column), those of fewer than ``least`` pixels left out.

    Two pixels are joined if they are neighbours along a row or a column, or diagonal
    neighbours that no pixel joins round the corner; a pixel joined to three or more
    others is a junction and belongs to no piece.
    """
    s = np.pad(np.asarray(skeleton, dtype=bool), 1)
    rows, cols = np.nonzero(s)
    n = len(rows)
    if n == 0:
        return []
    index = np.full(s.shape, -1, dtype=np.int64)
    index[rows, cols] = np.arange(n)
    table = np.full((n, 8), -1, dtype=np.int64)
    for k, (dr, dc) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
        table[:, k] = index[rows + dr, cols + dc]
    for k, (dr, dc) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        round_the_corner = s[rows + dr, cols] | s[rows, cols + dc]
        table[:, 4 + k] = np.where(round_the_corner, -1, index[rows + dr, cols + dc])
    degree = (table >= 0).sum(axis=1)
    visited = degree >= 3
    joined = [row[row >= 0].tolist() for row in table]
    paths = []
    for start in np.nonzero(~visited)[0].tolist():
        if visited[start]:
            continue
        visited[start] = True
        path = deque([start])
        for forward in (True, False):
            here = start
            while True:
                step = [q for q in joined[here] if not visited[q]]
                if not step:
                    break
                here = step[0]
                visited[here] = True
                if forward:
                    path.append(here)
                else:
                    path.appendleft(here)
        if len(path) >= least:
            order = np.fromiter(path, dtype=np.int64)
            paths.append(np.stack([rows[order] - 1, cols[order] - 1], axis=1))
    return paths


@_whatever_numpy_reports
def sample_profiles(
    img: np.ndarray,
    rows: np.ndarray,
    cols: np.ndarray,
    nr: np.ndarray,
    nc: np.ndarray,
    offsets_px: np.ndarray,
) -> np.ndarray:
    """Grey along straight lines through the points (rows, cols) in the directions (nr, nc),
    by bilinear interpolation: an array of the shape (points, offsets)."""
    rr = rows[:, None] + nr[:, None] * offsets_px[None, :]
    cc = cols[:, None] + nc[:, None] * offsets_px[None, :]
    return ndimage.map_coordinates(img, [rr, cc], order=1, mode="nearest")


@_whatever_numpy_reports
def hessian(img: np.ndarray, sigma: float) -> dict[str, np.ndarray]:
    """Second derivatives of the picture under a Gaussian of ``sigma`` pixels: the
    eigenvalues ``low`` <= ``high``, and the unit vector across a bright line, which is
    the direction of the low eigenvalue, as ``across_r`` and ``across_c``."""
    hrr = ndimage.gaussian_filter(img, sigma, order=(2, 0))
    hcc = ndimage.gaussian_filter(img, sigma, order=(0, 2))
    hrc = ndimage.gaussian_filter(img, sigma, order=(1, 1))
    half = 0.5 * (hcc + hrr)
    root = np.sqrt((0.5 * (hcc - hrr)) ** 2 + hrc**2)
    # the high eigenvalue has the direction (column, row) = (cos, sin) of theta
    theta = 0.5 * np.arctan2(2.0 * hrc, hcc - hrr)
    return {
        "low": half - root,
        "high": half + root,
        "across_r": np.cos(theta),
        "across_c": -np.sin(theta),
    }


@_whatever_numpy_reports
def upsample_bicubic(img: np.ndarray, factor: int = MO_FACTOR) -> np.ndarray:
    """The picture as an export program enlarges it (bicubic). Fine pixel i has its centre
    at the coarse coordinate (i + 0.5) / factor - 0.5."""
    h, w = img.shape
    enlarged = Image.fromarray(img.astype(np.float32)).resize(
        (w * factor, h * factor), Image.Resampling.BICUBIC
    )
    return np.asarray(enlarged, dtype=np.float32)


@_whatever_numpy_reports
def steepest_width(profile: np.ndarray, t: np.ndarray, reach: float | None = None) -> float:
    """The rule of Mo et al. 2016: the distance between the peak and the trough of the
    derivative of a mean cross-section, looked for within ``reach`` of t = 0, in the
    units of t. NaN where fewer than two samples lie on a side."""
    step = float(t[1] - t[0])
    # the cross-section is centred: the rise is looked for before t = 0, the fall after
    top = int(np.argmin(np.abs(t)))
    slope = np.gradient(profile, t)
    lo = 0 if reach is None else max(0, top - int(round(reach / step)))
    hi = len(t) - 1 if reach is None else min(len(t) - 1, top + int(round(reach / step)))
    if top - lo < 2 or hi - top < 2:
        return float("nan")
    rise = int(lo + np.argmax(slope[lo : top + 1]))
    fall = int(top + np.argmin(slope[top : hi + 1]))
    return float(
        t[fall]
        + extremum_offset(slope, fall) * step
        - t[rise]
        - extremum_offset(slope, rise) * step
    )


@_whatever_numpy_reports
def extremum_offset(values: np.ndarray, index: int) -> float:
    """The place of an extremum between samples, in samples from ``index``, by the
    parabola through three samples; at most half a sample."""
    if index <= 0 or index >= len(values) - 1:
        return 0.0
    a, b, c = values[index - 1], values[index], values[index + 1]
    bend = a - 2.0 * b + c
    return float(np.clip(0.5 * (a - c) / bend, -0.5, 0.5)) if bend != 0 else 0.0


@_whatever_numpy_reports
def crossing(
    profile: np.ndarray, t: np.ndarray, start: int, step: int, level: float
) -> float:
    """The position where the profile first falls below ``level``, walking from the index
    ``start`` in the direction ``step``, by linear interpolation; NaN if it never does."""
    i = start
    n = len(profile)
    while 0 <= i + step < n:
        j = i + step
        if profile[j] < level <= profile[i]:
            f = (profile[i] - level) / max(profile[i] - profile[j], 1e-9)
            return float(t[i] + f * (t[j] - t[i]))
        i = j
    return float("nan")


@_whatever_numpy_reports
def valid_mask(preset: str | None, shape: tuple[int, int]) -> np.ndarray:
    """The pixels of a picture of a device that belong to the picture.

    ``preset`` is the name of the device and its scan pattern as the instrument model
    has it: a name of ``octa.presets.PRESETS``, which is the ``name`` of a preset and
    not its ``device``, which two scan patterns share. The exports of an AngioVue carry
    the icon of the slab at the lower left (``SLAB_ICONS``). Whoever compares renderings
    with such exports takes the icon out of both, with this mask; a picture of a preset
    without an icon (``WITHOUT_ICON``), and one of another size than the exports of its
    preset, is valid everywhere. For a picture of a device that is none of the presets
    ``preset`` is None: such a picture is valid everywhere.

    ``ValueError`` is raised for what is neither text nor None, and for a name that is
    not known: a preset itself, the device of a preset or a misspelt name would
    otherwise pass for a device without an icon, and the pictures would keep theirs.
    """
    if preset is not None and not isinstance(preset, str):
        raise ValueError(
            "valid_mask takes the name of a preset as text, such as 'angiovue_3mm' (the "
            f"name of a Preset), or None; got a value of the type {type(preset).__name__}."
        )
    if preset is not None and preset not in SLAB_ICONS and preset not in WITHOUT_ICON:
        raise ValueError(
            f"valid_mask does not know a preset {preset!r}. It knows "
            f"{[*SLAB_ICONS, *WITHOUT_ICON]}: the name of a preset, not its device. For "
            "a picture of another device give None: it is valid everywhere."
        )
    valid = np.ones(shape, dtype=bool)
    if preset in SLAB_ICONS:
        side, (top, bottom), (left, right) = SLAB_ICONS[preset]
        if shape[0] == side:
            valid[top:bottom, left:right] = False
    return valid


def _checked_picture(
    img: Any, um: Any, valid: Any, what: str = "A picture"
) -> tuple[np.ndarray, np.ndarray]:
    """A picture as the measures read it, and its mask: the picture as an array of
    64-bit numbers, and the mask that was given, or one that holds every pixel.

    ``ValueError`` is raised, with the name of the argument, for a picture that is no
    2-D array of numbers, for a size of a pixel that is no finite number above 0, and
    for a mask that is not of the shape of the picture."""
    try:
        picture = np.asarray(img, dtype=float)
    except (TypeError, ValueError):
        picture = np.zeros(0)
    if picture.ndim != 2 or not picture.size:
        shape = getattr(img, "shape", None)
        given = (
            f"a value of the type {type(img).__name__}"
            if shape is None
            else f"an array of the shape {tuple(shape)}"
        )
        raise ValueError(f"{what} is a 2-D array of numbers, rows by columns; got {given}.")
    size = isinstance(um, (int, float, np.integer, np.floating)) and not isinstance(um, bool)
    if not size or not 0 < um < np.inf:
        raise ValueError(
            f"The size of a pixel (um) is a number of micrometres above 0; got {um!r}."
        )
    if valid is None:
        return picture, np.ones(picture.shape, dtype=bool)
    mask = np.asarray(valid)
    if mask.shape != picture.shape:
        raise ValueError(
            f"The mask of a picture (valid) has the shape of the picture, {picture.shape}; "
            f"got {mask.shape}."
        )
    return picture, mask.astype(bool, copy=False)


# ----------------------------------------------------------------------------
# plateau, mask, zone
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def wide_vessels(img: np.ndarray, um: float, valid: np.ndarray) -> dict[str, Any] | None:
    """The wide vessels of a picture and their plateau V; None if the picture has none.

    Gives ``V``, their ``mask``, ``core`` and ``skeleton``, the radius of the opening
    (``radius_px``) and its diameter (``wide_um``), and ``inside_px``, how far every
    pixel lies inside the bright structures before the opening.
    """
    smooth = ndimage.gaussian_filter(img.astype(float), WIDE_SMOOTH_PX)
    wide_um = max(WIDE_UM, WIDE_PX * um)
    radius = 0.5 * wide_um / um
    v = float(np.percentile(smooth[valid], 99.5))
    middle = float(np.median(img[valid]))
    found = None
    # V sets the level above which a vessel is looked for, and the vessels give V: a few
    # rounds from the 99.5th percentile, until V moves by no more than 1 %
    for _ in range(4):
        mask = (smooth > middle + 0.5 * (v - middle)) & valid
        opened, core = open_disc(mask, radius)
        if not opened.any() or opened.sum() > 0.3 * valid.sum():
            break
        skeleton = skeletonize(opened)
        labels, count = ndimage.label(opened, structure=EIGHT)
        length = ndimage.sum(skeleton, labels, index=np.arange(1, count + 1)) * um
        keep = np.r_[False, length >= WIDE_LENGTH_UM][labels]
        core &= keep
        if core.sum() < 20:
            break
        new = float(np.median(img[core]))
        found = {
            "V": new,
            "mask": opened & keep,
            "core": core,
            "skeleton": skeleton & keep,
            "radius_px": radius,
            "wide_um": wide_um,
            "inside_px": ndimage.distance_transform_edt(mask),
        }
        if abs(new - v) <= 0.01 * v:
            break
        v = new
    return found


@_whatever_numpy_reports
def vessel_mask(img: np.ndarray, valid: np.ndarray, v: float) -> np.ndarray:
    """The vessels of a picture by the fixed rule, for the plateau ``v``."""
    mask = (
        ndimage.gaussian_filter(img.astype(float), MASK_SMOOTH_PX) > MASK_LEVEL * v
    ) & valid
    labels, count = ndimage.label(mask, structure=EIGHT)
    if count:
        size = ndimage.sum(mask, labels, index=np.arange(1, count + 1))
        mask &= np.r_[False, size >= 4][labels]
    return mask


@_whatever_numpy_reports
def avascular_zone(
    mask: np.ndarray, um: float, valid: np.ndarray, central: float = 0.3
) -> dict[str, Any]:
    """The avascular zone of a vessel mask by the fixed rule.

    Gives the centre (``row``, ``col``), the ``inscribed_radius_um``, whether a zone was
    found (``ok``), the ``inner`` disc for the statistics of the background, the
    ``region`` and its ``area_mm2`` (empty and NaN where no zone was found). The centre
    is looked for within the share ``central`` of the side of the picture on each side
    of its middle.
    """
    free = np.pad(~mask & valid, 1)
    distance = ndimage.distance_transform_edt(free)[1:-1, 1:-1]
    h, w = mask.shape
    window = np.zeros_like(mask, dtype=bool)
    window[
        int(h * (0.5 - central)) : int(h * (0.5 + central)),
        int(w * (0.5 - central)) : int(w * (0.5 + central)),
    ] = True
    inside = np.where(window, distance, -1.0)
    row, col = np.unravel_index(int(np.argmax(inside)), inside.shape)
    radius_px = float(distance[row, col])
    disc_px = max(ZONE_DISC_UM / um, ZONE_DISC_SHARE * radius_px)
    out: dict[str, Any] = {
        "row": int(row),
        "col": int(col),
        "inscribed_radius_um": radius_px * um,
        "ok": bool(1.5 * ZONE_DISC_UM < radius_px * um < ZONE_LARGEST_UM),
    }
    rr, cc = np.indices(mask.shape)
    out["inner"] = (np.hypot(rr - row, cc - col) <= ZONE_INNER * radius_px) & valid
    if out["ok"]:
        reach = distance > disc_px
        labels, _ = ndimage.label(reach, structure=EIGHT)
        reached = ndimage.distance_transform_edt(labels != labels[row, col]) <= disc_px
        region = reached & free[1:-1, 1:-1]
        out["region"] = region
        out["area_mm2"] = float(region.sum() * um * um * 1e-6)
    else:
        out["region"] = np.zeros_like(mask, dtype=bool)
        out["area_mm2"] = float("nan")
    return out


@_whatever_numpy_reports
def zone_ring(zone: dict[str, Any], um: float, valid: np.ndarray) -> np.ndarray:
    """The ring round an avascular zone: the valid pixels between one and two inscribed
    radii from its centre, vessels and background alike."""
    radius_px = zone["inscribed_radius_um"] / um
    rr, cc = np.indices(valid.shape)
    distance = np.hypot(rr - zone["row"], cc - zone["col"])
    return (
        (distance >= ZONE_RING[0] * radius_px)
        & (distance <= ZONE_RING[1] * radius_px)
        & valid
    )


@_whatever_numpy_reports
def density_measures(
    mask: np.ndarray, um: float, valid: np.ndarray, zone: dict[str, Any] | None
) -> dict[str, float]:
    """What the fixed-rule mask holds: the share of vessel pixels, the length of its
    skeleton per area, and the distance of background pixels to the nearest vessel
    (mean, median, 90th percentile), the zone and 20 um round it left out."""
    area_mm2 = valid.sum() * um * um * 1e-6
    skeleton = skeletonize(mask)
    distance = ndimage.distance_transform_edt(~mask) * um
    background = valid & ~mask
    if zone is not None and zone["ok"]:
        background &= ~ndimage.binary_dilation(
            zone["region"], iterations=max(1, int(round(20.0 / um)))
        )
    d = distance[background]
    return {
        "density": float(mask.sum() / valid.sum()),
        "skeleton_mm_per_mm2": float(line_length_px(skeleton & valid) * um * 1e-3 / area_mm2),
        "gap_distance_mean_um": float(d.mean()) if d.size else float("nan"),
        "gap_distance_median_um": float(np.median(d)) if d.size else float("nan"),
        "gap_distance_p90_um": float(np.percentile(d, 90)) if d.size else float("nan"),
    }


# ----------------------------------------------------------------------------
# grey levels
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def grey_levels(img: np.ndarray, valid: np.ndarray, v: float) -> dict[str, float]:
    """The grey levels of a picture: percentiles, mean, SD, the shares of black (0) and
    of saturated (255) pixels and the number of levels in use; five percentiles and the
    mean also over the plateau ``v``."""
    g = img[valid]
    out: dict[str, float] = {
        f"p{q:02d}": float(np.percentile(g, q)) for q in (1, 5, 10, 25, 50, 75, 90, 95, 99)
    }
    out.update(
        {
            "mean": float(g.mean()),
            "sd": float(g.std()),
            "black_share": float(np.mean(g <= 0)),
            "saturated_share": float(np.mean(g >= 255)),
            "levels_used": int(len(np.unique(np.round(g)))),
        }
    )
    if np.isfinite(v) and v > 0:
        out.update({f"p{q:02d}_rel": out[f"p{q:02d}"] / v for q in (5, 25, 50, 75, 95)})
        out["mean_rel"] = out["mean"] / v
    return out


@_whatever_numpy_reports
def zone_levels(img: np.ndarray, inner: np.ndarray, v: float) -> dict[str, float]:
    """The background inside an avascular zone: pixels, mean, SD, share of black pixels,
    median, 95th percentile and skewness; mean, SD and 95th percentile also over the
    plateau ``v``. Nothing of fewer than 30 pixels."""
    g = img[inner]
    if g.size < 30:
        return {}
    sd = float(g.std())
    out: dict[str, float] = {
        "zone_pixels": int(g.size),
        "zone_mean": float(g.mean()),
        "zone_sd": sd,
        "zone_black_share": float(np.mean(g <= 0)),
        "zone_median": float(np.median(g)),
        "zone_p95": float(np.percentile(g, 95)),
    }
    out["zone_skewness"] = (
        float(np.mean((g - g.mean()) ** 3) / sd**3) if sd > 0 else float("nan")
    )
    if np.isfinite(v) and v > 0:
        out.update(
            {
                "zone_mean_rel": out["zone_mean"] / v,
                "zone_sd_rel": sd / v,
                "zone_p95_rel": out["zone_p95"] / v,
            }
        )
    return out


@_whatever_numpy_reports
def ring_levels(img: np.ndarray, ring: np.ndarray) -> dict[str, float]:
    """The ring round an avascular zone: its pixels and the share of them that are black.
    Nothing of fewer than 30 pixels."""
    g = img[ring]
    if g.size < 30:
        return {}
    return {"ring_pixels": int(g.size), "ring_black_share": float(np.mean(g <= 0))}


# ----------------------------------------------------------------------------
# wide vessels
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def profile_measures(profile: np.ndarray, t_um: np.ndarray) -> dict[str, float]:
    """Width at half height, 10 to 90 % edge width and plateau of a mean profile across a
    wide vessel whose centre is near t = 0.

    Each side has its own baseline: the median of the profile 25 to 60 um outside its
    half-height point, found in a first pass with the lowest tenth of the profile as the
    baseline. Empty where a side cannot be read.
    """
    centre = int(np.argmin(np.abs(t_um)))
    step_um = float(t_um[1] - t_um[0])
    top = float(np.max(profile[max(centre - 2, 0) : centre + 3]))
    low = float(np.percentile(profile, 10))
    sides = {}
    for name, step in (("left", -1), ("right", 1)):
        half = crossing(profile, t_um, centre, step, 0.5 * (top + low))
        if not np.isfinite(half):
            return {}
        outer = (t_um * step >= abs(half) + 25.0) & (t_um * step <= abs(half) + 60.0)
        if outer.sum() < 3:
            return {}
        sides[name] = {"half": half, "base": float(np.median(profile[outer]))}
    width0 = sides["right"]["half"] - sides["left"]["half"]
    middle = 0.5 * (sides["right"]["half"] + sides["left"]["half"])
    inner = np.abs(t_um - middle) <= max(0.15 * width0, 0.75 * step_um)
    plateau = float(profile[inner].mean())
    out = {"plateau": plateau}
    edges, halves = [], []
    for name, step in (("left", -1), ("right", 1)):
        base = sides[name]["base"]
        if plateau - base <= 0:
            return {}
        start = int(np.argmin(np.abs(t_um - middle)))
        t90 = crossing(profile, t_um, start, step, base + 0.9 * (plateau - base))
        t50 = crossing(profile, t_um, start, step, base + 0.5 * (plateau - base))
        t10 = crossing(profile, t_um, start, step, base + 0.1 * (plateau - base))
        halves.append(t50)
        edges.append(abs(t10 - t90))
        out[f"base_{name}"] = base
    out["fwhm_um"] = float(halves[1] - halves[0])
    out["edge_10_90_um"] = (
        float(np.nanmean(edges)) if np.isfinite(edges).any() else float("nan")
    )
    out["edge_sides_measured"] = int(np.isfinite(edges).sum())
    return out


@_whatever_numpy_reports
def series_grain(values: np.ndarray) -> dict[str, float]:
    """Coefficient of variation (``cv``) and autocorrelation at 1 to 3 samples (``r1`` to
    ``r3``) of a series after a straight line is taken off."""
    x = np.arange(len(values), dtype=float)
    rest = values - np.polyval(np.polyfit(x, values, 1), x)
    var = float(np.mean(rest**2))
    out = {"cv": float(np.sqrt(var) / max(values.mean(), 1e-9))}
    for lag in (1, 2, 3):
        out[f"r{lag}"] = (
            float(np.mean(rest[:-lag] * rest[lag:]) / var)
            if var > 0 and len(rest) > lag + 2
            else float("nan")
        )
    return out


def _centre_line_runs(
    shape: tuple[int, int], um: float, valid: np.ndarray, wide: dict[str, Any], piece: int
) -> Iterator[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    """The runs of consecutive pixels of the centre lines of wide vessels that can be read:
    valid, 40 um from the border, more than the radius of the opening inside the vessel,
    and not among the three pixels at either end of a traced piece.

    Each run comes with the rows and columns of its traced piece and with how far every
    pixel of the piece lies inside the vessel; the run is indices into those.
    """
    h, w = shape
    border = max(4, int(round(40.0 / um)))
    for path in trace_paths(wide["skeleton"], least=piece):
        rows, cols = path[:, 0], path[:, 1]
        ok = (rows >= border) & (rows < h - border) & (cols >= border) & (cols < w - border)
        ok &= valid[rows, cols]
        inside = wide["inside_px"][rows, cols]
        ok &= inside > wide["radius_px"]
        ok[:3] = False  # the ends of a piece touch junctions
        ok[-3:] = False
        index = np.nonzero(ok)[0]
        if len(index) < piece:
            continue
        for run in np.split(index, np.nonzero(np.diff(index) > 1)[0] + 1):
            yield rows, cols, inside, run


def _mean_profile(profiles: np.ndarray, offsets: np.ndarray, least: int) -> np.ndarray | None:
    """The mean of cross-sections, each centred first on the middle of its part above half
    its own height; None where fewer than ``least`` of them can be centred."""
    aligned = []
    for p in profiles:
        mid = len(p) // 2
        level = 0.5 * (p[max(mid - 2, 0) : mid + 3].max() + np.percentile(p, 10))
        left = crossing(p, offsets, mid, -1, level)
        right = crossing(p, offsets, mid, 1, level)
        if np.isfinite(left) and np.isfinite(right):
            aligned.append(np.interp(offsets + 0.5 * (left + right), offsets, p))
    return np.mean(aligned, axis=0) if len(aligned) >= least else None


def _piece_measures(
    img: np.ndarray,
    hess: dict[str, np.ndarray],
    rows: np.ndarray,
    cols: np.ndarray,
    part: np.ndarray,
    offsets: np.ndarray,
    um: float,
    wide_um: float,
) -> tuple[dict[str, float], np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    """The profile measures of one piece of the centre line of a wide vessel, with the
    places of its pixels and the directions across the vessel at them, all in one sense;
    None where the piece cannot be read or is narrower than a wide vessel."""
    r, c = rows[part].astype(float), cols[part].astype(float)
    nr, nc = (
        hess["across_r"][rows[part], cols[part]],
        hess["across_c"][rows[part], cols[part]],
    )
    flip = np.sign(nr * nr[0] + nc * nc[0])
    nr, nc = nr * flip, nc * flip
    profile = _mean_profile(
        sample_profiles(img, r, c, nr, nc, offsets), offsets, len(part) - 2
    )
    if profile is None:
        return None
    m = profile_measures(profile, offsets * um)
    if not (m and np.isfinite(m["fwhm_um"]) and m["fwhm_um"] >= wide_um):
        return None
    return m, r, c, nr, nc


@_whatever_numpy_reports
def wide_vessel_measures(
    img: np.ndarray, um: float, valid: np.ndarray, wide: dict[str, Any]
) -> dict[str, Any]:
    """The wide vessels of a picture, read on mean profiles over 100 um pieces of their
    centre lines, and the grain of the grey along the centre line over pieces of 240 um
    (at least 16 pixels).

    Medians over the pieces: ``wide_fwhm_um``, ``wide_edge_10_90_um``, ``wide_plateau``,
    ``wide_base``; the narrowest tenth ``wide_fwhm_p10_um``; ``wide_mo_minus_fwhm_um``,
    the width between the steepest points of the enlarged picture less the width at half
    height; ``wide_grain_cv`` and ``wide_grain_r1`` to ``r3``. ``_wide_detail`` holds
    the measures of every piece with its place.
    """
    img = img.astype(float)
    hess = hessian(img, max(2.0, wide["radius_px"]))
    reach_px = 200.0 / um
    offsets = np.arange(-reach_px, reach_px + 1e-6, 0.25)
    piece = max(6, int(round(100.0 / um)))
    grain_piece = max(16, int(round(240.0 / um)))
    results, grains = [], []
    fine = upsample_bicubic(img)
    for rows, cols, inside, run in _centre_line_runs(img.shape, um, valid, wide, piece):
        for start in range(0, len(run) - piece + 1, piece):
            part = run[start : start + piece]
            found = _piece_measures(img, hess, rows, cols, part, offsets, um, wide["wide_um"])
            if found is None:
                continue
            m, r, c, nr, nc = found
            # the same piece as Mo et al. read it: enlarged, peak and trough of the derivative
            cross = sample_profiles(
                fine,
                (r + 0.5) * MO_FACTOR - 0.5,
                (c + 0.5) * MO_FACTOR - 0.5,
                nr,
                nc,
                offsets * MO_FACTOR,
            )
            mean_cross = _mean_profile(cross, offsets, piece - 2)
            if mean_cross is not None:
                m["mo_width_um"] = (
                    steepest_width(
                        ndimage.gaussian_filter1d(mean_cross, 1.0),
                        offsets,
                        reach=(0.5 * m["fwhm_um"] + 25.0) / um,
                    )
                    * um
                )
            m["row"], m["col"] = float(r[len(r) // 2]), float(c[len(c) // 2])
            results.append(m)
        if len(run) >= grain_piece:
            deep_inside = inside[run] > wide["radius_px"] + 0.5
            keep = run[deep_inside] if deep_inside.sum() >= grain_piece else run
            for start in range(0, len(keep) - grain_piece + 1, grain_piece):
                part = keep[start : start + grain_piece]
                if np.all(np.diff(part) == 1):
                    grains.append(series_grain(img[rows[part], cols[part]]))
    out: dict[str, Any] = {"wide_pieces": len(results), "wide_grain_pieces": len(grains)}
    if results:
        for key in ("fwhm_um", "edge_10_90_um", "plateau"):
            values = np.array([m[key] for m in results], dtype=float)
            values = values[np.isfinite(values)]
            if values.size:
                out[f"wide_{key}"] = float(np.median(values))
        out["wide_fwhm_p10_um"] = float(np.percentile([m["fwhm_um"] for m in results], 10))
        out["wide_base"] = float(
            np.median([0.5 * (m["base_left"] + m["base_right"]) for m in results])
        )
        mo = np.array([m.get("mo_width_um", np.nan) for m in results], dtype=float)
        if np.isfinite(mo).any():
            out["wide_mo_minus_fwhm_um"] = float(
                np.nanmedian(mo - np.array([m["fwhm_um"] for m in results]))
            )
    out["_wide_detail"] = results
    if grains:
        for key in ("cv", "r1", "r2", "r3"):
            values = np.array([g[key] for g in grains], dtype=float)
            with _nan_of_nothing():
                out[f"wide_grain_{key}"] = float(np.nanmedian(values))
    return out


@_whatever_numpy_reports
def wide_vessel_pieces(
    img: np.ndarray, um: float, valid: np.ndarray
) -> list[tuple[float, float, float]]:
    """Every 100 um piece of the wide vessels of a picture as (width at half height in um,
    plateau over the V of the picture, distance from the centre of the picture in mm)."""
    wide = wide_vessels(img, um, valid)
    if wide is None:
        return []
    img = img.astype(float)
    hess = hessian(img, max(2.0, wide["radius_px"]))
    reach_px = 200.0 / um
    offsets = np.arange(-reach_px, reach_px + 1e-6, 0.25)
    piece = max(6, int(round(100.0 / um)))
    h, w = img.shape
    out = []
    for rows, cols, _, run in _centre_line_runs(img.shape, um, valid, wide, piece):
        for start in range(0, len(run) - piece + 1, piece):
            part = run[start : start + piece]
            found = _piece_measures(img, hess, rows, cols, part, offsets, um, wide["wide_um"])
            if found is None or not np.isfinite(found[0]["plateau"]):
                continue
            m, r, c = found[:3]
            place = np.hypot(r.mean() - (h - 1) / 2, c.mean() - (w - 1) / 2) * um / 1000.0
            out.append((m["fwhm_um"], m["plateau"] / wide["V"], place))
    return out


@_whatever_numpy_reports
def width_slope(pieces: Sequence[tuple[float, float, float]]) -> dict[str, float] | None:
    """The plateau of wide vessels against their width, over the pieces of the pictures of
    a set: the slope of the plateau over V per 10 um of width at half height
    (``slope_per_10um``), its bootstrap standard error (``se``), the number of
    ``pieces`` and their ``median_width_um``. None of fewer than 30 pieces."""
    if len(pieces) < 30:
        return None
    w, q, _ = (np.array(v) for v in zip(*pieces))
    slope = np.polyfit(w, q, 1)[0]
    rng = np.random.default_rng(0)
    boot = [
        np.polyfit(w[i], q[i], 1)[0]
        for i in (rng.integers(0, len(w), len(w)) for _ in range(200))
    ]
    return {
        "pieces": int(len(w)),
        "slope_per_10um": float(10 * slope),
        "se": float(10 * np.std(boot)),
        "median_width_um": float(np.median(w)),
    }


# ----------------------------------------------------------------------------
# thin vessels
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def ridge_map(
    img: np.ndarray,
    valid: np.ndarray,
    v: float,
    exclude: np.ndarray,
    hess: dict[str, np.ndarray] | None = None,
) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """The centre lines of the thin bright lines of a picture, one pixel wide, outside
    ``exclude``; and the second derivatives at one pixel that they were found with."""
    img = img.astype(float)
    hess = hessian(img, 1.0) if hess is None else hess
    smooth = ndimage.gaussian_filter(img, 1.0)
    rr, cc = np.indices(img.shape, dtype=float)
    ahead = ndimage.map_coordinates(
        smooth, [rr + hess["across_r"], cc + hess["across_c"]], order=1, mode="nearest"
    )
    behind = ndimage.map_coordinates(
        smooth, [rr - hess["across_r"], cc - hess["across_c"]], order=1, mode="nearest"
    )
    ridge = (
        (hess["low"] < -RIDGE_CURVATURE * v)
        & (np.abs(hess["high"]) < 0.5 * np.abs(hess["low"]))
        & (smooth >= ahead)
        & (smooth >= behind)
    )
    ridge &= valid & ~exclude
    return skeletonize(ridge), hess


@_whatever_numpy_reports
def line_profile_measures(
    profile: np.ndarray, t_px: np.ndarray, um: float
) -> dict[str, float]:
    """A mean profile across a thin line centred near t = 0: its ``peak``, the ``gap`` (the
    mean of the minima within 60 um on the two sides), the width at half height between
    peak and gap, each side with its own gap (``fwhm_um``), the width between the
    steepest points (``derivative_um``), the ``contrast`` (peak - gap) / peak, and how
    far the gaps lie from each other, halved (``gap_reach_um``). Empty where the line
    does not stand above both gaps."""
    near = np.abs(t_px) <= 0.75
    peak_index = int(np.nonzero(near)[0][np.argmax(profile[near])])
    peak = float(profile[peak_index])
    reach = min(60.0 / um, float(t_px[-1]))
    left = (t_px < t_px[peak_index] - 0.99) & (t_px >= t_px[peak_index] - reach)
    right = (t_px > t_px[peak_index] + 0.99) & (t_px <= t_px[peak_index] + reach)
    if left.sum() < 2 or right.sum() < 2:
        return {}
    li = int(np.nonzero(left)[0][np.argmin(profile[left])])
    ri = int(np.nonzero(right)[0][np.argmin(profile[right])])
    gap_left, gap_right = float(profile[li]), float(profile[ri])
    if peak <= max(gap_left, gap_right):
        return {}
    half_left = crossing(profile, t_px, peak_index, -1, 0.5 * (peak + gap_left))
    half_right = crossing(profile, t_px, peak_index, 1, 0.5 * (peak + gap_right))
    slope = np.gradient(ndimage.uniform_filter1d(profile, 3), t_px)
    rise = int(li + np.argmax(slope[li : peak_index + 1]))
    fall = int(peak_index + np.argmin(slope[peak_index : ri + 1]))
    steepest = (
        t_px[fall]
        + extremum_offset(slope, fall) * (t_px[1] - t_px[0])
        - t_px[rise]
        - extremum_offset(slope, rise) * (t_px[1] - t_px[0])
    )
    gap = 0.5 * (gap_left + gap_right)
    return {
        "peak": peak,
        "gap": gap,
        "fwhm_um": float((half_right - half_left) * um),
        "derivative_um": float(steepest * um),
        "contrast": float((peak - gap) / peak),
        "gap_reach_um": float(0.5 * (t_px[ri] - t_px[li]) * um),
    }


@_whatever_numpy_reports
def thin_vessel_measures(
    img: np.ndarray, um: float, valid: np.ndarray, v: float, exclude: np.ndarray
) -> dict[str, Any]:
    """The ridges of thin vessels in a picture: their brightness, their width, the contrast
    with the gap beside them and how the grey varies along their course (beading).

    Medians over the ridges, given where at least five were read: brightness over ``v``
    with its dimmest and brightest tenth, widths at half height, between the steepest
    points and as Mo et al. read them on the enlarged picture, contrast, gap over ``v``,
    the CV and the autocorrelation at one pixel along a ridge. ``_ridge_detail`` holds
    every ridge with its place.
    """
    img = img.astype(float)
    ridge, hess = ridge_map(img, valid, v, exclude)
    least = max(5, int(round(RIDGE_LENGTH_UM / um)))
    paths = trace_paths(ridge, least=least)
    offsets = np.arange(-6.0, 6.0 + 1e-6, 0.25)
    grow = ndimage.gaussian_filter(img, 1.0, order=(1, 0))
    gcol = ndimage.gaussian_filter(img, 1.0, order=(0, 1))
    area_mm2 = float((valid & ~exclude).sum() * um * um * 1e-6)
    fine = upsample_bicubic(img)
    fine_offsets = np.arange(-4.0, 4.0 + 1e-6, 1.0 / MO_FACTOR)
    bright, lengths, cvs, r1s = [], [], [], []
    widths, derivs, contrasts, gaps, mo_widths = [], [], [], [], []
    detail = []
    for path in paths:
        rows, cols = path[:, 0], path[:, 1]
        values = img[rows, cols]
        bright.append(float(values.mean()))
        lengths.append(len(path))
        if len(path) >= max(8, least):
            g = series_grain(values)
            cvs.append(g["cv"])
            r1s.append(g["r1"])
        nr, nc = hess["across_r"][rows, cols], hess["across_c"][rows, cols]
        # the place of the ridge across the line: where the first derivative across it vanishes
        first = grow[rows, cols] * nr + gcol[rows, cols] * nc
        shift = np.clip(-first / np.minimum(hess["low"][rows, cols], -1e-9), -0.5, 0.5)
        flip = np.sign(nr * nr[0] + nc * nc[0])
        flip[flip == 0] = 1.0
        profiles = sample_profiles(
            img, rows + shift * nr, cols + shift * nc, nr * flip, nc * flip, offsets
        )
        m = line_profile_measures(profiles.mean(axis=0), offsets, um)
        if m and np.isfinite(m["fwhm_um"]):
            widths.append(m["fwhm_um"])
            derivs.append(m["derivative_um"])
            contrasts.append(m["contrast"])
            gaps.append(m["gap"])
            # the same cross-section as Mo et al. read it, on the enlarged picture
            fr = (rows + shift * nr + 0.5) * MO_FACTOR - 0.5
            fc = (cols + shift * nc + 0.5) * MO_FACTOR - 0.5
            cross = sample_profiles(
                fine, fr, fc, nr * flip, nc * flip, fine_offsets * MO_FACTOR
            ).mean(axis=0)
            mo = steepest_width(cross, fine_offsets, reach=m["gap_reach_um"] / um) * um
            if np.isfinite(mo):
                mo_widths.append(mo)
            middle = len(path) // 2
            detail.append(
                {
                    "row": float(rows[middle]),
                    "col": float(cols[middle]),
                    "length_px": len(path),
                    "brightness": float(values.mean()),
                    "fwhm_um": m["fwhm_um"],
                    "derivative_um": m["derivative_um"],
                    "mo_width_um": mo,
                    "contrast": m["contrast"],
                }
            )
    out: dict[str, Any] = {
        "ridges": len(paths),
        "ridge_mm_per_mm2": (
            float(sum(lengths) * um * 1e-3 / area_mm2) if area_mm2 > 0 else float("nan")
        ),
    }
    if len(bright) >= 5:
        b = np.array(bright) / v
        out.update(
            {
                "ridge_brightness_rel": float(np.median(b)),
                "ridge_brightness_p10_rel": float(np.percentile(b, 10)),
                "ridge_brightness_p90_rel": float(np.percentile(b, 90)),
                "ridge_brightness_grey": float(np.median(bright)),
            }
        )
    if len(widths) >= 5:
        out.update(
            {
                "ridge_fwhm_um": float(np.median(widths)),
                "ridge_fwhm_p10_um": float(np.percentile(widths, 10)),
                "ridge_derivative_um": float(np.median(derivs)),
                "ridge_contrast": float(np.median(contrasts)),
                "ridge_gap_rel": float(np.median(gaps) / v),
            }
        )
    if len(mo_widths) >= 5:
        out.update(
            {
                "ridge_mo_width_um": float(np.median(mo_widths)),
                "ridge_mo_width_p05_um": float(np.percentile(mo_widths, 5)),
                "ridge_mo_width_min_um": float(np.min(mo_widths)),
                "ridge_mo_width_sd_um": float(np.std(mo_widths)),
            }
        )
    if len(cvs) >= 5:
        with _nan_of_nothing():
            out.update(
                {
                    "ridge_beading_cv": float(np.median(cvs)),
                    "ridge_beading_r1": float(np.nanmedian(r1s)),
                }
            )
    out["_ridge_detail"] = detail
    return out


# ----------------------------------------------------------------------------
# texture
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def autocorrelation(
    img: np.ndarray, region: np.ndarray, lags: Sequence[int] = (1, 2, 3)
) -> dict[str, float]:
    """Autocorrelation of the grey inside ``region`` along rows (``x1``, ``x2``, ...: a
    shift along x) and along columns (``y1``, ...); mean and variance are those of the
    region. Empty for a region of fewer than 50 pixels or of one grey level."""
    g = img.astype(float)
    inside = g[region]
    if inside.size < 50 or inside.std() == 0:
        return {}
    mean, var = inside.mean(), inside.var()
    d = np.where(region, g - mean, 0.0)
    out = {}
    for lag in lags:
        both = region[:, :-lag] & region[:, lag:]
        out[f"x{lag}"] = (
            float((d[:, :-lag] * d[:, lag:])[both].mean() / var)
            if both.sum() > 30
            else float("nan")
        )
        both = region[:-lag, :] & region[lag:, :]
        out[f"y{lag}"] = (
            float((d[:-lag, :] * d[lag:, :])[both].mean() / var)
            if both.sum() > 30
            else float("nan")
        )
    return out


@_whatever_numpy_reports
def power_spectrum(img: np.ndarray, um: float, valid: np.ndarray) -> dict[str, float]:
    """The radial power spectrum of a picture (pixels outside ``valid`` set to the median,
    the mean taken off, a Hann window): the share of the power in rings of spatial
    frequency (``band_<from>_<to>``, cycles per mm, up to the Nyquist frequency), its
    centroid, and the power at high frequency across rows over that along rows, which
    line structure along the fast axis raises."""
    g = img.astype(float).copy()
    g[~valid] = np.median(g[valid])
    g -= g.mean()
    h, w = g.shape
    g *= np.hanning(h)[:, None] * np.hanning(w)[None, :]
    power = np.abs(np.fft.fft2(g)) ** 2
    fy = np.fft.fftfreq(h, d=um * 1e-3)[:, None]
    fx = np.fft.fftfreq(w, d=um * 1e-3)[None, :]
    radius = np.hypot(fx, fy)
    nyquist = 0.5 / (um * 1e-3)
    power[0, 0] = 0.0
    total = power[radius <= nyquist].sum()
    out = {}
    for lo, hi in zip(SPECTRUM_EDGES[:-1], SPECTRUM_EDGES[1:]):
        if lo >= nyquist:
            break
        ring = (radius >= lo) & (radius < min(hi, nyquist + 1e-9))
        out[f"band_{lo:g}_{hi:g}"] = float(power[ring].sum() / total)
    out["centroid_cyc_per_mm"] = float((power * radius)[radius <= nyquist].sum() / total)
    across_rows = power[(np.abs(fy) > 0.5 * nyquist) & (np.abs(fx) < 0.25 * nyquist)].sum()
    along_rows = power[(np.abs(fx) > 0.5 * nyquist) & (np.abs(fy) < 0.25 * nyquist)].sum()
    out["rows_over_columns_high"] = (
        float(across_rows / along_rows) if along_rows > 0 else float("nan")
    )
    return out


@_whatever_numpy_reports
def line_variance_share(img: np.ndarray, valid: np.ndarray) -> dict[str, float]:
    """The share of the variance of a picture that sits in whole rows, and in whole
    columns: the variance of the row means, after their running median over 9 rows is
    taken off, over the variance of all pixels."""
    g = np.where(valid, img.astype(float), np.nan)
    total = np.nanvar(g)
    out = {}
    for name, axis in (("rows", 1), ("cols", 0)):
        means = np.nanmean(g, axis=axis)
        rest = means - ndimage.median_filter(means, size=9, mode="nearest")
        out[f"{name}_variance_share"] = (
            float(np.var(rest) / total) if total > 0 else float("nan")
        )
    return out


# ----------------------------------------------------------------------------
# two slabs
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def slab_relation(
    sup: np.ndarray,
    deep: np.ndarray,
    um: float,
    valid: np.ndarray,
    wide: dict[str, Any] | None,
    zone: dict[str, Any] | None,
) -> dict[str, float]:
    """A deeper slab against the superficial one of the same scan, whose wide vessels and
    zone are given: the ``correlation`` of the two outside 1.3 inscribed radii of the
    zone, and the copy of the wide superficial vessels in the deeper slab
    (``copy_of_wide_vessels``), with the two grey levels of the deeper slab that it is
    made of (``deep_on_wide``, ``deep_beside_wide``) and the pixels on the vessels."""
    sup, deep = sup.astype(float), deep.astype(float)
    region = valid.copy()
    if zone is not None and zone["ok"]:
        rr, cc = np.indices(sup.shape)
        distance = np.hypot(rr - zone["row"], cc - zone["col"])
        region &= distance > 1.3 * zone["inscribed_radius_um"] / um
    out: dict[str, float] = {}
    if region.sum() > 100:
        a, b = sup[region], deep[region]
        out["correlation"] = (
            float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")
        )
    if wide is not None:
        distance = ndimage.distance_transform_edt(~wide["mask"]) * um
        beside = (distance >= 40.0) & (distance <= 100.0) & valid
        on = wide["core"] & valid
        if on.sum() >= 20 and beside.sum() >= 50:
            own = sup[on].mean() - sup[beside].mean()
            out["copy_of_wide_vessels"] = (
                float((deep[on].mean() - deep[beside].mean()) / own)
                if own > 0
                else float("nan")
            )
            out["deep_on_wide"] = float(deep[on].mean())
            out["deep_beside_wide"] = float(deep[beside].mean())
            out["copy_pixels"] = int(on.sum())
    return out


# ----------------------------------------------------------------------------
# motion lines
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def line_events(
    img: np.ndarray, valid: np.ndarray, v: float, axis: int = 0
) -> dict[str, Any]:
    """The lines along the fast axis that eye motion leaves in a picture. With ``axis`` 0
    the lines are rows, with 1 columns.

    For every line: e, the mean over its pixels of (grey - median of the same pixel in
    the two lines before and the two after), and f, the share of its pixels above that
    median. A bright line has e above both 5 robust SDs of e over the picture and 0.03
    ``v``, with f above 0.65; a dark line is the mirror image. A break, where the scan
    is displaced from one line to the next: the correlation of a line with the next
    falls below the running median of that correlation (13 lines) by more than 6 robust
    SDs and by more than 0.15, and the pairs before and after it do not share at least
    half of the fall. Lines next to each other count as one event, and a break beside a
    bright or dark line is not counted again.

    Gives the numbers of ``bright``, ``dark`` and ``breaks`` and of ``events`` (a bright
    run beside a dark run is one event, so the three kinds can add up to more), the
    lines of each kind, the median excess of the bright lines over ``v``, the median
    correlation of neighbouring lines and the number of pairs below 0.4.
    """
    g = img.astype(float) if axis == 0 else img.astype(float).T
    ok = valid if axis == 0 else valid.T
    g = np.where(ok, g, np.nan)
    n = g.shape[0]
    excess, share, corr = np.full(n, np.nan), np.full(n, np.nan), np.full(n - 1, np.nan)
    filled = np.where(np.isfinite(g), g, np.nanmedian(g))
    for i in range(2, n - 2):
        around = [i - 2, i - 1, i + 1, i + 2]
        beside = np.where(
            np.isfinite(g[around]).all(axis=0), np.median(filled[around], axis=0), np.nan
        )
        d = g[i] - beside
        good = np.isfinite(d)
        if good.sum() > 0.5 * g.shape[1]:
            excess[i] = d[good].mean()
            share[i] = float(np.mean(d[good] > 0))
    for i in range(n - 1):
        good = np.isfinite(g[i]) & np.isfinite(g[i + 1])
        if (
            good.sum() > 0.5 * g.shape[1]
            and g[i][good].std() > 0
            and g[i + 1][good].std() > 0
        ):
            corr[i] = np.corrcoef(g[i][good], g[i + 1][good])[0, 1]
    spread = robust_sd(excess[np.isfinite(excess)])
    level = max(5.0 * spread, 0.03 * v)
    bright = np.nan_to_num(excess, nan=0.0) > level
    bright &= np.nan_to_num(share, nan=0.5) > 0.65
    dark = np.nan_to_num(excess, nan=0.0) < -level
    dark &= np.nan_to_num(share, nan=0.5) < 0.35
    c = corr[np.isfinite(corr)]
    filled = np.nan_to_num(corr, nan=float(np.nanmedian(c)) if c.size else 0.0)
    base = ndimage.median_filter(filled, size=13, mode="nearest")
    drop = base - filled
    limit = max(6.0 * robust_sd(drop), 0.15)
    before = np.r_[filled[0], filled[:-1]] - filled
    after = np.r_[filled[1:], filled[-1]] - filled
    breaks = (drop > limit) & (before > 0.5 * drop) & (after > 0.5 * drop)
    line = bright | dark
    near_line = ndimage.binary_dilation(line, iterations=1)
    lone_break = breaks & ~near_line[:-1] & ~near_line[1:]

    def events(flags: np.ndarray) -> int:
        return int(ndimage.label(flags)[1])

    return {
        "bright": events(bright),
        "dark": events(dark),
        "breaks": events(lone_break),
        "events": events(bright | dark) + events(lone_break),
        "bright_lines": np.nonzero(bright)[0].tolist(),
        "dark_lines": np.nonzero(dark)[0].tolist(),
        "break_lines": np.nonzero(lone_break)[0].tolist(),
        "excess_of_bright_rel": (
            float(np.median(excess[bright]) / v) if bright.any() else float("nan")
        ),
        "neighbour_correlation_median": float(np.nanmedian(c)) if c.size else float("nan"),
        "lines_below_0p4": int(np.sum(c < 0.4)),
    }


def _is_whole(value: Any) -> bool:
    """Whether a value is a whole number, which a truth value is not."""
    return isinstance(value, (int, np.integer)) and not isinstance(value, bool)


@_whatever_numpy_reports
def line_wander(
    img: np.ndarray, apart: Sequence[int] = (1, 2, 3, 4, 5), quarters: int = 4
) -> dict[str, np.ndarray]:
    """How far the rows of a picture lie aside of each other, as far as all of a row has
    it in common: what the eye leaves in the picture of a scan with one volume, whose
    B-scans are the rows, when it moves a little from every B-scan to the next.

    For every distance k of ``apart`` each row is held against the mean of the two rows k
    above and k below it. The displacement along the rows and across them that explains
    the difference best is read, by least squares from the slopes of the picture, in each
    of the ``quarters`` of the row by itself: so many parts of one width, without the two
    pixels at either end of each. A vessel that bends has such a displacement as well, but
    the parts hold separate tissue, and only a row that was read elsewhere is displaced in
    all of them. What comes back is what they have in common: the mean covariance of two
    parts over the rows, as its root, with the mean of every part taken off and with what
    lies beyond three robust SDs held there.

    Gives ``along_px``, the displacement along the rows, and ``across_px``, that across
    them, each with a number for every distance of ``apart``, in its order, in pixels,
    root mean square. A covariance below 0 gives a number below 0, the root of its size
    with that sign. A scan without motion gives numbers near 0, of either sign. On
    pictures of 3 mm of eyes of the model, as they are exported, a single such scan lay
    within 0.12 pixels of it, and the mean over four scans of a field within 0.07 for rows
    one and two apart and within 0.1 for rows up to five apart: the number of one picture
    says nothing below 0.13. A walk of the eye by steps of s pixels, root mean square along
    an axis, gives for rows next to each other about 0.7 s along the rows and up to 1.1 s
    across them, where the slopes are those of a picture smoothed over 0.7 pixels, less
    what the beam evens out from row to row. For rows further apart the number stays
    behind that of the walk, because their vessels are no longer the same but for a
    displacement: it is to be held against that of another picture and says no step by
    itself.

    The check is the other axis of the picture: turned (``img.T``), its columns take the
    place of the rows, and no movement between two B-scans displaces a whole column
    against its neighbours. They have nothing in common in the picture of such a scan,
    however far the rows wander. A picture that is merged from two volumes with crossed
    fast axes has about half of the wander of either volume in its rows and half in its
    columns.

    ``ValueError`` names what is no 2-D array of numbers, a distance that is no whole
    number above 0 or for which fewer than two rows have both their neighbours, and a
    number of parts below two or with parts of fewer than eight pixels.
    """
    picture, _ = _checked_picture(img, 1.0, None)
    rows, columns = picture.shape
    distances = list(apart) if isinstance(apart, (Sequence, np.ndarray)) else []
    if not distances or not all(
        _is_whole(k) and 1 <= k <= (rows - 2) // 2 for k in distances
    ):
        raise ValueError(
            "The rows of a picture are held against those some rows above and below them "
            f"(apart): one whole number or more, each from 1 to {(rows - 2) // 2} in a "
            f"picture of {rows} rows; got {apart!r}."
        )
    if not _is_whole(quarters) or not 2 <= quarters <= columns // 8:
        raise ValueError(
            "The parts of a row whose displacements are compared (quarters) are a whole "
            f"number from 2 up, of at least eight pixels each; got {quarters!r} for rows of "
            f"{columns} pixels."
        )
    width = columns // quarters
    down = ndimage.gaussian_filter1d(picture, 0.7, axis=0, order=1)
    found = np.zeros((2, len(distances)))
    for number, k in enumerate(distances):
        mean = 0.5 * (picture[: -2 * k] + picture[2 * k :])
        rest = picture[k:-k] - mean
        slopes = np.gradient(mean, axis=1), down[k:-k]
        aside = np.zeros((2, quarters, rows - 2 * k))
        for quarter in range(quarters):
            part = slice(quarter * width + 2, (quarter + 1) * width - 2)
            x, y = (slope[:, part] for slope in slopes)
            xx, yy, xy = (x * x).sum(axis=1), (y * y).sum(axis=1), (x * y).sum(axis=1)
            rx, ry = (rest[:, part] * x).sum(axis=1), (rest[:, part] * y).sum(axis=1)
            size = xx * yy - xy * xy + 1e-6
            aside[0, quarter] = -(yy * rx - xy * ry) / size
            aside[1, quarter] = -(xx * ry - xy * rx) / size
        for axis, of_parts in enumerate(aside):
            of_parts = of_parts - of_parts.mean(axis=1, keepdims=True)
            most = 3.0 * 1.48 * np.median(np.abs(of_parts))
            shared = np.cov(np.clip(of_parts, -most, most))
            common = shared[~np.eye(quarters, dtype=bool)].mean()
            found[axis, number] = np.sign(common) * np.sqrt(np.abs(common))
    return {"along_px": found[0], "across_px": found[1]}


# ----------------------------------------------------------------------------
# one picture, one scan
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def measure_picture(
    img: np.ndarray,
    um: float,
    valid: np.ndarray | None = None,
    reference: dict[str, Any] | None = None,
    region_only: bool = False,
) -> dict[str, Any]:
    """Everything that one picture gives: the numbers of ``QUANTITIES``, and under
    ``_aux`` the arrays and lists they were read from (``wide``, ``zone``, ``mask``,
    ``V``, ``ridge_detail``, ``wide_detail``, and the line events of rows and columns).

    ``reference`` holds the ``V`` and the ``zone`` of the superficial picture of the same
    scan and is given for a deeper slab, whose brightness is a share of that V, whose
    background is read in that zone, and whose wide vessels are not measured.
    ``region_only`` is for a small cut-out without a zone and without wide vessels: V is
    then the 99.5th percentile of the lightly smoothed cut-out.

    ``ValueError`` is raised for a picture that is no 2-D array of numbers, for a size
    of a pixel that is not above 0 and for a mask of another shape than the picture.
    """
    img, valid = _checked_picture(img, um, valid)
    out: dict[str, Any] = {"um": um, "pixels": int(img.shape[0])}
    aux: dict[str, Any] = {}
    wide = None if region_only else wide_vessels(img, um, valid)
    own_v = wide["V"] if wide is not None else float("nan")
    out["V_own"] = own_v
    out["wide_core_pixels"] = int(wide["core"].sum()) if wide is not None else 0
    if reference is not None:
        v = reference["V"]
    elif region_only or wide is None:
        v = float(np.percentile(ndimage.gaussian_filter(img, WIDE_SMOOTH_PX)[valid], 99.5))
    else:
        v = own_v
    out["V"] = v
    mask = vessel_mask(img, valid, v)
    if region_only:
        zone = None
    else:
        zone = avascular_zone(mask, um, valid)
        out.update(
            {
                "zone_inscribed_radius_um": zone["inscribed_radius_um"],
                "zone_area_mm2": zone["area_mm2"],
                "zone_ok": zone["ok"],
                "zone_row": zone["row"],
                "zone_col": zone["col"],
            }
        )
    out.update({"grey_" + k: val for k, val in grey_levels(img, valid, v).items()})
    stats_zone = zone
    if reference is not None and reference.get("zone") is not None:
        stats_zone = reference["zone"]
    if stats_zone is not None and stats_zone["ok"]:
        out.update(zone_levels(img, stats_zone["inner"], v))
        for k, val in autocorrelation(img, stats_zone["inner"]).items():
            out[f"zone_acf_{k}"] = val
        out.update(ring_levels(img, zone_ring(stats_zone, um, valid)))
    for k, val in autocorrelation(img, valid).items():
        out[f"acf_{k}"] = val
    out.update({"spectrum_" + k: val for k, val in power_spectrum(img, um, valid).items()})
    out.update(line_variance_share(img, valid))
    out.update(density_measures(mask, um, valid, zone))
    if wide is not None and reference is None:
        out.update(wide_vessel_measures(img, um, valid, wide))
    exclude = np.zeros(img.shape, dtype=bool)
    border = 4
    exclude[:border] = exclude[-border:] = True
    exclude[:, :border] = exclude[:, -border:] = True
    if wide is not None:
        exclude |= ndimage.distance_transform_edt(~wide["mask"]) * um < 30.0
    if zone is not None and zone["ok"]:
        exclude |= ndimage.binary_dilation(
            zone["region"], iterations=max(1, int(round(20.0 / um)))
        )
    out.update(thin_vessel_measures(img, um, valid, v, exclude))
    for name, axis in (("rows", 0), ("cols", 1)):
        e = line_events(img, valid, v, axis)
        out.update(
            {f"lines_{name}_{k}": val for k, val in e.items() if not isinstance(val, list)}
        )
        aux[f"lines_{name}"] = e
    aux.update(
        {
            "wide": wide,
            "zone": zone,
            "mask": mask,
            "V": v,
            "ridge_detail": out.pop("_ridge_detail", []),
            "wide_detail": out.pop("_wide_detail", []),
        }
    )
    out["_aux"] = aux
    return out


@_whatever_numpy_reports
def flat(result: dict[str, Any]) -> dict[str, Any]:
    """The numbers of a result as plain Python values, without the entries whose names
    begin with an underscore."""
    out = {}
    for k, v in result.items():
        if k.startswith("_"):
            continue
        if isinstance(v, (np.floating, np.integer)):
            v = v.item()
        if isinstance(v, np.bool_):
            v = bool(v)
        out[k] = v
    return out


@_whatever_numpy_reports
def measure_scan(
    pictures: Mapping[str, np.ndarray], um: float, valid: np.ndarray | None = None
) -> dict[str, dict[str, Any]]:
    """The measurements of the slabs of one scan, slab by slab, as plain numbers.

    The superficial picture is measured first; every other slab takes its plateau V and
    its zone and gets, under names that begin with ``pair_``, its relation to the
    superficial picture (:func:`slab_relation`). All slabs share the mask ``valid``.

    ``ValueError`` is raised for what is no dict of pictures by the names of their
    slabs, for a scan without the picture of the slab ``"superficial"``, for slabs of
    several shapes, and for what :func:`measure_picture` refuses.
    """
    if not isinstance(pictures, Mapping) or SUPERFICIAL not in pictures:
        slabs = list(pictures) if isinstance(pictures, Mapping) else type(pictures).__name__
        raise ValueError(
            "The pictures of a scan are a dict of pictures by the names of their slabs, "
            f"with the slab {SUPERFICIAL!r}, whose plateau and zone the others take; got "
            f"{slabs}."
        )
    sup = pictures[SUPERFICIAL]
    checked, valid = _checked_picture(sup, um, valid, "The superficial picture")
    for slab, img in pictures.items():
        if np.shape(img) != checked.shape:
            raise ValueError(
                "The pictures of a scan have one shape; the superficial picture has "
                f"{checked.shape} and the picture of the slab {slab!r} {np.shape(img)}."
            )
    first = measure_picture(sup, um, valid)
    aux = first["_aux"]
    out = {SUPERFICIAL: flat(first)}
    reference = {"V": first["V"], "zone": aux["zone"]}
    for slab, img in pictures.items():
        if slab == SUPERFICIAL:
            continue
        result = measure_picture(img, um, valid, reference=reference)
        relation = slab_relation(sup, img, um, valid, aux["wide"], aux["zone"])
        entry = flat(result)
        entry.update({"pair_" + k: v for k, v in relation.items()})
        out[slab] = entry
    return out


@_whatever_numpy_reports
def region_tiles(img: np.ndarray, row: int, col: int) -> dict[str, np.ndarray]:
    """Five cut-outs of 91 x 91 pixels as in the set of Giarratano et al.: one on the point
    (row, col), which is the zone, and four that share a row or a column of pixels with
    it. A cut-out that would leave the picture is left out."""
    half = REGION_PX // 2
    out = {}
    for name, dr, dc in (
        ("fovea", 0, 0),
        ("up", -(REGION_PX - 1), 0),
        ("down", REGION_PX - 1, 0),
        ("left", 0, -(REGION_PX - 1)),
        ("right", 0, REGION_PX - 1),
    ):
        r0, c0 = row + dr - half, col + dc - half
        if r0 < 0 or c0 < 0 or r0 + REGION_PX > img.shape[0] or c0 + REGION_PX > img.shape[1]:
            continue
        out[name] = img[r0 : r0 + REGION_PX, c0 : c0 + REGION_PX]
    return out


@_whatever_numpy_reports
def measure_regions(
    img: np.ndarray, um: float, row: int, col: int
) -> dict[str, dict[str, Any]]:
    """The measurements of the cut-outs of :func:`region_tiles`, each as a small picture
    without zone and without wide vessels. Whoever calls gives the point, by one rule for
    real and rendered pictures, such as the centre of the zone that
    :func:`measure_picture` found (``zone_row``, ``zone_col``)."""
    return {
        name: flat(measure_picture(tile, um, None, region_only=True))
        for name, tile in region_tiles(img, row, col).items()
    }


# ----------------------------------------------------------------------------
# what the numbers are
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Quantity:
    """What one number of a measured picture is: its unit and its meaning."""

    unit: str
    meaning: str


def _quantities() -> dict[str, Quantity]:
    """Every number that :func:`measure_scan` gives for a slab, by its name."""
    rows: list[tuple[str, str, str]] = [
        ("um", "um", "size of a pixel"),
        ("pixels", "px", "rows of the picture"),
        (
            "V",
            "grey",
            "the plateau that brightness is a share of: that of the wide vessels of the "
            "superficial picture of the scan; of a cut-out its 99.5th percentile",
        ),
        ("V_own", "grey", "plateau of the wide vessels of this picture; NaN if it has none"),
        ("wide_core_pixels", "px", "pixels in the cores of the wide vessels of this picture"),
        ("zone_ok", "true or false", "whether the fixed rule finds an avascular zone"),
        ("zone_row", "px", "row of the centre of the zone"),
        ("zone_col", "px", "column of the centre of the zone"),
        ("zone_inscribed_radius_um", "um", "distance from that centre to the nearest vessel"),
        ("zone_area_mm2", "mm2", "area of the zone by the fixed rule; NaN if none is found"),
        (
            "zone_pixels",
            "px",
            "pixels in which the background of the zone is read: within 0.6 inscribed radii "
            "of the centre of the zone of the superficial picture",
        ),
        ("zone_mean", "grey", "mean grey of the background of the zone"),
        ("zone_sd", "grey", "SD of the same"),
        ("zone_median", "grey", "median of the same"),
        ("zone_p95", "grey", "95th percentile of the same"),
        (
            "zone_black_share",
            "share of pixels",
            "pixels of the background of the zone at grey 0",
        ),
        ("zone_skewness", "", "third moment of the background of the zone over its SD cubed"),
        ("zone_mean_rel", "V", "mean grey of the background of the zone"),
        ("zone_sd_rel", "V", "SD of the same"),
        ("zone_p95_rel", "V", "95th percentile of the same"),
        ("ring_pixels", "px", "pixels between one and two inscribed radii of the zone"),
        ("ring_black_share", "share of pixels", "pixels of that ring at grey 0"),
        ("grey_mean", "grey", "mean grey of the picture"),
        ("grey_sd", "grey", "SD of the grey of the picture"),
        ("grey_black_share", "share of pixels", "pixels at grey 0"),
        ("grey_saturated_share", "share of pixels", "pixels at grey 255"),
        ("grey_levels_used", "levels", "grey levels that the picture holds"),
        ("grey_mean_rel", "V", "mean grey of the picture"),
        (
            "spectrum_centroid_cyc_per_mm",
            "cycles/mm",
            "centroid of the radial power spectrum",
        ),
        (
            "spectrum_rows_over_columns_high",
            "ratio",
            "power at high frequency across rows over that along rows",
        ),
        ("rows_variance_share", "share of variance", "variance that sits in whole rows"),
        ("cols_variance_share", "share of variance", "variance that sits in whole columns"),
        ("density", "share of pixels", "vessel pixels by the fixed rule"),
        ("skeleton_mm_per_mm2", "mm/mm2", "length of the skeleton of that mask per area"),
        (
            "gap_distance_mean_um",
            "um",
            "distance of background pixels to the nearest vessel of that mask, mean",
        ),
        ("gap_distance_median_um", "um", "the same, median"),
        ("gap_distance_p90_um", "um", "the same, 90th percentile"),
        ("wide_pieces", "pieces", "100 um pieces of wide vessels that were read"),
        ("wide_grain_pieces", "pieces", "240 um pieces of their centre lines that were read"),
        ("wide_fwhm_um", "um", "wide vessels: width at half height, median over the pieces"),
        ("wide_fwhm_p10_um", "um", "the same, narrowest tenth of the pieces"),
        ("wide_edge_10_90_um", "um", "wide vessels: width of the edge from 10 to 90 %"),
        ("wide_plateau", "grey", "wide vessels: plateau of the mean profiles"),
        ("wide_base", "grey", "wide vessels: grey beside them, 25 to 60 um outside"),
        (
            "wide_mo_minus_fwhm_um",
            "um",
            "wide vessels: width between the steepest points of the enlarged picture less "
            "the width at half height",
        ),
        ("wide_grain_cv", "", "grain of wide vessels: CV of the grey along the centre line"),
        ("ridges", "ridges", "capillary ridges that were found"),
        ("ridge_mm_per_mm2", "mm/mm2", "length of the capillary ridges per area"),
        ("ridge_brightness_rel", "V", "capillary ridges: brightness, median over the ridges"),
        ("ridge_brightness_p10_rel", "V", "the same, dimmest tenth of the ridges"),
        ("ridge_brightness_p90_rel", "V", "the same, brightest tenth"),
        ("ridge_brightness_grey", "grey", "capillary ridges: brightness, median"),
        ("ridge_fwhm_um", "um", "capillary ridges: width at half height, median"),
        ("ridge_fwhm_p10_um", "um", "the same, narrowest tenth"),
        ("ridge_derivative_um", "um", "capillary ridges: width between the steepest points"),
        ("ridge_contrast", "", "capillary ridges: (ridge - gap) / ridge"),
        ("ridge_gap_rel", "V", "the gap beside a ridge: darkest value within 60 um of it"),
        (
            "ridge_mo_width_um",
            "um",
            "capillary ridges: width between the steepest points of the enlarged picture, "
            "as Mo et al. 2016 read exports; median",
        ),
        ("ridge_mo_width_p05_um", "um", "the same, 5th percentile of the ridges"),
        ("ridge_mo_width_min_um", "um", "the same, smallest"),
        ("ridge_mo_width_sd_um", "um", "the same, SD over the ridges"),
        ("ridge_beading_cv", "", "beading: CV of the grey along a ridge, median"),
        ("ridge_beading_r1", "correlation", "beading: autocorrelation at 1 px along a ridge"),
        (
            "pair_correlation",
            "correlation",
            "of this slab with the superficial picture, outside the zone",
        ),
        (
            "pair_copy_of_wide_vessels",
            "ratio",
            "copy of the wide superficial vessels in this slab over their own contrast",
        ),
        (
            "pair_deep_on_wide",
            "grey",
            "this slab on the cores of the wide superficial vessels",
        ),
        ("pair_deep_beside_wide", "grey", "this slab 40 to 100 um beside those vessels"),
        ("pair_copy_pixels", "px", "pixels of those cores"),
    ]
    for q in (1, 5, 10, 25, 50, 75, 90, 95, 99):
        rows.append((f"grey_p{q:02d}", "grey", f"percentile {q} of the grey of the picture"))
    for q in (5, 25, 50, 75, 95):
        rows.append((f"grey_p{q:02d}_rel", "V", f"percentile {q} of the grey of the picture"))
    for lag in (1, 2, 3):
        rows.append(
            (f"wide_grain_r{lag}", "correlation", f"grain: autocorrelation at {lag} px")
        )
        for axis, along in (("x", "rows"), ("y", "columns")):
            meaning = f"autocorrelation at {lag} px along {along}"
            rows.append((f"acf_{axis}{lag}", "correlation", f"whole picture: {meaning}"))
            rows.append(
                (f"zone_acf_{axis}{lag}", "correlation", f"background of the zone: {meaning}")
            )
    for lo, hi in zip(SPECTRUM_EDGES[:-1], SPECTRUM_EDGES[1:]):
        rows.append(
            (
                f"spectrum_band_{lo:g}_{hi:g}",
                "share of power",
                f"power from {lo:g} to {hi:g} cycles/mm, where the picture resolves them",
            )
        )
    for lines, name in (("rows", "rows"), ("cols", "columns")):
        rows += [
            (f"lines_{lines}_events", "per picture", f"line events along {name}"),
            (f"lines_{lines}_bright", "per picture", f"runs of bright lines along {name}"),
            (f"lines_{lines}_dark", "per picture", f"runs of dark lines along {name}"),
            (f"lines_{lines}_breaks", "per picture", f"lone breaks between {name}"),
            (
                f"lines_{lines}_excess_of_bright_rel",
                "V",
                f"median excess of the bright lines along {name} over their neighbours",
            ),
            (
                f"lines_{lines}_neighbour_correlation_median",
                "correlation",
                f"median correlation of neighbouring {name}",
            ),
            (
                f"lines_{lines}_lines_below_0p4",
                "pairs",
                f"pairs of neighbouring {name} with a correlation below 0.4",
            ),
        ]
    return {name: Quantity(unit, meaning) for name, unit, meaning in rows}


QUANTITIES: dict[str, Quantity] = _quantities()

# The counts of events in a picture. Over the pictures of a set such a number is a rate:
# its centre is the mean, and it is compared by the standard error of a difference.
RATES: frozenset[str] = frozenset(
    f"lines_{lines}_{kind}"
    for lines in ("rows", "cols")
    for kind in ("events", "bright", "dark", "breaks")
)


# ----------------------------------------------------------------------------
# tolerance
# ----------------------------------------------------------------------------
# A rendered median is compared with a real one over the pictures of at least this many eyes.
LEAST_EYES = 8


@_whatever_numpy_reports
def picture_values(rows: Sequence[Mapping[str, Any]], key: str) -> np.ndarray:
    """The finite values of one quantity over the measured pictures of a set; a truth
    value counts as 0 or 1."""
    out = []
    for row in rows:
        value = row.get(key)
        if isinstance(value, bool):
            value = float(value)
        if value is not None and isinstance(value, (int, float)) and np.isfinite(value):
            out.append(float(value))
    return np.array(out)


@_whatever_numpy_reports
def spread(values: Sequence[float], rate: bool = False) -> dict[str, float]:
    """How the pictures of a set differ in one quantity: their number ``n``, the
    ``centre`` (the median; the mean of a rate), the quartiles ``q25`` and ``q75``, the
    robust SD ``sd`` (quartile range / 1.349; the plain SD for a rate and where the
    quartiles coincide), ``min`` and ``max``. Only ``n``, 0, of no finite value."""
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return {"n": 0}
    q25, q75 = np.percentile(v, [25, 75])
    sd = float((q75 - q25) / 1.349)
    if rate or sd == 0:
        sd = float(v.std())
    return {
        "n": int(v.size),
        "centre": float(v.mean()) if rate else float(np.median(v)),
        "q25": float(q25),
        "q75": float(q75),
        "sd": sd,
        "min": float(v.min()),
        "max": float(v.max()),
    }


@_whatever_numpy_reports
def near(value: float, target: Mapping[str, float]) -> bool:
    """Whether a rendered median is near the pictures it is held against, the real ones of
    a set, whose :func:`spread` is the ``target``: within two of their robust SDs or
    within 10 % of their median, which is two robust SDs where an SD is taken to be at
    least 5 % of the median. The rule is meant for the median over the rendered pictures
    of at least ``LEAST_EYES`` eyes. A target that is no spread of a set raises
    ``ValueError``."""
    if not isinstance(target, Mapping) or (
        target.get("n", 0) and not {"centre", "sd"} <= set(target)
    ):
        raise ValueError(
            "The target of a comparison is the spread of the real pictures of a set "
            f"(octa_measures.spread), with its 'centre' and its 'sd'; got {target!r}."
        )
    if not np.isfinite(value) or target.get("n", 0) == 0:
        return False
    difference = abs(value - target["centre"])
    return bool(
        difference <= 2.0 * target["sd"] or difference <= 0.10 * abs(target["centre"])
    )


@_whatever_numpy_reports
def distance(value: float, target: Mapping[str, float]) -> float:
    """How far a rendered median lies from the median of the pictures it is held against,
    in their robust SDs, an SD being at least 5 % of the median; NaN where either is
    missing."""
    if not np.isfinite(value) or target.get("n", 0) == 0:
        return float("nan")
    scale = max(target["sd"], 0.05 * abs(target["centre"]), 1e-9)
    return float((value - target["centre"]) / scale)


@_whatever_numpy_reports
def rate_near(counts: Sequence[float], target: Mapping[str, float]) -> dict[str, float]:
    """A rate of events per rendered picture against the rate of the pictures it is held
    against, whose :func:`spread` (with ``rate=True``) is the ``target``: the ``mean``
    over the ``pictures``, the ``standard_error`` of the difference of the two means (the
    rendered events taken as counts, the pictures of the target by their SD), the
    ``distance`` in such errors, and whether the rate is ``near``: within two of them."""
    v = np.asarray(counts, dtype=float)
    v = v[np.isfinite(v)]
    if v.size == 0 or target.get("n", 0) == 0:
        return {
            "mean": float("nan"),
            "pictures": int(v.size),
            "standard_error": float("nan"),
            "distance": float("nan"),
            "near": False,
        }
    mean = float(v.mean())
    error = float(
        np.sqrt((max(mean, 1.0 / v.size) / v.size) + target["sd"] ** 2 / target["n"])
    )
    z = (mean - target["centre"]) / error
    return {
        "mean": mean,
        "pictures": int(v.size),
        "standard_error": error,
        "distance": float(z),
        "near": bool(abs(z) <= 2.0),
    }


# ----------------------------------------------------------------------------
# labels
# ----------------------------------------------------------------------------
@_whatever_numpy_reports
def label_measures(
    mask: np.ndarray, um: float, lines: bool = False, valid: np.ndarray | None = None
) -> dict[str, float]:
    """Three numbers of a vessel label, by one definition for public and rendered labels.

    ``fraction``: the share of the pixels that are labelled. ``length_mm_per_mm2``: the
    length of the centre line of the label per area, the label itself where it is lines
    one pixel wide (``lines``), else its skeleton, counted as :func:`line_length_px`
    counts. ``width_px``: the labelled area over that length, the mean width of the
    stroke. A label that is not lines also has ``width_edt_px``: the median over the
    pixels of the skeleton of 2 x (distance to the background) - 1, the local width of
    the stroke, which junctions and blobs do not pull up.

    ``ValueError`` is raised for a label that is no 2-D array, for a size of a pixel
    that is not above 0 and for a ``valid`` of another shape than the label.
    """
    _, within = _checked_picture(mask, um, valid, "A label")
    mask = np.asarray(mask, bool)
    if valid is not None:
        mask = mask & within
    area_px = float(mask.size if valid is None else within.sum())
    skeleton = mask if lines else skeletonize(mask)
    length = line_length_px(skeleton)
    out = {
        "fraction": float(mask.sum() / area_px),
        "length_mm_per_mm2": float(length * um / 1000.0 / (area_px * (um / 1000.0) ** 2)),
        "width_px": float(mask.sum() / length) if length > 0 else float("nan"),
    }
    if not lines and mask.any():
        inside = ndimage.distance_transform_edt(mask)
        out["width_edt_px"] = (
            float(np.median(2.0 * inside[skeleton] - 1.0)) if skeleton.any() else float("nan")
        )
    return out


@_whatever_numpy_reports
def label_summary(rows: Sequence[Mapping[str, float]]) -> dict[str, Any]:
    """Median, quartiles, least and greatest over the pictures of a set of every number of
    :func:`label_measures`, and the number of pictures ``n``."""
    keys = sorted({k for r in rows for k in r})
    out: dict[str, Any] = {"n": len(rows)}
    for k in keys:
        v = np.array([r[k] for r in rows if k in r and np.isfinite(r[k])], float)
        if len(v):
            out[k] = {
                "median": float(np.median(v)),
                "q1": float(np.percentile(v, 25)),
                "q3": float(np.percentile(v, 75)),
                "min": float(v.min()),
                "max": float(v.max()),
            }
    return out


@_whatever_numpy_reports
def grey_by_label(img: np.ndarray, label: np.ndarray) -> dict[str, float]:
    """A picture under a vessel label of its own grid: the share of the pixels that are
    labelled (``label_fraction``) and the mean grey of the labelled pixels and of the
    others (``grey_on_label``, ``grey_off_label``; NaN where there are none)."""
    img = np.asarray(img, dtype=float)
    label = np.asarray(label, dtype=bool)
    return {
        "label_fraction": float(label.mean()),
        "grey_on_label": float(img[label].mean()) if label.any() else float("nan"),
        "grey_off_label": float(img[~label].mean()) if not label.all() else float("nan"),
    }


# ----------------------------------------------------------------------------
# in the rendered eye: what the picture shows against the lumen under it
# ----------------------------------------------------------------------------
# The sample of Mo et al. 2016: 273 vessel segments whose lumens, seen with adaptive optics,
# ran from 3.6 to 38.7 um with a mean of 14.2 um and an SD of 6.3 um.
MO_LUMEN_MEAN_UM = 14.2
MO_LUMEN_SD_UM = 6.3
MO_LUMEN_RANGE_UM = (3.6, 38.7)
LUMEN_BINS_UM = (3.5, 4.5, 5.5, 6.5, 7.5, 9.0, 12.0, 16.0, 24.0, 40.0, 200.0)
SPEED_BINS_MM_S = (0.0, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8, 10.0)


class LumenLookup:
    """Which vessel of a network lies under a place of a picture: the widest segment whose
    axis passes within 8 um, or within its own radius, of the place; of equally wide ones
    the first of the table.

    ``nodes`` and ``segments`` are the tables of a network; with ``beds`` only the
    segments of those beds are looked at. To read a slab, give the segments that the slab
    holds.
    """

    @_whatever_numpy_reports
    def __init__(
        self, nodes: pd.DataFrame, segments: pd.DataFrame, beds: Sequence[int] | None = None
    ) -> None:
        seg = segments if beds is None else segments[segments["bed"].isin(beds).to_numpy()]
        self.xa = nodes["x"].reindex(seg["a"]).to_numpy(float)
        self.ya = nodes["y"].reindex(seg["a"]).to_numpy(float)
        self.xb = nodes["x"].reindex(seg["b"]).to_numpy(float)
        self.yb = nodes["y"].reindex(seg["b"]).to_numpy(float)
        self.radius = seg["radius"].to_numpy(float) * 1000.0
        self.kind = seg["kind"].to_numpy(int)
        self.bed = seg["bed"].to_numpy(int)
        self.speed = seg["speed"].to_numpy(float)
        self.length = np.hypot(self.xb - self.xa, self.yb - self.ya)
        self.tree = cKDTree(np.c_[0.5 * (self.xa + self.xb), 0.5 * (self.ya + self.yb)])
        self.reach = float(np.percentile(self.length, 99.9) / 2 + 0.1)

    @_whatever_numpy_reports
    def under(self, x: float, y: float) -> dict[str, float] | None:
        """The vessel under the place (x, y) in mm: its ``lumen_um``, ``kind``, ``bed`` and
        ``speed``; None where no vessel lies."""
        best = None
        for i in self.tree.query_ball_point([x, y], self.reach, return_sorted=True):
            ax, ay = self.xb[i] - self.xa[i], self.yb[i] - self.ya[i]
            t = np.clip(
                ((x - self.xa[i]) * ax + (y - self.ya[i]) * ay)
                / max(ax * ax + ay * ay, 1e-12),
                0.0,
                1.0,
            )
            d = 1000.0 * np.hypot(self.xa[i] + t * ax - x, self.ya[i] + t * ay - y)
            if d <= max(8.0, self.radius[i]) and (
                best is None or self.radius[i] > self.radius[best]
            ):
                best = i
        if best is None:
            return None
        return {
            "lumen_um": 2.0 * self.radius[best],
            "kind": int(self.kind[best]),
            "bed": int(self.bed[best]),
            "speed": float(self.speed[best]),
        }


@_whatever_numpy_reports
def in_situ_rows(
    result: Mapping[str, Any],
    um: float,
    lookup: LumenLookup,
    centre: tuple[float, float],
    side_mm: float,
) -> list[dict[str, Any]]:
    """Every ridge and every piece of a wide vessel that :func:`measure_picture` found in a
    rendering, with the vessel that the network has under it.

    ``result`` is what :func:`measure_picture` gave for the picture, ``centre`` and
    ``side_mm`` the field that the picture shows (+y at the top). A row holds ``what``
    ("ridge" or "wide"), the ``lumen_um``, ``kind``, ``bed`` and ``speed`` of the
    vessel, the widths ``fwhm_um`` and ``mo_width_um`` that the picture shows and the
    brightness over V. A place over no vessel gives no row.
    """
    rows = []
    v = result["V"]
    cx, cy = centre
    aux = result["_aux"]
    for what, items in (("ridge", aux["ridge_detail"]), ("wide", aux["wide_detail"])):
        for item in items:
            x = cx - side_mm / 2 + (item["col"] + 0.5) * um / 1000.0
            y = cy + side_mm / 2 - (item["row"] + 0.5) * um / 1000.0
            truth = lookup.under(x, y)
            if truth is None:
                continue
            brightness = item["brightness"] if what == "ridge" else item["plateau"]
            rows.append(
                {
                    "what": what,
                    **truth,
                    "fwhm_um": item["fwhm_um"],
                    "mo_width_um": item.get("mo_width_um", float("nan")),
                    "brightness_rel": brightness / v,
                }
            )
    return rows


@_whatever_numpy_reports
def in_situ_summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Apparent width and brightness of the vessels of renderings against their true lumen:
    the study of Mo et al. 2016 done inside the simulated eye.

    ``by_lumen``: for bins of the lumen with at least 5 vessels, the widths that the
    picture shows, the widening by the rule of Mo et al. (width between the steepest
    points of the enlarged picture, less the lumen) and the brightness. ``as_mo_2016``:
    mean, SD and slope against the lumen of that widening for the lumens of the study
    (3.6 to 38.7 um), given for at least 20 vessels; ``as_mo_2016_with_mo_lumens``: the
    same with the vessels weighted so that their lumens are distributed as in the study
    (a gamma distribution of its mean and SD). Then the widening of the lumens from 14 um
    and of those below, and the brightness of capillary ridges (lumens under 9 um) by
    the speed of their blood, given for at least 50 of them.
    """
    lumen = np.array([r["lumen_um"] for r in rows])
    mo = np.array([r["mo_width_um"] for r in rows], dtype=float)
    fwhm = np.array([r["fwhm_um"] for r in rows], dtype=float)
    bright = np.array([r["brightness_rel"] for r in rows], dtype=float)
    speed = np.array([r["speed"] for r in rows], dtype=float)
    out: dict[str, Any] = {"vessels": int(len(rows)), "by_lumen": []}
    for lo, hi in zip(LUMEN_BINS_UM[:-1], LUMEN_BINS_UM[1:]):
        pick = (lumen >= lo) & (lumen < hi)
        if pick.sum() < 5:
            continue
        with _nan_of_nothing():
            out["by_lumen"].append(
                {
                    "lumen_from_um": lo,
                    "lumen_to_um": hi,
                    "n": int(pick.sum()),
                    "lumen_median_um": float(np.median(lumen[pick])),
                    "mo_width_median_um": float(np.nanmedian(mo[pick])),
                    "widening_mo_mean_um": float(np.nanmean(mo[pick] - lumen[pick])),
                    "widening_mo_sd_um": float(np.nanstd(mo[pick] - lumen[pick])),
                    "fwhm_median_um": float(np.nanmedian(fwhm[pick])),
                    "brightness_rel_median": float(np.nanmedian(bright[pick])),
                    "brightness_rel_p10": float(np.nanpercentile(bright[pick], 10)),
                    "brightness_rel_p90": float(np.nanpercentile(bright[pick], 90)),
                }
            )
    least, greatest = MO_LUMEN_RANGE_UM
    mo_range = (lumen >= least) & (lumen <= greatest) & np.isfinite(mo)
    if mo_range.sum() >= 20:
        widening = mo[mo_range] - lumen[mo_range]
        out["as_mo_2016"] = {
            "n": int(mo_range.sum()),
            "lumen_mean_um": float(lumen[mo_range].mean()),
            "lumen_sd_um": float(lumen[mo_range].std()),
            "apparent_mean_um": float(mo[mo_range].mean()),
            "apparent_sd_um": float(mo[mo_range].std()),
            "apparent_min_um": float(mo[mo_range].min()),
            "apparent_p01_um": float(np.percentile(mo[mo_range], 1)),
            "widening_mean_um": float(widening.mean()),
            "widening_sd_um": float(widening.std()),
            "widening_slope_um_per_um": float(np.polyfit(lumen[mo_range], widening, 1)[0]),
            "correlation_of_widening_with_lumen": float(
                np.corrcoef(lumen[mo_range], widening)[0, 1]
            ),
        }
        # weight = density of the lumens of the study over the density of the lumens found here
        found, wd = lumen[mo_range], widening
        k = (MO_LUMEN_MEAN_UM / MO_LUMEN_SD_UM) ** 2
        theta = MO_LUMEN_SD_UM**2 / MO_LUMEN_MEAN_UM
        edges = np.arange(least, greatest + 2.0, 2.0)
        counts, _ = np.histogram(found, edges)
        bin_of = np.clip(np.digitize(found, edges) - 1, 0, len(counts) - 1)
        here = counts[bin_of] / (len(found) * 2.0)
        weight = found ** (k - 1) * np.exp(-found / theta) / np.maximum(here, 1e-9)
        weight = weight / weight.sum()
        mean_l, mean_w = float(np.sum(weight * found)), float(np.sum(weight * wd))
        var_l = float(np.sum(weight * (found - mean_l) ** 2))
        var_w = float(np.sum(weight * (wd - mean_w) ** 2))
        cov = float(np.sum(weight * (found - mean_l) * (wd - mean_w)))
        out["as_mo_2016_with_mo_lumens"] = {
            "effective_n": float(1.0 / np.sum(weight**2)),
            "lumen_mean_um": mean_l,
            "lumen_sd_um": float(np.sqrt(var_l)),
            "apparent_mean_um": float(np.sum(weight * mo[mo_range])),
            "widening_mean_um": mean_w,
            "widening_sd_um": float(np.sqrt(var_w)),
            "widening_slope_um_per_um": cov / var_l,
            "correlation_of_widening_with_lumen": cov / np.sqrt(var_l * var_w),
        }
    wide = (lumen >= 14.0) & (lumen <= greatest) & np.isfinite(mo)
    if wide.sum() >= 10:
        out["lumens_14_to_38p7_um"] = {
            "n": int(wide.sum()),
            "widening_mean_um": float((mo[wide] - lumen[wide]).mean()),
            "widening_sd_um": float((mo[wide] - lumen[wide]).std()),
        }
    thin = (lumen >= least) & (lumen < 14.0) & np.isfinite(mo)
    if thin.sum() >= 10:
        out["lumens_3p6_to_14_um"] = {
            "n": int(thin.sum()),
            "widening_mean_um": float((mo[thin] - lumen[thin]).mean()),
            "widening_sd_um": float((mo[thin] - lumen[thin]).std()),
            "apparent_min_um": float(mo[thin].min()),
        }
    capillary = (lumen < 9.0) & np.isfinite(speed) & np.isfinite(bright)
    if capillary.sum() >= 50:
        table = []
        for lo, hi in zip(SPEED_BINS_MM_S[:-1], SPEED_BINS_MM_S[1:]):
            pick = capillary & (speed >= lo) & (speed < hi)
            if pick.sum() >= 5:
                table.append(
                    {
                        "speed_from_mm_s": lo,
                        "speed_to_mm_s": hi,
                        "n": int(pick.sum()),
                        "brightness_rel_median": float(np.median(bright[pick])),
                        "lumen_median_um": float(np.median(lumen[pick])),
                    }
                )
        out["capillary_ridges_by_speed"] = table
        out["capillary_ridges_share_slower_than_0p05_mm_s"] = float(
            np.mean(speed[capillary] < 0.05)
        )
    return out


# ----------------------------------------------------------------------------
# bench: phantoms of straight vessels, and the readings of the published studies
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class BenchTarget:
    """A published number that the instrument is held against on a phantom: what is read,
    where the number was published, its unit, the number by condition (a width, a
    sampling step, a signal strength, a speed; "" where there is one number), and its own
    tolerance."""

    quantity: str
    published_in: str
    unit: str
    published: Mapping[str, float]
    tolerance: float

    def near(self, value: float, condition: str = "") -> bool:
        """Whether a value read on the bench lies within the tolerance of the published
        number of a condition. A condition that the target does not have raises
        ``ValueError``."""
        if condition not in self.published:
            raise ValueError(
                f"The target of {self.published_in} ({self.unit}) has no number for the "
                f"condition {condition!r}. Its conditions: {list(self.published)}."
            )
        return bool(abs(value - self.published[condition]) <= self.tolerance)


BENCH: dict[str, BenchTarget] = {
    "B1": BenchTarget(
        quantity="width between the steepest points of the picture enlarged eight times, "
        "less the lumen, weighted to the lumens of the study",
        published_in="Mo et al. 2016",
        unit="um",
        published={"": 5.7},
        tolerance=0.8,
    ),
    "B2": BenchTarget(
        quantity="slope of that widening against the lumen; the study found none",
        published_in="Mo et al. 2016",
        unit="um per um",
        published={"": 0.0},
        tolerance=0.1,
    ),
    "B3": BenchTarget(
        quantity="channels of 8, 12, 24 and 32 um over the channel of 64 um: mean of the "
        "pixels above half of the maximum",
        published_in="Su et al. 2016",
        unit="ratio",
        published={"8": 0.768, "12": 0.837, "24": 0.934, "32": 0.945},
        tolerance=0.05,
    ),
    "B4": BenchTarget(
        quantity="plateau of the 64 um channel at sampling steps of 17.4 and 23.0 um over "
        "that at 11.5 um",
        published_in="Su et al. 2016",
        unit="ratio",
        published={"17.4": 0.892, "23.0": 0.838},
        tolerance=0.05,
    ),
    "B5": BenchTarget(
        quantity="width by Otsu's threshold less the lumen, lumens of 30 to 75 um, at a "
        "sampling of 10 um",
        published_in="Yao et al. 2021",
        unit="um",
        published={"": 4.7},
        tolerance=1.0,
    ),
    "B6": BenchTarget(
        quantity="mean background at the signal strengths 767 to 1217 over that at 1067: "
        "the line of the paper with its floor below a strength of about 900",
        published_in="Gao et al. 2016",
        unit="ratio",
        published={"767": 0.55, "917": 0.59, "992": 0.80, "1142": 1.20, "1217": 1.41},
        tolerance=0.05,
    ),
    "B7": BenchTarget(
        quantity="SD over mean of the background at the signal strengths 917, 1067 and 1217",
        published_in="Gao et al. 2016",
        unit="ratio",
        published={"917": 0.59, "1067": 0.39, "1217": 0.31},
        tolerance=0.1,
    ),
    "B8": BenchTarget(
        quantity="a vessel whose red cells move at 0, 0.1, 0.3 and 1 mm/s over the same "
        "vessel without a speed, scanned as an AngioVue scans",
        published_in="the rule of the flow response: 1 - exp(-2 per ms x 5 ms x speed / "
        "1.3 mm/s)",
        unit="ratio",
        published={"0": 0.0, "0.1": 0.54, "0.3": 0.90, "1": 1.00},
        tolerance=0.03,
    ),
}

MO_LUMENS_UM = (3.6, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 14.2, 17.0, 20.0, 25.0, 30.0, 38.7)
SU_WIDTHS_UM = (8.0, 12.0, 24.0, 32.0, 64.0)
SU_STEPS_UM = (11.5, 17.4, 23.0)
SU_SCANS = 96  # A-scans a side of the field in which a channel is read
YAO_LUMENS_UM = (30.0, 37.7, 45.0, 60.8, 75.0)
PLATEAU_LUMEN_UM = 64.0  # the vessel that gives the plateau of a field of phantom vessels
VESSELS_PER_FIELD = 13

PHANTOM_PIECE_MM = 0.010
PHANTOM_MARGIN_MM = 0.4
# The landmarks of a phantom lie far outside its field: no part of it is the macula of an eye.
PHANTOM_FOVEA_MM = (100.0, 100.0)
# What the description of a phantom says of its flow, beside that none was solved.
PHANTOM_FLOW_NOTE = (
    "A phantom: no flow was solved. A vessel has the speed that it was given, and a "
    "vessel that was given none has no speed."
)

# How the pictures of a renderer are read: as exported, before the display, and enlarged.
_READINGS = ("picture", "linear", "enlarged")
# What gives the pictures of a network: a function of nodes, segments, description and seed.
Renderer = Callable[
    [pd.DataFrame, pd.DataFrame, dict[str, Any], int], Mapping[str, np.ndarray]
]
Place = tuple[np.ndarray, np.ndarray, np.ndarray]


@dataclass(frozen=True)
class _Line:
    """One straight level vessel of a phantom: a point on it and its unit tangent (x, y;
    mm), radius and depth in mm, its kind, and its speed in mm/s (NaN: none). It runs
    through the whole of field and margin, or for ``pieces`` pieces from its point."""

    point: np.ndarray
    tangent: np.ndarray
    radius: float
    depth: float
    kind: int
    speed: float = float("nan")
    pieces: int | None = None


def _roles_written(
    tree_roles: Sequence[int],
    role_kinds: Sequence[Sequence[int]],
    role_beds: Sequence[Sequence[int]],
) -> tuple[int, int]:
    """The two roles that are written into a network that is made here, read from the
    tables of the exchange format: that of a drawn vessel, the first role of the node
    table, and that of a capillary of a bed, the first role whose only kind is the
    capillary and whose beds hold the superficial bed. A role is found by what it is,
    never by its number or by its name."""
    capillary, superficial = (interchange.CAPILLARY,), interchange.SUPERFICIAL
    fits = [
        tuple(kinds) == capillary and superficial in beds
        for kinds, beds in zip(role_kinds, role_beds)
    ]
    return tree_roles[0], fits.index(True)


def _phantom(
    lines: Sequence[_Line], field_mm: float, made_of: dict[str, Any]
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Straight level vessels as a network of the exchange format: nodes, segments and
    description of the square field about the origin with its margin.

    A line is cut into pieces of 10 um, counted from its point, and a piece is kept when
    its middle lies in field and margin. A capillary is a capillary of a bed and a strand
    of its own; an artery or a vein is a drawn vessel of the node table on a row of its
    own. Both roles are read from the tables of the format (:func:`_roles_written`).
    ``made_of`` becomes the parameters of the description. The eye of a phantom is one of
    average caliber, and its description says that no flow was solved: the speed of a
    vessel is the one that it was given (``PHANTOM_FLOW_NOTE``).
    """
    half = field_mm / 2 + PHANTOM_MARGIN_MM
    low, high = np.rint(interchange.NM_PER_MM * -half), np.rint(interchange.NM_PER_MM * half)
    drawn_role, capillary_role = _roles_written(
        interchange.TREE_ROLES, interchange.ROLE_KINDS, interchange.ROLE_BEDS
    )
    places, pieces = [], []
    count = 0
    for number, line in enumerate(lines):
        if line.pieces is None:
            beyond = float(np.hypot(line.point[0], line.point[1]) + np.hypot(half, half))
            steps = int(np.ceil(beyond / PHANTOM_PIECE_MM))
            t = PHANTOM_PIECE_MM * np.arange(-steps, steps + 1)
        else:
            t = PHANTOM_PIECE_MM * np.arange(line.pieces + 1)
        x, y = line.point[0] + t * line.tangent[0], line.point[1] + t * line.tangent[1]
        mx = np.rint(interchange.NM_PER_MM * ((x[:-1] + x[1:]) / 2))
        my = np.rint(interchange.NM_PER_MM * ((y[:-1] + y[1:]) / 2))
        kept = np.nonzero((mx >= low) & (mx <= high) & (my >= low) & (my <= high))[0]
        used = np.unique(np.r_[kept, kept + 1])
        node_of = np.full(len(t), -1, dtype=np.int64)
        node_of[used] = count + np.arange(len(used))
        count += len(used)
        places.append(np.c_[x[used], y[used], np.full(len(used), line.depth)])
        capillary = line.kind == interchange.CAPILLARY
        pieces.append(
            pd.DataFrame(
                {
                    "a": node_of[kept],
                    "b": node_of[kept + 1],
                    "radius": line.radius,
                    "kind": line.kind,
                    "bed": interchange.SUPERFICIAL,
                    "role": capillary_role if capillary else drawn_role,
                    "flow": line.speed * np.pi * line.radius**2,
                    "speed": line.speed,
                    "strand": number if capillary else -1,
                    "pathway": -1,
                    "tree_segment": -1 if capillary else number,
                }
            )
        )
    place = np.concatenate(places)
    rounded = np.rint(interchange.NM_PER_MM * place)
    order = np.lexsort((rounded[:, 2], rounded[:, 1], rounded[:, 0]))
    rank = np.empty(len(order), dtype=np.int64)
    rank[order] = np.arange(len(order))
    nodes = pd.DataFrame(place[order], columns=["x", "y", "depth"])
    nodes["pressure"] = np.nan
    nodes["tree_node"] = -1
    nodes = nodes.astype(interchange.NODE_COLUMNS)
    nodes.index = pd.RangeIndex(len(nodes), name=interchange.NODE_INDEX)
    segments = pd.concat(pieces, ignore_index=True)
    a, b = rank[segments["a"].to_numpy()], rank[segments["b"].to_numpy()]
    segments["a"], segments["b"] = np.minimum(a, b), np.maximum(a, b)
    segments = segments.sort_values(["a", "b"], ignore_index=True)
    segments = segments[list(interchange.SEGMENT_COLUMNS)].astype(interchange.SEGMENT_COLUMNS)
    no_outline = [
        [direction, 0.0] for direction in range(0, 360, interchange.OUTLINE_STEP_DEGREES)
    ]
    meta = {
        "format_version": interchange.FORMAT_VERSION,
        "seed": 0,
        "field": {
            "centre": [0.0, 0.0],
            "side": float(field_mm),
            "margin": PHANTOM_MARGIN_MM,
            "built_beyond": 0.0,
            "to_fine_edge": 0.0,
        },
        "anat": {
            "disc": [PHANTOM_FOVEA_MM[0] + 4.5, PHANTOM_FOVEA_MM[1]],
            "disc_radius": 0.9,
            "fovea": list(PHANTOM_FOVEA_MM),
            "eye": {trait: 1.0 for trait in interchange.CALIBER_TRAITS},
        },
        "traits": {},
        "roles": list(interchange.ROLES),
        "avascular_zone": {
            "outline_mm": None,
            "ring_outline_deg_mm": no_outline,
            "smooth_outline_deg_mm": [list(pair) for pair in no_outline],
            "moved_by_vessels": {},
        },
        "pathways": [],
        "collecting_venules": [],
        "crossings": [],
        "removed": {},
        "flow": {"solved": False, "note": PHANTOM_FLOW_NOTE, "cell_free_layer_um": 0.0},
        "parameters": made_of,
        "provenance": {"phantom": True, "piece_mm": PHANTOM_PIECE_MM},
    }
    return nodes, segments, meta


def _is_length(value: Any) -> bool:
    """Whether a value is a finite number above 0."""
    number = isinstance(value, (int, float, np.integer, np.floating))
    return number and not isinstance(value, bool) and bool(0 < value < np.inf)


def _checked_field(field_mm: Any) -> None:
    """Refuse a side of a field that is no length."""
    if not _is_length(field_mm):
        raise ValueError(
            f"The side of a field (field_mm) is a length in mm above 0; got {field_mm!r}."
        )


def _checked_lumens(lumens_um: Any) -> list[float]:
    """The lumens of the vessels of a phantom as a list, or a ``ValueError``."""
    try:
        lumens = list(lumens_um)
    except TypeError:
        lumens = []
    if not lumens or not all(_is_length(lumen) for lumen in lumens):
        raise ValueError(
            "The lumens of the vessels of a phantom (lumens_um) are one length or more "
            f"in um, each above 0; got {lumens_um!r}."
        )
    return lumens


@_whatever_numpy_reports
def parallel_vessels(
    lumens_um: Sequence[float],
    field_mm: float,
    angle_deg: float,
    depth_um: float = 62.0,
    speeds: Sequence[float] | None = None,
    spacing_um: float | None = None,
    capillary_below_um: float = 10.5,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], list[Place]]:
    """A phantom: long straight round vessels side by side through a square field about the
    origin, level at one depth, turned by ``angle_deg`` from the y axis.

    Gives nodes, segments and description of a network of the exchange format, in pieces
    of 10 um, and for every vessel its place: a point on it, the unit tangent and the
    unit normal (x, y; mm). The vessels stand in the order of ``lumens_um`` along the
    normal, which points to +x where the angle is 0: the first has the smallest x and
    lies at the left of a picture. Without ``spacing_um`` the vessels share 0.86 of the
    side of the field. A lumen below ``capillary_below_um`` is a capillary, any other an
    artery.
    ``speeds`` are mm/s, NaN for a vessel without a speed; the description gives a
    cell-free layer of 0, so that the speed of a vessel is the speed of its red cells.

    ``ValueError`` is raised, with the name of the argument, where there is no vessel,
    for a lumen, a field or a spacing that is no number above 0, for a speed below 0
    and for speeds that are not one for every vessel.
    """
    lumens_um = _checked_lumens(lumens_um)
    _checked_field(field_mm)
    if spacing_um is not None and not _is_length(spacing_um):
        raise ValueError(
            "The spacing of the vessels (spacing_um) is a length above 0; got "
            f"{spacing_um!r}."
        )
    if speeds is not None:
        given = np.asarray(list(speeds), dtype=float)
        if given.shape != (len(lumens_um),) or bool((given < 0).any()):
            raise ValueError(
                f"The speeds of the vessels (speeds) are as many as the lumens "
                f"({len(lumens_um)}), in mm/s, each 0 or more, or NaN for a vessel "
                f"without a speed; got {list(speeds)!r}."
            )
    count = len(lumens_um)
    spacing = (
        field_mm * 1000.0 * 0.86 / count if spacing_um is None else spacing_um
    ) / 1000.0
    angle = np.deg2rad(angle_deg)
    tangent = np.array([np.sin(angle), np.cos(angle)])
    normal = np.array([np.cos(angle), -np.sin(angle)])
    offsets = (np.arange(count) - (count - 1) / 2) * spacing
    lines = [
        _Line(
            point=offset * normal,
            tangent=tangent,
            radius=lumen / 2000.0,
            depth=depth_um / 1000.0,
            kind=interchange.CAPILLARY if lumen < capillary_below_um else ARTERY,
            speed=float("nan") if speeds is None else float(speeds[i]),
        )
        for i, (lumen, offset) in enumerate(zip(lumens_um, offsets))
    ]
    made_of = {
        "phantom": "parallel vessels",
        "lumens_um": [float(lumen) for lumen in lumens_um],
        "angle_deg": float(angle_deg),
        "depth_um": float(depth_um),
        "spacing_um": 1000.0 * float(spacing),
    }
    nodes, segments, meta = _phantom(lines, field_mm, made_of)
    return nodes, segments, meta, [(offset * normal, tangent, normal) for offset in offsets]


@_whatever_numpy_reports
def empty_field(field_mm: float) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """A phantom without a vessel in its field: nodes, segments and description of a
    network that holds one capillary piece of 10 um in a corner of the margin, 0.38 mm
    outside the field, because a network holds a piece. A side that is no number above
    0 raises ``ValueError``."""
    _checked_field(field_mm)
    corner = field_mm / 2 + PHANTOM_MARGIN_MM - 2 * PHANTOM_PIECE_MM
    piece = _Line(
        point=np.array([corner, corner]),
        tangent=np.array([1.0, 0.0]),
        radius=0.003,
        depth=0.05,
        kind=interchange.CAPILLARY,
        pieces=1,
    )
    return _phantom([piece], field_mm, {"phantom": "empty field"})


@_whatever_numpy_reports
def profiles_across(
    img: np.ndarray,
    field_mm: float,
    point: np.ndarray,
    tangent: np.ndarray,
    normal: np.ndarray,
    reach_um: float,
    span_mm: float,
    step_um: float = 0.5,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Grey along lines across a phantom vessel, by bilinear interpolation, in a picture of
    the square field about the origin: an array (positions along the vessel, offsets
    across it), the offsets in um, and the spacing along the vessel in um, which is the
    size of a pixel."""
    um = 1000.0 * field_mm / img.shape[0]
    across = np.arange(-reach_um, reach_um + 1e-6, step_um)
    along = np.arange(-span_mm / 2, span_mm / 2, um / 1000.0)
    x = point[0] + along[:, None] * tangent[0] + across[None, :] / 1000.0 * normal[0]
    y = point[1] + along[:, None] * tangent[1] + across[None, :] / 1000.0 * normal[1]
    cols = (x + field_mm / 2) * 1000.0 / um - 0.5
    rows = (field_mm / 2 - y) * 1000.0 / um - 0.5
    profiles = ndimage.map_coordinates(
        img.astype(float), [rows, cols], order=1, mode="nearest"
    )
    return profiles, across, um


@_whatever_numpy_reports
def read_profile(
    profile: np.ndarray, across: np.ndarray, lumen_um: float, um: float
) -> dict[str, float]:
    """A mean profile across a phantom vessel of a known lumen: ``peak`` (after a smoothing
    of 1 um), ``base`` (the median far outside), the width at half height between them
    (``fwhm_um``), the width between the steepest points (``derivative_um``, the rule of
    Mo et al. 2016), the value that the ridge measure of a picture reads (the mean
    within half a pixel of the centre, ``ridge_reading``) and where the peak lies
    (``centre_um``)."""
    step = across[1] - across[0]
    smooth = ndimage.gaussian_filter1d(profile, 1.0 / step)
    window = np.abs(across) <= lumen_um / 2 + 10.0
    peak_index = int(np.nonzero(window)[0][np.argmax(smooth[window])])
    peak = float(smooth[peak_index])
    half_guess = 0.5 * lumen_um + 12.0
    outer = np.abs(across) >= half_guess + 35.0
    base = float(np.median(profile[outer])) if outer.sum() > 5 else float(np.min(profile))
    level = 0.5 * (peak + base)
    left = right = float("nan")
    for i in range(peak_index, 0, -1):
        if smooth[i - 1] < level <= smooth[i]:
            left = across[i] - step * (smooth[i] - level) / max(
                smooth[i] - smooth[i - 1], 1e-12
            )
            break
    for i in range(peak_index, len(across) - 1):
        if smooth[i + 1] < level <= smooth[i]:
            right = across[i] + step * (smooth[i] - level) / max(
                smooth[i] - smooth[i + 1], 1e-12
            )
            break
    slope = np.gradient(smooth, across)
    limit = np.abs(across - across[peak_index]) <= lumen_um / 2 + 30.0
    lo = np.nonzero(limit & (across <= across[peak_index]))[0]
    hi = np.nonzero(limit & (across >= across[peak_index]))[0]
    rise, fall = across[lo[np.argmax(slope[lo])]], across[hi[np.argmin(slope[hi])]]
    near_centre = np.abs(across - across[peak_index]) <= 0.5 * um
    return {
        "peak": peak,
        "base": base,
        "fwhm_um": float(right - left),
        "derivative_um": float(fall - rise),
        "ridge_reading": float(profile[near_centre].mean()),
        "centre_um": float(across[peak_index]),
    }


def vessel_tables(
    render: Renderer,
    lumens: Sequence[float],
    field_mm: float,
    angles: Sequence[float] = (10.0, 35.0),
    depth_um: float = 62.0,
    seeds: Sequence[int] = (0,),
    piece_um: float | None = None,
    speeds: Sequence[float] | None = None,
    readings: Sequence[str] = ("picture",),
) -> dict[str, list[dict[str, float]]]:
    """Straight vessels of the given lumens as a renderer shows them: for each reading one
    row per lumen, the mean over the angles, and over seeds and pieces where ``piece_um``
    is given (then also SD and smallest value).

    ``render(nodes, segments, meta, seed)`` gives the pictures of the field of a phantom
    (``meta["field"]``): ``"picture"``, the exported picture, and for the reading
    "linear" also ``"linear"``, the picture before the display. The device, its settings
    and the number of pixels are the renderer's. Readings: "picture", "linear", and
    "enlarged", the exported picture after a bicubic enlargement by 8, as Mo et al. 2016
    read exports. At most thirteen vessels share a field with a vessel of 64 um, whose
    peak is the plateau.

    A row holds the ``lumen_um``, the ``plateau``, the ``pieces`` read, the means of
    :func:`read_profile`, the peak and the ridge reading over the plateau, and the
    widening: ``widening_derivative_um`` and ``widening_fwhm_um``, a width less the lumen.
    A reading that is none of the three raises ``ValueError``, as does what
    :func:`parallel_vessels` refuses.
    """
    lumens = _checked_lumens(lumens)
    unknown = [reading for reading in readings if reading not in _READINGS]
    if unknown or not len(readings):
        raise ValueError(
            f"The readings of a picture are one or more of {list(_READINGS)}; got "
            f"{list(readings)!r}."
        )
    groups = [
        list(range(i, min(i + VESSELS_PER_FIELD, len(lumens))))
        for i in range(0, len(lumens), VESSELS_PER_FIELD)
    ]
    collected: dict[str, dict[int, list[dict[str, float]]]] = {
        reading: {i: [] for i in range(len(lumens))} for reading in readings
    }
    plateau: dict[str, list[float]] = {reading: [] for reading in readings}
    for angle in angles:
        for group in groups:
            chosen = [lumens[i] for i in group] + [PLATEAU_LUMEN_UM]
            chosen_speeds = None if speeds is None else [speeds[i] for i in group] + [np.nan]
            nodes, segments, meta, places = parallel_vessels(
                chosen, field_mm, angle, depth_um, chosen_speeds
            )
            for seed in seeds:
                res = render(nodes, segments, meta, seed)
                for reading in readings:
                    shown = res["linear"] if reading == "linear" else res["picture"]
                    img = np.asarray(shown, dtype=float)
                    if reading == "enlarged":
                        img = upsample_bicubic(img).astype(float)
                    wide_profiles, across, um = profiles_across(
                        img, field_mm, *places[-1], 120.0, 0.5 * field_mm
                    )
                    plateau[reading].append(
                        read_profile(
                            wide_profiles.mean(axis=0), across, PLATEAU_LUMEN_UM, um
                        )["peak"]
                    )
                    for local, i in enumerate(group):
                        profiles, across, um = profiles_across(
                            img,
                            field_mm,
                            *places[local],
                            0.5 * lumens[i] + 70.0,
                            0.5 * field_mm,
                        )
                        if piece_um is None:
                            collected[reading][i].append(
                                read_profile(profiles.mean(axis=0), across, lumens[i], um)
                            )
                        else:
                            per = max(2, int(round(piece_um / um)))
                            for k in range(0, len(profiles) - per + 1, per):
                                collected[reading][i].append(
                                    read_profile(
                                        profiles[k : k + per].mean(axis=0),
                                        across,
                                        lumens[i],
                                        um,
                                    )
                                )
    out = {}
    for reading in readings:
        v = float(np.mean(plateau[reading]))
        rows = []
        for i, lumen in enumerate(lumens):
            got = collected[reading][i]
            row: dict[str, float] = {"lumen_um": lumen, "plateau": v, "pieces": len(got)}
            for key in ("peak", "base", "fwhm_um", "derivative_um", "ridge_reading"):
                values = np.array([r[key] for r in got], dtype=float)
                with _nan_of_nothing():  # a vessel that does not show has no width
                    row[key] = float(np.nanmean(values))
                    if piece_um is not None:
                        row[key + "_sd"] = float(np.nanstd(values))
                        row[key + "_min"] = float(np.nanmin(values))
            row["peak_over_plateau"] = (
                (row["peak"] - row["base"]) / (v - row["base"])
                if v > row["base"]
                else float("nan")
            )
            row["reading_over_plateau"] = row["ridge_reading"] / v
            row["widening_derivative_um"] = row["derivative_um"] - lumen
            row["widening_fwhm_um"] = row["fwhm_um"] - lumen
            if speeds is not None:
                row["speed_mm_s"] = speeds[i]
            rows.append(row)
        out[reading] = rows
    return out


@_whatever_numpy_reports
def mo_summary(rows: Sequence[Mapping[str, float]]) -> dict[str, float]:
    """The widening of phantom vessels by the rule of Mo et al. 2016 over the rows of
    :func:`vessel_tables`, each lumen counted once: mean, SD over the lumens, slope
    against the lumen, the widening of the first and of the last lumen, the smallest
    width, and the means from 14 um and below 10 um."""
    lumen = np.array([r["lumen_um"] for r in rows])
    widening = np.array([r["widening_derivative_um"] for r in rows])
    slope = float(np.polyfit(lumen, widening, 1)[0])
    return {
        "widening_mean_um": float(widening.mean()),
        "widening_sd_over_lumens_um": float(widening.std()),
        "widening_slope_um_per_um": slope,
        "widening_at_first_lumen_um": float(widening[0]),
        "widening_at_last_lumen_um": float(widening[-1]),
        "smallest_width_um": float(min(r["derivative_um"] for r in rows)),
        "widening_from_14um_mean_um": float(widening[lumen >= 14.0].mean()),
        "widening_below_10um_mean_um": float(widening[lumen < 10.0].mean()),
    }


@_whatever_numpy_reports
def mo_weights(lumens: np.ndarray) -> np.ndarray:
    """Weights that give lumens the distribution of the sample of Mo et al. 2016: a gamma
    distribution of its mean and SD, cut at its least and greatest lumen; they sum to 1."""
    k = (MO_LUMEN_MEAN_UM / MO_LUMEN_SD_UM) ** 2
    theta = MO_LUMEN_SD_UM**2 / MO_LUMEN_MEAN_UM
    w = lumens ** (k - 1) * np.exp(-lumens / theta) / (gamma_function(k) * theta**k)
    w[(lumens < MO_LUMEN_RANGE_UM[0]) | (lumens > MO_LUMEN_RANGE_UM[1])] = 0.0
    return w / w.sum()


@_whatever_numpy_reports
def as_mo_sample(
    rows: Sequence[Mapping[str, float]], key: str = "widening_derivative_um"
) -> dict[str, float]:
    """The widening of phantom vessels over lumens distributed as in the sample of Mo et al.
    2016, which is how a widening that depends on the lumen is compared with the +5.7 um
    of the study: its mean, its slope against the lumen and its SD between lumens under
    those weights, the widening at 3.6, 14.2 and 38.7 um, and the mean apparent width.

    ``rows`` are those of :func:`vessel_tables` for lumens that span 3.6 to 38.7 um,
    between which the widening is interpolated. Rows of pieces also give the SD with the
    spread within a lumen (``widening_sd_um``) and the smallest piece.
    """
    lumen = np.array([r["lumen_um"] for r in rows], dtype=float)
    widening = np.array([r[key] for r in rows], dtype=float)
    grid = np.arange(MO_LUMEN_RANGE_UM[0], MO_LUMEN_RANGE_UM[1] + 1e-9, 0.1)
    w = mo_weights(grid)
    y = np.interp(grid, lumen, widening)
    mean = float(np.sum(w * y))
    mean_lumen = float(np.sum(w * grid))
    var_lumen = float(np.sum(w * (grid - mean_lumen) ** 2))
    slope = float(np.sum(w * (grid - mean_lumen) * (y - mean)) / var_lumen)
    sd_between = float(np.sqrt(np.sum(w * (y - mean) ** 2)))
    out = {
        "widening_mean_um": mean,
        "widening_slope_um_per_um": slope,
        "widening_sd_from_lumen_um": sd_between,
        "apparent_mean_um": mean_lumen + mean,
        "apparent_at_3p6_um": float(MO_LUMEN_RANGE_UM[0] + y[0]),
        "widening_at_3p6_um": float(y[0]),
        "widening_at_14p2_um": float(np.interp(MO_LUMEN_MEAN_UM, lumen, widening)),
        "widening_at_38p7_um": float(y[-1]),
    }
    if "derivative_um_sd" in rows[0]:
        within = np.interp(
            grid, lumen, np.array([r["derivative_um_sd"] for r in rows], dtype=float)
        )
        out["widening_sd_um"] = float(np.sqrt(sd_between**2 + np.sum(w * within**2)))
        out["smallest_piece_um"] = float(min(r["derivative_um_min"] for r in rows))
    return out


@_whatever_numpy_reports
def brightness_relative_to_no_speed(rows: Sequence[Mapping[str, float]]) -> list[float]:
    """The flow response of a renderer, from the rows of :func:`vessel_tables` for vessels
    of one lumen of which the first has no speed (NaN) and the others have the speeds
    asked about: the peak above the base of each vessel over that of the first, row by
    row (``BENCH["B8"]``, read on the linear picture); NaN where the first does not show.
    """
    reference = rows[0]["peak"] - rows[0]["base"]
    return [
        float((row["peak"] - row["base"]) / reference) if reference > 0 else float("nan")
        for row in rows
    ]


@_whatever_numpy_reports
def channel_value(img: np.ndarray, field_mm: float, place: Place, width_um: float) -> float:
    """The reading of Su et al. 2016 of a channel in a picture of the square field about the
    origin: the mean of the pixels of the channel that are above half of its maximum,
    within 40 um of its lumen and 0.3 fields from its point."""
    um = 1000.0 * field_mm / img.shape[0]
    rr, cc = np.indices(img.shape)
    x = (cc + 0.5) * um / 1000.0 - field_mm / 2
    y = field_mm / 2 - (rr + 0.5) * um / 1000.0
    point, tangent, normal = place
    across = ((x - point[0]) * normal[0] + (y - point[1]) * normal[1]) * 1000.0
    along = (x - point[0]) * tangent[0] + (y - point[1]) * tangent[1]
    band = (np.abs(across) <= width_um / 2 + 40.0) & (np.abs(along) <= 0.3 * field_mm)
    values = img[band]
    return float(values[values > 0.5 * values.max()].mean())


def su_channels(
    render: Renderer,
    steps_um: Sequence[float] = SU_STEPS_UM,
    widths_um: Sequence[float] = SU_WIDTHS_UM,
    angles: Sequence[float] = (4.0, 9.0),
    depth_um: float = 48.0,
) -> dict[str, dict[str, Any]]:
    """The channels of Su et al. 2016 as a renderer shows them: one round lumen of each
    width alone in a field of ``SU_SCANS`` sampling steps a side, read as
    :func:`channel_value` reads on the linear picture, the mean over the angles.

    ``render`` is given the phantom of each field and has to show it with ``SU_SCANS``
    A-scans a side, one volume and no noise; it gives ``"linear"``. Results by sampling
    step and width (the names are the numbers as text): ``values``,
    ``relative_to_widest`` (each width over the widest of its step: ``BENCH["B3"]`` at
    the first step) and ``plateau_by_step`` (the widest channel of a step over that of
    the first step: ``BENCH["B4"]``). Without a step or without a width there is
    nothing to read: ``ValueError``.
    """
    if not len(steps_um) or not len(widths_um):
        raise ValueError(
            "The channels are read at one sampling step or more (steps_um) and for one "
            f"width or more (widths_um); got {list(steps_um)!r} and {list(widths_um)!r}."
        )
    widest = max(widths_um)
    by_step: dict[str, dict[float, float]] = {}
    for step in steps_um:
        field = SU_SCANS * step / 1000.0
        values = {}
        for width in widths_um:
            collected = []
            for angle in angles:
                nodes, segments, meta, places = parallel_vessels(
                    [width], field, angle, depth_um
                )
                linear = np.asarray(render(nodes, segments, meta, 0)["linear"], dtype=float)
                collected.append(channel_value(linear, field, places[0], width))
            values[width] = float(np.mean(collected))
        by_step[str(step)] = values
    first = by_step[str(steps_um[0])]
    return {
        "values": {
            s: {str(int(w)): v for w, v in values.items()} for s, values in by_step.items()
        },
        "relative_to_widest": {
            s: {str(int(w)): values[w] / values[widest] for w in widths_um}
            for s, values in by_step.items()
        },
        "plateau_by_step": {
            s: values[widest] / first[widest] for s, values in by_step.items()
        },
    }


@_whatever_numpy_reports
def otsu_widths(
    img: np.ndarray, field_mm: float, places: Sequence[Place], lumens: Sequence[float]
) -> tuple[list[float], float]:
    """The reading of Yao et al. 2021 of the vessels of a phantom: the picture enlarged
    bilinearly to 0.8 um, one Otsu threshold for the whole of it, and for each vessel
    the area of the binary vessel in a band round it over the length of the band. Gives
    the widths in um and the threshold in grey levels. The enlarged picture and the places
    of its pixels take about 0.09 GB of memory per mm2 of the field, above what the
    process holds already: 0.8 GB for a field of 3 mm, with which a process that has
    rendered the picture stands at about 1 GB, and 3.2 GB for a field of 6 mm."""
    um = 1000.0 * field_mm / img.shape[0]
    big = ndimage.zoom(img.astype(float), um / 0.8, order=1, grid_mode=True, mode="nearest")
    level = float(threshold_otsu(big))
    binary = big > level
    scale = field_mm * 1000.0 / big.shape[0]
    rr, cc = np.indices(big.shape, dtype=np.float32)
    x = (cc + 0.5) * scale / 1000.0 - field_mm / 2
    y = field_mm / 2 - (rr + 0.5) * scale / 1000.0
    widths = []
    for (point, tangent, normal), lumen in zip(places, lumens):
        across = ((x - point[0]) * normal[0] + (y - point[1]) * normal[1]) * 1000.0
        along = (x - point[0]) * tangent[0] + (y - point[1]) * tangent[1]
        band = (np.abs(across) < lumen / 2 + 60.0) & (np.abs(along) < 0.3 * field_mm)
        widths.append(float(binary[band].sum() * scale * scale / (0.6 * field_mm * 1000.0)))
    return widths, level


def yao_widening(
    render: Renderer,
    field_mm: float = 3.0,
    spacing_um: float = 420.0,
    lumens: Sequence[float] = YAO_LUMENS_UM,
    angles: Sequence[float] = (10.0, 35.0),
    depth_um: float = 62.0,
    seed: int = 0,
) -> dict[str, Any]:
    """The vessels of Yao et al. 2021 as a renderer shows them: for each lumen the width by
    Otsu's threshold less the lumen (``otsu_widening_um``) and the width at half height
    less the lumen, the mean over the angles; the mean of the first over all lumens
    (``BENCH["B5"]`` at a sampling of 10 um), below 45 um and from 45 um; and the mean
    threshold. ``render`` gives ``"picture"``. The reading takes much memory
    (:func:`otsu_widths`): 0.8 GB at the 3 mm of the study, and more than 2 GB for a
    field wider than 4.7 mm."""
    per: dict[float, list[float]] = {lumen: [] for lumen in lumens}
    half: dict[float, list[float]] = {lumen: [] for lumen in lumens}
    levels = []
    for angle in angles:
        nodes, segments, meta, places = parallel_vessels(
            lumens, field_mm, angle, depth_um, spacing_um=spacing_um
        )
        img = np.asarray(render(nodes, segments, meta, seed)["picture"], dtype=float)
        widths, level = otsu_widths(img, field_mm, places, lumens)
        levels.append(level)
        for lumen, width, place in zip(lumens, widths, places):
            per[lumen].append(width - lumen)
            profiles, across, um = profiles_across(
                img, field_mm, *place, 0.5 * lumen + 70.0, 0.5 * field_mm
            )
            read = read_profile(profiles.mean(axis=0), across, lumen, um)
            half[lumen].append(read["fwhm_um"] - lumen)
    return {
        "otsu_level_grey": float(np.mean(levels)),
        "otsu_widening_um": {str(lumen): float(np.mean(per[lumen])) for lumen in lumens},
        "half_height_widening_um": {
            str(lumen): float(np.mean(half[lumen])) for lumen in lumens
        },
        "otsu_widening_all_um": float(np.mean([np.mean(v) for v in per.values()])),
        "otsu_widening_below_45_um": float(
            np.mean([np.mean(per[d]) for d in lumens if d < 45.0])
        ),
        "otsu_widening_from_45_um": float(
            np.mean([np.mean(per[d]) for d in lumens if d >= 45.0])
        ),
    }


@_whatever_numpy_reports
def gao_background(strength: float) -> tuple[float, float]:
    """Mean and SD of the decorrelation of the background of the avascular zone at a signal
    strength, by the two lines of Gao et al. 2016 (a wide vessel reads about 0.36)."""
    return 5.60e-5 * strength - 0.0391, 5.58e-6 * strength + 0.00215


@_whatever_numpy_reports
def background_levels(pictures: Sequence[np.ndarray], field_mm: float) -> dict[str, float]:
    """Level and spread of the background of pictures of a field without vessels, such as
    the linear pictures of several seeds: mean and SD within 0.14 mm of the centre
    (``zone_mean``, ``zone_sd``; the pit of an eye) and between 0.6 and 1.3 mm from it
    (``outside_mean``, ``outside_sd``)."""
    inside, outside = [], []
    for picture in pictures:
        img = np.asarray(picture, dtype=float)
        n = img.shape[0]
        rr, cc = np.indices(img.shape)
        radius = np.hypot(rr - (n - 1) / 2, cc - (n - 1) / 2) * field_mm / n
        inside.append(img[radius < 0.14])
        outside.append(img[(radius > 0.6) & (radius < 1.3)])
    a, b = np.concatenate(inside), np.concatenate(outside)
    return {
        "zone_mean": float(a.mean()),
        "zone_sd": float(a.std()),
        "outside_mean": float(b.mean()),
        "outside_sd": float(b.std()),
    }


@_whatever_numpy_reports
def background_by_strength(
    levels: Mapping[str, Mapping[str, float]], reference: str = "1067"
) -> dict[str, dict[str, float]]:
    """The background of :func:`background_levels` at several signal strengths, as Gao et
    al. 2016 give it: each mean over the mean at the reference strength
    (``zone_mean_relative``, ``outside_mean_relative``: ``BENCH["B6"]``) and each SD over
    its mean (``zone_sd_over_mean``, ``outside_sd_over_mean``: ``BENCH["B7"]``). NaN
    where a mean is 0."""
    nan = float("nan")
    ref = levels[reference]
    out: dict[str, dict[str, float]] = {}
    for where in ("zone", "outside"):
        mean, sd = f"{where}_mean", f"{where}_sd"
        out[f"{where}_mean_relative"] = {
            k: (v[mean] / ref[mean] if ref[mean] > 0 else nan) for k, v in levels.items()
        }
        out[f"{where}_sd_over_mean"] = {
            k: (v[sd] / v[mean] if v[mean] > 0 else nan) for k, v in levels.items()
        }
    return out
