"""rims.py NAME=PATTERN_OF_SUPERFICIAL:PATTERN_OF_DEEP ... (* = the key): the dark middle of the two pictures of a scan: area of each (shape.middle_of), how far the outline of the superficial one lies inside that of the deep one (um, the mean and the spread along it), and the mean grey of BOTH pictures by the way in from the outline of the deep one, over that of the outer field (0.95 to 1.4 mm). Median (robust spread); of the others also how many spreads off."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
AGAIN = ("good062", "good074", "good077", "good053", "good068"); y, x = np.mgrid[:300, :300]; R = np.hypot(x - 149.5, y - 149.5) * .01; FAR = (R > .95) & (R < 1.4)


def dark(b): k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(b, shape.UP, order=3, mode="nearest"), 0.6)); return shape.middle_of(k)


def one(job):
    fs, fd = job; s, d = (np.asarray(Image.open(f).convert("L"), float) for f in (fs, fd)); ms, md = dark(s), dark(d)
    if ms.sum() < 1000 or md.sum() < 1000: return None
    um = shape.UM; r = {"area superficial": ms.sum() * um**2 / 1e6, "area deep": md.sum() * um**2 / 1e6}; din = nd.distance_transform_edt(md) * um; dout = nd.distance_transform_edt(~md) * um; signed = np.where(md, din, -dout); rim = ms & ~nd.binary_erosion(ms); v = signed[rim]
    r["superficial rim inside the deep one, um"] = v.mean(); r["its spread along the rim"] = v.std(); r["share of it outside"] = (v < 0).mean(); q = signed[::shape.UP, ::shape.UP]
    for name, a in (("sup", s), ("deep", d)):
        far = a[FAR].mean()
        for lo, hi in ((-150, -100), (-100, -60), (-60, -30), (-30, 0), (0, 30), (30, 60), (60, 100), (100, 150), (150, 220), (220, 300), (300, 900)):
            g = (q > lo) & (q <= hi); r[f"{name} at {lo} to {hi}"] = a[g].mean() / far if g.sum() > 30 else np.nan
    return r


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]:
            n, p = a.split("=", 1); ps, pd_ = p.split(":"); keys = [f[len(ps.split("*")[0]):len(f) - len(ps.split("*")[1])] for f in sorted(glob.glob(ps))]; jobs = [(ps.replace("*", k), pd_.replace("*", k)) for k in keys if not any(g in ps.replace("*", k) for g in AGAIN) and os.path.exists(pd_.replace("*", k)) and not k.endswith("_deep")]; fam[n] = [r for r in pool.map(one, jobs, chunksize=2) if r]
    names = list(fam); print("".ljust(42) + "".join(f"{n} {len(fam[n])}".rjust(20) for n in names))
    for k in fam[names[0]][0]:
        base = np.array([r[k] for r in fam[names[0]]]); m = np.nanmedian(base); sd = 1.4826 * np.nanmedian(abs(base - m)) + 1e-9; print(k.ljust(42) + f"{m:.3f} ({sd:.3f})".rjust(20) + "".join(f"{np.nanmedian([r[k] for r in fam[n]]):.3f} ({(np.nanmedian([r[k] for r in fam[n]]) - m) / sd:+.1f})".rjust(20) for n in names[1:]))
