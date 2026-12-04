"""Width at half height across vessels whose lumen is known: rendered pictures only.

At the midpoint of every segment of a slab the cross-section of the exported picture is taken as in
analysis.py (mean of five parallel profiles one pixel apart, cubic interpolation, 1 um steps), with
the direction of the segment instead of an estimated one. Sections whose valleys on both sides are
deep (analysis' rule of isolation) are kept and grouped by lumen diameter.
"""
from __future__ import annotations

import numpy as np

import analysis as an
import instrument as oi
import raster

LUMEN_BINS = ((0.0, 8.0), (8.0, 14.0), (14.0, 22.0), (22.0, 32.0), (32.0, 45.0), (45.0, 70.0), (70.0, 200.0))


def known_lumen_widths(scene: oi.Scene, shot: oi.Shot, slab: str = "superficial", limit: int = 6000, seed: int = 0) -> dict:
    preset, grid = scene.preset, scene.grid
    img = shot.images[slab].astype(float)
    n = img.shape[0]
    um = 1000.0 * preset.field_mm / n
    seg = scene.segments
    wanted = {"superficial": (0,), "deep": (1,), "deep_raw": (1,), "all": (0, 1)}[slab]
    chosen = np.isin(scene.layer_model.slab_of(seg.depth), wanted)
    xm, ym = 0.5 * (seg.xa + seg.xb), 0.5 * (seg.ya + seg.yb)
    length = np.hypot(seg.xb - seg.xa, seg.yb - seg.ya)
    reach_um = 90.0
    border = (reach_um + 30.0) / 1000.0
    inside = (np.abs(xm - grid.centre[0]) < preset.field_mm / 2 - border) & (np.abs(ym - grid.centre[1]) < preset.field_mm / 2 - border)
    index = np.nonzero(chosen & inside & (length > 0.02))[0]
    rng = np.random.default_rng(seed)
    # every large vessel, a sample of the capillaries
    large = index[seg.kind[index] != raster.CAPILLARY]
    small = index[seg.kind[index] == raster.CAPILLARY]
    index = np.concatenate([large, rng.permutation(small)[: max(0, limit - len(large))]])
    coefficients = an.spline(img)
    floor = float(np.percentile(img, 5))
    v = an.large_vessels(img)["V"]
    rows = []
    for i in index:
        col = (xm[i] - (grid.centre[0] - preset.field_mm / 2)) / (um / 1000.0) - 0.5
        row = ((grid.centre[1] + preset.field_mm / 2) - ym[i]) / (um / 1000.0) - 0.5
        # the normal to the segment in picture coordinates (x to the right, y downwards)
        tx, ty = (seg.xb[i] - seg.xa[i]) / length[i], -(seg.yb[i] - seg.ya[i]) / length[i]
        angle = float(np.arctan2(tx, -ty))  # normal = (-ty, tx)
        profile = an.sample_profile(coefficients, row, col, angle, um, reach_um)
        m = an.measure_profile(profile)
        if m is None:
            continue
        if max(m["base_left"], m["base_right"]) > m["peak"] - 0.5 * (m["peak"] - floor):
            continue
        rows.append((2000.0 * seg.radius[i], m["fwhm"], m["steepest"], m["peak"] / v, int(seg.kind[i])))
    table = np.array(rows) if rows else np.zeros((0, 5))
    out = {"n": int(len(table)), "V": float(v), "bins": {}}
    for lo, hi in LUMEN_BINS:
        part = table[(table[:, 0] >= lo) & (table[:, 0] < hi)]
        if len(part) >= 8:
            out["bins"][f"{lo:.0f}-{hi:.0f}"] = {
                "n": int(len(part)),
                "lumen_um": float(np.median(part[:, 0])),
                "fwhm_um": float(np.median(part[:, 1])),
                "fwhm_q25": float(np.percentile(part[:, 1], 25)),
                "fwhm_q75": float(np.percentile(part[:, 1], 75)),
                "fwhm_min": float(part[:, 1].min()),
                "steepest_um": float(np.median(part[:, 2])),
                "widening_fwhm_um": float(np.median(part[:, 1] - part[:, 0])),
                "widening_steepest_um": float(np.median(part[:, 2] - part[:, 0])),
                "peak_over_V": float(np.median(part[:, 3])),
            }
    return out
