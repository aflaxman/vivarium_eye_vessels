"""The chain of the instrument specification with the changes that the answers to the attack try.

`chain_attack.py` beside this file is an unchanged copy of the attacker's `attack_work/scripts/chain.py`,
which is itself a copy of the E3 chain (it gives E3's stored numbers to every digit). This module adds:

  occupancy_looks   as chain_attack.occupancy, and a third array per cell: the looks of the lumen in the cell
  signals_looks     noise-free signal, share of the beam over lumen and looks of every cell at the A-scans
  project_looks     speckle and projection with
                      mode "cells": every touched cell is one look (E3, version 1 of the specification)
                      mode "frac":  the looks of a lumen are 1 + height / 5 um, shared out over its cells by
                                    the height of lumen in each; the speckle of a cell is the largest of a
                                    fractional number of looks
                      looks_max:    an A-scan sees only the first looks_max looks of blood, from the top
                      atten_um:     rival form: the signal falls as exp(-blood above / atten_um)

With mode "cells", looks_max = inf and atten_um = inf the function is E3's `acquire` (checked in a1_selfcheck.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import lfilter
from scipy.special import ndtr, ndtri

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_attack as ch  # noqa: E402

DZ = ch.DZ_UM
FINE, MARGIN = ch.FINE, ch.MARGIN


def occupancy_looks(nodes, segments, dev, shrink_um: float = 0.0, flow: bool = False, centre=(0.0, 0.0), weight=None, cap: bool = False):
    """Coverage (0..255) of every depth cell on the fine grid, the same weighted by flow, and the looks
    (x 100) that the lumen has in the cell: phi_k = h_k (1/5 + 1/d), h_k the height of lumen inside cell k
    under the fine pixel and d the height of the whole lumen there, so that the looks of a lumen sum to
    1 + d / 5 whatever its place in the raster. Where the lumen has no height (the ramp at its edge) the
    cell of the axis has one look.

    cap (A10): the ramp at the edge is not allowed above the width of the lumen, min(1, 2 r) fine pixels, which
    is the exact share for a vessel along an axis of the grid at every radius; it acts only below half a fine
    pixel. The default is the rule as every run before A10 had it."""
    f_um = dev.fine_um
    n = dev.pixels * FINE + 2 * MARGIN
    cells = dev.cells
    cover = np.zeros((cells, n, n), dtype=np.uint8)
    looks = np.zeros((cells, n, n), dtype=np.uint8)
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
        weight = ch.flow_weight(segments, dev.tau_ms) if flow else np.ones(len(a))
    drawn = 0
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
        cov = np.clip(r - dist + 0.5, 0.0, min(1.0, 2.0 * r) if cap else 1.0)
        mask = cov > 0
        if not mask.any():
            continue
        zc = az[i] + t * (bz[i] - az[i])
        h = np.sqrt(np.maximum(r_um * r_um - (dist * f_um) ** 2, 0.0))
        klo = np.floor((zc - h - dev.z0_um) / DZ).astype(int)
        khi = np.floor((zc + h - dev.z0_um) / DZ).astype(int)
        value = np.round(cov * 255.0).astype(np.uint8)
        wvalue = np.round(cov * weight[i] * 255.0).astype(np.uint8) if flow else None
        per_um = 1.0 / DZ + 1.0 / np.maximum(2.0 * h, 1e-9)
        for k in range(max(int(klo[mask].min()), 0), min(int(khi[mask].max()), cells - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                sub = cover[k, y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
                if flow:
                    sub = moving[k, y0:y1, x0:x1]
                    np.maximum(sub, wvalue * m, out=sub)
                top = dev.z0_um + DZ * k
                hk = np.clip(np.minimum(zc + h, top + DZ) - np.maximum(zc - h, top), 0.0, DZ)
                phi = np.where(h > 1e-6, hk * per_um, 1.0)
                sub = looks[k, y0:y1, x0:x1]
                np.maximum(sub, np.clip(np.round(100.0 * phi), 0, 255).astype(np.uint8) * m, out=sub)
        drawn += 1
    return cover, moving, looks, {"drawn": drawn}


def signals_looks(cover, moving, looks, dev):
    """Per volume the triple (s, o, lk) on the A-scan grid: noise-free signal of every cell (the law of
    3.4), the share of the beam that lies over lumen in the cell, and the looks of that lumen (the mean
    of the looks array over the lumen under the beam). With looks None, lk is 1 where the cell holds
    signal: one look per touched cell."""
    out = []
    sigma, fast = ch.beam_sigmas(dev)
    for fast_axis in (1, 0)[: dev.volumes]:
        sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
        s = np.zeros((dev.cells, dev.pixels, dev.pixels), dtype=np.float32)
        o = np.zeros_like(s)
        lk = np.zeros_like(s)
        for k in range(dev.cells):
            if not cover[k].any():
                continue
            c = cover[k].astype(np.float32) / 255.0
            of = ndi.gaussian_filter(c, sig, mode="constant")
            mf = of if moving is None else ndi.gaussian_filter(moving[k].astype(np.float32) / 255.0, sig, mode="constant")
            s[k] = ch.sample(mf / (dev.overlap * (1.0 - of) + of + 1e-12))
            o[k] = ch.sample(of)
            if looks is None:
                lk[k] = (s[k] > 0) | (o[k] > 0)
            else:
                lf = ch.sample(ndi.gaussian_filter(c * (looks[k].astype(np.float32) / 100.0), sig, mode="constant"))
                lk[k] = np.where(o[k] > 1e-6, lf / np.maximum(o[k], 1e-6), 0.0)
        out.append((s, o, lk))
    return out


def looks_gain(cv: float, looks: float) -> float:
    """Expected largest of a (fractional) number of independent log-normal looks of mean 1."""
    return ch.plateau_gain(cv, looks)


def seen_looks(o, lk, looks_max: float):
    """Looks of every cell that the A-scan sees: the first looks_max looks of blood, counted from the top
    of the A-scan; blood above counts by the share of the beam it fills. Returns (phi', blood above)."""
    blood = o.astype(np.float64) * lk
    above = np.cumsum(blood, axis=0) - blood
    if np.isfinite(looks_max):
        share = np.clip((looks_max - above) / np.maximum(blood, 1e-9), 0.0, 1.0)
        share = np.where(blood > 0, share, (above < looks_max).astype(float))
    else:
        share = np.ones_like(blood)
    return lk * share, above


def project_looks(sig3, dev, cv: float, seed: int, slabs=None, looks_max: float = np.inf, atten_um: float = np.inf, per_volume: bool = False, stream: int = 0):
    """Speckle and projection. sig3: list of (s, o, lk) per volume. slabs: name -> (top, bottom) in um,
    numbers or arrays on the A-scan grid. Returns (F, C[, parts]): the speckled projection and the
    noise-free one, each the mean of the volumes."""
    slabs = dev.slabs if slabs is None else slabs
    centre = (dev.z0_um + DZ * (np.arange(dev.cells) + 0.5))[:, None, None]
    sd = np.sqrt(np.log(1.0 + cv * cv)) if cv > 0 else 0.0
    F = {name: np.zeros((dev.pixels, dev.pixels)) for name in slabs}
    C = {name: np.zeros((dev.pixels, dev.pixels)) for name in slabs}
    parts = []
    for volume, (s, o, lk) in enumerate(sig3):
        rng = np.random.default_rng([seed, volume] if stream == 0 else [seed, volume, stream])
        fast_axis = 2 if volume == 0 else 1
        phi, above = seen_looks(o, lk, looks_max)
        amp = s.astype(np.float64)
        if np.isfinite(atten_um):
            amp = amp * np.exp(-DZ * above / atten_um)
        clean = np.where(phi > 0, amp, 0.0)
        if cv > 0:
            zf = rng.standard_normal(s.shape).astype(np.float32)
            if dev.speckle_corr > 0:
                rho = dev.speckle_corr
                zf = lfilter([np.sqrt(1.0 - rho * rho)], [1.0, -rho], zf, axis=fast_axis).astype(np.float32)
                zf /= zf.std()
            zf = zf.astype(np.float64)
            frac = (phi > 0) & (np.abs(phi - 1.0) > 1e-6)
            if frac.any():
                u = np.clip(ndtr(zf[frac]), 1e-300, 1.0)
                zf[frac] = ndtri(np.clip(u ** (1.0 / phi[frac]), 1e-300, 1.0 - 1e-16))
            value = clean * np.exp(sd * zf - 0.5 * sd * sd)
        else:
            value = clean
        one = {}
        for name, (top, bottom) in slabs.items():
            pick = (centre >= np.asarray(top)[None]) & (centre < np.asarray(bottom)[None]) if np.ndim(top) else ((centre >= top) & (centre < bottom))
            one[name] = np.where(pick, value, 0.0).max(axis=0)
            F[name] += one[name] / len(sig3)
            C[name] += np.where(pick, clean, 0.0).max(axis=0) / len(sig3)
        parts.append(one)
    return (F, C, parts) if per_volume else (F, C)


def slab_looks(sig3, dev, slabs, looks_max: float = np.inf):
    """Looks that the A-scan sees in each slab (sum over the cells of the slab, not above looks_max), and
    the noise-free signal of the slab; each the mean of the volumes."""
    centre = (dev.z0_um + DZ * (np.arange(dev.cells) + 0.5))[:, None, None]
    looks = {name: np.zeros((dev.pixels, dev.pixels)) for name in slabs}
    clean = {name: np.zeros((dev.pixels, dev.pixels)) for name in slabs}
    for s, o, lk in sig3:
        phi, _ = seen_looks(o, lk, looks_max)
        for name, (top, bottom) in slabs.items():
            pick = (centre >= np.asarray(top)[None]) & (centre < np.asarray(bottom)[None]) if np.ndim(top) else ((centre >= top) & (centre < bottom))
            n = np.where(pick, phi, 0.0).sum(axis=0)
            looks[name] += np.minimum(n, looks_max if np.isfinite(looks_max) else n) / len(sig3)
            clean[name] += np.where(pick & (phi > 0), s, 0.0).max(axis=0) / len(sig3)
    return looks, clean


def gain_table(cv: float, looks: np.ndarray) -> np.ndarray:
    """looks_gain for an array of looks, by a table in steps of 0.05 look (0 looks: gain 0)."""
    grid = np.arange(0.05, 40.0001, 0.05)
    table = np.array([ch.plateau_gain(cv, n) for n in grid]) if cv > 0 else np.ones(len(grid))
    return np.where(looks > 0.025, np.interp(looks, grid, table), 0.0)
