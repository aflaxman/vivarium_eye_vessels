"""Synthetic en face pictures whose content is known, for the tests of spokes.py.

A picture is drawn on a canvas of FINE fine pixels per pixel: every vessel is a polyline with a lumen
(um) and a signal (plateau = 1), drawn as the exact coverage of each fine pixel by the tube; the canvas
is blurred with a Gaussian beam, sampled, multiplied by speckle, given a noise floor, smoothed a little
and scaled so that the plateau has the grey V. The bed is the set of edges of a Voronoi diagram of
points that keep a least distance (a honeycomb-like mesh), every edge with its own signal.

Nothing here imitates an instrument in detail; it makes pictures in which the number, place, width,
straightness and direction of every wide vessel is known.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import Voronoi

FINE = 4
BEAM_FWHM_UM = 20.0


class Canvas:
    def __init__(self, pixels: int = 320, um: float = 9.375):
        self.pixels, self.um = pixels, um
        self.f_um = um / FINE
        self.signal = np.zeros((pixels * FINE, pixels * FINE), dtype=np.float32)

    def to_fine(self, pts_um: np.ndarray) -> np.ndarray:
        """Points (x to the right, y down, um from the upper left corner) as fine (row, column)."""
        pts = np.asarray(pts_um, dtype=float)
        return np.stack([pts[:, 1] / self.f_um - 0.5, pts[:, 0] / self.f_um - 0.5], axis=1)

    def tube(self, pts_um: np.ndarray, lumen_um: float, reads: float) -> None:
        """A vessel along the polyline that reads `reads` (plateau = 1) on its axis after the beam:
        the larger of what is there and its coverage times the height that gives that reading."""
        signal = reads / peak_factor(lumen_um)
        p = self.to_fine(pts_um)
        r = 0.5 * lumen_um / self.f_um
        n = self.signal.shape[0]
        for (r0, c0), (r1, c1) in zip(p[:-1], p[1:]):
            lo_r, hi_r = int(np.floor(min(r0, r1) - r - 1)), int(np.ceil(max(r0, r1) + r + 2))
            lo_c, hi_c = int(np.floor(min(c0, c1) - r - 1)), int(np.ceil(max(c0, c1) + r + 2))
            lo_r, hi_r, lo_c, hi_c = max(lo_r, 0), min(hi_r, n), max(lo_c, 0), min(hi_c, n)
            if hi_r <= lo_r or hi_c <= lo_c:
                continue
            rr = (np.arange(lo_r, hi_r) - r0)[:, None]
            cc = (np.arange(lo_c, hi_c) - c0)[None, :]
            dr, dc = r1 - r0, c1 - c0
            l2 = dr * dr + dc * dc
            t = np.clip((rr * dr + cc * dc) / l2, 0.0, 1.0) if l2 > 1e-12 else np.zeros((hi_r - lo_r, hi_c - lo_c))
            dist = np.hypot(rr - t * dr, cc - t * dc)
            cover = np.clip(r - dist + 0.5, 0.0, 1.0).astype(np.float32) * signal
            sub = self.signal[lo_r:hi_r, lo_c:hi_c]
            np.maximum(sub, cover, out=sub)

    def bed(self, spacing_um: float = 55.0, lumen_um: float = 6.5, signal: float = 0.5, spread: float = 0.15, seed: int = 0, hole: tuple[float, float, float] | None = None) -> int:
        """A mesh of capillaries; `hole` = (x, y, radius) in um keeps a disc free (the zone).
        The signal of an edge is what the edge reads after the beam: `signal` times a log-normal
        factor; it is drawn with the lumen and a height that gives that reading."""
        rng = np.random.default_rng(seed)
        side = self.pixels * self.um
        count = int(4.0 * (side + 200.0) ** 2 / spacing_um**2)
        pts = rng.uniform(-100.0, side + 100.0, (count, 2))
        keep = np.ones(count, dtype=bool)
        order = rng.permutation(count)
        cell = spacing_um
        grid: dict = {}
        for i in order:
            key = (int(pts[i, 0] // cell), int(pts[i, 1] // cell))
            ok = True
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for j in grid.get((key[0] + dx, key[1] + dy), ()):
                        if np.hypot(*(pts[i] - pts[j])) < spacing_um:
                            ok = False
            if ok:
                grid.setdefault(key, []).append(i)
            else:
                keep[i] = False
        vor = Voronoi(pts[keep])
        drawn = 0
        for a, b in vor.ridge_vertices:
            if a < 0 or b < 0:
                continue
            pa, pb = vor.vertices[a], vor.vertices[b]
            if not (-50 < pa[0] < side + 50 and -50 < pa[1] < side + 50):
                continue
            if hole is not None:
                mid = 0.5 * (pa + pb)
                if min(np.hypot(pa[0] - hole[0], pa[1] - hole[1]), np.hypot(pb[0] - hole[0], pb[1] - hole[1]), np.hypot(mid[0] - hole[0], mid[1] - hole[1])) < hole[2]:
                    continue
            s = signal * float(np.exp(spread * rng.standard_normal() - 0.5 * spread * spread))
            self.tube(np.array([pa, pb]), lumen_um, s)
            drawn += 1
        return drawn

    def clean(self) -> np.ndarray:
        """The picture without noise, plateau = 1."""
        sigma = BEAM_FWHM_UM / 2.3548 / self.f_um
        blurred = ndi.gaussian_filter(self.signal, sigma, mode="nearest")
        return blurred.reshape(self.pixels, FINE, self.pixels, FINE).mean(axis=(1, 3))

    def picture(self, seed: int = 0, speckle_cv: float = 0.25, floor: float = 0.05, v_grey: float = 200.0, smooth_px: float = 0.5) -> np.ndarray:
        rng = np.random.default_rng([seed, 77])
        clean = self.clean()
        k = 1.0 / speckle_cv**2
        noisy = clean * rng.gamma(k, 1.0 / k, clean.shape) + floor * rng.exponential(size=clean.shape)
        return np.clip(v_grey * ndi.gaussian_filter(noisy, smooth_px, mode="nearest"), 0, 255).astype(np.float32)


def peak_factor(lumen_um: float) -> float:
    """What a long tube of height 1 reads on its axis after the beam."""
    from scipy.special import erf

    return float(erf(lumen_um / (2.0 * np.sqrt(2.0) * BEAM_FWHM_UM / 2.3548)))


def apparent_width(lumen_um: float, gap_share: float = 0.0) -> float:
    """Full width of the beam-blurred tube at half height between its top and a gap that lies at
    `gap_share` of the top (noise-free, no neighbours)."""
    from scipy.special import erf

    sigma = BEAM_FWHM_UM / 2.3548
    t = np.linspace(0.0, 150.0, 6001)
    profile = 0.5 * (erf((t + 0.5 * lumen_um) / (np.sqrt(2.0) * sigma)) - erf((t - 0.5 * lumen_um) / (np.sqrt(2.0) * sigma)))
    level = 0.5 * (1.0 + gap_share) * profile[0]
    return float(2.0 * t[np.argmax(profile < level)])


def radial_line(centre_um: tuple[float, float], angle_deg: float, r0_um: float, r1_um: float, tilt_deg: float = 0.0, at_um: float | None = None) -> np.ndarray:
    """A straight line. Without tilt it lies on the radius of direction `angle_deg` (from +x towards +y,
    y down) from r0 to r1. With a tilt it passes through the point of that radius at distance `at_um`
    and makes the angle `tilt_deg` with the radius there; it is r1 - r0 long, centred on that point."""
    a = np.radians(angle_deg)
    u = np.array([np.cos(a), np.sin(a)])
    c = np.asarray(centre_um, dtype=float)
    if at_um is None:
        return np.array([c + r0_um * u, c + r1_um * u])
    b = a + np.radians(tilt_deg)
    w = np.array([np.cos(b), np.sin(b)])
    p = c + at_um * u
    half = 0.5 * (r1_um - r0_um)
    return np.array([p - half * w, p + half * w])


def arc_through(centre_um: tuple[float, float], angle_deg: float, at_um: float, bend_radius_um: float, length_um: float = 500.0, step_um: float = 4.0) -> np.ndarray:
    """A circular arc of radius of curvature `bend_radius_um` that passes through the point of the radius
    `angle_deg` at distance `at_um` and is radial there; `length_um` long, centred on that point."""
    a = np.radians(angle_deg)
    u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    p = np.asarray(centre_um, dtype=float) + at_um * u
    s = np.arange(-0.5 * length_um, 0.5 * length_um + step_um, step_um)
    phi = s / bend_radius_um
    return p[None, :] + bend_radius_um * np.sin(phi)[:, None] * u[None, :] + bend_radius_um * (1.0 - np.cos(phi))[:, None] * n[None, :]


def wave_through(centre_um: tuple[float, float], angle_deg: float, at_um: float, amplitude_um: float, wavelength_um: float, length_um: float = 500.0, step_um: float = 3.0, phase: float = 0.0) -> np.ndarray:
    """A sine wave about the radius `angle_deg`, centred on its point at distance `at_um`."""
    a = np.radians(angle_deg)
    u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    p = np.asarray(centre_um, dtype=float) + at_um * u
    s = np.arange(-0.5 * length_um, 0.5 * length_um + step_um, step_um)
    return p[None, :] + s[:, None] * u[None, :] + amplitude_um * np.sin(2.0 * np.pi * s / wavelength_um + phase)[:, None] * n[None, :]


def length_over_chord(pts: np.ndarray, centre_index: int | None = None, span_um: float = 200.0) -> float:
    """Length over chord of the part of a polyline that lies within span/2 of arc length of its middle."""
    seg = np.hypot(*np.diff(pts, axis=0).T)
    s = np.r_[0.0, np.cumsum(seg)]
    mid = 0.5 * s[-1] if centre_index is None else s[centre_index]
    lo, hi = mid - 0.5 * span_um, mid + 0.5 * span_um
    xs = np.interp([lo, hi], s, pts[:, 0])
    ys = np.interp([lo, hi], s, pts[:, 1])
    return float(span_um / np.hypot(xs[1] - xs[0], ys[1] - ys[0]))
