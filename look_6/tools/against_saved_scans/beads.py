"""beads.py NAME=PATTERN ... : how uneven wide vessels are along their middle line: spread of the grey of the line pixels within 60 um over their mean, for lines whose smoothed grey is above 150; and the same for middling (100 to 150)"""
import glob, sys, warnings
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize
warnings.filterwarnings("ignore")
def one(f):
    im = np.asarray(Image.open(f).convert("L"), float); g = gaussian_filter(im, 1.5); out = []
    for lo, hi in ((150, 999), (100, 150)):
        sk = skeletonize(g > 100); y, x = np.nonzero(sk); s = g[y, x]; k = (s > lo) & (s <= hi) & (x > 4) & (x < 295) & (y > 4) & (y < 295); y, x = y[k], x[k]
        if len(x) < 100: out += [np.nan] * 3; continue
        v = im[y, x]; t = cKDTree(np.c_[x, y]); near = t.query_ball_point(np.c_[x, y], 6.0); q = [(np.std(v[n]) / np.mean(v[n]), np.percentile(v[n], 90) / np.median(v[n])) for n in near if len(n) >= 8]
        out += [np.median([a for a, _ in q]), np.median([b for _, b in q]), np.mean(v >= 250)]
    return out
for a in sys.argv[1:]:
    name, pattern = a.split("=", 1); R = np.array([one(f) for f in sorted(glob.glob(pattern)) if "good062" not in f]); m = np.nanmedian(R, 0); s = (np.nanpercentile(R, 75, 0) - np.nanpercentile(R, 25, 0)) / 1.349
    print(f"{name:8s} n {len(R):3d}  wide: spread {m[0]:.3f} ({s[0]:.3f}) 90th/median {m[1]:.3f} ({s[1]:.3f}) white {m[2]:.3f} ({s[2]:.3f})   middling: {m[3]:.3f} ({s[3]:.3f}) {m[4]:.3f} ({s[4]:.3f})")
