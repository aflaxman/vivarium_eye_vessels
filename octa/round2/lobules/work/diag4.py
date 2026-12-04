"""Strands of a bed before pruning, with walls and the kinds of their ends: python diag4.py SEED BED OUT.png [side]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
import field as F
seed, name, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
side = float(sys.argv[4]) if len(sys.argv) > 4 else 1.1
res = F.build(seed, (0.0, 0.0), 3.0)
bed = res["beds"][name]; lat = res["lattice"]
n = 1100; scale = n / side
def px(x, y): return ((x + side / 2) * scale, (side / 2 - y) * scale)
img = Image.new("RGB", (n, n), (0, 0, 0)); pen = ImageDraw.Draw(img)
X, Y = lat.mesh()
for xw, yw in zip(X[bed.price == 0], Y[bed.price == 0]):
    if abs(xw) < side / 2 and abs(yw) < side / 2:
        u, v = px(xw, yw); pen.rectangle((u - 2, v - 2, u + 2, v + 2), fill=(70, 70, 70))
kept = np.flatnonzero(bed.keep)
nxt = (kept[1:] == kept[:-1] + 1) & (bed.strand[kept[1:]] == bed.strand[kept[:-1]])
for a, b in zip(kept[:-1][nxt], kept[1:][nxt]):
    if abs(bed.xy[a, 0]) < side / 2 and abs(bed.xy[a, 1]) < side / 2:
        pen.line([px(*bed.xy[a]), px(*bed.xy[b])], fill=(255, 255, 255) if bed.level[bed.strand[a]] == 0 else (255, 180, 0), width=2)
for a, b in bed.links:
    pen.line([px(*bed.xy[a]), px(*bed.xy[b])], fill=(0, 200, 255), width=1)
laid = np.flatnonzero(bed.hi >= bed.lo)
for s in laid:
    for side_, at in ((0, bed.first[s] + bed.lo[s]), (1, bed.first[s] + bed.hi[s])):
        k = bed.end_kind[s, side_]
        u, v = px(*bed.xy[at])
        if 0 <= u < n and 0 <= v < n:
            pen.ellipse((u - 4, v - 4, u + 4, v + 4), outline=[(255, 0, 0), (0, 120, 255), (0, 255, 0)][k], width=2)
            if k == 2:
                pen.line([px(*bed.xy[at]), px(*bed.xy[bed.end_at[s, side_]])], fill=(0, 255, 0), width=1)
img.save(out)
print("strands", len(laid), "blind ends", int((bed.end_kind[laid] == 0).sum()))
