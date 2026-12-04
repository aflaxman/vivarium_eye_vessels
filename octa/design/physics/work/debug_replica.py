import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "proto"))
import numpy as np
from scipy import ndimage
import interchange as ix
import measure, measure_render, octa_instrument as oi

preset = oi.PRESETS["angiovue_3mm"]
nodes, segments, meta = ix.load(measure_render.STANDIN / "eye2001_3mm")
out = oi.render(nodes, segments, measure_render.standin_layers(meta), preset, seed=1)
sup = out["slabs"]["superficial"]["picture"].astype(float)
um = 3000 / 304
core = measure.avascular_core(sup, um)
wide = measure.vessel_plateau(sup, um)["mask"]
yy, xx = np.mgrid[:304, :304]
outside = (yy - core["cy"]) ** 2 + (xx - core["cx"]) ** 2 > (1.3 * max(core["gap_radius_px"], core["radius_px"])) ** 2
under = ndimage.binary_dilation(wide, iterations=1) & outside
near = ndimage.binary_dilation(wide, iterations=4)
far = ndimage.binary_dilation(wide, iterations=9)
beside = far & ~near & outside
print("under px", under.sum(), "beside px", beside.sum(), "gap radius px", core["gap_radius_px"])
d = out["slabs"]["deep_complex"]
for name in ("decorrelation", "decorrelation_no_removal", "signal", "replica"):
    a = d[name]
    print("%-26s under %.4f beside %.4f  p5 %.4f p95 %.4f" % (name, a[under].mean(), a[beside].mean(), np.percentile(a[outside], 5), np.percentile(a[outside], 95)))
for name in ("picture", "picture_no_removal"):
    a = d[name].astype(float)
    print("%-26s under %.2f beside %.2f  p5 %.1f p95 %.1f" % (name, a[under].mean(), a[beside].mean(), np.percentile(a[outside], 5), np.percentile(a[outside], 95)))
vol = out["acquired"]["volumes"][0]
mask = d["mask"]
static = np.where(mask, vol["static"], 0).max(axis=0)
print("static noise max-projection: under %.4f beside %.4f" % (static[under].mean(), static[beside].mean()))
sig = np.where(mask, vol["signal"], 0).max(axis=0)
print("volume0 in-place signal: under %.4f beside %.4f" % (sig[under].mean(), sig[beside].mean()))
inp = np.where(mask, vol["in_place"], 0).max(axis=0)
print("volume0 in_place volume projection: under %.4f beside %.4f" % (inp[under].mean(), inp[beside].mean()))
res = np.where(mask, vol["residual"], 0).max(axis=0)
print("volume0 residual volume projection: under %.4f beside %.4f" % (res[under].mean(), res[beside].mean()))
# by depth: mean static noise per bin under vs beside
depth = out["acquired"]["depth_um"]
for k in range(len(depth)):
    if mask[k].any():
        a = vol["static"][k]; b = vol["signal"][k]
        print("  z %5.1f  static under %.4f beside %.4f | signal under %.4f beside %.4f" % (depth[k], a[under].mean(), a[beside].mean(), b[under].mean(), b[beside].mean()))
