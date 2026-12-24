"""Numbers of a deep picture (300 px of 10 um; greys over the plateau, the 99.5th percentile without a letter in the corner): the grain of the dark middle, vessels by ring, the threads outside it.
python deep_numbers.py NAME=PICTURE ..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
R = np.array([0, .2, .4, .6, .8, 1.0, 1.2, 1.4])


def as_print(image, via=333):
    big = Image.fromarray(image).convert("L").resize((1024, 1024), Image.BICUBIC).resize((via, via), Image.BICUBIC)
    return np.asarray(big.resize((300, 300), Image.LANCZOS))


def spectrum(p, ok, side=60, step=20):
    """Share of the power (dB of the total) by frequency, over windows that lie wholly in ``ok``."""
    n = p.shape[0]; w = np.hanning(side + 2)[1:-1]; w = w[:, None] * w[None]; f = np.fft.fftfreq(side); fy, fx = np.meshgrid(f, f, indexing="ij"); r = np.hypot(fx, fy); total, c = 0.0, 0
    for i in range(0, n - side + 1, step):
        for j in range(0, n - side + 1, step):
            if ok[i : i + side, j : j + side].all():
                q = p[i : i + side, j : j + side]; q = (q - (q * w).sum() / w.sum()) * w; total = total + np.abs(np.fft.fft2(q)) ** 2; c += 1
    if not c:
        return [np.nan] * 8
    e = np.array([.02, .05, .08, .11, .15, .20, .26, .33, .48]); v = np.array([total[(r >= a) & (r < b)].mean() for a, b in zip(e[:-1], e[1:])]); return (10 * np.log10(v / total[(r >= .02) & (r < .48)].mean())).tolist()


def deep_numbers(p):
    p = np.asarray(p, float); w = p.shape[0]; yy, xx = np.mgrid[:w, :w]; corner = (yy < 45) & (xx < 45); top = np.percentile(p[~corner], 99.5); s = nd.gaussian_filter(p, 0.5)
    m = (s > 0.35 * top) & ~corner; lab, k = nd.label(m, np.ones((3, 3))); size = nd.sum(m, lab, np.arange(1, k + 1)); m = np.isin(lab, 1 + np.flatnonzero(size >= 4))
    d = nd.distance_transform_edt(~m); near = np.hypot(yy - w / 2, xx - w / 2) < 40; at = np.unravel_index(np.argmax(np.where(near, d, 0)), d.shape); r = np.hypot(yy - at[0], xx - at[1]) / 100
    grey = [p[(r >= a) & (r < b) & ~corner].mean() / top for a, b in zip(R[:-1], R[1:])]; dens = [m[(r >= a) & (r < b) & ~corner].mean() for a, b in zip(R[:-1], R[1:])]
    h = 26; q = p[at[0] - h : at[0] + h, at[1] - h : at[1] + h] / top; z = q - nd.gaussian_filter(q, 8); v = z.var()
    along = [float(np.mean(z[:, k:] * z[:, :-k]) / v) for k in (1, 2, 3, 5)]; across = [float(np.mean(z[k:] * z[:-k]) / v) for k in (1, 2, 3, 5)]
    out = (r > 0.9) & ~corner
    return {"radius": [10 * float(d[at])], "grey": [float(v) for v in grey], "vessel": [float(v) for v in dens], "grain": [float(q.mean()), float(z.std()), float((q * top < 4).mean()), float(np.percentile(q, 95)), float(np.percentile(q, 99))],
            "grain along": along, "grain across": across, "tones": [float(np.percentile(p[out], g) / top) for g in (10, 25, 50, 75, 90, 97)], "spectrum": spectrum(p, out)}


if __name__ == "__main__":
    got = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); im = Image.open(path).convert("L"); got[n] = deep_numbers(np.asarray(im) if im.size[0] <= 300 and "print" not in n else as_print(np.asarray(im)))
    for k in next(iter(got.values())):
        print(k); [print(f"   {n:12s}" + " ".join(f"{v:7.3f}" if k != "radius" else f"{v:5.0f}" for v in q[k])) for n, q in got.items()]
