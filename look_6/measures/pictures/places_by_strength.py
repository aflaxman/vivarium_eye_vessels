"""places_by_strength.py published | nine : the gathering places of stars_now.py itself (local maxima of the strength in a window of 45 pixels, more than 60 um outside the rim, more than 8 pixels inside the border), in the order of their strength, whether above its bound of 0.30 or not: the first twelve.
How to run: OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B places_by_strength.py published"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); which = sys.argv[1]; sys.argv = ["x"]
import numpy as np, warnings; warnings.filterwarnings("ignore")
from scipy import ndimage as nd
from stars_now import tensor, score, middle, CORNER, yy, xx
from haze_get import get
from pictures import PAIRS
def strengths(d, apart=22):
    d = np.asarray(d, float); m, um = middle(d / 255.); o = nd.distance_transform_edt(~m) * um; E = np.minimum.reduce([yy, xx, 299 - yy, 299 - xx]); f = (o > 60) & (E > 8) & ~CORNER; w = d[(o > 300) & ~CORNER].mean(); l, t = tensor(d / w)
    s = np.where(f, score(l * (o > 0), t, 20, 160), -1); top = (s == nd.maximum_filter(s, 2 * apart + 1)) & (s > 0); return np.sort(s[top])[::-1]
if __name__ == "__main__":
    V = []; say = lambda n, v: print(f"{n:12s}", " ".join(f"{x:.4f}" for x in v), flush=True)
    for k, (s, d) in PAIRS[which].items(): v = strengths(get(d)); V.append(np.r_[v, np.full(12, np.nan)][:12]); say(k, V[-1])
    V = np.array(V)
    for n, f in (("lowest", np.min), ("highest", np.max), ("mean", np.mean)): say(n, f(V, 0))
