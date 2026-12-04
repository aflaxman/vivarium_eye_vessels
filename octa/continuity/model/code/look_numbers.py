"""Numbers of one look and of the largest of several, under the specification's law and the estimate's
(for the text of the closing account): mean, CV, share under half and under a third of the mean of the
largest of n looks; what merging two volumes and the smoothing of 3.8 leave of a pixel-wise fluctuation."""
import sys
from pathlib import Path

import numpy as np
from scipy.special import ndtri

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainm as cmx

rng = np.random.default_rng(5)
u = rng.random(2_000_000)


def lognormal(cv):
    sd = np.sqrt(np.log(1 + cv * cv))
    return lambda q: np.exp(sd * ndtri(np.clip(q, 1e-12, 1 - 1e-12)) - sd * sd / 2)


laws = {"log-normal 0.45": lognormal(0.45), "log-normal 0.30": lognormal(0.30), "estimate 0.60, one pair": cmx.LookLaw(0.60, 1).quantile, "estimate 0.35, three pairs": cmx.LookLaw(0.35, 3).quantile}
for name, q in laws.items():
    g8 = q(u ** (1 / 8.0)).mean()
    for n in (1.0, 1.3, 2.0, 2.3, 2.4, 3.0, 4.0, 8.0):
        x = q(u ** (1 / n))
        m = x.mean()
        print(f"{name}: largest of {n:g} looks: mean {m:.3f} ({m / g8:.3f} of 8 looks), CV {x.std() / m:.3f}, under half its mean {np.mean(x < 0.5 * m):.4f}, under a third {np.mean(x < m / 3):.4f}")
for sigma in (0.5, 0.55, 0.58):
    w = np.exp(-0.5 * (np.arange(-3, 4) / sigma) ** 2)
    w /= w.sum()
    one = float(np.sqrt((w**2).sum()))
    r1 = float((w[:-1] * w[1:]).sum() / (w**2).sum())
    print(f"smoothing with {sigma} px: SD of a pixel-wise fluctuation x {one:.3f} along one axis, x {one * one:.3f} in the plane; correlation of neighbours {r1:.3f}; centre weight {w[3]:.3f}")
