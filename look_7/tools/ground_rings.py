"""ground_rings.py NAME=PATTERN ... : the ground of the dark middle of deep pictures by the way in from its outline (shape.middle_of) and outwards of it: black share (grey <= 2), the greys that 25, 50, 75 and 90 % lie under, and the mean, in rings; the likeness of neighbours in the middle scan by scan (own spread), and how much of the scans has a "dark ring" (black share at 0 to 60 um over that at 150 to 300 um). Median (robust spread); of the others also spreads off and own spread."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
AGAIN = ("good062", "good074", "good077", "good053", "good068"); B = ((-60, -30), (-30, 0), (0, 30), (30, 60), (60, 100), (100, 150), (150, 220), (220, 300), (300, 900))
def one(f):
    d = np.asarray(Image.open(f).convert("L"), float); k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(d, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k)
    if m.sum() < 4000: return None
    q = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM; r = {}
    for what, fn in (("black", lambda v: (v <= 2).mean()), ("q25", lambda v: np.percentile(v, 25)), ("q50", np.median), ("q75", lambda v: np.percentile(v, 75)), ("q90", lambda v: np.percentile(v, 90))):
        for lo, hi in B: g = (q > lo) & (q <= hi); r[f"{what} at {lo} to {hi}"] = fn(d[g]) if g.sum() > 60 else np.nan
    a, b = (d[(q > lo) & (q <= hi)] for lo, hi in ((0, 60), (150, 300))); r["black 0-60 less black 150-300"] = (a <= 2).mean() - (b <= 2).mean(); r["mean 0-60 over mean 150-300"] = a.mean() / b.mean(); return r
if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fam[n] = [r for r in pool.map(one, [f for f in sorted(glob.glob(p)) if not any(g in f for g in AGAIN)], chunksize=2) if r]
    names = list(fam); print("".ljust(34) + "".join(f"{n} {len(fam[n])}".rjust(22) for n in names))
    for k in fam[names[0]][0]:
        base = np.array([r[k] for r in fam[names[0]]]); m = np.nanmedian(base); sd = 1.4826 * np.nanmedian(abs(base - m)) + 1e-9; line = k.ljust(34) + f"{m:.3f} ({sd:.3f})".rjust(22)
        for n in names[1:]: v = np.array([r[k] for r in fam[n]]); c = np.nanmedian(v); line += f"{c:.3f} ({(c - m) / sd:+.1f}, {1.4826 * np.nanmedian(abs(v - c)) / sd:.1f})".rjust(22)
        print(line)
    print("off in all (root mean square of the distances in spreads, q25 left out)".ljust(34)); keys = [k for k in fam[names[0]][0] if not k.startswith("q25")]
    for n in names[1:]:
        z = []
        for k in keys: b = np.array([r[k] for r in fam[names[0]]]); c = np.nanmedian(b); sd = max(1.4826 * np.nanmedian(abs(b - c)), 1.5 if k.startswith("q") else 0.02); z.append((np.nanmedian([r[k] for r in fam[n]]) - c) / sd)
        z = np.array(z); print("  ", n.ljust(12), f"all {np.sqrt((z**2).mean()):.2f}", " ".join(f"{w} {np.sqrt((z[[k.startswith(w) for k in keys]]**2).mean()):.2f}" for w in ("black", "q50", "q75", "q90", "mean")))
