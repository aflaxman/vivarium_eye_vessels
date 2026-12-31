"""noise_character.py NAME=PATTERN ... : is the noise in the dark middle (no vessels) more than a smoothed noise? Discs about the middle of the dark place; greys made normal by rank; each number set against surrogates of
the same spectrum with random phases (and the same normal greys). > 0 : more than such a noise has. /opt/vml -I."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage, special
LEAVE = ("good062", "good074", "good077", "good053", "good068"); R0 = int(os.environ.get("RADIUS", 17))


def normal(v): r = np.argsort(np.argsort(v.ravel() + 1e-6 * np.random.default_rng(0).standard_normal(v.size))).reshape(v.shape); return special.ndtri((r + 0.5) / v.size)


def numbers(q, disc):
    """q: normal greys on a square; numbers over the disc."""
    out = {}; s = ndimage.gaussian_filter(q, 0.7); d = lambda o, z=q, g=1.0: ndimage.gaussian_filter(z, g, order=o)
    xx, yy, xy = d((0, 2)), d((2, 0)), d((1, 1)); root = np.sqrt(((xx - yy) / 2) ** 2 + xy ** 2); hi, lo = (xx + yy) / 2 + root, (xx + yy) / 2 - root
    ridge, valley = np.maximum(-lo - np.abs(hi), 0)[disc], np.maximum(hi - np.abs(lo), 0)[disc]; out["ridge"] = ridge.mean(); out["valley"] = valley.mean(); out["ridge-valley"] = ridge.mean() - valley.mean(); blob = np.maximum(-hi, 0)[disc]; hole = np.maximum(lo, 0)[disc]; out["dots"] = blob.mean(); out["holes"] = hole.mean()
    gx, gy = d((0, 1), q, 0.8), d((1, 0), q, 0.8); a, b, c = (ndimage.gaussian_filter(v, 2.0) for v in (gx * gx, gy * gy, gx * gy)); out["one direction"] = (np.sqrt((a - b) ** 2 + 4 * c * c) / (a + b))[disc].mean()
    for t, sign in (("bright", 1), ("dark", -1)):
        z = sign * s; m = z > np.percentile(z[disc], 80); m = m & disc; lab, k = ndimage.label(m, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]; out[f"{t} pieces"] = k; out[f"{t} size"] = (size ** 2).sum() / size.sum()
        ob = ndimage.find_objects(lab); out[f"{t} long"] = np.average([max(o[0].stop - o[0].start, o[1].stop - o[1].start) for o in ob], weights=size)
    bp = ndimage.gaussian_filter(q, 0.7) - ndimage.gaussian_filter(q, 1.6); v = bp[disc]; out["skew of band"] = ((v - v.mean()) ** 3).mean() / v.std() ** 3; out["kurtosis of band"] = ((v - v.mean()) ** 4).mean() / v.std() ** 4
    return out


def one(path):
    p = np.asarray(Image.open(path).convert("L"), float); n = p.shape[0]; w = ndimage.gaussian_filter(p, 4.0); c = slice(n // 2 - 30, n // 2 + 30); far = w[c, c]; # middle of the darkest place near the centre
    dark = ndimage.gaussian_filter(p, 12.0)[c, c]; iy, ix = np.unravel_index(np.argmin(dark), dark.shape); y, x = iy + n // 2 - 30, ix + n // 2 - 30; h = 24; q = p[y - h:y + h, x - h:x + h]; g = np.hypot(*np.mgrid[-h:h, -h:h]); disc = g <= R0
    q = q - ndimage.gaussian_filter(q, 8.0) if os.environ.get("FLAT", "1") == "1" else q; z = normal(q); real = numbers(z, disc); F = np.abs(np.fft.fft2(z * 1.0)); rng = np.random.default_rng(abs(hash(os.path.basename(path))) % 2 ** 32); sur = []
    for _ in range(40):
        a = np.fft.ifft2(F * np.exp(1j * np.angle(np.fft.fft2(rng.standard_normal(z.shape))))).real; sur.append(numbers(normal(a), disc))
    k = list(real); s = np.array([[v[i] for i in k] for v in sur]); return k, np.array([real[i] for i in k]), s.mean(0), s.std(0), float(p[y - 12:y + 12, x - 12:x + 12].mean()), float((p[y - 12:y + 12, x - 12:x + 12] < 8).mean())


def main():
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        res = {}
        for a in sys.argv[1:]: n, f = a.split("=", 1); res[n] = pool.map(one, [x for x in sorted(glob.glob(f)) if not any(k in x for k in LEAVE)], chunksize=2)
    ks = res[list(res)[0]][0][0]; print(f"{'less surrogate, in its spreads':30s}" + "".join(f"{n[:12]:>22s}" for n in res))
    for j, k in enumerate(ks): print(f"{k:30s}" + "".join(f"{np.mean([(r[1][j] - r[2][j]) / r[3][j] for r in g]):+12.2f} ({np.std([(r[1][j] - r[2][j]) / r[3][j] for r in g], ddof=1) / len(g) ** .5:.2f})   " for g in res.values()))
    print(f"{'itself':30s}"); [print(f"{k:30s}" + "".join(f"{np.mean([r[1][j] for r in g]):12.3f} ({np.std([r[1][j] for r in g], ddof=1):.3f})  " for g in res.values())) for j, k in enumerate(ks)]
    print("grey, black share:", {n: (round(np.mean([r[4] for r in g]), 1), round(np.mean([r[5] for r in g]), 2)) for n, g in res.items()})


if __name__ == "__main__": main()
