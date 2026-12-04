"""Experiment L: which family of weights for the stand-in loss, and how many noise cells per um of tissue.

AngioVue, units eyes 9001 and 9003, noise seeds 1 and 2. Every form through the judge's measure_picture
(superficial picture), medians over the four pictures beside ROSE-1 (training scans).
"""
import json, sys, time
from dataclasses import replace
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import instrument_stats as st
import octa_render as R
from instrument_stats import ms, rd
from scipy.special import ndtri

REAL = json.loads((HERE / "out/real_reference.json").read_text())["angiovue_3mm"]["slabs"]["superficial"]
V1 = json.loads((HERE / "out/calibration_v1_angiovue_3mm.json").read_text())["floor"]["found"]
dev0 = R.device("angiovue_3mm")
dev0 = replace(dev0, white=1.2224 * 199 / 197, removal_residue=0.05,
               noise_inner=replace(dev0.noise_inner, scale=V1["inner.scale"], cells_min=V1["inner.cells_min"], corr_px=V1["inner.corr_px"]),
               noise_outer=replace(dev0.noise_outer, scale=V1["outer.scale"], cells_min=V1["outer.cells_min"], corr_px=V1["outer.corr_px"]))
RULES = {
    "threshold 0.425": lambda u: (u >= 0.425).astype(float),
    "ramp 0.6": lambda u: np.minimum(1.0, u / 0.6), "ramp 0.8": lambda u: np.minimum(1.0, u / 0.8), "ramp 1.0": lambda u: np.minimum(1.0, u / 1.0),
    "lognormal 0.5": lambda u: np.where(u >= 1, 1.0, 1 - np.exp(-np.exp(ndtri(np.clip(u, 1e-12, 1 - 1e-12))) / 0.5)),
    "lognormal 1.0": lambda u: np.where(u >= 1, 1.0, 1 - np.exp(-np.exp(ndtri(np.clip(u, 1e-12, 1 - 1e-12))) / 1.0)),
}
KEYS = ("skeleton_mm_per_mm2", "density", "grey_p50_rel", "ridge_gap_rel", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "grey_black_share", "zone_area_mm2", "ridge_mm_per_mm2", "V")
rows = {}
t0 = time.time()
for eye in (9001, 9003):
    net = R.load_network(HERE / f"units_ref/networks/{eye}_fovea3mm")
    u = R.strand_hash(net.nodes, net.segments, R.strands(net.segments, len(net.nodes)))
    scene = R.build_scene(net, dev0, weights={name: rule(u) for name, rule in RULES.items()}, label_layers=False)
    print(f"eye {eye}: scene in {time.time() - t0:.0f} s", flush=True)
    for per_um in (0.047, 0.2, 0.4):
        dev = replace(dev0, noise_inner=replace(dev0.noise_inner, cells_per_um=per_um))
        for form in ["all"] + list(RULES):
            for seed in (1, 2):
                img = R.render(scene, seed, form, dev=dev).images["superficial"].astype(np.float32)
                m = ms.measure_picture(img, dev.pitch_um, rd.valid_mask(dev.name, img.shape))
                extra = st.zone_ring(img, dict(m["_aux"]["zone"], _um=dev.pitch_um), rd.valid_mask(dev.name, img.shape), m["V"])
                rows.setdefault((per_um, form), []).append({**{k: m.get(k) for k in KEYS}, **extra})
    print(f"eye {eye}: measured, {time.time() - t0:.0f} s", flush=True)
    del scene
out = {}
print("real", {k: round(REAL[k]["median"], 3) for k in KEYS + ("ring_mean_rel", "ring_black_share")}, "SD", {k: round(REAL[k]["robust_sd"], 3) for k in KEYS})
for (per_um, form), r in rows.items():
    med = {k: float(np.median([x[k] for x in r if x.get(k) is not None])) for k in KEYS + ("ring_mean_rel", "ring_black_share")}
    out[f"{per_um}|{form}"] = med
    print(f"cells/um {per_um:<5} {form:16s} " + " ".join(f"{k.replace('_mm_per_mm2','').replace('ridge_brightness','ridges').replace('_rel','')}={med[k]:.3f}" for k in med))
(HERE / "out/exp_loss_family.json").write_text(json.dumps(out, indent=1) + "\n")
