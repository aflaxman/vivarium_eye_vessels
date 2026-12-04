"""A7: the first checkpoint (T-A18) in the form the final specification gives it.

(a) A synthetic network that a test can build in a few lines (`gate_network` below is the definition that
    the specification quotes): a mesh of 6.5 um capillaries, three vessels of 60 um, an empty disc.
(b) The three bed-coded networks of the measuring judge.

For each: the final chain (looks by height, 8 looks seen, speckle 0.45, flow response off, no noise, no
tails, no motion), the display of 3.11 for angiovue_3mm (white 1.30 V, 84 levels), measured with the
judge's measure_scan. Many seeds: the spread between seeds gives the windows for the mean of four seeds.
With `variants`, the synthetic network is also rendered by wrong chains, to see what the gate catches.

    python a7_gate.py synthetic [SEEDS] [variants]
    python a7_gate.py mesh_2001_3 [SEEDS]
"""
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain2 as c2
from chain2 import ch

import measure_run as mr

KEYS = ["ridge_brightness_rel", "ridge_beading_cv", "wide_grain_cv", "grey_p50_rel"]
MORE = ["V", "ridge_brightness_p10_rel", "density", "skeleton_mm_per_mm2", "wide_fwhm_um", "ridge_fwhm_um", "zone_area_mm2"]


def gate_network():
    """The synthetic network of the first checkpoint. Lengths in mm.

    Capillaries (radius 0.00325, depth 0.030, kind 3): two families of parallel straight lines, at 20 and
    at 110 degrees to the x axis, 0.120 apart, the lines of a family at the signed distances (m + 0.5) x
    0.120 from the origin, m = -24 ... 23; nodes along a line every 0.010 from -2.8 to +2.8; a piece
    between two consecutive nodes is kept when both nodes lie in the square of half side 1.9 and its
    middle lies at least 0.30 from the origin.
    Wide vessels (radius 0.030, depth 0.040, kinds 1, 2, 1): three straight lines, through (0, 0.95) at 8
    degrees, through (0, -0.85) at -6 degrees and through (-1.0, 0) at 96 degrees, nodes every 0.010 from
    -2.8 to +2.8 along each, pieces kept when both nodes lie in the square.
    No speeds (NaN): the flow response does not act."""
    nodes, segs = [], []
    t = np.arange(-2.8, 2.8 + 1e-9, 0.010)

    def line(point, angle_deg, radius, depth, kind, hole):
        a = np.deg2rad(angle_deg)
        x, y = point[0] + t * np.cos(a), point[1] + t * np.sin(a)
        inside = (np.abs(x) <= 1.9) & (np.abs(y) <= 1.9)
        base = len(nodes)
        nodes.extend(zip(x, y, np.full(len(t), depth)))
        for i in range(len(t) - 1):
            if not (inside[i] and inside[i + 1]):
                continue
            if hole and np.hypot(0.5 * (x[i] + x[i + 1]), 0.5 * (y[i] + y[i + 1])) < 0.30:
                continue
            segs.append((base + i, base + i + 1, radius, kind))

    for angle in (20.0, 110.0):
        a = np.deg2rad(angle)
        normal = np.array([-np.sin(a), np.cos(a)])
        for m in range(-24, 24):
            line((m + 0.5) * 0.120 * normal, angle, 0.00325, 0.030, 3, True)
    line((0.0, 0.95), 8.0, 0.030, 0.040, 1, False)
    line((0.0, -0.85), -6.0, 0.030, 0.040, 2, False)
    line((-1.0, 0.0), 96.0, 0.030, 0.040, 1, False)
    nodes = pd.DataFrame(nodes, columns=["x", "y", "depth"])
    segs = pd.DataFrame(segs, columns=["a", "b", "radius", "kind"])
    segs["speed"] = np.nan
    return nodes, segs


def render(sig3, dev, seed, cv=0.45, looks_max=8.0):
    F, _ = c2.project_looks(sig3, dev, cv, seed, slabs={"superficial": dev.slabs["superficial"]}, looks_max=looks_max)
    pic = ch.display_spec(ch.smooth(F["superficial"], dev) / ch.plateau_gain(cv, 8), 1.30, 0.0, 84, 255)
    m = mr.measure_scan({"superficial": pic.astype(np.float32)}, dev.pitch_um, "angiovue_3mm")["superficial"]
    return {k: (float(m[k]) if m.get(k) is not None else float("nan")) for k in KEYS + MORE}


def stats(rows):
    out = {}
    for k in KEYS + MORE:
        v = np.array([r[k] for r in rows], float)
        out[k] = {"mean": float(np.nanmean(v)), "sd": float(np.nanstd(v, ddof=1)) if len(v) > 1 else float("nan"), "min": float(np.nanmin(v)), "max": float(np.nanmax(v))}
    fours = [{k: float(np.mean([r[k] for r in rows[i : i + 4]])) for k in KEYS} for i in range(0, len(rows) - 3, 4)]
    out["means_of_four"] = fours
    return out


which = sys.argv[1]
n_seeds = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 16
variants = "variants" in sys.argv[2:]
dev = ch.DEVICES["angiovue_3mm"]
t0 = time.time()
if which == "synthetic":
    nodes, segments = gate_network()
    print("synthetic network:", len(nodes), "nodes,", len(segments), "pieces;", int((segments.kind == 3).sum()), "capillary pieces", flush=True)
else:
    nodes, segments, meta = ch.load_cached(which)
cover, _, looks, info = c2.occupancy_looks(nodes, segments, dev)
sig3 = c2.signals_looks(cover, None, looks, dev)
rows = [render(sig3, dev, seed) for seed in range(1, n_seeds + 1)]
result = {"network": which, "segments": int(len(segments)), "seeds": n_seeds, "final": stats(rows), "rows": rows}
print(which, "final chain,", n_seeds, "seeds,", round(time.time() - t0, 1), "s")
for k in KEYS + MORE:
    e = result["final"][k]
    print(f"   {k:26s} mean {e['mean']:.4f}  SD between seeds {e['sd']:.4f}  range {e['min']:.4f} to {e['max']:.4f}")
fours = result["final"]["means_of_four"]
print("   means of four seeds:", "; ".join(" ".join(f"{f[k]:.4f}" for k in KEYS) for f in fours))
if variants:
    result["variants"] = {}
    tests = {
        "speckle_cv 0.35": dict(cv=0.35),
        "speckle_cv 0.55": dict(cv=0.55),
        "no limit on the looks": dict(looks_max=np.inf),
    }
    for name, kw in tests.items():
        r = [render(sig3, dev, seed, **kw) for seed in range(1, 5)]
        result["variants"][name] = {k: float(np.mean([x[k] for x in r])) for k in KEYS}
    sig_cells = c2.signals_looks(cover, None, None, dev)
    r = [render(sig_cells, dev, seed) for seed in range(1, 5)]
    result["variants"]["one look per touched cell, 8 cells seen"] = {k: float(np.mean([x[k] for x in r])) for k in KEYS}
    r = [render(sig_cells, dev, seed, looks_max=np.inf) for seed in range(1, 5)]
    result["variants"]["version 1 (one look per cell, no limit)"] = {k: float(np.mean([x[k] for x in r])) for k in KEYS}
    for name, changed in (("overlap B 0.60", replace(dev, b=0.60)), ("beam 11.8 um", replace(dev, beam_fwhm_um=11.8)), ("no travel of the beam", replace(dev, scan_duty=0.0)), ("smooth_px 0.8", replace(dev, smooth_px=0.8)), ("speckle_corr 0.5", replace(dev, speckle_corr=0.5)), ("one volume", replace(dev, volumes=1))):
        s3 = c2.signals_looks(cover, None, looks, changed)
        r = [render(s3, changed, seed) for seed in range(1, 5)]
        result["variants"][name] = {k: float(np.mean([x[k] for x in r])) for k in KEYS}
    print("   wrong chains, mean of four seeds (ridges, beading, grain, median):")
    for name, e in result["variants"].items():
        print(f"      {name:42s} " + " ".join(f"{e[k]:.4f}" for k in KEYS))
(Path(__file__).resolve().parent.parent / "out" / f"a7_gate_{which}.json").write_text(json.dumps(result, indent=1) + "\n")
print("seconds", round(time.time() - t0, 1))
