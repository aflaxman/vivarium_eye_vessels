"""What leaves a wide vessel: along a line that keeps 25, 40 or 60 um from its wall, the crests per mm
that are brighter than so much of white (greys matched), and how many of them go on to 120 um and to
200 um from the wall as a line that stays that bright.
    python twigs.py NAME=PICTURE ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from skimage import measure
from skimage.morphology import remove_small_objects
from uneven import at_the_tissue, belt, grey, reference, PICTURES
Z = 4
LEVELS = (130, 170, 210)


def wide_mask(big, low):
    soft = ndimage.gaussian_filter(big, 0.6 * Z)
    on = soft > 125
    r = low / 2 / (10.0 / Z)
    inside = ndimage.distance_transform_edt(on)
    core = inside >= r * 0.80
    wide = (ndimage.distance_transform_edt(~core) <= r * 0.80 + 0.3) & on
    return remove_small_objects(wide, int(500 * 30 / (10.0 / Z) ** 2))


def twigs(raw, barred=None, low=28.0):
    m = at_the_tissue(raw, reference).astype(float)
    big = np.clip(ndimage.zoom(m, Z, order=3, grid_mode=True, mode="nearest"), 0, 255)
    wide = wide_mask(big, low)
    out = ndimage.distance_transform_edt(~wide) * 10.0 / Z
    d = ndimage.distance_transform_edt(~belt.zone_of(raw))
    ok = np.repeat(np.repeat(d > 20, Z, 0), Z, 1)
    e = 6 * Z
    ok[:e] = ok[-e:] = False; ok[:, :e] = ok[:, -e:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred; ok[y0 * Z : y1 * Z, x0 * Z : x1 * Z] = False
    soft = ndimage.gaussian_filter(big, 0.35 * Z)
    res = []
    mm = 0.0
    counts = {(a, l): 0 for a in (25, 40, 60) for l in LEVELS}
    for a in (25, 40, 60):
        total = 0.0
        for c in measure.find_contours(out, a):
            if len(c) < 60:
                continue
            step = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
            at = np.arange(0, step[-1], 1.0)
            c = np.column_stack([np.interp(at, step, c[:, k]) for k in (0, 1)])
            v = ndimage.map_coordinates(soft, c.T, order=1, mode="nearest")
            g = ok[np.clip(c[:, 0].astype(int), 0, ok.shape[0] - 1), np.clip(c[:, 1].astype(int), 0, ok.shape[1] - 1)]
            total += g.sum() * 10.0 / Z / 1000
            p = (v[1:-1] >= v[:-2]) & (v[1:-1] > v[2:]) & g[1:-1]
            i = np.flatnonzero(p) + 1
            for l in LEVELS:
                counts[a, l] += int((v[i] >= l).sum())
        for l in LEVELS:
            res.append(counts[a, l] / max(total, 1e-9))
        mm = total
    # bright pieces that touch a wide vessel: their length beyond the wall
    th = {}
    for l in (150, 190):
        lab, n = ndimage.label((soft >= l) & ~wide & (out > 7.5), np.ones((3, 3)))
        if n == 0:
            th[l] = (0, 0, 0); continue
        near = ndimage.minimum(out, lab, np.arange(1, n + 1))
        far = ndimage.maximum(out, lab, np.arange(1, n + 1))
        there = ndimage.maximum(ok, lab, np.arange(1, n + 1)) > 0
        t = there & (near < 15)
        th[l] = tuple(float((t & (far >= f)).sum()) for f in (50, 100, 200))
    wall = mm  # mm of the parallel at 60 um
    return res, [x / max(wall, 1e-9) for l in (150, 190) for x in th[l]], mm


if __name__ == "__main__":
    rows = [(n, grey(str(path)), barred) for n, (path, barred) in PICTURES.items()]
    rows += [(g.split("=", 1)[0], grey(g.split("=", 1)[1]), None) for g in sys.argv[1:]]
    print(" " * 12 + "crests a mm at 25 um     at 40 um             at 60 um          | pieces from the wall, a mm, that reach 50, 100, 200 um")
    print(" " * 12 + "".join(f"{l:7d}" for _ in range(3) for l in LEVELS) + " |" + "".join(f"{x:>8s}" for x in ("150:50", "100", "200", "190:50", "100", "200")) + "   mm")
    for n, p, b in rows:
        r, t, mm = twigs(p, b)
        print(f"{n:12s}" + "".join(f"{v:7.2f}" for v in r) + " |" + "".join(f"{v:8.2f}" for v in t) + f"{mm:6.1f}")
