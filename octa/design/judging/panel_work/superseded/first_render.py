"""First try: one network, one preset, through the copied instrument with slabs by bed label.

    python first_render.py NETWORK_KEY PRESET OUT_DIR [dx dy]
"""
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
JUDGING = HERE.parents[1]
sys.path.insert(0, str(JUDGING / "instrument"))
sys.path.insert(0, str(HERE))

import numpy as np
from PIL import Image

import interchange as ix
import octa_instrument as oi
import panel_slabs

DESIGN = JUDGING.parent
NETS = {
    "mesh2001": DESIGN / "mesh/networks/2001_fovea3",
    "mesh57": DESIGN / "mesh/networks/57_fovea3",
    "units2001": DESIGN / "units/networks/2001_fovea3mm",
    "units57": DESIGN / "units/networks/57_fovea3mm",
    "growth2001": DESIGN / "growth/networks/2001_fovea3",
    "growth57": DESIGN / "growth/networks/57_fovea3",
    "standin2001": DESIGN / "standin/eye2001_3mm",
    "standin2003": DESIGN / "standin/eye2003_3mm",
}

key, preset_name, out_dir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
centre = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 0.0)
out_dir.mkdir(parents=True, exist_ok=True)
preset = oi.PRESETS[preset_name]
start = time.time()
nodes, segments, meta = ix.load(NETS[key])
print("loaded", key, len(segments), "segments", f"{time.time() - start:.1f} s", flush=True)
import os
if os.environ.get("PANEL_NO_SPEED") == "1":  # experiment only: every lumen saturated, as in the stand-in
    segments = segments.assign(speed=np.nan)
    key = key + "_nospeed"
    NETS[key] = None
start = time.time()
panel = panel_slabs.surfaces(nodes, segments)
layers = panel_slabs.layers_for(meta, preset, panel)
rules = panel_slabs.rules_for(preset)
print("surfaces", f"{time.time() - start:.1f} s; pit radii", layers.pit_radii_mm, flush=True)
between = panel.between
print("  between: min %.1f p5 %.1f median %.1f p95 %.1f max %.1f um" % (between.min(), np.percentile(between, 5), np.median(between), np.percentile(between, 95), between.max()))
table = panel_slabs.assignment(nodes, segments, layers, preset, rules)
for bed, row in table.items():
    print("  bed", bed, {k: round(v, 4) for k, v in row.items()})
start = time.time()
out = oi.render(nodes, segments, layers, preset, centre=centre, seed=1, slabs=tuple(rules), rules=rules)
print("render", f"{time.time() - start:.1f} s (instrument says {out['seconds']:.1f}); events", out["events"], flush=True)
for slab, entry in out["slabs"].items():
    Image.fromarray(entry["picture"]).save(out_dir / f"{key}_{preset_name}_{slab}.png")
    if "picture_no_removal" in entry:
        Image.fromarray(entry["picture_no_removal"]).save(out_dir / f"{key}_{preset_name}_{slab}_no_removal.png")
    p = entry["picture"]
    print(f"  {slab}: shape {p.shape} mean {p.mean():.1f} median {np.median(p):.0f} p99 {np.percentile(p, 99):.0f} zero {np.mean(p == 0):.3f} sat {np.mean(p == 255):.4f}")
print("peak memory MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
