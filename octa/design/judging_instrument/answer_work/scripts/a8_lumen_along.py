"""A8: would a lumen that varies along a capillary give the beading that the speckle does not?

The capillary specification gives one lumen per vessel between two junctions. Here every capillary piece
(at most 12 um long) of a bed-coded network gets its own factor exp(sd z) on its radius, z a standard
normal number per piece (no correlation along the vessel: the cached tables have no strand to follow, so
this is the roughest form of the idea), and the first checkpoint's rendering is measured as in a7_gate.py.

    python a8_lumen_along.py NET [SD ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain2 as c2
from chain2 import ch

import measure_run as mr

net = sys.argv[1]
sds = [float(a) for a in sys.argv[2:]] or [0.0, 0.13, 0.25]
dev = ch.DEVICES["angiovue_3mm"]
KEYS = ["ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "ridge_fwhm_um"]
nodes, segments, meta = ch.load_cached(net)
out = {}
for sd in sds:
    seg = segments.copy()
    if sd > 0:
        rng = np.random.default_rng(12345)
        factor = np.exp(sd * rng.standard_normal(len(seg)) - 0.5 * sd * sd)
        seg["radius"] = np.where(seg["kind"].to_numpy() == 3, seg["radius"].to_numpy() * factor, seg["radius"].to_numpy())
    cover, _, looks, _ = c2.occupancy_looks(nodes, seg, dev)
    sig3 = c2.signals_looks(cover, None, looks, dev)
    del cover, looks
    rows = []
    for seed in range(1, 5):
        F, _ = c2.project_looks(sig3, dev, 0.45, seed, slabs={"superficial": dev.slabs["superficial"]}, looks_max=8.0)
        pic = ch.display_spec(ch.smooth(F["superficial"], dev) / ch.plateau_gain(0.45, 8), 1.30, 0.0, 84, 255)
        m = mr.measure_scan({"superficial": pic.astype(np.float32)}, dev.pitch_um, "angiovue_3mm")["superficial"]
        rows.append({k: float(m[k]) for k in KEYS})
    out[str(sd)] = {k: float(np.mean([r[k] for r in rows])) for k in KEYS}
    print(f"lumen factor per piece, SD of the logarithm {sd}: " + ", ".join(f"{k} {v:.4f}" for k, v in out[str(sd)].items()), flush=True)
(Path(__file__).resolve().parent.parent / "out" / f"a8_lumen_along_{net}.json").write_text(json.dumps(out, indent=1) + "\n")
