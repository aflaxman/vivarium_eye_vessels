"""Measures of the larger vessels of an upper picture of 3 mm (300 x 300 pixels of 10 um), the same code for real and drawn ones.
    python -B big.py OUT.json NAME=PATTERN[:KEY,KEY...] ...
A larger vessel is a crest of a ridge of 30 um and wider whose grey stands above that of the fine lines, in pieces of 200 um and longer."""
import glob, json, os, sys, warnings
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import remove_small_objects, skeletonize
import shape as S
warnings.filterwarnings("ignore")
UM = 5.0; CLASS = (24, 32, 42, 56, 75, 200)


def ridge(a, s):
    rr, rc, cc = (nd.gaussian_filter(a, s, order=o) * s * s for o in ((2, 0), (1, 1), (0, 2)))
    mean, half = (rr + cc) / 2, np.hypot((rr - cc) / 2, rc); k = np.maximum(half - mean, 0); k[(half + mean) > k] = 0
    return k, 0.5 * np.arctan2(2 * rc, cc - rr)


def measure(path):
    a = np.asarray(Image.open(path).convert("L"), float); a = nd.zoom(a, 2, order=3, mode="nearest"); h, w = a.shape; b = nd.gaussian_filter(a, 1.0)
    k0, t0 = S.ridges(nd.gaussian_filter(a, 0.6)); dark = S.middle_of(k0); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[12:-12, 12:-12] = True; field = ~dark & edge; area = field.sum() * UM**2 / 1e6
    out = ~dark & (away > 450) & edge; sk0, _ = S.lines_of(k0, t0, out); M = np.median(nd.gaussian_filter(a, 0.8)[sk0 & out])   # grey of the fine lines at equal length
    k, t = ridge(b, 3.6); K2, T2 = ridge(b, 6.5); t = np.where(K2 > k, T2, t); k = np.maximum(k, K2); crest = S.thin(k, t); q = 0.55 * M
    m = nd.binary_dilation(crest & (k > q), np.ones((3, 3))) & (k > 0.6 * q); sk = remove_small_objects(skeletonize(m), 40, connectivity=2) & edge   # 40 pixels = 200 um and more, junctions counted in
    o = {}; r, c = np.nonzero(sk)
    if len(r) < 50: return {}
    th = S.direction(sk, 9); tt = th[r, c]; dr, dc = np.cos(tt), -np.sin(tt); u = np.arange(-26, 26.01, 0.5); P = nd.map_coordinates(nd.gaussian_filter(a, 0.7), [r[:, None] + dr[:, None] * u, c[:, None] + dc[:, None] * u], order=1, mode="nearest"); mid = len(u) // 2
    j = np.argmax(nd.gaussian_filter1d(P, 6, axis=1)[:, mid - 6:mid + 7], 1) + mid - 6; n = np.arange(len(r)); top = nd.gaussian_filter1d(P, 3, axis=1)[n, j]
    W = np.zeros(len(r)); ok = np.ones(len(r), bool)
    for side in (-1, 1):
        half = 0.5 * top; at = np.full(len(r), np.nan)
        for step in range(1, 50):
            x = np.clip(j + side * step, 0, len(u) - 1); hit = np.isnan(at) & (P[n, x] <= half); at[hit] = step * 0.5
        W += at
    W *= UM; good = np.isfinite(W); L = 1.12 * UM / 1000   # mm of a pixel of a skeleton
    big = good & (W >= CLASS[0]); o["mm_per_mm2"] = big.sum() * L / area
    for lo, hi in zip(CLASS[:-1], CLASS[1:]): o[f"mm_{lo}_{hi}"] = (good & (W >= lo) & (W < hi)).sum() * L / area
    o["width_median"], o["width_p90"], o["width_max"] = (np.percentile(W[big], p) for p in (50, 90, 99.5))
    for name, z in (("near", away[r, c] < 400), ("far", away[r, c] >= 700)): o[f"mm_{name}"] = (big & z).sum() * L / max((field & ((away < 400) if name == "near" else (away >= 700))).sum() * UM**2 / 1e6, 1e-9)
    # grey: of the crest over the fine lines, by width; how flat across; how even along
    for lo, hi in zip(CLASS[:-1], CLASS[1:]):
        z = good & (W >= lo) & (W < hi); o[f"grey_{lo}_{hi}"] = np.median(top[z]) / M if z.sum() > 40 else np.nan
    lab, count, ends, knot, nk = S.segments(sk); raw = np.where(sk, nd.gaussian_filter(a, 0.6), 0.0); s = 60 / UM; wt = nd.gaussian_filter(sk.astype(float), s); even = nd.gaussian_filter(raw, s) / np.maximum(wt, 1e-9); rel = (nd.gaussian_filter(a, 0.6) / np.maximum(even, 1e-9))[r, c]
    for lo, hi in ((24, 42), (42, 200)):
        z = good & (W >= lo) & (W < hi); o[f"grain_{lo}_{hi}"] = rel[z].std() if z.sum() > 40 else np.nan
    # the course: change of direction between two pixels of one piece that lie U um apart; pieces run on through junctions where nothing leaves the skeleton but a stub
    for v in (100, 200, 300): o[f"turn_{v}"] = S.turning(sk, lab, th, field, v)
    # the way along a piece over the straight way between its ends, pieces of 0.4 mm and more
    size = nd.sum(sk, lab, np.arange(1, count + 1)) * 1.12 * UM; x = []
    for i in np.nonzero(size > 300)[0]:
        y, xx = np.nonzero(lab == i + 1); d = np.hypot(y - y.mean(), xx - xx.mean()); p = np.argmax(d); D = np.hypot(y - y[p], xx - xx[p]).max() * UM; x.append((size[i], size[i] / max(D, 1)))
    o["way_over_straight"] = np.average([v for _, v in x], weights=[z for z, _ in x]) if x else np.nan
    mm = sk.sum() * L; o["ends_per_mm"] = ends.sum() / mm; o["knots_per_mm"] = nk / mm
    # width along a piece: spread of the width in a piece about its own mean, and the change from end to end
    lw = lab[r, c]; sp, tp = [], []
    for i in np.nonzero(size > 300)[0]:
        z = (lw == i + 1) & good
        if z.sum() < 40: continue
        y, xx, ww = r[z], c[z], W[z]; g = np.c_[y - y.mean(), xx - xx.mean()]; v = np.linalg.svd(g, full_matrices=False)[2][0]; along = g @ v * UM / 1000; f = np.polyfit(along, ww, 1); sp.append((size[i], np.std(ww - np.polyval(f, along)) / ww.mean())); tp.append((size[i], abs(f[0]) / ww.mean()))
    o["width_along"] = np.average([v for _, v in sp], weights=[z for z, _ in sp]) if sp else np.nan; o["taper_per_mm"] = np.average([v for _, v in tp], weights=[z for z, _ in tp]) if tp else np.nan
    # the angle at which a vessel leaves another: at every junction the angle between the two most opposite arms' line and the third
    A = []
    for i in range(1, nk + 1):
        y, xx = np.nonzero(knot == i); y0, x0 = y.mean(), xx.mean(); z = (np.hypot(r - y0, c - x0) * UM > 25) & (np.hypot(r - y0, c - x0) * UM < 70); arms = {}
        for yy, x1, l in zip(r[z], c[z], lw[z]):
            if l: arms.setdefault(l, []).append((yy - y0, x1 - x0))
        v = [np.arctan2(*np.mean(p, 0)) for p in arms.values() if len(p) >= 5]
        if len(v) != 3: continue
        gaps = [(abs(np.angle(np.exp(1j * (v[p] - v[q])))), 3 - p - q, p, q) for p, q in ((0, 1), (0, 2), (1, 2))]; g, side, p, q = max(gaps); A.append((np.degrees(min(abs(np.angle(np.exp(1j * (v[side] - v[p])))), abs(np.angle(np.exp(1j * (v[side] - v[q])))))), np.degrees(np.pi - g)))
    o["leave_deg"] = np.median([x for x, _ in A]) if len(A) > 4 else np.nan; o["bend_at_fork"] = np.median([x for _, x in A]) if len(A) > 4 else np.nan; o["fine_grey"] = M
    return {n: float(v) for n, v in o.items()}


def safe(p):
    try: return measure(p)
    except Exception as e: print(p.split("/")[-1][:12], type(e).__name__, e, file=sys.stderr); return {}


if __name__ == "__main__":
    out = sys.argv[1]; D = {}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool:
        for a in sys.argv[2:]:
            name, _, rest = a.partition("="); pat, _, keys = rest.partition(":"); pre, _, post = pat.partition("*")
            keys = keys.split(",") if keys else sorted(p[len(pre):len(p) - len(post)] for p in glob.glob(pat)); D[name] = {k: v for k, v in zip(keys, pool.map(safe, [pre + k + post for k in keys], chunksize=2)) if v}
    json.dump(D, open(out, "w")); print({k: len(v) for k, v in D.items()})
