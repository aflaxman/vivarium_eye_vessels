"""outwards.py NAME=PICTURE[,PICTURE] ... : how bright the picture is by how far (mm) a place lies outside the edge of the dark middle, over the mean of its whole field outside: mean grey, and the contrast (sd over mean of the picture smoothed over 60 um) and the share of places that are dark, in rings."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)
RINGS = [(0.02, .15), (.15, .3), (.3, .45), (.45, .6), (.6, .75), (.75, .9), (.9, 1.05), (1.05, 1.25)]


def one(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]
    if n != 300: im = np.asarray(Image.fromarray(im.astype(np.float32)).resize((300, 300), Image.LANCZOS)); n = 300
    m = middle(im); d = nd.distance_transform_edt(~m) * 3 / n; edge = np.zeros_like(m); edge[4:-4, 4:-4] = True
    if "singer" in p: edge[:60, :60] = False
    whole = im[(d > .02) & edge].mean(); r = []
    for lo, hi in RINGS: r.append(im[(d > lo) & (d <= hi) & edge].mean() / whole)
    s = nd.gaussian_filter(im, 1.0); hi = np.quantile(s[(d > .02) & edge], .9)
    crest = [np.quantile(s[(d > lo) & (d <= h) & edge], .9) / hi for lo, h in RINGS]
    return np.array(r + crest)


print(f"{'':12s}" + " ".join(f"{(a+b)/2:5.2f}" for a, b in RINGS) + "  | crest " + " ".join(f"{(a+b)/2:5.2f}" for a, b in RINGS))
for a in sys.argv[1:]:
    name, ps = a.split("="); v = np.array([one(p) for p in ps.split(",")])
    if name.startswith("published"):
        for p, w in zip(ps.split(","), v): print(f"  {p.split('/')[-1][:8]:10s}" + " ".join(f"{u:5.2f}" for u in w[:len(RINGS)]) + "  |       " + " ".join(f"{u:5.2f}" for u in w[len(RINGS):]))
    m, s = v.mean(0), v.std(0, ddof=1)
    print(f"{name:12s}" + " ".join(f"{u:5.2f}" for u in m[:len(RINGS)]) + "  |       " + " ".join(f"{u:5.2f}" for u in m[len(RINGS):]))
    print(f"{'  sd':12s}" + " ".join(f"{u:5.2f}" for u in s[:len(RINGS)]) + "  |       " + " ".join(f"{u:5.2f}" for u in s[len(RINGS):]))
