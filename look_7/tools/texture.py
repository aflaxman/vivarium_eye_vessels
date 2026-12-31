"""texture.py : the texture statistics of Portilla and Simoncelli (2000) of the outer field of pictures, for finding out in which of them two families differ.
stats(picture) -> (names, values): mean over the four corner pieces of 96 by 96 pixels (0.96 mm), from an FFT steerable pyramid of 4 scales and 4 orientations; the greys are taken as they are.
As a program: texture.py REAL=PATTERN NAME=PATTERN ... : for every family the statistics that lie farthest from the first family, in spreads between its pictures."""
import glob, os, sys
import numpy as np
from PIL import Image
from multiprocessing import Pool
SC, OR, NA = 4, 4, 7
AGAIN = ("good062", "good074", "good077", "good053", "good068")


def pyramid(im):
    """-> highpass, bands[scale][orientation] (complex, full size of that scale), lowpass by scale."""
    n = im.shape[0]; f = np.fft.fftshift(np.fft.fft2(im)); out, lows = [], []
    def grid(n): r = np.arange(n) - n // 2; y, x = np.meshgrid(r, r, indexing="ij"); rho = np.hypot(y, x) / (n / 2); return np.log2(np.maximum(rho, 1e-9)), np.arctan2(y, x)
    lr, th = grid(n); lo0 = np.where(lr <= -1, 1.0, np.where(lr >= 0, 0.0, np.cos(np.pi / 2 * (lr + 1)))); hi0 = np.sqrt(np.clip(1 - lo0 ** 2, 0, 1)); high = np.real(np.fft.ifft2(np.fft.ifftshift(f * hi0))); f = f * lo0
    c = 2 ** (OR - 1) * np.math.factorial(OR - 1) / np.sqrt(OR * np.math.factorial(2 * (OR - 1))) if hasattr(np, "math") else 2 ** (OR - 1) * 6 / np.sqrt(OR * 720)
    for s in range(SC):
        m = f.shape[0]; lr, th = grid(m); hp = np.where(lr >= -1, 1.0, np.where(lr <= -2, 0.0, np.cos(np.pi / 2 * (lr + 1)))); lp = np.sqrt(np.clip(1 - hp ** 2, 0, 1)); bands = []
        for o in range(OR):
            d = (th - np.pi * o / OR + np.pi) % (2 * np.pi) - np.pi; g = c * np.cos(d) ** (OR - 1) * (np.abs(d) < np.pi / 2) * 2; bands.append(np.fft.ifft2(np.fft.ifftshift(f * hp * g * (-1j) ** (OR - 1))))
        out.append(bands); f = f * lp; q = m // 4; f = f[q:m - q, q:m - q] / 4; lows.append(np.real(np.fft.ifft2(np.fft.ifftshift(f))))
    return high, out, lows


def acorr(a, k):
    a = a - a.mean(); v = np.real(np.fft.ifft2(np.abs(np.fft.fft2(a)) ** 2)) / a.size; v = np.fft.fftshift(v); c = a.shape[0] // 2; return v[c - k:c + k + 1, c - k:c + k + 1]


def up(a): f = np.fft.fftshift(np.fft.fft2(a)); n = a.shape[0]; g = np.zeros((2 * n, 2 * n), complex); g[n // 2:n // 2 + n, n // 2:n // 2 + n] = f; return np.fft.ifft2(np.fft.ifftshift(g)) * 4


def piece_stats(p):
    N, V = [], []
    def add(n, v): N.append(n); V.append(float(v))
    p = p.astype(float); sd = p.std(); z = (p - p.mean()) / sd; add("grey mean", p.mean()); add("grey sd", sd); add("grey skew", (z ** 3).mean()); add("grey kurt", (z ** 4).mean())
    for q in (5, 25, 50, 75, 95, 99): add(f"grey {q}%", np.percentile(p, q))
    high, bands, lows = pyramid(z); add("finest energy", high.var()); mags = [[np.abs(b) for b in s] for s in bands]
    for s in range(SC):
        um = 20 * 2 ** s
        l = lows[s]; e = (l - l.mean()) / l.std(); add(f"low {2 * um}um sd", l.std()); add(f"low {2 * um}um skew", (e ** 3).mean()); add(f"low {2 * um}um kurt", (e ** 4).mean())
        k = 3 if l.shape[0] >= 24 else 2; a = acorr(l, k) / l.var()
        for dy in range(0, k + 1):
            for dx in range(-k, k + 1):
                if (dy, dx) > (0, 0): add(f"low {2 * um}um autocorr {dy},{dx}", a[k + dy, k + dx])
        M = np.array([m.ravel() for m in mags[s]]); mu = M.mean(1); C = np.cov(M)
        for o in range(OR):
            add(f"band {um}um o{o} mean mag", mu[o]); add(f"band {um}um o{o} mag cv", M[o].std() / mu[o]); a = acorr(mags[s][o], 3) / mags[s][o].var()
            for dy in range(0, 4):
                for dx in range(-3, 4):
                    if (dy, dx) > (0, 0): add(f"band {um}um o{o} mag autocorr {dy},{dx}", a[3 + dy, 3 + dx])
            for o2 in range(o): add(f"band {um}um mag corr o{o} o{o2}", C[o, o2] / np.sqrt(C[o, o] * C[o2, o2]))
        if s + 1 < SC:
            for o2 in range(OR):
                par = up(bands[s + 1][o2]); pm = np.abs(par); dbl = par ** 2 / np.maximum(pm, 1e-9)
                for o in range(OR):
                    add(f"band {um}um o{o} mag corr parent o{o2}", np.corrcoef(mags[s][o].ravel(), pm.ravel())[0, 1]); r = np.real(bands[s][o]).ravel(); add(f"band {um}um o{o} phase parent o{o2} re", (r * np.real(dbl).ravel()).mean() / (r.std() * np.real(dbl).std())); add(f"band {um}um o{o} phase parent o{o2} im", (r * np.imag(dbl).ravel()).mean() / (r.std() * np.imag(dbl).std()))
    return N, V


def one(path):
    a = np.asarray(Image.open(path).convert("L")); got = []
    for r, c in ((4, 4), (4, 200), (200, 4), (200, 200)): n, v = piece_stats(a[r:r + 96, c:c + 96]); got.append(v)
    return n, np.array(got)


def family(pattern, jobs=3):
    files = [f for f in sorted(glob.glob(pattern)) if not any(k in f for k in AGAIN)]
    with Pool(jobs, initializer=os.setsid) as pool: r = pool.map(one, files, chunksize=4)
    return r[0][0], np.array([x[1] for x in r]), files


def main():
    fam = {}
    for a in sys.argv[1:]: n, _, p = a.partition("="); names, v, f = family(p); fam[n] = v.mean(1)
    first = next(iter(fam)); R = fam[first]; mu, sd = R.mean(0), R.std(0, ddof=1); names = np.array(names)
    for n, v in fam.items():
        if n == first: continue
        d = (v.mean(0) - mu) / sd; order = np.argsort(-np.abs(d)); print(f"== {n}: {len(v)} pictures; rms of all {np.sqrt((d ** 2).mean()):.2f} spreads; share beyond 1: {(abs(d) > 1).mean():.2f}, beyond 2: {(abs(d) > 2).mean():.2f}")
        for i in order[:45]: print(f"   {d[i]:+5.1f}  {names[i]:44s} {mu[i]:8.3f} -> {v[:, i].mean():8.3f}")


if __name__ == "__main__": main()
