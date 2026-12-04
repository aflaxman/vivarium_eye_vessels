"""Monte Carlo: the distribution of the decorrelation estimate of one voxel of a capillary (one pair of
repeats, M spectral bands with independent speckle), against a log-normal and a gamma law of the same mean
and CV. Which family has the estimate's low values?

Voxel: static tissue of power 1 and moving cells of power p at both times (p = 0.5: the capillary of the
chain, signal 0.75 of saturation). D = 1 - mean over the bands of 2 A1 A2 / (A1^2 + A2^2).
"""
import json
import sys

import numpy as np
from scipy.stats import gamma, lognorm

rng = np.random.default_rng(11)


def cn(power, shape):
    return np.sqrt(power / 2.0) * (rng.standard_normal(shape) + 1j * rng.standard_normal(shape))


out = {}
for p in (0.5, 4.0):
    for bands in (3, 4, 5, 6, 11):
        for pairs in (1, 3):
            n = 300000
            d = np.zeros(n)
            for _ in range(pairs):
                s = cn(1.0, (n, bands))
                a1, a2 = np.abs(s + cn(p, (n, bands))), np.abs(s + cn(p, (n, bands)))
                d += 1.0 - (2 * a1 * a2 / (a1 * a1 + a2 * a2)).mean(axis=1)
            x = d / d.mean()
            cv = float(x.std())
            sd = np.sqrt(np.log(1 + cv * cv))
            ln = lognorm(sd, scale=np.exp(-sd * sd / 2))
            ga = gamma(1 / cv**2, scale=cv**2)
            row = {"cv": cv}
            for name, level in (("under_0.33", 0.33), ("under_0.5", 0.5), ("above_1.5", 1.5), ("above_2", 2.0)):
                emp = float((x < level).mean()) if name.startswith("under") else float((x > level).mean())
                row[name] = {"estimate": emp, "log_normal": float(ln.cdf(level) if name.startswith("under") else ln.sf(level)), "gamma": float(ga.cdf(level) if name.startswith("under") else ga.sf(level))}
            row["skewness"] = {"estimate": float(((x - 1) ** 3).mean() / cv**3), "log_normal": float((np.exp(sd * sd) + 2) * np.sqrt(np.exp(sd * sd) - 1)), "gamma": 2 * cv}
            out[f"p{p:g}_bands{bands}_pairs{pairs}"] = row
            print(f"p {p:g}, {bands} bands, {pairs} pair(s): CV {cv:.3f}; under half {row['under_0.5']['estimate']:.4f} (log-normal {row['under_0.5']['log_normal']:.4f}, gamma {row['under_0.5']['gamma']:.4f}); under a third {row['under_0.33']['estimate']:.5f} ({row['under_0.33']['log_normal']:.5f}, {row['under_0.33']['gamma']:.5f}); above twice {row['above_2']['estimate']:.4f} ({row['above_2']['log_normal']:.4f}, {row['above_2']['gamma']:.4f}); skewness {row['skewness']['estimate']:.2f} ({row['skewness']['log_normal']:.2f}, {row['skewness']['gamma']:.2f})")
json.dump(out, open(sys.argv[1], "w"), indent=1)
