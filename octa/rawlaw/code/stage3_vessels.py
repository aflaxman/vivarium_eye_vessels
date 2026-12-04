"""Stage 3 (from the compact volumes and the surfaces; no raw data): where the wide vessels are and how wide,
the avascular centre, and for every place the "neighbour" data that classes of voxels are chosen from.

The en face picture used here for row y is the mean of the rows y - 1 and y + 1 (the places before and after),
so that nothing of place y itself decides which of its A-scans lie on a vessel.
    python -I stage3_vessels.py VOLDIR MAPS.npz OUT.npz SHEETDIR
"""
import sys
import numpy as np
from scipy import ndimage as ndi
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

voldir, maps, out, sheets = sys.argv[1:5]
PX, PY = 5.35, 11.4
m = np.load(maps)
E = m["en_cd_mean"].astype(np.float64)
NP, NX = E.shape
En = E.copy(); En[1:-1] = 0.5 * (E[:-2] + E[2:])                       # neighbours only
En = En - np.median(En, axis=1, keepdims=True) + np.median(En)         # a line lifted as a whole (bulk motion) is put back
sm = ndi.gaussian_filter(En, (0.4, 0.8), mode="nearest")               # about 4.5 um in both directions
B, V = np.median(sm), np.percentile(sm, 98.5)
thr = B + 0.5 * (V - B)
mask = sm > thr
lab, n = ndi.label(mask, structure=np.ones((3, 3)))
size = ndi.sum(mask, lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.nonzero(size >= 60)[0])
keep = ndi.binary_closing(keep, structure=np.ones((1, 3)))
edt = ndi.distance_transform_edt(keep, sampling=(PY, PX))
ridge = keep & (edt >= ndi.maximum_filter(edt, size=(3, 5)) - 1e-9) & (edt >= 6.0)
BLUR = 12.0                                                            # um: beam (about 6 in two passes), smoothing (10.6)
width = 2 * edt                                                        # um at ridge pixels: width at half height
_, (iy, ix) = ndi.distance_transform_edt(~ridge, sampling=(PY, PX), return_indices=True)
width_all = np.where(keep, width[iy, ix], 0.0)                         # every vessel pixel takes the width of the nearest ridge pixel
calibre = np.sqrt(np.maximum(width_all ** 2 - BLUR ** 2, 0.0))
dist_out = ndi.distance_transform_edt(~keep, sampling=(PY, PX))        # um to the nearest wide vessel, outside
thick = m["rpe"] - m["ilm"]
cy, cx = np.unravel_index(np.argmin(ndi.median_filter(thick, 9)), thick.shape)
yy, xx = np.mgrid[:NP, :NX]
r_um = np.hypot((yy - cy) * PY, (xx - cx) * PX)
faz = (r_um < 170.0) & (dist_out > 40)
np.savez(out, wide=keep, ridge=ridge, calibre=calibre.astype(np.float32), width=width_all.astype(np.float32), dist_out=dist_out.astype(np.float32), faz=faz, r_um=r_um.astype(np.float32),
         en_neighbour=En.astype(np.float32), centre=np.array([cy, cx]), threshold=thr, background=B, plateau=V)
c = calibre[ridge]
print(f"background {B:.3f}, plateau {V:.3f}, threshold {thr:.3f}; wide-vessel pixels {keep.sum()} ({keep.mean():.3f} of the field); ridge pixels {ridge.sum()}")
print("calibre at ridge pixels, um: percentiles 5, 25, 50, 75, 95, max:", np.percentile(c, [5, 25, 50, 75, 95, 100]).round(1))
print("ridge pixels by calibre bin (um):", {f"{a}-{b}": int(((c >= a) & (c < b)).sum()) for a, b in ((0, 15), (15, 25), (25, 35), (35, 45), (45, 60), (60, 200))})
print(f"centre of the pit: place {cy}, A-line {cx}; avascular core (170 um, 40 um from wide vessels): {faz.sum()} A-scans")
fig, ax = plt.subplots(1, 2, figsize=(15, 8.5))
ext = (0, NX * PX / 1000, NP * PY / 1000, 0)
ax[0].imshow(sm, cmap="gray", aspect="equal", extent=ext, vmin=np.percentile(sm, 1), vmax=np.percentile(sm, 99.7)); ax[0].set_title("en face (neighbour rows), smoothed")
show = np.where(keep, calibre, np.nan)
im = ax[1].imshow(show, cmap="viridis", aspect="equal", extent=ext, vmin=0, vmax=70); ax[1].contour(faz, levels=[0.5], colors="r", extent=ext, origin="upper")
ax[1].set_title("wide vessels and their calibre (um, width at half height less 12 um of blur in quadrature); red: avascular core"); plt.colorbar(im, ax=ax[1], shrink=0.6)
for a in ax: a.set_xlabel("fast axis, mm"); a.set_ylabel("slow axis, mm")
plt.tight_layout(); plt.savefig(f"{sheets}/q2_wide_vessels.png", dpi=75)
