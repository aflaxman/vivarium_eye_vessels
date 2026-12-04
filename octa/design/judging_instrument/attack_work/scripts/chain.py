"""The core chain of the instrument specification as a small library, for the attack on the specification.

The functions `occupancy`, `sample`, `signals` and `project` are copies of
`spec_work/scripts/e3_core_chain.py` and `e6_slab_rule_display.py` (the scripts that produced the numbers
quoted in the specification), with the device as an argument instead of module constants. Nothing is
changed in what they compute: `selfcheck.py` renders one network with this copy and compares with the
numbers that E3 stored.

Added here, each written from the text of the specification (section in brackets), because E3 and E6 did
not have them: the zone noise (3.9), tails and removal (3.8, 3.9), the scan plan and displaced sampling
(3.5, 3.6), bright lines (3.10), the display (3.11).
"""
from __future__ import annotations

import io
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import lfilter
from scipy.special import ndtr, ndtri

DESIGN = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
CODE = DESIGN / "judging_instrument" / "measure_code"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

FINE = 4
MARGIN = 8 * FINE
DZ_UM = 5.0
CELL_FREE_UM = 0.9
ALPHA_PER_MS, V_REF = 2.0, 1.3


def overlap_b(pitch_um: float) -> float:
    """Specification 3.4: 0.32 + 0.027 max(0, p - 11.5), not above 0.63."""
    return float(min(0.63, 0.32 + 0.027 * max(0.0, pitch_um - 11.5)))


@dataclass(frozen=True)
class Device:
    name: str
    field_mm: float
    pixels: int
    volumes: int
    tau_ms: float
    smooth_px: float
    slabs: dict  # name -> (top um, bottom um), flat
    beam_fwhm_um: float = 8.6
    scan_duty: float = 0.85
    b: float | None = None  # None: from the pitch by overlap_b
    z0_um: float = -10.0
    cells: int = 42
    speckle_cv: float = 0.45
    speckle_corr: float = 0.15
    measure_as: str | None = None

    @property
    def pitch_um(self) -> float:
        return 1000.0 * self.field_mm / self.pixels

    @property
    def fine_um(self) -> float:
        return self.pitch_um / FINE

    @property
    def overlap(self) -> float:
        return overlap_b(self.pitch_um) if self.b is None else self.b


ANGIOVUE_CUT = {"superficial": (-10.0, 102.0), "deep": (102.0, 190.0), "all": (-10.0, 190.0)}
ZEISS_CUT = {"superficial": (-10.0, 140.0), "deep": (140.0, 200.0), "all": (-10.0, 200.0)}
DEVICES = {
    "angiovue_3mm": Device("angiovue_3mm", 3.0, 304, 2, 5.0, 0.5, ANGIOVUE_CUT),
    "angiovue_6mm_hd": Device("angiovue_6mm_hd", 6.0, 400, 2, 5.0, 0.5, ANGIOVUE_CUT),
    "triton_3mm": Device("triton_3mm", 3.0, 320, 1, 3.7, 0.55, ANGIOVUE_CUT),
    "triton_6mm": Device("triton_6mm", 6.0, 320, 1, 3.7, 0.55, ANGIOVUE_CUT),
    "plex_3mm": Device("plex_3mm", 3.0, 300, 1, 3.5, 0.58, ZEISS_CUT, speckle_corr=0.5),
    "plex_6mm": Device("plex_6mm", 6.0, 500, 1, 3.5, 0.42, ZEISS_CUT, speckle_corr=0.1),
}


def plateau_gain(cv: float, cells: int = 8) -> float:
    """Specification 3.7: the expected largest of `cells` independent log-normal values of mean 1."""
    if cv <= 0:
        return 1.0
    sd = np.sqrt(np.log(1.0 + cv * cv))
    u = (np.arange(200001) + 0.5) / 200001.0
    return float(np.mean(np.exp(sd * ndtri(u ** (1.0 / cells)) - 0.5 * sd * sd)))


def flow_weight(segments, tau_ms: float) -> np.ndarray:
    speed = segments["speed"].to_numpy(float)
    full = segments["radius"].to_numpy(float) * 1000.0
    red = np.abs(speed) * (full / np.maximum(full - CELL_FREE_UM, 0.5)) ** 2
    return np.where(np.isfinite(speed), 1.0 - np.exp(-ALPHA_PER_MS * tau_ms * red / V_REF), 1.0)


def occupancy(nodes, segments, dev: Device, shrink_um: float = 0.0, flow: bool = False, centre=(0.0, 0.0), weight=None):
    """Copy of e3_core_chain.occupancy. Coverage (0..255) of every depth cell on the fine grid."""
    f_um = dev.fine_um
    n = dev.pixels * FINE + 2 * MARGIN
    cells = dev.cells
    cover = np.zeros((cells, n, n), dtype=np.uint8)
    moving = np.zeros((cells, n, n), dtype=np.uint8) if flow else None
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    half = dev.field_mm / 2.0
    cx, cy = centre
    ax, bx = (x[a] - cx + half) * 1000.0 / f_um + MARGIN, (x[b] - cx + half) * 1000.0 / f_um + MARGIN
    ay, by = (half - (y[a] - cy)) * 1000.0 / f_um + MARGIN, (half - (y[b] - cy)) * 1000.0 / f_um + MARGIN
    az, bz = z[a] * 1000.0, z[b] * 1000.0
    radius_um = segments["radius"].to_numpy(float) * 1000.0 - shrink_um
    if weight is None:
        weight = flow_weight(segments, dev.tau_ms) if flow else np.ones(len(a))
    drawn = 0
    outside = 0
    for i in range(len(a)):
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
        cov = np.clip(r - dist + 0.5, 0.0, 1.0)
        mask = cov > 0
        if not mask.any():
            continue
        zc = az[i] + t * (bz[i] - az[i])
        h = np.sqrt(np.maximum(r_um * r_um - (dist * f_um) ** 2, 0.0))
        klo = np.floor((zc - h - dev.z0_um) / DZ_UM).astype(int)
        khi = np.floor((zc + h - dev.z0_um) / DZ_UM).astype(int)
        if int(klo[mask].min()) < 0 or int(khi[mask].max()) > cells - 1:
            outside += 1
        value = np.round(cov * 255.0).astype(np.uint8)
        wvalue = np.round(cov * weight[i] * 255.0).astype(np.uint8) if flow else None
        for k in range(max(int(klo[mask].min()), 0), min(int(khi[mask].max()), cells - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                sub = cover[k, y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
                if flow:
                    sub = moving[k, y0:y1, x0:x1]
                    np.maximum(sub, wvalue * m, out=sub)
        drawn += 1
    return cover, moving, {"drawn": drawn, "outside_depth_axis": outside}


def sample(fine: np.ndarray) -> np.ndarray:
    """Values at the A-scan centres: mean of the four fine pixels round each centre (copy of E3)."""
    c = fine[MARGIN:-MARGIN, MARGIN:-MARGIN]
    return 0.25 * (c[1::FINE, 1::FINE] + c[2::FINE, 1::FINE] + c[1::FINE, 2::FINE] + c[2::FINE, 2::FINE])


def beam_sigmas(dev: Device, defocus_um: float = 0.0) -> tuple[float, float]:
    sigma = float(np.hypot(dev.beam_fwhm_um, defocus_um)) / 2.3548 / dev.fine_um
    fast = float(np.hypot(sigma, dev.scan_duty * FINE / np.sqrt(12.0)))
    return sigma, fast


def cell_signal_fine(cover_k: np.ndarray, moving_k, dev: Device, fast_axis: int) -> np.ndarray:
    """Noise-free signal of one cell on the fine grid for a volume whose fast axis is the array axis `fast_axis`."""
    sigma, fast = beam_sigmas(dev)
    sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
    o = ndi.gaussian_filter(cover_k.astype(np.float32) / 255.0, sig, mode="constant")
    og = o if moving_k is None else ndi.gaussian_filter(moving_k.astype(np.float32) / 255.0, sig, mode="constant")
    return og / (dev.overlap * (1.0 - o) + o + 1e-12)


def signals(cover: np.ndarray, moving, dev: Device) -> list[np.ndarray]:
    """Copy of e3_core_chain.signals: noise-free signal of every cell at the A-scans, per volume."""
    out = []
    for fast_axis in (1, 0)[: dev.volumes]:
        s = np.zeros((dev.cells, dev.pixels, dev.pixels), dtype=np.float32)
        for k in range(dev.cells):
            if not cover[k].any():
                continue
            s[k] = sample(cell_signal_fine(cover[k], None if moving is None else moving[k], dev, fast_axis))
        out.append(s)
    return out


def speckle_field(shape, cv: float, rho: float, rng, fast_axis: int) -> np.ndarray:
    """Copy of the speckle of e3_core_chain.acquire (independent cells)."""
    zf = rng.standard_normal(shape).astype(np.float32)
    if rho > 0:
        zf = lfilter([np.sqrt(1.0 - rho * rho)], [1.0, -rho], zf, axis=fast_axis).astype(np.float32)
        zf /= zf.std()
    sd = np.sqrt(np.log(1.0 + cv * cv))
    return np.exp(sd * zf - 0.5 * sd * sd)


def project(sig: list[np.ndarray], dev: Device, cv: float, seed: int, noise_scale: float = 0.0084, slabs: dict | None = None, per_volume: bool = False):
    """Copy of e3_core_chain.acquire: speckle and the weak exponential noise per cell, maximum over the
    cells of each slab, mean of the volumes. With per_volume the unmerged maps are returned as well."""
    slabs = dev.slabs if slabs is None else slabs
    centre = dev.z0_um + DZ_UM * (np.arange(dev.cells) + 0.5)
    out = {name: np.zeros((dev.pixels, dev.pixels), dtype=np.float64) for name in slabs}
    parts = []
    for volume, s in enumerate(sig):
        rng = np.random.default_rng([seed, volume])
        fast_axis = 2 if volume == 0 else 1
        value = s * speckle_field(s.shape, cv, dev.speckle_corr, rng, fast_axis) if cv > 0 else s.copy()
        if noise_scale > 0:
            value = np.maximum(value, noise_scale * rng.exponential(size=s.shape).astype(np.float32))
        one = {}
        for name, (top, bottom) in slabs.items():
            pick = (centre >= top) & (centre < bottom)
            one[name] = value[pick].max(axis=0)
            out[name] += one[name] / len(sig)
        parts.append(one)
    return (out, parts) if per_volume else out


def clean_projection(sig: list[np.ndarray], dev: Device, slabs: dict | None = None) -> dict:
    """C_S of 3.7: the largest noise-free cell of the slab, mean of the volumes."""
    slabs = dev.slabs if slabs is None else slabs
    centre = dev.z0_um + DZ_UM * (np.arange(dev.cells) + 0.5)
    out = {}
    for name, (top, bottom) in slabs.items():
        pick = (centre >= top) & (centre < bottom)
        out[name] = np.mean([s[pick].max(axis=0) for s in sig], axis=0)
    return out


def above(sig: list[np.ndarray], dev: Device, top_um: float) -> list[np.ndarray]:
    """A_v,S of 3.8: the largest noise-free cell above the top of a slab, per volume."""
    centre = dev.z0_um + DZ_UM * (np.arange(dev.cells) + 0.5)
    pick = centre < top_um
    return [s[pick].max(axis=0) for s in sig]


def smooth(v: np.ndarray, dev: Device) -> np.ndarray:
    return ndi.gaussian_filter(v, dev.smooth_px, mode="nearest")


def display_e3(slabs: dict, dev: Device, p99_grey: float = 209.0) -> tuple[dict, float]:
    """The display of E3: smoothing, white per picture so that the 99th percentile of the superficial slab is p99_grey."""
    sm = {name: smooth(v, dev) for name, v in slabs.items()}
    white = float(np.percentile(sm["superficial"], 99.0)) * 255.0 / p99_grey
    return {name: np.clip(np.round(255.0 * v / white), 0, 255).astype(np.uint8) for name, v in sm.items()}, white


def display_spec(linear_v: np.ndarray, white: float, black: float = 0.0, levels: int = 256, ceiling: int = 255, jpeg: int | None = None, gain: float = 1.0, local: tuple[float, float] = (0.0, 0.0), row_removal: float = 0.0) -> np.ndarray:
    """Specification 3.11 on a picture in units of V (d = L / plateau_gain); local = (amount, sigma in px)."""
    d = linear_v * gain
    if row_removal > 0:
        m = d.mean(axis=1)
        trend = ndi.gaussian_filter1d(m, 15.0, mode="nearest")
        d = np.maximum(d - row_removal * (m - trend)[:, None], 0.0)
    if local[0] > 0:
        d = np.maximum(d - local[0] * ndi.gaussian_filter(d, local[1], mode="nearest"), 0.0)
    v = np.clip((d - black) / (white - black), 0.0, 1.0)
    if levels < 256:
        v = np.round(v * (levels - 1)) / (levels - 1)
    grey = np.round(ceiling * v).astype(np.uint8)
    if jpeg:
        buffer = io.BytesIO()
        Image.fromarray(grey).convert("RGB").save(buffer, "JPEG", quality=jpeg)
        buffer.seek(0)
        grey = np.asarray(Image.open(buffer).convert("L"))
    return grey


# ------------------------------------------------------------------ zone noise (3.9)


def laplace_quantile(u: np.ndarray) -> np.ndarray:
    return np.where(u >= 0.5, -np.log(2.0 * (1.0 - u)), np.log(2.0 * u))


def zone_field(shape, corr_slow_px: float, corr_fast_px: float, rng) -> np.ndarray:
    """u_Z of 3.9: a normal field filtered with (slow over the row index, fast over the column index),
    wrapped, divided by its standard deviation, through the normal distribution function."""
    z = ndi.gaussian_filter(rng.standard_normal(shape), (corr_slow_px, corr_fast_px), mode="wrap")
    z /= z.std()
    return np.clip(ndtr(z), 1e-9, 1.0 - 1e-9)


def zone_noise(u: np.ndarray, family: str, scale: float, offset: float, k: np.ndarray, psi: float | np.ndarray = 1.0) -> np.ndarray:
    """N_S,Z of 3.9 in units of V (to be multiplied by plateau_gain, g and the background setting)."""
    kk = np.asarray(psi * k, dtype=float)
    good = kk > 0
    p = np.where(good, u ** (1.0 / np.where(good, kk, 1.0)), 0.5)
    x = laplace_quantile(p) if family == "laplace" else ndtri(p)
    return np.where(good, np.maximum(0.0, offset + scale * x), 0.0)


def read_grey(path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L"))


def load_cached(net: str):
    import render_lib as rl

    nodes, segments, meta = rl.network(net)
    return nodes.reset_index(drop=True), segments, meta
