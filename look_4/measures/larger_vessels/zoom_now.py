"""Crops at one scale: python zoom_now.py OUT SIDE X0 Y0 W LABEL=PATH ... (the crop in 300ths of the picture; '/' a new row; LABEL@x,y=PATH its own corner)"""
import sys
from PIL import Image, ImageDraw
out, side, x0, y0, w, rows = sys.argv[1], int(sys.argv[2]), *map(int, sys.argv[3:6]), [[]]
for a in sys.argv[6:]:
    if a == "/": rows.append([])
    else: rows[-1].append(a.split("=", 1))
c = max(map(len, rows)); S = Image.new("L", (c * (side + 6), len(rows) * (side + 20)), 255); d = ImageDraw.Draw(S)
for j, r in enumerate(rows):
    for i, (n, p) in enumerate(r):
        im = Image.open(p).convert("L"); m = min(im.size); im = im.crop((0, 0, m, m)); f = m / 300; a, b = map(int, n.split("@")[1].split(",")) if "@" in n else (x0, y0)
        im = im.resize((300, 300), Image.BOX if f > 1.01 else Image.NEAREST).crop((a, b, a + w, b + w)).resize((side, side), Image.BICUBIC)
        S.paste(im, (i * (side + 6), j * (side + 20) + 14)); d.text((i * (side + 6) + 2, j * (side + 20)), n, fill=0)
S.save(out, quality=88); print(S.size)
