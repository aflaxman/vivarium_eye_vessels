"""X4 / X5: the composition of 3.8, 3.9 and 3.11 as written, run for the first time.

A3 on one of the judge's bed-coded networks: speckled projection per volume, tails with a grain of their
own, merge, smoothing, zone noise from the table of 3.9, removal by the "resolved" rule, display with the
gain per slab, 84 levels, white 1.30. Measured with the judge's measure_scan.

    python x4_compose.py NET DEVICE [flow]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import measure_run as mr
import render_lib as rl

net, device = sys.argv[1], sys.argv[2]
flow = "flow" in sys.argv[3:]
ALT = "alt" in sys.argv[3:]  # tail = weight x a speckled projection of the cells above; slab gain on kept flow only
OUT = Path(__file__).resolve().parent.parent / "x4"
OUT.mkdir(exist_ok=True)
dev = ch.DEVICES[device]

# numbers of the specification, sections 3.7 to 3.11
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))
PRESET = PRESETS[device]
import os

CV = float(os.environ.get("X_CV", dev.speckle_cv))
TAG = os.environ.get("X_TAG", "")
G = ch.plateau_gain(CV)

t0 = time.time()
nodes, segments, meta = ch.load_cached(net)
cover, moving, info = ch.occupancy(nodes, segments, dev, flow=flow)
sig = ch.signals(cover, moving, dev)
del cover, moving
print("built", info, round(time.time() - t0, 1), "s", flush=True)

# thickness of the two zones on the A-scan grid (the bed-coded networks are flat; the pit is put back with the
# export designer's profile, the one his numbers were fitted with: t = 0 to 0.35 R, 0.78 at R, 1 from 1.5 R)
P = dev.pixels
rr, cc = np.indices((P, P))
radius_mm = np.hypot(rr - (P - 1) / 2, cc - (P - 1) / 2) * dev.pitch_um / 1000.0
R = rl.zone_radius(meta)
q = radius_mm / R
t = np.where(q <= 0.35, 0.0, np.where(q <= 1.0, 0.78 * (q - 0.35) / 0.65, np.minimum(1.0, 0.78 + 0.22 * (q - 1.0) / 0.5)))
top_sup, cut, bottom = 0.0, dev.slabs["superficial"][1], dev.slabs["deep"][1]
thick_inner = (cut - top_sup) * t
thick_outer = 18.0 + (bottom - cut - 18.0) * t  # the deep slab of 3.9 is never thinner than its two offsets of 9 um
results = {"zone_radius_mm": R, "plateau_gain": G, "flow": flow, "seeds": []}
for seed in (1, 2, 3):
    F, parts = ch.project(sig, dev, CV, seed, noise_scale=0.0, per_volume=True)
    A = ch.above(sig, dev, cut)
    T = np.zeros((P, P))
    if ALT:
        T = PRESET["tail"] * ch.project(sig, dev, CV, seed + 1000, noise_scale=0.0, slabs={"above": (-1e9, cut)})["above"]
    else:
        for volume, a in enumerate(A):
            rng = np.random.default_rng([seed, 100 + volume])
            eta = ch.speckle_field(a.shape, CV, dev.speckle_corr, rng, 1 if volume == 0 else 0)
            T += PRESET["tail"] * G * a * eta / len(A)
    F = {k: ch.smooth(v, dev) for k, v in F.items()}
    T = ch.smooth(T, dev)
    rng = np.random.default_rng([seed, 200])
    noise = {}
    for name, thick in (("inner", thick_inner), ("outer", thick_outer)):
        family, scale, offset, kmin, kper, cfast, cslow = PRESET[name]
        u = ch.zone_field((P, P), cslow, cfast, rng)
        noise[name] = G * ch.zone_noise(u, family, scale, offset, kmin + kper * thick)
    N = {"superficial": noise["inner"], "deep": noise["outer"], "all": np.maximum(noise["inner"], noise["outer"])}
    rho = PRESET["rho"]
    L = {"superficial": np.maximum(F["superficial"], N["superficial"]), "all": np.maximum(F["all"], N["all"])}
    kept = np.where(F["deep"] > rho * T, F["deep"], 0.0)
    flow_gain = PRESET["gains"]["deep"] if ALT else 1.0
    L["deep"] = np.maximum(np.maximum(flow_gain * kept, rho * T), N["deep"])
    L["deep_raw"] = np.maximum(np.maximum(flow_gain * F["deep"], T), N["deep"])
    pics = {}
    for name, value in L.items():
        gain = PRESET["gains"]["deep" if name == "deep_raw" else name]
        if ALT and name in ("deep", "deep_raw"):
            gain = 1.0
        pics[name] = ch.display_spec(value / G, PRESET["white"], PRESET["black"], PRESET["levels"], PRESET["ceiling"], PRESET["jpeg"], gain, PRESET["local"], PRESET["rows"])
    from PIL import Image

    for name, img in pics.items():
        Image.fromarray(img).save(OUT / f"{device}__{net}__{'flow' if flow else 'sat'}{'_alt' if ALT else ''}{TAG}__s{seed}__{name}.png")
    m = mr.measure_scan({k: v.astype(np.float32) for k, v in pics.items()}, dev.pitch_um, dev.measure_as or device)
    keys = ["wide_fwhm_um", "ridge_fwhm_um", "wide_edge_10_90_um", "V", "grey_p50_rel", "grey_p99", "grey_black_share", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "ridge_gap_rel", "density", "skeleton_mm_per_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_area_mm2", "acf_x1", "row_variance_share", "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation"]
    entry = {slab: {k: (float(v[k]) if v.get(k) is not None else None) for k in keys if k in v} for slab, v in m.items()}
    entry["removed_flow_share_of_deep_flow"] = float(((F["deep"] > N["deep"]) & (kept == 0) & (F["deep"] > 0.2 * G)).sum() / max(1, (F["deep"] > 0.2 * G).sum()))
    entry["replica_left_share"] = float(((rho * T > np.maximum(kept, N["deep"])) & (T > 0)).mean())
    results["seeds"].append(entry)
    print(f"seed {seed} done", flush=True)
mean = {}
for slab in results["seeds"][0]:
    if isinstance(results["seeds"][0][slab], dict):
        mean[slab] = {k: float(np.nanmean([s[slab][k] if s[slab].get(k) is not None else np.nan for s in results["seeds"]])) for k in results["seeds"][0][slab]}
results["mean"] = mean
(OUT / f"x4_{device}__{net}__{'flow' if flow else 'sat'}{'_alt' if ALT else ''}{TAG}.json").write_text(json.dumps(results, indent=1, default=float) + "\n")
for slab, values in mean.items():
    print(slab, {k: round(v, 4) for k, v in values.items()})
import resource

print("seconds", round(time.time() - t0, 1), "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0))
