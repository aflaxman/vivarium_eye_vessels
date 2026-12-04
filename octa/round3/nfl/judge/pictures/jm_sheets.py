"""Second judge, third stage of round 3: sheets to look at. Superficial slab, render_v1, noise seed 1.

    python jm_sheets.py            -> ../sheets/look_<device>_whole.png      a real scan | before | now | PROBE without the bed
                                      ../sheets/look_<device>_nasal_zoom.png  the nasal edge (x 0.45 to 1.45 mm, y -0.5 to 0.5 mm) four times enlarged
"before" is the delivered refined prototype, "now" the same with the nerve fibre bed by rule 3.6 (my builds), "probe" my build
with no bed of the nerve fibre layer: a PROBE, no model. The real scans are OCTAGON healthy eyes (Topcon Triton) and AROMA
scans graded Good (Zeiss PLEX Elite), neither in a test part; no file name of a real scan is written; no ROSE picture is opened.
A real scan's side of the nose is not known to me: its zoom shows the right and the left edge.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
import pic_measure as pm  # noqa: E402

OUT = HERE.parent / "sheets"
OUT.mkdir(exist_ok=True)
SEEDS = (6001, 6002, 6003, 6004)
REAL = {"triton_3mm": (3, 17, 5, 11), "plex_3mm": (2, 9, 4, 13)}
NAME = {"triton_3mm": "Topcon Triton (real: OCTAGON, healthy)", "plex_3mm": "Zeiss PLEX Elite (real: AROMA, graded Good)"}
COLS = (("before", "before: delivered refined prototype"), ("now", "now: nerve fibre bed by rule 3.6"), ("probe", "PROBE (no model): no nerve fibre bed"))


def grey(path):
    return pm.rd.read_grey(path) if Path(path).exists() else np.zeros((8, 8))


def crop(img, x0, x1, y0, y1):
    """The part x0..x1, y0..y1 (mm; the picture is 3 mm wide, row 0 superior, column 0 at the smallest x)."""
    n = img.shape[0]
    c0, c1 = int(round((x0 + 1.5) / 3 * n)), int(round((x1 + 1.5) / 3 * n))
    r0, r1 = int(round((1.5 - y1) / 3 * n)), int(round((1.5 - y0) / 3 * n))
    return img[r0:r1, c0:c1]


for device in ("triton_3mm", "plex_3mm"):
    items = pm.real_items(device)
    fig, axes = plt.subplots(len(SEEDS), 4, figsize=(4 * 4.2, len(SEEDS) * 4.35), dpi=100)
    for k, seed in enumerate(SEEDS):
        panels = [(f"real scan {'ABCD'[k]}", grey(items[REAL[device][k]]["slabs"]["superficial"]))]
        panels += [(f"{title}, eye {seed}", grey(HERE / "renders" / f"{design}_{seed}__{device}__superficial.png")) for design, title in COLS]
        for ax, (title, img) in zip(axes[k], panels):
            ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{NAME[device]}; superficial slab, 3 mm; rendered through octa/round3/render_v1, form 'all', noise seed 1", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(OUT / f"look_{device}_whole.png"); plt.close(fig)
    fig, axes = plt.subplots(len(SEEDS), 5, figsize=(5 * 4.0, len(SEEDS) * 4.15), dpi=100)
    for k, seed in enumerate(SEEDS):
        real = grey(items[REAL[device][k]]["slabs"]["superficial"])
        panels = [(f"real scan {'ABCD'[k]}, right edge", crop(real, 0.45, 1.45, -0.5, 0.5)), (f"real scan {'ABCD'[k]}, left edge (mirrored)", crop(real, -1.45, -0.45, -0.5, 0.5)[:, ::-1])]
        panels += [(f"{title.split(':')[0]}, eye {seed}, nasal edge", crop(grey(HERE / "renders" / f"{design}_{seed}__{device}__superficial.png"), 0.45, 1.45, -0.5, 0.5)) for design, title in COLS]
        for ax, (title, img) in zip(axes[k], panels):
            ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{NAME[device]}; superficial slab; the part 0.45 to 1.45 mm nasal of the fovea, 1 x 1 mm, enlarged; render_v1, form 'all', noise seed 1", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(OUT / f"look_{device}_nasal_zoom.png"); plt.close(fig)
    print("wrote sheets of", device)
