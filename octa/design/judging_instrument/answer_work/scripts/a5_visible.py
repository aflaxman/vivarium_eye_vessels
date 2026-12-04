"""A5: the `visible` rule of 6.4 against a threshold detector (target V3, test T-L3), in the final chain.

A copy of the attacker's X14 in what it measures (A3 on a bed-coded network; the label on the picture grid;
the detector of the engineering judge over 20 noise seeds), with the final chain (looks by height, 8 looks
seen, tail as a speckled projection of its own, gain of a slab on its flow) and two rules:

  v1    seen = ridge >= theta (deep: and ridge > rho x tail_weight x plateau_gain x signal above);
        visible = seen and c >= 0.5 ridge                      (c: noise-free signal, ridge: c on the centre line)
  gain  e = gain_S x c x looks_gain(looks of the slab at the place): the expected picture value
        seen = e_ridge >= theta (deep: and, before the gain, e_ridge > rho x tail_weight x e_above at the ridge);
        visible = seen and e >= max(theta, 0.5 e_ridge)

    python a5_visible.py NET [flow]
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain2 as c2
from chain2 import ch

import render_lib as rl

net = sys.argv[1]
flow = "flow" in sys.argv[2:]
device = "angiovue_3mm"
dev = ch.DEVICES[device]
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))
PRESET = PRESETS[device]
CV, LMAX = dev.speckle_cv, 8.0
G = ch.plateau_gain(CV, LMAX)
P = dev.pixels
nodes, segments, meta = ch.load_cached(net)
cover, moving, looks, info = c2.occupancy_looks(nodes, segments, dev, flow=flow)
sig3 = c2.signals_looks(cover, moving, looks, dev)
del cover, moving, looks
cut, bottom = dev.slabs["superficial"][1], dev.slabs["deep"][1]
SLABS = {"superficial": dev.slabs["superficial"], "deep": dev.slabs["deep"], "above": (-1e9, cut)}
GAIN = {"superficial": 1.0, "deep": PRESET["gains"]["deep"]}

rr, cc = np.indices((P, P))
radius_mm = np.hypot(rr - (P - 1) / 2, cc - (P - 1) / 2) * dev.pitch_um / 1000.0
q = radius_mm / rl.zone_radius(meta)
t = np.where(q <= 0.35, 0.0, np.where(q <= 1.0, 0.78 * (q - 0.35) / 0.65, np.minimum(1.0, 0.78 + 0.22 * (q - 1.0) / 0.5)))
thick = {"inner": cut * t, "outer": 18.0 + (bottom - cut - 18.0) * t}

# centre lines per slab on the picture grid (vessels whose lumen reaches a cell of the slab)
a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
r_um = 1000.0 * segments["radius"].to_numpy(float)
zm = 500.0 * (z[a] + z[b])
top_centre = 5.0 * np.floor((zm - r_um) / 5.0) + 2.5
bottom_centre = 5.0 * np.floor((zm + r_um) / 5.0) + 2.5
member = {"superficial": top_centre < cut, "deep": (bottom_centre >= cut) & (top_centre < bottom)}
half = dev.field_mm / 2
lines = {}
for slab, pick in member.items():
    m = np.zeros((P, P), bool)
    for s in np.linspace(0.0, 1.0, 5):
        px = ((x[a] + s * (x[b] - x[a]))[pick] + half) * 1000.0 / dev.pitch_um
        py = (half - (y[a] + s * (y[b] - y[a]))[pick]) * 1000.0 / dev.pitch_um
        ok = (px >= 0) & (px < P) & (py >= 0) & (py < P)
        m[py[ok].astype(int), px[ok].astype(int)] = True
    lines[slab] = m

n_looks, clean = c2.slab_looks(sig3, dev, SLABS, LMAX)
c_s = {k: ch.smooth(v, dev) for k, v in clean.items()}
e_s = {k: ch.smooth(clean[k] * c2.gain_table(CV, n_looks[k]), dev) for k in clean}
rho, tail = PRESET["rho"], PRESET["tail"]


def theta(zone):
    family, scale, offset, kmin, kper, cfast, cslow = PRESET[zone]
    k = kmin + kper * thick[zone]
    level = (offset + scale * ch.laplace_quantile(0.975 ** (1.0 / k))) * G
    return np.maximum(level, PRESET["white"] / 255.0 * G)


labels = {}
for slab, zone in (("superficial", "inner"), ("deep", "outer")):
    index = tuple(ndi.distance_transform_edt(~lines[slab], return_distances=False, return_indices=True))
    th = theta(zone)
    # version 1
    ridge = c_s[slab][index]
    seen = ridge >= th
    if slab == "deep":
        seen &= ridge > rho * tail * G * c_s["above"]
    labels[(slab, "v1")] = seen & (c_s[slab] >= 0.5 * ridge) & (c_s[slab] > 0)
    # with the gain of the looks
    e = GAIN[slab] * e_s[slab]
    ridge_e = e[index]
    seen = ridge_e >= th
    if slab == "deep":
        seen &= e_s[slab][index] > rho * tail * e_s["above"][index]  # flow against the tail, both at the ridge and before the gain, as removal compares them
    labels[(slab, "gain")] = seen & (e >= np.maximum(th, 0.5 * ridge_e)) & (e > 0)
    # the same without the noise level in the width (to see what each half of the remedy does)
    labels[(slab, "gain, width at half height only")] = seen & (e >= 0.5 * ridge_e) & (e > 0)

found = {"superficial": np.zeros((P, P)), "deep": np.zeros((P, P))}
seeds = range(1, 21)
for seed in seeds:
    F, _ = c2.project_looks(sig3, dev, CV, seed, slabs=SLABS, looks_max=LMAX)
    T = tail * c2.project_looks(sig3, dev, CV, seed, slabs={"above": SLABS["above"]}, looks_max=LMAX, stream=7)[0]["above"]
    F = {k: ch.smooth(v, dev) for k, v in F.items()}
    T = ch.smooth(T, dev)
    rng = np.random.default_rng([seed, 200])
    N = {}
    for zone in ("inner", "outer"):
        family, scale, offset, kmin, kper, cfast, cslow = PRESET[zone]
        N[zone] = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, rng), family, scale, offset, kmin + kper * thick[zone])
    L_sup = np.maximum(F["superficial"], N["inner"])
    kept = np.where(F["deep"] > rho * T, F["deep"], 0.0)
    L_deep = np.maximum(np.maximum(GAIN["deep"] * kept, rho * T), N["outer"])
    found["superficial"] += L_sup > np.percentile(N["inner"], 97.5)
    found["deep"] += L_deep > np.percentile(N["outer"], 97.5)

out = {"net": net, "flow": flow}
for (slab, rule), lab in labels.items():
    above = found[slab] >= len(seeds) / 2
    on_line = lines[slab]
    e = {"dice": float(2.0 * (lab & above).sum() / (lab.sum() + above.sum())), "share_above_noise": float(above.mean()), "share_labelled": float(lab.mean()), "labelled_that_are_above": float((lab & above).sum() / max(1, lab.sum())), "above_that_are_labelled": float((lab & above).sum() / max(1, above.sum())), "centre_line_pixels_above_but_not_labelled": float((on_line & above & ~lab).sum() / max(1, on_line.sum())), "centre_line_pixels_labelled_but_not_above": float((on_line & lab & ~above).sum() / max(1, on_line.sum()))}
    out[f"{slab} | {rule}"] = e
    print(f"{slab:11s} {rule:32s}", {k: round(v, 3) for k, v in e.items()})
(Path(__file__).resolve().parent.parent / "out" / f"a5_visible_{net}{'_flow' if flow else ''}.json").write_text(json.dumps(out, indent=1) + "\n")
