"""How much the threads of a picture run into points: for every place the mean of cos 2(direction of the threads - direction to the place) over a ring about it (weighted by the strength of the
threads), 1 where all run into it, -1 where all run round it. The highest places at least 0.25 mm apart: how strong the best ten are, and how many are over 0.30 and 0.40 per mm2; and the
same for running round.  python whorls.py NAME=PICTURE ..."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def whorls(p, near=4.0, far=17.0, fine=1.0, over=1.8):
    p = np.asarray(p, float); n, m = p.shape; yy, xx = np.mgrid[:n, :m]; soft = nd.gaussian_filter(p, 14.0); mid = np.where(np.hypot(yy - n / 2, xx - m / 2) < 45, soft, np.inf); i, j = np.unravel_index(mid.argmin(), p.shape)
    out = np.hypot(yy - i, xx - j) > 66; q = nd.gaussian_filter(np.minimum(p, np.percentile(p[45:], 97)), fine); gy, gx = np.gradient(q)
    a, b, c = (nd.gaussian_filter(v, over) for v in (gx * gx, gy * gy, gx * gy)); turn = 0.5 * np.arctan2(2 * c, a - b) + np.pi / 2; e = np.hypot(a - b, 2 * c) * out; e = e / np.percentile(e[out], 90); e = np.minimum(e, 1.0)
    R = int(far * 1.7); y, x = np.mgrid[-R : R + 1, -R : R + 1]; r = np.hypot(x, y); w = np.exp(-0.5 * ((r - 0.5 * (near + far)) / (0.35 * (far - near))) ** 2) * (r > near * 0.6); f = np.arctan2(y, x)
    from scipy.signal import fftconvolve as con
    # the kernel is even under r -> -r (twice the angle), so convolution and correlation agree
    s = (con(e * np.cos(2 * turn), w * np.cos(2 * f), "same") + con(e * np.sin(2 * turn), w * np.sin(2 * f), "same")) / np.maximum(con(e, w, "same"), 1e-3)
    full = con(out.astype(float), w, "same") / con(np.ones_like(p), w, "same") > 0.8; inside = np.zeros_like(out); inside[14:-14, 14:-14] = True; ok = full & inside; area = ok.sum() * 1e-4
    res = []
    for v in (s, -s):
        v = np.where(ok, v, -1.0); top = (nd.maximum_filter(v, size=25) == v) & (v > 0); h = np.sort(v[top])[::-1]; res.append((h[:10].mean() if len(h) >= 10 else np.nan, (h > 0.30).sum() / area, (h > 0.40).sum() / area))
    return [*map(float, res[0]), *map(float, res[1]), float(np.std(s[ok]))], s


if __name__ == "__main__":
    print(f"{'':14s} into: best ten  over .30 /mm2  over .40 /mm2 | round: best ten  .30  .40 | spread of all")
    for g in sys.argv[1:]:
        k, path = g.split("=", 1); v = whorls(np.asarray(Image.open(path).convert("L")))[0]; print(f"{k:14s}       {v[0]:.2f}       {v[1]:5.2f}          {v[2]:5.2f}      |       {v[3]:.2f}      {v[4]:5.2f} {v[5]:5.2f} |  {v[6]:.3f}")
