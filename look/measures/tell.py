"""What tells the simulated from the real, asked of numbers: a wavelet scattering of patches (oriented
filters at five widths, their modulus, the same filters on that, averaged over the patch; by the turn
between the two filters, not by direction), a linear rule with shrinkage, left out by whole picture.
    python tell.py REAL=... SIM=...   prints how well held-out pictures are told apart and by what
    options: patch=96"""
import json, sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, grey, reference, PICTURES
J, L = 5, 8
WAVE = [3.0, 4.2, 6.0, 9.0, 14.0]  # px, the length of a wave


def bank(n):
    f = np.fft.fftfreq(n)
    fy, fx = np.meshgrid(f, f, indexing="ij")
    out = []
    for w in WAVE:
        k0 = 1.0 / w
        for l in range(L):
            a = np.pi * l / L
            u, v = fx * np.cos(a) + fy * np.sin(a), -fx * np.sin(a) + fy * np.cos(a)
            g = np.exp(-((u - k0) ** 2) / (2 * (k0 * 0.30) ** 2) - v**2 / (2 * (k0 * 0.30) ** 2))
            g -= g[0, 0] * np.exp(-(u**2 + v**2) / (2 * (k0 * 0.30) ** 2))
            out.append(g)
    return np.array(out)


BANK = {}


def maps(p):
    n = p.shape[0]
    if n not in BANK:
        BANK[n] = bank(n)
    F = np.fft.fft2(p)
    first = np.abs(np.fft.ifft2(F[None] * BANK[n])).reshape(J, L, n, n)
    second = {}
    for j in range(J - 1):
        G = np.fft.fft2(first[j])
        for j2 in range(j + 1, J):
            r = np.abs(np.fft.ifft2(G[:, None] * BANK[n].reshape(J, L, n, n)[j2][None]))
            for t in range(L // 2 + 1):
                second[j, j2, t] = np.mean([r[l, (l + s) % L] for l in range(L) for s in {t, -t % L}], axis=0)
    return first, second


NAMES = [f"power {w}" for w in WAVE] + [f"one way {w}" for w in WAVE] + [f"uneven {w}" for w in WAVE]


def features(p, patch, ok=None):
    first, second = maps(p)
    n = p.shape[0]
    step = patch // 2
    rows = []
    keys = sorted(second)
    names = NAMES + [f"{WAVE[a]} by {WAVE[b]} turn {t * 180 // L}" for a, b, t in keys]
    for i in range(0, n - patch + 1, step):
        for j in range(0, n - patch + 1, step):
            q = (slice(i, i + patch), slice(j, j + patch))
            if ok is not None and ok[q].mean() < 0.55:
                continue
            m = first[(slice(None), slice(None), *q)]
            mean = m.mean(axis=(2, 3))  # J, L
            power = mean.mean(axis=1)
            way = np.abs((mean * np.exp(2j * np.pi * np.arange(L) / L)).sum(axis=1)) / mean.sum(axis=1)
            spread = m.std(axis=(2, 3)).mean(axis=1) / power
            two = [second[k][q].mean() / power[k[0]] for k in keys]
            rows.append([*np.log(power), *way, *spread, *np.log(two)])
    return np.array(rows), names


def rule(X, y, lam=0.5):
    m0, m1 = X[y == 0].mean(axis=0), X[y == 1].mean(axis=0)
    S = 0.5 * (np.cov(X[y == 0].T) + np.cov(X[y == 1].T))
    S = (1 - lam) * S + lam * np.diag(np.diag(S)) + 1e-6 * np.eye(len(S))
    w = np.linalg.solve(S, m1 - m0)
    return w, -0.5 * w @ (m0 + m1)


def load(path, barred=None):
    raw = grey(path)
    return at_the_tissue(raw, reference).astype(float) / 255.0


if __name__ == "__main__":
    patch = int(next((a[6:] for a in sys.argv[1:] if a.startswith("patch=")), 96))
    sims = [a.split("=", 1) for a in sys.argv[1:] if not a.startswith("patch=")]
    data = {}
    for n in ("sacconi", "singer", "terheyden", "zheng"):
        path, barred = PICTURES[n]
        ok = np.ones((300, 300), bool)
        if barred is not None:
            x0, y0, x1, y1 = barred; ok[y0:y1, x0:x1] = False
        data[n] = (1, *features(load(str(path)), patch, ok))
    for n, path in sims:
        data[n] = (0, *features(load(path), patch))
    names = data["sacconi"][2]
    hit, told = [], {}
    for out in data:
        X = np.concatenate([data[n][1] for n in data if n != out]); y = np.concatenate([[data[n][0]] * len(data[n][1]) for n in data if n != out])
        mu, sd = X.mean(axis=0), X.std(axis=0) + 1e-9
        w, b = rule((X - mu) / sd, y)
        s = (data[out][1] - mu) / sd @ w + b
        told[out] = ((s > 0) == data[out][0]).mean()
        hit.append((data[out][0], told[out], s.mean()))
    print("share of patches of a held-out picture that are told rightly, and the mean of the score (above 0: real)")
    for n, h in zip(data, hit):
        print(f"  {n:12s} {'real' if h[0] else 'sim ':5s}{h[1]:6.2f}{h[2]:8.2f}")
    X = np.concatenate([d[1] for d in data.values()]); y = np.concatenate([[d[0]] * len(d[1]) for d in data.values()])
    # by picture: how far apart the means are, in spreads between pictures
    M = np.array([d[1].mean(axis=0) for d in data.values()]); t = np.array([d[0] for d in data.values()])
    a, b = M[t == 1], M[t == 0]
    gap = (b.mean(axis=0) - a.mean(axis=0)) / np.sqrt(0.5 * (a.var(axis=0, ddof=1) + b.var(axis=0, ddof=1)) + 1e-12)
    order = np.argsort(-np.abs(gap))
    print("the numbers that lie farthest apart between pictures (simulated less real, in spreads between pictures; their means)")
    for k in order[:28]:
        print(f"  {names[k]:28s}{gap[k]:7.2f}   real {a.mean(axis=0)[k]:8.3f}  sim {b.mean(axis=0)[k]:8.3f}")
