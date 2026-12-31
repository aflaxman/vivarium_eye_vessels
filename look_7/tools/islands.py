"""islands.py NAME=PATTERN ... : the picture cut at levels of its own local mean (bell of 200 um): how many islands lie above a cut a mm2, by size (dots of 1 to 3 pixels, crumbs of 4 to 9, pieces of 10 to 30, larger), the share of the area above that lies in the largest sizes, and the same for the holes below; and what lies beside clear lines: share of black, and the greys over the local mean at 2, 3, 4 pixels from the crest. Outside .75 mm."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
LEAVE = ("good062", "good074", "good077", "good053", "good068"); CUTS = (.5, 1.0, 1.6, 2.3)


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); n = a.shape[0]; yy, xx = np.mgrid[:n, :n]; far = np.hypot(yy - n / 2, xx - n / 2) > 75; m = nd.gaussian_filter(a, 20); p = a / np.maximum(m, 1); r = {}; mm2 = far.sum() * 1e-4
    for c in CUTS:
        for what, z in (("above", p > c), ("below", p <= c)):
            if what == "below" and c > 1.0: continue
            lab, k = nd.label(z, np.ones((3, 3)) if what == "above" else None); size = np.bincount(lab.ravel(), weights=far.ravel().astype(float))[1:]; full = np.bincount(lab.ravel())[1:]; s = full[size > .5 * full]; area = s.sum()
            r[f"{what} {c}: share"] = z[far].mean()
            for lo, hi in ((1, 3), (4, 9), (10, 30), (31, 100), (101, 9e9)): r[f"{what} {c}: {lo}-{hi if hi < 1e9 else ''} px a mm2"] = ((s >= lo) & (s <= hi)).sum() / mm2
            r[f"{what} {c}: median by area"] = np.sort(s)[np.searchsorted(np.cumsum(np.sort(s)), area / 2)]
    s_ = 1.0; q = nd.gaussian_filter(p, s_); hxx, hyy, hxy = (nd.gaussian_filter(p, 1.4, order=o) for o in ((0, 2), (2, 0), (1, 1))); root = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); w = root - (hxx + hyy) / 2; along = .5 * np.arctan2(2 * hxy, hxx - hyy); ac = along + np.pi / 2; at = lambda z, l: nd.map_coordinates(z, [yy + l * np.sin(ac), xx + l * np.cos(ac)], order=1, mode="nearest"); crest = (q >= at(q, 1)) & (q >= at(q, -1)) & far & (root / np.maximum(w, 1e-9) > .4); lo, hi = np.percentile(w[crest], (55, 85)) if crest.any() else (0, 0)
    for name, sel in (("mid lines", crest & (w > lo) & (w <= hi)), ("strong lines", crest & (w > hi))):
        r[f"{name}: crest"] = p[sel].mean()
        for l in (1, 2, 3, 4, 6):
            v = np.concatenate([nd.map_coordinates(p, [yy[sel] + s * l * np.sin(ac[sel]), xx[sel] + s * l * np.cos(ac[sel])], order=0, mode="nearest") for s in (1, -1)]); r[f"{name}: at {l} px black"] = (v < .08).mean(); r[f"{name}: at {l} px mean"] = v.mean()
            if l in (2, 3): r[f"{name}: at {l} px over 1"] = (v > 1).mean()
    # dots: maxima that are round and stand alone
    mx = (a == nd.maximum_filter(a, 3)) & far & (p > 1.0); rnd = root / np.maximum(w, 1e-9) < .25; ring = (nd.convolve(p, np.ones((5, 5))) - nd.convolve(p, np.ones((3, 3)))) / 16
    r["round dots a mm2"] = (mx & rnd & (ring < .45)).sum() / mm2; r["bright round dots a mm2"] = (mx & rnd & (ring < .45) & (p > 1.8)).sum() / mm2; r["maxima a mm2"] = mx.sum() / mm2; return r


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if not any(k in f for k in LEAVE)], chunksize=2)
    names = list(fam); print("".ljust(34) + "".join(f"{n} {len(fam[n])}".rjust(18) for n in names))
    for k in fam[names[0]][0]:
        b = np.array([r[k] for r in fam[names[0]]]); m, s = b.mean(), b.std(ddof=1) + 1e-9; print(k.ljust(34) + f"{m:9.3f} ({s:6.3f})" + "".join(f"{np.mean([r[k] for r in fam[n]]):10.3f} ({(np.mean([r[k] for r in fam[n]]) - m) / s:+.1f})" for n in names[1:]))
