"""X14: the `visible` rule of 6.4 against a threshold detector, in this chain (target V3 / test T-L3:
Dice at least 0.90 in the superficial and in the deep slab over 20 noise seeds).

A3 on a bed-coded network. Label: on the picture grid (the fine grid of 6.4 reduced), ridge = noise-free
signal at the nearest centre-line pixel of the slab, theta = the 97.5 % level of the zone noise at the place,
seen = ridge >= theta (deep: and above what removal leaves of the tail), visible = seen and c >= 0.5 ridge.
Detector, as the engineering judge's `visible_check.py`: a pixel is found in a scan when it is above the
97.5th percentile of the same slab rendered without vessels; above the noise when found in at least half
of 20 scans.

    python x14_visible.py NET [flow]
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import render_lib as rl

import os

net = sys.argv[1]
GAIN = float(os.environ.get("X14_GAIN", "1"))  # remedy tried: the ridge times the gain of the speckled maximum of a capillary
flow = "flow" in sys.argv[2:]
device = "angiovue_3mm"
dev = ch.DEVICES[device]
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))
PRESET = PRESETS[device]
G = ch.plateau_gain(dev.speckle_cv)
P = dev.pixels
nodes, segments, meta = ch.load_cached(net)
cover, moving, info = ch.occupancy(nodes, segments, dev, flow=flow)
sig = ch.signals(cover, moving, dev)
del cover, moving
cut, bottom = dev.slabs["superficial"][1], dev.slabs["deep"][1]

# zone thickness as in x4_compose.py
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

clean = {k: ch.smooth(v, dev) for k, v in ch.clean_projection(sig, dev).items()}
above_clean = ch.smooth(np.mean(ch.above(sig, dev, cut), axis=0), dev)
rho, tail = PRESET["rho"], PRESET["tail"]


def theta(zone):
    family, scale, offset, kmin, kper, cfast, cslow = PRESET[zone]
    k = kmin + kper * thick[zone]
    level = (offset + scale * ch.laplace_quantile(0.975 ** (1.0 / k))) * G
    return np.maximum(level, PRESET["white"] / PRESET["ceiling"] * G)


labels = {}
for slab, zone in (("superficial", "inner"), ("deep", "outer")):
    index = ndi.distance_transform_edt(~lines[slab], return_distances=False, return_indices=True)
    ridge = clean[slab][tuple(index)]
    seen = GAIN * ridge >= theta(zone)
    if slab == "deep":
        seen &= GAIN * ridge > rho * tail * G * above_clean
    labels[slab] = seen & (clean[slab] >= 0.5 * ridge) & (clean[slab] > 0)
    labels[slab + "_gain"] = None

found = {"superficial": np.zeros((P, P)), "deep": np.zeros((P, P))}
seeds = range(1, 21)
for seed in seeds:
    F = ch.project(sig, dev, dev.speckle_cv, seed, noise_scale=0.0)
    A = ch.above(sig, dev, cut)
    T = np.zeros((P, P))
    for volume, av in enumerate(A):
        rng = np.random.default_rng([seed, 100 + volume])
        T += tail * G * av * ch.speckle_field(av.shape, dev.speckle_cv, dev.speckle_corr, rng, 1 if volume == 0 else 0) / len(A)
    F = {k: ch.smooth(v, dev) for k, v in F.items()}
    T = ch.smooth(T, dev)
    rng = np.random.default_rng([seed, 200])
    N = {}
    for zone in ("inner", "outer"):
        family, scale, offset, kmin, kper, cfast, cslow = PRESET[zone]
        N[zone] = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, rng), family, scale, offset, kmin + kper * thick[zone])
    L_sup = np.maximum(F["superficial"], N["inner"])
    kept = np.where(F["deep"] > rho * T, F["deep"], 0.0)
    L_deep = np.maximum(np.maximum(kept, rho * T), N["outer"])
    found["superficial"] += L_sup > np.percentile(N["inner"], 97.5)
    found["deep"] += L_deep > np.percentile(N["outer"], 97.5)

out = {"net": net, "flow": flow}
for slab in ("superficial", "deep"):
    above = found[slab] >= len(seeds) / 2
    lab = labels[slab]
    dice = 2.0 * (lab & above).sum() / (lab.sum() + above.sum())
    on_line = lines[slab]
    out[slab] = {"dice": float(dice), "share_above_noise": float(above.mean()), "share_labelled": float(lab.mean()), "labelled_that_are_above": float((lab & above).sum() / max(1, lab.sum())), "above_that_are_labelled": float((lab & above).sum() / max(1, above.sum())), "centre_line_pixels_above_but_not_labelled": float((on_line & above & ~lab).sum() / max(1, on_line.sum())), "centre_line_pixels_labelled_but_not_above": float((on_line & lab & ~above).sum() / max(1, on_line.sum()))}
    print(slab, {k: round(v, 3) for k, v in out[slab].items()})
(Path(__file__).resolve().parent.parent / f"x14_visible_{net}{'_flow' if flow else ''}{'_gain' + str(GAIN) if GAIN != 1 else ''}.json").write_text(json.dumps(out, indent=1) + "\n")
