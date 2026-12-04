"""X3: the plateau of a wide vessel against its calibre (how many cells it fills), and the table of plateau_gain."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch

print("expected largest of n log-normal cells, CV 0.45:", {n: round(ch.plateau_gain(0.45, n), 3) for n in (1, 2, 3, 4, 6, 8, 12, 16, 20, 24)})
print("plateau_gain(8) at CV 0, 0.27, 0.30, 0.45, 0.60:", [round(ch.plateau_gain(c), 3) for c in (0.0, 0.27, 0.30, 0.45, 0.60)])
out = {}
for device in ("angiovue_3mm", "angiovue_6mm_hd", "triton_6mm"):
    dev = ch.DEVICES[device]
    p = dev.pitch_um / 1000.0
    half = dev.field_mm / 2
    diam = [12, 20, 30, 40, 60, 80, 100]
    rows, y_mm = [], []
    row = 10
    for d in diam:
        row += int(np.ceil((d / 2 + 60) / dev.pitch_um)) + 2
        rows.append(row)
        row += int(np.ceil((d / 2 + 60) / dev.pitch_um)) + 2
    xs = np.arange(-half - 0.05, half + 0.05 + 1e-9, 0.01)
    nodes, segs = [], []
    for r, d in zip(rows, diam):
        y = half - (r + 0.5) * p
        base = len(nodes)
        nodes += [(x, y, (d / 2 + 6.0) / 1000.0) for x in xs]  # riding under the ILM with a cover of 6 um
        segs += [(base + i, base + i + 1, d / 2000.0) for i in range(len(xs) - 1)]
    nodes = pd.DataFrame(nodes, columns=["x", "y", "depth"])
    segs = pd.DataFrame(segs, columns=["a", "b", "radius"])
    dev2 = ch.Device(dev.name, dev.field_mm, dev.pixels, dev.volumes, dev.tau_ms, dev.smooth_px, {"all": (-10.0, 200.0), "superficial": (-10.0, 102.0)}, speckle_corr=dev.speckle_corr)
    cover, _, info = ch.occupancy(nodes, segs, dev2)
    sig = ch.signals(cover, None, dev2)
    del cover
    acc = {name: np.zeros(len(diam)) for name in ("all", "superficial")}
    grain = np.zeros(len(diam))
    seeds = range(1, 7)
    for seed in seeds:
        pr = ch.project(sig, dev2, 0.45, seed, noise_scale=0.0)
        for name in acc:
            pic = ch.smooth(pr[name], dev2)
            for i, r in enumerate(rows):
                line = pic[r, 20:-20]
                acc[name][i] += line.mean() / len(seeds)
                if name == "all":
                    grain[i] += line.std() / line.mean() / len(seeds)
    g8 = ch.plateau_gain(0.45)
    out[device] = [{"lumen_um": d, "cells": int(np.floor((d + 6) / 5) - np.floor(6 / 5) + 1), "axis_over_plateau_gain_all": float(a / g8), "axis_over_plateau_gain_superficial": float(s / g8), "grain_cv": float(c)} for d, a, s, c in zip(diam, acc["all"], acc["superficial"], grain)]
    print(device, "axis brightness over plateau_gain (8 cells = 1.741):")
    for e in out[device]:
        print("   lumen %3d um  cells %2d  whole depth %.3f  superficial slab (cut at 102 um) %.3f  grain CV %.3f" % (e["lumen_um"], e["cells"], e["axis_over_plateau_gain_all"], e["axis_over_plateau_gain_superficial"], e["grain_cv"]))
(Path(__file__).resolve().parent.parent / "x3_plateau.json").write_text(json.dumps(out, indent=1) + "\n")
