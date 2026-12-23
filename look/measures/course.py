"""How the larger vessels wind: along their centre lines (paths of 500 um and more) the change of direction over 80, 150, 250 and 400 um
(root mean square, degrees, directions over 60 um), the stray from the chord of 300 um (um), and how their width changes over 300 um.
python course.py NAME=PIC ..."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize, remove_small_objects
from skimage.graph import route_through_array
from uneven import at_the_tissue, grey, reference
warnings.filterwarnings("ignore")
Z = 3


def paths(skel):
    """Ways along a skeleton, straight on through every junction, longest first; every pixel once."""
    pts = {tuple(v) for v in np.argwhere(skel)}
    def near(a): return [(a[0] + i, a[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (a[0] + i, a[1] + j) in pts]
    ends = [a for a in pts if len(near(a)) == 1]; used, out = set(), []
    for e in sorted(ends):
        if e in used: continue
        way = [e]; used.add(e)
        while True:
            here = way[-1]; back = way[max(0, len(way) - 12)]
            some = [b for b in near(here) if b not in used]
            if not some: break
            h = np.subtract(here, back)
            best = max(some, key=lambda b: np.dot(np.subtract(b, here), h) / (np.hypot(*np.subtract(b, here)) * max(np.hypot(*h), 1e-9)))
            way.append(best); used.add(best)
        out.append(np.array(way, float))
    return sorted(out, key=len, reverse=True)


def course(path):
    p = at_the_tissue(grey(path), reference).astype(float)
    q = nd.gaussian_filter(nd.zoom(p, Z, order=3), 0.9 * Z)
    m = remove_small_objects(nd.binary_opening(q > 150, iterations=int(0.75 * Z)), 60 * Z * Z)
    d = nd.distance_transform_edt(m); s = skeletonize(m)
    turn, stray, widths = {k: [] for k in (80, 150, 250, 400)}, [], []; long = 0
    for w in paths(s):
        step = np.hypot(*np.diff(w, axis=0).T); at = np.concatenate([[0], np.cumsum(step)]) * 10 / Z
        if at[-1] < 500: continue
        long += at[-1]
        g = np.arange(0, at[-1], 5.0); x = nd.gaussian_filter1d(np.interp(g, at, w[:, 1]), 4) * 10 / Z; y = nd.gaussian_filter1d(np.interp(g, at, w[:, 0]), 4) * 10 / Z
        r = nd.gaussian_filter1d(np.interp(g, at, d[w[:, 0].astype(int), w[:, 1].astype(int)]), 6) * 20 / Z
        a = np.unwrap(np.arctan2(y[12:] - y[:-12], x[12:] - x[:-12]))
        for k in turn:
            n = k // 5
            if len(a) > n: turn[k] += list(np.degrees(a[n:] - a[:-n]))
        n = 60
        for i in range(0, len(x) - n, 4):
            cx, cy = x[i + n] - x[i], y[i + n] - y[i]; c = np.hypot(cx, cy)
            stray.append(np.abs((x[i : i + n] - x[i]) * cy - (y[i : i + n] - y[i]) * cx).max() / max(c, 1))
        if len(r) > n: widths += list(np.abs(np.log(r[n:] / r[:-n])))
    return [np.sqrt(np.mean(np.square(v))) for v in turn.values()], np.mean(stray), np.mean(widths), long / 1000


if __name__ == "__main__":
    print(f"{'':10s} turn over 80, 150, 250, 400 um | stray of 300 um | |ln width| over 300 um | mm")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); t, s, w, l = course(path)
        print(f"{n:10s} " + " ".join(f"{v:6.1f}" for v in t) + f" | {s:5.1f} | {w:.3f} | {l:.1f}")
