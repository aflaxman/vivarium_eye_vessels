"""The instrument's chain from vessels to a superficial-slab picture, with the open forms as arguments.

Built on the renderer of round 2, version 2 (`ref/octa_render_v2.py`, a copy of
`round2/judging/render/update/octa_render.py`, md5 07f75f0f): its constants, its devices, its normal fields,
its floor and its display are used as they are; what this module has of its own is the scene (kept in a form
from which the signal under any overlap constant and the looks under any rule can be had without painting
again) and the projection, in which every open choice is an argument. `test_forms.py` shows that the
choices of version 1 give version 1's form "all" and those of the continuity experiment the form "vl".

    scene = layout_scene(layout, "angiovue_3mm")            a layout: centre lines with a lumen and a depth each
    scene = network_scene(R.load_network(prefix), device)   a network in the exchange format, as the renderer reads it
    shot  = acquire(scene, form, seed)                      one acquisition: shot["image"] (uint8), shot["linear"] (V)

The choices (`Form`):
  law, pairs, cv     the law of one look: "lognormal" (D4) or "weibull" (I2: the mean of `pairs` Weibull
                     variates), at the coefficient of variation `cv`
  looks              how many looks a lumen has (`Looks`): "d17" one and one more per 5 um of its height; "i1"
                     one per 5 um and at least one; "light" the stretch over which its signal stands (its height
                     and the axial response `axial_um` of the band, in quadrature) over the length per look
                     `per_look_um` of the band, plus `offset`, at least one (the raw volume: a stretch of L um
                     holds 0.4 + L / 6.9 um draws of a four-band look and about 0.5 + L / 2.9 um without a split)
  looks_max          an A-scan sees the first so many looks of blood from the top; None: no limit, and under a
                     lumen its tail goes on down to the lower border of the slab ("follow": the light's form)
  overlap_b          the overlap constant B of s = o / (B (1 - o) + o)
  speckle_depth_um   correlation of the looks along depth: FWHM of the Gaussian that smooths the normals (3.7)
  tail_weight        level of the tail under a lumen as a share of the lumen's: a number or a function of the
                     calibre (um). In a superficial picture it acts in the form "follow" only; the tail that
                     D8 casts into the slab below is returned as shot["tail_below"] on request.
"""
from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable

import numpy as np
from scipy import ndimage as ndi
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[1]


def load_module(path: Path, name: str):
    """A module by its path under a name of its own (dataclasses need it in sys.modules)."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


R = load_module(HERE / "ref" / "octa_render_v2.py", "octa_render_v2")
FINE, MARGIN, DZ = R.FINE, R.MARGIN, R.DZ_UM
TAIL_POINTS = ((8.0, 0.20), (19.0, 0.47), (29.0, 0.48), (37.5, 0.61), (47.0, 0.71))  # calibre (um), weight: the raw volume's start values; under a capillary "at most a quarter": 0.20 assumed


# ----------------------------------------------------------------------------- the choices


@dataclass(frozen=True)
class Looks:
    """The looks of a lumen whose height under a fine pixel is H (um); they are shared out over the cells
    the lumen touches by the height of lumen in each."""

    kind: str = "d17"  # "d17", "i1" or "light"
    axial_um: float = 0.0  # light: axial response of the band (FWHM, um)
    per_look_um: float = 5.0  # light: depth per look (um); d17 and i1 have 5
    offset: float = 0.0  # light: looks of a stretch of no length

    def __post_init__(self) -> None:
        if self.kind not in ("d17", "i1", "light"):
            raise ValueError("Looks.kind is 'd17', 'i1' or 'light'.")
        if self.kind != "light" and (self.axial_um != 0.0 or self.per_look_um != 5.0 or self.offset != 0.0):
            raise ValueError("axial_um, per_look_um and offset belong to the kind 'light'.")
        if self.per_look_um <= 0 or self.axial_um < 0:
            raise ValueError("per_look_um must be above 0 and axial_um not below 0.")

    def per_um(self, height: np.ndarray) -> np.ndarray:
        """Looks per um of height for a lumen of that height (the renderer's expressions for d17 and i1)."""
        if self.kind == "d17":
            return 1.0 / DZ + 1.0 / np.maximum(height, 1e-9)
        if self.kind == "i1":
            return np.maximum(1.0 / DZ, 1.0 / np.maximum(height, 1e-9))
        return self.count(height) / np.maximum(height, 1e-9)

    def count(self, height: np.ndarray | float) -> np.ndarray | float:
        """All looks of a lumen of that height."""
        height = np.asarray(height, dtype=float)
        if self.kind == "d17":
            return 1.0 + height / DZ
        if self.kind == "i1":
            return np.maximum(1.0, height / DZ)
        return np.maximum(1.0, self.offset + np.hypot(height, self.axial_um) / self.per_look_um)

    @property
    def edge(self) -> float:
        """Looks where the lumen has no height (the ramp at its edge)."""
        return float(self.count(0.0))

    @property
    def key(self) -> tuple:
        return (self.kind, float(self.axial_um), float(self.per_look_um), float(self.offset))


def tail_by_calibre(points: tuple = TAIL_POINTS) -> Callable:
    """The tail's weight as a function of the calibre (um): straight lines through `points`, constant beyond."""
    x, y = np.array([p[0] for p in points], dtype=float), np.array([p[1] for p in points], dtype=float)

    def weight(calibre_um: np.ndarray) -> np.ndarray:
        return np.interp(np.asarray(calibre_um, dtype=float), x, y)

    weight.points = tuple(points)  # type: ignore[attr-defined]
    return weight


@dataclass(frozen=True)
class Form:
    law: str = "lognormal"  # "lognormal" (D4) or "weibull" (I2)
    pairs: int = 1  # weibull: variates behind one look
    cv: float = 0.45
    looks: Looks = Looks("d17")
    looks_max: float | None = 8.0  # None: "follow" (no limit; the tail under a lumen down to the slab's lower border)
    overlap_b: float = 0.32
    speckle_depth_um: float = 0.0
    tail_weight: float | Callable = 0.61
    speckle_corr: float | None = None  # AR(1) of the normals along the fast axis; None: the device's

    def __post_init__(self) -> None:
        if self.law not in ("lognormal", "weibull"):
            raise ValueError("Form.law is 'lognormal' or 'weibull'.")
        if self.law == "weibull" and self.pairs < 1:
            raise ValueError("The weibull law needs pairs >= 1.")
        if self.looks_max is not None and not self.looks_max > 0:
            raise ValueError("looks_max is a number above 0, or None.")

    def describe(self) -> dict:
        tail = self.tail_weight if not callable(self.tail_weight) else {"by_calibre": getattr(self.tail_weight, "points", "function")}
        return {"law": self.law, "pairs": self.pairs if self.law == "weibull" else None, "cv": self.cv, "looks": self.looks.kind, "axial_um": self.looks.axial_um, "per_look_um": self.looks.per_look_um, "offset": self.looks.offset,
                "looks_max": self.looks_max, "overlap_b": self.overlap_b, "speckle_depth_um": self.speckle_depth_um, "tail_weight": tail, "speckle_corr": self.speckle_corr}  # fmt: skip


@dataclass(frozen=True)
class Display:
    """Floor and display of a superficial picture, in units of V (the renderer's fields of the same names)."""

    white: float | None = None  # V at grey 255; None: per picture (white_at)
    white_at: tuple = (99.0, 240.0)
    black: float = 0.0  # V shown as grey 0 (the renderer has none: 0)
    levels: int = 256
    jpeg: int | None = None
    local_background: tuple = (0.0, 0.0)  # amount, sigma (um)
    row_offset_removal: float = 0.0
    gain: float = 1.0  # on the flow of the slab
    noise: object | None = None  # R.Noise of the inner zone, or None: no floor
    smooth_px: float | None = None  # None: the device's

    @classmethod
    def of(cls, dev) -> "Display":
        """The floor and display of a renderer device (for a new form: R.form_device(device, "vl"))."""
        return cls(white=dev.white, white_at=tuple(dev.white_at), levels=dev.levels, jpeg=dev.jpeg, local_background=tuple(dev.local_background), row_offset_removal=dev.row_offset_removal,
                   gain=dev.gain["superficial"], noise=dev.noise_inner, smooth_px=dev.smooth_px)  # fmt: skip


# ----------------------------------------------------------------------------- the law of a look and the unit V


def quantile_of_largest(form: Form, z: np.ndarray, n: np.ndarray) -> np.ndarray:
    """The largest of n looks (n may be fractional, n > 0) at the normal deviate z: Q(N(z)^(1 / n))."""
    u = np.clip(ndtr(np.asarray(z, dtype=np.float64)), 1e-300, 1.0) ** (1.0 / np.asarray(n, dtype=np.float64))
    if form.law == "weibull":
        return R.look_law(form.cv, form.pairs).quantile(u)
    sd = np.sqrt(np.log(1.0 + form.cv * form.cv))
    return np.exp(sd * ndtri(np.clip(u, 1e-300, 1.0 - 1e-16)) - 0.5 * sd * sd)


def depth_weights(depth_um: float) -> np.ndarray:
    """Weights over neighbouring cells of the Gaussian of FWHM `depth_um`, divided by the root of the sum of
    their squares (a field of independent unit normals stays one of unit normals)."""
    sigma = depth_um / 2.3548 / DZ
    reach = max(1, int(np.ceil(4.0 * sigma)))
    w = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    return w / np.sqrt((w * w).sum())


def column_gain(form: Form, level: np.ndarray, looks: np.ndarray, tail_level: np.ndarray | None = None, tail_looks: np.ndarray | None = None, draws: int = 200_000, seed: int = 7) -> float:
    """Expected largest value over a column of cells with the given noise-free levels and looks, under the
    form's law and its correlation along depth (Monte Carlo; the tail's cells have a field of their own)."""
    rng = np.random.default_rng([20261203, seed])
    best = np.zeros(draws)
    for lev, lk in ((level, looks), (tail_level, tail_looks)):
        if lev is None:
            continue
        lev, lk = np.asarray(lev, dtype=float), np.asarray(lk, dtype=float)
        k = len(lev)
        if form.speckle_depth_um > 0:
            w = depth_weights(form.speckle_depth_um)
            pad = len(w) // 2
            z = ndi.correlate1d(rng.standard_normal((draws, k + 2 * pad)), w, axis=1, mode="constant")[:, pad : pad + k]
        else:
            z = rng.standard_normal((draws, k))
        on = (lev > 0) & (lk > 0)
        if on.any():
            best = np.maximum(best, (lev[on] * quantile_of_largest(form, z[:, on], np.broadcast_to(lk[on], (draws, int(on.sum()))))).max(axis=1))
    return float(best.mean())


_UNIT: dict = {}


def unit_v(form: Form, slab_below_um: float = 52.0, reference_um: float = 40.0) -> float:
    """The unit V of noise and display: what a wide vessel reads on average after the projection.

    With a limit of looks and no correlation along depth: the renderer's own number, the expected largest
    of `looks_max` looks. With a correlation along depth: the same column (cells of 5 um, each with the
    looks of 5 um of blood, until `looks_max` looks are seen) by Monte Carlo. Without a limit ("follow"): a
    lumen of `reference_um` and its tail over `slab_below_um` of slab under it."""
    tail = form.tail_weight(np.array([reference_um]))[0] if callable(form.tail_weight) else float(form.tail_weight)
    key = (form.law, form.pairs if form.law == "weibull" else 0, round(form.cv, 6), form.looks.key, form.looks_max, round(form.speckle_depth_um, 6),
           None if form.looks_max is not None else (round(float(tail), 6), round(slab_below_um, 3), reference_um))  # fmt: skip
    if key in _UNIT:
        return _UNIT[key]
    per_cell = DZ / form.looks.per_look_um
    if form.looks_max is not None:
        if form.speckle_depth_um <= 0:
            value = float(R.looks_gain(form.cv, float(form.looks_max), form.pairs if form.law == "weibull" else 0)) if form.cv > 0 else 1.0
        else:
            full = int(np.floor(form.looks_max / per_cell + 1e-9))
            looks = np.r_[np.full(full, per_cell), form.looks_max - full * per_cell]
            value = column_gain(form, np.ones(len(looks)), looks) if form.cv > 0 else 1.0
    else:
        lumen = int(round(reference_um / DZ))
        below = max(0, int(round(slab_below_um / DZ)))
        value = column_gain(form, np.ones(lumen), np.full(lumen, float(form.looks.count(reference_um)) / lumen), np.full(below, float(tail)), np.full(below, per_cell)) if form.cv > 0 else 1.0
    _UNIT[key] = value
    return value


# ----------------------------------------------------------------------------- the scene


@dataclass
class Layout:
    """Centre lines on the pixel grid of a picture: pieces from (ax, ay) to (bx, by) in pixels (column, row;
    the centre of pixel (i, j) is at (j + 0.5, i + 0.5)), each with a lumen (um) and the depth of its axis
    (um below the inner surface; one number for all or one per piece). `per_piece` holds further arrays with
    one entry per piece (layouts.py: `wide`, `stretch`, `brightness`)."""

    pixels: int
    ax: np.ndarray
    ay: np.ndarray
    bx: np.ndarray
    by: np.ndarray
    lumen_um: np.ndarray
    depth_um: np.ndarray | float = 50.0
    what: dict = field(default_factory=dict)
    per_piece: dict = field(default_factory=dict)

    def pieces(self) -> int:
        return int(len(self.ax))

    def take(self, keep: np.ndarray) -> "Layout":
        depth = self.depth_um if np.ndim(self.depth_um) == 0 else np.asarray(self.depth_um)[keep]
        return Layout(self.pixels, self.ax[keep], self.ay[keep], self.bx[keep], self.by[keep], self.lumen_um[keep], depth, dict(self.what), {k: np.asarray(v)[keep] for k, v in self.per_piece.items()})

    def with_lumen(self, lumen_um: np.ndarray, depth_um: np.ndarray | float | None = None) -> "Layout":
        return Layout(self.pixels, self.ax, self.ay, self.bx, self.by, np.asarray(lumen_um, dtype=float), self.depth_um if depth_um is None else depth_um, dict(self.what), dict(self.per_piece))

    def length_mm(self, um: float) -> float:
        return float(np.hypot(self.bx - self.ax, self.by - self.ay).sum() * um * 1e-3)


@dataclass
class Scene:
    device: object  # R.Device (grid, beam, smoothing, correlation of the normals along the fast axis)
    z0_um: float
    cells: int
    slab: tuple  # (top, bottom) um: the cells whose centres lie in it are projected
    thickness_um: np.ndarray  # thickness of the noise zone at every A-scan
    geometry: tuple  # ax, ay, az, bx, by, bz, radius_um on the fine grid
    cover: np.ndarray | None  # uint8 (cells, n, n); None once dropped
    quarters: list  # per volume: float32 (cells, 4, P, P), the share of the beam over lumen at the four fine pixels round every A-scan
    share: list  # per volume: float32 (cells, P, P), their mean (O of 3.6)
    calibre_um: np.ndarray  # (P, P) widest lumen under the A-scan (um; 0 where none)
    cache: dict = field(default_factory=dict)
    name: str = ""

    @property
    def pixels(self) -> int:
        return self.device.pixels


def _beam(dev) -> tuple[float, float]:
    sigma = R.BEAM_FWHM_UM / 2.3548 / dev.fine_um
    sweep = R.SCAN_DUTY * FINE
    return sigma, float(np.hypot(sigma, sweep / np.sqrt(12.0)))


def paint(geometry: tuple, f_um: float, n: int, z0_um: float, cells: int, rules: list, cover: bool = True) -> tuple:
    """Coverage (0..255) of every depth cell on the fine grid, the looks (x 100, uint16) of the lumen in every
    cell under each rule of `rules`, and the widest lumen over every fine pixel (steps of 0.5 um, where it
    covers at least half the pixel). The renderer's `_occupancy` in its final form, line for line, with the
    depth axis and the rule of the looks as arguments."""
    ax, ay, az, bx, by, bz, radius_um = geometry
    cov_stack = np.zeros((cells, n, n), dtype=np.uint8) if cover else None
    looks = [np.zeros((cells, n, n), dtype=np.uint16) for _ in rules]
    calibre = np.zeros((n, n), dtype=np.uint8) if cover else None
    for i in range(len(ax)):
        r_um = radius_um[i]
        if not np.isfinite(r_um) or r_um <= 0.2:
            continue
        r = r_um / f_um
        x0, x1 = int(np.floor(min(ax[i], bx[i]) - r - 1)), int(np.ceil(max(ax[i], bx[i]) + r + 1))
        y0, y1 = int(np.floor(min(ay[i], by[i]) - r - 1)), int(np.ceil(max(ay[i], by[i]) + r + 1))
        x0, x1, y0, y1 = max(x0, 0), min(x1, n), max(y0, 0), min(y1, n)
        if x1 <= x0 or y1 <= y0:
            continue
        px = np.arange(x0, x1) + 0.5 - ax[i]
        py = (np.arange(y0, y1) + 0.5 - ay[i])[:, None]
        dx, dy = bx[i] - ax[i], by[i] - ay[i]
        l2 = dx * dx + dy * dy
        t = np.clip((px * dx + py * dy) / l2, 0.0, 1.0) if l2 > 1e-9 else np.zeros((y1 - y0, x1 - x0))
        dist = np.hypot(px - t * dx, py - t * dy)
        cov = np.clip(r - dist + 0.5, 0.0, min(1.0, 2.0 * r))
        mask = cov > 0
        if not mask.any():
            continue
        zc = az[i] + t * (bz[i] - az[i])
        h = np.sqrt(np.maximum(r_um * r_um - (dist * f_um) ** 2, 0.0))
        klo = np.floor((zc - h - z0_um) / DZ).astype(int)
        khi = np.floor((zc + h - z0_um) / DZ).astype(int)
        k_first, k_last = int(klo[mask].min()), int(khi[mask].max())
        value = np.round(cov * 255.0).astype(np.uint8)
        per_um = [rule.per_um(2.0 * h) for rule in rules]
        for k in range(max(k_first, 0), min(k_last, cells - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                if cover:
                    sub = cov_stack[k, y0:y1, x0:x1]
                    np.maximum(sub, value * m, out=sub)
                top = z0_um + DZ * k
                hk = np.clip(np.minimum(zc + h, top + DZ) - np.maximum(zc - h, top), 0.0, DZ)
                for rule, stack, pu in zip(rules, looks, per_um):
                    phi = np.where(h > 1e-6, hk * pu, rule.edge)
                    sub = stack[k, y0:y1, x0:x1]
                    np.maximum(sub, np.clip(np.round(100.0 * phi), 0, 65535).astype(np.uint16) * m, out=sub)
        if cover:
            sub = calibre[y0:y1, x0:x1]
            np.maximum(sub, np.uint8(np.clip(np.round(4.0 * r_um), 1, 255)) * (mask & (cov >= 0.5)), out=sub)
    return cov_stack, looks, calibre


def _quarters(fine: np.ndarray) -> np.ndarray:
    """The four fine pixels round every A-scan centre, in the order in which the renderer's `_sample` adds them."""
    c = fine[MARGIN:-MARGIN, MARGIN:-MARGIN]
    return np.stack([c[1::FINE, 1::FINE], c[2::FINE, 1::FINE], c[1::FINE, 2::FINE], c[2::FINE, 2::FINE]])


def _mean4(q: np.ndarray) -> np.ndarray:
    return 0.25 * (q[..., 0, :, :] + q[..., 1, :, :] + q[..., 2, :, :] + q[..., 3, :, :])


def build_scene(dev, geometry: tuple, z0_um: float, cells: int, slab: tuple, thickness_um: np.ndarray, rules: tuple = (Looks("d17"), Looks("i1")), keep_cover: bool = True, name: str = "") -> Scene:
    dev = R.device(dev)
    n = dev.pixels * FINE + 2 * MARGIN
    rules = list(dict.fromkeys(rules))
    cover, looks, calibre = paint(geometry, dev.fine_um, n, z0_um, cells, rules)
    sigma, fast = _beam(dev)
    p = dev.pixels
    quarters, share = [], []
    scene = Scene(dev, float(z0_um), int(cells), (float(slab[0]), float(slab[1])), np.asarray(thickness_um, dtype=float), geometry, cover, quarters, share, np.zeros((p, p)), name=name)
    c4 = calibre[MARGIN:-MARGIN, MARGIN:-MARGIN]
    scene.calibre_um = 0.5 * np.maximum(np.maximum(c4[1::FINE, 1::FINE], c4[2::FINE, 1::FINE]), np.maximum(c4[1::FINE, 2::FINE], c4[2::FINE, 2::FINE])).astype(float)
    for fast_axis in (1, 0)[: dev.volumes]:
        sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
        q = np.zeros((cells, 4, p, p), dtype=np.float32)
        for k in range(cells):
            if cover[k].any():
                q[k] = _quarters(ndi.gaussian_filter(cover[k].astype(np.float32) / 255.0, sig, mode="constant"))
        quarters.append(q)
        share.append(_mean4(q))
    for rule, stack in zip(rules, looks):
        _filter_looks(scene, rule, stack)
    if not keep_cover:
        scene.cover = None
    return scene


def _filter_looks(scene: Scene, rule: Looks, stack: np.ndarray) -> None:
    """Phi of 3.6 under a rule: the looks of the lumen that the beam covers in every cell, per volume."""
    dev = scene.device
    sigma, fast = _beam(dev)
    p = dev.pixels
    out = []
    for volume, fast_axis in enumerate((1, 0)[: dev.volumes]):
        sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
        look = np.zeros((scene.cells, p, p), dtype=np.float32)
        share = scene.share[volume]
        for k in range(scene.cells):
            if scene.cover[k].any():
                c = scene.cover[k].astype(np.float32) / 255.0
                lf = R._sample(ndi.gaussian_filter(c * (stack[k].astype(np.float32) / 100.0), sig, mode="constant"))
                look[k] = np.where(share[k] > 1e-6, lf / np.maximum(share[k], 1e-6), 0.0)
        out.append(look)
    scene.cache[("looks", rule.key)] = out


def looks_of(scene: Scene, rule: Looks) -> list:
    key = ("looks", rule.key)
    if key not in scene.cache:
        if scene.cover is None:
            raise ValueError("This scene was built without keeping its cover: name every rule of looks when it is built.")
        n = scene.device.pixels * FINE + 2 * MARGIN
        _, stacks, _ = paint(scene.geometry, scene.device.fine_um, n, scene.z0_um, scene.cells, [rule], cover=False)
        _filter_looks(scene, rule, stacks[0])
    return scene.cache[key]


def signal_of(scene: Scene, overlap_b: float) -> list:
    """S of 3.6 under an overlap constant: per volume float32 (cells, P, P)."""
    b = float(overlap_b)
    key = ("signal", round(b, 9))
    if key not in scene.cache:
        for old in [k for k in scene.cache if k[0] == "signal"][:-3]:
            scene.cache.pop(old)
        out = []
        for q in scene.quarters:
            ratio = q / (b * (1.0 - q) + q + 1e-12)
            out.append(_mean4(ratio))
        scene.cache[key] = out
    return scene.cache[key]


def network_geometry(net, dev) -> tuple:
    """The pieces of a network on the fine grid of a device, as the renderer's `build_scene` lays them."""
    nodes, segments, meta = net.nodes, net.segments, net.meta
    centre = (float(meta["field"]["centre"][0]), float(meta["field"]["centre"][1]))
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    if net.coded:
        z = nodes["depth"].to_numpy(float) * 1000.0
        za, zb = z[a], z[b]
    else:
        za, zb, _ = R.bed_code(nodes, segments)
    f_um = dev.fine_um
    n = dev.pixels * FINE + 2 * MARGIN
    half = dev.field_mm / 2.0
    ax, bx = (x[a] - centre[0] + half) * 1000.0 / f_um + MARGIN, (x[b] - centre[0] + half) * 1000.0 / f_um + MARGIN
    ay, by = (half - (y[a] - centre[1])) * 1000.0 / f_um + MARGIN, (half - (y[b] - centre[1])) * 1000.0 / f_um + MARGIN
    radius_um = segments["radius"].to_numpy(float) * 1000.0
    r_fine = radius_um / f_um
    near = (np.maximum(ax, bx) + r_fine + 2 > 0) & (np.minimum(ax, bx) - r_fine - 2 < n) & (np.maximum(ay, by) + r_fine + 2 > 0) & (np.minimum(ay, by) - r_fine - 2 < n)
    near &= np.isfinite(ax + ay + bx + by + za + zb)
    index = np.nonzero(near)[0]
    return ax[index], ay[index], za[index], bx[index], by[index], zb[index], radius_um[index]


def network_scene(net, dev, rules: tuple = (Looks("d17"), Looks("i1")), keep_cover: bool = False) -> Scene:
    """A network in the exchange format on the renderer's depth axis (42 cells from 10 um above the inner
    surface, bed-coded depths), its superficial slab and its noise zone: what `R.build_scene` builds."""
    dev = R.device(dev)
    centre = (float(net.meta["field"]["centre"][0]), float(net.meta["field"]["centre"][1]))
    thickness, _ = R._zone_thickness(net, dev, centre)
    return build_scene(dev, network_geometry(net, dev), R.Z0_UM, R.CELLS, dev.slabs["superficial"], thickness["inner"], rules, keep_cover, Path(net.prefix).name)


def region_device(dev, pixels: int):
    """The device with a smaller square field of the same pixel size (a region of a picture)."""
    dev = R.device(dev)
    return dev if pixels == dev.pixels else replace(dev, pixels=int(pixels), field_mm=dev.field_mm * pixels / dev.pixels)


def layout_scene(layout: Layout, dev, slab_bottom_um: float | None = None, thickness_um: float | None = None, rules: tuple = (Looks("d17"), Looks("i1")), keep_cover: bool = True, name: str = "") -> Scene:
    """A layout seen by a device: a slab from 10 um above the inner surface down to `slab_bottom_um` (None:
    the bottom of the device's superficial slab), with a noise zone of `thickness_um` (None: the slab's
    bottom) at every A-scan. Every lumen must lie inside the depth axis, which ends 30 um under the slab."""
    dev = region_device(dev, layout.pixels)
    bottom = float(dev.slabs["superficial"][1] if slab_bottom_um is None else slab_bottom_um)
    depth = np.broadcast_to(np.asarray(layout.depth_um, dtype=float), layout.ax.shape)
    radius = 0.5 * np.asarray(layout.lumen_um, dtype=float)
    z0 = float(R.Z0_UM)
    deepest = float((depth + radius).max()) if len(depth) else bottom
    cells = int(np.ceil((max(bottom, deepest) + 30.0 - z0) / DZ))
    if len(depth) and float((depth - radius).min()) < z0:
        raise ValueError("A lumen of the layout rises above the depth axis (10 um above the inner surface).")
    geometry = (FINE * layout.ax + MARGIN, FINE * layout.ay + MARGIN, depth.copy(), FINE * layout.bx + MARGIN, FINE * layout.by + MARGIN, depth.copy(), radius)
    thick = np.full((dev.pixels, dev.pixels), bottom if thickness_um is None else float(thickness_um))
    return build_scene(dev, geometry, z0, cells, (z0, bottom), thick, rules, keep_cover, name)


# ----------------------------------------------------------------------------- one acquisition


def _normals(scene: Scene, form: Form, seed: int, volume: int, stream: int) -> np.ndarray:
    """Standard normals per cell and A-scan: the renderer's field (its streams, AR(1) along the fast axis),
    then smoothed along depth if the form asks for it (cells beyond the axis come from a stream of their own)."""
    dev = scene.device
    rho = dev.speckle_corr if form.speckle_corr is None else form.speckle_corr
    fast_axis = 2 if volume == 0 else 1
    shape = (scene.cells, dev.pixels, dev.pixels)
    rng = np.random.default_rng([seed, volume] if stream == 0 else [seed, volume, stream])
    z = R._normal_field(shape, rho, rng, fast_axis, stationary=True)
    if form.speckle_depth_um > 0:
        w = depth_weights(form.speckle_depth_um).astype(np.float32)
        pad = len(w) // 2
        extra = R._normal_field((2 * pad, dev.pixels, dev.pixels), rho, np.random.default_rng([seed, volume, 900 + stream]), fast_axis, stationary=True)
        z = ndi.correlate1d(np.concatenate([extra[:pad], z, extra[pad:]], axis=0), w, axis=0, mode="constant")[pad : pad + scene.cells]
    return z


def seen_looks(scene: Scene, form: Form) -> list:
    """n of 3.7 per volume: the looks of every cell that the A-scan sees (the renderer's `_seen_looks`)."""
    key = ("seen", form.looks.key, form.looks_max)
    if key not in scene.cache:
        out = []
        for share, look in zip(scene.share, looks_of(scene, form.looks)):
            if form.looks_max is None:
                out.append(look.astype(np.float32))
                continue
            limit = float(form.looks_max)
            blood = share.astype(np.float64) * look
            above = np.cumsum(blood, axis=0) - blood
            part = np.clip((limit - above) / np.maximum(blood, 1e-9), 0.0, 1.0)
            part = np.where(blood > 0, part, (above < limit).astype(float))
            out.append((look * part).astype(np.float32))
        scene.cache[key] = out
    return scene.cache[key]


def _speckle(scene: Scene, form: Form, seed: int, volume: int, stream: int, n: np.ndarray) -> np.ndarray:
    """xi of 3.7: the largest of n looks in every cell, float32; the renderer's two routines."""
    if form.cv <= 0:
        return np.ones(n.shape, dtype=np.float32)
    z = _normals(scene, form, seed, volume, stream)
    if form.law == "weibull":  # R._law_speckle
        xi = np.ones(n.shape, dtype=np.float32)
        seen = n > 0
        u = np.clip(ndtr(z[seen].astype(np.float64)), 1e-300, 1.0)
        xi[seen] = R.look_law(form.cv, form.pairs).quantile(u ** (1.0 / n[seen].astype(np.float64)))
        return xi
    sd = np.sqrt(np.log(1.0 + form.cv * form.cv))  # R._looks_speckle
    zf = z.astype(np.float64)
    fractional = (n > 0) & (np.abs(n - 1.0) > 1e-6)
    if fractional.any():
        u = np.clip(ndtr(zf[fractional]), 1e-300, 1.0)
        zf[fractional] = ndtri(np.clip(u ** (1.0 / n[fractional].astype(np.float64)), 1e-300, 1.0 - 1e-16))
    return np.exp(sd * zf - 0.5 * sd * sd).astype(np.float32)


def project(scene: Scene, form: Form, seed: int, speckle: bool = True, tail_below: bool = False) -> dict:
    """F: the speckled projection of the slab (signal units, mean of the volumes, not smoothed); C: the same
    without speckle; with `tail_below` T: the second speckled projection of the slab's cells, of which the
    slab below shows `tail_weight` (D8)."""
    dev = scene.device
    p = dev.pixels
    centre = scene.z0_um + DZ * (np.arange(scene.cells) + 0.5)
    pick = (centre >= scene.slab[0]) & (centre < scene.slab[1])
    signals = signal_of(scene, form.overlap_b)
    seen = seen_looks(scene, form)
    quiet = form if speckle else replace(form, cv=0.0)
    out = {"F": np.zeros((p, p)), "C": np.zeros((p, p))}
    if tail_below:
        out["T"] = np.zeros((p, p))
    follow = form.looks_max is None
    weight = None
    if follow:
        weight = form.tail_weight(scene.calibre_um) if callable(form.tail_weight) else np.full((p, p), float(form.tail_weight))
        tail_looks = np.float32(DZ / form.looks.per_look_um)
    for volume, s in enumerate(signals):
        n = seen[volume]
        clean = np.where(n > 0, s.astype(np.float64), 0.0)
        value = clean * _speckle(scene, quiet, seed, volume, 0, n)
        best = value[pick].max(axis=0)
        if follow:
            # the tail under a lumen: in every cell below, the largest noise-free signal above it, times the
            # weight, where the cell is not itself lumen; its own grain (stream 7), a look per `per_look_um`
            above = np.maximum.accumulate(clean, axis=0)
            above = np.concatenate([np.zeros((1, p, p)), above[:-1]], axis=0)
            level = weight[None] * above * (1.0 - scene.share[volume].astype(np.float64))
            grain = _speckle(scene, quiet, seed, volume, 7, np.where(level > 0, tail_looks, np.float32(0.0)).astype(np.float32))
            best = np.maximum(best, (level * grain)[pick].max(axis=0))
        out["F"] += best / len(signals)
        out["C"] += clean[pick].max(axis=0) / len(signals)
        if tail_below:
            out["T"] += (clean[pick] * _speckle(scene, quiet, seed, volume, 7, n)[pick]).max(axis=0) / len(signals)
    return out


def acquire(scene: Scene, form: Form, seed: int = 1, display: Display | None = None, speckle: bool = True, floor: bool = True, tail_below: bool = False, gain_v: float | None = None) -> dict:
    """One acquisition of the scene under a form: the superficial picture as the device would show it.

    Returns image (uint8), linear (float32, units of V, before the white), flow (the smoothed projection in
    signal units), clean (the same without speckle), gain_v (the unit V), white_v, and with `tail_below` the
    tail that the slab below would show under these vessels (units of V)."""
    if int(seed) != seed or seed < 0:
        raise ValueError("A seed is a whole number from 0 up.")
    seed = int(seed)
    dev = scene.device
    display = Display.of(dev) if display is None else display
    smooth_px = dev.smooth_px if display.smooth_px is None else display.smooth_px
    smooth = lambda v: ndi.gaussian_filter(v, smooth_px, mode="nearest")  # noqa: E731
    if gain_v is None:
        gain_v = unit_v(form, slab_below_um=max(0.0, scene.slab[1] - 70.0))
    proj = project(scene, form, seed, speckle, tail_below)
    flow = smooth(proj["F"])
    p = dev.pixels
    noise = np.zeros((p, p))
    if floor and display.noise is not None:
        noise = gain_v * R._noise_field(display.noise, scene.thickness_um, np.random.default_rng([seed, 200]))
    v = np.maximum(display.gain * flow, noise) / gain_v
    if display.row_offset_removal > 0:
        means = v.mean(axis=1)
        trend = ndi.gaussian_filter1d(means, 15.0, mode="nearest")
        v = np.maximum(v - display.row_offset_removal * (means - trend)[:, None], 0.0)
    if display.local_background[0] > 0:
        amount, sigma_px = display.local_background[0], display.local_background[1] / dev.pitch_um
        v = np.maximum(v - amount * ndi.gaussian_filter(v, sigma_px, mode="nearest"), 0.0)
    white = float(np.percentile(v, display.white_at[0])) * 255.0 / display.white_at[1] if display.white is None else display.white
    shade = np.clip(v / white, 0.0, 1.0) if display.black == 0.0 else np.clip((v - display.black) / (white - display.black), 0.0, 1.0)
    if display.levels < 256:
        shade = np.round(shade * (display.levels - 1)) / (display.levels - 1)
    grey = np.round(255.0 * shade).astype(np.uint8)
    image = R._jpeg(grey, display.jpeg) if display.jpeg else grey
    out = {"image": image, "linear": v.astype(np.float32), "flow": flow, "clean": smooth(proj["C"]), "gain_v": gain_v, "white_v": white, "form": form.describe(), "seed": seed}
    if tail_below:
        weight = form.tail_weight(scene.calibre_um) if callable(form.tail_weight) else float(form.tail_weight)
        out["tail_below"] = (smooth(weight * proj["T"]) / gain_v).astype(np.float32)
    return out


def render_layout(layout: Layout, dev, form: Form, seed: int = 1, display: Display | None = None, slab_bottom_um: float | None = None, thickness_um: float | None = None, **more) -> dict:
    """A layout as a superficial-slab picture of a device under a form (a scene is built and thrown away;
    for more than one form or seed build the scene once with `layout_scene` and call `acquire`)."""
    rules = (form.looks,)
    return acquire(layout_scene(layout, dev, slab_bottom_um, thickness_um, rules), form, seed, display, **more)


# The three candidate forms at their start values, per device (the amendment of 19:05 and the published constants).
def candidates(device: str) -> dict:
    """D17 with the log-normal law (the specification), I1 with the law of I2 (the continuity experiment),
    and the form that follows the light, each at its start values for a device; nothing here is fitted."""
    # light: the raw volume's stretch law (0.4 + L / 6.9 um with four bands, 0.5 + L / 2.9 um without a split);
    # axial response: with four bands the one at which a capillary of 6.5 um stands over 12.5 um (the middle of
    # the 9 to 16 um that were read), without a split 6 um (assumed: a full-band axial resolution in tissue)
    start = {
        "angiovue_3mm": {"b": 0.32, "cv_spec": 0.45, "cv_law": 0.60, "pairs": 1, "light": Looks("light", 10.7, 6.9, 0.4)},
        "triton_3mm": {"b": 0.50, "cv_spec": 0.30, "cv_law": 0.35, "pairs": 3, "light": Looks("light", 6.0, 2.9, 0.5)},
        "plex_3mm": {"b": 0.55, "cv_spec": 0.30, "cv_law": 0.35, "pairs": 3, "light": Looks("light", 6.0, 2.9, 0.5)},
    }[device]
    return {
        "D17 (specification)": Form("lognormal", 1, start["cv_spec"], Looks("d17"), 8.0, start["b"]),
        "I1 + I2 (continuity)": Form("weibull", start["pairs"], start["cv_law"], Looks("i1"), 8.0, start["b"]),
        "light (follow)": Form("weibull", start["pairs"], start["cv_law"], start["light"], None, start["b"], 0.0, tail_by_calibre()),
    }
