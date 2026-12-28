"""zoom.py OUT N PICTURE:x:y:mm ... : pieces of pictures of 3 mm (x, y the middle in mm from the upper left corner), enlarged to N pixels."""
import sys
import numpy as np
from PIL import Image, ImageDraw
out, n, ps = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
cols = min(4 if n <= 480 else 3 if n <= 640 else 2, len(ps)); rows = -(-len(ps) // cols)
W = Image.new("L", (cols * (n + 8) - 8, rows * (n + 8) - 8), 255); d = ImageDraw.Draw(W)
for k, p in enumerate(ps):
    f, x, y, mm = p.rsplit(":", 3); im = Image.open(f).convert("L"); s = im.size[0]; x, y, mm = (float(v) / 3 * s for v in (x, y, mm))
    c = im.transform((n, n), Image.EXTENT, (x - mm / 2, y - mm / 2, x + mm / 2, y + mm / 2), Image.BICUBIC)
    X, Y = (k % cols) * (n + 8), (k // cols) * (n + 8); W.paste(c, (X, Y)); t = "/".join(f.split("/")[-2:]).replace("_deep.png", "")
    d.rectangle((X, Y, X + 7 * len(t), Y + 12), fill=0); d.text((X + 2, Y), t, fill=255)
W.save(out); print(W.size)
