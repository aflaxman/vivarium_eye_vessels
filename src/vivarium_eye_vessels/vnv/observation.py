"""Observation model: how a camera and an expert labeller turn vessels into a vessel mask.

A simulated network is a set of centrelines with true lumen calibers, every twig
continuous. A real HRF vessel mask is what an expert *drew* on a 3504 x 2336 photograph,
reduced by 4 with a majority vote to the 876 x 584 working image that statistics and
figures use. Comparing the two directly compares a vessel tree with a drawing of one.
This module makes the same kind of drawing from a node table, so that what remains
different is the network::

    from vivarium_eye_vessels.vnv import observation

    images = observation.render(nodes, frame="07_h", seed=0)
    images["all"], images["artery"], images["vein"], images["fov"]   # 584 x 876 booleans
    observation.frames()            # the 15 photographs whose frame can be borrowed
    observation.real_mask("07_h")   # the expert mask of that photograph, same reduction

What :func:`render` does:

1. **Frame.** The node table (mm; fovea at the origin, optic disc at positive x, +y
   superior) is placed in the frame of one real photograph: its fovea where that image's
   fovea is, never the frame centre; mirrored when that eye's disc is on the left (7 of
   the 15); under that image's field of view. The landmarks of the 15 photographs are
   packaged (``data/hrf_frames.json``), so nothing is downloaded: the field of view is
   the dataset's own mask when it is cached and its analytic form otherwise
   (:func:`native_fov`).
2. **Labeller.** The network is drawn at the native resolution of the photograph the way
   the experts drew (``PARAMS``): which stretches of a vessel are seen, how wide the
   stroke is, how ragged its edge.
3. **Reduction.** The native drawing gets exactly the reduction of the real masks
   (:func:`reduce`): a working pixel is vessel when more than half of its 4 x 4 block is.

**Scale.** One native pixel of an HRF photograph is ``UM_PER_NATIVE_PX`` = 5.2 um on the
retina (20.8 um per working pixel), uncertain by 5 %. Three derivations agree on
5.1-5.3 um: the camera's 60 degree field across the 3260 px circle (5.3 um at 0.288 mm
per degree); the disc-fovea distance of the 15 eyes, 912 px, against 4.76 mm in the
population (5.2 um); the disc diameters, 344 x 375 px, against 1.77 x 1.88 mm (5.1 um). A
45 degree field is excluded: it would put the mean disc-fovea distance at 3.7 mm. The
frame is then 18.2 x 12.1 mm and the field circle 17.0 mm across. Every parameter of the
labeller was measured in pixels of the photographs and is kept in pixels; physical
values follow through this one constant, here and in :func:`physical_params`. Lengths
that anatomy fixes are better expressed in disc-fovea distances, which do not carry the
uncertainty of the scale.

**The model is blind to anatomy.** It never adds, moves or bends a vessel and does not
know where the disc or the macula is. Stretch by stretch it decides only whether and how
wide a vessel is drawn, from its caliber and from local random noise. The same node
table, frame and seed always give the same picture.

**What a network must provide.** True lumen calibers, and twigs continued well below the
visibility threshold (to 3.5 px, 18 um, or thinner). The labeller stops following a twig
where its caliber falls below about 4.3 px (23 um); a tree that is itself cut near that
caliber ends blunt, and no drawing can restore its last stretch. A network must not break,
hide or dot its vessels to look like a mask: the dashes of thin vessels in working masks
are made by the majority vote acting on strokes 3-4.5 px wide. At native resolution a
real label is nearly one piece (3-17 components per eye).

**Known limits.**

- Labels 11-15 are hand-painted. The model reproduces their raggedness at the scale
  that survives the reduction, but real ragged labels are also jagged pixel by pixel and
  carry single-pixel specks (``rough`` 0.10-0.16 against about 0.06 in the model's
  drawings of those frames). This is not visible at working resolution.
- Real strokes come in whole brush sizes at every width. The model has the finest brush,
  the usual thin brush and a continuum above.
- One visibility threshold serves all frames. Real labels differ, partly the labeller
  and partly the eye: the caliber at which twigs end is 3.7-5.2 px between eyes, and the
  share of strokes under 4.5 px goes from 1 % (03_h) to 34 % (10_h).
- The calibers behind ``d_true_px`` and ``d50_px`` rest on labels 8.5-14.5 px wide being
  as wide as the blood column. If experts draw those 10 % wide, both are 10 % high.
- The optic disc is not treated specially. In real labels the share of the inner half
  of the disc that is labelled varies between eyes from 0.02 to 0.48, while the outer
  half (0.21-0.34) and the ring outside (0.17-0.24) are stable; whether that is the
  anatomy of the cup or the labeller cannot be told from the masks.
- Artery and vein are both kept where they overlap, as the artery/vein labels 05-15
  mark crossings. Labels 01-04 paint a crossing in one colour, and stretches that the
  experts left undetermined are not imitated.
- The eye is neither rotated to the photograph's disc-fovea angle nor scaled to its
  disc-fovea distance, so the simulated disc does not sit on the photograph's own. The
  retina is drawn flat at one scale; the change of scale towards the edge of a 60 degree
  field was not measured.
- ``pickup_ratio`` is the least well founded parameter (see ``PARAMS``).
"""

from __future__ import annotations

import json
import zlib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.vnv import reference_data

DATA_DIRECTORY = Path(__file__).resolve().parent / "data"

NATIVE_SHAPE = (2336, 3504)  # rows, columns of an HRF photograph
REDUCTION = 4  # native pixels per working pixel, along each axis
WORKING_SHAPE = (NATIVE_SHAPE[0] // REDUCTION, NATIVE_SHAPE[1] // REDUCTION)

UM_PER_NATIVE_PX = 5.2  # the one image scale (see the module docstring)
SCALE_RELATIVE_UNCERTAINTY = 0.05
MM_PER_NATIVE_PX = UM_PER_NATIVE_PX / 1000.0
UM_PER_WORKING_PX = UM_PER_NATIVE_PX * REDUCTION
MM_PER_WORKING_PX = MM_PER_NATIVE_PX * REDUCTION

# The labeller. Every value was measured on the 15 HRF expert masks and photographs at
# native resolution, in pixels. um and mm in the comments are at UM_PER_NATIVE_PX.
PARAMS: dict[str, float | None] = {
    # --- how wide a vessel is drawn -------------------------------------------------
    # Caliber (6.23 px, 32 um) above which a vessel is drawn at its true width. Below it
    # the stroke is d^2 / d_true_px wide: experts under-draw thin vessels (a vessel of
    # 4.3 px gets a 3 px stroke). Evidence: on the photographs the green absorbance
    # integrated across a vessel is conserved by blur and grows as the square of the
    # diameter (fitted exponent on resolved labels 1.5-2.1, median 2.0). Calibrated per
    # eye on labels 8.5-14.5 px wide, it gives the true caliber of the vessels under
    # strokes of each width: WIDTH_EVIDENCE_PX, which this law follows within 0.2 px.
    "d_true_px": 6.23,
    # The brush thin twigs are usually drawn with (21.8 um), kept to the twig's end.
    # Evidence: the free ends of labelled twigs are 4.24 px wide (median of 15 eyes;
    # 4.06-4.34 in nine of the masks 01-10) over their last 15 px and the same 15-30 px
    # further back, although the caliber there has faded to 4.6 px, which the width law
    # alone would draw 3.4 px wide. 12.8 % of all label length is 4.0-4.5 px wide.
    "w_usual_px": 4.2,
    # The finest brush (15.6 um), used for twigs that are thin throughout. Evidence:
    # 0.7 % of the label length is under 3 px wide, 3.9 % under 3.5 px and 7.3 % under
    # 4.0 px (means of masks 01-10); 14 % of the free ends are under 3.5 px wide.
    "w_min_px": 3.0,
    # "Thin throughout": the stroke would already be finer than usual this far upstream
    # on the same course (0.39 mm). Read off the real labels, not fitted.
    "brush_lag_px": 75.0,
    # --- which stretches of a vessel are seen ---------------------------------------
    # Caliber (4.34 px, 22.6 um) below which an expert stops following a vessel: the
    # median over places of a threshold that drifts. Evidence: the true caliber over
    # the last 30 px of the free ends of labelled twigs is 4.60 px (median of the 15
    # per-eye medians; mean 4.47, range 3.74-5.15; 49-229 ends per eye). A twig ends at
    # the first place where the drifting threshold exceeds its caliber, so ends sit
    # above the median threshold: with 4.34 px the model's own ends read 4.60 px. Beyond
    # a real end the integrated absorbance is 11 % of the value inside (1-2 % beside the
    # vessel): labels end where the vessel stops being detectable. Three standard
    # deviations of the background texture over 30 px correspond to 4.2 px.
    "d50_px": 4.34,
    # Spread of that threshold from place to place, as the standard deviation of its
    # logarithm (5-95 %: 3.9-4.9 px). Not resolved by the data: within an eye the spread
    # of the end calibers (quartiles 3.9 and 5.1 px) is what measurement noise alone
    # gives, and between eyes the medians vary by 9 %. 0.07 is a judgement inside that.
    "vis_sigma": 0.07,
    # Distance over which the threshold persists (0.49 mm): it is a smooth random field
    # over the image whose correlation falls to 1/e at this distance, so stretches of a
    # vessel are seen or missed in runs and neighbours share their fate. Evidence: the
    # 105 detached pieces of the 15 real labels are 126 px long in the median (quartiles
    # 74 and 230 px).
    "vis_corr_px": 94.0,
    # A vessel that was lost is picked up again only where it is this much above the
    # threshold. The least well founded number here: detached pieces of real labels are
    # somewhat wider than the thinnest attached twigs, and with 1.15 the native drawings
    # of test networks hold 2-10 detached pieces where real labels hold 1-13 (median
    # 8); without the rule they held 46-53.
    "pickup_ratio": 1.15,
    # Longest gap after which a vessel is still picked up again (0.49 mm); further on
    # nothing downstream is drawn. Evidence: the gap between a detached piece and the
    # rest of a real label is 15 px in the median, 68 px at the 90th percentile and
    # 83 px at the 95th.
    "gap_max_px": 94.0,
    # Shortest detached piece that is drawn (0.10 mm). Evidence: 2 of the 105 detached
    # pieces of the real labels are shorter (16 and 17 px).
    "min_dash_px": 19.0,
    # --- how ragged the edge of the stroke is ---------------------------------------
    # Standard deviation of the displacement of each edge of the stroke, left and right
    # independently. None takes it from the wobble of the frame's own expert mask
    # (edge_jitter_px): 0-0.19 px for the smooth strokes of masks 01-10 and 0.50-0.79 px
    # for the hand-painted masks 11-15.
    "edge_jitter_px": None,
    # Length along the vessel over which an edge wobbles.
    "edge_corr_px": 4.0,
    # --- numerics -------------------------------------------------------------------
    "step_px": 1.0,  # spacing of the brush stamps along a vessel
}

# Stroke width (px) and true caliber (px) of the vessels drawn with it: medians over the
# 15 eyes of the photographic calibration (between-eye standard deviation 0.3-0.5 px).
WIDTH_EVIDENCE_PX: tuple[tuple[float, float], ...] = (
    (3.0, 4.38),
    (3.6, 4.55),
    (4.1, 5.06),
    (4.4, 5.13),
    (5.2, 5.75),
    (6.0, 6.17),
    (7.1, 7.15),
    (8.1, 8.00),
)

# Edge raggedness from the measured wobble of a mask (``wobble`` in frame_info): a stroke
# with perfectly even edges reads WOBBLE_BASE, and the gain was set so that real masks,
# vectorised and drawn again, keep their fragmentation at working resolution.
WOBBLE_BASE, WOBBLE_GAIN = 0.40, 0.58

# Parameters may also be given in physical units; they convert through the image scale.
PHYSICAL_ALIASES: dict[str, tuple[str, float]] = {
    "d_true_um": ("d_true_px", UM_PER_NATIVE_PX),
    "d50_um": ("d50_px", UM_PER_NATIVE_PX),
    "w_usual_um": ("w_usual_px", UM_PER_NATIVE_PX),
    "w_min_um": ("w_min_px", UM_PER_NATIVE_PX),
    "brush_lag_mm": ("brush_lag_px", MM_PER_NATIVE_PX),
    "vis_corr_mm": ("vis_corr_px", MM_PER_NATIVE_PX),
    "gap_max_mm": ("gap_max_px", MM_PER_NATIVE_PX),
    "min_dash_mm": ("min_dash_px", MM_PER_NATIVE_PX),
}

# The field of view of the camera in the frame: the circle of frame_info (fitted to the
# boundary pixels of the dataset's masks, whose pixels reach FIELD_EDGE_PX beyond it), cut
# by the frame, plus the camera's orientation tab, a disc that overlaps the circle at its
# upper right. In all 15 masks the tab has a radius of 91.9 +/- 0.2 px (drawn half a pixel
# larger, for the same reason), with its centre 34.6 +/- 0.5 px inside the circle at
# 37.7 +/- 0.1 degrees above the horizontal. This field differs from the dataset's masks
# in 0.03 % of their pixels (0.04 % at most); the bare circle cut by the frame, in 0.16 %.
FIELD_EDGE_PX = 0.75
FIELD_TAB_ANGLE_DEG = 37.7
FIELD_TAB_INSET_PX = 34.6
FIELD_TAB_RADIUS_PX = 92.4

FIELD_SOURCES = ("auto", "real", "analytic")

ARTERY_RGB = (200, 30, 30)
VEIN_RGB = (40, 70, 200)
BOTH_RGB = (30, 150, 30)
OUTSIDE_FIELD_GREY = 128


# ----------------------------------------------------------------------------
# parameters
# ----------------------------------------------------------------------------
def resolve_params(params: dict | None = None) -> dict[str, float | None]:
    """``PARAMS`` with ``params`` laid over it, every length in native pixels.

    Overrides are named as in ``PARAMS`` or by a physical alias (``d50_um``,
    ``d_true_um``, ``w_usual_um``, ``w_min_um``, ``brush_lag_mm``, ``vis_corr_mm``,
    ``gap_max_mm``, ``min_dash_mm``), which converts through the image scale.
    """
    resolved = dict(PARAMS)
    for name, value in (params or {}).items():
        if name in PHYSICAL_ALIASES:
            name, unit = PHYSICAL_ALIASES[name]
            value = None if value is None else float(value) / unit
        if name not in PARAMS:
            raise ValueError(
                f"Unknown observation parameter {name!r}. The parameters are "
                f"{sorted(PARAMS)}; physical aliases are {sorted(PHYSICAL_ALIASES)}."
            )
        resolved[name] = value
    return resolved


def physical_params(params: dict | None = None) -> dict[str, float | None]:
    """The parameters in force with their lengths in um and mm at the image scale."""
    resolved = resolve_params(params)
    physical = {
        alias: None if resolved[name] is None else resolved[name] * unit
        for alias, (name, unit) in PHYSICAL_ALIASES.items()
    }
    aliased = {name for name, _ in PHYSICAL_ALIASES.values()}
    physical.update({name: value for name, value in resolved.items() if name not in aliased})
    return physical


# ----------------------------------------------------------------------------
# frames
# ----------------------------------------------------------------------------
@lru_cache(maxsize=1)
def _frame_table() -> dict[str, dict]:
    with open(DATA_DIRECTORY / "hrf_frames.json") as f:
        return json.load(f)["frames"]


def _frame(frame: str) -> dict:
    table = _frame_table()
    if frame not in table:
        raise ValueError(f"Unknown frame {frame!r}. The frames are {sorted(table)}.")
    return table[frame]


def frames() -> list[str]:
    """Names of the real photographs whose frame a simulated eye can be placed in."""
    return sorted(_frame_table())


def frame_for_seed(seed: int) -> str:
    """A frame for a simulated eye when none is asked for: seeds take the frames in turn."""
    names = frames()
    return names[int(seed) % len(names)]


def frame_info(frame: str) -> dict:
    """Landmarks of one photograph, in native pixels (x is the column, y the row).

    ``fovea_x, fovea_y``; ``disc_cx, disc_cy, disc_dh, disc_dv`` (centre, horizontal and
    vertical diameter of the optic disc); ``disc_on_right`` (the side of the disc: False
    for an eye that the model draws mirrored); ``fov_cx, fov_cy, fov_diameter`` (the
    circle of the camera's field of view); and descriptors of the expert label:
    ``wobble`` (raggedness of thin strokes, which sets the edge jitter), ``rough``
    (raggedness of the edge of wide labels) and ``thin_share`` (share of the label length
    drawn with the finest brush). ``data/hrf_frames.json`` says how each was measured.
    """
    return dict(_frame(frame))


def edge_jitter_px(frame: str) -> float:
    """The edge raggedness the model draws with in one frame, from the frame's own mask."""
    wobble = float(_frame(frame)["wobble"])
    return WOBBLE_GAIN * float(np.sqrt(max(wobble**2 - WOBBLE_BASE**2, 0.0)))


def to_native(
    x_mm: np.ndarray | float, y_mm: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Eye coordinates (mm, fovea at the origin, disc at +x, +y superior) to native
    (column, row) in the frame of a photograph."""
    info = _frame(frame)
    side = 1.0 if info["disc_on_right"] else -1.0
    col = info["fovea_x"] + side * np.asarray(x_mm, dtype=float) / MM_PER_NATIVE_PX
    row = info["fovea_y"] - np.asarray(y_mm, dtype=float) / MM_PER_NATIVE_PX
    return col, row


def from_native(
    col: np.ndarray | float, row: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Inverse of :func:`to_native`."""
    info = _frame(frame)
    side = 1.0 if info["disc_on_right"] else -1.0
    x_mm = side * (np.asarray(col, dtype=float) - info["fovea_x"]) * MM_PER_NATIVE_PX
    y_mm = (info["fovea_y"] - np.asarray(row, dtype=float)) * MM_PER_NATIVE_PX
    return x_mm, y_mm


def native_to_working(
    col: np.ndarray | float, row: np.ndarray | float
) -> tuple[np.ndarray, np.ndarray]:
    """Native (column, row) to working (column, row): the centre of working pixel 0 is
    the middle of native pixels 0 to 3."""
    offset = (REDUCTION - 1) / 2.0
    return (
        (np.asarray(col, dtype=float) - offset) / REDUCTION,
        (np.asarray(row, dtype=float) - offset) / REDUCTION,
    )


def to_working(
    x_mm: np.ndarray | float, y_mm: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Eye coordinates (mm) to (column, row) of the working image of a frame."""
    return native_to_working(*to_native(x_mm, y_mm, frame))


def from_working(
    col: np.ndarray | float, row: np.ndarray | float, frame: str
) -> tuple[np.ndarray, np.ndarray]:
    """Inverse of :func:`to_working`."""
    offset = (REDUCTION - 1) / 2.0
    return from_native(
        np.asarray(col, dtype=float) * REDUCTION + offset,
        np.asarray(row, dtype=float) * REDUCTION + offset,
        frame,
    )


def frame_landmarks(frame: str) -> dict[str, float | bool]:
    """Fovea and optic disc of a real photograph in working pixels.

    ``fovea_col, fovea_row, disc_col, disc_row``, the disc diameters ``disc_dh, disc_dv``
    and the disc-fovea distance ``dfd`` (all working px), and ``disc_on_right``.
    """
    info = _frame(frame)
    fovea_col, fovea_row = native_to_working(info["fovea_x"], info["fovea_y"])
    disc_col, disc_row = native_to_working(info["disc_cx"], info["disc_cy"])
    return {
        "fovea_col": float(fovea_col),
        "fovea_row": float(fovea_row),
        "disc_col": float(disc_col),
        "disc_row": float(disc_row),
        "disc_dh": info["disc_dh"] / REDUCTION,
        "disc_dv": info["disc_dv"] / REDUCTION,
        "dfd": float(np.hypot(disc_col - fovea_col, disc_row - fovea_row)),
        "disc_on_right": bool(info["disc_on_right"]),
    }


def network_landmarks(nodes: pd.DataFrame, frame: str) -> dict[str, float | bool]:
    """Where the fovea and the optic disc of a simulated eye land in a frame.

    The same entries as :func:`frame_landmarks`, read from ``nodes.attrs["anat"]``
    (``disc``, ``disc_radius`` and ``fovea`` in mm) instead of from the photograph.
    """
    anatomy = nodes.attrs["anat"]
    fovea_col, fovea_row = to_working(anatomy["fovea"][0], anatomy["fovea"][1], frame)
    disc_col, disc_row = to_working(anatomy["disc"][0], anatomy["disc"][1], frame)
    diameter = 2.0 * float(anatomy["disc_radius"]) / MM_PER_WORKING_PX
    return {
        "fovea_col": float(fovea_col),
        "fovea_row": float(fovea_row),
        "disc_col": float(disc_col),
        "disc_row": float(disc_row),
        "disc_dh": diameter,
        "disc_dv": diameter,
        "dfd": float(np.hypot(disc_col - fovea_col, disc_row - fovea_row)),
        "disc_on_right": bool(disc_col > fovea_col),
    }


# ----------------------------------------------------------------------------
# field of view
# ----------------------------------------------------------------------------
def analytic_fov(frame: str) -> np.ndarray:
    """The camera's field of view at native resolution from the packaged circle alone:
    the circle cut by the frame, plus the orientation tab (see ``FIELD_TAB_ANGLE_DEG``)."""
    info = _frame(frame)
    radius = info["fov_diameter"] / 2.0
    rows = np.arange(NATIVE_SHAPE[0], dtype=float)[:, None]
    cols = np.arange(NATIVE_SHAPE[1], dtype=float)[None, :]
    field = (cols - info["fov_cx"]) ** 2 + (rows - info["fov_cy"]) ** 2 <= (
        radius + FIELD_EDGE_PX
    ) ** 2
    angle = np.deg2rad(FIELD_TAB_ANGLE_DEG)
    reach = radius - FIELD_TAB_INSET_PX
    tab_col = info["fov_cx"] + reach * np.cos(angle)
    tab_row = info["fov_cy"] - reach * np.sin(angle)
    field |= (cols - tab_col) ** 2 + (rows - tab_row) ** 2 <= FIELD_TAB_RADIUS_PX**2
    return field


def field_source(source: str = "auto") -> str:
    """Which field of view ``source`` stands for now: "real" or "analytic".

    "auto" is the dataset's own masks when those of all the frames are cached
    (:func:`reference_data.fetch_hrf_fov_masks`) and the analytic field otherwise;
    nothing is downloaded to find out.
    """
    if source not in FIELD_SOURCES:
        raise ValueError(f"The field of view is one of {FIELD_SOURCES}, got {source!r}.")
    if source != "auto":
        return source
    try:
        cached = {path.name for path in reference_data.fetch_hrf_fov_masks(download=False)}
    except reference_data.ReferenceDataUnavailable:
        return "analytic"
    complete = all(f"{frame}_mask.tif" in cached for frame in frames())
    return "real" if complete else "analytic"


@lru_cache(maxsize=4)
def _native_fov(frame: str, source: str, cache_directory: Path) -> np.ndarray:
    if source == "analytic":
        field = analytic_fov(frame)
    else:
        path = reference_data.hrf_fov_mask_path(frame, download=False)
        field = reference_data.load_fov_mask(path)
        if field.shape != NATIVE_SHAPE:
            raise ValueError(
                f"The field-of-view mask of {frame} is {field.shape}, not {NATIVE_SHAPE}."
            )
    field.flags.writeable = False
    return field


def native_fov(frame: str, source: str = "auto") -> np.ndarray:
    """The camera's field of view in one photograph at native resolution (read-only).

    ``source`` is "real" (the dataset's mask, which must be cached), "analytic" (from
    the packaged circle, :func:`analytic_fov`) or "auto" (real when cached, else
    analytic). The two differ along the rim only, by about 0.03 % of the field.
    """
    _frame(frame)
    return _native_fov(frame, field_source(source), reference_data.get_cache_dir())


@lru_cache(maxsize=64)
def _working_fov(frame: str, source: str, cache_directory: Path) -> np.ndarray:
    field = reduce(_native_fov(frame, source, cache_directory))
    field.flags.writeable = False
    return field


def working_fov(frame: str, source: str = "auto") -> np.ndarray:
    """The camera's field of view in one photograph at working resolution (read-only)."""
    _frame(frame)
    return _working_fov(frame, field_source(source), reference_data.get_cache_dir())


def common_fov(source: str = "auto") -> np.ndarray:
    """The working pixels inside the field of view of every one of the 15 photographs."""
    common = np.ones(WORKING_SHAPE, dtype=bool)
    for frame in frames():
        common &= working_fov(frame, source)
    return common


# ----------------------------------------------------------------------------
# reduction and real masks
# ----------------------------------------------------------------------------
def reduce(native: np.ndarray) -> np.ndarray:
    """Native label to working image: the reduction that the real masks get.

    Blocks of 4 x 4 native pixels are averaged and a working pixel is vessel when more
    than half of its block is (a tie is not). ``native`` is boolean or a grey-level
    label with values up to 255, as some of the real masks are stored.
    """
    native = np.asarray(native)
    rows, cols = native.shape[0] // REDUCTION, native.shape[1] // REDUCTION
    blocks = native[: rows * REDUCTION, : cols * REDUCTION]
    if native.dtype == bool:
        counts = blocks.reshape(rows, REDUCTION, cols, REDUCTION).sum(axis=(1, 3))
        return 2 * counts > REDUCTION**2
    label = blocks.astype(float)
    if label.max() > 1:
        label = label / 255.0
    return label.reshape(rows, REDUCTION, cols, REDUCTION).mean(axis=(1, 3)) > 0.5


def real_mask(frame: str, download: bool = True) -> np.ndarray:
    """The expert vessel mask of one photograph at working resolution.

    The whole frame as labelled; intersect it with :func:`working_fov` as for a
    rendering. Raises ``reference_data.ReferenceDataUnavailable`` when the HRF masks
    are neither cached nor, with ``download``, obtainable.
    """
    _frame(frame)
    return reduce(reference_data.load_mask(reference_data.hrf_mask_path(frame, download)))


def real_artery_vein(frame: str, download: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """The expert artery and vein labels of one photograph at working resolution.

    Pixels that the label marks as both (crossings, and stretches left undetermined)
    are in both images.
    """
    _frame(frame)
    path = reference_data.hrf_av_label_path(frame, download)
    artery, vein = reference_data.load_av_label(path)
    return reduce(artery), reduce(vein)


# ----------------------------------------------------------------------------
# the labeller
# ----------------------------------------------------------------------------
def drawn_width_px(d_px: np.ndarray | float, params: dict | None = None) -> np.ndarray:
    """Width (native px) of the stroke an expert draws for a vessel of true lumen
    diameter ``d_px``: the width law alone, with the finest brush as its floor. Along a
    twig the stroke may be held wider (the usual thin brush; see ``PARAMS``)."""
    p = resolve_params(params)
    return np.maximum(_width_law_px(np.asarray(d_px, dtype=float), p), p["w_min_px"])


def drawn_width_um(d_um: np.ndarray | float, params: dict | None = None) -> np.ndarray:
    """:func:`drawn_width_px` in um: the width an expert draws a vessel of true lumen
    diameter ``d_um``, at the image scale ``UM_PER_NATIVE_PX``."""
    d_px = np.asarray(d_um, dtype=float) / UM_PER_NATIVE_PX
    return drawn_width_px(d_px, params) * UM_PER_NATIVE_PX


def _width_law_px(d_px: np.ndarray, p: dict) -> np.ndarray:
    """True width above ``d_true_px``, ``d^2 / d_true_px`` below it."""
    if p["d_true_px"] <= 0:
        return d_px
    return d_px * np.minimum(1.0, d_px / p["d_true_px"])


@dataclass
class _Stamps:
    """Brush stamps along every vessel course of a network, in native pixels.

    A course starts where a vessel leaves its parent and follows the widest child at
    every branch point. Stamps are stored course after course.
    """

    x: np.ndarray  # column of every stamp
    y: np.ndarray  # row of every stamp
    diameter: np.ndarray  # true lumen diameter of the vessel at the stamp
    vtype: np.ndarray  # ARTERY or VEIN
    course: np.ndarray  # index of the course of every stamp
    first: np.ndarray  # per course: index of its first stamp
    count: np.ndarray  # per course: number of stamps
    step: np.ndarray  # per course: distance between its stamps
    parent_stamp: np.ndarray  # per course: stamp of the parent course it leaves; -1 at a root


def _courses(parent: np.ndarray, radius: np.ndarray) -> list[list[int]]:
    """Vessel courses as lists of node positions, each led by the node it leaves."""
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    widest = np.full(n, -1, dtype=np.int64)
    if len(child):
        order = child[np.lexsort((-child, radius[child], parent[child]))]
        last = np.r_[parent[order][1:] != parent[order][:-1], True]
        widest[parent[order][last]] = order[last]
    continues = np.zeros(n, dtype=bool)
    continues[child] = (widest[parent[child]] == child) & (parent[parent[child]] >= 0)
    widest_of, parent_of = widest.tolist(), parent.tolist()
    courses = []
    for head in np.flatnonzero((parent >= 0) & ~continues).tolist():
        course = [parent_of[head], head]
        following = widest_of[head]
        while following >= 0:
            course.append(following)
            following = widest_of[following]
        courses.append(course)
    return courses


def _stamps(nodes: pd.DataFrame, frame: str, step_px: float) -> _Stamps | None:
    """Brush-stamp positions along every superficial vessel, with caliber and type."""
    if "layer" in nodes.columns:
        nodes = nodes[nodes["layer"].to_numpy() == 0]
    n = len(nodes)
    parent_id = nodes["parent"].to_numpy()
    parent = np.where(parent_id >= 0, nodes.index.get_indexer(parent_id), -1).astype(np.int64)
    radius = nodes["radius"].to_numpy(dtype=float)
    vtype = nodes["vtype"].to_numpy(dtype=int)
    col, row = to_native(
        nodes["x"].to_numpy(dtype=float), nodes["y"].to_numpy(dtype=float), frame
    )
    courses = _courses(parent, radius)
    is_link = [False] * len(courses)
    if "link" in nodes.columns:
        # an anastomosis is drawn as a segment with the caliber of the node it leaves
        link = nodes["link"].to_numpy()
        joined = np.flatnonzero(link >= 0)
        target = nodes.index.get_indexer(link[joined])
        for start, end in zip(joined[target >= 0].tolist(), target[target >= 0].tolist()):
            courses.append([start, end])
            is_link.append(True)
    if not courses:
        return None

    length_nodes = np.array([len(course) for course in courses])
    sequence = np.concatenate([np.asarray(course, dtype=np.int64) for course in courses])
    n_courses = len(courses)
    course_of_vertex = np.repeat(np.arange(n_courses), length_nodes)
    start = np.cumsum(length_nodes) - length_nodes
    x_vertex, y_vertex = col[sequence], row[sequence]
    segment = np.hypot(np.diff(x_vertex), np.diff(y_vertex))
    segment[start[1:] - 1] = 0.0
    cumulative = np.r_[0.0, np.cumsum(segment)]
    arc_vertex = cumulative - cumulative[start][course_of_vertex]
    length = arc_vertex[start + length_nodes - 1]

    count = np.maximum(np.ceil(length / step_px).astype(np.int64), 1) + 1
    step = length / (count - 1)
    first = np.cumsum(count) - count
    course = np.repeat(np.arange(n_courses), count)
    arc_stamp = (np.arange(int(count.sum())) - first[course]) * step[course]
    # one increasing coordinate over all courses, so that one interpolation serves them all
    offset = np.cumsum(length + 1.0) - (length + 1.0)
    along_vertex = arc_vertex + offset[course_of_vertex]
    along_stamp = arc_stamp + offset[course]
    x = np.interp(along_stamp, along_vertex, x_vertex)
    y = np.interp(along_stamp, along_vertex, y_vertex)
    # a stamp has the caliber of the segment it lies on, which is that of its downstream node
    downstream = np.clip(
        np.searchsorted(along_vertex, along_stamp, side="right"),
        start[course] + 1,
        start[course] + length_nodes[course] - 1,
    )
    node = sequence[downstream]
    link_course = np.asarray(is_link)
    if link_course.any():
        node = np.where(link_course[course], sequence[start[course]], node)

    # the stamp at which every node sits on its own course: where its side branches start
    inner = np.ones(len(sequence), dtype=bool)
    inner[start] = False
    inner &= ~link_course[course_of_vertex]
    stamp_of_node = np.full(n, -1, dtype=np.int64)
    safe_step = np.where(step > 0, step, 1.0)
    stamp_of_node[sequence[inner]] = first[course_of_vertex[inner]] + np.rint(
        arc_vertex[inner] / safe_step[course_of_vertex[inner]]
    ).astype(np.int64)
    return _Stamps(
        x=x,
        y=y,
        diameter=2.0 * radius[node] / MM_PER_NATIVE_PX,
        vtype=vtype[node],
        course=course,
        first=first,
        count=count,
        step=step,
        parent_stamp=stamp_of_node[sequence[start]],
    )


def _smooth_field(
    rng: np.random.Generator, shape: tuple[int, int], corr_px: float
) -> tuple[np.ndarray, float]:
    """A unit-variance Gaussian random field on a coarse grid (cell = corr_px / 4) whose
    correlation falls to 1/e at ``corr_px``."""
    cell = max(corr_px / 4.0, 1.0)
    rows, cols = int(shape[0] / cell) + 3, int(shape[1] / cell) + 3
    field = ndimage.gaussian_filter(rng.standard_normal((rows, cols)), 2.0, mode="wrap")
    return field / field.std(), cell


def _stroke_width_px(stamps: _Stamps, p: dict) -> np.ndarray:
    """Width (native px) of the stroke at every stamp.

    The width law gives the stroke for the local caliber. Experts do not thin the stroke
    as a twig fades towards its end: a twig keeps the usual thin brush (``w_usual_px``)
    unless it was already finer than that ``brush_lag_px`` upstream on the same course,
    in which case it is drawn with the finest brush (``w_min_px``).
    """
    law = _width_law_px(stamps.diameter, p)
    lag = np.rint(p["brush_lag_px"] / np.maximum(stamps.step, 1e-6)).astype(np.int64)
    course = stamps.course
    upstream = np.maximum(np.arange(len(law)) - lag[course], stamps.first[course])
    usual = law[upstream] >= 0.5 * (p["w_min_px"] + p["w_usual_px"])
    floor = np.where(usual, max(p["w_usual_px"], p["w_min_px"]), p["w_min_px"])
    return np.maximum(law, floor)


def _trace(
    seen: np.ndarray,
    strong: np.ndarray,
    stamps: _Stamps,
    gap_max_px: float,
    min_dash_px: float,
) -> np.ndarray:
    """What the expert draws, given where each vessel is above the local threshold
    (``seen``) and clearly above it (``strong``).

    A vessel is followed from its parent outward for as long as it is seen. Once lost it
    is picked up again only where it is clearly visible, and only within ``gap_max_px``
    of where it was lost; beyond that nothing downstream is drawn. Pieces shorter than
    ``min_dash_px`` that end by fading out are not drawn.
    """
    first, count, step = stamps.first, stamps.count, stamps.step
    n_courses = len(first)
    parent_stamp = stamps.parent_stamp
    drawn = seen.copy()
    # unseen distance since the last drawn stamp; infinite once the vessel is lost for good
    gap = np.zeros(len(seen))
    all_seen = np.minimum.reduceat(seen.astype(np.int8), first) > 0
    # courses from the roots outwards: a side branch comes after the course it leaves
    parent_course = np.where(
        parent_stamp >= 0, stamps.course[np.maximum(parent_stamp, 0)], -1
    )
    depth = np.zeros(n_courses, dtype=np.int64)
    branches = np.flatnonzero(parent_course >= 0)
    for _ in range(n_courses):
        deeper = depth[parent_course[branches]] + 1
        if np.array_equal(deeper, depth[branches]):
            break
        depth[branches] = deeper
    for k in np.argsort(depth, kind="stable").tolist():
        a, b = int(first[k]), int(first[k] + count[k])
        gap_at_start = gap[parent_stamp[k]] if parent_stamp[k] >= 0 else 0.0
        if gap_at_start == 0.0 and all_seen[k]:
            continue
        if not np.isfinite(gap_at_start):
            drawn[a:b] = False
            gap[a:b] = np.inf
            continue
        position = np.arange(b - a)
        # 1: picked up, 0: state kept, -1: lost
        event = np.where(strong[a:b], 1, np.where(seen[a:b], 0, -1))
        last_event = np.maximum.accumulate(np.where(event != 0, position, -1))
        on = np.where(
            last_event >= 0, event[np.maximum(last_event, 0)] > 0, gap_at_start == 0.0
        )
        last_on = np.maximum.accumulate(np.where(on, position, -1))
        unseen = np.where(
            last_on >= 0, (position - last_on) * step[k], gap_at_start + position * step[k]
        )
        lost = unseen > gap_max_px
        if lost.any():
            beyond = int(np.argmax(lost))
            unseen[beyond:] = np.inf
            on[beyond:] = False
        edge = np.diff(np.r_[0, on.astype(np.int8), 0])
        begins, ends = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
        for begin, end in zip(begins.tolist(), ends.tolist()):
            if end < b - a and (end - begin) * step[k] < min_dash_px:
                on[begin:end] = False
        drawn[a:b] = on
        gap[a:b] = unseen
    return drawn


def _stamp(
    shape: tuple[int, int], cx: np.ndarray, cy: np.ndarray, r: np.ndarray
) -> np.ndarray:
    """Union of brush stamps: a pixel is label when its centre is inside a disc (cx, cy, r)."""
    rows, cols = shape
    if len(cx) == 0:
        return np.zeros(shape, dtype=bool)
    order = np.argsort(-r)
    cx, cy, r = cx[order], cy[order], r[order]
    row_centre = np.rint(cy).astype(np.int64)
    r_squared = r * r
    starts, ends = [], []
    reach = int(np.ceil(r[0])) + 1
    for offset in range(-reach, reach + 1):
        # the discs are sorted by radius: only the first few are large enough for this row
        n_active = int(np.searchsorted(-r, -(abs(offset) - 0.5), side="right"))
        if n_active == 0:
            continue
        row = row_centre[:n_active] + offset
        half_squared = r_squared[:n_active] - (row - cy[:n_active]) ** 2
        ok = (half_squared > 0) & (row >= 0) & (row < rows)
        if not ok.any():
            continue
        half = np.sqrt(half_squared[ok])
        centre = cx[:n_active][ok]
        span_start = np.clip(np.ceil(centre - half).astype(np.int64), 0, cols)
        span_end = np.clip(np.floor(centre + half).astype(np.int64) + 1, 0, cols)
        good = span_end > span_start
        base = row[ok][good] * (cols + 1)
        starts.append(base + span_start[good])
        ends.append(base + span_end[good])
    if not starts:
        return np.zeros(shape, dtype=bool)
    size = rows * (cols + 1)
    covering = np.bincount(np.concatenate(starts), minlength=size).astype(np.int32)
    covering -= np.bincount(np.concatenate(ends), minlength=size).astype(np.int32)
    return np.cumsum(covering.reshape(rows, cols + 1), axis=1)[:, :cols] > 0


def draw_native(
    nodes: pd.DataFrame,
    frame: str = "01_h",
    seed: int = 0,
    params: dict | None = None,
    field: str = "auto",
) -> dict[str, np.ndarray]:
    """The label an expert would have drawn on the photograph ``frame``, at native
    resolution.

    Returns the boolean images "artery" and "vein" (2336 x 3504), cut to the camera's
    field of view, and that field as "fov". ``seed`` seeds the labeller's noise (where
    the visibility threshold drifts, how the edges wobble); ``params`` overrides entries
    of ``PARAMS``; ``field`` chooses the field of view (:func:`native_fov`).
    """
    p = resolve_params(params)
    fov = native_fov(frame, field)
    rng = np.random.default_rng([int(seed), zlib.crc32(frame.encode())])
    drawing = {
        "artery": np.zeros(NATIVE_SHAPE, dtype=bool),
        "vein": np.zeros(NATIVE_SHAPE, dtype=bool),
        "fov": fov,
    }
    with np.errstate(all="ignore"):
        stamps = _stamps(nodes, frame, p["step_px"])
        if stamps is None:
            return drawing
        x, y = stamps.x, stamps.y
        # 1. which stretches are seen: caliber against a threshold that drifts with place
        if p["d50_px"] > 0:
            threshold, cell = _smooth_field(rng, NATIVE_SHAPE, p["vis_corr_px"])
            drift = ndimage.map_coordinates(
                threshold, [y / cell + 1.0, x / cell + 1.0], order=1, mode="nearest"
            )
            excess = (
                np.log(np.maximum(stamps.diameter, 1e-9))
                - np.log(p["d50_px"])
                - p["vis_sigma"] * drift
            )
            drawn = _trace(
                excess > 0,
                excess > np.log(p["pickup_ratio"]),
                stamps,
                p["gap_max_px"],
                p["min_dash_px"],
            )
        else:
            drawn = np.ones(len(x), dtype=bool)
        # 2. how wide: the brush
        half = 0.5 * _stroke_width_px(stamps, p)
        # 3. how ragged: each edge of the stroke wobbles on its own along the vessel
        jitter = p["edge_jitter_px"]
        if jitter is None:
            jitter = edge_jitter_px(frame)
        if jitter > 0:
            scale = p["edge_corr_px"] / p["step_px"]
            gain = np.sqrt(2.0 * np.sqrt(np.pi) * scale) * jitter
            left = ndimage.gaussian_filter1d(rng.standard_normal(len(x)), scale, mode="wrap")
            right = ndimage.gaussian_filter1d(rng.standard_normal(len(x)), scale, mode="wrap")
            left, right = left * gain, right * gain
            same_next = np.r_[stamps.course[1:] == stamps.course[:-1], False]
            same_previous = np.r_[False, same_next[:-1]]
            tangent_x = np.where(same_next, np.r_[x[1:], 0] - x, 0) + np.where(
                same_previous, x - np.r_[0, x[:-1]], 0
            )
            tangent_y = np.where(same_next, np.r_[y[1:], 0] - y, 0) + np.where(
                same_previous, y - np.r_[0, y[:-1]], 0
            )
            norm = np.maximum(np.hypot(tangent_x, tangent_y), 1e-9)
            shift = 0.5 * (left - right)
            x = x - shift * tangent_y / norm
            y = y + shift * tangent_x / norm
            half = np.maximum(half + 0.5 * (left + right), np.minimum(half, 1.0))
        margin = 40
        keep = (
            drawn
            & (x > -margin)
            & (x < NATIVE_SHAPE[1] + margin)
            & (y > -margin)
            & (y < NATIVE_SHAPE[0] + margin)
        )
        for key, vessel_type in (("artery", ARTERY), ("vein", VEIN)):
            chosen = keep & (stamps.vtype == vessel_type)
            drawing[key] = _stamp(NATIVE_SHAPE, x[chosen], y[chosen], half[chosen]) & fov
    return drawing


def render(
    nodes: pd.DataFrame,
    frame: str = "01_h",
    seed: int = 0,
    params: dict | None = None,
    return_native: bool = False,
    field: str = "auto",
) -> dict[str, np.ndarray]:
    """Working-resolution images of a node table as an HRF expert mask would show it.

    Returns the boolean images "all", "artery" and "vein" (584 x 876), cut to the
    camera's field of view, and that field as "fov". ``return_native`` adds the native
    drawings as "native_artery", "native_vein" and "native_fov". The arguments are those
    of :func:`draw_native`.
    """
    native = draw_native(nodes, frame, seed, params, field)
    fov = working_fov(frame, field)
    images = {
        "all": reduce(native["artery"] | native["vein"]) & fov,
        "artery": reduce(native["artery"]) & fov,
        "vein": reduce(native["vein"]) & fov,
        "fov": fov,
    }
    if return_native:
        images.update({f"native_{key}": image for key, image in native.items()})
    return images


# ----------------------------------------------------------------------------
# pictures
# ----------------------------------------------------------------------------
def to_display(binary: np.ndarray, fov: np.ndarray) -> np.ndarray:
    """A vessel image as a picture: black vessels on white inside the field of view,
    mid-grey outside it (uint8)."""
    image = np.full(binary.shape, 255, dtype=np.uint8)
    image[binary] = 0
    image[~fov] = OUTSIDE_FIELD_GREY
    return image


def av_display(artery: np.ndarray, vein: np.ndarray, fov: np.ndarray) -> np.ndarray:
    """Artery and vein images as one picture: arteries red, veins blue, pixels of both
    green, on white inside the field of view and mid-grey outside it (uint8 RGB)."""
    image = np.full(artery.shape + (3,), 255, dtype=np.uint8)
    image[vein] = VEIN_RGB
    image[artery] = ARTERY_RGB
    image[artery & vein] = BOTH_RGB
    image[~fov] = OUTSIDE_FIELD_GREY
    return image


def save_image(array: np.ndarray, path: str | Path, scale: int = 2) -> None:
    """Write a picture as an image file, every pixel enlarged to ``scale`` x ``scale``."""
    image = Image.fromarray(np.ascontiguousarray(array))
    if scale != 1:
        image = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
    image.save(path)
