"""edge_profile.py NAME=PATTERN ... : the dark middle of deep pictures and what changes across its border. The middle is where the fine contrast (root of the mean square of the band 0.7 to 2.8 px under 6 px) is below half of its median outside 1 mm;
the piece that holds the centre, holes filled. Rows: its area, and by the distance from its border (um; negative = within) the mean grey, the fine contrast (both over the picture's value outside 1 mm), the share of black pixels, and the sd of the
grey between eight sectors (how ragged)."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
y, x = np.mgrid[:300, :300]; R = np.hypot(x - 149.5, y - 149.5) * .01; TH = ((np.arctan2(y - 149.5, x - 149.5) + np.pi) / (2 * np.pi) * 8).astype(int) % 8
CUTS = [-400, -300, -200, -150, -100, -50, 0, 50, 100, 150, 200, 300, 400, 600]
def one(p):
    a = np.asarray(Image.open(p).convert("L"), float); f = (nd.gaussian_filter(a, .7) - nd.gaussian_filter(a, 2.8)) ** 2; c = np.sqrt(nd.gaussian_filter(f, 6)); far = (R > 1.0) & (R < 1.45); m = c < .5 * np.median(c[far]); lab, n = nd.label(m)
    l = lab[140:160, 140:160]; l = l[l > 0]
    if not len(l): return None
    m = nd.binary_fill_holes(lab == np.bincount(l).argmax()); d = np.where(m, -nd.distance_transform_edt(m), nd.distance_transform_edt(~m)) * 10.0; g0, c0 = a[far].mean(), np.sqrt(f[far].mean()); out = [m.sum() * 1e-4]
    for lo, hi in zip(CUTS[:-1], CUTS[1:]):
        z = (d >= lo) & (d < hi)
        if z.sum() < 60: out += [np.nan] * 4; continue
        s = [a[z & (TH == k)].mean() for k in range(8) if (z & (TH == k)).sum() > 25]; out += [a[z].mean() / g0, np.sqrt(f[z].mean()) / c0, (a[z] < 3).mean(), np.std(s) / g0 if len(s) > 4 else np.nan]
    return out
names = ["area, mm2"] + [f"{lo} to {hi}, {w}" for lo, hi in zip(CUTS[:-1], CUTS[1:]) for w in ("grey", "contrast", "black", "ragged")]; fam = {}
for a in sys.argv[1:]: n, _, p = a.partition("="); v = [one(f) for f in sorted(glob.glob(p))]; fam[n] = np.array([q for q in v if q]); print(n, len(fam[n]), "of", len(v))
F = next(iter(fam)); sd = np.nanstd(fam[F], 0, ddof=1); m = {n: np.nanmean(v, 0) for n, v in fam.items()}
for w in ("area", "grey", "contrast", "black", "ragged"):
    print(w)
    for k, n in enumerate(names):
        if w in n: print(f"   {n:26s}" + "  ".join(f"{m[q][k]:7.3f}" + ("" if q == F else f" ({(m[q][k] - m[F][k]) / sd[k]:+5.1f})") for q in fam) + f"   sd {sd[k]:.3f}")
