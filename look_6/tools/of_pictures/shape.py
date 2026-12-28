"""shape.py NAME=GLOB ... : the course of single lines in deep pictures: how they turn (over 40 and 80 um), whether one turn goes on in the next (curl) or back (wiggle), free ends, junctions and closed rings in a mm^2, the length between junctions; for bright lines, all outside the rim and in the ring of 0.4 mm about it."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.filters import apply_hysteresis_threshold
from skimage.measure import label
from skimage.morphology import skeletonize
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def zone(im):
    s = nd.gaussian_filter(im, 6); yy, xx = np.mgrid[:300, :300]; mid = np.hypot(yy - 149.5, xx - 149.5) < 60
    lo, hi = np.percentile(s[mid], 5), np.median(s[np.hypot(yy - 149.5, xx - 149.5) > 90])
    dark = s < (lo + hi) / 2; lab = label(dark); ids = lab[mid]; ids = ids[ids > 0]
    dark = nd.binary_fill_holes(lab == np.bincount(ids).argmax()); dark = nd.binary_opening(dark, iterations=5); lab = label(dark)
    return lab == np.bincount(lab[lab > 0]).argmax()


def paths(sk):
    """pieces of a skeleton between ends and junctions, as lists of places"""
    pts = {tuple(p) for p in np.argwhere(sk)}
    near = {p: [(p[0] + a, p[1] + b) for a, b in N8 if (p[0] + a, p[1] + b) in pts] for p in pts}
    deg = {p: len(n) for p, n in near.items()}; nodes = {p for p in pts if deg[p] != 2}; seen, out = set(), []
    for p in nodes:
        for q in near[p]:
            if (p, q) in seen: continue
            way = [p, q]; seen.add((p, q))
            while way[-1] not in nodes:
                n = [r for r in near[way[-1]] if r != way[-2]]
                if not n: break
                way.append(n[0])
            seen.add((way[-1], way[-2])); out.append(way)
    return out, deg


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); valid = np.ones(im.shape, bool); valid[:36, :36] = False
    d = nd.distance_transform_edt(~zone(im)) * 0.01; m0 = im[(d > 0.1) & valid].mean()
    big = np.asarray(Image.fromarray(im.astype(np.float32)).resize((900, 900), Image.BICUBIC)); D = nd.zoom(d, 3, order=1); V = np.kron(valid, np.ones((3, 3), bool))
    b = nd.gaussian_filter(big, 2.0); H = [nd.gaussian_filter(big, 3.0, order=o) for o in ((2, 0), (0, 2), (1, 1))]
    t = np.sqrt(((H[0] - H[1]) / 2) ** 2 + H[2] ** 2); l2 = (H[0] + H[1]) / 2 - t
    r = {}
    ridge = (l2 < 0) & V & (D > 0)
    line = apply_hysteresis_threshold(np.where(ridge, b, 0), 1.1 * m0, 1.9 * m0); sk = skeletonize(line)
    for _ in range(1):  # short spurs away
        ps, deg = paths(sk)
        for w in ps:
            ends = [deg[w[0]] == 1, deg[w[-1]] == 1]
            if sum(ends) == 1 and len(w) < 8:
                for q in w[:-1] if ends[0] else w[1:]: sk[q] = False
        sk = skeletonize(sk)
    ps, deg = paths(sk)
    for name, on in (("", (D > 0.05) & V), ("rim ", (D > 0.05) & (D < 0.4) & V), ("far ", (D > 0.5) & V)):
        area = on.sum() / 9e4; pts = np.argwhere(sk & on); dg = np.array([deg.get(tuple(q), 0) for q in pts])
        junction = label((nd.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") >= 4) & sk & on, connectivity=2).max()
        r[name + "mm in mm2"] = (sk & on).sum() / 300 / area; r[name + "ends in mm2"] = (dg == 1).sum() / area; r[name + "junctions in mm2"] = junction / area
        holes = label(~line & on, connectivity=1); n = np.bincount(holes.ravel())[1:] / 9e4; r[name + "rings in mm2"] = ((n > 0.002) & (n < 0.05)).sum() / area
        turn40, turn80, goes_on, on4, ws = [], [], [], [], []
        long = []
        for w in ps:
            w = np.array(w, float); mid = tuple(w[len(w) // 2].astype(int))
            if not on[mid]: continue
            long.append(len(w) / 300)
            if len(w) < 26: continue
            s = nd.gaussian_filter1d(w, 2.5, axis=0, mode="nearest")
            for lag, to in ((12, turn40), (24, turn80)):
                if len(s) <= 2 * lag: continue
                v = s[lag:] - s[:-lag]; a = np.arctan2(v[:, 0], v[:, 1]); q = np.angle(np.exp(1j * (a[lag:] - a[:-lag]))); to.extend(np.degrees(np.abs(q)).tolist())
                if lag == 12 and len(q) > lag: goes_on.extend((q[lag:] * q[:-lag]).tolist()); on4.extend((q ** 2).tolist())
        r[name + "piece um"] = 1000 * np.average(long, weights=long)
        r[name + "turn 40um deg"] = np.median(turn40); r[name + "turn 40um p90"] = np.percentile(turn40, 90); r[name + "turn 80um deg"] = np.median(turn80) if turn80 else 0
        r[name + "curl (1) wiggle (-1)"] = np.mean(goes_on) / np.mean(on4)
    return r


if __name__ == "__main__":
    sets = []
    for a in sys.argv[1:]:
        n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, [measure(p) for p in files]))
    print(f"{'':24s}" + "".join(f"{n[:9]:>10s}" for n, _ in sets))
    for k in sets[0][1][0]: print(f"{k:24s}" + "".join(f"{np.mean([q[k] for q in v]):10.3f}" for _, v in sets))
