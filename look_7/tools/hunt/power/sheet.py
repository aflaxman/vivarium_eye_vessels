"""sheet.py OUT SCALE X0 Y0 SIDE COLS FILE...   crops of pictures beside each other, enlarged by a cubic"""
import sys, numpy as np
from PIL import Image, ImageDraw
out, scale, x0, y0, side, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
fs = sys.argv[7:]
w = side * scale + 6
rows = (len(fs) + cols - 1) // cols
S = Image.new('L', (cols * w, rows * (w + 12)), 128)
d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    a = Image.open('/dev/shm/d/hunt/' + f + '.png').crop((x0, y0, x0 + side, y0 + side))
    a = a.resize((side * scale, side * scale), Image.BICUBIC)
    r, c = divmod(i, cols)
    S.paste(a, (c * w, r * (w + 12) + 12))
    d.text((c * w + 2, r * (w + 12)), f, fill=255)
S.save(out)
print(S.size)
