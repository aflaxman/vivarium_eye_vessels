"""lines_sheet.py OUT.png LABEL=PREFIX [LABEL=PREFIX ...] : each bed alone as a two-valued drawing beside Giarratano's tracings.

Top row: four hand tracings of the development part (regions 1 and 13 hold the zone, 2 and 4 do not; regions 31 to 55 are never opened), 91 x 91 px
of 9.9 um. One row per network, drawn at the pixel size and with the stroke of the tracings (16 um; a drawn vessel by its lumen if wider), cut at
91 x 91 px: the superficial slab (drawn vessels, bed of the nerve fibre layer, superficial bed) at the fovea and 0.85 mm temporal, then the
superficial, the intermediate and the deep bed alone 0.85 mm temporal.
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage as ndi

UM = 9.9
DATA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data/giarratano_edinburgh/unpacked/segmented_images")
TRACINGS = (1, 13, 2, 4)  # named one by one; all in the development part (1 to 30)


def disk(radius_px):
    k = int(np.ceil(radius_px))
    yy, xx = np.mgrid[-k : k + 1, -k : k + 1]
    return xx * xx + yy * yy <= radius_px * radius_px + 0.25


def draw(nodes, seg, which, half_mm=1.3, stroke_um=16.0):
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b, r = seg["a"].to_numpy()[which], seg["b"].to_numpy()[which], seg["radius"].to_numpy()[which]
    n = int(round(2 * half_mm * 1e3 / UM)); fine = 3; px = UM / fine * 1e-3
    out = np.zeros((n * fine, n * fine), bool)
    wide = np.maximum(stroke_um, 2e3 * r)
    for lo, hi in ((0, 20), (20, 30), (30, 45), (45, 70), (70, 1e9)):
        m = (wide >= lo) & (wide < hi)
        if not m.any():
            continue
        part = np.zeros_like(out)
        for t in np.linspace(0, 1, 5):
            sx, sy = x[a[m]] * (1 - t) + x[b[m]] * t, y[a[m]] * (1 - t) + y[b[m]] * t
            i, j = np.floor((sx + half_mm) / px).astype(int), np.floor((half_mm - sy) / px).astype(int)
            ok = (i >= 0) & (i < n * fine) & (j >= 0) & (j < n * fine)
            part[j[ok], i[ok]] = True
        out |= ndi.binary_dilation(part, structure=disk(0.5e-3 * max(stroke_um, float(np.median(wide[m]))) / px))
    return out.reshape(n, fine, n, fine).mean(axis=(1, 3)) >= 0.5


out_png = sys.argv[1]
nets = [a.split("=", 1) for a in sys.argv[2:]]
fig, axes = plt.subplots(1 + len(nets), 5, figsize=(20, 4.2 * (1 + len(nets))))
for ax, number in zip(axes[0], TRACINGS):
    ax.imshow(np.array(Image.open(DATA / f"{number}.png")) > 0, cmap="gray_r", interpolation="nearest"); ax.set_title(f"hand tracing, region {number} (91 x 91 px of 9.9 um)", fontsize=10)
axes[0, 4].axis("off")
for row, (label, prefix) in enumerate(nets, start=1):
    nodes, seg = pd.read_parquet(f"{prefix}_nodes.parquet"), pd.read_parquet(f"{prefix}_segments.parquet")
    bed, role = seg["bed"].to_numpy(), seg["role"].to_numpy()
    slab = draw(nodes, seg, np.isin(bed, (0, 1)))
    n = slab.shape[0]; c = n // 2; h = 45; off = int(round(0.85e3 / UM))
    cut_f = (slice(c - h, c + h + 1), slice(c - h, c + h + 1)); cut_t = (slice(c - h, c + h + 1), slice(c - off - h, c - off + h + 1))
    shots = [(slab[cut_f], "superficial slab, fovea"), (slab[cut_t], "superficial slab, 0.85 mm temporal"),
             (draw(nodes, seg, (bed == 1) & (role != 0))[cut_t], "superficial bed alone, temporal"),
             (draw(nodes, seg, bed == 2)[cut_t], "intermediate bed alone, temporal"), (draw(nodes, seg, bed == 3)[cut_t], "deep bed alone, temporal")]
    for ax, (img, title) in zip(axes[row], shots):
        ax.imshow(img, cmap="gray_r", interpolation="nearest"); ax.set_title(f"{label}: {title}", fontsize=10)
for ax in axes.ravel():
    ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(out_png, dpi=70); print("wrote", out_png)
