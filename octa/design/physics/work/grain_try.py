import sys, json
sys.path.insert(0, "../proto")
import numpy as np
import interchange as ix, measure, measure_render, octa_instrument as oi
import vessel_grain
name = sys.argv[1]
over = {}
for item in sys.argv[2:]:
    k, v = item.split("=")
    over[k] = float(v)
preset = oi.replace(oi.PRESETS[name], **over)
nodes, segments, meta = ix.load(measure_render.STANDIN / "eye2001_3mm")
layers = measure_render.standin_layers(meta)
rows = []
for seed in (1, 2):
    pic = oi.render(nodes, segments, layers, preset, seed=seed, slabs=("superficial",))["slabs"]["superficial"]["picture"].astype(float)
    um = 1000.0 * preset.field_mm / preset.export_px
    rows.append(vessel_grain.grain(pic, um, None))
print(over, {k: round(float(np.mean([r[k] for r in rows if r])), 3) for k in rows[0]})
