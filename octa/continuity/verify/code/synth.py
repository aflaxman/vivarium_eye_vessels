"""Synthetic pictures whose answer is known, for the tests of the verifier (test_vm.py) and for the planted
tests of the colleague's measures (planted.py). Nothing here is taken from the colleague's test pictures.

net(...)          a square net of lines with a Gaussian profile on a floor, a white bar along the upper frame
                  (so that the 99th percentile is the bar), optional gaps, beading and noise
"""
from __future__ import annotations

import numpy as np

UM = 9.375


def net(n: int = 320, um: float = UM, pitch_um: float = 80.0, fwhm_um: float = 20.0, level: float = 0.55, floor: float = 0.10,
        gaps: int = 0, gap_px: int = 3, bead_cv: float = 0.0, noise_sd: float = 0.0, wall_gap_p: float = 0.0, seed: int = 0, bar: bool = True,
        angle_deg: float = 0.0) -> dict:
    """Grey picture (white bar = 240) and what was planted.

    gaps: number of gaps of `gap_px` pixels cut out of the lines, away from junctions (each makes two free
    ends). bead_cv: every pixel along a line is multiplied by a gamma variate of mean 1 and that CV (white
    along the line, the same across it). wall_gap_p: every pixel along a wall is set to the floor with
    that probability (a one-pixel gap). noise_sd: Gaussian noise of that SD (share of white) on everything.
    angle_deg: the net is turned by this angle (gaps and beading are then not available)."""
    rng = np.random.default_rng(seed)
    sigma = fwhm_um / 2.3548 / um
    pitch = pitch_um / um
    centres = np.arange(pitch, n - pitch / 2, pitch)
    centres = centres[(centres > 12) & (centres < n - 6)]
    x = np.arange(n, dtype=float)
    planted = {"um": um, "level": level, "floor": floor, "centres_px": centres.tolist(), "pitch_px": pitch}
    if angle_deg:
        a = np.radians(angle_deg)
        rr, cc = np.indices((n, n), dtype=float)
        u = (rr - n / 2) * np.cos(a) + (cc - n / 2) * np.sin(a)
        v = -(rr - n / 2) * np.sin(a) + (cc - n / 2) * np.cos(a)
        du = np.abs((u + pitch / 2) % pitch - pitch / 2)
        dv = np.abs((v + pitch / 2) % pitch - pitch / 2)
        lines = np.maximum(np.exp(-0.5 * (du / sigma) ** 2), np.exp(-0.5 * (dv / sigma) ** 2))
        img = floor + (level - floor) * lines
    else:
        horiz = np.zeros((n, n))
        vert = np.zeros((n, n))
        first, last = centres[0], centres[-1]
        span = (x >= first - 0.5) & (x <= last + 0.5)  # lines run from the first to the last crossing: no loose ends
        gap_list = []
        factors = {}
        n_lines = 2 * len(centres)
        per_line = np.zeros(n_lines, int)
        if gaps:
            for k in rng.integers(0, n_lines, size=gaps):
                per_line[k] += 1
        for k, c0 in enumerate(centres):
            for which in (0, 1):
                factor = np.ones(n)
                if bead_cv > 0:
                    shape = 1.0 / bead_cv**2
                    factor = rng.gamma(shape, 1.0 / shape, size=n)
                if wall_gap_p > 0:
                    factor = np.where(rng.random(n) < wall_gap_p, 0.0, factor)
                # gaps: in the middle third of a cell, so that a gap is never at a junction
                for _ in range(per_line[2 * k + which]):
                    cell = rng.integers(0, len(centres) - 1)
                    start = int(round(centres[cell] + pitch / 2 - gap_px / 2 + rng.integers(-1, 2)))
                    if factor[start : start + gap_px].min() == 0.0 and (factor[start - 1] == 0 or factor[start + gap_px] == 0):
                        continue
                    if (factor[max(start - 2, 0) : start + gap_px + 2] == 0).any():
                        continue  # no two gaps side by side
                    factor[start : start + gap_px] = 0.0
                    gap_list.append((which, k, start))
                profile = np.exp(-0.5 * ((x - c0) / sigma) ** 2)
                along = factor * span
                factors[(which, k)] = factor
                if which == 0:
                    horiz = np.maximum(horiz, profile[:, None] * along[None, :])
                else:
                    vert = np.maximum(vert, profile[None, :] * along[:, None])
        lines = np.maximum(horiz, vert)
        img = floor + (level - floor) * lines
        length_px = n_lines * (last - first) - len(gap_list) * gap_px
        planted.update({"factors": factors, "gaps": len(gap_list), "free_ends": 2 * len(gap_list), "length_mm": length_px * um * 1e-3,
                        "span_px": [float(first), float(last)], "cells": (len(centres) - 1) ** 2})
    if bar:
        img[:6] = 1.0
    if noise_sd > 0:
        img = img + noise_sd * rng.standard_normal(img.shape)
    planted["img"] = np.clip(np.round(240.0 * img), 0, 255).astype(np.float32)
    return planted


def inner_region(p: dict, n: int = 320, margin_px: int = 3) -> np.ndarray:
    """The square between the first and the last line (shrunk by a margin): where ends and length are counted."""
    first, last = p["span_px"]
    region = np.zeros((n, n), bool)
    a, b = int(np.ceil(first)) - margin_px, int(np.floor(last)) + margin_px + 1
    region[a:b, a:b] = True
    return region
