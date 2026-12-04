"""Registration of two acquisitions of one eye, and how far it can be trusted. The verifier's own code.

register(a, b)       b brought to the grid of a: one shift for the whole picture, then an affine field and a
                     quadratic field fitted to the shifts of blocks (normalised cross-correlation of the
                     pictures smoothed with one pixel, peak to a tenth of a pixel by a parabola)
residual(a, b_reg)   the shifts of small blocks that are left after it (what a quadratic field cannot follow,
                     plus the scatter of the estimate itself)
local_refine(...)    a smooth field from those block shifts, for the question how much is left after it

A field D is such that b_registered(r, c) = b(r + D_r(r, c), c + D_c(r, c)).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi


def _ncc_peak(a: np.ndarray, b: np.ndarray, reach: int) -> tuple[float, float, float]:
    """Shift (dr, dc) of the content of b against a (b(r + dr, c + dc) looks like a(r, c)) within `reach`
    pixels, and the correlation at the peak. a and b: equally large windows; b is searched inside a larger
    frame by cutting a's centre."""
    h, w = a.shape
    core = a[reach : h - reach, reach : w - reach]
    core = core - core.mean()
    cs = np.sqrt((core**2).sum())
    if cs <= 0:
        return 0.0, 0.0, 0.0
    best = np.full((2 * reach + 1, 2 * reach + 1), -2.0)
    for dr in range(-reach, reach + 1):
        for dc in range(-reach, reach + 1):
            win = b[reach + dr : h - reach + dr, reach + dc : w - reach + dc]
            win = win - win.mean()
            ws = np.sqrt((win**2).sum())
            best[dr + reach, dc + reach] = (core * win).sum() / (cs * ws) if ws > 0 else -2.0
    i, j = np.unravel_index(np.argmax(best), best.shape)
    peak = float(best[i, j])

    def parabola(m1, m0, p1):
        d = m1 - 2 * m0 + p1
        return 0.0 if d >= 0 else float(np.clip(0.5 * (m1 - p1) / d, -0.5, 0.5))

    sr = parabola(best[i - 1, j], best[i, j], best[i + 1, j]) if 0 < i < 2 * reach else 0.0
    sc = parabola(best[i, j - 1], best[i, j], best[i, j + 1]) if 0 < j < 2 * reach else 0.0
    return float(i - reach + sr), float(j - reach + sc), peak


def block_shifts(a: np.ndarray, b: np.ndarray, block: int = 64, step: int = 32, reach: int = 6, smooth: float = 1.0, mask: np.ndarray | None = None) -> dict:
    """Shifts of blocks of a in b. `mask`: pixels of a that count (others are set to the block's mean)."""
    sa, sb = ndi.gaussian_filter(a.astype(float), smooth), ndi.gaussian_filter(b.astype(float), smooth)
    h, w = a.shape
    rows, cols, drs, dcs, peaks = [], [], [], [], []
    for r0 in range(0, h - block + 1, step):
        for c0 in range(0, w - block + 1, step):
            wa, wb = sa[r0 : r0 + block, c0 : c0 + block], sb[r0 : r0 + block, c0 : c0 + block]
            if mask is not None:
                m = mask[r0 : r0 + block, c0 : c0 + block]
                if m.mean() < 0.3:
                    continue
                wa = np.where(m, wa, wa[m].mean())
                wb = np.where(m, wb, wb[m].mean())
            dr, dc, peak = _ncc_peak(wa, wb, reach)
            rows.append(r0 + block / 2 - 0.5)
            cols.append(c0 + block / 2 - 0.5)
            drs.append(dr)
            dcs.append(dc)
            peaks.append(peak)
    return {"row": np.array(rows), "col": np.array(cols), "dr": np.array(drs), "dc": np.array(dcs), "peak": np.array(peaks)}


def _design(r: np.ndarray, c: np.ndarray, shape: tuple, order: int) -> np.ndarray:
    x, y = (c - shape[1] / 2) / shape[1], (r - shape[0] / 2) / shape[0]
    cols = [np.ones_like(x), x, y]
    if order >= 2:
        cols += [x * x, x * y, y * y]
    return np.stack(cols, axis=1)


def fit_field(s: dict, shape: tuple, order: int, least_peak: float = 0.3) -> tuple[np.ndarray, np.ndarray]:
    """Polynomial field through the block shifts (blocks with a weak peak or far from the fit left out)."""
    ok = s["peak"] >= least_peak
    if ok.sum() < 8:
        ok = s["peak"] >= np.sort(s["peak"])[max(len(s["peak"]) - 8, 0)]
    m = _design(s["row"], s["col"], shape, order)
    for _ in range(4):
        cr, *_ = np.linalg.lstsq(m[ok], s["dr"][ok], rcond=None)
        cc, *_ = np.linalg.lstsq(m[ok], s["dc"][ok], rcond=None)
        err = np.hypot(m @ cr - s["dr"], m @ cc - s["dc"])
        limit = max(1.0, 2.5 * np.median(err[ok]))
        new = (s["peak"] >= least_peak) & (err <= limit)
        if new.sum() < 8 or np.array_equal(new, ok):
            break
        ok = new
    rr, cc_ = np.indices(shape, dtype=float)
    full = _design(rr.ravel(), cc_.ravel(), shape, order)
    return (full @ cr).reshape(shape), (full @ cc).reshape(shape)


def warp(b: np.ndarray, dr: np.ndarray, dc: np.ndarray, order: int = 1) -> np.ndarray:
    rr, cc = np.indices(b.shape, dtype=float)
    return ndi.map_coordinates(b.astype(float), [rr + dr, cc + dc], order=order, mode="constant", cval=np.nan)


def register(a: np.ndarray, b: np.ndarray, first_reach: int = 30) -> dict:
    """Returns the registered b (NaN where b has no data), the field, and what each step found."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    shape = a.shape
    # 1. one shift, on the pictures smoothed with two pixels and shrunk by two
    sa, sb = ndi.gaussian_filter(a, 2.0)[::2, ::2], ndi.gaussian_filter(b, 2.0)[::2, ::2]
    dr0, dc0, peak0 = _ncc_peak(sa, sb, first_reach // 2)
    dr = np.full(shape, 2.0 * dr0)
    dc = np.full(shape, 2.0 * dc0)
    steps = [{"step": "shift", "dr": 2.0 * dr0, "dc": 2.0 * dc0, "peak": peak0}]
    for name, order, block, step, reach in (("affine", 1, 96, 32, 8), ("affine again", 1, 64, 32, 5), ("quadratic", 2, 64, 24, 4), ("quadratic again", 2, 48, 24, 3)):
        cur = np.nan_to_num(warp(b, dr, dc), nan=float(np.nanmedian(b)))
        s = block_shifts(a, cur, block, step, reach)
        fr, fc = fit_field(s, shape, order)
        dr, dc = dr + fr, dc + fc
        steps.append({"step": name, "rms_block_shift_px": float(np.sqrt(np.mean(s["dr"] ** 2 + s["dc"] ** 2))), "median_peak": float(np.median(s["peak"]))})
    return {"b": warp(b, dr, dc), "dr": dr, "dc": dc, "steps": steps}


def residual(a: np.ndarray, b_reg: np.ndarray, block: int = 48, step: int = 24, reach: int = 4, mask: np.ndarray | None = None, least_peak: float = 0.3) -> dict:
    cur = np.nan_to_num(b_reg, nan=float(np.nanmedian(b_reg)))
    s = block_shifts(a, cur, block, step, reach, mask=mask)
    ok = s["peak"] >= least_peak
    d = np.hypot(s["dr"], s["dc"])
    out = {"blocks": int(len(d)), "blocks_with_a_peak": int(ok.sum()), "median_peak": float(np.median(s["peak"])) if len(d) else float("nan")}
    if ok.sum():
        out.update({"rms_px": float(np.sqrt(np.mean(d[ok] ** 2))), "median_px": float(np.median(d[ok])), "p90_px": float(np.percentile(d[ok], 90)), "share_over_1px": float(np.mean(d[ok] > 1.0)), "share_over_1.6px": float(np.mean(d[ok] > 1.6))})
    out["_shifts"] = s
    return out


def local_refine(a: np.ndarray, b: np.ndarray, dr: np.ndarray, dc: np.ndarray, block: int = 48, step: int = 16, reach: int = 4, sigma_blocks: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """A smooth field added to (dr, dc): the block shifts that are left, on their grid, smoothed and
    interpolated to every pixel (blocks without a peak take the smoothed value of their neighbours)."""
    cur = np.nan_to_num(warp(b, dr, dc), nan=float(np.nanmedian(b)))
    s = block_shifts(a, cur, block, step, reach)
    rows, cols = np.unique(s["row"]), np.unique(s["col"])
    gr = np.zeros((len(rows), len(cols)))
    gc = np.zeros_like(gr)
    gw = np.zeros_like(gr)
    ri, ci = np.searchsorted(rows, s["row"]), np.searchsorted(cols, s["col"])
    wgt = np.clip(s["peak"], 0.0, 1.0) ** 2 * (s["peak"] >= 0.3)
    gr[ri, ci], gc[ri, ci], gw[ri, ci] = s["dr"] * wgt, s["dc"] * wgt, wgt
    den = np.maximum(ndi.gaussian_filter(gw, sigma_blocks, mode="nearest"), 1e-6)
    fr, fc = ndi.gaussian_filter(gr, sigma_blocks, mode="nearest") / den, ndi.gaussian_filter(gc, sigma_blocks, mode="nearest") / den
    rr, cc = np.indices(a.shape, dtype=float)
    pr = np.clip((rr - rows[0]) / (rows[1] - rows[0]), 0, len(rows) - 1)
    pc = np.clip((cc - cols[0]) / (cols[1] - cols[0]), 0, len(cols) - 1)
    return dr + ndi.map_coordinates(fr, [pr, pc], order=1, mode="nearest"), dc + ndi.map_coordinates(fc, [pr, pc], order=1, mode="nearest")
