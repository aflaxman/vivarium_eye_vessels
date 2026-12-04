import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
import interchange as ix, measure, measure_render, octa_instrument as oi, vessel_grain
for name in sys.argv[1:]:
    preset = oi.PRESETS[name]
    eye = "eye2001_3mm" if preset.field_mm < 4 else "eye2001_6mm"
    nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
    out = oi.render(nodes, segments, measure_render.standin_layers(meta), preset, seed=1, slabs=("superficial",))
    img = out["slabs"]["superficial"]["picture"].astype(float)
    um = 1000 * preset.field_mm / preset.export_px
    g = vessel_grain.grain(img, um, None)
    core = measure.avascular_core(img, um)
    b = measure.background(img, core["mask"])
    spec = measure.radial_spectrum(img)
    print(name, {k: round(v, 3) for k, v in g.items()}, "bg acf x1 %.2f y1 %.2f" % (b.get("acf_x1", np.nan), b.get("acf_y1", np.nan)), "anisotropy %.2f" % spec["anisotropy"], "plateau %.0f" % measure.vessel_plateau(img, um)["plateau"], "%.1f s" % out["seconds"])
