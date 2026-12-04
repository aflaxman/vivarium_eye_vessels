"""Planted answers for the verification library. Every measure that is later read on the raw volume is run here on
synthetic complex data (or synthetic samples) in which its answer was planted.
    python -I vtest_synth.py OUT.json
"""
import json
import sys

import numpy as np
from scipy import special

import vlib as v

out_path = sys.argv[1]
rng = np.random.default_rng(20261203)
checks = []


def check(name, got, want, tol):
    ok = bool(abs(got - want) <= tol)
    checks.append({"check": name, "returned": round(float(got), 4), "planted": round(float(want), 4), "tolerance": tol, "pass": ok})
    print(("PASS " if ok else "FAIL ") + f"{name}: returned {got:.4f}, planted {want:.4f} (+-{tol})")


# ---- T1 pure flow, full spectrum: the closed law 1 - 2 sqrt(t (1 - t))
flow = np.full((v.NX, v.NZ), 30.0)
t = v.synth_place(rng, np.zeros_like(flow), flow, 0.0)
a = v.band_amps(t, None)
d1 = v.decor(a[:, 0], a[:, 1])[::3, 20:280:6].ravel()
st = v.describe(d1)
check("T1 pure flow, full spectrum: mean", st["mean"], v.FULL_FLOW, 0.004)
check("T1 pure flow, full spectrum: CV", st["cv"], 1.040, 0.02)
check("T1 share under a quarter of the mean", st["under_quarter"], 0.322, 0.012)
fits = v.law_fits(d1, rng)
check("T1 KS to the closed speckle law (planted law: about 0)", fits["speckle_closed_unscaled"]["ks"], 0.0, 0.012)
check("T1 KS to a log-normal of the same CV (planted: far, about 0.22)", fits["lognormal"]["ks"], 0.22, 0.03)

# ---- T2 the law discriminator on planted samples: Weibull, log-normal, gamma, mean of 3 Weibull, all at CV 0.55
k = v.weibull_shape(0.55)
samples = {"weibull_1": rng.weibull(k, 200000), "lognormal": rng.lognormal(0.0, np.sqrt(np.log(1 + 0.55 ** 2)), 200000),
           "gamma": rng.gamma(1 / 0.55 ** 2, 1.0, 200000), "weibull_3": rng.weibull(v.weibull_shape(0.55 * np.sqrt(3)), (200000, 3)).mean(axis=1)}
for name, x in samples.items():
    f = v.law_fits(x, rng)
    best = min((kk for kk in f if kk != "speckle_closed_unscaled"), key=lambda kk: f[kk]["ks"])
    check(f"T2 planted {name}: KS to its own law", f[name]["ks"], 0.0, 0.006)
    checks.append({"check": f"T2 planted {name}: nearest law found", "returned": best, "planted": name, "pass": best == name})
    print(("PASS " if best == name else "FAIL ") + f"T2 planted {name}: nearest law {best}; KS " + ", ".join(f"{kk} {f[kk]['ks']:.3f}" for kk in f if kk != 'speckle_closed_unscaled'))
check("T2 CV of a planted Weibull", v.describe(samples["weibull_1"])["cv"], 0.55, 0.005)

# ---- T3 M independent bands by construction (independent Rayleigh amplitudes): CV 1.04 / sqrt(M)
for m in (4, 11):
    a1, a2 = np.abs(v.white(rng, (m, 300000))), np.abs(v.white(rng, (m, 300000)))
    check(f"T3 {m} independent bands: CV of the decorrelation", v.describe(v.decor(a1, a2))["cv"], 1.040 / np.sqrt(m), 0.006)
# and the band layouts on the synthetic instrument: effective number of bands = (1.04 / CV)^2
eff = {}
for kind in ("g4", "h4", "g11"):
    w = v.band_windows(kind)
    b = v.band_amps(t, w)
    eff[kind] = (1.040 / v.describe(v.decor(b[:, 0], b[:, 1])[::3, 20:280:12].ravel())["cv"]) ** 2
print("T3 effective bands on the synthetic instrument:", {kk: round(x, 2) for kk, x in eff.items()})
check("T3 four Hann bands side by side are four independent bands", eff["h4"], 4.0, 0.25)

# ---- T4 static tissue at a known signal-to-noise ratio: the mean amplitude decorrelation of two fields whose
#      complex correlation is rho = S / (S + N), from an independent direct simulation of pairs of complex normals
for snr_db in (0.0, 10.0, 20.0):
    snr = 10 ** (snr_db / 10)
    ts = v.synth_place(rng, np.full((v.NX, v.NZ), snr), np.zeros((v.NX, v.NZ)), 1.0)
    aa = np.abs(ts)
    got = v.decor(aa[None, 0], aa[None, 1])[::2, 20:280:6].mean()
    rho = snr / (snr + 1)
    z1 = v.white(rng, 2000000)
    z2 = rho * z1 + np.sqrt(1 - rho * rho) * v.white(rng, 2000000)
    want = v.decor(np.abs(z1)[None], np.abs(z2)[None]).mean()
    check(f"T4 static tissue at {snr_db:.0f} dB: mean full-spectrum decorrelation", got, want, 0.004)

# ---- T5 a planted bulk shift along depth is returned and removed
stat = np.full((v.NX, v.NZ), 20.0)
stat[:, 60:70] = 200.0
stat[:, 200:215] = 600.0
stat[:, :40] = 0.0
planted = [0.0, 0.37, -1.2, 2.6]
ts = v.synth_place(rng, stat, np.zeros_like(stat), 1.0, dz=planted)
reg, dz = v.register(np.stack([ts, ts * 0.7 + 0.0]))      # two "channels" (the second a scaled copy)
for r in (1, 2, 3):
    check(f"T5 planted shift of repeat {r}", dz[r], planted[r], 0.05)
aa = np.abs(reg[0])
before = v.decor(np.abs(ts)[None, 0], np.abs(ts)[None, 3])[:, 200:215].mean()
after = v.decor(aa[None, 0], aa[None, 3])[:, 202:213].mean()
snr = 600.0
rho = snr / (snr + 1)
z1 = v.white(rng, 1000000)
z2 = rho * z1 + np.sqrt(1 - rho * rho) * v.white(rng, 1000000)
check("T5 decorrelation of a bright static band after registration (noise only)", after, v.decor(np.abs(z1)[None], np.abs(z2)[None]).mean(), 0.003)
print(f"   (the same band before registration, shift 2.6 samples: {before:.3f})")

# ---- T6 independent values along depth: independent rows, and an AR(1) series
x = rng.standard_normal((20000, 30))
check("T6 30 independent rows: independent values", v.n_independent(x), 30.0, 1.0)
rho = 0.6
y = np.empty((20000, 40))
y[:, 0] = rng.standard_normal(20000)
for i in range(1, 40):
    y[:, i] = rho * y[:, i - 1] + np.sqrt(1 - rho ** 2) * rng.standard_normal(20000)
n = 40
want = n / (1 + 2 * sum((1 - kk / n) * rho ** kk for kk in range(1, n)))
check("T6 AR(1) 0.6 over 40 rows: independent values", v.n_independent(y), want, 0.5)

# ---- T7 what a largest value is worth: the largest of n independent draws reads n
for n in (2, 5, 8):
    single = rng.weibull(k, 400000)
    big = rng.weibull(k, (100000, n)).max(axis=1)
    check(f"T7 largest of {n} Weibull draws read as draws", v.draws_from_gain(big.mean() / single.mean(), single), n, 0.25)
check("T7 gain of 8 log-normal looks at CV 0.45 (the specification prints 1.741)", v.gain_of_law("lognormal", 0.45, 8), 1.741, 0.002)
check("T7 gain of 2.3 log-normal looks at CV 0.45 (the specification prints 1.288)", v.gain_of_law("lognormal", 0.45, 2.3), 1.288, 0.002)
big = rng.weibull(v.weibull_shape(0.60), (400000, 8)).max(axis=1) * (1 / special.gamma(1 + 1 / v.weibull_shape(0.60)))
check("T7 gain of 8 Weibull looks at CV 0.60 against a direct simulation", v.gain_of_law("weibull", 0.60, 8), big.mean(), 0.01)

# ---- T8 a lumen of known height in static tissue: the correlation of a look along depth and the independent values
res = {}
for h in (8, 20, 40):
    mv = np.zeros((v.NX, v.NZ))
    stt = np.full((v.NX, v.NZ), 15.0)
    mv[:, 100:100 + h] = 100.0
    stt[:, 100:100 + h] = 0.0
    da, db = [], []
    for rep in range(3):
        ts = v.synth_place(rng, stt, mv, 1.0)
        aa = v.band_amps(ts, None)
        da.append(v.decor(aa[:, 0], aa[:, 1])[::3, 100:100 + h])
        db.append(v.decor(aa[:, 2], aa[:, 3])[::3, 100:100 + h])
    d = np.concatenate(da) - np.concatenate(db)
    res[h] = v.n_independent(d)
print("T8 synthetic lumens of 8, 20, 40 samples, full spectrum: independent values", {h: round(x, 2) for h, x in res.items()})
# planted: the field correlation along depth of the instrument is g(k) = exp(-(k / 3.69)^2 ... ) -> for intensity-like
# quantities one independent value per sum of g^4 ... ; the check is the straight growth: values(40) - values(20) = 20 / L
length = 20.0 / (res[40] - res[20])
check("T8 samples of depth per independent full-spectrum value (speckle theory: 2.3 to 2.5 samples)", length, 2.4, 0.25)

json.dump({"checks": checks, "effective_bands_synthetic": eff, "passed": int(sum(c["pass"] for c in checks)), "of": len(checks)}, open(out_path, "w"), indent=1)
print(f"{sum(c['pass'] for c in checks)} of {len(checks)} checks pass")
