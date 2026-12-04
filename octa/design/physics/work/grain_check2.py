import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
import interchange as ix, measure, measure_render, octa_instrument as oi, vessel_grain
name = sys.argv[1]
base = oi.PRESETS[name]
eye = "eye2001_3mm" if base.field_mm < 4 else "eye2001_6mm"
nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
for label, speckle_beam, kw in [(a, float(b), eval("dict(%s)" % c)) for a, b, c in (x.split(":") for x in sys.argv[2:])]:
    oi.SPECKLE_BEAM = speckle_beam
    preset = oi.replace(base, **kw)
    out = oi.render(nodes, segments, measure_render.standin_layers(meta), preset, seed=1, slabs=("superficial",))
    img = out["slabs"]["superficial"]["picture"].astype(float)
    um = 1000 * preset.field_mm / preset.export_px
    g = vessel_grain.grain(img, um, None)
    spec = measure.radial_spectrum(img)
    print(label, {k: round(v, 3) for k, v in g.items() if k in ("spread_rel", "lag1", "lag2", "x1", "y1")}, "anisotropy %.2f" % spec["anisotropy"], "plateau %.0f" % measure.vessel_plateau(img, um)["plateau"])
