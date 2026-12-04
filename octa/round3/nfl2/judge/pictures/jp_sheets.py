"""Second judge of the mended bed: sheets to look at. Superficial slab, render_v1 unchanged, form "all".

    python jp_sheets.py   ->  ../sheets/with_real_<device>_<part>_enlarged.png   real scans beside round 1's bed, the first rebuild, the mended bed
                              ../sheets/simulated_<device>_eye<eye>_<part>_three_beds.png   one eye, one part, the three beds, larger (no real scan)
Parts of the 3 mm field where the bed of the nerve fibre layer is dense: the nasal edge (x 0.5 to 1.5 mm, y -0.5 to 0.5), the
nasal superior corner (x 0.5 to 1.5, y 0.5 to 1.5) and the nasal inferior corner (x 0.5 to 1.5, y -1.5 to -0.5). The real scans
are OCTAGON healthy eyes (Topcon Triton) and AROMA scans graded Good (Zeiss PLEX Elite), neither in a test part; no file name of
a real scan is written and no ROSE picture is opened. A real scan's side of the nose is not known to me: both sides are shown,
the left one mirrored. A sheet with a real scan is named with_real_*."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
import pic_measure as pm  # noqa: E402

OUT = HERE.parent / "sheets"; OUT.mkdir(exist_ok=True)
EYES = (6001, 6002, 6003, 6004)
REAL = {"triton_3mm": (3, 17, 5, 11), "plex_3mm": (2, 9, 4, 13)}
NAME = {"triton_3mm": "Topcon Triton (real: OCTAGON, healthy)", "plex_3mm": "Zeiss PLEX Elite (real: AROMA, graded Good)"}
COLS = (("r1", "round 1's bed"), ("first", "first rebuild"), ("mended", "mended bed"))
PARTS = {"nasal_edge": (0.5, 1.5, -0.5, 0.5), "nasal_superior_corner": (0.5, 1.5, 0.5, 1.5), "nasal_inferior_corner": (0.5, 1.5, -1.5, -0.5)}

def grey(path):
    return pm.rd.read_grey(path) if Path(path).exists() else np.zeros((8, 8))

def crop(img, x0, x1, y0, y1):
    n = img.shape[0]
    c0, c1 = int(round((x0 + 1.5) / 3 * n)), int(round((x1 + 1.5) / 3 * n))
    r0, r1 = int(round((1.5 - y1) / 3 * n)), int(round((1.5 - y0) / 3 * n))
    return img[r0:r1, c0:c1]

for device in ("triton_3mm", "plex_3mm"):
    items = pm.real_items(device)
    for part, (x0, x1, y0, y1) in PARTS.items():
        fig, axes = plt.subplots(len(EYES), 5, figsize=(5 * 3.6, len(EYES) * 3.75), dpi=100)
        for k, eye in enumerate(EYES):
            real = grey(items[REAL[device][k]]["slabs"]["superficial"])
            panels = [(f"real scan {'ABCD'[k]}, right side", crop(real, x0, x1, y0, y1)), (f"real scan {'ABCD'[k]}, left side (mirrored)", crop(real, -x1, -x0, y0, y1)[:, ::-1])]
            panels += [(f"{title}, eye {eye}", crop(grey(HERE / "renders" / f"{design}_{eye}__{device}__superficial.png"), x0, x1, y0, y1)) for design, title in COLS]
            for ax, (title, img) in zip(axes[k], panels):
                ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest"); ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
        fig.suptitle(f"{NAME[device]}; superficial slab; {part.replace('_', ' ')} (x {x0} to {x1} mm, y {y0} to {y1} mm), enlarged; render_v1, form 'all', noise seed 1", fontsize=10)
        fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(OUT / f"with_real_{device}_{part}_enlarged.png"); plt.close(fig)
    for eye in (6001, 6002):
        for part in ("nasal_edge", "nasal_superior_corner"):
            x0, x1, y0, y1 = PARTS[part]
            fig, axes = plt.subplots(1, 3, figsize=(3 * 6.0, 6.3), dpi=100)
            for ax, (design, title) in zip(axes, COLS):
                ax.imshow(crop(grey(HERE / "renders" / f"{design}_{eye}__{device}__superficial.png"), x0, x1, y0, y1), cmap="gray", vmin=0, vmax=255, interpolation="nearest")
                ax.set_title(f"{title}, eye {eye}", fontsize=11); ax.set_xticks([]); ax.set_yticks([])
            fig.suptitle(f"{NAME[device].split(' (')[0]}, rendered (no real scan); superficial slab; {part.replace('_', ' ')}, 1 x 1 mm; render_v1, form 'all', noise seed 1", fontsize=10)
            fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(OUT / f"simulated_{device}_eye{eye}_{part}_three_beds.png"); plt.close(fig)
    print("wrote sheets of", device)
