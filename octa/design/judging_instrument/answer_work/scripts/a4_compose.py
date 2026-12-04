"""A4: the composition as the final specification has it, on networks with their own depths and surfaces.

Built on the attacker's X10 (slabs cut from the layer file of the units design, depth axis from the file).
What differs from version 1 of the specification, each switchable so that one change can be seen alone:

  looks      looks by height and "the first 8 looks of blood" (3.7); off: one look per touched cell, no limit
  tail       T = tail_weight x a second speckled projection of the cells above the slab (3.8);
             off: tail_weight x plateau_gain x noise-free signal above x eta (version 1)
  gain       the gain of a slab multiplies its in situ flow only (3.9); off: the whole slab (version 1)
  sat-cells  K = cells_min + (cells_full - cells_min)(1 - exp(-(thickness - floor) / h)) (the attack's remedy for
             fault 9, tried and not taken); default: the straight line in the thickness (version 1)
  white      Triton: a white per picture (99th percentile of the superficial picture at grey 240, clip at 255);
             off: white 0.89 / 0.93 with a ceiling at 240 (version 1)
  cap        the ramp of the occupancy not above the width of the lumen (A10); default: as every earlier run

    python a4_compose.py NET DEVICE [flow] [v1] [no-looks] [no-tail] [no-gain] [sat-cells] [no-white] [cv=0.45] [b=0.32]
                         [lmax=8] [local=0.35] [seeds=3] [start]
    start: speckle, B and looks as the final specification starts each preset
    NET: units_2001_3, units_57_3, units_2001_6
"""
import io
import json
import resource
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi
from scipy.interpolate import RegularGridInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain2 as c2
from chain2 import ch

import measure_run as mr
import pieces_lib as pl
import realdata as rd

args = sys.argv[1:]
net, device = args[0], args[1]
flags = set(args[2:])
V1 = "v1" in flags
flow = "flow" in flags
LOOKS = not (V1 or "no-looks" in flags)
TAIL = not (V1 or "no-tail" in flags)
GAIN = not (V1 or "no-gain" in flags)
CELLS = "sat-cells" in flags  # the saturating cell law of the attack; the straight line of version 1 is the default (kept: log, 09:04)
WHITE = not (V1 or "no-white" in flags)
CAP = "cap" in flags  # A10: the ramp of the occupancy capped at the width of the lumen
opt = {a.split("=")[0]: a.split("=")[1] for a in flags if "=" in a}
# "start": the start values of the final specification (3.4, 3.7) where they differ from version 1's
START = {"angiovue_3mm": {}, "angiovue_6mm_hd": {"lmax": "12"}, "triton_3mm": {"cv": "0.30", "b": "0.50"}, "triton_6mm": {"cv": "0.30"},
         "plex_3mm": {"cv": "0.30", "b": "0.55"}, "plex_6mm": {"cv": "0.30"}}
if "start" in flags:
    opt = {**START[device], **opt}
SEEDS = range(1, 1 + int(opt.get("seeds", 3)))
OUT = Path(__file__).resolve().parent.parent / "out" / "a4"
OUT.mkdir(parents=True, exist_ok=True)
PREFIX = {"units_2001_3": "units/networks/2001_fovea3mm", "units_57_3": "units/networks/57_fovea3mm", "units_2001_6": "units/networks/2001_fovea6mm"}[net]
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))  # PRESETS of version 1, sections 3.7 to 3.11
PRESET = dict(PRESETS[device])
if "local" in opt:
    PRESET["local"] = (float(opt["local"]), PRESET["local"][1] if PRESET["local"][1] else 6.0)
dev = ch.DEVICES[device]
if "b" in opt:
    dev = replace(dev, b=float(opt["b"]))
CV = float(opt.get("cv", dev.speckle_cv))
G = ch.plateau_gain(CV, float(opt.get("lmax", 8.0)))
LOOKS_MAX = float(opt.get("lmax", 8.0)) if LOOKS else np.inf
NOMINAL = {"inner": 102.0, "outer": 88.0}  # um: the thickness the export designer's tissue cells belong to
SCALE = {"inner": float(opt.get("hin", 12.0)), "outer": float(opt.get("hout", 14.0))}  # um: thickness_scale_um
FLOOR = {"inner": float(opt.get("fin", 0.0)), "outer": float(opt.get("fout", 18.0))}  # um: thickness_floor_um
tag = "__".join([device, net, "flow" if flow else "sat"] + sorted(f for f in flags if f not in ("flow",)))
t0 = time.time()

nodes = pd.read_parquet(f"{ch.DESIGN / PREFIX}_nodes.parquet")
segments = pd.read_parquet(f"{ch.DESIGN / PREFIX}_segments.parquet")
meta = json.loads(Path(f"{ch.DESIGN / PREFIX}.json").read_text())
layers = dict(np.load(f"{ch.DESIGN / PREFIX}_layers.npz"))
cx, cy = meta["field"]["centre"]
P, p = dev.pixels, dev.pitch_um / 1000.0
half = dev.field_mm / 2
gx, gy = np.meshgrid(cx - half + (np.arange(P) + 0.5) * p, cy + half - (np.arange(P) + 0.5) * p)


def surface(key):
    f = RegularGridInterpolator((layers["y"], layers["x"]), 1000.0 * layers[key].astype(float), bounds_error=False, fill_value=None)
    return f(np.stack([gy, gx], axis=-1))


ipl_inl, opl_onl, bm = surface("z_ipl_inl"), surface("z_opl_onl"), surface("z_rpe")
rpe = bm - 0.25 * (80.0 + 9.0 * np.exp(-((np.hypot(gx, gy) / 0.5) ** 2)))  # capillary specification, version 2, 2.1
if device.startswith("plex"):
    cut, bottom = 0.7 * (rpe - 110.0), rpe - 110.0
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
dev = replace(dev, z0_um=float(z0), cells=int(np.ceil((z_bottom - z0) / 5.0)))
print(f"{tag}: depth axis {z0:.0f} to {z0 + 5 * dev.cells:.0f} um, {dev.cells} cells; looks {LOOKS} tail {TAIL} gain {GAIN} cells {CELLS} white {WHITE} cv {CV}", flush=True)

cover, moving, looks, info = c2.occupancy_looks(nodes, segments, dev, flow=flow, centre=(cx, cy), cap=CAP)
t_occ = time.time() - t0
sig3 = c2.signals_looks(cover, moving, looks if LOOKS else None, dev)
del cover, moving, looks
t_sig = time.time() - t0 - t_occ
print("built", info, f"occupancy {t_occ:.1f} s, beam and law {t_sig:.1f} s", flush=True)
centre = (dev.z0_um + ch.DZ_UM * (np.arange(dev.cells) + 0.5))[:, None, None]
thick = {"inner": np.maximum(cut, 0.0), "outer": np.maximum(bottom - np.maximum(cut, 0.0), 0.0)}


def cells_of(zone):
    family, scale, offset, kmin, kper, cfast, cslow = PRESET[zone]
    if not CELLS:
        return kmin + kper * thick[zone]
    kfull = kmin + kper * NOMINAL[zone]
    return kmin + (kfull - kmin) * (1.0 - np.exp(-np.maximum(thick[zone] - FLOOR[zone], 0.0) / SCALE[zone]))


def show(value_v, white, gain=1.0):
    return ch.display_spec(value_v, white, PRESET["black"], PRESET["levels"], PRESET["ceiling"] if not (WHITE and device.startswith("triton")) else 255, PRESET["jpeg"], gain, PRESET["local"], PRESET["rows"])


keys = ["wide_fwhm_um", "ridge_fwhm_um", "V", "grey_p50_rel", "grey_p99", "grey_black_share", "grey_saturated_share", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "ridge_gap_rel", "density", "skeleton_mm_per_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_area_mm2", "acf_x1", "row_variance_share", "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation"]
results = {"tag": tag, "device": device, "net": net, "flow": flow, "cells": dev.cells, "cv": CV, "plateau_gain": G, "switches": {"looks": LOOKS, "tail": TAIL, "gain": GAIN, "cells": CELLS, "white": WHITE}, "occupancy_s": t_occ, "beam_law_s": t_sig, "seeds": []}
pieces = []
t_acq = 0.0
for seed in SEEDS:
    t1 = time.time()
    F, C = c2.project_looks(sig3, dev, CV, seed, slabs=bounds, looks_max=LOOKS_MAX)
    if TAIL:
        T = PRESET["tail"] * c2.project_looks(sig3, dev, CV, seed, slabs={"above": (NEG, cut)}, looks_max=LOOKS_MAX, stream=7)[0]["above"]
    else:
        T = np.zeros((P, P))
        for volume, (s, o, lk) in enumerate(sig3):
            phi, _ = c2.seen_looks(o, lk, LOOKS_MAX)
            a = np.where((centre < cut[None]) & (phi > 0), s, 0.0).max(axis=0)
            rng = np.random.default_rng([seed, 100 + volume])
            T += PRESET["tail"] * G * a * ch.speckle_field(a.shape, CV, dev.speckle_corr, rng, 1 if volume == 0 else 0) / len(sig3)
    F = {k: ch.smooth(v, dev) for k, v in F.items()}
    T = ch.smooth(T, dev)
    rng = np.random.default_rng([seed, 200])
    noise = {}
    for zone in ("inner", "outer"):
        family, scale, offset, kmin, kper, cfast, cslow = PRESET[zone]
        noise[zone] = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, rng), family, scale, offset, cells_of(zone))
    N = {"superficial": noise["inner"], "deep": noise["outer"], "all": np.maximum(noise["inner"], noise["outer"])}
    rho = PRESET["rho"]
    gd, ga = PRESET["gains"]["deep"], PRESET["gains"]["all"]
    kept = np.where(F["deep"] > rho * T, F["deep"], 0.0)
    if GAIN:
        L = {"superficial": np.maximum(F["superficial"], N["superficial"]), "all": np.maximum(ga * F["all"], N["all"]), "deep": np.maximum(np.maximum(gd * kept, rho * T), N["deep"]), "deep_raw": np.maximum(np.maximum(gd * F["deep"], T), N["deep"])}
        gains = {k: 1.0 for k in L}
    else:
        L = {"superficial": np.maximum(F["superficial"], N["superficial"]), "all": np.maximum(F["all"], N["all"]), "deep": np.maximum(np.maximum(kept, rho * T), N["deep"]), "deep_raw": np.maximum(np.maximum(F["deep"], T), N["deep"])}
        gains = {"superficial": 1.0, "all": ga, "deep": gd, "deep_raw": gd}
    if WHITE and device.startswith("triton"):
        white = float(np.percentile(L["superficial"] / G, 99.0)) * 255.0 / 240.0
    else:
        white = PRESET["white"]
    pics = {name: show(value / G, white, gains[name]) for name, value in L.items()}
    t_acq += time.time() - t1
    for name, img in pics.items():
        Image.fromarray(img).save(OUT / f"{tag}__s{seed}__{name}.png")
    m = mr.measure_scan({k: v.astype(np.float32) for k, v in pics.items()}, dev.pitch_um, device)
    entry = {slab: {k: (float(v[k]) if v.get(k) is not None else None) for k in keys if k in v} for slab, v in m.items()}
    entry["white_v"] = white
    entry["replica_left_share"] = float(((rho * T > np.maximum(kept, N["deep"])) & (T > 0)).mean())
    results["seeds"].append(entry)
    sup = pics["superficial"].astype(np.float32)
    pieces += pl.pieces(sup, dev.pitch_um, rd.valid_mask(device, sup.shape))
    print(f"seed {seed} done", flush=True)
mean = {slab: {k: float(np.nanmean([s[slab][k] if s[slab].get(k) is not None else np.nan for s in results["seeds"]])) for k in results["seeds"][0][slab]} for slab in ("superficial", "deep", "deep_raw", "all")}
results["mean"] = mean
results["white_v"] = float(np.mean([s["white_v"] for s in results["seeds"]]))
results["plateau_against_width"] = pl.width_slope(pieces)
results["acquisition_s"] = t_acq / len(SEEDS)
results["peak_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
results["seconds"] = time.time() - t0
(OUT / f"a4_{tag}.json").write_text(json.dumps(results, indent=1, default=float) + "\n")
for slab, values in mean.items():
    print(slab, {k: round(v, 4) for k, v in values.items()})
print("white", round(results["white_v"], 3), "| plateau against width", results["plateau_against_width"], "| replica left", round(float(np.mean([s["replica_left_share"] for s in results["seeds"]])), 3))
print("seconds", round(results["seconds"], 1), "acquisition", round(results["acquisition_s"], 2), "peak MB", round(results["peak_mb"]))
