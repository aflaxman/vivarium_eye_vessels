"""Pixel by pixel, on training parts only: which reading of the picture says "in the pixel label" best, and in which unit the
graders' cut is steadiest from picture to picture. Numbers only (nothing of a picture is written).

    explore_pixels.py giarratano | rose_thick | octa500
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
import grader as gr
import gpaths as g

ds = g.harness_datasets()
which = sys.argv[1]
if which == "giarratano":
    samples = ds.load("giarratano", "train"); labels = [s.target for s in samples]
elif which == "rose_thick":
    samples = ds.load("rose1_svc", "train")
    folder = ds.paths.ROSE1 / "SVC" / "train"
    labels = [ds._mask(folder / "thick_gt" / f"{s.sid.split('_')[-1]}.tif") for s in samples]
elif which == "octa500":
    samples = ds.load("octa500_3m", "train")[::5]; labels = [s.target for s in samples]
print(which, len(samples), "training pictures")

def auc(score, y):
    order = np.argsort(score, kind="stable"); y = y[order]; below = np.cumsum(~y)
    return float((y * below).sum() / (below[-1] * y.sum()))

def best_dice(score, y):
    order = np.argsort(-score, kind="stable"); tp = np.cumsum(y[order]); n = np.arange(1, len(y) + 1)
    d = 2 * tp / (n + y.sum()); i = int(np.argmax(d))
    return float(d[i]), float(score[order][i])

def equal_fraction_cut(score, y):
    return float(np.sort(score)[::-1][max(int(y.sum()) - 1, 0)])

units = {}
for s, lab in zip(samples, labels):
    img = 255.0 * s.image.astype(float)
    valid = np.ones(img.shape, bool) if s.valid is None else s.valid
    v = img[valid]
    m, sd, med = v.mean(), v.std(), np.median(v)
    p5, p99 = np.percentile(v, 5), np.percentile(v, 99)
    wide = gr.ms.wide_vessels(img, g.UM, valid)
    V = wide["V"] if wide is not None else np.nan
    for sig in (0.0, 0.5, 0.7, 1.0):
        a = (ndi.gaussian_filter(img, sig) if sig > 0 else img)[valid]
        y = lab[valid]
        for name, x in ((f"grey (0-255), sigma {sig}", a), (f"z of the picture, sigma {sig}", (a - m) / sd), (f"grey / median, sigma {sig}", a / med), (f"grey / mean, sigma {sig}", a / m),
                        (f"(grey - p5) / (p99 - p5), sigma {sig}", (a - p5) / (p99 - p5)), (f"grey / V, sigma {sig}", a / V)):
            u = units.setdefault(name, dict(x=[], y=[], cut=[], dice=[]))
            u["x"].append(x); u["y"].append(y); u["cut"].append(equal_fraction_cut(x, y)); u["dice"].append(best_dice(x, y)[0])
rows = []
for name, u in units.items():
    x, y = np.concatenate(u["x"]), np.concatenate(u["y"])
    if not np.isfinite(x).all():
        continue
    d, cut = best_dice(x, y)
    cuts = np.array(u["cut"])
    # the slope of the marked share at the cut: how many units from a quarter to three quarters marked (logistic through the data)
    order = np.argsort(x); xs, ys = x[order], y[order].astype(float)
    k = max(len(xs) // 400, 50)
    centres = xs[: len(xs) // k * k].reshape(-1, k).mean(axis=1); share = ys[: len(xs) // k * k].reshape(-1, k).mean(axis=1)
    q1 = float(np.interp(0.25, np.maximum.accumulate(share), centres)); q3 = float(np.interp(0.75, np.maximum.accumulate(share), centres))
    band = q3 - q1
    rows.append((d, auc(x, y), cut, float(np.mean(u["dice"])), float(np.median(cuts)), float(cuts.std()), band, name))
print("one cut for all pictures: Dice | AUC | cut || a cut of its own per picture: mean Dice | median cut | SD of the cut between pictures | band (quarter to three quarters marked) | SD in bands")
for d, a, cut, dper, cmed, csd, band, name in sorted(rows, reverse=True):
    print(f"Dice {d:.4f}  AUC {a:.4f}  cut {cut:8.3f} || {dper:.4f}  {cmed:8.3f}  sd {csd:7.3f}  band {band:7.3f}  {csd / band if band > 0 else float('nan'):5.2f}   {name}")
