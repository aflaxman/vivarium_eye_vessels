"""The lines beside the dark centre, read outward from its rim.

    python rim_rows.py NAME=PICTURE ...

Greys matched on the tissue. From every place of the rim a profile goes straight outward. Printed:
the mean grey at distances from the rim; the share of the places that lie farther than 30, 40, 50
um from every crest, by distance; the gaps between lines that follow each other outward.
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES
from vivarium_eye_vessels.vnv import octa_continuity as oc

BANDS = ((0, 3), (3, 6), (6, 10), (10, 15), (15, 25), (25, 40))


def rows_of(raw):
    p = at_the_tissue(raw, reference).astype(float)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    # the rim as the line along which the first vessels stand
    img = p / 255.0
    w = oc.white(p)
    everywhere = np.ones_like(zone)
    crest = oc.crests(p, 10.0, everywhere, w)
    c, b = crest["crest"], crest["brightness"]
    on = c & (b > 0.22 * w)
    off = ndimage.distance_transform_edt(~on)
    out = {}
    for lo, hi in BANDS:
        m = (d > lo) & (d <= hi)
        out[f"grey {lo}-{hi}"] = float(p[m].mean())
    for lo, hi in BANDS:
        m = (d > lo) & (d <= hi)
        out[f"far3 {lo}-{hi}"] = float((off[m] > 3.0).mean())
    # gaps outward
    soft = ndimage.gaussian_filter(d, 2.0)
    gy, gx = np.gradient(soft)
    yy, xx = np.nonzero((d > 0.5) & (d <= 1.5))
    size = np.maximum(np.hypot(gx, gy), 1e-9)
    ux, uy = (gx / size)[yy, xx], (gy / size)[yy, xx]
    t = np.arange(-2.0, 30.0, 0.25)
    at = np.array([yy[:, None] + t[None] * uy[:, None], xx[:, None] + t[None] * ux[:, None]])
    fine = ndimage.map_coordinates(ndimage.gaussian_filter(p, 0.5), at, order=1, mode="nearest")
    gaps, first, second = [], [], []
    for v in fine:
        up = np.flatnonzero((v[1:-1] >= v[:-2]) & (v[1:-1] > v[2:])) + 1
        up = up[v[up] > 0.22 * w]
        keep = []
        for i in up:
            if keep and v[keep[-1] : i + 1].min() > 0.75 * min(v[keep[-1]], v[i]):
                if v[i] > v[keep[-1]]:
                    keep[-1] = i
                continue
            keep.append(i)
        where = t[keep]
        if len(where) > 1:
            first.append(where[0]); second.append(where[1])
        near = where[where < 20.0]
        gaps.extend(np.diff(near))
    gaps = 10.0 * np.array(gaps)
    for q in (0.25, 0.5, 0.75, 0.9):
        out[f"gap q{int(100 * q)}"] = float(np.quantile(gaps, q))
    out["first"] = float(10 * np.median(first))
    out["second-first"] = float(10 * np.median(np.array(second) - np.array(first)))
    out["lines in 200"] = float(len(gaps) / max(len(fine), 1) + 1)
    # the longest dark way along the rim: the largest circles without a crest in the belt
    m = (d > 2) & (d <= 20)
    out["hole q90"] = float(10 * np.quantile(off[m], 0.9))
    out["hole q99"] = float(10 * np.quantile(off[m], 0.99))
    out["hole max"] = float(10 * off[m].max())
    return out


if __name__ == "__main__":
    rows = {n: rows_of(grey(str(p))) for n, (p, _) in PICTURES.items() if n != "kawai"}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        rows[n] = rows_of(grey(path))
    names = list(next(iter(rows.values())))
    print(f"{'':14s}" + "".join(f"{n[:9]:>10s}" for n in rows) + "     real mean   ours")
    for name in names:
        v = np.array([rows[n][name] for n in rows])
        print(f"{name:14s}" + "".join(f"{x:10.2f}" for x in v) + f"   {v[:4].mean():8.2f} {v[4:].mean():8.2f}  {(v[4:].mean() - v[:4].mean()) / max(v[:4].std(ddof=1), 1e-9):+6.1f}")
