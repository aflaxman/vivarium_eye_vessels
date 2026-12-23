"""Do neighbouring threads run alike? The agreement of direction (cos of twice the angle between two
crest points; 1 alike, 0 by chance) by where the second point lies from the first: along its line or
beside it, 30 to 300 um away. Away from wide vessels and from the dark centre.

    python beside.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES

R = 32  # pixels of 10 um: the farthest neighbour
FAR = (3, 5, 7, 10, 14, 20, 30)


def directions(raw, barred=None, near=25):
    p = at_the_tissue(raw, reference).astype(float) / 255.0
    d = ndimage.distance_transform_edt(~belt.zone_of(raw))
    wide = ndimage.binary_opening(ndimage.gaussian_filter(p, 2.0) > 0.52, iterations=1)
    ok = (d > near) & ~ndimage.binary_dilation(wide, iterations=4)
    ok[:5] = ok[-5:] = False
    ok[:, :5] = ok[:, -5:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred
        ok[y0:y1, x0:x1] = False
    s = 0.9
    hxx = ndimage.gaussian_filter(p, s, order=(0, 2)); hyy = ndimage.gaussian_filter(p, s, order=(2, 0)); hxy = ndimage.gaussian_filter(p, s, order=(1, 1))
    root = np.hypot(0.5 * (hxx - hyy), hxy)
    curve = np.maximum(-(0.5 * (hxx + hyy) - root), 0.0)
    along = 0.5 * np.arctan2(hxy, 0.5 * (hxx - hyy)) + np.pi / 2  # of the smaller second derivative is across; the line runs along the larger
    # the larger eigenvalue (least negative) belongs to the direction along the line
    along = 0.5 * np.arctan2(2 * hxy, hxx - hyy)
    return along, np.where(ok, curve, 0.0), ok


def beside(raw, barred=None, near=25):
    a, w, ok = directions(raw, barred, near)
    c, s = np.cos(2 * a), np.sin(2 * a)
    n = a.shape[0]
    out = {}
    yy, xx = np.mgrid[-R : R + 1, -R : R + 1]
    r = np.hypot(xx, yy)
    acc = {(k, f): [0.0, 0.0] for k in ("along", "beside") for f in FAR}
    for dy in range(0, R + 1):
        for dx in range(-R, R + 1):
            if dy == 0 and dx <= 0:
                continue
            rr = np.hypot(dx, dy)
            hit = [f for f in FAR if abs(rr - f) <= max(0.6, 0.1 * f)]
            if not hit:
                continue
            f = hit[0]
            i0, i1 = 0, n - dy
            j0, j1 = max(0, -dx), min(n, n - dx)
            A = (slice(i0, i1), slice(j0, j1)); B = (slice(i0 + dy, i1 + dy), slice(j0 + dx, j1 + dx))
            ww = w[A] * w[B]
            agree = c[A] * c[B] + s[A] * s[B]
            t2 = 2 * np.arctan2(dy, dx)
            for q in (A, B):
                rel = c[q] * np.cos(t2) + s[q] * np.sin(t2)  # 1: the other lies along the line, -1: beside it
                for k, m in (("along", rel > 0.7), ("beside", rel < -0.7)):
                    acc[k, f][0] += float((ww * agree * m).sum()); acc[k, f][1] += float((ww * m).sum())
    return {k: v[0] / max(v[1], 1e-12) for k, v in acc.items()}


if __name__ == "__main__":
    print(" " * 14 + "".join(f"{'al ' + str(10 * f):>8s}" for f in FAR) + "".join(f"{'be ' + str(10 * f):>8s}" for f in FAR))
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    for n, p, b in rows:
        v = beside(p, b)
        print(f"{n:14s}" + "".join(f"{v['along', f]:8.3f}" for f in FAR) + "".join(f"{v['beside', f]:8.3f}" for f in FAR))
