"""Facts about the ROSE-1 files that the loaders depend on. Run with python -I.

- where the slab icon of the instrument sits (pixels with the same value in every image);
- whether gt is the union of thick_gt and thin_gt;
- how wide the centre-line labels are and where the DVC labels lie;
- whether file numbers mean the same subject in the three slabs.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

R = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
    "/restricted/rose/unpacked/ROSE/ROSE-1"
)


def grey(p: Path) -> np.ndarray:
    im = Image.open(p)
    if im.mode != "L" and im.mode != "1":
        im = im.convert("L")
    a = np.asarray(im)
    return a.astype(np.uint8) * 255 if a.dtype == bool else a


def stack(slab: str, part: str, kind: str, ext: str) -> np.ndarray:
    n = 30 if part == "train" else 9
    return np.stack([grey(R / slab / part / kind / f"{i:02d}.{ext}") for i in range(1, n + 1)])


for slab, ext in (("SVC", "tif"), ("DVC", "tif"), ("SVC_DVC", "png")):
    x = np.concatenate([stack(slab, "train", "img", ext), stack(slab, "test", "img", ext)]).astype(float)
    sd = x.std(axis=0)
    const = sd < 1.0
    ys, xs = np.nonzero(const)
    print(f"{slab}: pixels with the same value in all 39 images: {const.sum()}", end="")
    if const.sum():
        print(f"  rows {ys.min()}-{ys.max()} cols {xs.min()}-{xs.max()}")
    else:
        print()
    low = sd < 12
    ys, xs = np.nonzero(low)
    lab_, n = ndi.label(low)
    if n:
        sizes = ndi.sum(low, lab_, range(1, n + 1))
        j = int(np.argmax(sizes)) + 1
        ys, xs = np.nonzero(lab_ == j)
        print(f"   largest region with sd<12 over images: {int(sizes.max())} px, rows {ys.min()}-{ys.max()} cols {xs.min()}-{xs.max()}")
    corner = x[:, 262:304, 0:40]
    print("   mean image in rows 262-303, cols 0-39 (sd over images, rounded):")
    with np.printoptions(linewidth=250):
        print((sd[262:304, 0:40]).round(0).astype(int)[::2, ::2])

svc_gt = np.concatenate([stack("SVC", "train", "gt", "tif"), stack("SVC", "test", "gt", "tif")]) > 0
svc_thick = np.concatenate([stack("SVC", "train", "thick_gt", "tif"), stack("SVC", "test", "thick_gt", "tif")]) > 0
svc_thin = np.concatenate([stack("SVC", "train", "thin_gt", "tif"), stack("SVC", "test", "thin_gt", "tif")]) > 0
dvc_gt = np.concatenate([stack("DVC", "train", "gt", "tif"), stack("DVC", "test", "gt", "tif")]) > 0
both_gt = np.concatenate([stack("SVC_DVC", "train", "gt", "tif"), stack("SVC_DVC", "test", "gt", "tif")]) > 0
print("SVC gt == thick | thin in", int(sum(np.array_equal(g, a | b) for g, a, b in zip(svc_gt, svc_thick, svc_thin))), "of 39;",
      "pixels differing:", int((svc_gt != (svc_thick | svc_thin)).sum()))
print("label fraction: gt %.4f thick %.4f thin %.4f thick&thin %.4f; DVC gt %.4f; SVC_DVC gt %.4f" % (
    svc_gt.mean(), svc_thick.mean(), svc_thin.mean(), (svc_thick & svc_thin).mean(), dvc_gt.mean(), both_gt.mean()))
print("label inside rows 262-303, cols 0-39: SVC gt %.4f, DVC gt %.5f, SVC_DVC %.4f" % (
    svc_gt[:, 262:304, 0:40].mean(), dvc_gt[:, 262:304, 0:40].mean(), both_gt[:, 262:304, 0:40].mean()))


def thinness(m: np.ndarray) -> float:
    return float(np.mean([skeletonize(a).sum() / max(a.sum(), 1) for a in m]))


print("skeleton pixels / label pixels: SVC thin %.3f, DVC gt %.3f, SVC thick %.3f" % (
    thinness(svc_thin), thinness(dvc_gt), thinness(svc_thick)))
# where the DVC labels lie: distance of labelled pixels from the image centre, and bounding boxes
yy, xx = np.mgrid[0:304, 0:304]
for name, m in (("DVC gt", dvc_gt), ("SVC thin", svc_thin)):
    r = [np.hypot(yy[a] - 151.5, xx[a] - 151.5) for a in m]
    q = np.array([np.quantile(v, [0.05, 0.5, 0.95, 1.0]) for v in r])
    print(f"{name}: distance of labelled px from image centre, mean over images of quantiles 5/50/95/100%:", q.mean(axis=0).round(1),
          "; labelled px per image mean %.0f min %d max %d" % (m.sum(axis=(1, 2)).mean(), m.sum(axis=(1, 2)).min(), m.sum(axis=(1, 2)).max()))
# same subject across slabs? correlate the SVC image with the SVC_DVC image of the same and of other numbers
a = np.concatenate([stack("SVC", "train", "img", "tif")]).astype(float)
b = np.concatenate([stack("SVC_DVC", "train", "img", "png")]).astype(float)
c = np.concatenate([stack("DVC", "train", "img", "tif")]).astype(float)


def cm(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    u = (u - u.mean(axis=(1, 2), keepdims=True)) / u.std(axis=(1, 2), keepdims=True)
    v = (v - v.mean(axis=(1, 2), keepdims=True)) / v.std(axis=(1, 2), keepdims=True)
    return np.einsum("iyx,jyx->ij", u, v) / (304 * 304)


for name, m in (("SVC vs SVC_DVC", cm(a, b)), ("DVC vs SVC_DVC", cm(c, b)), ("SVC vs DVC", cm(a, c))):
    off = m[~np.eye(30, dtype=bool)]
    print(f"{name}: correlation same number min {np.diag(m).min():.3f} mean {np.diag(m).mean():.3f}; other numbers max {off.max():.3f};"
          f" best match is the same number in {int((m.argmax(axis=1) == np.arange(30)).sum())} of 30")
# train/test overlap: any test image equal or highly correlated with a train image?
t = stack("SVC", "test", "img", "tif").astype(float)
m = cm(t, a)
print("SVC test vs train: max correlation", m.max().round(3))
