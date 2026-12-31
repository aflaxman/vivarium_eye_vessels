"""ground_step.py NAME=PATTERN ... : is there an EDGE in the ground of the dark middle of deep pictures (a grey plate in a black surround), or does the ground fade? Inside the outline (shape.middle_of), 40 um from it and more: the grey under a Gaussian of 25 um, over the mean grey of the middle; the size of its slope (per 100 um): the 50th, 90th and 98th centile; the slope along the way in; the black share (grey <= 2) of blocks of 70 um: its spread among blocks as far in (rings of 50 um), and the 10th and 90th centile of that. Median (robust spread); of the others also spreads off and own spread."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
AGAIN = ("good062", "good074", "good077", "good053", "good068")
def one(f):
    d = np.asarray(Image.open(f).convert("L"), float); k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(d, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k)
    if m.sum() < 4000: return None
    q = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM; inn = q > 0; w = nd.gaussian_filter(inn.astype(float), 2.5); g = nd.gaussian_filter(np.where(inn, np.minimum(d, 60), 0.0), 2.5) / np.maximum(w, 1e-3); g = g / d[inn].mean(); core = q > 40; gx, gy = np.gradient(g); s = 10 * np.hypot(gx, gy); r = {}
    for c in (50, 90, 98): r[f"slope {c}"] = np.percentile(s[core], c)
    qx, qy = np.gradient(nd.gaussian_filter(q, 3)); n = np.maximum(np.hypot(qx, qy), 1e-6); inw = 10 * (gx * qx + gy * qy) / n; r["slope inwards 98"] = np.percentile(inw[core], 98); r["slope inwards mean, 40 to 200"] = inw[(q > 40) & (q < 200)].mean()
    b = nd.uniform_filter((d <= 2).astype(float), 7); at = np.zeros_like(inn); at[3::7, 3::7] = True; got = {}
    for lo in (40, 90, 140, 190, 240):
        v = b[at & (q > lo) & (q <= lo + 50)]
        if len(v) > 6: r[f"blocks at {lo}: spread"] = v.std(); r[f"blocks at {lo}: 10"] = np.percentile(v, 10); r[f"blocks at {lo}: 90"] = np.percentile(v, 90)
        else: r[f"blocks at {lo}: spread"] = r[f"blocks at {lo}: 10"] = r[f"blocks at {lo}: 90"] = np.nan
    h = b[at & (q > 40) & (q < 250)]; r["blocks 40 to 250: spread"] = h.std(); r["share of blocks over .28"] = (h > .28).mean(); r["share of blocks under .08"] = (h < .08).mean(); return r
if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fam[n] = [r for r in pool.map(one, [f for f in sorted(glob.glob(p)) if not any(g in f for g in AGAIN)], chunksize=2) if r]
    names = list(fam); print("".ljust(34) + "".join(f"{n} {len(fam[n])}".rjust(22) for n in names))
    for k in fam[names[0]][0]:
        base = np.array([r[k] for r in fam[names[0]]]); m = np.nanmedian(base); sd = 1.4826 * np.nanmedian(abs(base - m)) + 1e-9; line = k.ljust(34) + f"{m:.3f} ({sd:.3f})".rjust(22)
        for n in names[1:]: v = np.array([r[k] for r in fam[n]]); c = np.nanmedian(v); line += f"{c:.3f} ({(c - m) / sd:+.1f}, {1.4826 * np.nanmedian(abs(v - c)) / sd:.1f})".rjust(22)
        print(line)
