"""The Weibull law of one look, built from the text of 3.7 alone, and the table of gains."""
import math, time
import numpy as np
from scipy.special import gamma
from scipy.optimize import brentq

def shape_for(cv):
    f = lambda k: gamma(1 + 2 / k) / gamma(1 + 1 / k) ** 2 - 1 - cv * cv
    return brentq(f, 0.2, 200.0, xtol=1e-14)

def q_one(u, k):
    return (-np.log1p(-u)) ** (1 / k) / gamma(1 + 1 / k)

def table(c, P):
    k = shape_for(c * math.sqrt(P))
    if P == 1:
        return k, None, None
    M = 1024 if P == 2 else 128
    i = np.arange(M)
    u = (1 - np.cos(np.pi * (i + 0.5) / M)) / 2
    w = np.pi * np.sin(np.pi * (i + 0.5) / M) / (2 * M)
    q = q_one(u, k)
    if P == 2:
        v = ((q[:, None] + q[None, :]) / 2).ravel()
        ww = (w[:, None] * w[None, :]).ravel()
    else:
        v = ((q[:, None, None] + q[None, :, None] + q[None, None, :]) / 3).ravel()
        ww = (w[:, None, None] * w[None, :, None] * w[None, None, :]).ravel()
    order = np.argsort(v, kind="stable")
    v, ww = v[order], ww[order]
    W = np.cumsum(ww) / ww.sum()
    cdf = W - 0.5 * ww / ww.sum()
    return k, cdf, v

def Q(u, c, P, tab):
    k, cdf, v = tab
    if P == 1:
        return q_one(u, k)
    return np.interp(u, cdf, v)

def looks_gain(c, n, P):
    tab = table(c, P)
    u = (np.arange(200001) + 0.5) / 200001
    return float(np.mean(Q(u ** (1.0 / n), c, P, tab)))

for c, P in ((0.60, 1), (0.35, 3), (0.35, 2), (0.30, 3)):
    t = time.time()
    tab = table(c, P)
    u = (np.arange(200001) + 0.5) / 200001
    one = Q(u, c, P, tab)
    print(f"weibull c={c} P={P}: k={tab[0]:.4f} mean {one.mean():.5f} cv {one.std() / one.mean():.5f}",
          [round(float(np.mean(Q(u ** (1.0 / n), c, P, tab))), 4) for n in (1, 1.3, 2, 2.3, 4, 8, 12)],
          f"{time.time() - t:.1f}s", "table", None if tab[1] is None else (len(tab[1]), tab[1][0], 1 - tab[1][-1], tab[2][-1]))
