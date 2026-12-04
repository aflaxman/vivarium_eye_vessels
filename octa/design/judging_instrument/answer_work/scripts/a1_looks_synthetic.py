"""A1: the looks of a lumen, on synthetic vessels (tests of HA1 and HA3).

Part 1 (calibre): straight vessels of 12 to 100 um lumen whose top lies 6 um under the ILM (the attacker's
X3). Read: the axis in the projection over all depths, and in a slab that begins 50 um under the ILM (the
lower part of the lumen alone: what a deep slab would show of a trunk that reaches into it), both over
plateau_gain(8 looks).
Part 2 (phase): parallel capillaries of 6.5, 5.0 and 8.0 um at depths 60 + u um, u = 0 ... 4.75 (the attacker's
X1), over the plateau of a 60 um vessel.

Variants of the speckle step:
  cells          every touched cell one look (E3; version 1 of the specification)
  cells_max8     the same, and an A-scan sees the first 8 cells of blood only
  exp25, exp50   every touched cell one look; the signal falls as exp(-blood above / 25 or 50 um)
  frac           looks by height (1 + d / 5 um), no limit
  frac_max8      looks by height, and an A-scan sees the first 8 looks of blood only

    python a1_looks_synthetic.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain2 as c2
from chain2 import ch

OUT = Path(__file__).resolve().parent.parent / "out" / "a1_looks_synthetic.json"
CV = 0.45
G8 = ch.plateau_gain(CV, 8)
VARIANTS = {
    "cells": dict(frac=False, looks_max=np.inf, atten_um=np.inf),
    "cells_max8": dict(frac=False, looks_max=8.0, atten_um=np.inf),
    "exp25": dict(frac=False, looks_max=np.inf, atten_um=25.0),
    "exp50": dict(frac=False, looks_max=np.inf, atten_um=50.0),
    "frac": dict(frac=True, looks_max=np.inf, atten_um=np.inf),
    "frac_max8": dict(frac=True, looks_max=8.0, atten_um=np.inf),
}
SEEDS = range(1, 9)
t0 = time.time()
result = {"cv": CV, "plateau_gain_8": G8, "gain_by_looks": {str(n): ch.plateau_gain(CV, n) for n in (1, 1.3, 2, 2.3, 2.6, 3, 4, 5, 7, 8, 9, 12, 16, 21)}}
print("expected largest of n looks:", {k: round(v, 3) for k, v in result["gain_by_looks"].items()})


def lines(dev, rows, depths_um, radius_um, step_mm=0.01):
    p = dev.pitch_um / 1000.0
    half = dev.field_mm / 2
    xs = np.arange(-half - 0.05, half + 0.05 + 1e-9, step_mm)
    nodes, segs = [], []
    for row, z, r in zip(rows, depths_um, radius_um):
        y = half - (row + 0.5) * p
        base = len(nodes)
        nodes += [(x, y, z / 1000.0) for x in xs]
        segs += [(base + i, base + i + 1, r / 1000.0) for i in range(len(xs) - 1)]
    return pd.DataFrame(nodes, columns=["x", "y", "depth"]), pd.DataFrame(segs, columns=["a", "b", "radius"])


def run(dev, nodes, segs, rows, slabs):
    cover, _, looks, _ = c2.occupancy_looks(nodes, segs, dev)
    out = {}
    for name, v in VARIANTS.items():
        sig3 = c2.signals_looks(cover, None, looks if v["frac"] else None, dev)
        acc = {s: np.zeros(len(rows)) for s in slabs}
        cvs = {s: np.zeros(len(rows)) for s in slabs}
        for seed in SEEDS:
            F, C = c2.project_looks(sig3, dev, CV, seed, slabs=slabs, looks_max=v["looks_max"], atten_um=v["atten_um"])
            for s in slabs:
                pic = ch.smooth(F[s], dev)
                for i, r in enumerate(rows):
                    line = pic[r, 20:-20]
                    acc[s][i] += line.mean() / len(SEEDS)
                    cvs[s][i] += line.std() / max(line.mean(), 1e-9) / len(SEEDS)
        out[name] = {s: {"mean": acc[s].tolist(), "cv": cvs[s].tolist()} for s in slabs}
    return out


# ---------------------------------------------------------------- part 1: calibre
for device in ("angiovue_3mm", "angiovue_6mm_hd"):
    base = ch.DEVICES[device]
    diam = [12, 20, 30, 40, 60, 80, 100]
    rows, row = [], 10
    for d in diam:
        row += int(np.ceil((d / 2 + 60) / base.pitch_um)) + 2
        rows.append(row)
        row += int(np.ceil((d / 2 + 60) / base.pitch_um)) + 2
    nodes, segs = lines(base, rows, [d / 2 + 6.0 for d in diam], [d / 2 for d in diam])
    slabs = {"all": (-10.0, 200.0), "below50": (50.0, 200.0)}
    dev = ch.Device(base.name, base.field_mm, base.pixels, base.volumes, base.tau_ms, base.smooth_px, slabs, speckle_corr=base.speckle_corr)
    res = run(dev, nodes, segs, rows, slabs)
    result[f"calibre_{device}"] = {"lumen_um": diam, **{name: {"axis_over_g8": (np.array(e["all"]["mean"]) / G8).tolist(), "grain_cv": e["all"]["cv"], "below50_over_g8": (np.array(e["below50"]["mean"]) / G8).tolist()} for name, e in res.items()}}
    print(f"\n{device}: axis over plateau_gain(8) for lumens {diam} um  |  the same in a slab that begins 50 um under the ILM (60, 80, 100 um)")
    for name, e in result[f"calibre_{device}"].items():
        if name == "lumen_um":
            continue
        print(f"  {name:11s} " + " ".join(f"{v:.3f}" for v in e["axis_over_g8"]) + "  | " + " ".join(f"{v:.3f}" for v in e["below50_over_g8"][-3:]) + "  | grain " + " ".join(f"{v:.3f}" for v in e["grain_cv"][3:]))
    print("  seconds", round(time.time() - t0, 1), flush=True)

# ---------------------------------------------------------------- part 2: phase
base = ch.DEVICES["angiovue_3mm"]
for lumen in (6.5, 5.0, 8.0):
    phases = np.arange(0, 5, 0.25)
    rows = [20 + 12 * i for i in range(len(phases))] + [20 + 12 * len(phases) + 12]
    nodes, segs = lines(base, rows, list(60.0 + phases) + [50.0], [lumen / 2] * len(phases) + [30.0])
    slabs = {"all": (-10.0, 200.0)}
    dev = ch.Device(base.name, base.field_mm, base.pixels, base.volumes, base.tau_ms, base.smooth_px, slabs, speckle_corr=base.speckle_corr)
    res = run(dev, nodes, segs, rows, slabs)
    entry = {"phase_um": phases.tolist()}
    print(f"\ncapillary of {lumen} um at depth 60 + u: ridge over the plateau of a 60 um vessel, least and greatest over u; beading (CV along), least and greatest")
    for name, e in res.items():
        mean = np.array(e["all"]["mean"])
        cv = np.array(e["all"]["cv"])
        rel = mean[:-1] / mean[-1]
        entry[name] = {"ridge_over_plateau": rel.tolist(), "cv_along": cv[:-1].tolist(), "plateau_over_g8": float(mean[-1] / G8)}
        print(f"  {name:11s} ridge {rel.min():.3f} to {rel.max():.3f} (ratio {rel.max() / rel.min():.3f}, mean {rel.mean():.3f});  beading {cv[:-1].min():.3f} to {cv[:-1].max():.3f};  plateau of 60 um over g8 {mean[-1] / G8:.3f}")
    result[f"phase_lumen_{lumen}"] = entry
    print("  seconds", round(time.time() - t0, 1), flush=True)
OUT.write_text(json.dumps(result, indent=1) + "\n")
