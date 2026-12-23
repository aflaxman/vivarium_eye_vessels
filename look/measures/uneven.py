"""How uneven the fine lines of a picture are, and how the grain of its dark centre looks.

    python uneven.py NAME=PICTURE ...

Greys matched on the tissue (at_the_tissue). Fine lines: crests of octa_continuity outside 40 um
of the wide vessels and 0.25 mm of the dark centre. For them: the brightness of crest pixels at
five quantiles; of strands (100 um and more) the spread of their mean brightness between strands
and the spread along a strand; the distance to the next line across. The centre: mean, spread and
correlation at 1, 2, 3 px of its raw greys, along rows and along columns, against the grey of the
gaps of the tissue.
"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path.insert(0, str(T)); sys.path.insert(0, str(HERE)); sys.path.insert(0, str(T / "probe"))
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/port/src")
from greys2 import at_the_tissue  # noqa: E402
from make_tiles import grey  # noqa: E402
from texture import PICTURES  # noqa: E402
import belt  # noqa: E402
from vivarium_eye_vessels.vnv import octa_continuity as oc  # noqa: E402
reference = grey(str(T.parent / "controls_19" / "terheyden.png"))
UM = 10.0


def measures(raw, barred=None):
    p = at_the_tissue(raw, reference).astype(float)
    zone = belt.zone_of(raw)
    d = ndimage.distance_transform_edt(~zone)
    look = d > 25
    look[:5] = look[-5:] = False; look[:, :5] = look[:, -5:] = False
    if barred is not None:
        x0, y0, x1, y1 = barred
        look[y0:y1, x0:x1] = False
    img = p
    w = oc.white(img)
    wide = ndimage.gaussian_filter(p / 255.0, 2.0) > 0.52
    wide = ndimage.binary_dilation(ndimage.binary_opening(wide, iterations=1), iterations=4)
    fine = look & ~wide
    crest = oc.crests(img, UM, fine, w)
    c, b = crest["crest"], crest["brightness"]
    v = b[c & fine] / w
    out = {f"crest q{int(q*100)}": float(np.quantile(v, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)}
    out["crest cv"] = float(v.std() / v.mean())
    strands = oc.strands(c, b)
    means, along, lengths = [], [], []
    for s in strands:
        rc = s if isinstance(s, np.ndarray) else np.asarray(s["pixels"] if isinstance(s, dict) else s.pixels)
        rc = np.asarray(rc)
        if rc.ndim != 2 or len(rc) < 6:
            continue
        g = b[rc[:, 0], rc[:, 1]] / w
        if not fine[rc[:, 0], rc[:, 1]].all():
            continue
        means.append(g.mean()); along.append(g.std() / g.mean()); lengths.append(len(rc))
    means = np.array(means)
    out["strands"] = len(means)
    out["between"] = float(np.average(np.abs(means - np.average(means, weights=lengths)), weights=lengths) / np.average(means, weights=lengths))
    out["within"] = float(np.average(along, weights=lengths))
    out["length px"] = float(np.average(lengths, weights=lengths))
    # the distance to the next line: of every ground pixel the distance to the nearest crest, at its quantiles
    e = ndimage.distance_transform_edt(~c)[fine]
    out["gap q75"], out["gap q95"], out["gap q99"] = (float(np.quantile(e, q)) for q in (0.75, 0.95, 0.99))
    # brighter lines alone
    strong = c & (b / w > 0.42)
    e = ndimage.distance_transform_edt(~strong)[fine]
    out["strong mm/mm2"] = float((strong & fine).sum() / fine.sum() * 100.0)
    out["strong gap q95"] = float(np.quantile(e, 0.95))
    # the centre
    inner = ndimage.binary_erosion(zone, iterations=5)
    r = raw.astype(float)
    z = r[inner]
    out["zone mean"], out["zone sd"], out["zone q95"] = float(z.mean()), float(z.std()), float(np.quantile(z, 0.95))
    m = r - z.mean()
    for name, ax in (("row", 1), ("col", 0)):
        for k in (1, 2, 3):
            a = np.roll(m, -k, axis=ax); both = inner & np.roll(inner, -k, axis=ax)
            out[f"zone {name}{k}"] = float((m[both] * a[both]).mean() / z.var())
    gap = fine & (ndimage.distance_transform_edt(~c) > 1.6)
    out["gap grey"] = float(np.median(r[gap]))
    return out


if __name__ == "__main__":
    rows = {}
    for n, (path, barred) in PICTURES.items():
        rows[n] = measures(grey(str(path)), barred)
    for g in sys.argv[1:]:
        n, path = g.split("=", 1)
        rows[n] = measures(grey(path))
    names = list(rows)
    print(f"{'':16s}" + "".join(f"{n[:9]:>10s}" for n in names))
    for k in rows[names[0]]:
        print(f"{k:16s}" + "".join(f"{rows[n][k]:10.3f}" for n in names))
