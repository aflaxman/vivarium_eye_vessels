"""The reference column of 3.7 under the Weibull law at 0.60, P 1, 8 looks, plus_one, with 0, 11
and 18 um along depth: does my reading of the construction give the 1.96, 1.72, 1.56 that the
text quotes from the model volumes of the raw-volume check?"""
import math, numpy as np
from scipy.special import ndtr, gamma
from scipy.optimize import brentq
from vivarium_eye_vessels.octa import acquire as A
c, looks_max, p = 0.60, 8.0, 1 + 5 / 60
k = brentq(lambda k: gamma(1 + 2 / k) / gamma(1 + 1 / k) ** 2 - 1 - c * c, 0.2, 200)
n = []
j = 0
while looks_max - j * p > 0:
    n.append(min(p, looks_max - j * p)); j += 1
n = np.array(n)
for depth_um in (0.0, 11.0, 18.0):
    w = A._depth_weights(depth_um); reach = len(w) // 2
    rng = np.random.default_rng(np.random.SeedSequence([0, 7009]))
    z = rng.standard_normal((len(n) + 2 * reach, 200_000))
    zs = np.stack([(w[:, None] * z[i:i + 2 * reach + 1]).sum(axis=0) for i in range(len(n))])
    u = np.clip(np.clip(ndtr(zs), 1e-300, 1.0) ** (1.0 / n[:, None]), 1e-300, 1 - 1e-16)
    xi = (-np.log1p(-u)) ** (1 / k) / gamma(1 + 1 / k)
    for rule, nn in (("plus_one", n),):
        print(f"weibull 0.60, P 1, 8 looks, {depth_um:4.1f} um along depth: unit V {xi.max(axis=0).mean():.4f}")
