"""patch.py ZONE NAME=PICTURE[,PICTURE] ... : how bright and how rich in contrast patches of the picture are, and how the two go together. Over bells of sigma 60, 100 and 150 um in the zone: the sd of the logarithm of the mean grey; the mean and the sd of the contrast (sd over mean inside the bell); their correlation; and the level of the dark places (20th percentile of 70 um) over the mean of the patch, in the dimmest and in the brightest quarter of the patches."""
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
    q = {"ring": (d > .05) & (d <= .45), "outer": d > .45}[zone] & edge; s = nd.gaussian_filter(im, 0.6); F = nd.percentile_filter(s, 20, size=7); r = []
    for sig in (6, 10, 15):
        w = np.maximum(nd.gaussian_filter(q.astype(float), sig), 1e-6); mean = lambda X: nd.gaussian_filter(X * q, sig) / w
        M = mean(s); C = np.sqrt(np.maximum(mean(s**2) - M**2, 0)) / np.maximum(M, 1); f = mean(F) / np.maximum(M, 1); M, C, f = M[q], C[q], f[q]; lo, hi = np.quantile(M, (.25, .75))
        r += [np.log(M).std(), C.mean(), C.std(), np.corrcoef(np.log(M), C)[0, 1], f[M < lo].mean(), f[M > hi].mean()]
    return r


zone = sys.argv[1]; print(f"{zone:12s}" + "".join(f"{x:>7s}" for x in [f"{a}{b}" for b in (60, 100, 150) for a in ("sdM", "C", "sdC", "MC", "fdim", "fbr")]))
for a in sys.argv[2:]:
    x = np.array([one(p, zone) for p in a.split("=")[1].split(",")]); print(f"{a.split('=')[0]:12s}" + "".join(f"{v:7.3f}" for v in x.mean(0)) + ("\n" + "\n".join(f"  {p.split('/')[-1][:9]:10s}" + "".join(f"{v:7.3f}" for v in row) for p, row in zip(a.split("=")[1].split(","), x)) if a.startswith("published") else ""))
