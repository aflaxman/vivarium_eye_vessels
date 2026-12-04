"""Judge B: one sheet per device. Columns: a real scan of the device, the combined prototype, sprouts, lobules,
fitted (the same eye in the four rendered columns; render_v1, form "all", noise seed 1). Rows: superficial and deep
slab of each eye given. Every panel is a 3 mm field at the device's own pixels. The real scans are OCTAGON healthy
eyes (Topcon Triton) and AROMA scans graded Good (Zeiss PLEX Elite); no file name of a real scan is written, and
no ROSE picture is opened.

    python make_sheets.py SEED [SEED ...]      -> sheets/sheet_<device>_eyes<...>.png
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv, args = sys.argv[:1], sys.argv[1:]
import pic_measure as pm  # noqa: E402

seeds = [int(s) for s in args]
(HERE / "sheets").mkdir(exist_ok=True)
REAL = {"triton_3mm": (3, 17), "plex_3mm": (2, 9)}  # which scans of pic_measure.real_items are shown (two per device)
NAME = {"triton_3mm": "Topcon Triton (real: OCTAGON, healthy)", "plex_3mm": "Zeiss PLEX Elite (real: AROMA, graded Good)"}
for device in ("triton_3mm", "plex_3mm"):
    items = pm.real_items(device)
    fig, axes = plt.subplots(2 * len(seeds), 5, figsize=(5 * 3.5, 2 * len(seeds) * 3.62), dpi=105)
    for k, seed in enumerate(seeds):
        real = items[REAL[device][k % 2]]
        for j, slab in enumerate(("superficial", "deep")):
            row = axes[2 * k + j]
            panels = [(f"real scan {'AB'[k % 2]}, {slab}", pm.rd.read_grey(real["slabs"][slab]))]
            for design in ("combined", "sprouts", "lobules", "fitted"):
                path = HERE / "renders" / f"{design}_{seed}__{device}__{slab}.png"
                panels.append((f"{design}, eye {seed}, {slab}", pm.rd.read_grey(path) if path.exists() else np.zeros((8, 8))))
            for ax, (title, img) in zip(row, panels):
                ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
                ax.set_title(title, fontsize=9)
                ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle(f"{NAME[device]}; 3 mm fields; rendered columns through octa/round3/render_v1, form 'all'", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    out = HERE / "sheets" / f"sheet_{device}_eyes{'_'.join(str(s) for s in seeds)}.png"
    fig.savefig(out)
    plt.close(fig)
    print("wrote", out)
