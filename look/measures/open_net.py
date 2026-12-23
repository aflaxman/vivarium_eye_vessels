"""How open and broken the net is (vnv/octa_continuity on greys matched on the tissue), 0.25 mm and
more from the dark centre; dark holes: the share of the tissue farther than 3, 4, 5 px from any grey
above 70 of the softened picture; and thin lines that stand out: the length of crest in lines of
0.15 mm and more whose every pixel is brighter than the 0.80 quantile of the crests, away from wide vessels.

    python open_net.py NAME=PICTURE ...
"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
from scipy import ndimage
from uneven import at_the_tissue, belt, grey, reference, PICTURES, oc


def of(raw, barred=None):
    p = at_the_tissue(raw, reference)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    look = d > 25
    look[:5] = look[-5:] = False; look[:, :5] = look[:, -5:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred; look[y0:y1, x0:x1] = False
    wide = ndimage.gaussian_filter(p / 255.0, 2.0) > 0.52
    wide = ndimage.binary_dilation(ndimage.binary_opening(wide, iterations=1), iterations=4)
    fine = look & ~wide
    out = {}
    for mm in (15.0, 20.0):
        c = oc.continuity(p, 10.0, valid=fine, line_mm_per_mm2=mm)
        for k in ("closed_share", "ends_per_mm", "run_weighted_um", "gap_depth", "largest_piece_share"):
            out[f"{k[:12]} {mm:.0f}"] = float(c[k])
    soft = ndimage.gaussian_filter(p.astype(float), 0.8)
    for level in (45, 60):
        e = ndimage.distance_transform_edt(soft < level)
        for r in (2.5, 3.5, 4.5):
            out[f"hole {level} r{r}"] = float((e[fine] > r).mean()) * 100
    w = oc.white(p.astype(float))
    crest = oc.crests(p.astype(float), 10.0, fine, w)
    c, b = crest["crest"], crest["brightness"]
    level = np.quantile(b[c & fine], 0.70)
    strong = c & fine & (b > level)
    lab, n = ndimage.label(strong, np.ones((3, 3)))
    size = np.bincount(lab.ravel())[1:]
    for k in (8, 14, 22):
        out[f"bright runs>{k}"] = float(size[size >= k].sum() / max(strong.sum(), 1))
    return out


if __name__ == "__main__":
    rows = {n: of(grey(str(p)), b) for n, (p, b) in PICTURES.items()}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); rows[n] = of(grey(path))
    names = list(rows)
    print(f"{'':18s}" + "".join(f"{n[:9]:>10s}" for n in names))
    for k in rows[names[0]]:
        print(f"{k:18s}" + "".join(f"{rows[n][k]:10.3f}" for n in names))
