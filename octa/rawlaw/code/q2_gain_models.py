"""Q2, two additions.
(A) The gain of the largest value: what the specification's rules give for a capillary against a wide vessel
    (looks_gain of the log-normal law of D4 with the looks of D17; the Weibull law of I2 with the looks of I1 or
    D17), against the measured gains (q23_analyse.py, q2_cap_max.py).
(B) How the length of depth per independent value, and per draw under the maximum, scales with the width of the
    spectral band: synthetic lumen (pure flow, 120 samples) through the instrument, bands of 1, 1/2, 1/3, 1/4, 1/6
    of the spectrum (one central Gaussian band each; the real volume gave 4.2 um and 18 um for 1 and 1/4).
    python -I q2_gain_models.py Q2_Q3.json Q2_CAP_MAX.json OUT.json
"""
import sys, json
import numpy as np
from scipy import special, optimize
import octlib as o

r = json.load(open(sys.argv[1])); cm = json.load(open(sys.argv[2])); out = sys.argv[3]
UM = 1.74
rng = np.random.default_rng(8)
u = (np.arange(400001) + 0.5) / 400001.0


def gain_lognormal(c, n):
    from scipy.special import ndtri
    sd = np.sqrt(np.log(1 + c * c))
    return float(np.mean(np.exp(sd * ndtri(np.clip(u ** (1.0 / n), 1e-300, 1 - 1e-16)) - sd * sd / 2)))


def gain_weibull(c, n, P=1):
    f = lambda k: special.gamma(1 + 2 / k) / special.gamma(1 + 1 / k) ** 2 - 1 - c * c * P
    k = optimize.brentq(f, 0.2, 50)
    x = np.sort(rng.weibull(k, (1000000, P)).mean(axis=1)); x /= x.mean()
    q = np.interp(u ** (1.0 / n) * (len(x) - 1), np.arange(len(x)), x)
    return float(q.mean())


res = {"A": {}}
print("A. gain of the largest of n looks, capillary over wide vessel")
rules = {"specification (D4 log-normal 0.45; D17: 2.3 looks for 6.5 um, 8 seen)": gain_lognormal(0.45, 2.3) / gain_lognormal(0.45, 8),
         "I1 and I2 (Weibull 0.60; 1.3 looks, 8 seen)": gain_weibull(0.60, 1.3) / gain_weibull(0.60, 8),
         "I2 with the looks of D17 (Weibull 0.60; 2.3 looks, 8 seen)": gain_weibull(0.60, 2.3) / gain_weibull(0.60, 8),
         "Weibull 0.55 with the measured draws (1.6 to 2.3 against 5.9 to 7.3)": [gain_weibull(0.55, 1.6) / gain_weibull(0.55, 7.3), gain_weibull(0.55, 2.3) / gain_weibull(0.55, 5.9)]}
W = r["wide_vessels"]
cap4 = cm["d4"]["capillary"]; cap1 = cm["d1"]["capillary"]
meas4 = [cap4["5 samples (9 um)"][0] / W["45-60um"]["largest_in_lumen_over_single_mean_d4"], cap4["9 samples (16 um)"][0] / W["35-45um"]["largest_in_lumen_over_single_mean_d4"]]
meas1 = [cap1["5 samples (9 um)"][0] / W["45-60um"]["largest_in_lumen_over_single_mean_d1"], cap1["9 samples (16 um)"][0] / W["35-45um"]["largest_in_lumen_over_single_mean_d1"]]
res["A"]["rules"] = {k: (round(v, 3) if not isinstance(v, list) else [round(x, 3) for x in v]) for k, v in rules.items()}
res["A"]["measured_4_bands_capillary_stretch_9_to_16um_over_lumen_47_to_37um"] = [round(x, 3) for x in meas4]
res["A"]["measured_full_spectrum"] = [round(x, 3) for x in meas1]
res["A"]["plateau_gain_8_looks"] = {"log-normal 0.45": round(gain_lognormal(0.45, 8), 3), "Weibull 0.60": round(gain_weibull(0.60, 8), 3), "Weibull 0.55": round(gain_weibull(0.55, 8), 3),
                                    "measured_4_bands_lumen_of_19_29_37_47um": [W[k]["largest_in_lumen_over_single_mean_d4"] for k in W]}
for k, v in res["A"].items():
    print("  ", k, ":", v)

print("B. synthetic lumen of pure flow: by the width of one spectral band (share of the spectrum): axial FWHM of the band's field correlation; samples per independent value; draws in a stretch of 30 samples (52 um)")
res["B"] = {}
q = np.fft.fftfreq(o.NZ) * o.NZ
def draws(gain, single):
    srt = np.sort(single); uu = (np.arange(len(srt)) + 0.5) / len(srt)
    ns = np.concatenate([np.arange(1, 10, 0.1), np.arange(10, 61, 0.5)])
    g = np.array([np.trapezoid(srt * n * uu ** (n - 1), uu) / single.mean() for n in ns])
    return float(np.interp(gain, g, ns))
fields = []
for rep in range(8):
    mv = np.zeros((o.NX, o.NZ)); mv[:, 90:210] = 30.0
    fields.append(o.synth_place(rng, np.zeros_like(mv), mv, 0.0, 1.34))
for share in (1.0, 0.5, 1 / 3, 0.25, 1 / 6):
    xa, xb = [], []
    for t in fields:
        if share == 1.0:
            a = np.abs(t)
        else:
            w = np.exp(-0.5 * ((q - o.SPEC_CENTRE) / (o.SPEC_FWHM_AMP * share / 2.3548)) ** 2)
            a = np.abs(np.fft.ifft(np.fft.fft(t, axis=-1) * w, axis=-1))
        xa.append(o.d_from_u(o.amp_ratio(a[0], a[1]))[::3, 100:200]); xb.append(o.d_from_u(o.amp_ratio(a[2], a[3]))[::3, 100:200])
    xa, xb = np.concatenate(xa), np.concatenate(xb)
    d = xa - xb; v = (d ** 2).mean()
    rho = [1.0] + [float((d[:, :-k] * d[:, k:]).mean() / v) for k in range(1, 60)]
    length = 1.0
    for x in rho[1:]:
        if x < 0.02:
            break
        length += 2 * x
    both = np.concatenate([xa, xb]); single = both[:, 50]
    g30 = float(both[:, 35:65].max(axis=1).mean() / single.mean()); n30 = draws(g30, single)
    # resolution of the band tomogram: FWHM of the intensity response = half the FWHM of the field correlation
    res["B"][f"{share:.3f}"] = {"um_per_independent_value": round(length * UM, 1), "draws_in_52um": round(n30, 2), "um_per_draw": round(30 * UM / n30, 1)}
    print(f"   band {share:.3f} of the spectrum: {length * UM:.1f} um per independent value; largest of 52 um worth {n30:.1f} draws = one per {30 * UM / n30:.1f} um")
json.dump(res, open(out, "w"), indent=1)
