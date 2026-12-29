"""exposure.py NAME=PICTURE,PICTURE ... : of the tissue 0.15 mm and more from the rim (corner left out): the mean grey, the share of black (0) and of white (>= 250), the 50th, 90th, 97th percentile, and the ratio of the standard deviation to the mean"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S = Path("SCRATCH"); sys.path.insert(0, str(S / "rows_w3/deep/scripts"))
import scatter
def rows(p, far=150.0):
    im = Image.open(p).convert("L"); im = im if im.size == (300, 300) else im.resize((300, 300), Image.LANCZOS)
    a = np.asarray(im).astype(float); m, um = scatter.middle(a / 255.0); r = np.where(m, -1.0, nd.distance_transform_edt(~m) * um)
    v = a[(r >= far) & ~scatter.CORNER]; mid = a[nd.distance_transform_edt(m) * um > 150]
    return [v.mean(), 100 * (v <= 2).mean(), 100 * (v >= 250).mean(), *np.percentile(v, (50, 90, 97)), v.std() / v.mean(), mid.mean(), mid.std()]
print("%-28s %7s %7s %7s %6s %6s %6s %6s %7s %7s" % ("", "mean", "black%", "white%", "p50", "p90", "p97", "cv", "middle", "its sd"))
for a in sys.argv[1:]:
    n, ps = a.split("=", 1); T = []
    for p in ps.split(","):
        T.append(rows(p)); print("%-28s " % (n + " " + Path(p).stem)[:28] + " ".join("%7.2f" % x for x in T[-1]))
    print("%-28s " % (n + " MEAN") + " ".join("%7.2f" % x for x in np.mean(T, 0)))
