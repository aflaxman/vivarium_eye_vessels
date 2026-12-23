"""How the lines beside the dark centre run, and what crosses towards it, by distance from its rim."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES
BANDS = ((0, 3), (3, 6), (6, 10), (10, 15), (15, 25), (25, 40), (40, 60))


def ways_of(raw):
    p = at_the_tissue(raw, reference).astype(float) / 255
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    soft = ndimage.gaussian_filter(p, 1.2)
    gy, gx = np.gradient(soft)
    j11, j22, j12 = (ndimage.gaussian_filter(a, 1.5) for a in (gx * gx, gy * gy, gx * gy))
    line = 0.5 * np.arctan2(2 * j12, j11 - j22) + np.pi / 2
    strong = np.hypot(j11 - j22, 2 * j12)
    ry, rx = np.gradient(ndimage.gaussian_filter(d - ndimage.distance_transform_edt(zone), 3.0))
    of_rim = np.arctan2(ry, rx) + np.pi / 2
    along = np.cos(2 * (line - of_rim))
    out = {}
    for lo, hi in BANDS:
        m = (d > lo) & (d <= hi)
        out[f"along {lo}-{hi}"] = float((along * strong)[m].sum() / strong[m].sum())
    # arrivals: bright vessels that cross a line round the zone, by how far along the line they are wide
    smooth = ndimage.gaussian_filter(p, 1.0)
    cy, cx = ndimage.center_of_mass(zone)
    for away in (4, 8, 15, 30):
        yy, xx = np.nonzero((d >= away - 0.5) & (d < away + 0.5))
        turn = np.argsort(np.arctan2(yy - cy, xx - cx))
        v = smooth[yy[turn], xx[turn]]
        for level in (0.35, 0.6):
            on = v > level
            out[f"cross {away} >{level}"] = float((on & ~np.roll(on, 1)).sum())
        out[f"round {away}"] = float(len(v)) * 0.01
        out[f"bright {away}"] = float((v > 0.35).mean())
    return out


if __name__ == "__main__":
    rows = {n: ways_of(grey(str(q))) for n, (q, _) in PICTURES.items() if n != "kawai"}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        rows[n] = ways_of(grey(path))
    names = list(next(iter(rows.values())))
    print(f"{'':16s}" + "".join(f"{n[:9]:>10s}" for n in rows) + "     real mean   ours")
    for name in names:
        v = np.array([rows[n][name] for n in rows])
        print(f"{name:16s}" + "".join(f"{x:10.2f}" for x in v) + f"   {v[:4].mean():8.2f} {v[4:].mean():8.2f}  {(v[4:].mean() - v[:4].mean()) / max(v[:4].std(ddof=1), 1e-9):+6.1f}")
