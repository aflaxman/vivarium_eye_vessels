"""crops.py OUT.png COLUMNS FILE[@row,column] ... : parts of 70 x 70 pixels, eight times enlarged; without a place the part with the most of wide vessels"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
def widest(f, n=70):
    a = np.asarray(Image.open(f).convert("L"), float); g = nd.gaussian_filter(a, 1.5); w = nd.distance_transform_edt(g > 0.62 * np.percentile(g, 98)) > 1.9
    s = nd.uniform_filter(w.astype(float), n); h = n // 2; s[:h] = 0; s[-h:] = 0; s[:, :h] = 0; s[:, -h:] = 0
    r, c = np.unravel_index(np.argmax(s), s.shape); return r - h, c - h
out, cols, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; n = 70; rows = -(-len(fs) // cols); sheet = Image.new("L", (cols * 568 - 8, rows * 568 - 8), 255)
for i, f in enumerate(fs):
    f, _, at = f.partition("@"); r, c = map(int, at.split(",")) if at else widest(f); print(f, r, c); sheet.paste(Image.open(f).convert("L").crop((c, r, c + n, r + n)).resize((560, 560), Image.NEAREST), ((i % cols) * 568, (i // cols) * 568))
sheet.save(out)
