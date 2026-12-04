"""The rules of rules_answer.md (sections 3 and 4), written again from the text. Nothing of the colleagues' code is imported.

Where the text does not say how a thing is computed I say here what I took:
  ridge grey   the highest value of the mean profile across a piece within 0.75 px of its centre line (raw picture,
               every quarter pixel, across = the Hessian's direction of strongest curvature at each pixel)
  gap          the mean of the lowest value on each side between 1 px and 60 um from the ridge
  width        between the two crossings of the half height (ridge and that side's gap)
  wide vessels a mask of the smoothed picture (sigma 0.7) above half way from the median to the 99.5th percentile, opened with
               a disc of 35 um diameter, components with 250 um of skeleton or more (one pass; the judge iterates)
  the zone     NOT written again: the text names the judge's rule only; the deep rule is not checked by this module
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

UM = 3000.0 / 304.0
EIGHT = np.ones((3, 3), bool)
OFFSETS = np.arange(-9.0, 9.0 + 1e-9, 0.25)
RULES = dict(T_ALL=64.0, Z_HI=1.5, Z_LO=1.375, REACH_THICK=2.25, LEVEL_THICK=0.2, S_THIN=1.25, L_THIN=8, Z_STAR=1.61, STROKE_MARGIN=0.51, PAD=8)


def hessian(img: np.ndarray, sigma: float = 1.0):
    hrr = ndi.gaussian_filter(img, sigma, order=(2, 0))
    hcc = ndi.gaussian_filter(img, sigma, order=(0, 2))
    hrc = ndi.gaussian_filter(img, sigma, order=(1, 1))
    half = 0.5 * (hrr + hcc)
    root = np.sqrt((0.5 * (hrr - hcc)) ** 2 + hrc**2)
    low = half - root
    vr, vc = low - hcc, hrc  # eigenvector of the low eigenvalue: the direction across a ridge
    alt = np.abs(vr) + np.abs(vc) < 1e-12
    vr, vc = np.where(alt, 1.0, vr), np.where(alt, 0.0, vc)
    norm = np.hypot(vr, vc)
    return low, vr / norm, vc / norm


def neighbours(sk: np.ndarray) -> np.ndarray:
    return ndi.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - sk.astype(np.uint8)


def joins(sk: np.ndarray) -> dict:
    """Per direction: is the pixel joined to its neighbour there? Along rows and columns always; diagonally only where
    no pixel joins the two round the corner (so a staircase is a path, not a row of branchings)."""
    h, w = sk.shape
    s = np.pad(sk, 1)

    def sh(dr: int, dc: int) -> np.ndarray:
        return s[1 + dr:1 + dr + h, 1 + dc:1 + dc + w]

    out = {}
    for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        out[(dr, dc)] = sk & sh(dr, dc)
    for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        out[(dr, dc)] = sk & sh(dr, dc) & ~(sh(dr, 0) | sh(0, dc))
    return out


def degree(sk: np.ndarray) -> np.ndarray:
    return sum(j.astype(np.uint8) for j in joins(sk).values())


def trace(sk: np.ndarray) -> tuple[list[np.ndarray], np.ndarray]:
    """Ordered paths between branchings (pixels joined to three or more others) and the branching pixels."""
    import collections

    jn = joins(sk)
    deg = sum(j.astype(np.uint8) for j in jn.values())
    junction = sk & (deg >= 3)
    rows, cols = np.nonzero(sk & ~junction)
    idx = np.full(sk.shape, -1, np.int64)
    idx[rows, cols] = np.arange(len(rows))
    nbrs = [[] for _ in range(len(rows))]
    for (dr, dc), j in jn.items():
        m = np.nonzero(j[rows, cols])[0]
        t = idx[rows[m] + dr, cols[m] + dc]
        for a_, b_ in zip(m.tolist(), t.tolist()):
            if b_ >= 0:
                nbrs[a_].append(b_)
    visited = np.zeros(len(rows), bool)
    paths = []
    for start in range(len(rows)):
        if visited[start]:
            continue
        visited[start] = True
        path = collections.deque([start])
        for forward in (True, False):
            here = start
            while True:
                nxt = [q for q in nbrs[here] if not visited[q]]
                if not nxt:
                    break
                here = nxt[0]
                visited[here] = True
                if forward:
                    path.append(here)
                else:
                    path.appendleft(here)
        order = np.array(path)
        paths.append(np.stack([rows[order], cols[order]], axis=1))
    return paths, junction


def prune(sk: np.ndarray, least: int = 4, rounds: int = 2) -> np.ndarray:
    """Free-ended paths shorter than `least` px are taken away, `rounds` times."""
    sk = sk.copy()
    for _ in range(rounds):
        paths, _ = trace(sk)
        nb = neighbours(sk)
        removed = False
        for p in paths:
            if len(p) >= least:
                continue
            a, b = tuple(p[0]), tuple(p[-1])
            if nb[a] <= 1 or nb[b] <= 1:
                sk[p[:, 0], p[:, 1]] = False
                removed = True
        if not removed:
            break
    return sk


def wide_mask(img: np.ndarray, valid: np.ndarray) -> np.ndarray:
    smooth = ndi.gaussian_filter(img, 0.7)
    v, middle = float(np.percentile(smooth[valid], 99.5)), float(np.median(img[valid]))
    m = (smooth > middle + 0.5 * (v - middle)) & valid
    radius = 0.5 * 35.0 / UM
    yy, xx = np.mgrid[-2:3, -2:3]
    disc = yy**2 + xx**2 <= radius**2 + 1e-9
    opened = ndi.binary_opening(m, structure=disc)
    if not opened.any() or opened.sum() > 0.3 * valid.sum():
        return np.zeros(img.shape, bool)
    sk = skeletonize(opened)
    lab, count = ndi.label(opened, structure=EIGHT)
    length = ndi.sum(sk, lab, index=np.arange(1, count + 1)) * UM
    return np.r_[False, length >= 250.0][lab]


def crossing(profile: np.ndarray, t: np.ndarray, start: int, step: int, level: float) -> float:
    i = start
    while 0 <= i + step < len(profile) and profile[i + step] > level:
        i += step
    j = i + step
    if not 0 <= j < len(profile):
        return float(t[i])
    a, b = profile[i], profile[j]
    return float(t[i] + (t[j] - t[i]) * (a - level) / (a - b)) if a != b else float(t[i])


class Front:
    pass


def front(img: np.ndarray, valid: np.ndarray | None = None, with_wide: bool = True) -> Front:
    img = np.asarray(img, float)
    valid = np.ones(img.shape, bool) if valid is None else valid
    f = Front()
    f.shape, f.mean, f.sd = img.shape, float(img[valid].mean()), float(img[valid].std())
    low, vr, vc = hessian(img, 1.0)
    ridge = (low < -0.1 * f.sd) & valid
    if with_wide:
        ridge |= wide_mask(img, valid)
    sk = prune(skeletonize(ridge))
    paths, junction = trace(sk)
    smooth = ndi.gaussian_filter(img, 1.0)
    piece_of = np.full(img.shape, -1, np.int32)
    peak, gap, fwhm, sm, pix_of = [], [], [], [], []
    reach = 60.0 / UM
    for path in paths:
        n = len(path)
        if n < 2:
            continue
        count = max(1, int(round(n / 8)))
        edges = np.linspace(0, n, count + 1).astype(int)
        rows = path[:, 0][:, None] + vr[path[:, 0], path[:, 1]][:, None] * OFFSETS[None, :]
        cols = path[:, 1][:, None] + vc[path[:, 0], path[:, 1]][:, None] * OFFSETS[None, :]
        prof = ndi.map_coordinates(img, [rows.ravel(), cols.ravel()], order=1, mode="nearest").reshape(n, -1)
        for i in range(count):
            pix = path[edges[i]:edges[i + 1]]
            k = len(peak)
            piece_of[pix[:, 0], pix[:, 1]] = k
            pix_of.append(pix)
            sm.append(float(smooth[pix[:, 0], pix[:, 1]].mean()))
            p = prof[edges[i]:edges[i + 1]].mean(axis=0)
            near = np.nonzero(np.abs(OFFSETS) <= 0.75)[0]
            pi = int(near[np.argmax(p[near])])
            left = np.nonzero((OFFSETS < OFFSETS[pi] - 0.99) & (OFFSETS >= OFFSETS[pi] - reach))[0]
            right = np.nonzero((OFFSETS > OFFSETS[pi] + 0.99) & (OFFSETS <= OFFSETS[pi] + reach))[0]
            li, ri = int(left[np.argmin(p[left])]), int(right[np.argmin(p[right])])
            if p[pi] <= max(p[li], p[ri]):
                peak.append(np.nan), gap.append(np.nan), fwhm.append(np.nan)
                continue
            hl = crossing(p, OFFSETS, pi, -1, 0.5 * (p[pi] + p[li]))
            hr = crossing(p, OFFSETS, pi, 1, 0.5 * (p[pi] + p[ri]))
            peak.append(float(p[pi])), gap.append(0.5 * float(p[li] + p[ri])), fwhm.append(hr - hl)
    f.junction = sk & (piece_of < 0) & (neighbours(sk) >= 1)  # branchings and single pixels between them
    f.piece_of, f.pixels = piece_of, pix_of
    f.skeleton = (piece_of >= 0) | f.junction
    f.peak, f.gap, f.fwhm, f.smooth = (np.array(a, float) for a in (peak, gap, fwhm, sm))
    grey = np.where(np.isfinite(f.peak), f.peak, f.smooth)
    f.z = (grey - f.mean) / f.sd
    step = (f.peak - f.gap) / f.sd
    f.step = np.where(np.isfinite(step), step, 0.0)
    f.n = len(peak)
    return f


def marked(f: Front, pick: np.ndarray) -> np.ndarray:
    m = np.zeros(f.shape, bool)
    inside = f.piece_of >= 0
    m[inside] = pick[f.piece_of[inside]]
    return m | (f.junction & ndi.binary_dilation(m, structure=EIGHT))


def joined(f: Front, strong: np.ndarray, weak: np.ndarray) -> np.ndarray:
    weak = weak | strong
    m = marked(f, weak)
    lab, _ = ndi.label(m, structure=EIGHT)
    seeds = marked(f, strong) & (f.piece_of >= 0)
    has = np.zeros(lab.max() + 1, bool)
    has[np.unique(lab[seeds])] = True
    has[0] = False
    out = np.zeros(f.n, bool)
    inside = (f.piece_of >= 0) & has[lab]
    out[np.unique(f.piece_of[inside])] = True
    return out & weak


def long_enough(f: Front, pick: np.ndarray, least: float) -> np.ndarray:
    if not pick.any():
        return pick
    m = marked(f, pick)
    lab, _ = ndi.label(m, structure=EIGHT)
    size = np.bincount(lab.ravel())
    keep = (size >= least)[lab] & m
    out = np.zeros(f.n, bool)
    out[np.unique(f.piece_of[(f.piece_of >= 0) & keep])] = True
    return out & pick


def near(truth: np.ndarray, reach: float) -> np.ndarray:
    return ndi.distance_transform_edt(~truth) <= reach


def rule_all(img: np.ndarray, truth: np.ndarray | None = None, t: float = RULES["T_ALL"]) -> np.ndarray:
    m = np.asarray(img, float) >= t
    return m & near(truth, 2.0) if truth is not None else m


def rule_svc(img: np.ndarray, f: Front, truth: np.ndarray | None = None, valid: np.ndarray | None = None, p: dict = RULES):
    """(thick as pixels, thin as lines one pixel wide)."""
    img = np.asarray(img, float)
    thick = joined(f, f.z >= p["Z_HI"], f.z >= p["Z_LO"])
    cap = long_enough(f, (f.step >= p["S_THIN"]) & ~thick, p["L_THIN"])
    centre = marked(f, thick)
    lines = marked(f, thick | cap)
    if truth is not None:
        keep = ndi.binary_dilation(truth, structure=EIGHT)
        centre &= keep
        lines &= keep
    lines = skeletonize(lines) if lines.any() else lines
    if truth is not None and lines.any():  # what the truth left of a capillary line is dropped when shorter than L_THIN
        lab, count = ndi.label(lines, structure=EIGHT)
        size = np.bincount(lab.ravel(), minlength=count + 1) >= p["L_THIN"]
        size[np.unique(lab[centre & lines])] = True
        size[0] = False
        lines = lines & size[lab]
    mask = centre | ((((img - f.mean) / f.sd) >= p["LEVEL_THICK"]) & (ndi.distance_transform_edt(~centre) <= p["REACH_THICK"])) if centre.any() else centre.copy()
    if valid is not None:
        mask, lines = mask & valid, lines & valid
    return mask, lines


def rule_large(img: np.ndarray, truth: np.ndarray | None = None, p: dict = RULES, pad: int | None = None) -> np.ndarray:
    """large2 in its picture form as the text has it: pieces with z >= Z_STAR, drawn (width at half height - margin) px wide;
    the picture mirrored `pad` px outwards first; mean and SD are those of the picture itself."""
    img = np.asarray(img, float)
    pad = p["PAD"] if pad is None else pad
    big = np.pad(img, pad, mode="reflect") if pad else img
    f = front(big, with_wide=True)
    z = (np.where(np.isfinite(f.peak), f.peak, f.smooth) - img.mean()) / img.std()
    pick = z >= p["Z_STAR"]
    if truth is not None:
        keep = np.pad(ndi.binary_dilation(truth, structure=EIGHT), pad, mode="reflect") if pad else ndi.binary_dilation(truth, structure=EIGHT)
        for k in np.nonzero(pick)[0]:
            pix = f.pixels[k]
            if keep[pix[:, 0], pix[:, 1]].mean() < 0.5:
                pick[k] = False
    width = np.where(np.isfinite(f.fwhm), f.fwhm, 2.0) - p["STROKE_MARGIN"]
    centre = np.zeros(big.shape, bool)
    half = np.zeros(big.shape)
    for k in np.nonzero(pick)[0]:
        pix = f.pixels[k]
        centre[pix[:, 0], pix[:, 1]] = True
        half[pix[:, 0], pix[:, 1]] = max(0.5 * width[k], 0.5)
    if not centre.any():
        return np.zeros(img.shape, bool)
    dist, (ir, ic) = ndi.distance_transform_edt(~centre, return_indices=True)
    mask = dist <= half[ir, ic]
    return mask[pad:-pad, pad:-pad] if pad else mask


def planted(lines: list[dict], shape=(160, 160), ground=40.0, noise_sd=0.0, seed=0):
    """A picture of straight lines with a Gaussian profile: each dict has row (or col), fwhm (px), height (grey above the ground).
    Returns (picture clipped to 0..255, list of bool pictures: the pixels within fwhm/2 of each line's axis)."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    img = np.full(shape, float(ground))
    truths = []
    for ln in lines:
        d = np.abs(yy - ln["row"]) if "row" in ln else np.abs(xx - ln["col"])
        along = xx if "row" in ln else yy
        inside = (along >= ln.get("start", 0)) & (along <= ln.get("stop", shape[1]))
        sigma = ln["fwhm"] / 2.3548
        img = img + ln["height"] * np.exp(-0.5 * (d / sigma) ** 2) * inside
        truths.append((d <= 0.5 * ln["fwhm"]) & inside)
    if noise_sd:
        img = img + rng.normal(0.0, noise_sd, shape)
    return np.clip(img, 0, 255), truths
