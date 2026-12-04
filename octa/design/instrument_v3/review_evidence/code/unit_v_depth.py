"""Reviewer's check of the construction of 3.7 (unit V with a correlation along depth) against the
numbers that the text quotes from the raw-volume check (1.96, 1.72, 1.56 for the Weibull law at 0.60,
8 looks seen, 0 / 11 / 18 um along depth). Reads nothing; a Monte Carlo with a fixed seed."""
import math
import numpy as np
from scipy.special import gamma, ndtr
from scipy.optimize import brentq

def weibull_k(c):
    return brentq(lambda k: gamma(1 + 2 / k) / gamma(1 + 1 / k) ** 2 - 1 - c * c, 0.2, 50)

def q_weibull(u, c):
    k = weibull_k(c)
    return (-np.log1p(-u)) ** (1 / k) / gamma(1 + 1 / k)

def q_lognormal_z(z_of_u, c):
    sd = math.sqrt(math.log(1 + c * c))
    return np.exp(sd * z_of_u - sd * sd / 2)

def smooth(e, fwhm_um, cell=5.0):
    if fwhm_um <= 0:
        return e
    sigma = fwhm_um / 2.3548200450309493 / cell
    half = int(math.ceil(4 * sigma))
    x = np.arange(-half, half + 1)
    w = np.exp(-0.5 * (x / sigma) ** 2)
    w /= math.sqrt((w ** 2).sum())
    out = np.zeros_like(e)
    for i, wi in zip(x, w):
        out += wi * np.roll(e, i, axis=1)   # periodic: the columns are padded below, so no wrap matters
    return out

def unit_v(c, law, rule, looks_max, depth_um, n_cols=200000, seed=7009):
    p = 1 + 5 / 60 if rule == "plus_one" else 1.0
    n_cells = int(math.ceil(looks_max / p)) + 1
    pad = 40
    rng = np.random.default_rng(seed)
    e = rng.standard_normal((n_cols, n_cells + 2 * pad))
    z = smooth(e, depth_um)[:, pad:pad + n_cells]
    best = np.zeros(n_cols)
    for j in range(n_cells):
        n_j = min(p, max(0.0, looks_max - j * p))
        if n_j <= 0:
            continue
        u = np.clip(ndtr(z[:, j]) ** (1 / n_j), 1e-300, 1 - 1e-16)
        if law == "weibull":
            xi = q_weibull(u, c)
        else:
            from scipy.special import ndtri
            xi = q_lognormal_z(ndtri(u), c)
        best = np.maximum(best, xi)
    return best.mean()

if __name__ == "__main__":
    for law, c in (("weibull", 0.60), ("lognormal", 0.45)):
        for rule in ("plus_one", "at_least_one"):
            row = [unit_v(c, law, rule, 8, d) for d in (0, 11, 15.7, 18, 18.8)]
            print(law, c, rule, " depth 0 / 11 / 15.7 / 18 / 18.8 um:", " ".join("%.3f" % v for v in row))
