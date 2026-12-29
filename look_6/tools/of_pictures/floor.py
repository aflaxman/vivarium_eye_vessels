"""floor.py ZONE NAME=PICTURE[,PICTURE] ... : the level of the dark gaps between the lines, from place to place. The floor is the 20th percentile of the lightly smoothed picture in a window of 70 um; it is read over bells of sigma 50 and 100 um. All over the mean grey of the zone: mean floor, sd over places, 95th and 99th percentile less the median, and the same of the mean brightness (bells of 100 and 200 um)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)


def one(p, zone):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]
    if n != 300: im = np.asarray(Image.fromarray(im.astype(np.float32)).resize((300, 300), Image.LANCZOS)); n = 300
    m = middle(im); d = nd.distance_transform_edt(~m) * 3 / n; edge = np.zeros_like(m); edge[6:-6, 6:-6] = True
    if "singer" in p: edge[:60, :60] = False
    q = {"ring": (d > .05) & (d <= .45), "outer": d > .45}[zone] & edge; level = im[q].mean(); s = nd.gaussian_filter(im, 0.6); F = nd.percentile_filter(s, 20, size=7); r = [level]
    over = lambda X, sig: (nd.gaussian_filter(X * q, sig) / np.maximum(nd.gaussian_filter(q.astype(float), sig), 1e-6))[q] / level
    for sig in (5, 10):
        v = over(F, sig); r += [v.mean(), v.std(), np.quantile(v, .95) - np.median(v), np.quantile(v, .99) - np.median(v)]
    for sig in (10, 20):
        v = over(im, sig); r += [v.std(), np.quantile(v, .95) - np.median(v), np.median(v) - np.quantile(v, .05)]
    return r


zone = sys.argv[1]; print(f"{zone:12s}" + "".join(f"{x:>8s}" for x in ["mean", "F50", "sd", "95", "99", "F100", "sd", "95", "99", "B100sd", "95", "5", "B200sd", "95", "5"]))
for a in sys.argv[2:]:
    x = np.array([one(p, zone) for p in a.split("=")[1].split(",")]); print(f"{a.split('=')[0]:12s}" + "".join(f"{v:8.3f}" for v in x.mean(0)) + ("\n" + "\n".join(f"  {p.split('/')[-1][:9]:10s}" + "".join(f"{v:8.3f}" for v in row) for p, row in zip(a.split("=")[1].split(","), x)) if a.startswith("published") else ""))
