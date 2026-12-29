"""two_rows.py OUT.png X0 Y0 SIDE ZOOM PICTURE[:X0,Y0] ... : the same window of several pictures (300 px a side), enlarged, side by side"""
import sys
from PIL import Image
out, x0, y0, side, zoom = sys.argv[1], *map(int, sys.argv[2:6]); parts = []
for a in sys.argv[6:]:
    p, _, at = a.partition(":"); x, y = map(int, at.split(",")) if at else (x0, y0)
    im = Image.open(p).convert("L")
    if im.size != (300, 300): im = im.resize((300, 300), Image.LANCZOS)
    parts.append(im.crop((x, y, x + side, y + side)).resize((side * zoom, side * zoom), Image.BICUBIC))
n = len(parts); per = min(n, 4); rows = -(-n // per); w = side * zoom
sheet = Image.new("L", (per * w + (per - 1) * 8, rows * w + (rows - 1) * 8), 90)
for k, im in enumerate(parts): sheet.paste(im, ((k % per) * (w + 8), (k // per) * (w + 8)))
sheet.save(out); print(sheet.size)
