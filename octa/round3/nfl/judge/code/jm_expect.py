"""What rules 2.2 and 3.6 give by themselves: the target length of the nerve fibre bed from a layer model, nothing built.

    python jm_expect.py OUT.json SEED [SEED ...]

The judge's own script (round 3, third stage); no script of the builder is read. Two computations per eye, kept apart:

A  the prototype's layer model as its bed reads it: nfl.Model of the copy of the prototype (thickness by layers.py, the
   cup, the smooth contour of the zone, the traits of the eye);
B  the judge's own writing of the specification's 2.1 (thickness of the nerve fibre layer) and 2.2 (bed 0: present from
   17.9 um outside the cup and the zone; 30 (1 - exp(-(t - 17.9) / 24)) times density and density_bed), with the traits of
   the prototype's eye. Only two things are taken from the prototype in B: the traits and the zone contour
   (layers.zone_radius), because the zone is not this stage's.

Regions: the 3 mm field proper; the ring 0.5 to 1.4 mm about the fovea, whole and by side (nasal: within 45 degrees of
+x; temporal; superior; inferior); rings of 0.25 mm; the window of 1 x 1 mm at (2, 0). Grid of 10 um.
Also what each number of the rule does to the ring (B, one number changed at a time).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import grow
import layers as L
import nfl as NF
from beds import PARAMS

R0 = 0.42


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def nfl_um_spec(x, y, eye, scale=None):
    """Specification 2.1, nerve fibre layer, written from the text. um."""
    c = np.asarray(eye["disc"], float)
    f = -c / np.hypot(*c)
    vx, vy = x - c[0], y - c[1]
    d = np.maximum(np.hypot(vx, vy), 1e-9)
    d_e = np.maximum(d, 0.85 * eye["disc_radius"])
    along = (vx * f[0] + vy * f[1]) / d
    across = (f[1] * vx - f[0] * vy) / d
    phi = np.arctan2(across, along)
    lean = 15.0 * np.maximum(d_e - 1.7, 0.0)
    c_s = np.deg2rad(np.maximum(88.3 + eye["hump_shift"][0] - lean, 43.8))
    c_i = np.deg2rad(np.maximum(88.3 + eye["hump_shift"][1] - lean, 43.8))
    b_s = np.exp(8.0 * (np.cos(phi - c_s) - 1.0))
    b_i = np.exp(8.0 * (np.cos(phi + c_i) - 1.0))
    profile = 70.5 + 9.2 * (1 - np.cos(phi)) / 2 + 91.9 * b_s + 109.0 * b_i
    power = 1.106 + 0.433 * (1 - np.cos(phi)) / 2 * (1 - np.minimum(b_s + b_i, 1.0))
    r = np.hypot(x, y)
    theta = np.arctan2(y, x)
    sigma = L.pit_scale(theta, eye, r)  # 1 + (pit_width R_e / R_0 - 1) exp(-(r / 1)^2): the prototype's R_e
    t = np.maximum(profile * (1.7 / d_e) ** power * np.exp(-((np.maximum(d - 5.5, 0.0) / 4.0) ** 2)), 9.0)
    t = t * (1 - np.exp(-((r / (0.932 * sigma)) ** 1.6)))
    return (eye["nfl_scale"] if scale is None else scale) * t


def target_spec(x, y, eye, zone, threshold=17.9, rise=24.0, plateau=30.0, scale=None, density=None):
    """Rule 2.2, bed 0, all sheets together where the bed is present (mm/mm2)."""
    t = nfl_um_spec(x, y, eye, scale)
    c = np.asarray(eye["disc"], float)
    d_c = np.hypot(x - c[0], y - c[1]) / eye["disc_radius"]
    r, theta = np.hypot(x, y), np.arctan2(y, x)
    present = (d_c > 0.55) & (r > np.interp(theta, zone[0], zone[1])) & (t >= threshold)
    of_eye = (eye["density"] * eye["density_bed"][0]) if density is None else density
    return np.where(present, of_eye * plateau * (1 - np.exp(-(np.maximum(t, threshold) - threshold) / rise)), 0.0), t


def regions(x, y):
    r, theta = np.hypot(x, y), np.arctan2(y, x)
    ring = (r >= 0.5) & (r < 1.4)
    out = {"field proper (3 mm)": (np.abs(x) <= 1.5) & (np.abs(y) <= 1.5), "ring 0.5 to 1.4 mm": ring,
           "ring, nasal": ring & (np.abs(theta) < np.pi / 4), "ring, temporal": ring & (np.abs(theta) > 3 * np.pi / 4),
           "ring, superior": ring & (theta >= np.pi / 4) & (theta <= 3 * np.pi / 4), "ring, inferior": ring & (theta <= -np.pi / 4) & (theta >= -3 * np.pi / 4)}
    for lo in np.arange(0.0, 1.5, 0.25):
        out[f"ring {lo:.2f} to {lo + 0.25:.2f} mm"] = (r >= lo) & (r < lo + 0.25)
    out["window 1 x 1 mm at (2, 0)"] = (np.abs(x - 2.0) <= 0.5) & (np.abs(y) <= 0.5)
    return out


def one(seed: int) -> dict:
    state, _ = grow.grown(seed)
    eye = L.eye_traits(seed, state["anat"])
    g = np.arange(-1.5 + 0.005, 2.5, 0.01)
    x, y = (v.ravel() for v in np.meshgrid(g, np.arange(-1.5 + 0.005, 1.5, 0.01)))
    theta = np.linspace(-np.pi, np.pi, 2881)
    zone = (theta, L.zone_radius(theta, eye))
    model = NF.Model(eye, PARAMS["nfl"])
    a = model.target(x, y)[1].sum(axis=0)
    t_a = model.nfl_um(x, y)
    b, t_b = target_spec(x, y, eye, zone)
    reg = regions(x, y)
    out = {"seed": seed, "traits": {k: eye[k] for k in ("nfl_scale", "density", "lumen_um", "t_crit", "pit_width")} | {"density_bed_0": eye["density_bed"][0], "hump_shift": eye["hump_shift"]},
           "largest difference of thickness, prototype's layers.py against the judge's writing of 2.1 (um)": float(np.abs(t_a - t_b).max()),
           "largest difference of target, nfl.Model against the judge's writing of 2.2 (mm/mm2)": float(np.abs(a - b).max()),
           "A": {}, "B": {}, "thickness_um (B)": {}, "share of the region where the bed is present (B)": {}}
    for name, m in reg.items():
        out["A"][name] = float(a[m].mean())
        out["B"][name] = float(b[m].mean())
        out["thickness_um (B)"][name] = float(t_b[m].mean())
        out["share of the region where the bed is present (B)"][name] = float((b[m] > 0).mean())
    ring = reg["ring 0.5 to 1.4 mm"]
    xr, yr = x[ring], y[ring]
    vary = {"as the rule has it": {}, "threshold 16 um": dict(threshold=16.0), "threshold 20 um": dict(threshold=20.0), "threshold 22 um": dict(threshold=22.0),
            "rise 18 um": dict(rise=18.0), "rise 30 um": dict(rise=30.0), "plateau 21 (0.7 of 30)": dict(plateau=21.0),
            "nfl_scale 1 (a layer of mean thickness)": dict(scale=1.0), "density 1": dict(density=1.0), "nfl_scale 1 and density 1": dict(scale=1.0, density=1.0)}
    out["ring 0.5 to 1.4 mm with one number changed (B)"] = {k: float(target_spec(xr, yr, eye, zone, **kw)[0].mean()) for k, kw in vary.items()}
    return out


def main() -> None:
    out_path = Path(sys.argv[1])
    seeds = [int(s) for s in sys.argv[2:]]
    done = json.loads(out_path.read_text()) if out_path.exists() else {}
    for seed in seeds:
        if str(seed) in done:
            continue
        done[str(seed)] = one(seed)
        out_path.write_text(json.dumps(done, indent=1) + "\n")
        r = done[str(seed)]
        print(seed, "ring A %.2f B %.2f" % (r["A"]["ring 0.5 to 1.4 mm"], r["B"]["ring 0.5 to 1.4 mm"]), "window %.2f" % r["B"]["window 1 x 1 mm at (2, 0)"],
              "thickness ring %.1f um" % r["thickness_um (B)"]["ring 0.5 to 1.4 mm"], "dT %.2g dL %.2g" % (r["largest difference of thickness, prototype's layers.py against the judge's writing of 2.1 (um)"], r["largest difference of target, nfl.Model against the judge's writing of 2.2 (mm/mm2)"]), flush=True)


if __name__ == "__main__":
    main()
