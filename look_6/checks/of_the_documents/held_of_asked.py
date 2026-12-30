"""held_of_asked.py : what the three beds of built fields hold (mm per mm^2 of the field proper, the side trees and the crowns with them, the drawn
vessels not) beside what the layer model asks of them there, by the distance of the field from the fovea; the fields are those of boxes_fin/out."""
import glob, os, pickle, re
import numpy as np
from vivarium_eye_vessels.retina import interchange, layers
OUT = "SCRATCH/boxes_fin/out"
def of_eye(seed, kept={}):
    if seed not in kept:
        kept[seed] = layers.Layers.of_seed(seed, {}, layers.SIDE_TREE_LAYERS)
    return kept[seed]
g = np.arange(-1.4, 1.4, 0.01) + 0.005
gx, gy = (v.ravel() for v in np.meshgrid(g, g)); ring = (np.hypot(gx, gy) >= 0.7) & (np.hypot(gx, gy) < 1.4)
print("the ring of eye 12:", [round(float(of_eye(12).bed_length(k, gx[ring], gy[ring]).mean()), 1) for k in (1, 2, 3)], "(24.6, 19.4, 18.9 in the document)")
rows = []
for path in sorted(glob.glob(OUT + "/*_h1.5.pkl")):
    seed, cx, cy, side = re.match(r"(\d+)_(-?[\d.]+)_(-?[\d.]+)_([\d.]+)_h1\.5", os.path.basename(path)).groups()
    seed, cx, cy, side = int(seed), float(cx), float(cy), float(side)
    nodes, segments, meta, _ = pickle.load(open(path, "rb"))["net"]
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b, bed, role = (segments[c].to_numpy() for c in ("a", "b", "bed", "role"))
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    here = (np.maximum(np.abs(mx - cx), np.abs(my - cy)) < side / 2) & ~np.isin(role, interchange.TREE_ROLES)
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    g = np.arange(-side / 2, side / 2, 0.01) + 0.005
    gx, gy = (v.ravel() for v in np.meshgrid(g + cx, g + cy))
    asked = [float(of_eye(seed).bed_length(k, gx, gy).mean()) for k in (1, 2, 3)]
    held = [float(long[here & (bed == k)].sum() / side**2) for k in (1, 2, 3)]
    rows.append((np.hypot(cx, cy), seed, cx, cy, side, asked, held))
for away, seed, cx, cy, side, asked, held in sorted(rows):
    print(f"{away:5.2f} mm  eye {seed} ({cx:g}, {cy:g}) side {side:g}  asked " + " ".join(f"{v:5.1f}" for v in asked) + "  held " + " ".join(f"{v:5.1f}" for v in held) + "  held/asked " + " ".join(f"{h / v:4.2f}" if v > 0.5 else "  - " for h, v in zip(held, asked)))
