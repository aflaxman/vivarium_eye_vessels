"""middle_grain.py REAL_PATTERN NAME=PATTERN[:KEYS] ... : the ground of a picture (300 x 300 pixels of 10 um) by the way from the outline of the dark middle, as shape.py finds it: inside of it all pixels, outside of it those farther than 24 um from every line. Mean grey over the median grey of the lines, share of black pixels (grey <= 2), how many bright dots (peaks over 1.7, 2.1 and 2.6 times the median grey of the lines) a mm2 has, and the upper greys over their 95th hundredth. Of the real pictures the tenth, the middle and the ninetieth hundredth; of every other family its middle and how many robust standard deviations of the real ones it lies off."""
import glob, json, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
UM, UP = shape.UM, shape.UP
IN = [(0, 40), (40, 80), (80, 120), (120, 180), (180, 260), (260, 400)]; OUT = [(0, 60), (60, 150), (150, 400), (400, 2000)]


def one(f):
    small = np.asarray(Image.open(f).convert("L"), float); a = nd.zoom(small, UP, order=3, mode="nearest"); h, w = a.shape
    k, t = shape.ridges(nd.gaussian_filter(a, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True
    sk, _ = shape.lines_of(k, t, ~dark & (away > 450) & edge); inn = nd.distance_transform_edt(dark) * UM; gap = nd.distance_transform_edt(~sk) * UM; low = lambda m: m[::UP, ::UP]
    M = np.median(nd.gaussian_filter(a, 0.8)[sk & (away > 100) & edge]); dark, away, inn, gap, edge = map(low, (dark, away, inn, gap, edge)); r = {}; b = small
    for name, near, bins, rest in (("in", inn, IN, dark), ("out", away, OUT, ~dark & (gap > 24) & edge)):
        for lo, hi in bins:
            z = rest & (near > lo) & (near <= hi); ok = z.sum() > 40; r[f"{name} {lo}-{hi} grey"] = b[z].mean() / M if ok else np.nan; r[f"{name} {lo}-{hi} black"] = (b[z] <= 2).mean() if ok else np.nan; r[f"{name} {lo}-{hi} sd"] = b[z].std() / M if ok else np.nan
    z = ~dark & (away > 60) & edge; peak = (b == nd.maximum_filter(b, 3)) & z; mm2 = z.sum() * 1e-4
    for q in (1.7, 2.1, 2.6): r[f"dots over {q} a mm2"] = (peak & (b > q * M)).sum() / mm2
    p = np.percentile(b[z], [50, 95, 99, 99.7, 99.95]); r["grey 95 / lines"] = p[1] / M; r["grey 99 / 95"] = p[2] / p[1]; r["grey 99.7 / 95"] = p[3] / p[1]; r["grey 99.95 / 95"] = p[4] / p[1]
    return r


if __name__ == "__main__":
    fam = {"real": sorted(glob.glob(sys.argv[1]))}
    for arg in sys.argv[2:]:
        n, p = arg.split("=", 1); p, _, keys = p.partition(":"); fam[n] = [p.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(p))
    with Pool(int(os.environ.get("JOBS", 2))) as pool: got = {n: pool.map(one, fs) for n, fs in fam.items()}
    if os.environ.get("OUT"): json.dump({"real": {os.path.basename(f): q for f, q in zip(fam["real"], got["real"])}}, open(os.environ["OUT"], "w"))
    print(f"{'':24s}{'real ' + str(len(got['real'])):>26s}  " + "".join(f"{n + ' ' + str(len(v)):>18s}" for n, v in got.items() if n != "real"))
    for key in got["real"][0]:
        v = np.array([q[key] for q in got["real"]]); v = v[np.isfinite(v)]; m = np.median(v); s = max((np.percentile(v, 75) - np.percentile(v, 25)) / 1.349, 1e-9)
        print(f"{key:24s}{np.percentile(v, 10):8.3f}{m:9.3f}{np.percentile(v, 90):9.3f}  " + "".join(f"{np.nanmedian([q[key] for q in w]):10.3f}{(np.nanmedian([q[key] for q in w]) - m) / s:+7.1f}{'*' if abs((np.nanmedian([q[key] for q in w]) - m) / s) > 2 else ' '}" for n, w in got.items() if n != "real"))
