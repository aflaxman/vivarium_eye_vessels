"""levels.py NAME=PICTURE[,PICTURE] ... : mean grey of the outer field (beyond 0.45 mm from the rim), of the ring (0.05 to 0.45 mm) and of the dark middle, their ratios, and the percentiles of the outer field over its mean."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)
print(f"{'':12s}  outer  ring  middle outer/middle ring/outer  outer: black  p50  p75  p90  p97 over mean")
for a in sys.argv[1:]:
    rows = []
    for p in a.split("=")[1].split(","):
        im = np.asarray(Image.open(p).convert("L")).astype(float); m = middle(im); n = im.shape[0]; d = nd.distance_transform_edt(~m) * 3 / n; i = nd.distance_transform_edt(m) * 3 / n
        edge = np.zeros_like(m); edge[4:-4, 4:-4] = True
        if "singer" in p: edge[:60, :60] = False
        o = im[(d > .45) & edge]; r = im[(d > .05) & (d < .45) & edge]; c = im[i > .1]; rows.append([o.mean(), r.mean(), c.mean(), o.mean() / c.mean(), r.mean() / o.mean(), np.mean(o < 2)] + [np.percentile(o, q) / o.mean() for q in (50, 75, 90, 97)])
    x = np.array(rows); print(f"{a.split('=')[0]:12s} " + " ".join(f"{v:6.2f}" for v in x.mean(0)) + ("    sd " + " ".join(f"{v:5.2f}" for v in x.std(0, ddof=1)) if len(x) > 1 else ""))
