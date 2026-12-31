"""ground.py NAME=PATTERN ... : the noise of the dark middle of whole deep pictures (300 x 300 pixels of 10 um), as its grain: inside the outline of the dark middle (shape.py) farther than 150 um from it: mean grey, spread, black share, upper greys, all over the mean; the likeness of a pixel and the one 1 to 4 pixels on, along the rows (x),
along the columns (y) and across (after a mean over 80 um is taken off); what is left of it at 6 to 15 pixels (streaks); and the mean grey by the way in from the outline (over that of the innermost). The first family gives the middle and the robust spread; of the others: the middle, and in brackets how many spreads it lies off, and their own spread over that of the first."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
UP = shape.UP; UM = shape.UM; AGAIN = ("good062", "good074", "good077", "good053", "good068")


def one(f):
    b = np.asarray(Image.open(f).convert("L"), float); a = nd.zoom(b, UP, order=3, mode="nearest"); k, t = shape.ridges(nd.gaussian_filter(a, 0.6)); dark = shape.middle_of(k); inn = (nd.distance_transform_edt(dark) * UM)[::UP, ::UP]; z = inn > 150; r = {}
    if z.sum() < 400: return None
    m = b[z].mean(); r["mean"] = m; r["sd / mean"] = b[z].std() / m; r["black"] = (b[z] <= 2).mean(); q = np.percentile(b[z], [10, 50, 90, 99, 99.9]); r.update({f"q{n} / mean": v / m for n, v in zip((10, 50, 90, 99, 99.9), q)})
    w = z.astype(float); s = 80 / 10 / 1.0; local = nd.gaussian_filter(b * w, s) / np.maximum(nd.gaussian_filter(w, s), 1e-6); d = np.where(z, b - local, 0.0); v = (d[z] ** 2).mean(); r["sd left / mean"] = np.sqrt(v) / m

    def like(dx, dy):
        A, B = d[max(0, -dy):d.shape[0] - max(0, dy), max(0, -dx):d.shape[1] - max(0, dx)], d[max(0, dy):d.shape[0] + min(0, dy), max(0, dx):d.shape[1] + min(0, dx)]; za, zb = (q[max(0, -dy):d.shape[0] - max(0, dy), max(0, -dx):d.shape[1] - max(0, dx)] for q in (z,)), (q[max(0, dy):d.shape[0] + min(0, dy), max(0, dx):d.shape[1] + min(0, dx)] for q in (z,)); both = next(za) & next(zb); return (A[both] * B[both]).mean() / v
    for n in (1, 2, 3, 4): r[f"x {n}"], r[f"y {n}"] = like(n, 0), like(0, n)
    r["xy 1 1"] = (like(1, 1) + like(1, -1)) / 2; r["x 6-15"] = np.mean([like(n, 0) for n in range(6, 16)]); r["y 6-15"] = np.mean([like(0, n) for n in range(6, 16)])
    core = b[inn > min(300, .8 * inn.max())].mean()
    for lo, hi in ((0, 30), (30, 60), (60, 100), (100, 150), (150, 220), (220, 300)): g = (inn > lo) & (inn <= hi); r[f"in {lo}-{hi}"] = b[g].mean() / core
    for lo, hi in ((0, 60), (60, 150)): g = (inn > lo) & (inn <= hi); r[f"black in {lo}-{hi}"] = (b[g] <= 2).mean()
    return r


if __name__ == "__main__":
    got = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fs = [f for f in sorted(glob.glob(p)) if not any(k in f for k in AGAIN)]; got[n] = [r for r in pool.map(one, fs, chunksize=4) if r]
    names = list(got); keys = list(got[names[0]][0]); print("".ljust(16) + "".join(f"{n} {len(got[n])}".rjust(22) for n in names))
    for k in keys:
        base = np.array([r[k] for r in got[names[0]]]); m = np.median(base); s = 1.4826 * np.median(abs(base - m)) + 1e-9; line = k.ljust(16) + f"{m:.3f} ({s:.3f})".rjust(22)
        for n in names[1:]: v = np.array([r[k] for r in got[n]]); line += f"{np.median(v):.3f} ({(np.median(v) - m) / s:+.1f}, {1.4826 * np.median(abs(v - np.median(v))) / s:.1f})".rjust(22)
        print(line)
