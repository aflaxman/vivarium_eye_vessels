"""Quick look: slabs of one rendering (x2) in a row."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
from PIL import Image
import interchange as ix
import measure_render, octa_instrument as oi

eye, preset_name, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
preset = oi.PRESETS[preset_name]
overrides = {}
for item in sys.argv[4:]:
    k, v = item.split("=")
    current = getattr(preset, k)
    overrides[k] = type(current)(v) if not isinstance(current, tuple) else tuple(float(x) for x in v.split(","))
preset = oi.replace(preset, **overrides)
nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
out = oi.render(nodes, segments, measure_render.standin_layers(meta), preset, seed=1)
tiles = []
for slab, entry in out["slabs"].items():
    tiles.append(entry["picture"])
    if "picture_no_removal" in entry:
        tiles.append(entry["picture_no_removal"])
sheet = np.concatenate(tiles, axis=1)
Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save(out_path)
print(out["seconds"], out["events"])
