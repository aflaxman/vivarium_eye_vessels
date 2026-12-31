"""Measures of the drawing of a deep picture of 3 mm (300 x 300 pixels of 10 um), the same code for real and drawn ones.

    python -B shape.py OUT.json NAME=PATTERN[:KEY,KEY...] ...     PATTERN holds * in the place of the key

Lines are found at equal length: the threshold of every picture is set so that its outer field (more than 0.45 mm outside the dark
middle) holds LENGTH mm of line a mm2. So no measure of shape hangs on the display. What is measured is said beside each number in ROWS.
"""
import glob, json, sys, warnings
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects

warnings.filterwarnings("ignore")
UP, UM = 2, 5.0  # the picture is enlarged twice: 5 um a pixel
LENGTH = 13.0  # mm of line a mm2 of the outer field


def ridges(a):
    """Strength of a bright ridge of capillary width and the angle of its course (radians, rows downwards)."""
    best = None
    for s in (1.7, 2.3):
        rr, rc, cc = (nd.gaussian_filter(a, s, order=o) * s * s for o in ((2, 0), (1, 1), (0, 2)))
        mean, half = (rr + cc) / 2, np.hypot((rr - cc) / 2, rc)
        k = half - mean  # minus the most negative curvature
        k = np.where(half + mean > k, 0.0, k)
        t = 0.5 * np.arctan2(2 * rc, cc - rr)  # direction of the greater second derivative
        # the course runs across the direction of the strongest (negative) curvature
        if best is None: best = [k, t]
        else:
            m = k > best[0]; best = [np.where(m, k, best[0]), np.where(m, t, best[1])]
    k, t = best
    return np.maximum(k, 0.0), t


def thin(k, t):
    """The crest of the ridges: greater than both neighbours across the course."""
    h, w = k.shape; r, c = np.mgrid[:h, :w].astype(float)
    dr, dc = np.cos(t), -np.sin(t)  # across: the course is (sin t, cos t) in (row, column)
    up = nd.map_coordinates(k, [r + dr, c + dc], order=1, mode="nearest"); lo = nd.map_coordinates(k, [r - dr, c - dc], order=1, mode="nearest")
    return (k > 0) & (k >= up) & (k > lo)


def middle_of(k):
    """The dark middle: the connected region about the centre where the ridges, smoothed over 45 um, are weak."""
    s = nd.gaussian_filter(np.minimum(k, np.percentile(k, 97)), 45 / UM); h, w = k.shape; r, c = np.mgrid[:h, :w]; far = np.hypot(r - h / 2, c - w / 2) * UM / 1000 > 0.95
    level = np.median(s[far]); m = s < 0.5 * level; m = nd.binary_opening(m, iterations=int(60 / UM)); lab, n = nd.label(m)
    if n == 0: return np.zeros_like(m)
    near = np.hypot(r - h / 2, c - w / 2) * UM / 1000 < 0.5; count = np.bincount(lab[near], minlength=n + 1); count[0] = 0
    return nd.binary_fill_holes(lab == int(np.argmax(count))) if count.max() else np.zeros_like(m)


def lines_of(k, t, field):
    """The skeleton at the threshold that gives the outer field LENGTH mm of line a mm2."""
    crest = thin(k, t); area = field.sum() * UM**2 / 1e6; lo, hi = 0.0, float(np.percentile(k, 99.9))
    for _ in range(18):
        q = (lo + hi) / 2; sk = skeleton(crest, k, q); mm = length(sk & field) / 1000
        lo, hi = (q, hi) if mm / area > LENGTH else (lo, q)
    return skeleton(crest, k, (lo + hi) / 2), (lo + hi) / 2


def skeleton(crest, k, q):
    m = nd.binary_dilation(crest & (k > q), np.ones((3, 3))) & (k > 0.6 * q)
    m = nd.binary_propagation(crest & (k > q), mask=m)
    return remove_small_objects(skeletonize(m), 5, connectivity=2)


EIGHT = np.ones((3, 3))
def length(sk):
    """Length of a skeleton in um: 1 for a step along an axis and 1.414 for a slanting one."""
    s = sk.astype(np.int32); a = (s[1:] & s[:-1]).sum() + (s[:, 1:] & s[:, :-1]).sum(); d = (s[1:, 1:] & s[:-1, :-1] & ~(s[1:, :-1] | s[:-1, 1:]) & 1).sum() + (s[1:, :-1] & s[:-1, 1:] & ~(s[1:, 1:] | s[:-1, :-1]) & 1).sum()
    return UM * (a + 1.41421 * d)


def direction(sk, reach=6):
    """Course of the skeleton at every pixel of it, from the moments of its own piece within reach pixels (radians, x to the right, rows downwards)."""
    lab, n = nd.label(sk, EIGHT); r, c = np.nonzero(sk); of = lab[r, c]; t = np.zeros(sk.shape); index = -np.ones(sk.shape, int); index[r, c] = np.arange(len(r)); sums = np.zeros((len(r), 6))
    R = reach; P = np.pad(index, R, constant_values=-1); me = np.arange(len(r))
    for dr in range(-R, R + 1):
        for dc in range(-R, R + 1):
            if dr * dr + dc * dc > R * R: continue
            j = P[r + R + dr, c + R + dc]; ok = j >= 0; ok[ok] &= of[j[ok]] == of[me[ok]]; o = ok.astype(float)
            sums += np.c_[o, o * dr, o * dc, o * dr * dr, o * dr * dc, o * dc * dc]
    n0 = sums[:, 0]; mr, mc = sums[:, 1] / n0, sums[:, 2] / n0; rr, rc, cc = sums[:, 3] / n0 - mr * mr, sums[:, 4] / n0 - mr * mc, sums[:, 5] / n0 - mc * mc
    t[r, c] = 0.5 * np.arctan2(2 * rc, cc - rr)
    return t


def segments(sk):
    """Pieces between junctions: labels, their lengths; number of ends, junctions."""
    n8 = nd.convolve(sk.astype(int), EIGHT.astype(int), mode="constant") - 1; ends = sk & (n8 == 1); cross = sk & (n8 >= 3)
    knots = nd.binary_dilation(cross, EIGHT) & sk; lab, n = nd.label(sk & ~knots, EIGHT); knot, nk = nd.label(knots, EIGHT)
    return lab, n, ends, knot, nk


def measure(path):
    a = np.asarray(Image.open(path).convert("L"), float); a = nd.zoom(a, UP, order=3, mode="nearest"); h, w = a.shape
    k, t = ridges(nd.gaussian_filter(a, 0.6)); dark = middle_of(k); away = nd.distance_transform_edt(~dark) * UM; inside = nd.distance_transform_edt(dark) * UM
    edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge
    sk, q = lines_of(k, t, out); th = direction(sk); o = {}
    area = lambda m: m.sum() * UM**2 / 1e6
    o["dark_area"] = area(dark); r, c = np.nonzero(dark); o["dark_width"] = (np.percentile(c, 99) - np.percentile(c, 1)) * UM / 1000 if len(c) else np.nan; o["dark_height"] = (np.percentile(r, 99) - np.percentile(r, 1)) * UM / 1000 if len(r) else np.nan
    for lo, hi in ((0, 60), (60, 150), (150, 300), (300, 450)):
        z = ~dark & (away > lo) & (away <= hi) & edge; o[f"density_{lo}_{hi}"] = length(sk & z) / 1000 / max(area(z), 1e-9)
    z = dark & (inside > 60); o["density_inside"] = length(sk & z) / 1000 / max(area(z), 1e-9)
    # empty places: how far a point outside the dark middle lies from the nearest line
    gap = nd.distance_transform_edt(~sk) * UM
    for name, z in (("near", ~dark & (away > 20) & (away < 300) & edge), ("far", out)):
        g = gap[z]; o[f"hole_mean_{name}"] = g.mean(); o[f"hole_p95_{name}"] = np.percentile(g, 95); o[f"hole_p99_{name}"] = np.percentile(g, 99); o[f"hole_over60_{name}"] = (g > 60).mean()
    # the graph of the lines
    lab, n, ends, knot, nk = segments(sk); size = nd.sum(sk, lab, np.arange(1, n + 1)) * UM * 1.12; place = np.array(nd.center_of_mass(sk, lab, np.arange(1, n + 1))).reshape(-1, 2)
    for name, z in (("near", ~dark & (away <= 300) & edge), ("far", out)):
        mm = length(sk & z) / 1000; o[f"ends_per_mm_{name}"] = (ends & z).sum() / mm; kc = np.array(nd.center_of_mass(knot > 0, knot, np.arange(1, nk + 1))).reshape(-1, 2).astype(int); o[f"knots_per_mm_{name}"] = z[kc[:, 0], kc[:, 1]].sum() / mm
        there = z[place[:, 0].astype(int), place[:, 1].astype(int)]; L = size[there]; o[f"piece_mean_{name}"] = L.mean(); o[f"piece_by_length_{name}"] = (L**2).sum() / L.sum()
        whole, m = nd.label(sk & z, EIGHT); W = np.bincount(whole.ravel())[1:] * UM * 1.12; o[f"tree_by_length_{name}"] = (W**2).sum() / W.sum()
        faces, m = nd.label(~sk & (z | nd.binary_dilation(z, iterations=4)), [[0, 1, 0], [1, 1, 1], [0, 1, 0]]); A = np.bincount(faces.ravel())[1:] * UM**2 / 1e6; o[f"loops_{name}"] = ((A > 0.0006) & (A < 0.03)).sum() / area(z); o[f"small_loops_{name}"] = ((A > 0.0002) & (A <= 0.0025)).sum() / area(z)
    # how lines run beside each other: |mean of exp(2 i angle)| under a Gaussian
    e = np.where(sk, np.exp(2j * th), 0)
    for s in (40, 80, 160):
        W = nd.gaussian_filter(sk.astype(float), s / UM); Z = nd.gaussian_filter(e.real, s / UM) + 1j * nd.gaussian_filter(e.imag, s / UM); C = np.abs(Z) / np.maximum(W, 1e-9)
        for name, z in (("near", ~dark & (away <= 300) & edge), ("far", out)): o[f"together_{s}_{name}"] = np.average(C[z], weights=W[z])
    # the course against the rim
    gr, gc = np.gradient(nd.gaussian_filter(np.where(dark, -inside, away), 6)); radial = np.arctan2(gr, gc)
    for lo, hi in ((0, 60), (60, 150), (150, 300), (300, 600)):
        z = sk & ~dark & (away > lo) & (away <= hi) & edge; o[f"along_rim_{lo}_{hi}"] = -np.cos(2 * (th - radial))[z].mean()
    # turning: change of course between two pixels of one piece that lie U um apart along it (straight distance)
    for u in (50, 100):
        o[f"turn_{u}"] = turning(sk, lab, th, out, u)
    # places at which lines gather
    G = gathering(sk, th); G[~edge] = 0; G[dark & (inside > 60)] = 0; top = peaks(G, 200); v = np.array([G[p] for p in top]); field = area(~dark & edge)
    o["gather_1"], o["gather_4"], o["gather_8"], o["gather_16"] = (float(v[i]) if len(v) > i else np.nan for i in (0, 3, 7, 15)); o["gather_over30"] = (v > 0.30).sum() / field
    # how far the lines go on pointing to such a place, and how two pieces of line lie to each other at a distance
    rr, rc = np.nonzero(sk & (~dark | (inside < 60))); ang = th[rr, rc]
    for lo, hi in ((30, 70), (70, 120), (120, 180), (180, 250), (250, 330)):
        x = []
        for p in top[:8]:
            dy, dx = rr - p[0], rc - p[1]; d = np.hypot(dy, dx) * UM; m = (d >= lo) & (d < hi)
            if m.sum() > 5: x.append(np.cos(2 * (ang[m] - np.arctan2(dy[m], dx[m]))).mean())
        o[f"reach_{lo}_{hi}"] = np.mean(x) if x else np.nan
    G2 = gathering(sk, th, 100, 260); o["wide_star_p95"], o["wide_star_p99"], o["wide_star_sd"] = np.percentile(G2[out], 95), np.percentile(G2[out], 99), G2[out].std()
    for d in (60, 100, 150, 200, 300):
        o[f"onward_{d}"], o[f"beside_{d}"] = pairs(sk & out, th, d)
    o.update(widths(a, sk, th, out, top[:8]))
    o.update(grain(path, dark, away)); o.update(finest(path))
    # brightness: the picture over the level of its lines
    b = nd.gaussian_filter(a, 0.8); line = b[sk & out]; M = np.median(line); o["grey_line"] = M; o["grey_floor"] = np.median(a[out & (gap > 18)]); o["grey_middle"] = np.median(a[dark & (inside > 60)]) if dark.any() else np.nan
    o["floor_over_line"] = a[out & (gap > 18)].mean() / M; o["middle_over_line"] = a[dark & (inside > 60)].mean() / M if dark.any() else np.nan; o["black_share_far"] = (a[out] <= 2).mean()
    val = nd.mean(b, lab, np.arange(1, n + 1)); far = out[place[:, 0].astype(int), place[:, 1].astype(int)] & (size > 35); val = val[far] / M; wt = size[far]
    m0 = np.average(val, weights=wt); o["piece_spread"] = np.sqrt(np.average((val - m0) ** 2, weights=wt)) / m0; order = np.argsort(val); cw = np.cumsum(wt[order]) / wt.sum(); pct = lambda p: val[order][np.searchsorted(cw, p)]
    o["piece_p10"], o["piece_p90"], o["piece_p97"] = pct(0.10), pct(0.90), pct(0.97)
    P = np.where(sk, b / M, 0); W = nd.gaussian_filter(sk.astype(float), 100 / UM); smooth = nd.gaussian_filter(P, 100 / UM) / np.maximum(W, 1e-9); o["patch_spread_100"] = smooth[out].std() / smooth[out].mean()
    W = nd.gaussian_filter(sk.astype(float), 200 / UM); smooth = nd.gaussian_filter(P, 200 / UM) / np.maximum(W, 1e-9); o["patch_spread_200"] = smooth[out].std() / smooth[out].mean()
    o["beads"] = along(sk, b, out)
    # the grey between the lines in patches of 100 um
    f = np.where((gap > 15) & ~dark, a, 0); W = nd.gaussian_filter(((gap > 15) & ~dark).astype(float), 60 / UM); g = nd.gaussian_filter(f, 60 / UM) / np.maximum(W, 1e-9); o["floor_patches"] = (np.percentile(g[out], 97) - np.median(g[out])) / M
    # brightness and width where lines gather, over that of the field
    for lo, hi in ((0, 40), (40, 100), (100, 200)):
        z = np.zeros_like(sk); rr, cc = np.mgrid[:h, :w]
        for p in top[:8]: d = np.hypot(rr - p[0], cc - p[1]) * UM; z |= (d >= lo) & (d < hi)
        o[f"bright_at_gather_{lo}_{hi}"] = b[sk & z].mean() / M if (sk & z).any() else np.nan
    for lo, hi in ((0, 100), (100, 300)):
        z = sk & ~dark & (away > lo) & (away <= hi) & edge; o[f"bright_rim_{lo}_{hi}"] = b[z].mean() / M
    return {n: float(v) for n, v in o.items()}


def pairs(sk, th, um):
    """Mean of cos 2(difference of course) of two pixels of line um apart: the second onward of the first (within 25 degrees of its course), and beside it (more than 65 degrees)."""
    r, c = np.nonzero(sk); h, w = sk.shape; R = um / UM; k = max(24, int(2 * np.pi * R / 3)); on = [0.0, 0]; by = [0.0, 0]
    for f in np.arange(k) * np.pi / k:
        for q in (R - 1.0, R, R + 1.0):
            a, b = r + int(round(q * np.sin(f))), c + int(round(q * np.cos(f))); ok = (a >= 0) & (a < h) & (b >= 0) & (b < w); ok[ok] = sk[a[ok], b[ok]]; t0, t1 = th[r[ok], c[ok]], th[a[ok], b[ok]]; v = np.cos(2 * (t1 - t0)); g = np.abs((f - t0 + np.pi / 2) % np.pi - np.pi / 2)
            g1 = np.abs((f - t1 + np.pi / 2) % np.pi - np.pi / 2)
            m = g < np.radians(25); on[0] += v[m].sum(); on[1] += m.sum(); m = g1 < np.radians(25); on[0] += v[m].sum(); on[1] += m.sum()
            m = g > np.radians(65); by[0] += v[m].sum(); by[1] += m.sum(); m = g1 > np.radians(65); by[0] += v[m].sum(); by[1] += m.sum()
    return on[0] / max(on[1], 1), by[0] / max(by[1], 1)


def widths(a, sk, th, z, top):
    """Width of the lines at half of their height over the lower of the two valleys beside them (um), in the outer field: middle, and the ninth tenth over the middle; the same about the eight places over that of the field."""
    r, c = np.nonzero(sk & (th == th)); t = th[r, c]; dr, dc = np.cos(t), -np.sin(t); u = np.arange(-9, 9.01, 0.5); P = nd.map_coordinates(a, [r[:, None] + dr[:, None] * u, c[:, None] + dc[:, None] * u], order=1, mode="nearest"); mid = len(u) // 2; j = np.argmax(P[:, mid - 3:mid + 4], 1) + mid - 3; n = np.arange(len(r)); top_ = P[n, j]
    W = np.zeros(len(r))
    for side in (-1, 1):
        low = np.full(len(r), np.inf); done = np.zeros(len(r), bool); at = np.zeros(len(r)); base = np.min(np.where((u[None] - u[j][:, None]) * side > 0, P, np.inf), 1); half = (top_ + base) / 2
        for k in range(1, 16):
            q = np.clip(j + side * k, 0, len(u) - 1); hit = ~done & (P[n, q] <= half); prev = P[n, np.clip(q - side, 0, len(u) - 1)]; at[hit] = (k - 1 + np.clip((prev[hit] - half[hit]) / np.maximum(prev[hit] - P[n, q][hit], 1e-6), 0, 1)) * 0.5; done |= hit
        at[~done] = np.nan; W += at
    W *= UM; ok = np.isfinite(W); far = z[r, c] & ok; m = np.median(W[far]); near = np.zeros(len(r), bool)
    for p in top: near |= np.hypot(r - p[0], c - p[1]) * UM < 80
    flat, steep = far & (np.abs(np.cos(t)) > 0.87), far & (np.abs(np.sin(t)) > 0.87); H = (top_ - np.minimum(P[:, :mid].min(1), P[:, mid + 1:].min(1)))[far]
    return {"width": m, "width_p90": np.percentile(W[far], 90) / m, "width_p10": np.percentile(W[far], 10) / m, "width_p99": np.percentile(W[far], 99) / m, "width_steep_over_flat": np.median(W[steep]) / np.median(W[flat]), "steep_over_flat": steep.sum() / max(flat.sum(), 1), "wide_and_high": np.corrcoef(W[far], H)[0, 1], "width_at_gather": np.mean(W[near & ok]) / np.mean(W[far]) if (near & ok).any() else np.nan}


def grain(path, dark, away):
    """The fine grain at the pixels of the file: likeness of neighbours along the scan line (x) and from line to line (y), in the net and in the dark middle, and the power of the net by wavelength, across over along."""
    a = np.asarray(Image.open(path).convert("L"), float); n = a.shape[0]; dark, away = dark[:UP * n:UP, :UP * n:UP], away[:UP * n:UP, :UP * n:UP]; inn = nd.distance_transform_edt(dark) * 3000 / n; m = nd.gaussian_filter(a, 0.12 * n / 3); x = (a - m) / m.mean(); far = away > 200; o = {}
    for name, w in (("net", far), ("middle", inn > 60)):
        o[f"grain_{name}_sd"] = x[w].std() if w.any() else np.nan
        for d, (dy, dx) in (("x1", (0, 1)), ("x2", (0, 2)), ("y1", (1, 0)), ("y2", (2, 0))):
            p, q = x[:n - dy, :n - dx], x[dy:, dx:]; ww = w[:n - dy, :n - dx] & w[dy:, dx:]; o[f"grain_{name}_{d}"] = np.corrcoef(p[ww], q[ww])[0, 1] if ww.sum() > 50 else np.nan
    win = np.outer(np.hanning(64), np.hanning(64)); S = [np.abs(np.fft.fft2((z - z.mean()) * win)) ** 2 for r in range(0, n - 63, 32) for c in range(0, n - 63, 32) if far[r:r + 64, c:c + 64].mean() > 0.95 for z in [x[r:r + 64, c:c + 64]]]
    S = np.mean(S, 0); S /= S.sum(); fy, fx = np.abs(np.fft.fftfreq(64))[:, None], np.abs(np.fft.fftfreq(64))[None]; fr = np.hypot(fy, fx)
    for lo, hi in ((0.02, 0.05), (0.05, 0.1), (0.1, 0.15), (0.15, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5)): s = (fr >= lo) & (fr < hi); o[f"power_{lo:.2f}"] = 100 * S[s].sum(); o[f"power_x_over_y_{lo:.2f}"] = S[s & (fx > 2 * fy)].mean() / S[s & (fy > 2 * fx)].mean()
    v = a[far]; o["grey_skew"] = ((v - v.mean()) ** 3).mean() / v.std() ** 3; return o


def finest(path):
    """From the spectrum of the whole picture: what whole rows have of their own (power that does not change along the scan line, over that which changes slowly along it), and the log10 of the finest power along the line, from line to line, and both."""
    a = np.asarray(Image.open(path).convert("L"), float); n = a.shape[0]; h = np.hanning(n); s = np.abs(np.fft.fft2((a - a.mean()) * h[:, None] * h[None])) ** 2; fy, fx = np.abs(np.fft.fftfreq(n))[:, None] * np.ones(n), np.ones((n, 1)) * np.abs(np.fft.fftfreq(n)); s /= s[np.hypot(fx, fy) > 0.02].sum(); m = lambda q: s[q].mean(); slow, next_ = fx < 0.01, (fx >= 0.02) & (fx < 0.06)
    return {"rows_low": m(slow & (fy >= 0.05) & (fy < 0.2)) / m(next_ & (fy >= 0.05) & (fy < 0.2)), "rows_high": m(slow & (fy >= 0.2)) / m(next_ & (fy >= 0.2)), "fine_x": np.log10(m((fx >= 0.35) & (fy < 0.2))), "fine_y": np.log10(m((fy >= 0.35) & (fx < 0.2) & (fx >= 0.02))), "fine_xy": np.log10(m((fx >= 0.3) & (fy >= 0.3)))}


def along(sk, b, z):
    """Beading: spread of the grey along the lines about its own mean over 100 um."""
    P = np.where(sk, b, 0.0); s = 50 / UM; W = nd.gaussian_filter(sk.astype(float), s); m = nd.gaussian_filter(P, s) / np.maximum(W, 1e-9)
    return (b / m)[sk & z].std()


def turning(sk, lab, th, z, u):
    r, c = np.nonzero(sk & (lab > 0) & z); d = int(round(u / UM)); tot = n = 0.0; offs = [(dr, dc) for dr in range(-d - 1, d + 2) for dc in range(-d - 1, d + 2) if abs(np.hypot(dr, dc) - d) < 0.5 and (dr > 0 or dr == 0 and dc > 0)]
    h, w = sk.shape
    for dr, dc in offs:
        q, e = r + dr, c + dc; ok = (q >= 0) & (q < h) & (e >= 0) & (e < w); a, b_, q, e = r[ok], c[ok], q[ok], e[ok]; same = (lab[q, e] == lab[a, b_]) & sk[q, e]
        x = th[q[same], e[same]] - th[a[same], b_[same]]; x = np.abs((x + np.pi / 2) % np.pi - np.pi / 2); tot += x.sum(); n += len(x)
    return np.degrees(tot / max(n, 1))


def gathering(sk, th, lo=30, hi=170):
    """How much the lines within lo to hi um of a place point to it: mean of cos 2(course - direction to the place), over the length that a field of LENGTH holds there."""
    R = int(hi / UM); y, x = np.mgrid[-R:R + 1, -R:R + 1]; d = np.hypot(y, x) * UM; ring = (d >= lo) & (d <= hi); phi = np.arctan2(y, x); w = ring / np.maximum(d, 1)
    from scipy.signal import fftconvolve as f
    s = sk.astype(float); a = f(np.where(sk, np.cos(2 * th), 0), (w * np.cos(2 * phi))[::-1, ::-1], mode="same") + f(np.where(sk, np.sin(2 * th), 0), (w * np.sin(2 * phi))[::-1, ::-1], mode="same"); n = f(s, w[::-1, ::-1], mode="same")
    return np.where(n > 0.25 * np.median(n[n > 0]), a / np.maximum(n, 1e-9), 0) * np.minimum(1, n / np.median(n[n > 0]))


def peaks(G, um):
    size = int(um / UM); m = (G == nd.maximum_filter(G, size=2 * size + 1)) & (G > 0.05); p = np.argwhere(m); return [tuple(q) for q in p[np.argsort(-G[p[:, 0], p[:, 1]])]]


def one(job):
    name, key, path = job
    try: return name, key, measure(path)
    except Exception as e: return name, key, {"failed": repr(e)}


if __name__ == "__main__":
    out, jobs = sys.argv[1], []
    for a in sys.argv[2:]:
        name, rest = a.split("=", 1); pattern, _, keys = rest.partition(":"); keys = keys.split(",") if keys else sorted(p[len(pattern.split("*")[0]):len(p) - len(pattern.split("*")[1])] for p in glob.glob(pattern)); keys = [k for k in keys if k]
        jobs += [(name, k, pattern.replace("*", k)) for k in keys]
    import os
    with Pool(int(os.environ.get("JOBS", "2"))) as pool: R = pool.map(one, jobs, chunksize=1)
    d = {}
    for name, key, v in R:
        if "failed" in v: print(name, key, v["failed"])
        else: d.setdefault(name, {})[key] = v
    json.dump(d, open(out, "w")); print({k: len(v) for k, v in d.items()})
