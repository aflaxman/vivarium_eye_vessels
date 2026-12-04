"""From a network in the exchange format to maps on a fine grid: lumen coverage, centre lines, calibre.

The fine grid divides the acquisition pitch of the instrument by an integer (4), so that an A-scan
sits on the centre of a fine pixel block and labels reduce exactly to the acquisition grid.

Coverage is the share of a fine pixel that lies inside the union of the lumens of a set of segments.
It is drawn four times finer with Pillow and averaged. Pillow fills polygons and ellipses a little
fat (measured here: 0.62 drawing pixels in width, 0.40 in radius), which is taken off before
drawing; `calibrate` repeats that measurement.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw

ARTERY, VEIN, CAPILLARY = 1, 2, 3
POLYGON_FAT = 0.31  # drawing pixels on each side of a filled polygon
DISC_FAT = 0.40  # drawing pixels on the radius of a filled ellipse
SUPER = 4


@dataclass(frozen=True)
class Grid:
    """Square fine grid. Pixel (row, col) covers x in [left + col p, left + (col + 1) p), y downwards from top."""

    centre: tuple[float, float]  # mm
    side: float  # mm, the field of the instrument
    pitch: float  # mm, acquisition pitch (A-scan spacing)
    sub: int  # fine pixels per acquisition pixel
    margin: int  # acquisition pixels added on every side (blur, displacement)

    @property
    def p(self) -> float:
        return self.pitch / self.sub

    @property
    def acquisition(self) -> int:
        return int(round(self.side / self.pitch))

    @property
    def n(self) -> int:
        return (self.acquisition + 2 * self.margin) * self.sub

    @property
    def left(self) -> float:
        return self.centre[0] - self.side / 2 - self.margin * self.pitch

    @property
    def top(self) -> float:
        return self.centre[1] + self.side / 2 + self.margin * self.pitch

    def to_fine(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Continuous fine coordinates (u along columns, v along rows)."""
        return (np.asarray(x) - self.left) / self.p, (self.top - np.asarray(y)) / self.p

    def sample_index(self) -> np.ndarray:
        """Fine index of the centre of every acquisition pixel along one axis (without the margin)."""
        return (self.margin + np.arange(self.acquisition)) * self.sub + self.sub // 2


@dataclass
class Segments:
    """Straight pieces of vessel as arrays (mm), already limited to the neighbourhood of the grid."""

    xa: np.ndarray
    ya: np.ndarray
    za: np.ndarray
    xb: np.ndarray
    yb: np.ndarray
    zb: np.ndarray
    radius: np.ndarray
    kind: np.ndarray
    bed: np.ndarray
    weight: np.ndarray  # flow response of the segment, 0..1 (1: saturated)
    node_a: np.ndarray
    node_b: np.ndarray

    def __len__(self) -> int:
        return len(self.xa)

    def take(self, keep: np.ndarray) -> "Segments":
        return Segments(**{name: getattr(self, name)[keep] for name in self.__dataclass_fields__})

    @property
    def depth(self) -> np.ndarray:
        return 0.5 * (self.za + self.zb)


def segments_of(nodes, segments, grid: Grid, weight: np.ndarray | None = None) -> Segments:
    """Segments that can touch the grid. `nodes` and `segments` are the tables of the exchange format."""
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = (nodes[c] for c in ("x", "y", "depth"))
    xa, ya, za = x.reindex(a).to_numpy(), y.reindex(a).to_numpy(), z.reindex(a).to_numpy()
    xb, yb, zb = x.reindex(b).to_numpy(), y.reindex(b).to_numpy(), z.reindex(b).to_numpy()
    radius = segments["radius"].to_numpy()
    reach = grid.side / 2 + grid.margin * grid.pitch
    near = (
        (np.minimum(xa, xb) - radius <= grid.centre[0] + reach)
        & (np.maximum(xa, xb) + radius >= grid.centre[0] - reach)
        & (np.minimum(ya, yb) - radius <= grid.centre[1] + reach)
        & (np.maximum(ya, yb) + radius >= grid.centre[1] - reach)
    )
    w = np.ones(len(a)) if weight is None else np.asarray(weight, dtype=float)
    return Segments(
        xa[near], ya[near], za[near], xb[near], yb[near], zb[near], radius[near],
        segments["kind"].to_numpy()[near], segments["bed"].to_numpy()[near], w[near], a[near], b[near],
    )  # fmt: skip


def split_at_depths(seg: Segments, boundaries: tuple[float, ...]) -> Segments:
    """Cut every segment whose two ends lie on different sides of a slab boundary (depth in mm)."""
    parts = [seg]
    for boundary in boundaries:
        out = []
        for s in parts:
            crossing = (s.za - boundary) * (s.zb - boundary) < 0
            if not crossing.any():
                out.append(s)
                continue
            keep, cut = s.take(~crossing), s.take(crossing)
            t = (boundary - cut.za) / (cut.zb - cut.za)
            xm, ym = cut.xa + t * (cut.xb - cut.xa), cut.ya + t * (cut.yb - cut.ya)
            zm = np.full(len(cut), boundary)
            first = Segments(cut.xa, cut.ya, cut.za, xm, ym, zm, cut.radius, cut.kind, cut.bed, cut.weight, cut.node_a, -np.ones_like(cut.node_b))
            second = Segments(xm, ym, zm, cut.xb, cut.yb, cut.zb, cut.radius, cut.kind, cut.bed, cut.weight, -np.ones_like(cut.node_a), cut.node_b)
            out += [keep, first, second]
        parts = out
    return Segments(**{name: np.concatenate([getattr(s, name) for s in parts]) for name in Segments.__dataclass_fields__})


def coverage(grid: Grid, seg: Segments, weighted: bool = False) -> np.ndarray:
    """Share of each fine pixel inside the lumens of the segments (float32, 0..1).

    weighted: every segment counts with its weight (the flow response); where lumens overlap the
    larger weight wins."""
    size = grid.n * SUPER
    canvas = Image.new("L", (size, size), 0)
    if len(seg) == 0:
        return np.zeros((grid.n, grid.n), dtype=np.float32)
    draw = ImageDraw.Draw(canvas)
    scale = SUPER
    ua, va = grid.to_fine(seg.xa, seg.ya)
    ub, vb = grid.to_fine(seg.xb, seg.yb)
    ua, va, ub, vb = ua * scale, va * scale, ub * scale, vb * scale
    r = seg.radius / grid.p * scale
    order = np.argsort(seg.weight, kind="stable") if weighted else np.arange(len(seg))
    fill = np.clip(np.round(255 * seg.weight), 1, 255).astype(int) if weighted else np.full(len(seg), 255)
    length = np.hypot(ub - ua, vb - va)
    safe = np.maximum(length, 1e-9)
    nx, ny = -(vb - va) / safe, (ub - ua) / safe
    half = np.maximum(r - POLYGON_FAT, 0.05)
    disc = np.maximum(r - DISC_FAT, 0.05)
    for i in order:
        if length[i] > 1e-6:
            hx, hy = nx[i] * half[i], ny[i] * half[i]
            draw.polygon(
                [(ua[i] + hx, va[i] + hy), (ub[i] + hx, vb[i] + hy), (ub[i] - hx, vb[i] - hy), (ua[i] - hx, va[i] - hy)],
                fill=int(fill[i]),
            )
        if r[i] >= 1.5:  # round joints; below that the gap at a bend is under a tenth of a drawing pixel
            for u, v in ((ua[i], va[i]), (ub[i], vb[i])):
                draw.ellipse((u - disc[i], v - disc[i], u + disc[i], v + disc[i]), fill=int(fill[i]))
    fine = np.asarray(canvas, dtype=np.float32).reshape(grid.n, SUPER, grid.n, SUPER).mean(axis=(1, 3))
    return fine / 255.0


BANDS = (0.4, 0.7, 0.88, 1.0)  # outer edges of the bands across a lumen, as shares of its radius
BAND_MIDDLES = (0.2, 0.55, 0.79, 0.94)


def banded_coverage(grid: Grid, seg: Segments, band_weight: np.ndarray) -> np.ndarray:
    """Coverage of the fine grid by round lumens whose weight changes across the lumen.

    band_weight[i, j] is the weight of segment i between BANDS[j - 1] and BANDS[j] of its radius
    (the chord through a round lumen is long at its centre and short at its flanks). Bands are
    drawn from the lightest to the heaviest, so that the heavier weight shows where lumens overlap."""
    size = grid.n * SUPER
    canvas = Image.new("L", (size, size), 0)
    if len(seg) == 0:
        return np.zeros((grid.n, grid.n), dtype=np.float32)
    draw = ImageDraw.Draw(canvas)
    ua, va = grid.to_fine(seg.xa, seg.ya)
    ub, vb = grid.to_fine(seg.xb, seg.yb)
    ua, va, ub, vb = ua * SUPER, va * SUPER, ub * SUPER, vb * SUPER
    r = seg.radius / grid.p * SUPER
    length = np.hypot(ub - ua, vb - va)
    safe = np.maximum(length, 1e-9)
    nx, ny = -(vb - va) / safe, (ub - ua) / safe
    items = [(float(band_weight[i, j]), i, j) for i in range(len(seg)) for j in range(len(BANDS))]
    items.sort()
    for weight, i, j in items:
        fill = int(np.clip(round(255 * weight), 1, 255))
        half = max(BANDS[j] * r[i] - POLYGON_FAT, 0.05)
        if length[i] > 1e-6:
            hx, hy = nx[i] * half, ny[i] * half
            draw.polygon([(ua[i] + hx, va[i] + hy), (ub[i] + hx, vb[i] + hy), (ub[i] - hx, vb[i] - hy), (ua[i] - hx, va[i] - hy)], fill=fill)
        disc = max(BANDS[j] * r[i] - DISC_FAT, 0.05)
        if disc >= 1.0:
            for u, v in ((ua[i], va[i]), (ub[i], vb[i])):
                draw.ellipse((u - disc, v - disc, u + disc, v + disc), fill=fill)
    return np.asarray(canvas, dtype=np.float32).reshape(grid.n, SUPER, grid.n, SUPER).mean(axis=(1, 3)) / 255.0


def centre_lines(grid: Grid, seg: Segments, value: np.ndarray, background: float = 0.0) -> np.ndarray:
    """One-pixel centre lines on the fine grid carrying `value` of the segment (largest value wins)."""
    canvas = Image.new("F", (grid.n, grid.n), float(background))
    draw = ImageDraw.Draw(canvas)
    ua, va = grid.to_fine(seg.xa, seg.ya)
    ub, vb = grid.to_fine(seg.xb, seg.yb)
    for i in np.argsort(value, kind="stable"):
        draw.line([(ua[i], va[i]), (ub[i], vb[i])], fill=float(value[i]), width=1)
    return np.asarray(canvas, dtype=np.float32)


def widest(grid: Grid, seg: Segments, value: np.ndarray) -> np.ndarray:
    """`value` of the segment with the largest value whose lumen holds the centre of the fine pixel, 0
    outside every lumen (float32). Used for the calibre label: the radius of the widest lumen over a pixel."""
    canvas = Image.new("F", (grid.n, grid.n), 0.0)
    if len(seg) == 0:
        return np.asarray(canvas, dtype=np.float32)
    draw = ImageDraw.Draw(canvas)
    ua, va = grid.to_fine(seg.xa, seg.ya)
    ub, vb = grid.to_fine(seg.xb, seg.yb)
    r = seg.radius / grid.p
    length = np.hypot(ub - ua, vb - va)
    safe = np.maximum(length, 1e-9)
    nx, ny = -(vb - va) / safe, (ub - ua) / safe
    half = np.maximum(r - POLYGON_FAT, 0.05)
    for i in np.argsort(value, kind="stable"):
        if length[i] > 1e-6:
            hx, hy = nx[i] * half[i], ny[i] * half[i]
            draw.polygon([(ua[i] + hx, va[i] + hy), (ub[i] + hx, vb[i] + hy), (ub[i] - hx, vb[i] - hy), (ua[i] - hx, va[i] - hy)], fill=float(value[i]))
        if r[i] >= 1.5:
            d = max(r[i] - DISC_FAT, 0.05)
            for u, v in ((ua[i], va[i]), (ub[i], vb[i])):
                draw.ellipse((u - d, v - d, u + d, v + d), fill=float(value[i]))
    return np.asarray(canvas, dtype=np.float32)


def strokes(grid: Grid, seg: Segments, width_fine: float) -> np.ndarray:
    """Strokes of one width along the centre lines of the segments, as a grader's pen draws (bool)."""
    canvas = Image.new("L", (grid.n, grid.n), 0)
    draw = ImageDraw.Draw(canvas)
    ua, va = grid.to_fine(seg.xa, seg.ya)
    ub, vb = grid.to_fine(seg.xb, seg.yb)
    wide = max(1, int(round(width_fine)))
    for i in range(len(seg)):
        draw.line([(ua[i], va[i]), (ub[i], vb[i])], fill=255, width=wide)
        if wide >= 3:
            draw.ellipse((ub[i] - wide / 2, vb[i] - wide / 2, ub[i] + wide / 2, vb[i] + wide / 2), fill=255)
    return np.asarray(canvas) > 0


def reduce(fine: np.ndarray, grid: Grid, how: str = "mean") -> np.ndarray:
    """A fine map on the acquisition grid (without the margin): mean, max or any over each block."""
    m, s, n = grid.margin * grid.sub, grid.sub, grid.acquisition
    block = fine[m : m + n * s, m : m + n * s].reshape(n, s, n, s)
    if how == "mean":
        return block.mean(axis=(1, 3))
    if how == "max":
        return block.max(axis=(1, 3))
    if how == "any":
        return block.any(axis=(1, 3))
    raise ValueError(how)


def calibrate(trials: int = 300, seed: int = 0) -> dict:
    """Measured width of drawn channels against their true width, in fine pixels, after the correction."""
    rng = np.random.default_rng(seed)
    grid = Grid((0.0, 0.0), 0.4, 0.01, 4, 2)
    out = {}
    for diameter_um in (3.6, 5.6, 8.0, 12.0, 24.0, 38.7, 64.0):
        errors = []
        for _ in range(trials // 10):
            angle = rng.uniform(0, np.pi)
            cx, cy = rng.uniform(-0.01, 0.01, 2)
            half = 0.15
            seg = Segments(
                np.array([cx - half * np.cos(angle)]), np.array([cy - half * np.sin(angle)]), np.zeros(1),
                np.array([cx + half * np.cos(angle)]), np.array([cy + half * np.sin(angle)]), np.zeros(1),
                np.array([diameter_um / 2000.0]), np.array([1]), np.array([1]), np.ones(1), np.array([0]), np.array([1]),
            )  # fmt: skip
            cover = coverage(grid, seg)
            area_mm2 = cover.sum() * grid.p**2
            expected = 2 * half * diameter_um / 1000.0 + np.pi * (diameter_um / 2000.0) ** 2
            errors.append((area_mm2 - expected) / (2 * half) * 1000.0)
        out[diameter_um] = (float(np.mean(errors)), float(np.std(errors)))
    return out


if __name__ == "__main__":
    for diameter, (bias, spread) in calibrate().items():
        print(f"lumen {diameter:5.1f} um: drawn width minus true {bias:+.3f} um (sd {spread:.3f})")
