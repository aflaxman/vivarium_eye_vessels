"""S1: which fields does check_field of the specification accept?
fine_axes of the engine less fine_inset 0.2 mm; field + margin 0.4 + halo 1.1."""
import json, sys, glob, os
import numpy as np
from vivarium_eye_vessels.retina import plexus

ax, ay = plexus.PARAMS["fine_axes"]
inset, margin, halo = 0.2, 0.4, 1.1

def inside(cx, cy, side, extra):
    h = side / 2 + extra
    xs = np.array([cx - h, cx + h]); ys = np.array([cy - h, cy + h])
    worst = max(np.hypot(x / (ax - inset), y / (ay - inset)) for x in xs for y in ys)
    return worst

print("fine_axes", ax, ay)
D = sys.argv[1]
rows = []
for f in sorted(glob.glob(D + "/growth/networks/*.json")) + sorted(glob.glob(D + "/judging/engineering/growth/networks/*fovea12.json")):
    m = json.load(open(f))
    fld = m.get("field", m)
    keys = {k: fld[k] for k in fld if k in ("centre", "center", "side", "margin", "size")}
    c = fld.get("centre", fld.get("center")); s = fld.get("side", fld.get("size"))
    if c is None:
        print(os.path.basename(f), list(m.keys())[:20]); continue
    w0 = inside(c[0], c[1], s, 0.0); w1 = inside(c[0], c[1], s, margin); w2 = inside(c[0], c[1], s, margin + halo)
    print(f"{os.path.basename(f):28s} centre {np.round(c,3)} side {s}: worst corner (ellipse units) field {w0:.3f}  +margin {w1:.3f}  +margin+halo {w2:.3f}  -> {'REFUSED' if w2 > 1 else 'accepted'}")
# largest square field at the fovea
for extra, name in ((margin + halo, "margin+halo"), (margin, "margin only")):
    s = 2 * (1 / np.hypot(1 / (ax - inset), 1 / (ay - inset)) - extra)
    print(f"largest field centred on the fovea with {name}: {s:.2f} mm")
# typical widefield placements
for c, s, name in (((0, 0), 12, "12 mm at the fovea"), ((2.35, 0.25), 12, "12 mm between fovea and disc"), ((0, 0), 9, "9 mm at the fovea"), ((0,0), 10, "10 mm at fovea"), ((4.7, 0.5), 6, "6 mm at the disc"), ((-4.243, 4.243), 3, "3 mm at 6 mm temporal-superior (45 deg)")):
    w = inside(c[0], c[1], s, margin + halo)
    print(f"{name:45s}: worst corner {w:.3f} -> {'REFUSED' if w > 1 else 'accepted'}")
