"""Monte Carlo: the amplitude decorrelation of one voxel that holds static tissue and red cells at two
times. Which function of the cell powers at the two times does the expected decorrelation follow?

Field of scan i in spectral band m: E_im = S_m + R_im, S_m ~ CN(0, Ps) the same in both scans (static
tissue), R_im ~ CN(0, P_i) independent between the scans (the cells moved or turned). M bands with
independent speckle (split spectrum). D = 1 - mean_m 2 A1 A2 / (A1^2 + A2^2), A = |E|.
"""
import json, sys
import numpy as np

rng = np.random.default_rng(7)


def cn(power, shape):
    return np.sqrt(power / 2.0) * (rng.standard_normal(shape) + 1j * rng.standard_normal(shape))


def dec(p1, p2, ps, bands=11, n=40000):
    s = cn(ps, (n, bands))
    a1 = np.abs(s + cn(p1, (n, bands))) if p1 > 0 else np.abs(s)
    a2 = np.abs(s + cn(p2, (n, bands))) if p2 > 0 else np.abs(s)
    d = 1.0 - (2 * a1 * a2 / (a1 * a1 + a2 * a2 + 1e-30)).mean(axis=1)
    return float(d.mean()), float(d.std())


out = {"note": "Ps = 1; D over D_sat with D_sat = 1 - pi/4", "equal": [], "unequal": []}
dsat = 1 - np.pi / 4
for p in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 1e6):
    m, sd = dec(p, p, 1.0)
    out["equal"].append({"p": p, "D_over_sat": m / dsat, "share p/(1+p)": p / (1 + p), "cv_of_D_11_bands": sd / max(m, 1e-12)})
for p1, p2 in ((2.0, 0.0), (1.0, 0.0), (4.0, 0.0), (0.5, 0.0), (3.0, 1.0), (1.5, 0.5), (4.0, 1.0), (0.2, 1.8)):
    m, sd = dec(p1, p2, 1.0)
    mean = 0.5 * (p1 + p2)
    me, _ = dec(mean, mean, 1.0)
    out["unequal"].append({"p1": p1, "p2": p2, "D_over_sat": m / dsat, "D_over_sat_of_equal_powers_at_their_mean": me / dsat})
for bands in (1, 4, 11):
    m, sd = dec(1e6, 1e6, 1.0, bands=bands)
    out[f"cv_of_D_pure_blood_{bands}_bands"] = sd / m
json.dump(out, open(sys.argv[1], "w"), indent=1)
for r in out["equal"]:
    print({k: round(v, 3) for k, v in r.items()})
for r in out["unequal"]:
    print({k: round(v, 3) for k, v in r.items()})
print({k: round(v, 3) for k, v in out.items() if k.startswith("cv_")})
