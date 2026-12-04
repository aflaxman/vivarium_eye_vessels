"""The vessels round the zone with the declared outline: python zone.py PREFIX OUT.png [side]"""
import json, sys
import numpy as np, pandas as pd
from PIL import Image, ImageDraw
prefix, out = sys.argv[1], sys.argv[2]
side = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet"); meta = json.load(open(f"{prefix}.json"))
n = 1100; scale = n / side
x, y = nodes["x"], nodes["y"]
img = Image.new("RGB", (n, n), (0, 0, 0)); pen = ImageDraw.Draw(img)
def px(px_, py_): return ((px_ + side / 2) * scale, (side / 2 - py_) * scale)
colours = {0: (120, 120, 120), 1: (255, 255, 255), 2: (255, 200, 0), 3: (0, 200, 255), 4: (255, 0, 255)}
xa, ya, xb, yb = x.reindex(seg["a"]).to_numpy(), y.reindex(seg["a"]).to_numpy(), x.reindex(seg["b"]).to_numpy(), y.reindex(seg["b"]).to_numpy()
near = (np.abs(xa) < side / 2 + 0.05) & (np.abs(ya) < side / 2 + 0.05)
role, bed, kind = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["kind"].to_numpy()
for i in np.flatnonzero(near):
    c = ((255, 60, 60) if kind[i] == 1 else (60, 120, 255)) if role[i] == 0 else colours.get(int(bed[i]), (200, 200, 200))
    pen.line([px(xa[i], ya[i]), px(xb[i], yb[i])], fill=c, width=3 if role[i] == 0 else 2)
o = np.asarray(meta["avascular_zone_outline_mm"], float)
pts = [px(a, b) for a, b in o] + [px(*o[0])]
pen.line(pts, fill=(0, 255, 0), width=1)
img.save(out)
