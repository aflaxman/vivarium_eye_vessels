"""spectrum.py ZONE NAME=PICTURE[,PICTURE] ... : how the contrast of a zone (middle, ring, outer) is spread over sizes: the share of the variance (mean taken away, 400 um and finer) in bands of the wavelength in um, across rows (x) and down columns (y) apart, from differences of the picture smoothed by gaussians inside the zone alone."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)
LAGS = (1, 2, 3, 4, 6, 8)


def one(p, zone):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]
    if n != 300: im = np.asarray(Image.fromarray(im.astype(np.float32)).resize((300, 300), Image.LANCZOS)); n = 300
    m = middle(im); inside = nd.distance_transform_edt(m) * 3 / n; d = nd.distance_transform_edt(~m) * 3 / n; edge = np.zeros_like(m); edge[6:-6, 6:-6] = True
    if "singer" in p: edge[:60, :60] = False
    q = {"middle": inside > .03, "ring": (d > .08) & (d <= .45), "outer": d > .45}[zone] & edge; g = im - nd.gaussian_filter(im * q, 8) / np.maximum(nd.gaussian_filter(q.astype(float), 8), 1e-6); v = (g[q] ** 2).mean(); r = [im[q].mean(), np.sqrt(v) / im[q].mean()]
    for ax in (1, 0):
        for lag in LAGS:
            a = np.take(g, range(0, n - lag), ax); b = np.take(g, range(lag, n), ax); w = np.take(q, range(0, n - lag), ax) & np.take(q, range(lag, n), ax); r.append((a[w] * b[w]).mean() / v)
    return r


zone = sys.argv[1]; print(f"{zone:12s}" + "".join(f"{x:>8s}" for x in ["mean", "cv"] + [f"x{l}" for l in LAGS] + [f"y{l}" for l in LAGS]))
for a in sys.argv[2:]:
    x = np.array([one(p, zone) for p in a.split("=")[1].split(",")]); print(f"{a.split('=')[0]:12s}" + "".join(f"{v:8.2f}" for v in x.mean(0)) + ("\n" + f"{'  sd':12s}" + "".join(f"{v:8.2f}" for v in x.std(0, ddof=1)) + "\n" + "\n".join(f"  {p.split('/')[-1][:9]:10s}" + "".join(f"{v:8.2f}" for v in row) for p, row in zip(a.split("=")[1].split(","), x)) if a.startswith("published") else ""))
