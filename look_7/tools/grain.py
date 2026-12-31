"""grain.py real=PATTERN NAME=PATTERN[:KEYS] ... : the fine grain of a picture at the device's own pixels: the power of the picture (local mean taken off, over its grey) by wavelength, across and along the scan lines; the likeness of neighbours; the same in the dark middle."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import shape


def one(path):
    a = np.asarray(Image.open(path).convert("L"), float); b = nd.zoom(a, 2, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(b, 0.6)); dark = shape.middle_of(k)[:600:2, :600:2][:300, :300]; away = nd.distance_transform_edt(~dark) * 10; inn = nd.distance_transform_edt(dark) * 10; o = {}
    m = nd.gaussian_filter(a, 12); x = (a - m) / m.mean(); far = away > 200; mid = inn > 60
    for name, w in (("net", far), ("middle", mid)):
        v = x[w]; o[f"{name}_sd"] = v.std()
        for d, (dy, dx) in (("x1", (0, 1)), ("x2", (0, 2)), ("x3", (0, 3)), ("y1", (1, 0)), ("y2", (2, 0)), ("y3", (3, 0)), ("d1", (1, 1))):
            p, q = x[:300 - dy, :300 - dx], x[dy:, dx:]; ww = w[:300 - dy, :300 - dx] & w[dy:, dx:]; o[f"{name}_like_{d}"] = np.corrcoef(p[ww], q[ww])[0, 1]
    ys, xs = np.mgrid[0:300 - 64 + 1:32, 0:300 - 64 + 1:32]; win = np.outer(np.hanning(64), np.hanning(64)); P = []
    for r, c in zip(ys.ravel(), xs.ravel()):
        if far[r:r + 64, c:c + 64].mean() > 0.95: z = x[r:r + 64, c:c + 64]; P.append(np.abs(np.fft.fft2((z - z.mean()) * win)) ** 2)
    P = np.mean(P, 0); P /= P.sum(); fy, fx = np.abs(np.fft.fftfreq(64))[:, None], np.abs(np.fft.fftfreq(64))[None]; fr = np.hypot(fy, fx)
    for lo, hi in ((0.02, 0.05), (0.05, 0.1), (0.1, 0.15), (0.15, 0.2), (0.2, 0.25), (0.25, 0.3), (0.3, 0.35), (0.35, 0.4), (0.4, 0.5)):
        s = (fr >= lo) & (fr < hi); o[f"power_{lo:.2f}"] = 100 * P[s].sum(); o[f"across_over_along_{lo:.2f}"] = P[s & (fx > 2 * fy)].mean() / P[s & (fy > 2 * fx)].mean()
    v = a[far]; o["skew"] = ((v - v.mean()) ** 3).mean() / v.std() ** 3; o["levels_used"] = len(np.unique(a)); return o


if __name__ == "__main__":
    T = {}
    for a in sys.argv[1:]:
        name, rest = a.split("=", 1); pattern, _, keys = rest.partition(":"); paths = [pattern.replace("*", k) for k in keys.split(",")] if keys else [p for p in sorted(glob.glob(pattern)) if "print" not in p]; T[name] = [one(p) for p in paths]
    R = T.pop("real"); print(f"{'':24s}{'real':>27s} " + "".join(f"{n:>17s}" for n in T))
    for k in R[0]:
        r = np.array([v[k] for v in R]); m = np.median(r); s = max((np.percentile(r, 75) - np.percentile(r, 25)) / 1.349, 1e-9); print(f"{k:24s}{np.percentile(r, 10):9.3f}{m:9.3f}{np.percentile(r, 90):9.3f} " + "".join(f"{np.median([v[k] for v in f]):11.3f}{(np.median([v[k] for v in f]) - m) / s:+6.1f}" for f in T.values()))
