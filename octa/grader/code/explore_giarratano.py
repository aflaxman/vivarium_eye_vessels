"""Exploration on the 21 training regions of Giarratano: which simple reading of the picture says "in the label" best, pixel by pixel,
and how much of the label the ridges of a picture reach. Numbers only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
import grader as gr
import gpaths as g

ds = g.harness_datasets()
samples = ds.load("giarratano", "train")
assert [s.sid for s in samples] == [str(i) for i in range(1, 22)]

def auc(score, y):
    order = np.argsort(score, kind="stable")
    y = y[order]
    below = np.cumsum(~y)
    return float((y * below).sum() / (below[-1] * y.sum()))

def best_dice(score, y):
    order = np.argsort(-score, kind="stable")
    tp = np.cumsum(y[order]); n = np.arange(1, len(y) + 1)
    d = 2 * tp / (n + y.sum())
    i = int(np.argmax(d))
    return float(d[i]), float(score[order][i]), float(n[i] / len(y))

scores = {}
ys = []
per = []
for s in samples:
    img = 255.0 * s.image.astype(float)
    y = s.target
    ys.append(y.ravel())
    m91, s91 = gr._local_stats(img)
    for sig in (0.0, 0.5, 0.7, 1.0):
        a = ndi.gaussian_filter(img, sig) if sig > 0 else img
        scores.setdefault(f"grey sigma {sig}", []).append(a.ravel())
        scores.setdefault(f"z of the region, sigma {sig}", []).append(((a - img.mean()) / img.std()).ravel())
        for r in (2.0, 3.0, 5.0):
            b = ndi.gaussian_filter(img, r)
            scores.setdefault(f"sigma {sig} minus surroundings (Gaussian {r}) / SD", []).append(((a - b) / img.std()).ravel())
            scores.setdefault(f"sigma {sig} over surroundings (Gaussian {r})", []).append((a / np.maximum(b, 1.0)).ravel())
    for sig in (0.7, 1.0):
        h = gr.ms.hessian(img, sig)
        scores.setdefault(f"-low eigenvalue of the Hessian, sigma {sig}, / SD", []).append((-h["low"] / img.std()).ravel())
y = np.concatenate(ys)
print(f"pixels {len(y)}, label fraction {y.mean():.4f}")
rows = []
for name, parts in scores.items():
    x = np.concatenate(parts)
    d, cut, frac = best_dice(x, y)
    rows.append((auc(x, y), d, cut, frac, name))
for a, d, cut, frac, name in sorted(rows, reverse=True):
    print(f"AUC {a:.4f}  best Dice (one cut over all pixels) {d:.4f} at {cut:8.3f} marking {frac:.3f}   {name}")
