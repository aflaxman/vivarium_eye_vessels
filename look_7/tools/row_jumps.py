"""row_jumps.py NAME=DEEP_PATTERN ... : single rows at which a scan jumps. For every pair of neighbouring rows the difference between them (mean square over the width, over that of the pairs about it), in both layers; a jump is a pair whose difference stands out in both. Printed a scan: the rows whose
excess (the smaller of the two layers', in the log) is above .15, .25, .4, .7, the likeness of the layers' excess, and how the excess of a row goes with that of the next rows. The same for columns as a control. /opt/vml."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
AGAIN = ("good062", "good074", "good077", "good053", "good068")


def excess(p):
    use = np.hypot(*(np.indices(p.shape) - p.shape[0] / 2)) > 40; u = use[1:] & use[:-1]; s = nd.uniform_filter1d(p, 7, axis=0); d = (p[1:] - p[:-1]) ** 2; v = (d * u).sum(1) / u.sum(1); l = np.log(v + 1e-9); return (l - nd.median_filter(l, 21, mode="nearest"))[4:-4]


def one(f):
    up = f.replace("_deep.png", "_superficial.png"); up = up if os.path.exists(up) else f.replace("_deep.png", ".png"); P = [np.asarray(Image.open(x).convert("L"), float) / 255 for x in (up, f)]; return np.array([[excess(p) for p in P], [excess(p.T) for p in P]])


if __name__ == "__main__":
    with Pool(4, initializer=os.setsid) as pool: G = {a.split("=", 1)[0]: np.array(pool.map(one, [f for f in sorted(glob.glob(a.split("=", 1)[1])) if not any(k in f for k in AGAIN)], chunksize=2)) for a in sys.argv[1:]}
    for way, w in ((0, "rows"), (1, "columns")):
        print("==", w)
        for n, g in G.items():
            a = g[:, way]; both = a.min(1); lk = np.mean([np.corrcoef(x[0], x[1])[0, 1] for x in a]); sd = a.std((0, 2)); c = lambda l: np.mean([(x[0, l:] * x[1, :x.shape[1] - l]).mean() for x in a - a.mean(2, keepdims=True)])
            print(f"{n:8s} jumps a scan above .15 .25 .4 .7: " + " ".join(f"{(both > t).sum(1).mean():5.1f}" for t in (.15, .25, .4, .7)) + f" | scans with one above .4: {(both > .4).any(1).mean():.2f}, above .7: {(both > .7).any(1).mean():.2f} | likeness of the layers {lk:.2f} | spread up {sd[0]:.3f} deep {sd[1]:.3f} | common part at 0 1 2 3 4 6 rows apart (root) " + " ".join(f"{np.sign(c(l)) * abs(c(l)) ** .5:5.3f}" for l in (0, 1, 2, 3, 4, 6)))
