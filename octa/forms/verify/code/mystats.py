"""Statistics of an en face picture, written for the check (stage 3) and importing nothing of the two
colleagues' code, of the continuity measures or of the measuring judge: numpy, scipy and skimage only.

    measure(picture, um, whole) -> {name: number}

One code for a real picture and for a rendering.  Definitions (all mine; they measure the same kinds of
thing as the statistics the choice rests on, by other rules):

  W                 the 99th percentile of the picture (its white)
  crest             pixels where the picture, smoothed with SIGMA_PX, is a maximum across the direction of its
                    strongest negative curvature (Hessian), thinned to lines one pixel wide
  ridge_over_W      median brightness of the crest pixels at or above FLOOR_CUT * W, over W
  ridge_over_Vs     the same over V* (scans only): V* is the median brightness inside the wide mask, which is
                    what a morphological opening with a square of 3 px leaves of (picture >= WIDE_CUT * W), in
                    pieces of at least WIDE_MIN_UM2
  ridge_fwhm_um     median over crest pixels of the width at half height of the profile across the crest: on
                    each side half way between the crest and the lowest point within REACH_PX
  beading           along chains of crest pixels (between forks and ends, at least CHAIN_MIN px): root mean
                    square of the brightness less its running mean over RUN px, over the mean brightness
  wide_grain        (scans) along the centre lines of the wide mask (chains of at least WIDE_CHAIN_MIN px): root mean
                    square of the brightness less its running mean over WIDE_RUN px, over the mean brightness
  cut15_over_W      the cut (over W) at which the crest lines at or above it are TARGET_MM mm/mm2 long
  ends_per_mm       at that cut: free ends of the lines per mm of line
  closed_share      at that cut: share of the ground (picture below the cut) that lies in cells closed by
                    brighter picture (not connected to the border of the region measured)

whole = False: a region, measured whole but for a border of BORDER px.
whole = True: a scan, measured in the ring RING_UM about the centre of the picture, wide mask (dilated by 2 px)
left out.
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

SIGMA_PX = 1.0
LIGHT_PX = 0.5
FLOOR_CUT = 0.15
REACH_PX = 4.0
STEP_PX = 0.25
CHAIN_MIN = 10
RUN = 7
TARGET_MM = 15.0
BORDER = 4
RING_UM = (500.0, 1400.0)
WIDE_CUT = 0.6
WIDE_RUN = 9
WIDE_CHAIN_MIN = 20
WIDE_MIN_UM2 = 3000.0
EIGHT = np.ones((3, 3), dtype=int)


def crests(img: np.ndarray, sigma: float = SIGMA_PX) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Crest mask (not yet thinned) and the unit direction across the crest (nx along columns, ny along rows)."""
    g = ndi.gaussian_filter(img, sigma, mode="nearest")
    hxx = ndi.gaussian_filter(img, sigma, order=(0, 2), mode="nearest")
    hyy = ndi.gaussian_filter(img, sigma, order=(2, 0), mode="nearest")
    hxy = ndi.gaussian_filter(img, sigma, order=(1, 1), mode="nearest")
    root = np.sqrt((0.5 * (hxx - hyy)) ** 2 + hxy**2)
    low = 0.5 * (hxx + hyy) - root
    vx, vy = hxy.copy(), low - hxx
    flat = (np.abs(vx) + np.abs(vy)) < 1e-12
    vx[flat], vy[flat] = (low - hyy)[flat], hxy[flat]
    norm = np.hypot(vx, vy)
    norm[norm == 0] = 1.0
    nx, ny = vx / norm, vy / norm
    rows, cols = np.indices(img.shape, dtype=float)
    plus = ndi.map_coordinates(g, [rows + ny, cols + nx], order=1, mode="nearest")
    minus = ndi.map_coordinates(g, [rows - ny, cols - nx], order=1, mode="nearest")
    crest = (low < 0) & (g >= plus) & (g >= minus) & ((g > plus) | (g > minus))
    return crest, nx, ny


def line_length_px(mask: np.ndarray) -> float:
    """Length of lines one pixel wide: neighbours side by side count 1, corner to corner sqrt(2) (a corner pair
    that is also joined by two side steps is not counted)."""
    m = mask.astype(bool)
    side = (m[:, 1:] & m[:, :-1]).sum() + (m[1:, :] & m[:-1, :]).sum()
    d1 = m[1:, 1:] & m[:-1, :-1] & ~(m[1:, :-1] | m[:-1, 1:])
    d2 = m[1:, :-1] & m[:-1, 1:] & ~(m[1:, 1:] | m[:-1, :-1])
    return float(side + np.sqrt(2.0) * (d1.sum() + d2.sum()))


def chains(skeleton: np.ndarray) -> list[np.ndarray]:
    """The lines of a skeleton between forks and ends, each as an ordered (k, 2) array of (row, col)."""
    sk = skeleton.astype(bool)
    neighbours = ndi.convolve(sk.astype(int), EIGHT, mode="constant") - sk
    simple = sk & (neighbours <= 2)
    labels, count = ndi.label(simple, structure=EIGHT)
    out = []
    if count == 0:
        return out
    slices = ndi.find_objects(labels)
    for index, sl in enumerate(slices, start=1):
        part = labels[sl] == index
        pts = np.argwhere(part)
        if len(pts) < 2:
            continue
        where = {(int(r), int(c)): i for i, (r, c) in enumerate(pts)}
        nb = [[where[(r + dr, c + dc)] for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr or dc) and (r + dr, c + dc) in where] for r, c in pts]
        ends = [i for i, n in enumerate(nb) if len(n) <= 1]
        start = ends[0] if ends else 0
        order, seen = [start], {start}
        while True:
            # side neighbours before corner neighbours, so that a staircase is walked in order
            r0, c0 = pts[order[-1]]
            nxt = sorted((i for i in nb[order[-1]] if i not in seen), key=lambda i: abs(pts[i][0] - r0) + abs(pts[i][1] - c0))
            if not nxt:
                break
            order.append(nxt[0])
            seen.add(nxt[0])
        out.append(pts[order] + np.array([sl[0].start, sl[1].start]))
    return out


def widths_px(light: np.ndarray, rows: np.ndarray, cols: np.ndarray, nx: np.ndarray, ny: np.ndarray, reach: float = REACH_PX, step: float = STEP_PX) -> np.ndarray:
    """Width at half height (px) of the profile across the crest at every given crest pixel; NaN where a side
    has no fall to half height."""
    t = np.arange(0.0, reach + 1e-9, step)
    out = np.full(len(rows), np.nan)
    half = []
    for sign in (1.0, -1.0):
        rr = rows[:, None] + sign * ny[:, None] * t[None, :]
        cc = cols[:, None] + sign * nx[:, None] * t[None, :]
        prof = ndi.map_coordinates(light, [rr, cc], order=1, mode="nearest")
        peak = prof[:, 0]
        low = prof.min(axis=1)
        level = 0.5 * (peak + low)
        below = prof <= level[:, None]
        first = below.argmax(axis=1)
        ok = below.any(axis=1) & (first > 0) & (peak > low)
        i = np.clip(first, 1, len(t) - 1)
        a, b = prof[np.arange(len(rows)), i - 1], prof[np.arange(len(rows)), i]
        frac = np.where(a > b, (a - level) / np.where(a > b, a - b, 1.0), 0.0)
        half.append(np.where(ok, (i - 1 + frac) * step, np.nan))
    out = half[0] + half[1]
    return out


def measure(picture: np.ndarray, um: float, whole: bool = False, target_mm: float = TARGET_MM) -> dict:
    img = np.asarray(picture, dtype=float)
    shape = img.shape
    w = float(np.percentile(img, 99.0))
    light = ndi.gaussian_filter(img, LIGHT_PX, mode="nearest")
    out: dict = {"W": w}
    region = np.zeros(shape, dtype=bool)
    v_star = None
    if whole:
        rows, cols = np.indices(shape, dtype=float)
        dist = np.hypot(rows - 0.5 * (shape[0] - 1), cols - 0.5 * (shape[1] - 1)) * um
        region = (dist >= RING_UM[0]) & (dist <= RING_UM[1])
        wide = ndi.binary_opening(light >= WIDE_CUT * w, structure=EIGHT)
        labels, count = ndi.label(wide, structure=EIGHT)
        if count:
            sizes = np.bincount(labels.ravel())
            wide = (sizes >= WIDE_MIN_UM2 / um**2)[labels] & (labels > 0)
        inner = ndi.binary_erosion(wide, structure=EIGHT)
        if inner.sum() >= 30:
            v_star = float(np.median(light[inner]))
        region &= ~ndi.binary_dilation(wide, structure=EIGHT, iterations=2)
        out["wide_share"] = float(wide.mean())
        # grain along the centre lines of the wide mask: as the beading, with a running mean over WIDE_RUN px
        squares, total, count = 0.0, 0.0, 0
        drop = WIDE_RUN // 2
        for chain in chains(skeletonize(wide)):
            if len(chain) < WIDE_CHAIN_MIN:
                continue
            series = light[chain[:, 0], chain[:, 1]]
            resid = (series - ndi.uniform_filter1d(series, WIDE_RUN, mode="reflect"))[drop:-drop]
            squares += float((resid**2).sum())
            total += float(series[drop:-drop].sum())
            count += len(resid)
        out["wide_grain"] = float(np.sqrt(squares / count) / (total / count)) if count >= 40 else None
        out["wide_grain_px"] = count
    else:
        region[BORDER:-BORDER, BORDER:-BORDER] = True
    out["V_star"] = v_star
    area_mm2 = float(region.sum()) * (um * 1e-3) ** 2
    crest, nx, ny = crests(img)
    g = ndi.gaussian_filter(img, SIGMA_PX, mode="nearest")
    skeleton = skeletonize(crest & (light >= FLOOR_CUT * w)) & region
    rr, cc = np.nonzero(skeleton)
    if len(rr) < 20 or area_mm2 <= 0:
        return out
    bright = light[rr, cc]
    out["ridge_over_W"] = float(np.median(bright) / w)
    out["ridge_p10_over_W"] = float(np.percentile(bright, 10.0) / w)
    out["ridge_over_Vs"] = float(np.median(bright) / v_star) if v_star else None
    out["ridge_mm"] = line_length_px(skeleton) * um * 1e-3 / area_mm2
    width = widths_px(light, rr.astype(float), cc.astype(float), nx[rr, cc], ny[rr, cc]) * um
    out["ridge_fwhm_um"] = float(np.nanmedian(width)) if np.isfinite(width).any() else None
    # beading along chains
    squares, total, count = 0.0, 0.0, 0
    lag_num, lag_den = 0.0, 0.0
    drop = RUN // 2
    for chain in chains(skeleton):
        if len(chain) < CHAIN_MIN:
            continue
        series = light[chain[:, 0], chain[:, 1]]
        resid = (series - ndi.uniform_filter1d(series, RUN, mode="reflect"))[drop:-drop]
        squares += float((resid**2).sum())
        total += float(series[drop:-drop].sum())
        count += len(resid)
        lag_num += float((resid[1:] * resid[:-1]).sum())
        lag_den += float((resid[1:] ** 2).sum() + (resid[:-1] ** 2).sum()) / 2.0
    out["beading"] = float(np.sqrt(squares / count) / (total / count)) if count >= 30 else None
    out["bead_r1"] = float(lag_num / lag_den) if count >= 30 and lag_den > 0 else None
    out["chain_px"] = count
    # equal length of line: the cut that leaves target_mm mm/mm2 of crest line
    all_lines = skeletonize(crest) & region
    values = light[all_lines]
    length_of = lambda cut: line_length_px(all_lines & (light >= cut)) * um * 1e-3 / area_mm2  # noqa: E731
    if length_of(0.0) < target_mm:
        out["cut15_over_W"] = None
        return out
    lo, hi = 0.0, float(values.max())
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if length_of(mid) >= target_mm:
            lo = mid
        else:
            hi = mid
    cut = lo
    kept = all_lines & (light >= cut)
    neighbours = ndi.convolve(kept.astype(int), EIGHT, mode="constant") - kept
    ends = int((kept & (neighbours == 1)).sum()) + 2 * int((kept & (neighbours == 0)).sum())
    length_mm = line_length_px(kept) * um * 1e-3
    ground = (light < cut) & region
    labels, _ = ndi.label(ground)
    edge = region & ~ndi.binary_erosion(region, structure=EIGHT)
    open_labels = np.unique(labels[edge & ground])
    closed = ground & ~np.isin(labels, open_labels)
    out.update({"cut15_over_W": float(cut / w), "length_at_cut": length_mm / area_mm2, "ends_per_mm": ends / max(length_mm, 1e-9), "closed_share": float(closed.sum() / max(ground.sum(), 1))})
    return out


NAMES = ("ridge_over_W", "ridge_over_Vs", "ridge_fwhm_um", "beading", "bead_r1", "wide_grain", "cut15_over_W", "ends_per_mm", "closed_share")
