"""Self-check of chain.py: the copy must give the numbers that E3 stored for mesh_2001_3, speckle 0.45, seed 1."""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain as ch
import measure_run as mr

t0 = time.time()
dev = ch.DEVICES["angiovue_3mm"]
nodes, segments, meta = ch.load_cached("mesh_2001_3")
cover, moving, info = ch.occupancy(nodes, segments, dev)
print("occupancy", info, round(time.time() - t0, 1), "s", flush=True)
sig = ch.signals(cover, moving, dev)
del cover
slabs = ch.project(sig, dev, 0.45, 1)
pics, white = ch.display_e3(slabs, dev)
m = mr.measure_scan({k: v.astype(np.float32) for k, v in pics.items()}, dev.pitch_um, "angiovue_3mm")
stored = json.loads((ch.DESIGN / "judging_instrument/spec_work/e3/e3_mesh_2001_3.json").read_text())["c45_ind"]["seeds"][0]
print("white", white, "stored", stored["white"])
worst = 0.0
for key in ("V", "grey_p50", "ridge_brightness_rel", "ridge_beading_cv", "wide_grain_cv", "density", "skeleton_mm_per_mm2", "wide_fwhm_um", "ridge_fwhm_um"):
    a, b = float(m["superficial"][key]), float(stored["superficial"][key])
    worst = max(worst, abs(a - b) / max(abs(b), 1e-9))
    print(f"{key:28s} mine {a:.4f}  E3 {b:.4f}")
print("largest relative difference", worst, "| seconds", round(time.time() - t0, 1))
