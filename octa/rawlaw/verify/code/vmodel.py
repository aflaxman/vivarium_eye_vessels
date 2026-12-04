"""Step 2 (e): would the colleague's measures tell the instrument model's own laws apart?

Volumes are built by the model's laws alone (instrument_spec.md 3.2 and 3.7; model_answer.md I1, I2): an A-scan is a
stack of 5 um cells; a lumen of height H has n looks (D17: 1 + H / 5; I1: max(1, H / 5)), shared out over the cells
it touches by the height of lumen in each (phi_k = h_k n / H); a cell reads the flow signal (1 here) times the
largest of phi_k looks of mean 1 (D4: log-normal, CV 0.45; I2: one Weibull variate, CV 0.60). The colleague's
measures are then applied to the cells as they were applied to the voxels of the raw volume:
  m1  the law of one value (KS to a Weibull and to a log-normal law of its mean and CV)
  m2  independent values in the lumen: variance of one value over the variance of the mean along depth
  m3  the largest value over the lumen against one value, read as draws from the law of one value
and beside them what really differs between the rules: the largest value against the noise-free flow signal.
Second part: the colleague's three proposals together (Weibull law, the looks of D17, a correlation along depth).
    python -I vmodel.py OUT.json
"""
import json
import sys

import numpy as np
from scipy import special
import vlib as v

out_json = sys.argv[1]
rng = np.random.default_rng(31)
NSIM = 150000
CELL = 5.0


def quantile(law: str, cv: float):
    if law == "lognormal":
        sd = np.sqrt(np.log(1 + cv * cv))
        return lambda u: np.exp(sd * special.ndtri(np.clip(u, 1e-300, 1 - 1e-16)) - sd * sd / 2)
    k = v.weibull_shape(cv)
    lam = 1 / special.gamma(1 + 1 / k)
    return lambda u: lam * (-np.log1p(-np.clip(u, 0, 1 - 1e-16))) ** (1 / k)


def lumen_cells(height: float, phase: np.ndarray, ncell: int) -> np.ndarray:
    """Height of lumen in each of ncell cells for lumens [phase, phase + height) -> (len(phase), ncell)."""
    k = np.arange(ncell)[None, :]
    lo, hi = phase[:, None], phase[:, None] + height
    return np.clip(np.minimum(hi, CELL * (k + 1)) - np.maximum(lo, CELL * k), 0, None)


def volume(law, cv, rule, height, phase, z=None):
    ncell = int(np.ceil((height + CELL) / CELL)) + 1
    hk = lumen_cells(height, phase, ncell)
    n = 1 + height / CELL if rule == "D17" else max(1.0, height / CELL)
    phi = hk * n / height
    u = rng.random(hk.shape) if z is None else special.ndtr(z[:, :ncell])
    q = quantile(law, cv)
    with np.errstate(divide="ignore", invalid="ignore"):
        val = np.where(phi > 0, q(u ** (1.0 / np.maximum(phi, 1e-9))), np.nan)
    return val, phi, n


res = {"measures_on_model_volumes": {}}
print("law, rule, height | looks | centre cell: mean, CV | m1 KS Weibull / log-normal | m2 independent values | m3 gain, draws | largest over the flow signal")
for law, cv in (("lognormal", 0.45), ("weibull", 0.60)):
    for height in (6.5, 20.0, 30.0, 40.0):
        for rule in ("D17", "I1"):
            phase = rng.random(NSIM) * CELL if height == 6.5 else np.zeros(NSIM)
            a, phi, n = volume(law, cv, rule, height, phase)
            b, _, _ = volume(law, cv, rule, height, phase)
            ncell = a.shape[1]
            centre = np.minimum(((phase + height / 2) // CELL).astype(int), ncell - 1)
            single = np.concatenate([a[np.arange(NSIM), centre], b[np.arange(NSIM), centre]])
            f = v.law_fits(single[:200000], rng, pmax=1)
            d = np.where(np.isnan(a), 0.0, a - b)
            cnt = (~np.isnan(a)).sum(axis=1)
            m2 = float((d ** 2).sum() / cnt.sum() / ((d.sum(axis=1) / cnt) ** 2).mean())
            big = np.concatenate([np.nanmax(a, axis=1), np.nanmax(b, axis=1)])
            gain = float(big.mean() / single.mean())
            draws = v.draws_from_gain(gain, single)
            row = {"looks": round(n, 2), "cells_touched_mean": round(float(cnt.mean()), 2), "centre_cell_mean": round(float(single.mean()), 3), "centre_cell_cv": round(float(single.std() / single.mean()), 3),
                   "m1_ks_weibull": round(f["weibull_1"]["ks"], 3), "m1_ks_lognormal": round(f["lognormal"]["ks"], 3), "m2_independent_values": round(m2, 2), "m3_gain": round(gain, 3), "m3_draws": round(draws, 2),
                   "largest_over_flow_signal": round(float(big.mean()), 3)}
            res["measures_on_model_volumes"][f"{law} {cv} | {rule} | {height} um"] = row
            print(f"{law} {cv}, {rule}, {height:4.1f} um | {row['looks']:4.2f} | {row['centre_cell_mean']:.3f}, {row['centre_cell_cv']:.3f} | {row['m1_ks_weibull']:.3f} / {row['m1_ks_lognormal']:.3f} | {row['m2_independent_values']:5.2f} | {row['m3_gain']:.3f}, {row['m3_draws']:.2f} | {row['largest_over_flow_signal']:.3f}")

print("\ncapillary (6.5 um) over wide vessel (40 um), largest value: what the rules differ in, and what the measures see")
res["capillary_over_wide"] = {}
M = res["measures_on_model_volumes"]
for law, cv in (("lognormal", 0.45), ("weibull", 0.60)):
    for rule in ("D17", "I1"):
        c, w = M[f"{law} {cv} | {rule} | 6.5 um"], M[f"{law} {cv} | {rule} | 40.0 um"]
        row = {"largest_over_flow_signal_ratio": round(c["largest_over_flow_signal"] / w["largest_over_flow_signal"], 3), "m3_gain_ratio": round(c["m3_gain"] / w["m3_gain"], 3), "m3_draws": [c["m3_draws"], w["m3_draws"]], "m2": [c["m2_independent_values"], w["m2_independent_values"]]}
        res["capillary_over_wide"][f"{law} {cv} | {rule}"] = row
        print(f"   {law} {cv}, {rule}: brightness ratio {row['largest_over_flow_signal_ratio']}; ratio of the measured gains (m3) {row['m3_gain_ratio']}; draws {row['m3_draws']}; independent values {row['m2']}")

print("\nthe colleague's proposals together: Weibull law, looks of D17 (8 seen), and a correlation of the looks along depth (Gaussian, FWHM in um)")
res["proposals_together"] = {}
for law, cv in (("lognormal", 0.45), ("weibull", 0.60), ("weibull", 0.55)):
    for fwhm in (0.0, 11.0, 18.0):
        ncell_all = 14
        z = rng.standard_normal((NSIM, ncell_all + 12))
        if fwhm > 0:
            s = fwhm / 2.3548 / CELL
            kx = np.arange(-6, 7)
            ker = np.exp(-0.5 * (kx / s) ** 2)
            ker /= np.sqrt((ker ** 2).sum())
            z = np.stack([(z[:, i:i + 13] * ker[None, :]).sum(axis=1) for i in range(ncell_all)], axis=1)
        else:
            z = z[:, :ncell_all]
        q = quantile(law, cv)
        # wide vessel: 8 looks seen, one per cell in 8 cells; capillary of 6.5 um with the looks of D17 and of I1 at a random phase
        wide = q(special.ndtr(z[:, :8])).max(axis=1).mean()
        row = {"plateau_gain_8_looks": round(float(wide), 3)}
        for rule in ("D17", "I1"):
            phase = rng.random(NSIM) * CELL
            val, _, _ = volume(law, cv, rule, 6.5, phase, z)
            row[f"capillary_{rule}"] = round(float(np.nanmax(val, axis=1).mean()), 3)
            row[f"capillary_{rule}_over_plateau"] = round(float(np.nanmax(val, axis=1).mean() / wide), 3)
        res["proposals_together"][f"{law} {cv}, depth correlation {fwhm:.0f} um"] = row
        print(f"   {law} {cv}, depth correlation {fwhm:4.0f} um: {row}")
json.dump(res, open(out_json, "w"), indent=1)
