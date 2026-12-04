"""My own Monte Carlo of the amplitude-decorrelation estimate of one voxel, to see where "CV 0.60 for one pair
and four independent bands" stands: how the CV depends on the number of independent bands, on the share of
static signal in the voxel, and on the pairs of repeats. Written without the model part's code.

Voxel in band m at scan i: field = S_m + R_im, S static (the same in both scans), R the moving cells (new in
each scan); complex Gaussian; powers 1 and p. One pair: D = 1 - mean over bands of 2 A1 A2 / (A1^2 + A2^2).
N scans give N - 1 pairs of neighbours, which share a scan (so they are not independent); the model part's
law takes them as independent.
    python mc_check.py -> out/mc_check.json
"""
import json
from pathlib import Path
import numpy as np
rng = np.random.default_rng(2026)
def cn(power, shape):
    return np.sqrt(power / 2.0) * (rng.standard_normal(shape) + 1j * rng.standard_normal(shape))
def estimate(p, bands, scans, n=200000, independent_pairs=False):
    s = cn(1.0, (n, bands)) if np.isfinite(p) else np.zeros((n, bands))
    power = p if np.isfinite(p) else 1.0
    d = np.zeros(n)
    if independent_pairs:
        for _ in range(scans - 1):
            a1, a2 = np.abs(s + cn(power, (n, bands))), np.abs(s + cn(power, (n, bands)))
            d += 1.0 - (2 * a1 * a2 / (a1 * a1 + a2 * a2)).mean(axis=1)
    else:
        a = [np.abs(s + cn(power, (n, bands))) for _ in range(scans)]
        for i in range(scans - 1):
            d += 1.0 - (2 * a[i] * a[i + 1] / (a[i] ** 2 + a[i + 1] ** 2)).mean(axis=1)
    x = d / d.mean()
    return {"cv": float(x.std()), "under_half": float((x < 0.5).mean()), "under_third": float((x < 1 / 3).mean()), "skewness": float(((x - 1) ** 3).mean() / x.std() ** 3)}
out = {}
print("one pair (two scans): CV of the estimate by independent bands and by the power of the moving cells over the static power")
for p in (0.5, 2.0, np.inf):
    row = {}
    for bands in (1, 2, 3, 4, 5, 6, 8, 11):
        row[bands] = estimate(p, bands, 2)
    out[f"p{p}_scans2"] = row
    print(f"  p {p}:", "  ".join(f"{b} bands {r['cv']:.3f}" for b, r in row.items()))
print("four scans (three pairs that share scans, as a device takes them) against three independent pairs:")
for p in (0.5, np.inf):
    for bands in (1, 4, 6):
        a = estimate(p, bands, 4); b = estimate(p, bands, 4, independent_pairs=True)
        out[f"p{p}_bands{bands}_scans4"] = {"sharing_scans": a, "independent_pairs": b}
        print(f"  p {p}, {bands} bands: CV {a['cv']:.3f} (pairs share scans), {b['cv']:.3f} (independent pairs); under half {a['under_half']:.3f} / {b['under_half']:.3f}")
(Path(__file__).resolve().parent.parent / "out" / "mc_check.json").write_text(json.dumps(out, indent=1, default=float))
