import numpy as np
from scipy.optimize import least_squares
import layers as L
import fit_layers as F
names = L.LAYERS
def res(v):
    out = []
    for i, name in enumerate(names):
        a, b, rho, h1, h2, g = v[6 * i : 6 * i + 6]
        L.MACULA[name].update(a=a, b=b, rho=rho, h1=h1, h2=h2, gamma=g)
    for name in names:
        inner, outer = F.NAJEEB[name]
        for q, value in zip(F.ORDER, inner):
            out.append((F.ring_mean(name, 0.5, 1.5, q) - value) / 1.5)
        for q, value in zip(F.ORDER, outer):
            out.append((F.ring_mean(name, 1.5, 3.0, q) - value) / 1.5)
    ang = np.deg2rad(np.arange(0, 360, 30))
    lay = L.macular_layers(0.295 * np.cos(ang), 0.295 * np.sin(ang), F.MEAN_EYE)
    out.append((1e3 * sum(lay[n] for n in names).mean() - 62.0) / 1.0)
    # at the edge of the zone the inner nuclear layer carries the capillaries: 17 um of it; the
    # other three layers share the rest
    out.append((1e3 * lay["inl"].mean() - 17.0) / 2.0)
    out.append((1e3 * lay["opl"].mean() - 16.0) / 3.0)
    out.append((1e3 * lay["gcl"].mean() - 15.0) / 3.0)
    lay = L.macular_layers(0.5 * np.cos(ang), 0.5 * np.sin(ang), F.MEAN_EYE)
    out.append((1e3 * sum(lay[n] for n in names).mean() - 118.0) / 5.0)
    r = np.linspace(0.3, 2.5, 221)
    lay = L.macular_layers(r, 0 * r, F.MEAN_EYE)
    out.append((r[np.argmax(lay["gcl"])] - 0.9) / 0.08)
    out.append((r[np.argmax(lay["ipl"])] - 1.3) / 0.2)
    out.append((1e3 * lay["opl"].max() - 34.0) / 2.0)
    return np.array(out)
v0 = []; lo = []; hi = []
for name in names:
    p = L.MACULA[name]
    v0 += [p["a"], p["b"], p["rho"], p["h1"], p["h2"], 1.7]
    lo += [0.0, 5.0, 0.3, -0.15, -0.15, 1.2]; hi += [90.0, 80.0, 1.2, 0.15, 0.15, 2.4]
fit = least_squares(res, v0, bounds=(lo, hi))
res(fit.x)
for name in names:
    p = L.MACULA[name]
    print(f'    "{name}": dict(a={p["a"]:.1f}, b={p["b"]:.1f}, rho={p["rho"]:.3f}, gamma={p["gamma"]:.2f}, far={p["far"]}, mid={p["mid"]}, width={p["width"]}, h1={p["h1"]:.3f}, h2={p["h2"]:.3f}),')
print("rms", np.sqrt(np.mean(fit.fun**2)), np.round(fit.fun[-8:], 2))
for name in names:
    inner, outer = F.NAJEEB[name]
    print(name, "inner", [round(F.ring_mean(name, 0.5, 1.5, q), 1) for q in F.ORDER], inner, "outer", [round(F.ring_mean(name, 1.5, 3.0, q), 1) for q in F.ORDER], outer)
r = np.array([0.1, 0.2, 0.295, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0])
lay = L.layers(-r, 0 * r, F.MEAN_EYE)
for k in ("nfl", "gcl", "ipl", "inl", "opl", "inner", "z_rpe"):
    print(k, np.round(1e3 * lay[k], 1))
print(L.pit_metrics(F.MEAN_EYE), L.zone_radius(np.zeros(1), F.MEAN_EYE))
