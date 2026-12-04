"""Two acquisitions of the same tissue: registration, and what one shows that the other does not.

A is the reference picture (its grid is the grid of the analysis), B the other acquisition.

register(A, B, um_a, um_b)   a map from pixels of A to pixels of B: a similarity (shift, rotation,
                             scale) found on the pictures smoothed with 20 um, plus a smooth warp
                             (quadratic in the position) fitted to the shifts of 25 blocks.
bring(B, map, shape)         B drawn on the grid of A through the map (cubic interpolation).
compare(A, B2, regions)      the measures of the pair on the grid of A (B2 = B brought to A):
  correlation   of the grey of the two pictures over the ring, as they are and smoothed with 1 and 2
                pixels;
  matching      a pixel of the line set S_A(c) is matched if a pixel of S_B(c') lies within
                MATCH_UM of it across the line and 0.75 pixel along it, on a line of the same
                direction within 30 degrees (c' <= c: "what A shows at c is in B at least at
                c'"); the share of
                the length of S_A that is not matched, the same from B to A, and the same against B
                moved by 150 um in both directions (what chance gives in a bed this dense);
  kind          the unmatched pixels of S_A lie in pieces; the share of the unmatched length in
                pieces under 30 um (dots), 30 to 80 um, and over 80 um (whole stretches); and for
                every stretch of S_A between two forks or ends that is at least 60 um long, the
                share of it that is matched: stretches under 0.34 are missing as wholes, over 0.8
                present as wholes (the same for B moved by 150 um says what chance makes of it);
  place         the unmatched share by distance to the nearest wide vessel, by distance to the zone
                and by the brightness of the line in A;
  beading       the correlation, along the strands of A that both pictures show, of the brightness
                of A with that of B at the same places, each less its own running mean over 70 um.
twin(A, factor)              A sampled as a coarser scan samples (every `factor`-th A-scan and
                             B-scan position, or a resampling to a pitch `factor` times larger) and
                             enlarged again: what sampling alone does to the same acquisition.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from skimage.feature import match_template

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm

MATCH_UM = 15.0  # reach across the line
MATCH_ANGLE_DEG = 30.0  # largest difference of direction between matched lines
ALONG_PX = 0.75  # reach along the line, pixels
SMOOTH_UM = 20.0
CONTROL_SHIFT_UM = 150.0


# ----------------------------------------------------------------------------- registration


def _ncc(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else 0.0


def similarity(params: np.ndarray, rows: np.ndarray, cols: np.ndarray, shape_a: tuple, shape_b: tuple, pitch: float) -> tuple[np.ndarray, np.ndarray]:
    """Pixels of A (rows, cols) -> pixels of B. params: shift (rows, cols of B), angle (rad), log scale."""
    tr, tc, theta, log_s = params
    s = pitch * np.exp(log_s)
    dr, dc = rows - (shape_a[0] - 1) / 2.0, cols - (shape_a[1] - 1) / 2.0
    rb = (shape_b[0] - 1) / 2.0 + s * (np.cos(theta) * dr - np.sin(theta) * dc) + tr
    cb = (shape_b[1] - 1) / 2.0 + s * (np.sin(theta) * dr + np.cos(theta) * dc) + tc
    return rb, cb


def _poly(rows: np.ndarray, cols: np.ndarray, shape: tuple) -> np.ndarray:
    u, v = rows / (shape[0] - 1) - 0.5, cols / (shape[1] - 1) - 0.5
    return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], axis=-1)


class Map:
    """Pixels of A -> pixels of B: similarity plus a quadratic warp (in pixels of B)."""

    def __init__(self, params, shape_a, shape_b, pitch, warp_r=None, warp_c=None):
        self.params, self.shape_a, self.shape_b, self.pitch = np.asarray(params, dtype=float), shape_a, shape_b, pitch
        self.warp_r = np.zeros(6) if warp_r is None else warp_r
        self.warp_c = np.zeros(6) if warp_c is None else warp_c

    def __call__(self, rows, cols):
        rows, cols = np.asarray(rows, dtype=float), np.asarray(cols, dtype=float)
        rb, cb = similarity(self.params, rows, cols, self.shape_a, self.shape_b, self.pitch)
        basis = _poly(rows, cols, self.shape_a)
        return rb + basis @ self.warp_r, cb + basis @ self.warp_c


def register(a: np.ndarray, b: np.ndarray, um_a: float, um_b: float) -> tuple[Map, dict]:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    pitch = um_a / um_b
    a_s = ndi.gaussian_filter(a, SMOOTH_UM / um_a)
    b_s = ndi.gaussian_filter(b, SMOOTH_UM / um_b)
    # 1. shift: the middle of A (at the pitch of B) looked for in B
    keep = 0.6 if a.shape[0] * pitch > 0.75 * b.shape[0] else 1.0
    h, w = a.shape
    r0, r1, c0, c1 = int(h * (1 - keep) / 2), int(h * (1 + keep) / 2), int(w * (1 - keep) / 2), int(w * (1 + keep) / 2)
    template = ndi.zoom(a_s[r0:r1, c0:c1], pitch, order=1)
    score = match_template(b_s, template)
    pr, pc_ = np.unravel_index(int(np.argmax(score)), score.shape)
    centre_r, centre_c = pr + (template.shape[0] - 1) / 2.0, pc_ + (template.shape[1] - 1) / 2.0
    start = np.array([centre_r - (b.shape[0] - 1) / 2.0, centre_c - (b.shape[1] - 1) / 2.0, 0.0, 0.0])
    # 2. similarity by the correlation of the smoothed pictures on a thinned grid of A
    step = max(1, int(round(20.0 / um_a)))
    rows, cols = np.meshgrid(np.arange(6, h - 6, step, dtype=float), np.arange(6, w - 6, step, dtype=float), indexing="ij")
    fixed = a_s[rows.astype(int), cols.astype(int)]

    def cost(p: np.ndarray) -> float:
        rb, cb = similarity(p, rows, cols, a.shape, b.shape, pitch)
        inside = (rb >= 0) & (rb <= b.shape[0] - 1) & (cb >= 0) & (cb <= b.shape[1] - 1)
        if inside.mean() < 0.5:
            return 1.0
        moving = ndi.map_coordinates(b_s, [rb[inside], cb[inside]], order=1)
        return -_ncc(fixed[inside], moving)

    best = minimize(cost, start, method="Powell", options={"xtol": 1e-3, "ftol": 1e-6, "maxfev": 1500, "direc": np.diag([1.0, 1.0, 0.01, 0.01])})
    params = best.x
    info = {"shift_px_of_b": [float(params[0]), float(params[1])], "angle_deg": float(np.degrees(params[2])), "scale": float(np.exp(params[3])), "ncc_start": float(-cost(start)), "ncc_similarity": float(-best.fun)}
    # 3. smooth warp from the shifts of blocks
    m = Map(params, a.shape, b.shape, pitch)
    blocks = 5
    shifts, centres, weights = [], [], []
    search = np.arange(-3.0, 3.01, 0.5) * max(1.0, pitch)
    for i in range(blocks):
        for j in range(blocks):
            br0, br1 = int(h * i / blocks), int(h * (i + 1) / blocks)
            bc0, bc1 = int(w * j / blocks), int(w * (j + 1) / blocks)
            rr, cc = np.meshgrid(np.arange(br0, br1, 2, dtype=float), np.arange(bc0, bc1, 2, dtype=float), indexing="ij")
            rb, cb = m(rr, cc)
            inside = (rb >= 4) & (rb <= b.shape[0] - 5) & (cb >= 4) & (cb <= b.shape[1] - 5)
            if inside.mean() < 0.8:
                continue
            f = a_s[rr.astype(int), cc.astype(int)][inside]
            table = np.array([[_ncc(f, ndi.map_coordinates(b_s, [rb[inside] + dr, cb[inside] + dc], order=1)) for dc in search] for dr in search])
            k, l = np.unravel_index(int(np.argmax(table)), table.shape)
            if table[k, l] < 0.3 or k in (0, len(search) - 1) or l in (0, len(search) - 1):
                continue
            dr = search[k] + cm.ms.extremum_offset(-table[:, l], k) * (search[1] - search[0])
            dc = search[l] + cm.ms.extremum_offset(-table[k, :], l) * (search[1] - search[0])
            shifts.append((dr, dc))
            centres.append(((br0 + br1 - 1) / 2.0, (bc0 + bc1 - 1) / 2.0))
            weights.append(table[k, l])
    info["blocks_used"] = len(shifts)
    if len(shifts) >= 12:
        shifts, centres, wts = np.array(shifts), np.array(centres), np.sqrt(np.array(weights))
        basis = _poly(centres[:, 0], centres[:, 1], a.shape) * wts[:, None]
        m.warp_r = np.linalg.lstsq(basis, shifts[:, 0] * wts, rcond=None)[0]
        m.warp_c = np.linalg.lstsq(basis, shifts[:, 1] * wts, rcond=None)[0]
        fitted = _poly(centres[:, 0], centres[:, 1], a.shape) @ np.stack([m.warp_r, m.warp_c], axis=1)
        info["block_shift_rms_px_of_b"] = float(np.sqrt((shifts**2).sum(axis=1).mean()))
        info["block_shift_left_rms_px_of_b"] = float(np.sqrt(((shifts - fitted) ** 2).sum(axis=1).mean()))
    rr, cc = np.meshgrid(np.arange(6, h - 6, step, dtype=float), np.arange(6, w - 6, step, dtype=float), indexing="ij")
    rb, cb = m(rr, cc)
    inside = (rb >= 0) & (rb <= b.shape[0] - 1) & (cb >= 0) & (cb <= b.shape[1] - 1)
    info["ncc_final"] = _ncc(a_s[rr.astype(int), cc.astype(int)][inside], ndi.map_coordinates(b_s, [rb[inside], cb[inside]], order=1))
    info["overlap_share_of_a"] = float(inside.mean())
    return m, info


def bring(b: np.ndarray, m: Map, shape_a: tuple, order: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """B on the grid of A, and the mask of the pixels of A that lie inside B."""
    rr, cc = np.indices(shape_a, dtype=float)
    rb, cb = m(rr, cc)
    inside = (rb >= 0) & (rb <= b.shape[0] - 1) & (cb >= 0) & (cb <= b.shape[1] - 1)
    out = ndi.map_coordinates(np.asarray(b, dtype=float), [rb, cb], order=order, mode="nearest")
    return np.clip(out, 0.0, 255.0), inside


def twin(a: np.ndarray, factor: float, how: str = "point") -> np.ndarray:
    """A as a scan of `factor` times the pitch would sample it, enlarged again to the grid of A (cubic).
    "point": every factor-th pixel (whole factors) or cubic resampling (other factors): the beam is
    the same and only the positions are fewer; "mean": the mean of factor x factor pixels."""
    a = np.asarray(a, dtype=float)
    if abs(factor - round(factor)) < 1e-9:
        f = int(round(factor))
        if how == "point":
            small = a[::f, ::f]
            offset = 0.0
        else:
            h, w = (a.shape[0] // f) * f, (a.shape[1] // f) * f
            small = a[:h, :w].reshape(h // f, f, w // f, f).mean(axis=(1, 3))
            offset = (f - 1) / 2.0
        rr, cc = np.indices(a.shape, dtype=float)
        return np.clip(ndi.map_coordinates(small, [(rr - offset) / f, (cc - offset) / f], order=3, mode="nearest"), 0.0, 255.0)
    small = ndi.zoom(a, 1.0 / factor, order=3, mode="nearest", grid_mode=True)
    back = ndi.zoom(small, (a.shape[0] / small.shape[0], a.shape[1] / small.shape[1]), order=3, mode="nearest", grid_mode=True)
    return np.clip(back, 0.0, 255.0)


# ----------------------------------------------------------------------------- comparison on one grid


def _lines(c: dict, w: float, region: np.ndarray, cut: float) -> np.ndarray:
    return cm.prune_twigs(c["crest"] & (c["brightness"] >= cut * w) & region)


def _unmatched(a_set: np.ndarray, b_set: np.ndarray, angle_a: np.ndarray, angle_b: np.ndarray, across_px: float, along_px: float = ALONG_PX, shift: tuple[int, int] = (0, 0)) -> np.ndarray:
    """Pixels of a_set without a pixel of b_set (moved by `shift`) nearby: within `across_px` across
    the line through the pixel of A, within `along_px` along it, and on a line whose direction
    differs by no more than MATCH_ANGLE_DEG. The narrow reach along the line keeps a gap of two
    pixels in B from being bridged by the pixels at its two ends; the direction keeps a line that
    merely crosses from counting."""
    b = np.roll(b_set, shift, axis=(0, 1)) if shift != (0, 0) else b_set
    tb = np.roll(angle_b, shift, axis=(0, 1)) if shift != (0, 0) else angle_b
    out = a_set.copy()
    if not b.any() or not a_set.any():
        return out
    ar, ac = np.nonzero(a_set)
    br, bc = np.nonzero(b)
    pairs = cKDTree(np.stack([ar, ac], axis=1)).sparse_distance_matrix(cKDTree(np.stack([br, bc], axis=1)), float(np.hypot(across_px, along_px)) + 1e-6, output_type="coo_matrix")
    i, j = pairs.row, pairs.col
    t = angle_a[ar[i], ac[i]]
    dr, dc = br[j] - ar[i], bc[j] - ac[i]
    along = dr * np.sin(t) + dc * np.cos(t)
    across = -dr * np.cos(t) + dc * np.sin(t)
    turn = np.abs(((tb[br[j], bc[j]] - t + np.pi / 2) % np.pi) - np.pi / 2)
    hit = (np.abs(along) <= along_px) & (np.abs(across) <= across_px) & (turn <= np.radians(MATCH_ANGLE_DEG))
    matched = np.zeros(len(ar), dtype=bool)
    matched[i[hit]] = True
    out[ar[matched], ac[matched]] = False
    return out


def _length_px(mask: np.ndarray) -> float:
    rows, cols, table = cm.neighbour_table(mask)
    if len(rows) == 0:
        return 0.0
    count = ndi.label(mask, structure=cm.EIGHT)[1]
    return cm.set_length_px(table) + count


def compare(a: np.ndarray, b2: np.ndarray, um: float, ring: np.ndarray, reg: dict | None = None, cuts: tuple = ((0.4, 0.25), (0.3, 0.3), (0.4, 0.4), (0.5, 0.3)), full: bool = True) -> dict:
    """See the top. `ring` is the region of the comparison (already limited to where B covers A)."""
    a, b2 = np.asarray(a, dtype=float), np.asarray(b2, dtype=float)
    out: dict = {"ring_mm2": float(ring.sum() * um * um * 1e-6)}
    if ring.sum() < 500:
        return out
    for sigma in (0.0, 1.0, 2.0):
        fa = ndi.gaussian_filter(a, sigma) if sigma else a
        fb = ndi.gaussian_filter(b2, sigma) if sigma else b2
        out[f"correlation_smooth{sigma:g}"] = _ncc(fa[ring], fb[ring])
    tol = MATCH_UM / um
    shift = int(round(CONTROL_SHIFT_UM / um))
    shifts = ((shift, shift), (-shift, shift), (shift, -shift))
    inner = ndi.binary_erosion(ring, structure=cm.EIGHT, iterations=2, border_value=0)
    wa, wb = cm.white(a), cm.white(b2)
    ca, cb = cm.crests(a, um, ring, wa), cm.crests(b2, um, ring, wb)
    out["white_a"], out["white_b"] = wa, wb
    sets: dict = {}

    def lines(who: str, cut: float) -> np.ndarray:
        if (who, cut) not in sets:
            sets[(who, cut)] = _lines(ca, wa, ring, cut) if who == "a" else _lines(cb, wb, ring, cut)
        return sets[(who, cut)]

    area_mm2 = inner.sum() * um * um * 1e-6
    for cut_a, cut_b in cuts:
        tag = f"{cut_a:g}_in_{cut_b:g}"
        sa, sb = lines("a", cut_a) & inner, lines("b", cut_b)
        total = _length_px(sa)
        if total <= 0:
            continue
        miss = _unmatched(sa, sb, ca["angle"], cb["angle"], tol)
        chance = np.mean([_length_px(_unmatched(sa, sb, ca["angle"], cb["angle"], tol, shift=s)) for s in shifts]) / total
        out[f"a_length_mm_per_mm2@{cut_a:g}"] = float(total * um * 1e-3 / area_mm2)
        out[f"a_not_in_b@{tag}"] = float(_length_px(miss) / total)
        out[f"a_not_in_b_chance@{tag}"] = float(chance)
        # the other way round: what B shows at cut_a that A does not show at cut_b
        sb_hi, sa_lo = lines("b", cut_a) & inner, lines("a", cut_b)
        total_b = _length_px(sb_hi)
        if total_b > 0:
            out[f"b_length_mm_per_mm2@{cut_a:g}"] = float(total_b * um * 1e-3 / area_mm2)
            out[f"b_not_in_a@{tag}"] = float(_length_px(_unmatched(sb_hi, sa_lo, cb["angle"], ca["angle"], tol)) / total_b)
            out[f"b_not_in_a_chance@{tag}"] = float(np.mean([_length_px(_unmatched(sb_hi, sa_lo, cb["angle"], ca["angle"], tol, shift=s)) for s in shifts]) / total_b)
        if not full:
            continue
        # kind: pieces of the unmatched length, and stretches matched as wholes or not
        for name, missing in (("", miss), ("_chance", _unmatched(sa, sb, ca["angle"], cb["angle"], tol, shift=(shift, shift)))):
            labels, count = ndi.label(missing, structure=cm.EIGHT)
            if count:
                size_um = np.bincount(labels.ravel(), minlength=count + 1)[1:] * um
                whole = size_um.sum()
                out[f"unmatched_share_in_pieces_under_30um{name}@{tag}"] = float(size_um[size_um < 30.0].sum() / whole)
                out[f"unmatched_share_in_pieces_over_80um{name}@{tag}"] = float(size_um[size_um > 80.0].sum() / whole)
            rows, cols, table = cm.neighbour_table(sa)
            degree = (table >= 0).sum(axis=1)
            label = cm.stretches_of(table, degree)
            n_stretch = int(label.max()) if len(label) else 0
            if n_stretch:
                size = np.bincount(label, minlength=n_stretch + 1)[1:].astype(float)
                gone = np.bincount(label[missing[rows, cols]], minlength=n_stretch + 1)[1:].astype(float)
                long_enough = size * um >= 60.0
                if long_enough.any():
                    matched_share = 1.0 - gone[long_enough] / size[long_enough]
                    wts = size[long_enough]
                    out[f"stretches_missing_whole{name}@{tag}"] = float(wts[matched_share < 0.34].sum() / wts.sum())
                    out[f"stretches_present_whole{name}@{tag}"] = float(wts[matched_share > 0.8].sum() / wts.sum())
                    out[f"stretches_between{name}@{tag}"] = float(wts[(matched_share >= 0.34) & (matched_share <= 0.8)].sum() / wts.sum())
                    gone_long = gone[long_enough]
                    if gone_long.sum() > 0:  # of the unmatched length that lies in stretches of 60 um and more: where it lies
                        out[f"unmatched_in_missing_stretches{name}@{tag}"] = float(gone_long[matched_share < 0.34].sum() / gone_long.sum())
                        out[f"unmatched_in_partly_matched_stretches{name}@{tag}"] = float(gone_long[(matched_share >= 0.34) & (matched_share <= 0.8)].sum() / gone_long.sum())
                        out[f"unmatched_in_present_stretches{name}@{tag}"] = float(gone_long[matched_share > 0.8].sum() / gone_long.sum())
                    out[f"unmatched_share_in_long_stretches{name}@{tag}"] = float(gone_long.sum() / max(gone.sum(), 1.0))
        # place
        if reg is not None:
            on = sa
            for label, field, edges in (("to_wide", reg["to_wide_um"], (30.0, 60.0, 120.0, 1e9)), ("to_zone", reg["to_zone_um"], (20.0, 150.0, 400.0, 1e9))):
                for lo, hi in zip(edges[:-1], edges[1:]):
                    pick = on & (field >= lo) & (field < hi)
                    if pick.sum() >= 30:
                        out[f"a_not_in_b_{label}_{lo:g}_{hi:g}@{tag}"] = float((miss & pick).sum() / pick.sum())
            bright = ca["brightness"] / wa
            for lo, hi in ((cut_a, 0.5), (0.5, 0.65), (0.65, 9.0)):
                pick = on & (bright >= lo) & (bright < hi)
                if pick.sum() >= 30 and hi > lo:
                    out[f"a_not_in_b_brightness_{lo:g}_{hi:g}@{tag}"] = float((miss & pick).sum() / pick.sum())
    if full:
        out.update(beading(a, b2, um, ring, ca))
    return out


def beading(a: np.ndarray, b2: np.ndarray, um: float, ring: np.ndarray, c: dict | None = None, least_px: int = 12, window_px: int = 7) -> dict:
    """Does the brightness along a line repeat? Strands of A at least 12 pixels long whose mean
    brightness is at least 0.35 W in A and 0.3 W in B: correlation of the two series, each less its
    running mean over 7 pixels; B is read at the brightest of three places across the line. Control:
    B read 5 pixels further along the strand."""
    wa, wb = cm.white(a), cm.white(b2)
    c = cm.crests(a, um, ring, wa) if c is None else c
    strand_list = cm.strands(c["crest"], c["brightness"])
    ba = c["brightness"]
    samples = 0
    bb = ndi.gaussian_filter(b2, 0.5)
    num = den_a = den_b = 0.0
    num_ctl = den_a_ctl = den_b_ctl = 0.0
    used = 0
    kernel = np.ones(window_px) / window_px
    for path in strand_list:
        if len(path) < least_px:
            continue
        r, q = path[:, 0], path[:, 1]
        xa = ba[r, q]
        nr, nc = c["across_r"][r, q], c["across_c"][r, q]
        xb = np.max([ndi.map_coordinates(bb, [r + k * nr, q + k * nc], order=1, mode="nearest") for k in (-0.8, 0.0, 0.8)], axis=0)
        if xa.mean() < 0.35 * wa or xb.mean() < 0.3 * wb:
            continue
        ra = (xa - np.convolve(xa, kernel, mode="same"))[window_px // 2 : -(window_px // 2)]
        rb = (xb - np.convolve(xb, kernel, mode="same"))[window_px // 2 : -(window_px // 2)]
        num += float((ra * rb).sum())
        den_a += float((ra * ra).sum())
        den_b += float((rb * rb).sum())
        samples += len(ra)
        if len(ra) > 10:
            num_ctl += float((ra[:-5] * rb[5:]).sum())
            den_a_ctl += float((ra[:-5] ** 2).sum())
            den_b_ctl += float((rb[5:] ** 2).sum())
        used += 1
    out = {"beading_strands": used}
    if used and den_a > 0 and den_b > 0:
        out["beading_correlation"] = num / np.sqrt(den_a * den_b)
        out["beading_sd_a_over_w"] = float(np.sqrt(den_a / max(1, samples)) / wa)
        out["beading_sd_b_over_w"] = float(np.sqrt(den_b / max(1, samples)) / wb)
        if den_a_ctl > 0 and den_b_ctl > 0:
            out["beading_correlation_control"] = num_ctl / np.sqrt(den_a_ctl * den_b_ctl)
    return out
