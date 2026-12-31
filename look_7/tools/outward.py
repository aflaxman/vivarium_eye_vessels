"""outward.py OUT.json NAME=PATTERN[:KEYS] ... : what changes with the distance outward from the rim of the dark middle: by bins of that distance (um) the grey of the crests of the lines (median, 90th hundredth, spread of ln),
the grey between the lines (mean, share of black), their length per area, the mean length of a piece, free ends and knots per mm, the length of what is joined, and the width; greys over the median crest of the whole field."""
import glob, json, os, sys, warnings
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape as S
warnings.filterwarnings("ignore"); BINS = [0, 60, 120, 200, 300, 450, 650, 900]; UM = 5.0
WHAT = ["crest", "crest90", "spread", "floor", "black", "mm", "piece", "ends", "knots", "tree"]
def measure(path):
    a = nd.zoom(np.asarray(Image.open(path).convert("L"), float), 2, order=3, mode="nearest"); k, t = S.ridges(nd.gaussian_filter(a, 0.6)); dark = S.middle_of(k); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[12:-12, 12:-12] = True; field = ~dark & edge
    sk, q = S.lines_of(k, t, field); g = nd.gaussian_filter(a, .8); M = np.median(g[sk & field & (away > 300)]); near = nd.distance_transform_edt(~sk) * UM; lab, count, ends, knot, nk = S.segments(sk); size = nd.sum(sk, lab, np.arange(1, count + 1)) * 1.12 * UM; whole, n = nd.label(sk, np.ones((3, 3))); tree = nd.sum(sk, whole, np.arange(1, n + 1)) * 1.12 * UM; ky, kx = (np.array(v) for v in zip(*nd.center_of_mass(knot > 0, knot, np.arange(1, nk + 1)))) if nk else (np.zeros(0), np.zeros(0)); kd = away[ky.astype(int), kx.astype(int)] if nk else np.zeros(0); o = {}
    for lo, hi in zip(BINS, BINS[1:]):
        z = field & (away > lo) & (away <= hi); s = sk & z; mm = s.sum() * 1.12 * UM / 1000; area = z.sum() * UM**2 / 1e6; b = f"_{lo}"
        if s.sum() < 80: continue
        v = g[s] / M; f = z & (near > 14); o["crest" + b], o["crest90" + b], o["spread" + b] = np.median(v), np.percentile(v, 90), np.std(np.log(np.maximum(v, .05))); o["floor" + b], o["black" + b] = a[f].mean() / M, (a[f] < 1).mean(); o["mm" + b] = mm / area
        l = lab[s]; l = l[l > 0]; o["piece" + b] = size[np.unique(l) - 1].mean() if len(l) else np.nan; o["ends" + b] = (ends & z).sum() / mm; o["knots" + b] = ((kd > lo) & (kd <= hi)).sum() / mm; o["tree" + b] = np.average(tree[whole[s] - 1])
    return {k: float(v) for k, v in o.items()}
def safe(p):
    try: return measure(p)
    except Exception as e: print(p.split("/")[-1][:12], type(e).__name__, e, file=sys.stderr); return {}
if __name__ == "__main__":
    out = sys.argv[1]; D = {}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool:
        for a in sys.argv[2:]:
            name, _, rest = a.partition("="); pat, _, keys = rest.partition(":"); pre, _, post = pat.partition("*"); keys = keys.split(",") if keys else sorted(p[len(pre):len(p) - len(post)] for p in glob.glob(pat)); D[name] = {k: v for k, v in zip(keys, pool.map(safe, [pre + k + post for k in keys], chunksize=2)) if v}
    json.dump(D, open(out, "w")); R = D[next(iter(D))]; print({k: len(v) for k, v in D.items()}); print(" " * 18 + "".join(f"{lo:>8}-{hi:<4}" for lo, hi in zip(BINS, BINS[1:])))
    for w in WHAT:
        for i, (n, d) in enumerate(D.items()):
            row = ""
            for lo in BINS[:-1]:
                r = np.array([v.get(f"{w}_{lo}", np.nan) for v in R.values()], float); x = np.array([v.get(f"{w}_{lo}", np.nan) for v in d.values()], float); m = np.nanmedian(x); s = (np.nanpercentile(r, 75) - np.nanpercentile(r, 25)) / 1.349; row += f"{m:8.3f}" + (f"({s:4.2f})" if i == 0 and s < 9.95 else f"({s:4.0f})" if i == 0 else f"{(m - np.nanmedian(r)) / max(s, 1e-9):+5.1f} ").rjust(6)[:6]
            print(f"{w:8s}{n:10s}{row}")
