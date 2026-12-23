"""How the fine lines of a picture run and join: of the crests, thinned to so many mm per mm2 by their
brightness, away from wide vessels and the dark centre: junctions and ends per mm, the turn of a line
within 40 and 80 um, the length of a line between junctions, how far lines lie from their neighbours,
and the spread of brightness from line to line and along a line, at a finer pixel (picture enlarged twice).

    python wriggle.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize
from uneven import at_the_tissue, belt, grey, reference, PICTURES

EIGHT = np.ones((3, 3), int)


def paths(sk):
    """The lines of a skeleton between junctions and ends, as ordered pixels."""
    n = ndimage.convolve(sk.astype(int), EIGHT, mode="constant") - 1
    fork = sk & (n > 2)
    parts, count = ndimage.label(sk & ~fork, EIGHT)
    of = ndimage.find_objects(parts)
    for i, box in enumerate(of, start=1):
        q = np.argwhere(parts[box] == i)
        if len(q) < 4:
            continue
        q = q + [box[0].start, box[1].start]
        left = {tuple(v) for v in q}
        def near(v):
            return [(v[0] + a, v[1] + b) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)) if (v[0] + a, v[1] + b) in left]
        ends = [v for v in left if len(near(v)) <= 1]
        if not ends:
            continue
        v, way = min(ends), []
        while v is not None:
            way.append(v); left.discard(v)
            nx = near(v); v = nx[0] if nx else None
        if len(way) >= 4:
            yield np.array(way, float)


def wriggle(raw, barred=None, mm=(14.0, 20.0)):
    seen = at_the_tissue(raw, reference).astype(float)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    wide = ndimage.gaussian_filter(seen / 255.0, 2.0) > 0.52
    bad = (d < 22) | ndimage.binary_dilation(ndimage.binary_opening(wide, iterations=1), iterations=4)
    if barred is not None:
        x0, y0, x1, y1 = barred; bad[y0:y1, x0:x1] = True
    ok = ~bad
    ok[:4] = ok[-4:] = False; ok[:, :4] = ok[:, -4:] = False
    p = ndimage.zoom(seen, 2, order=3)
    ok2 = np.kron(ok, np.ones((2, 2), bool))
    soft = ndimage.gaussian_filter(p, 1.1)
    # ridges: pixels brighter than both neighbours across the direction of least curvature
    hyy, hxx = (ndimage.gaussian_filter(p, 1.4, order=o) for o in ((2, 0), (0, 2)))
    hxy = ndimage.gaussian_filter(p, 1.4, order=(1, 1))
    half = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy**2)
    least = (hxx + hyy) / 2 - half
    strength = np.where(ok2, -least, 0.0)
    ridge = strength > 0
    a = 0.5 * np.arctan2(2 * hxy, hxx - hyy) + np.where(True, np.pi / 2, 0)
    # across the line lies the direction of the most negative curvature
    vx, vy = hxy, least - hxx
    size = np.maximum(np.hypot(vx, vy), 1e-9); vx, vy = vx / size, vy / size
    yy, xx = np.mgrid[: p.shape[0], : p.shape[1]].astype(float)
    one = ndimage.map_coordinates(soft, [yy + vy, xx + vx], order=1, mode="nearest")
    two = ndimage.map_coordinates(soft, [yy - vy, xx - vx], order=1, mode="nearest")
    crest = ridge & ok2 & (soft >= one) & (soft >= two)
    crest = skeletonize(ndimage.binary_closing(crest, EIGHT))
    out = {}
    area = ok2.sum() * 0.005**2
    b = soft[crest]
    order = np.sort(b)[::-1]
    for length in mm:
        k = min(int(length * area / 0.0056), len(order) - 1)
        sk = skeletonize(crest & (soft > order[k]))
        n = ndimage.convolve(sk.astype(int), EIGHT, mode="constant") - 1
        fork, _count = ndimage.label(sk & (n > 2), EIGHT)
        ends = int((sk & (n == 1)).sum())
        long = turn40 = turn80 = 0.0
        w40 = w80 = 0
        lengths, chords, along, means = [], [], [], []
        for way in paths(sk):
            s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))] * 5.0
            long += s[-1]; lengths.append(s[-1])
            if s[-1] >= 60:
                t = np.arange(0, s[-1], 10.0)
                q = np.column_stack([np.interp(t, s, way[:, j]) for j in (0, 1)])
                q = ndimage.gaussian_filter1d(q, 1.0, axis=0, mode="nearest")
                v = np.unwrap(np.arctan2(*np.diff(q, axis=0).T))
                if len(v) > 4:
                    turn40 += np.abs(v[4:] - v[:-4]).sum(); w40 += len(v) - 4
                if len(v) > 8:
                    turn80 += np.abs(v[8:] - v[:-8]).sum(); w80 += len(v) - 8
                g = soft[way[:, 0].astype(int), way[:, 1].astype(int)]
                along.append(g.std() / g.mean()); means.append(g.mean())
        out[f"fork/mm {length:.0f}"] = _count / long * 1000
        out[f"end/mm {length:.0f}"] = ends / long * 1000
        out[f"turn40 {length:.0f}"] = np.degrees(turn40 / max(w40, 1))
        out[f"turn80 {length:.0f}"] = np.degrees(turn80 / max(w80, 1))
        lengths = np.array(lengths)
        out[f"line um {length:.0f}"] = float((lengths**2).sum() / lengths.sum())
        out[f"along cv {length:.0f}"] = float(np.mean(along))
        out[f"between cv {length:.0f}"] = float(np.std(means) / np.mean(means))
    return out


if __name__ == "__main__":
    rows = {n: wriggle(grey(str(p)), b) for n, (p, b) in PICTURES.items()}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); rows[n] = wriggle(grey(path))
    print(f"{'':14s}" + "".join(f"{n[:8]:>9s}" for n in rows))
    for k in rows["sacconi"]:
        print(f"{k:14s}" + "".join(f"{rows[n][k]:9.3f}" for n in rows))
