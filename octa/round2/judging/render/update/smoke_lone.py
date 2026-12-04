"""A lone capillary of 6.5 um under trains, as the colleague's test has it (test_chainm.py): mean and CV along its length."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import octa_render as R

def lone(radius_mm=0.00325, y_values=(-0.3, 0.0, 0.3), piece=0.01):
    xs, ys, zs, rows = [], [], [], []
    for y in y_values:
        first = len(xs)
        n = int(round(1.6 / piece))
        for i in range(n + 1):
            xs.append(-0.8 + i * piece); ys.append(y); zs.append(0.060)
        rows += [(first + i, first + i + 1, radius_mm, 3, 1) for i in range(n)]
    nodes = pd.DataFrame({"x": xs, "y": ys, "depth": zs})
    seg = pd.DataFrame(rows, columns=["a", "b", "radius", "kind", "bed"]).astype({"a": np.int64, "b": np.int64, "kind": np.int8, "bed": np.int8})
    meta = {"seed": 0, "field": {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.3}, "anat": {"fovea": [0.0, 0.0]}, "avascular_zone_outline_mm": [], "bed_coding": {"note": "flat"}}
    return R.Network(nodes, seg, meta, None, "lone", coded=True)

for name in ("angiovue_3mm", "triton_3mm"):
    dev0 = R.device(name)
    dev = R.device(dev0, field_mm=1.0, pixels=int(round(1000.0 / dev0.pitch_um)))
    scene = R.build_scene(lone(), dev, trains=True, label_layers=False, loss_number=0)
    p = dev.pixels
    rows = [int(round((0.5 - y) * 1000 / dev.pitch_um - 0.5)) for y in (-0.3, 0.0, 0.3)]
    for speckle in (False, True):
        ratios, cvs0, cvs1, m0, m1 = [], [], [], [], []
        for seed in range(1, 9):
            a = R.render(scene, seed, "vl", floor=False, tails=False, speckle=speckle).linear["superficial"]
            b = R.render(scene, seed, "vlb", floor=False, tails=False, speckle=speckle).linear["superficial"]
            for r in rows:
                c0, ct = a[r - 1 : r + 2, 10 : p - 10].max(axis=0), b[r - 1 : r + 2, 10 : p - 10].max(axis=0)
                ratios.append(ct.mean() / c0.mean()); cvs0.append(c0.std() / c0.mean()); cvs1.append(ct.std() / ct.mean()); m0.append(c0.mean()); m1.append(ct.mean())
        print(f"{name} speckle {speckle}: mean {np.mean(m0):.3f} -> {np.mean(m1):.3f} V (ratio {np.mean(ratios):.3f}); CV along the length {np.mean(cvs0):.3f} -> {np.mean(cvs1):.3f}")
    # the fill of the painted trains and the movement
    tr = scene.trains
    print("   vessels", len(tr["vessel_length_um"]), "lengths um", np.round(tr["vessel_length_um"][:3], 1), "places", len(tr["place_phase"]), "weight", np.unique(tr["place_weight"]))
