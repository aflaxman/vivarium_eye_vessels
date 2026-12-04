"""X15: three small checks by arithmetic and simulation.

(a) T-R1: the coverage rule cov = clip(r - d + 0.5, 0, 1) of 3.2 against the true area 2 r L, for radii
    below and above half a fine pixel, at several places within a fine pixel and several angles.
(b) T-A12: how exactly can mean, SD and share of zeros of the zone noise be read from one empty field?
(c) The randomiser's `speckle` setting moves the plateau of wide vessels (plateau_gain is computed from the
    preset alone): spread of the plateau between scans.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_attack as ch

print("(a) coverage of a long straight vessel over the true 2 r L, by radius in fine pixels (least and greatest over 16 places and 3 angles)")
n = 400
yy, xx = np.indices((n, n)) + 0.5
for r in (0.2, 0.3, 0.43, 0.5, 0.69, 0.81, 1.5, 4.0):
    ratios = []
    for angle in (0.0, 30.0, 45.0):
        th = np.radians(angle)
        for off in np.linspace(0, 1, 16, endpoint=False):
            # distance to the infinite line through (200 + off, 200) with direction th
            d = np.abs((xx - 200.0 - off) * np.sin(th) - (yy - 200.0) * np.cos(th))
            cov = np.clip(r - d + 0.5, 0.0, 1.0)
            inner = cov[100:300, 100:300]
            length = 200.0 / max(abs(np.cos(th)), abs(np.sin(th)))  # length of the line inside the window
            ratios.append(inner.sum() / (2 * r * length))
    print(f"   r = {r:4.2f} fine px: {min(ratios):.3f} to {max(ratios):.3f}  (at T6 one fine px is 4.69 um: lumen {2 * r * 4.69:.1f} um; at A3 2.47 um: {2 * r * 2.47:.1f} um)")

print("(b) one empty field of 304 x 304, A3 inner zone in tissue (Laplace, scale 0.0381, K 6.6, correlation 0.6 px), 200 fields")
P = 304
k = np.full((P, P), 1.91 + 0.046 * 102.0)
stats = []
for seed in range(200):
    u = ch.zone_field((P, P), 0.6, 0.6, np.random.default_rng(seed))
    x = ch.zone_noise(u, "laplace", 0.0381, 0.0, k)
    stats.append((x.mean(), x.std(), (x == 0).mean()))
stats = np.array(stats)
for name, col in (("mean", 0), ("SD", 1), ("share of zeros", 2)):
    v = stats[:, col]
    print(f"   {name:15s} {v.mean():.5f}, SD between fields {v.std():.5f} = {100 * v.std() / v.mean():.1f} % of it; fields further than 3 % from the mean: {int((np.abs(v / v.mean() - 1) > 0.03).sum())} of 200")
print("   the same in the pit (K 1.91):")
k = np.full((P, P), 1.91)
stats = np.array([(lambda x: (x.mean(), x.std(), (x == 0).mean()))(ch.zone_noise(ch.zone_field((P, P), 0.6, 0.6, np.random.default_rng(s)), "laplace", 0.0381, 0.0, k)) for s in range(200)])
for name, col in (("mean", 0), ("SD", 1), ("share of zeros", 2)):
    v = stats[:, col]
    print(f"   {name:15s} {v.mean():.5f}, SD between fields {100 * v.std() / v.mean():.1f} %; outside 3 %: {int((np.abs(v / v.mean() - 1) > 0.03).sum())} of 200")
theory = 0.5 ** 1.91
print(f"   share of zeros by the law: 0.5^K = {theory:.4f} (K 1.91), {0.5 ** 6.602:.4f} (K 6.6)")

print("(c) plateau of wide vessels (largest of 8 cells) against the `speckle` setting, log-normal with SD of the logarithm 0.10")
rng = np.random.default_rng(0)
setting = np.exp(0.10 * rng.standard_normal(4000))
gains = np.array([ch.plateau_gain(0.45 * s) for s in np.quantile(setting, np.linspace(0.005, 0.995, 100))])
print(f"   plateau_gain at speckle setting 0.82, 1.0, 1.22: {ch.plateau_gain(0.45 * 0.82):.3f}, {ch.plateau_gain(0.45):.3f}, {ch.plateau_gain(0.45 * 1.22):.3f}")
print(f"   SD of the logarithm of the plateau from the speckle setting alone: {np.std(np.log(gains)):.4f}; with display_gain (0.05) together: {np.hypot(np.std(np.log(gains)), 0.05):.4f}")
print("   real, SD of the logarithm of the plateau between pictures (export designer, quoted in 5.3): 0.034 ROSE-1, 0.063 AROMA, 0.013 OCTAGON")
