"""grain_look.py OUT.png: the dark middle of the four published deep pictures (above), the noise of K by itself, and the noise of the fit (below, two seeds each), 0.6 mm a side, brightened alike"""
import sys, json; O = sys.argv[1]; sys.argv = ["grain_fit.py", "/dev/shm/look2/none.json", "1", "1", "1"]; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from grain_fit import *
top = []
for a, b in PAIRS.values():
    p = np.asarray(get(b), float); m, um = middle(p / 255.); y, x = (int(v) for v in np.unravel_index(np.argmax(nd.distance_transform_edt(m)), m.shape)); t = p[(nd.distance_transform_edt(~m) * 10 > 150) & ~CORNER].mean(); top.append(p[y - 30:y + 30, x - 30:x + 30] / t)
K = dict(scale=.0238, sd_off=-.113, slow=.494, fast=.661, local0=.824, local1=13., smooth=.571, skew=0., cl=.03, cl_um=54., rows=0.)
B = json.load(open("/dev/shm/look2/grain_b.json"))[0]["v"]
low = [simulate(v, s)[120:180, 120:180] / TISSUE for v in (K, B) for s in (3, 4)]
print({n: round(value(v)[0], 2) for n, v in (("K", K), ("fit", B))}, {n: {a: round(b, 2) for a, b in value(v)[1].items()} for n, v in (("K", K), ("fit", B))}, B)
k = 480; S = Image.new("L", (4 * (k + 8), 2 * (k + 8)), 255)
for i, r in enumerate((top, low)):
    for j, q in enumerate(r): S.paste(Image.fromarray(np.clip(255 * q / 1.2, 0, 255).astype("uint8")).resize((k, k), Image.LANCZOS), (j * (k + 8), i * (k + 8)))
S.save(O)
