"""Fit the constants of layers.py to the published thicknesses (run once; prints the
constants that layers.py holds and the residuals)."""
from __future__ import annotations

import copy

import numpy as np
from scipy.optimize import least_squares

import layers as L

MEAN_EYE = dict(
    seed=-1, disc=[4.7, 0.5], disc_radius=0.9,
    engine_faz=dict(radius=0.42, oval=0.0, axis=0.0, lobes=[[0.0, 0.0], [0.0, 0.0]]),
    pit_width=1.0, t_crit=67.0, pit_floor=0.0, outer_centre=222.0, layer_scale=1.0, nfl_scale=1.0,
    hump_shift=[0.0, 0.0],
)
QUAD = {"N": 0.0, "S": 90.0, "T": 180.0, "I": 270.0}
NAJEEB = {  # layer: (inner S, N, I, T), (outer S, N, I, T)
    "nfl": ((22.6, 20.1, 24.4, 16.3), (35.9, 46.8, 39.5, 17.5)),
    "gcl": ((53.2, 50.8, 52.4, 47.1), (36.4, 41.0, 34.9, 38.1)),
    "ipl": ((41.9, 41.9, 41.7, 40.5), (29.2, 31.5, 28.1, 32.8)),
    "inl": ((39.6, 39.4, 40.7, 36.8), (32.5, 35.4, 32.4, 33.9)),
    "opl": ((32.2, 29.5, 34.7, 32.0), (25.6, 27.9, 27.3, 27.5)),
}
ORDER = ("S", "N", "I", "T")


def ring_points(r0: float, r1: float, quadrant: str, n: int = 14):
    rr = np.sqrt(np.linspace(r0**2, r1**2, n + 1))
    rr = 0.5 * (rr[1:] + rr[:-1])
    aa = np.deg2rad(QUAD[quadrant] + np.linspace(-45, 45, 13)[1::2])
    R, A = np.meshgrid(rr, aa)
    return (R * np.cos(A)).ravel(), (R * np.sin(A)).ravel()


def ring_mean(name: str, r0: float, r1: float, quadrant: str, eye=MEAN_EYE) -> float:
    x, y = ring_points(r0, r1, quadrant)
    return 1e3 * float(L.layers(x, y, eye)[name].mean())


def macula_residuals(v):
    names = L.LAYERS
    res = []
    for i, name in enumerate(names):
        a, b, rho, h1, h2 = v[5 * i : 5 * i + 5]
        L.MACULA[name].update(a=a, b=b, rho=rho, h1=h1, h2=h2)
    for name in names:
        inner, outer = NAJEEB[name]
        for q, value in zip(ORDER, inner):
            res.append((ring_mean(name, 0.5, 1.5, q) - value) / 1.5)
        for q, value in zip(ORDER, outer):
            res.append((ring_mean(name, 1.5, 3.0, q) - value) / 1.5)
    # the inner retina without the nerve fibre layer at 0.295 mm: 62 um (67 with fibres and residue)
    ang = np.deg2rad(np.arange(0, 360, 30))
    lay = L.macular_layers(0.295 * np.cos(ang), 0.295 * np.sin(ang), MEAN_EYE)
    res.append((1e3 * sum(lay[n] for n in names).mean() - 62.0) / 1.0)
    # at 0.5 mm the four layers together are about 115 um (Scheibe total less the outer retina)
    lay = L.macular_layers(0.5 * np.cos(ang), 0.5 * np.sin(ang), MEAN_EYE)
    res.append((1e3 * sum(lay[n] for n in names).mean() - 115.0) / 6.0)
    # where the ganglion cell layer is thickest: 0.8 to 1.0 mm (Curcio 2011); inner plexiform about 1.3
    r = np.linspace(0.3, 2.5, 221)
    lay = L.macular_layers(r, 0 * r, MEAN_EYE)
    res.append((r[np.argmax(lay["gcl"])] - 0.9) / 0.08)
    res.append((r[np.argmax(lay["ipl"])] - 1.3) / 0.2)
    return np.array(res)


def nfl_residuals(v):
    p = L.NFL
    p.update(base=v[0], nasal=v[1], hump=(v[2], v[3]), hump_angle=(v[4], v[4]), hump_kappa=v[5], bend=v[6],
             fall=(v[7], v[8]), fovea_reach=v[9], bend_floor=v[10])
    res = []
    disc = np.array(MEAN_EYE["disc"]); tf = -disc / np.hypot(*disc)
    up = np.array([-tf[1], tf[0]]) * -1.0  # superior side
    def at(d, phi_deg):
        phi = np.deg2rad(phi_deg)
        pt = disc[:, None] + d * (np.cos(phi) * tf[:, None] + np.sin(phi) * up[:, None])
        return 1e3 * L.nfl_thickness(pt[0], pt[1], MEAN_EYE)
    quadrants = {"T": np.linspace(-45, 45, 19), "S": np.linspace(45, 135, 19), "N": np.linspace(135, 225, 19), "I": np.linspace(-135, -45, 19)}
    stratus = {"T": 72.0, "S": 128.0, "N": 79.0, "I": 133.0}
    slope = {"T": -32.8, "S": -53.7, "N": -53.2, "I": -50.9}
    for q, angles in quadrants.items():
        res.append((at(1.7, angles).mean() - stratus[q]) / 4.0)
        res.append(((at(2.5, angles).mean() - at(1.7, angles).mean()) / 0.8 - slope[q]) / 6.0)
    inner, outer = NAJEEB["nfl"]
    for q, value in zip(ORDER, inner):
        res.append((ring_mean("nfl", 0.5, 1.5, q) - value) / 2.0)
    for q, value in zip(ORDER, outer):
        res.append((ring_mean("nfl", 1.5, 3.0, q) - value) / 2.0)
    # Jia 2017: the ridge stays at 48 um to 5.0 mm (superotemporal) and 5.5 mm (inferotemporal)
    res.append((at(5.0, np.linspace(10, 90, 41)).max() - 48.0) / 4.0)
    res.append((at(5.5, np.linspace(-90, -10, 41)).max() - 48.0) / 4.0)
    return np.array(res)


if __name__ == "__main__":
    v0 = []
    for name in L.LAYERS:
        p = L.MACULA[name]
        v0 += [p["a"], p["b"], p["rho"], p["h1"], p["h2"]]
    lo = []; hi = []
    for name in L.LAYERS:
        lo += [0.0, 5.0, 0.35, -0.15, -0.15]; hi += [90.0, 80.0, 1.1, 0.15, 0.15]
    fit = least_squares(macula_residuals, v0, bounds=(lo, hi))
    macula_residuals(fit.x)
    for name in L.LAYERS:
        p = L.MACULA[name]
        print(f'    "{name}": dict(a={p["a"]:.1f}, b={p["b"]:.1f}, rho={p["rho"]:.3f}, gamma={p["gamma"]}, far={p["far"]}, mid={p["mid"]}, width={p["width"]}, h1={p["h1"]:.3f}, h2={p["h2"]:.3f}),')
    print("macula rms (scaled)", np.sqrt(np.mean(fit.fun**2)))
    for name in L.LAYERS:
        inner, outer = NAJEEB[name]
        print(name, "inner", [round(ring_mean(name, 0.5, 1.5, q), 1) for q in ORDER], inner, "outer", [round(ring_mean(name, 1.5, 3.0, q), 1) for q in ORDER], outer)
    p = L.NFL
    v0 = [p["base"], p["nasal"], p["hump"][0], p["hump"][1], p["hump_angle"][0], p["hump_kappa"], p["bend"], p["fall"][0], p["fall"][1], p["fovea_reach"], p["bend_floor"]]
    lo = [20, 0, 20, 20, 55, 1.0, 0.0, 0.4, 0.6, 0.6, 20]
    hi = [100, 60, 200, 200, 95, 8.0, 15.0, 1.3, 1.8, 2.5, 60]
    fit = least_squares(nfl_residuals, v0, bounds=(lo, hi))
    nfl_residuals(fit.x)
    print({k: (tuple(round(float(t), 3) for t in v) if isinstance(v, tuple) else round(float(v), 3)) for k, v in L.NFL.items()})
    print("nfl residuals (scaled)", np.round(fit.fun, 2))
    inner, outer = NAJEEB["nfl"]
    print("nfl inner", [round(ring_mean("nfl", 0.5, 1.5, q), 1) for q in ORDER], inner, "outer", [round(ring_mean("nfl", 1.5, 3.0, q), 1) for q in ORDER], outer)
