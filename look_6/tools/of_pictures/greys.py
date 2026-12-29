"""greys.py NAME=PICTURE[,PICTURE] ... : the grey levels of every picture: quantiles in the outer field, the ring and the dark middle, the crest level (90th percentile of the lightly smoothed picture), and the share of white pixels."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)


def one(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]
    if n != 300: im = np.asarray(Image.fromarray(im.astype(np.float32)).resize((300, 300), Image.LANCZOS)); n = 300
    m = middle(im); d = nd.distance_transform_edt(~m) * 3 / n; i = nd.distance_transform_edt(m) * 3 / n; edge = np.zeros_like(m); edge[4:-4, 4:-4] = True
    if "singer" in p: edge[:60, :60] = False
    r = []
    for q in ((d > .45) & edge, (d > .05) & (d <= .45) & edge, i > .05):
        r += [im[q].mean()] + list(np.quantile(im[q], (.05, .25, .5, .75, .95, .99)))
    return np.array(r + [100 * (im > 250).mean(), 100 * (im < 5).mean()])


print(f"{'':22s}" + "".join(f"{z:>44s}" for z in ("outer: mean 5 25 50 75 95 99 %", "ring", "middle")) + "  white% black%")
for a in sys.argv[1:]:
    name, ps = a.split("="); v = np.array([one(p) for p in ps.split(",")])
    if name.startswith("published"):
        for p, w in zip(ps.split(","), v): print(f"  {p.split('/')[-1][:18]:20s}" + "".join(f"{u:6.0f}" + ("  " if k in (6, 13, 20) else "") for k, u in enumerate(w)))
    print(f"{name:22s}" + "".join(f"{u:6.0f}" + ("  " if k in (6, 13, 20) else "") for k, u in enumerate(v.mean(0))))
