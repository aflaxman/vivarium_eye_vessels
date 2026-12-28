"""centre.py OUT MM N PICTURE... : the middle MM of pictures of 3 mm about their dark middle, enlarged to N pixels, side by side."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
out, mm, n, ps = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
cols = min(4 if n <= 480 else 3 if n <= 640 else 2, len(ps)); rows = -(-len(ps) // cols)
W = Image.new("L", (cols * (n + 8) - 8, rows * (n + 8) - 8), 255); d = ImageDraw.Draw(W)
for k, p in enumerate(ps):
    im = Image.open(p).convert("L"); a = np.asarray(im, float); s = a.shape[0]
    g = ndimage.gaussian_filter(a, s * 0.05); yy, xx = np.mgrid[:s, :s]
    near = np.hypot(yy - s / 2, xx - s / 2) < s * 0.2
    cy, cx = np.unravel_index(np.argmin(np.where(near, g, 1e9)), g.shape); h = mm / 3 * s / 2
    box = (cx - h, cy - h, cx + h, cy + h)
    c = im.transform((n, n), Image.EXTENT, box, Image.BICUBIC)
    x, y = (k % cols) * (n + 8), (k // cols) * (n + 8); W.paste(c, (x, y)); t = "/".join(p.split("/")[-2:]).replace("_deep.png", "")
    d.rectangle((x, y, x + 7 * len(t), y + 12), fill=0); d.text((x + 2, y), t, fill=255)
W.save(out); print(W.size)
