"""A saved network of the port as a drawing: arteries red, veins blue, the net grey, the ring white.

    python draw.py NET OUT.png X0 X1 Y0 Y1 [PX_PER_MM] [deep]
"""
import sys
import numpy as np, pandas as pd
from PIL import Image, ImageDraw

net, out = sys.argv[1:3]
x0, x1, y0, y1 = (float(v) for v in sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 600.0
nodes, seg = pd.read_parquet(net + "_nodes.parquet"), pd.read_parquet(net + "_segments.parquet")
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b, r = seg["a"].to_numpy(), seg["b"].to_numpy(), seg["radius"].to_numpy()
role, bed, kind = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["kind"].to_numpy()
W, H = int((x1 - x0) * scale), int((y1 - y0) * scale)
S = 2
image = Image.new("RGB", (W * S, H * S), (8, 8, 10))
pen = ImageDraw.Draw(image)
near = (x[a] > x0 - 0.1) & (x[a] < x1 + 0.1) & (y[a] > y0 - 0.1) & (y[a] < y1 + 0.1)
def lay(which, colour):
    for k in np.flatnonzero(which & near):
        p = [(x[a[k]] - x0) * scale * S, (y1 - y[a[k]]) * scale * S, (x[b[k]] - x0) * scale * S, (y1 - y[b[k]]) * scale * S]
        w = max(1, int(round(2 * r[k] * scale * S)))
        pen.line(p, fill=colour, width=w)
        if w > 3:
            for u, v in (p[:2], p[2:]):
                pen.ellipse((u - w / 2, v - w / 2, u + w / 2, v + w / 2), fill=colour)
if "deep" in sys.argv:
    lay(bed == 3, (40, 60, 40)); lay(bed == 2, (90, 80, 30))
lay((bed == 1) & (role == 7), (150, 150, 150))
lay(role == 8, (255, 255, 255))
lay((kind == 2) & (bed == 1) & (role == 3), (110, 150, 255))
lay((kind == 1) & (bed == 1) & (role == 2), (255, 140, 110))
lay((kind == 2) & (role <= 1), (40, 90, 235))
lay((kind == 1) & (role <= 1), (235, 50, 40))
image.resize((W, H), Image.LANCZOS).save(out)
