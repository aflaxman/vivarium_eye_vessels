"""X10: the chain with slabs cut from real surfaces, as section 3.9 specifies and no experiment has run.

Networks of the units design with their own depths and their layer file (the layer model that the capillary
specification took over); the outer boundaries by the formulas of its version 2. Slab bounds on the A-scan
grid from the surfaces, a cell in a slab if top <= centre < bottom (3.7), the depth axis from the file (3.1),
zone noise with K from the thickness of the zone (3.9), tails, removal, display as in x4_compose.py.

    python x10_surfaces_render.py NET DEVICE [flow] [alt]      NET: units_2001_3, units_57_3, units_2001_6
"""
import json
import resource
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.interpolate import RegularGridInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import measure_run as mr

net, device = sys.argv[1], sys.argv[2]
flow = "flow" in sys.argv[3:]
ALT = "alt" in sys.argv[3:]
PR = "pr" in sys.argv[3:]  # remedy tried: in situ flow of a deeper slab is kept only where it is above the flow above it
OUT = Path(__file__).resolve().parent.parent / "x10"
OUT.mkdir(exist_ok=True)
PREFIX = {"units_2001_3": "units/networks/2001_fovea3mm", "units_57_3": "units/networks/57_fovea3mm", "units_2001_6": "units/networks/2001_fovea6mm"}[net]

exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))  # PRESETS: the numbers of 3.7 to 3.11
PRESET = PRESETS[device]
dev = ch.DEVICES[device]
CV = dev.speckle_cv
G = ch.plateau_gain(CV)
t0 = time.time()

nodes = pd.read_parquet(f"{ch.DESIGN / PREFIX}_nodes.parquet")
segments = pd.read_parquet(f"{ch.DESIGN / PREFIX}_segments.parquet")
meta = json.loads(Path(f"{ch.DESIGN / PREFIX}.json").read_text())
layers = dict(np.load(f"{ch.DESIGN / PREFIX}_layers.npz"))
cx, cy = meta["field"]["centre"]
P, p = dev.pixels, dev.pitch_um / 1000.0
half = dev.field_mm / 2
xs = cx - half + (np.arange(P) + 0.5) * p
ys = cy + half - (np.arange(P) + 0.5) * p
gx, gy = np.meshgrid(xs, ys)


def surface(key):
    f = RegularGridInterpolator((layers["y"], layers["x"]), 1000.0 * layers[key].astype(float), bounds_error=False, fill_value=None)
    return f(np.stack([gy, gx], axis=-1))


ipl_inl, opl_onl, bm = surface("z_ipl_inl"), surface("z_opl_onl"), surface("z_rpe")
r_mm = np.hypot(gx, gy)
rpe = bm - 0.25 * (80.0 + 9.0 * np.exp(-((r_mm / 0.5) ** 2)))  # capillary specification, version 2, section 2.1
if device.startswith("plex"):
    zeiss_opl = rpe - 110.0
    cut, bottom = 0.7 * zeiss_opl, zeiss_opl
else:
    cut, bottom = ipl_inl - 9.0, opl_onl + 9.0
bottom = np.maximum(bottom, cut)
NEG = np.full((P, P), -1e9)
bounds = {"superficial": (NEG, cut), "deep": (cut, bottom), "all": (NEG, bottom)}

z_um = 1000.0 * nodes["depth"].to_numpy(float)
r_um = 1000.0 * segments["radius"].to_numpy(float)
za, zb = z_um[segments["a"].to_numpy()], z_um[segments["b"].to_numpy()]
z_top = min(-10.0, float(np.nanmin(np.minimum(za, zb) - r_um)))
z_bottom = max(float(opl_onl.max()) + 20.0, float(bottom.max()), float(np.nanmax(np.maximum(za, zb) + r_um)))
z0 = 5.0 * np.floor(z_top / 5.0)
cells = int(np.ceil((z_bottom - z0) / 5.0))
dev = replace(dev, z0_um=float(z0), cells=cells)
print(f"depth axis {z0:.0f} to {z0 + 5 * cells:.0f} um, {cells} cells", flush=True)

cover, moving, info = ch.occupancy(nodes, segments, dev, flow=flow, centre=(cx, cy))
sig = ch.signals(cover, moving, dev)
lumen_all = float((cover.max(axis=0) > 127).mean())
del cover, moving
print("built", info, round(time.time() - t0, 1), "s", flush=True)
centre = (dev.z0_um + ch.DZ_UM * (np.arange(dev.cells) + 0.5))[:, None, None]


def project(seed, cv, which):
    out = {name: np.zeros((P, P)) for name in which}
    for volume, s in enumerate(sig):
        rng = np.random.default_rng([seed, volume])
        value = s * ch.speckle_field(s.shape, cv, dev.speckle_corr, rng, 2 if volume == 0 else 1) if cv > 0 else s
        for name, (top, bot) in which.items():
            mask = (centre >= top[None]) & (centre < bot[None])
            out[name] += np.where(mask, value, 0.0).max(axis=0) / len(sig)
    return out


inner = np.maximum(cut, 0.0)
outer = np.maximum(bottom - np.maximum(cut, 0.0), 0.0)
results = {"device": device, "net": net, "flow": flow, "alt": ALT, "pr": PR, "cells": cells, "plateau_gain": G, "lumen_fraction": lumen_all, "seeds": []}
keys = ["wide_fwhm_um", "ridge_fwhm_um", "V", "grey_p50_rel", "grey_p99", "grey_black_share", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "ridge_gap_rel", "density", "skeleton_mm_per_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_area_mm2", "acf_x1", "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation"]
for seed in (1, 2, 3):
    F = project(seed, CV, bounds)
    if ALT:
        T = PRESET["tail"] * project(seed + 1000, CV, {"above": (NEG, cut)})["above"]
    else:
        T = np.zeros((P, P))
        for volume, s in enumerate(sig):
            a = np.where(centre < cut[None], s, 0.0).max(axis=0)
            rng = np.random.default_rng([seed, 100 + volume])
            T += PRESET["tail"] * G * a * ch.speckle_field(a.shape, CV, dev.speckle_corr, rng, 1 if volume == 0 else 0) / len(sig)
    F = {k: ch.smooth(v, dev) for k, v in F.items()}
    T = ch.smooth(T, dev)
    rng = np.random.default_rng([seed, 200])
    noise = {}
    for name, thick in (("inner", inner), ("outer", outer)):
        family, scale, offset, kmin, kper, cfast, cslow = PRESET[name]
        noise[name] = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, rng), family, scale, offset, kmin + kper * thick)
    N = {"superficial": noise["inner"], "deep": noise["outer"], "all": np.maximum(noise["inner"], noise["outer"])}
    rho = PRESET["rho"]
    L = {"superficial": np.maximum(F["superficial"], N["superficial"]), "all": np.maximum(F["all"], N["all"])}
    keep = F["deep"] > rho * T
    if PR:
        keep &= F["deep"] > 1.0 * F["superficial"]
    kept = np.where(keep, F["deep"], 0.0)
    flow_gain = PRESET["gains"]["deep"] if ALT else 1.0
    L["deep"] = np.maximum(np.maximum(flow_gain * kept, rho * T), N["deep"])
    L["deep_raw"] = np.maximum(np.maximum(flow_gain * F["deep"], T), N["deep"])
    pics = {}
    for name, value in L.items():
        gain = PRESET["gains"]["deep" if name == "deep_raw" else name]
        if ALT and name in ("deep", "deep_raw"):
            gain = 1.0
        pics[name] = ch.display_spec(value / G, PRESET["white"], PRESET["black"], PRESET["levels"], PRESET["ceiling"], PRESET["jpeg"], gain, PRESET["local"], PRESET["rows"])
        Image.fromarray(pics[name]).save(OUT / f"{device}__{net}__{'flow' if flow else 'sat'}{'_alt' if ALT else ''}{'_pr' if PR else ''}__s{seed}__{name}.png")
    m = mr.measure_scan({k: v.astype(np.float32) for k, v in pics.items()}, dev.pitch_um, device)
    entry = {slab: {k: (float(v[k]) if v.get(k) is not None else None) for k in keys if k in v} for slab, v in m.items()}
    results["seeds"].append(entry)
    print(f"seed {seed} done", flush=True)
mean = {slab: {k: float(np.nanmean([s[slab][k] if s[slab].get(k) is not None else np.nan for s in results["seeds"]])) for k in results["seeds"][0][slab]} for slab in results["seeds"][0]}
results["mean"] = mean
(OUT / f"x10_{device}__{net}__{'flow' if flow else 'sat'}{'_alt' if ALT else ''}{'_pr' if PR else ''}.json").write_text(json.dumps(results, indent=1, default=float) + "\n")
for slab, values in mean.items():
    print(slab, {k: round(v, 4) for k, v in values.items()})
print("seconds", round(time.time() - t0, 1), "peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0))
