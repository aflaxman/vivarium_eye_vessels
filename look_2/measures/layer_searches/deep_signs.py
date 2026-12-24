"""What readers name in deep pictures, counted: python deep_signs.py NAME=PICTURE ...
Dark middle (the largest dark place near the centre, closed): grey by the distance inside its edge (0-60, 60-120, 120-200, 200-300, beyond 300 um), quantiles 50 75 90 97 of the grey of its inner part, places above the 85th percentile of it: how many a mm2 and how large (px, mean by size), correlation of neighbouring pixels along and across the rows at 1, 2, 3 px.
Outside: the ground (20th percentile in windows of 90 um): mean, spread over the field in waves over 0.2 mm, over the mean grey; voids (radius 27, 35, 45, 60 um) a mm2; form of the middle: long over short axis, length of the outline over that of its hull."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import find_contours, regionprops
from skimage.morphology import convex_hull_image
G = lambda p: np.asarray(Image.open(p).convert("L")).astype(float); UM = 10.0


def middle(p):
    """The dark middle: where the wide mean lies low, grown back to the first vessels."""
    s = nd.gaussian_filter(p, 5.0); low = s < 0.45 * np.median(s[(np.hypot(*np.indices(p.shape) - 149.5) > 90)]); lab, n = nd.label(low); at = lab[130:170, 130:170]; k = np.bincount(at[at > 0]).argmax() if (at > 0).any() else 0; m = nd.binary_fill_holes(lab == k); return nd.binary_dilation(m, iterations=2)


def signs(p):
    p = p.copy(); m = middle(p); inside = nd.distance_transform_edt(m) * UM; core = inside > 150; out = {}
    out["by depth"] = [float(p[(inside > a) & (inside <= b)].mean()) for a, b in ((0, 60), (60, 120), (120, 200), (200, 300), (300, 1e9))]
    g = p[core]; out["quantiles"] = [float(v) for v in np.percentile(g, (50, 75, 90, 97))]; out["black"] = [float((g < 1.5).mean())]
    t = np.percentile(g, 85); hot = (p > t) & core; lab, n = nd.label(hot, np.ones((3, 3))); size = np.bincount(lab.ravel())[1:]; out["dots"] = [n / (core.sum() * UM**2 / 1e6), float((size**2).sum() / size.sum())]
    q = np.where(core, p - g.mean(), 0.0); c = lambda dy, dx: float((q[: p.shape[0] - dy, : p.shape[1] - dx] * q[dy:, dx:])[core[: p.shape[0] - dy, : p.shape[1] - dx] & core[dy:, dx:]].mean() / g.var()); out["along"] = [c(0, k) for k in (1, 2, 3)]; out["across"] = [c(k, 0) for k in (1, 2, 3)]
    far = nd.distance_transform_edt(~m) * UM > 150; far[:45, :45] = False; ground = nd.percentile_filter(p, 20, size=9); wide = nd.gaussian_filter(np.where(far, ground, 0.0), 10) / np.maximum(nd.gaussian_filter(far.astype(float), 10), 0.05); mean = p[far].mean(); out["ground"] = [float(ground[far].mean()), float(wide[far].std()), float(ground[far].mean() / mean), float(np.percentile(wide[far], 95))]
    s = nd.gaussian_filter(p, 0.6); contrast = np.sqrt(np.maximum(nd.gaussian_filter(s**2, 8) - nd.gaussian_filter(s, 8) ** 2, 0)) / nd.gaussian_filter(s, 8); out["contrast"] = [float(contrast[far].mean()), float(contrast[far].std()), float(np.percentile(contrast[far], 5))]
    big = nd.zoom(s, 3, order=3); dark = big < 0.55 * mean; dark[0] = dark[-1] = dark[:, 0] = dark[:, -1] = True; d = nd.distance_transform_edt(dark) * UM / 3; f3 = nd.zoom(far.astype(float), 3, order=0) > 0.5; h = min(d.shape); d, f3 = d[:h, :h], f3[:h, :h]; yy, xx = np.mgrid[:h, :h]; b = np.minimum(np.minimum(yy, xx), np.minimum(h - 1 - yy, h - 1 - xx)) * UM / 3; area = far.sum() * UM**2 / 1e6; out["voids"] = [nd.label((d >= r) & f3 & (b >= r))[1] / area for r in (20, 27, 35, 45)]
    r = regionprops(m.astype(int))[0]; hull = convex_hull_image(m); way = lambda w: sum(np.hypot(*np.diff(np.column_stack([nd.gaussian_filter1d(c[:, i], 2, mode="wrap") for i in (0, 1)]), axis=0).T).sum() for c in [max(find_contours(w.astype(float), 0.5), key=len)]); out["form"] = [float(r.axis_major_length / r.axis_minor_length), float(way(m) / way(hull)), float(np.sqrt(m.sum() / np.pi) * UM)]
    return out


def as_shown(raw):
    """The picture with the greys that a reader sees (outside the middle those of one print)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tiles")); import greys2
    greys2.AWAY = 75; return greys2.at_the_tissue(raw.astype(np.uint8), np.asarray(Image.open(Path(__file__).resolve().parent.parent / "controls_deep" / "terheyden.png").convert("L"))).astype(float)


if __name__ == "__main__":
    kinds = {}; shown = "shown" in sys.argv; sys.argv = [a for a in sys.argv if a != "shown"]
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); kinds.setdefault(n.split("_")[0], []).append(signs(as_shown(G(path)) if shown else G(path)))
    np.set_printoptions(precision=3, suppress=True, linewidth=200); names = list(kinds)
    for q in kinds[names[0]][0]:
        for k in names:
            v = np.array([s[q] for s in kinds[k]]); print(f"{q:10s} {k:8s} mean {np.array2string(v.mean(0), precision=3)}  sd {np.array2string(v.std(0, ddof=1), precision=3)}")
