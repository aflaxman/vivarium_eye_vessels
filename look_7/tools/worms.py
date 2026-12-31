"""worms.py NAME=PATTERN ... : is the noise of the dark middle a mere filtered noise? A square of 44 pixels (.44 mm) in the middle of the dark middle of every picture; its local order (coherence of the structure tensor over 1.5 pixels), the length of its bright grains (steerable second derivatives, 1.2 pixels), the skew and kurtosis of a band-pass,
against 20 surrogates with the same greys and the same spectrum but phases at random (IAAFT). z = (picture - mean of the surrogates) / their spread; the mean z of a family over its pictures, with its standard error: 0 for a filtered noise with one grey curve, above for a filter that follows lines."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
UP = shape.UP; UM = shape.UM; AGAIN = ("good062", "good074", "good077", "good053", "good068"); N = 44


def numbers(p):
    p = p - p.mean(); g = [nd.gaussian_filter(p, .7, order=o) for o in ((0, 1), (1, 0))]; J = [nd.gaussian_filter(a * b, 1.5) for a, b in ((g[0], g[0]), (g[1], g[1]), (g[0], g[1]))]; c = np.sqrt((J[0] - J[1]) ** 2 + 4 * J[2] ** 2) / (J[0] + J[1] + 1e-9)
    H = [nd.gaussian_filter(p, 1.2, order=o) for o in ((0, 2), (2, 0), (1, 1))]; d = np.sqrt((H[0] - H[1]) ** 2 / 4 + H[2] ** 2); m = (H[0] + H[1]) / 2; l1, l2 = m - d, m + d; line = np.maximum(-l1, 0) - abs(l2); b = nd.gaussian_filter(p, .8) - nd.gaussian_filter(p, 2.0); s = b.std()
    line3 = [nd.gaussian_filter(p, 1.0, order=o) for o in ((0, 2), (2, 0), (1, 1))]
    return dict(coherence=c.mean(), coherence90=np.quantile(c, .9), lines=np.maximum(line, 0).mean() / p.std(), skew=((b / s) ** 3).mean(), kurtosis=((b / s) ** 4).mean() - 3)


def surrogate(p, rng, rounds=60):
    srt = np.sort(p.ravel()); A = abs(np.fft.fft2(p)); x = rng.permutation(p.ravel()).reshape(p.shape)
    for _ in range(rounds): F = np.fft.fft2(x); y = np.fft.ifft2(A * np.exp(1j * np.angle(F))).real; x = np.empty(p.size); x[np.argsort(y.ravel())] = srt; x = x.reshape(p.shape)
    return x


def one(f):
    b = np.asarray(Image.open(f).convert("L"), float); a = nd.zoom(b, UP, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(a, 0.6)); dark = shape.middle_of(k); inn = (nd.distance_transform_edt(dark) * UM)[::UP, ::UP]; best = None
    ok = nd.uniform_filter((inn > 60).astype(float), N)[N // 2:-N // 2, N // 2:-N // 2]; y, x = np.unravel_index(ok.argmax(), ok.shape)
    if ok.max() < .97: return None
    p = b[y:y + N, x:x + N]; w = nd.gaussian_filter(p, 8); p = np.maximum(p - w + p.mean(), 0) if False else p; rng = np.random.default_rng(abs(hash(os.path.basename(f))) % 2**32); o = numbers(p); s = [numbers(surrogate(p, rng)) for _ in range(20)]
    return {k: ((o[k] - np.mean([v[k] for v in s])) / (np.std([v[k] for v in s]) + 1e-12), o[k], np.mean([v[k] for v in s])) for k in o}


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]:
            n, p = a.split("=", 1); fs = [f for f in sorted(glob.glob(p)) if not any(k in f for k in AGAIN)]; got = [r for r in pool.map(one, fs, chunksize=4) if r]; print(n, len(got), "pictures")
            for k in got[0]: z = np.array([r[k] for r in got]); print(f"   {k:12s} z {z[:, 0].mean():+.2f} +- {z[:, 0].std() / np.sqrt(len(z)):.2f}   picture {np.median(z[:, 1]):.3f}   surrogates {np.median(z[:, 2]):.3f}")
