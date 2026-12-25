"""Sheet: python sheet_now.py OUT SIDE LABEL=PATH ... ('/' starts a new row)"""
import sys
from PIL import Image, ImageDraw
out, side, rows = sys.argv[1], int(sys.argv[2]), [[]]
for a in sys.argv[3:]:
    if a == "/": rows.append([])
    else: rows[-1].append(a.split("=", 1))
w = max(map(len, rows)); S = Image.new("L", (w * (side + 6), len(rows) * (side + 20)), 255); d = ImageDraw.Draw(S)
for j, r in enumerate(rows):
    for i, (n, p) in enumerate(r):
        im = Image.open(p).convert("L"); m = min(im.size); im = im.crop((0, 0, m, m)).resize((side, side), Image.LANCZOS)
        S.paste(im, (i * (side + 6), j * (side + 20) + 14)); d.text((i * (side + 6) + 2, j * (side + 20)), n, fill=0)
S.save(out, quality=88); print(S.size)
