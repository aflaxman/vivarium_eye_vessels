"""voids.py NAME=PICTURE[,PICTURE] ... : empty places and dots in the outer field (beyond 0.45 mm from the rim) and in the ring: how far the pixels lie from the next one that is brighter than half and than once the mean of the zone (um: mean, 95th, 99.5th percentile), the share of discs of 80 and 120 um with a mean below 0.4 of the zone's; and the pieces of what is brighter than 1.6 means: how many in mm2, the share of the bright area in round ones (longest below 1.6 of the shortest axis) and in small ones (below 6 pixels)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src = open(f"{HERE}/middle.py").read().split("\nout=[]")[0]; exec(src)


def one(p, zone):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]; m = middle(im); d = nd.distance_transform_edt(~m) * 3 / n; edge = np.zeros_like(m); edge[6:-6, 6:-6] = True
    if "singer" in p: edge[:60, :60] = False
    q = ((d > .45) if zone == "outer" else (d > .08) & (d <= .45)) & edge; mean = im[q].mean(); r = []
    for t in (0.5, 1.0):
        e = nd.distance_transform_edt(~(im > t * mean)) * 3000 / n; r += [e[q].mean(), np.percentile(e[q], 95), np.percentile(e[q], 99.5)]
    for um in (80, 120):
        k = int(round(um / 10 / 2)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; disc = (np.hypot(yy, xx) <= k + .3).astype(float); g = nd.convolve(im, disc / disc.sum()); r.append(np.mean(g[q] < 0.4 * mean))
    b = (im > 1.6 * mean) & q; lab, c = nd.label(b, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]; round_ = 0
    for i, sl in enumerate(nd.find_objects(lab)):
        yy, xx = np.nonzero(lab[sl] == i + 1)
        if len(yy) < 3: round_ += len(yy); continue
        ev = np.linalg.eigvalsh(np.cov(np.vstack([yy, xx])) + np.eye(2) / 12)
        if np.sqrt(ev[1] / ev[0]) < 1.6: round_ += len(yy)
    r += [c / (q.sum() * (3 / n) ** 2), round_ / b.sum(), size[size < 6].sum() / b.sum(), size.mean()]
    return r


NAMES = ["d.5 mean", "p95", "p99.5", "d1 mean", "p95", "p99.5", "dim80", "dim120", "pieces", "round", "small", "px"]
for zone in ("outer", "ring"):
    print(f"{zone:12s}" + "".join(f"{x:>9s}" for x in NAMES))
    for a in sys.argv[1:]:
        x = np.array([one(p, zone) for p in a.split("=")[1].split(",")]); print(f"{a.split('=')[0]:12s}" + "".join(f"{v:9.3f}" if v < 1 else f"{v:9.1f}" for v in x.mean(0)) + ("\n" + f"{'  sd':12s}" + "".join(f"{v:9.3f}" if v < 1 else f"{v:9.1f}" for v in x.std(0, ddof=1)) if a.startswith("published") else ""))
