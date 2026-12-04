"""X12: the first checkpoint T-A18 as the specification words it, on many seeds.

"With flat surfaces at the judge's depths (slab cut at 102 um), speckle_cv 0.45, the flow response off and
Acquisition(background=0, tails=0, motion=0), the superficial picture of angiovue_3mm on the three designs'
networks has capillary ridges at 0.50 to 0.54 V, beading 0.15 to 0.17, grain of wide vessels 0.10 to 0.12,
and a median of 0.21 to 0.28 V."

The chain is the one that produced E3's numbers (chain.py, checked by selfcheck.py); only the random numbers
differ from seed to seed, as they will between E3 and a package that names its streams as 1.3 requires.
Display of 3.11: white 1.30 V, 84 levels, no noise.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import measure_run as mr

WINDOWS = {"ridge_brightness_rel": (0.50, 0.54), "ridge_beading_cv": (0.15, 0.17), "wide_grain_cv": (0.10, 0.12), "grey_p50_rel": (0.21, 0.28)}
dev = ch.DEVICES["angiovue_3mm"]
G = ch.plateau_gain(0.45)
out = {}
for net in ("mesh_2001_3", "units_2001_3", "growth_2001_3"):
    nodes, segments, meta = ch.load_cached(net)
    cover, _, info = ch.occupancy(nodes, segments, dev)
    sig = ch.signals(cover, None, dev)
    del cover
    rows = []
    for seed in range(1, 17):
        F = ch.smooth(ch.project(sig, dev, 0.45, seed, noise_scale=0.0)["superficial"], dev)
        img = ch.display_spec(F / G, 1.30, 0.0, 84, 255)
        m = mr.measure_scan({"superficial": img.astype(np.float32)}, dev.pitch_um, "angiovue_3mm")["superficial"]
        rows.append({k: float(m[k]) for k in WINDOWS})
    out[net] = rows
    print(net)
    for key, (lo, hi) in WINDOWS.items():
        v = np.array([r[key] for r in rows])
        print(f"   {key:22s} window {lo} to {hi}: mean {v.mean():.4f}, SD between seeds {v.std(ddof=1):.4f}, range {v.min():.4f} to {v.max():.4f}, seeds outside {int(((v < lo) | (v > hi)).sum())} of {len(v)}")
    all_in = [all(WINDOWS[k][0] <= r[k] <= WINDOWS[k][1] for k in WINDOWS) for r in rows]
    print(f"   pictures that meet all four windows: {sum(all_in)} of {len(rows)}")
    pairs = [all(WINDOWS[k][0] <= 0.5 * (rows[i][k] + rows[i + 1][k]) <= WINDOWS[k][1] for k in WINDOWS) for i in range(0, len(rows), 2)]
    print(f"   means of two seeds that meet all four: {sum(pairs)} of {len(pairs)}")
(Path(__file__).resolve().parent.parent / "x12_checkpoint.json").write_text(json.dumps(out, indent=1) + "\n")
