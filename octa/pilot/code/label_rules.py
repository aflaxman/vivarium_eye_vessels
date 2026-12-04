"""What the pilot adds to the two instrument prototypes, the same for both: the layer boundaries of
an eye as each prototype needs them, the label rules that are not a prototype's own, and one drawer
for every centre-line and stroke label.

Nothing here imports a prototype (numpy, scipy, pandas and Pillow only), so both render stages use the
same code. Every label is computed from the network and the acquisition, never from a picture.

Layer boundaries
    Bounds(path)              e<seed>_bounds.npz of stage 2: depth of the outer border of each layer
    Bounds.slab_limits        the two slab boundaries of the AngioVue (Lavia 2019, as both prototypes
                              state them): superficial slab from the ILM to 9 um above the IPL/INL
                              border, deep complex from there to 9 um below the OPL/ONL border
    Bounds.slab_of            0 superficial, 1 deep complex, 2 below both
    Bounds.slab_coordinate    depth re-expressed so that the two boundaries are flat, for the export
                              prototype, whose layer model is two flat depths (0.091 and 0.200 mm)

Label rules of the pilot (sets.md gives the reasons and the measurements behind the numbers)
    large_vessels             OCTA-500 policy: vessels of lumen 19.8 um or more in the superficial slab;
                              drawn as strokes 2.3 px wide
    deep_ring                 ROSE-1 deep policy: every vessel of the deep slab within 245 um outward of
                              the innermost deep-slab vessel of its direction; drawn as centre lines

Drawing
    draw_lines                one-pixel centre lines; a point marks the pixel that contains it; the
                              joined segments are thinned to one pixel (added by the check of the sets)
    draw_strokes              strokes of one width with round ends, a pixel is marked when at least half
                              of it is covered
    Both take `bands`: rows of the picture with the shift of their content, so that a label lies on
    the picture where an instrument displaced its B-scans.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage.morphology import skeletonize

PIXELS = 304
SIDE_MM = 3.0
PITCH_MM = SIDE_MM / PIXELS
ABOVE_IPL_INL_MM = 0.009  # the superficial slab ends this far above the IPL/INL border
BELOW_OPL_ONL_MM = 0.009  # the deep complex ends this far below the OPL/ONL border
FLAT_SUPERFICIAL_BOTTOM_MM = 0.091  # the two flat depths of the export prototype's layer model
FLAT_DEEP_BOTTOM_MM = 0.200

LARGE_LUMEN_UM = 19.8  # the cut of Kreitner et al. 2024 that the harness and both prototypes use for OCTA-500
LARGE_STROKE_PX = 2.3  # protocol sections 5 and 9.3; measured here: area over skeleton length 2.37 px (140 labels)
RING_REACH_MM = 0.245  # 90 % of the ROSE-1 deep line pixels lie within this of the innermost line of their direction (25 training labels)
RING_SECTORS = 36  # directions of 10 degrees, as in the measurement
STROKE_SUPER = 10  # strokes are drawn on a grid this many times finer than the picture


# ----------------------------------------------------------------------------- layer boundaries


class Bounds:
    """Layer boundaries of one eye on the grid of stage 2 (mm below the inner limiting membrane), read
    between grid points by bilinear interpolation; beyond the grid the nearest value holds."""

    NAMES = ("nfl", "gcl", "ipl", "inl", "opl", "rpe")

    def __init__(self, path: str | Path) -> None:
        with np.load(path) as stored:
            self.x, self.y = stored["x"].astype(float), stored["y"].astype(float)
            self.tables = {name: stored[name].astype(float) for name in self.NAMES}
        self.step_x = float(self.x[1] - self.x[0])
        self.step_y = float(self.y[1] - self.y[0])

    def at(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        x, y = np.broadcast_arrays(np.asarray(x_mm, dtype=float), np.asarray(y_mm, dtype=float))
        column = (x - self.x[0]) / self.step_x
        row = (y - self.y[0]) / self.step_y
        return ndimage.map_coordinates(self.tables[name], [row.ravel(), column.ravel()], order=1, mode="nearest").reshape(x.shape)

    def slab_limits(self, x_mm: np.ndarray, y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(lower end of the superficial slab, lower end of the deep complex) in mm. Where the first
        lies above the membrane (the middle of the pit) the superficial slab is empty."""
        first = self.at("ipl", x_mm, y_mm) - ABOVE_IPL_INL_MM
        second = np.maximum(self.at("opl", x_mm, y_mm) + BELOW_OPL_ONL_MM, first)
        return first, second

    def slab_of(self, x_mm: np.ndarray, y_mm: np.ndarray, depth_mm: np.ndarray) -> np.ndarray:
        first, second = self.slab_limits(x_mm, y_mm)
        depth = np.asarray(depth_mm, dtype=float)
        return np.where(depth < first, 0, np.where(depth < second, 1, 2)).astype(np.int8)

    def slab_coordinate(self, x_mm: np.ndarray, y_mm: np.ndarray, depth_mm: np.ndarray) -> np.ndarray:
        """A depth that is below FLAT_SUPERFICIAL_BOTTOM_MM exactly where the point is below the
        superficial slab of the eye, and below FLAT_DEEP_BOTTOM_MM exactly where it is below the deep
        complex; linear inside each slab, so that a segment cut at the flat depth is cut where it
        crosses the boundary of the eye."""
        first, second = self.slab_limits(x_mm, y_mm)
        depth = np.asarray(depth_mm, dtype=float)
        a, b = FLAT_SUPERFICIAL_BOTTOM_MM, FLAT_DEEP_BOTTOM_MM
        upper = a * depth / np.maximum(first, 1e-9)
        middle = a + (b - a) * (depth - first) / np.maximum(second - first, 1e-9)
        lower = b + (depth - second)
        return np.where(depth < first, upper, np.where(depth < second, middle, lower))


# ----------------------------------------------------------------------------- the network as arrays


@dataclass
class Net:
    """The segments of a network that can touch the field, as arrays in mm (the tables are not changed)."""

    xa: np.ndarray
    ya: np.ndarray
    xb: np.ndarray
    yb: np.ndarray
    depth: np.ndarray  # of the middle of the axis
    radius: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    slab: np.ndarray  # of the middle of the axis: 0 superficial, 1 deep complex, 2 below

    @property
    def xm(self) -> np.ndarray:
        return 0.5 * (self.xa + self.xb)

    @property
    def ym(self) -> np.ndarray:
        return 0.5 * (self.ya + self.yb)

    @property
    def length(self) -> np.ndarray:
        return np.hypot(self.xb - self.xa, self.yb - self.ya)

    def in_field(self, centre: tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
        return (np.abs(self.xm - centre[0]) <= SIDE_MM / 2) & (np.abs(self.ym - centre[1]) <= SIDE_MM / 2)


def read_net(nodes: pd.DataFrame, segments: pd.DataFrame, bounds: Bounds, centre: tuple[float, float] = (0.0, 0.0), reach_mm: float = 0.15) -> Net:
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    xa, ya, za = (nodes[c].reindex(a).to_numpy(dtype=float) for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].reindex(b).to_numpy(dtype=float) for c in ("x", "y", "depth"))
    half = SIDE_MM / 2 + reach_mm
    near = (
        (np.minimum(xa, xb) <= centre[0] + half)
        & (np.maximum(xa, xb) >= centre[0] - half)
        & (np.minimum(ya, yb) <= centre[1] + half)
        & (np.maximum(ya, yb) >= centre[1] - half)
    )
    xa, ya, za, xb, yb, zb = (v[near] for v in (xa, ya, za, xb, yb, zb))
    depth = 0.5 * (za + zb)
    slab = bounds.slab_of(0.5 * (xa + xb), 0.5 * (ya + yb), depth)
    return Net(xa, ya, xb, yb, depth, segments["radius"].to_numpy(dtype=float)[near], segments["kind"].to_numpy()[near].astype(int),
               segments["bed"].to_numpy()[near].astype(int), slab)


# ----------------------------------------------------------------------------- the rules


def large_vessels(net: Net) -> np.ndarray:
    """OCTA-500: the vessels a grader strokes as large. Lumen of LARGE_LUMEN_UM or more, in the slab
    that the picture shows (the superficial one)."""
    return (2000.0 * net.radius >= LARGE_LUMEN_UM) & (net.slab == 0)


def deep_ring(net: Net, fovea: tuple[float, float] = (0.0, 0.0), reach_mm: float = RING_REACH_MM) -> tuple[np.ndarray, dict]:
    """ROSE-1 deep: the vessels that border the avascular zone of the deep slab.

    About the fovea, in RING_SECTORS directions: the radius of the innermost point of any deep-slab
    vessel (ends and middles of the segments), smoothed over three directions, is the edge of the
    zone; a deep-slab segment is traced when its middle lies no more than reach_mm beyond the edge of
    its direction. The same construction, on the line pixels of the real labels, gave reach_mm. With a
    deep-slab vessel in fewer than half of the directions there is no ring and nothing is traced."""
    deep = net.slab == 1
    info = dict(deep_segments=int(deep.sum()), directions_with_vessels=0, edge_radius_mm_median=None, traced_segments=0)
    if not deep.any():
        return np.zeros(len(deep), bool), info

    def polar(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        radius = np.hypot(x - fovea[0], y - fovea[1])
        angle = np.arctan2(y - fovea[1], x - fovea[0]) % (2.0 * np.pi)
        return radius, np.minimum((angle / (2.0 * np.pi) * RING_SECTORS).astype(int), RING_SECTORS - 1)

    inner = np.full(RING_SECTORS, np.inf)
    for x, y in ((net.xa[deep], net.ya[deep]), (net.xb[deep], net.yb[deep]), (net.xm[deep], net.ym[deep])):
        radius, sector = polar(x, y)
        np.minimum.at(inner, sector, radius)
    have = np.isfinite(inner)
    info["directions_with_vessels"] = int(have.sum())
    if have.sum() < RING_SECTORS // 2:
        return np.zeros(len(deep), bool), info
    filled = np.where(have, inner, np.median(inner[have]))
    edge = ndimage.uniform_filter1d(filled, 3, mode="wrap")
    radius, sector = polar(net.xm, net.ym)
    traced = deep & (radius - edge[sector] <= reach_mm)
    info.update(edge_radius_mm_median=float(np.median(edge)), edge_radius_mm_min=float(edge.min()), edge_radius_mm_max=float(edge.max()),
                traced_segments=int(traced.sum()))
    return traced, info


# ----------------------------------------------------------------------------- drawing

# rows of the picture [first, stop) whose content is shifted by (columns, rows) pixels
Band = tuple[int, int, float, float]
NO_SHIFT: list[Band] = [(0, PIXELS, 0.0, 0.0)]


def bands_of_rows(shift_columns: np.ndarray, shift_rows: np.ndarray) -> list[Band]:
    """Runs of picture rows that share one shift (per-row shifts of the content in pixels)."""
    bands: list[Band] = []
    start = 0
    for r in range(1, len(shift_columns) + 1):
        if r == len(shift_columns) or shift_columns[r] != shift_columns[start] or shift_rows[r] != shift_rows[start]:
            bands.append((start, r, float(shift_columns[start]), float(shift_rows[start])))
            start = r
    return bands


def _to_pixels(x_mm: np.ndarray, y_mm: np.ndarray, centre: tuple[float, float], scale: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """Continuous picture coordinates: pixel (row r, column c) covers c <= u < c + 1 and r <= v < r + 1."""
    left, top = centre[0] - SIDE_MM / 2, centre[1] + SIDE_MM / 2
    return (np.asarray(x_mm) - left) / PITCH_MM * scale, (top - np.asarray(y_mm)) / PITCH_MM * scale


def draw_lines(xa: np.ndarray, ya: np.ndarray, xb: np.ndarray, yb: np.ndarray, pick: np.ndarray, bands: list[Band] | None = None,
               centre: tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
    """Centre lines of the picked segments, one pixel wide, on the picture grid (bool): each end of a
    segment is put on the pixel that contains it and the two pixels are joined by a line of width 1."""
    bands = NO_SHIFT if bands is None else bands
    index = np.flatnonzero(pick)
    ua, va = _to_pixels(xa[index], ya[index], centre)
    ub, vb = _to_pixels(xb[index], yb[index], centre)
    inside = (np.maximum(ua, ub) >= -4) & (np.minimum(ua, ub) < PIXELS + 4) & (np.maximum(va, vb) >= -4) & (np.minimum(va, vb) < PIXELS + 4)
    ua, va, ub, vb = ua[inside], va[inside], ub[inside], vb[inside]
    out = np.zeros((PIXELS, PIXELS), bool)
    for first, stop, shift_c, shift_r in bands:
        near = (np.maximum(va, vb) + shift_r >= first - 1) & (np.minimum(va, vb) + shift_r < stop + 1)
        canvas = Image.new("L", (PIXELS, PIXELS), 0)
        pen = ImageDraw.Draw(canvas)
        # rounded down here, because Pillow drops the fraction, which is rounding up left of and above the picture
        ends = np.floor(np.column_stack([ua[near] + shift_c, va[near] + shift_r, ub[near] + shift_c, vb[near] + shift_r])).astype(int)
        for u0, v0, u1, v1 in ends.tolist():
            pen.line([(u0, v0), (u1, v1)], fill=255, width=1)
        out[first:stop] = np.asarray(canvas)[first:stop] > 0
    # Changed by the check of the sets (pilot/check.md, 3 December 2026): the joined segments are thinned
    # to one pixel. Without this the lines were not one pixel wide where segments meet at a corner or run
    # side by side: thinning removed 10 to 15 % of the line pixels of a superficial label and 14 to 23 %
    # of a deep one, against 0.0 % of the real ROSE-1 lines and 2 % of the harness's own baseline sets
    # (which are made with this same skeletonize). The stored labels of the 18 sets were brought to the
    # same state by pilot/check/11_fix_thin_lines.py.
    return skeletonize(out)


def draw_strokes(xa: np.ndarray, ya: np.ndarray, xb: np.ndarray, yb: np.ndarray, pick: np.ndarray, width_px: float,
                 bands: list[Band] | None = None, centre: tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
    """Strokes of one width along the picked segments, with round ends (bool, picture grid): drawn
    STROKE_SUPER times finer; a pixel is marked when at least half of it is covered."""
    bands = NO_SHIFT if bands is None else bands
    s = STROKE_SUPER
    index = np.flatnonzero(pick)
    ua, va = _to_pixels(xa[index], ya[index], centre, s)
    ub, vb = _to_pixels(xb[index], yb[index], centre, s)
    wide = max(1, int(round(width_px * s)))
    reach = wide + 4 * s
    size = PIXELS * s
    inside = (np.maximum(ua, ub) >= -reach) & (np.minimum(ua, ub) < size + reach) & (np.maximum(va, vb) >= -reach) & (np.minimum(va, vb) < size + reach)
    ua, va, ub, vb = ua[inside], va[inside], ub[inside], vb[inside]
    fine = np.zeros((size, size), np.uint8)
    for first, stop, shift_c, shift_r in bands:
        near = (np.maximum(va, vb) + shift_r * s >= first * s - reach) & (np.minimum(va, vb) + shift_r * s < stop * s + reach)
        canvas = Image.new("L", (size, size), 0)
        pen = ImageDraw.Draw(canvas)
        half = wide / 2.0
        for u0, v0, u1, v1 in zip(ua[near] + shift_c * s, va[near] + shift_r * s, ub[near] + shift_c * s, vb[near] + shift_r * s):
            pen.line([(u0, v0), (u1, v1)], fill=255, width=wide)
            for u, v in ((u0, v0), (u1, v1)):
                pen.ellipse((u - half, v - half, u + half, v + half), fill=255)
        fine[first * s : stop * s] = np.asarray(canvas)[first * s : stop * s]
    return (fine > 0).reshape(PIXELS, s, PIXELS, s).mean(axis=(1, 3)) >= 0.5


# ----------------------------------------------------------------------------- measures of a label


def line_length_mm_per_mm2(lines: np.ndarray) -> float:
    """Length of one-pixel lines per area of the picture: steps between 8-neighbours, a diagonal step
    counted only where no straight step joins the same pixels (as measure_real_labels.py)."""
    straight = (lines[:, 1:] & lines[:, :-1]).sum() + (lines[1:, :] & lines[:-1, :]).sum()
    diagonal = (lines[1:, 1:] & lines[:-1, :-1] & ~lines[1:, :-1] & ~lines[:-1, 1:]).sum() + (
        lines[1:, :-1] & lines[:-1, 1:] & ~lines[1:, 1:] & ~lines[:-1, :-1]
    ).sum()
    return float((straight + np.sqrt(2.0) * diagonal) / lines.size / PITCH_MM)


def grown(lines: np.ndarray) -> np.ndarray:
    """Centre lines grown by one pixel, as the harness grows the ROSE-1 deep label (3 x 3)."""
    return ndimage.binary_dilation(lines, structure=np.ones((3, 3), bool))
