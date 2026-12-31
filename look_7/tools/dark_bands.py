"""dark_bands.py OUT.npz [NAME=@FOLDER ...] : what the joint fit of the camera did not see: the ground of the dark middle and the dark ring about it (ground_rings.py, ground.py), in both layers by the outline of each, and the deep picture under large superficial vessels (bands.py). One row a version (mean over its pictures). Without versions: the saved scans, mean and spread -> OUT. /opt/vml."""
import glob, os, sys, warnings
warnings.filterwarnings("ignore"); S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
LEAVE = ("good062", "good074", "good077", "good053", "good068"); B = ((-60, -30), (-30, 0), (0, 30), (30, 60), (60, 100), (100, 150), (150, 220), (220, 300), (300, 900)); COLS = ("grey", "fine", "middle", "black", "p90", "p25", "sd")


def one(f):
    import bands
    r = {}; slab = "de" if f.endswith("_deep.png") else "su"; b = np.asarray(Image.open(f).convert("L"), float); k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(b, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k)
    if slab == "de":
        try:
            for i, row in enumerate(bands.one(f)[0][:3]):
                for c, v in zip(COLS, row): r[f"de bands {c} {i}"] = v
        except Exception: pass
    if m.sum() < 4000: return r
    q = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM
    for lo, hi in B:
        v = b[(q > lo) & (q <= hi)]
        if len(v) > 60: r[f"{slab} ring black {lo}"] = (v <= 2).mean(); r.update({f"{slab} ring q{p} {lo}": np.percentile(v, p) for p in (50, 75, 90)})
    a, c = (b[(q > lo) & (q <= hi)] for lo, hi in ((0, 60), (150, 300)))
    if len(a) > 60 and len(c) > 60: r[f"{slab} ring less"] = (a <= 2).mean() - (c <= 2).mean(); r[f"{slab} ring over"] = a.mean() / c.mean()
    z = q > 150
    if z.sum() < 400: return r
    mean = b[z].mean(); w = z.astype(float); local = nd.gaussian_filter(b * w, 8.0) / np.maximum(nd.gaussian_filter(w, 8.0), 1e-6); d = np.where(z, b - local, 0.0); v = (d[z] ** 2).mean(); r[f"{slab} ground mean"] = mean; r[f"{slab} ground left"] = np.sqrt(v) / mean; r[f"{slab} ground q99"] = np.percentile(b[z], 99) / mean
    def like(dx, dy): o = z & np.roll(z, (-dy, -dx), (0, 1)); return (d[o] * np.roll(d, (-dy, -dx), (0, 1))[o]).mean() / v
    r.update({f"{slab} ground x1": like(1, 0), f"{slab} ground x2": like(2, 0), f"{slab} ground y1": like(0, 1), f"{slab} ground y2": like(0, 2), f"{slab} ground xy": (like(1, 1) + like(1, -1)) / 2}); return r


def table(rs): names = list(dict.fromkeys(k for r in rs for k in r)); return names, np.array([[r.get(k, np.nan) for k in names] for r in rs], float)


if __name__ == "__main__":
    out = sys.argv[1]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        if len(sys.argv) == 2:
            R = S + "/real/aroma_open/"; fs = [f for f in sorted(glob.glob(R + "good*_deep.png") + glob.glob(R + "good*_superficial.png")) if not any(k in f for k in LEAVE)]; names, V = table(pool.map(one, fs, chunksize=2)); np.savez(out, names=np.array(names), mean=np.nanmean(V, 0), spread=np.nanstd(V, 0, ddof=1), count=np.isfinite(V).sum(0))
        else:
            vs = [a.split("=@") for a in sys.argv[1 + 1:]]; fs = [(n, f) for n, p in vs for f in sorted(glob.glob(p + "/pk_*.png"))]; got = pool.map(one, [f for _, f in fs], chunksize=4); names, V = table(got); names0 = np.array([n for n, _ in fs]); np.savez(out, versions=np.array([n for n, _ in vs]), names=np.array(names), v=np.array([np.nanmean(V[names0 == n], 0) for n, _ in vs]))
