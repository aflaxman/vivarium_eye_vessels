"""Fit the radial profiles of the cellular layers to the ETDRS sector means of Najeeb 2022
(under 30 y) and to the plexus separations of Lavia 2020 on the temporal meridian."""
import numpy as np
from scipy.optimize import least_squares

GAMMA = 1.7
# sector means: centre, inner (S N I T), outer (S N I T)
DATA = {
    "GCL": (11.2, (53.2, 50.8, 52.4, 47.1), (36.4, 41.0, 34.9, 38.1)),
    "IPL": (17.1, (41.9, 41.9, 41.7, 40.5), (29.2, 31.5, 28.1, 32.8)),
    "INL": (13.8, (39.6, 39.4, 40.7, 36.8), (32.5, 35.4, 32.4, 33.9)),
    "OPL": (20.8, (32.2, 29.5, 34.7, 32.0), (25.6, 27.9, 27.3, 27.5)),
}
# far anchors on the temporal meridian (mm, um), tuned to Lavia's separations (see design)
FAR = {
    "GCL": ((4.0, 22.0), (5.6, 15.0), (8.0, 10.0), (10.0, 8.0)),
    "IPL": ((5.0, 30.0), (7.0, 28.0), (8.0, 27.0)),
    "INL": ((5.0, 31.0), (6.0, 28.0), (7.0, 23.0), (8.0, 18.0), (10.0, 16.0)),
    "OPL": ((6.0, 23.0),),
}
ANG = {"S": 90.0, "N": 0.0, "I": 270.0, "T": 180.0}


def stretch(theta, sh, nu):
    """Elliptic stretch of the eccentricity: horizontal elongation and nasal lengthening."""
    c = np.cos(theta)
    return (1.0 + sh * np.cos(2 * theta)) * (1.0 + nu * np.clip(c, 0, None) ** 2)


def profile(e, P, a, b, p, finf, e2=None, w2=None):
    rise = 1.0 - np.exp(-((e / a) ** GAMMA))
    fall = finf + (1.0 - finf) / (1.0 + (e / b) ** p)
    return P * rise * fall


def sector_mean(par, lo, hi, centre_deg, sh, nu):
    r = np.linspace(lo, hi, 41)[:, None]
    th = np.deg2rad(centre_deg + np.linspace(-45, 45, 31))[None, :]
    val = profile(r / stretch(th, sh, nu), *par)
    w = r * np.ones_like(th)
    return float((val * w).sum() / w.sum())


def residuals(x):
    sh, nu = x[0], x[1]
    out = []
    for k, name in enumerate(DATA):
        par = x[2 + 5 * k: 7 + 5 * k]
        centre, inner, outer = DATA[name]
        r = np.linspace(0.0, 0.5, 41)[:, None]; th = np.deg2rad(np.linspace(0, 360, 73))[None, :]
        val = profile(np.maximum(r, 1e-6) / stretch(th, sh, nu), *par); w = r * np.ones_like(th)
        cm = (val * w).sum() / w.sum()
        out.append(0.25 * max(cm - centre, 0.0))  # the segmentation never returns zero: upper bound
        for q, v in zip("SNIT", inner):
            out.append(sector_mean(par, 0.5, 1.5, ANG[q], sh, nu) - v)
        for q, v in zip("SNIT", outer):
            out.append(sector_mean(par, 1.5, 3.0, ANG[q], sh, nu) - v)
        for e, v in FAR[name]:
            out.append(0.7 * (profile(np.array([e]) / stretch(np.pi, sh, nu), *par)[0] - v))
    # inner retina at 0.30 mm should be near 67 um (Chui 2014), NFL about 3 um there
    tin = 3.0
    for k in range(4):
        par = x[2 + 5 * k: 7 + 5 * k]
        tin += profile(np.array([0.30]), *par)[0]
    out.append(0.6 * (tin - 67.0))
    return np.array(out)


x0 = [0.03, 0.05,
      56, 0.6, 2.2, 2.0, 0.12,
      45, 0.55, 3.0, 2.0, 0.6,
      42, 0.5, 6.5, 6.0, 0.4,
      34, 0.35, 4.0, 2.0, 0.6]
lo = [0, 0] + [10, 0.2, 0.5, 1.0, 0.0] * 4
hi = [0.12, 0.3] + [90, 1.2, 12.0, 8.0, 0.95] * 4
fit = least_squares(residuals, x0, bounds=(lo, hi))
x = fit.x
print("sh, nu", x[:2].round(4))
for k, name in enumerate(DATA):
    par = x[2 + 5 * k: 7 + 5 * k]
    print(name, "P a b p finf =", np.round(par, 4).tolist())
    centre, inner, outer = DATA[name]
    print("   inner", [round(sector_mean(par, 0.5, 1.5, ANG[q], x[0], x[1]), 1) for q in "SNIT"], inner)
    print("   outer", [round(sector_mean(par, 1.5, 3.0, ANG[q], x[0], x[1]), 1) for q in "SNIT"], outer)
    es = np.array([0.2, 0.3, 0.4, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5, 6, 7, 8, 10])
    print("   temporal profile", dict(zip(es.tolist(), np.round(profile(es / stretch(np.pi, x[0], x[1]), *par), 1).tolist())))
tin = lambda e: 3 + sum(profile(np.array([e]), *x[2 + 5 * k: 7 + 5 * k])[0] for k in range(4))
print("T_in at 0.25, 0.3, 0.35, 0.4:", [round(tin(e), 1) for e in (0.25, 0.3, 0.35, 0.4)])
print("rms", np.sqrt((fit.fun ** 2).mean()))
