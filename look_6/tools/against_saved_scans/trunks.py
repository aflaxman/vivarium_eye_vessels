"""trunks.py OUT.json NAME=PATTERN[:KEY,KEY...] ... : how the larger vessels of an upper picture of 3 mm lie to the fovea.
Every crest pixel of a larger vessel (as in big.py) outside 0.45 mm from the dark middle; its direction against the ray from the middle of the dark area, and where it lies
(above/below against left/right). Also: the share of larger vessels that run up and down, how straight pieces of 0.2 mm run, and the corners."""
import glob, json, os, sys, warnings
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import remove_small_objects, skeletonize
import shape as S, big as B
warnings.filterwarnings("ignore"); UM = 5.0


def measure(path):
    a = np.asarray(Image.open(path).convert("L"), float); a = nd.zoom(a, 2, order=3, mode="nearest"); b = nd.gaussian_filter(a, 1.0)
    k0, t0 = S.ridges(nd.gaussian_filter(a, 0.6)); dark = S.middle_of(k0); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[12:-12, 12:-12] = True; field = ~dark & edge
    out = ~dark & (away > 450) & edge; sk0, _ = S.lines_of(k0, t0, out); M = np.median(nd.gaussian_filter(a, 0.8)[sk0 & out]); o = {}; cy, cx = (np.mean(v) for v in np.nonzero(dark))
    k, t = B.ridge(b, 3.6); K2, T2 = B.ridge(b, 6.5); t = np.where(K2 > k, T2, t); k = np.maximum(k, K2); crest = S.thin(k, t)
    for name, q in (("", 0.55 * M), ("low_", 0.35 * M)):
        m = nd.binary_dilation(crest & (k > q), np.ones((3, 3))) & (k > 0.6 * q); sk = remove_small_objects(skeletonize(m), 40, connectivity=2) & edge; r, c = np.nonzero(sk)
        if len(r) < 50: continue
        th = S.direction(sk, 9); tt = th[r, c]; L = 1.12 * UM / 1000; area = field.sum() * UM**2 / 1e6; o[name + "mm"] = len(r) * L / area
        ray = np.arctan2(-(r - cy), c - cx); far = away[r, c]; z = (far > 200) & (far < 1100); across = np.cos(2 * (tt - ray))[z]; o[name + "to_the_middle"] = across.mean(); o[name + "round"] = (across < -0.5).mean(); o[name + "towards"] = (across > 0.5).mean()
        up = np.cos(2 * (tt - np.pi / 2)); o[name + "upright"] = up[z].mean(); side = np.abs(np.cos(ray)) > np.abs(np.sin(ray)); o[name + "at_the_sides"] = side[z].mean(); o[name + "upright_at_the_sides"] = up[z & side].mean() if (z & side).sum() > 60 else np.nan; o[name + "upright_above_below"] = up[z & ~side].mean() if (z & ~side).sum() > 60 else np.nan
        lab, count, ends, knot, nk = S.segments(sk); size = nd.sum(sk, lab, np.arange(1, count + 1)) * 1.12 * UM; o[name + "piece_by_length"] = np.sum(size**2) / max(np.sum(size), 1); o[name + "short_pieces"] = size[size < 300].sum() / size.sum(); o[name + "ends_per_mm"] = ends.sum() / (len(r) * L); o[name + "knots_per_mm"] = nk / (len(r) * L)
        for v in (60, 100, 150, 200, 300, 400): o[f"{name}turn_{v}"] = S.turning(sk, lab, th, field, v)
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
