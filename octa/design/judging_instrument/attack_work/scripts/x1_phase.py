"""X1: does the brightness of a capillary depend on where its lumen lies in the 5 um raster of depth cells?

Part A: parallel capillaries of 6.5 um, each at its own depth 60 + u um (u = 0 ... 4.75), and one vessel of
60 um for the plateau; A3 chain, speckle 0.45, 8 seeds; mean along each capillary of the smoothed picture.
Part B: how many cells a capillary touches in the judge's bed-coded networks (on which speckle 0.45 was
found) and in the designs' own networks (true depths).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch

OUT = Path(__file__).resolve().parent.parent / "x1_phase.json"
dev = ch.DEVICES["angiovue_3mm"]
p = dev.pitch_um / 1000.0
half = dev.field_mm / 2


def lines(rows, depths_um, radius_um, step_mm=0.01):
    """Horizontal vessels through the centres of the given picture rows."""
    xs = np.arange(-half - 0.05, half + 0.05 + 1e-9, step_mm)
    nodes, segs = [], []
    for row, z, r in zip(rows, depths_um, radius_um):
        y = half - (row + 0.5) * p
        base = len(nodes)
        nodes += [(x, y, z / 1000.0) for x in xs]
        segs += [(base + i, base + i + 1, r / 1000.0) for i in range(len(xs) - 1)]
    nodes = pd.DataFrame(nodes, columns=["x", "y", "depth"])
    segs = pd.DataFrame(segs, columns=["a", "b", "radius"])
    return nodes, segs


result = {}
for lumen in (6.5, 5.0, 8.0):
    phases = np.arange(0, 5, 0.25)
    rows = [20 + 12 * i for i in range(len(phases))]
    wide_row = 20 + 12 * len(phases) + 12
    nodes, segs = lines(rows + [wide_row], list(60.0 + phases) + [50.0], [lumen / 2] * len(phases) + [30.0])
    cover, _, info = ch.occupancy(nodes, segs, dev)
    sig = ch.signals(cover, None, dev)
    cells = [int((cover[:, ch.MARGIN + 4 * r + 2, 600] > 0).sum()) for r in rows]
    clean = ch.smooth(ch.clean_projection(sig, dev)["superficial"], dev)
    acc = np.zeros((len(rows) + 1,))
    cvs = np.zeros((len(rows) + 1,))
    seeds = range(1, 9)
    for seed in seeds:
        pic = ch.smooth(ch.project(sig, dev, 0.45, seed, noise_scale=0.0)["superficial"], dev)
        for i, r in enumerate(rows + [wide_row]):
            line = pic[r, 20:-20]
            acc[i] += line.mean() / len(seeds)
            cvs[i] += line.std() / line.mean() / len(seeds)
    plateau = acc[-1]
    table = [{"phase_um": float(u), "cells_under_axis": c, "ridge_over_plateau": float(a / plateau), "cv_along": float(cv), "clean": float(clean[r, 20:-20].mean())} for u, c, a, cv, r in zip(phases, cells, acc, cvs, rows)]
    result[f"lumen_{lumen}"] = {"plateau_linear": float(plateau), "plateau_gain_8": ch.plateau_gain(0.45), "by_phase": table}
    v = np.array([t["ridge_over_plateau"] for t in table])
    print(f"lumen {lumen} um: plateau {plateau:.3f}; ridge over plateau by phase: min {v.min():.3f} max {v.max():.3f} ratio {v.max() / v.min():.3f}")
    for t in table:
        print(f"   u={t['phase_um']:.2f}  cells {t['cells_under_axis']}  ridge/plateau {t['ridge_over_plateau']:.3f}  cv along {t['cv_along']:.3f}  clean {t['clean']:.3f}")


def cells_touched(nodes, segments):
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    z = nodes["depth"].to_numpy(float)
    index = pd.Series(np.arange(len(nodes)), index=nodes.index)
    zm = 500.0 * (z[index.reindex(a).to_numpy()] + z[index.reindex(b).to_numpy()])
    r = 1000.0 * segments["radius"].to_numpy(float)
    cap = segments["kind"].to_numpy() == 3
    n = np.floor((zm + r) / 5) - np.floor((zm - r) / 5) + 1
    out = {}
    for bed in (0, 1, 2, 3):
        pick = cap & (segments["bed"].to_numpy() == bed) & np.isfinite(n)
        if pick.sum() == 0:
            continue
        out[f"bed{bed}"] = {"pieces": int(pick.sum()), "median_lumen_um": float(np.median(2 * r[pick])), "mean_cells": float(n[pick].mean()), **{f"share_{k}_cells": float((n[pick] == k).mean()) for k in (1, 2, 3, 4)}, "depth_mod5_hist": np.histogram(np.mod(zm[pick], 5), bins=5, range=(0, 5))[0].tolist()}
    return out


import render_lib as rl

for net in ("mesh_2001_3", "units_2001_3", "growth_2001_3"):
    coded = rl.network(net)
    raw = rl.load_raw(net)
    result[net] = {"bed_coded": cells_touched(coded[0], coded[1]), "design_depths": cells_touched(raw[0], raw[1])}
    for which in ("bed_coded", "design_depths"):
        for bed, e in result[net][which].items():
            print(f"{net} {which:13s} {bed}: lumen {e['median_lumen_um']:.2f} um, mean cells {e['mean_cells']:.3f}, shares 1/2/3/4 cells {e['share_1_cells']:.2f}/{e['share_2_cells']:.2f}/{e['share_3_cells']:.2f}/{e['share_4_cells']:.2f}, depth mod 5 histogram {e['depth_mod5_hist']}")
OUT.write_text(json.dumps(result, indent=1) + "\n")
