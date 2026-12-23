"""How straight the wide vessels of a picture are: the centre line of every wide vessel between two
junctions, found on the softened picture, against the same line smoothed: rms of the distance (um),
and the share of its length at which the direction changes by more than 20 degrees within 60 um.

    python kinks.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize, remove_small_objects
from uneven import at_the_tissue, belt, grey, reference, PICTURES


def lines(mask):
    sk = skeletonize(mask)
    n = ndimage.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1
    fork = sk & (n > 2)
    parts, k = ndimage.label(sk & ~ndimage.binary_dilation(fork, np.ones((3, 3))), np.ones((3, 3)))
    for i in range(1, k + 1):
        q = np.argwhere(parts == i)
        if len(q) < 28:
            continue
        # order along the line: from an end
        left = {tuple(v) for v in q}
        near = lambda v: [(v[0] + a, v[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (v[0] + a, v[1] + b) in left]
        ends = [v for v in left if len(near(v)) == 1]
        if not ends:
            continue
        v, way = sorted(ends)[0], []
        while v is not None:
            way.append(v); left.discard(v)
            nx = near(v)
            v = min(nx, key=lambda w: abs(w[0] - v[0]) + abs(w[1] - v[1])) if nx else None
        if len(way) >= 28:
            yield np.array(way, float)


def kinks(raw, barred=None, um=10.0):
    p = at_the_tissue(raw, reference).astype(float) / 255.0
    soft = ndimage.gaussian_filter(np.minimum(p, 1.0), 1.7)
    mask = remove_small_objects(ndimage.zoom(soft, 2, order=1) > 0.50, 300)
    if barred is not None:
        x0, y0, x1, y1 = barred
        mask[2 * y0 : 2 * y1, 2 * x0 : 2 * x1] = False
    dev, turn, long, w = [], [], 0.0, []
    for way in lines(mask):
        fine = ndimage.gaussian_filter1d(way, 3.0, axis=0, mode="nearest")
        coarse = ndimage.gaussian_filter1d(way, 16.0, axis=0, mode="nearest")
        cut = slice(10, -10)
        t = np.gradient(coarse, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        off = fine - coarse
        side = off[:, 0] * t[:, 1] - off[:, 1] * t[:, 0]
        # the bend of a smooth arc is no wander: what is left after a slower smoothing
        side = side - ndimage.gaussian_filter1d(side, 24.0, mode="nearest")
        dev.append(side[cut]); 
        g = np.gradient(fine, axis=0); a = np.unwrap(np.arctan2(g[:, 0], g[:, 1]))
        h = 6
        d = np.abs(a[2 * h :] - a[: -2 * h])
        turn.append(d[4:-4]); long += len(way) * um / 2
    dev, turn = np.concatenate(dev), np.degrees(np.concatenate(turn))
    return [long / 1000.0, float(np.sqrt((dev**2).mean()) * um / 2), *(float(v) for v in np.quantile(turn, (0.5, 0.75, 0.9))), float((turn > 25).mean())]


if __name__ == "__main__":
    print(f"{'':14s}{'mm':>8s}{'rms um':>8s}{'turn q50':>9s}{'q75':>8s}{'q90':>8s}{'>25deg':>8s}")
    rows = [(n, grey(str(p)), b) for n, (p, b) in PICTURES.items()] + [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    for n, raw, b in rows:
        print(f"{n:14s}" + "".join(f"{v:8.2f}" for v in kinks(raw, b)))
