"""zoom.py DEVICE SEED [SEED]: the nasal edge of the superficial slab enlarged three times (x 0.5 to 1.5 mm, y -0.6 to 0.6 mm):
a real scan (its right-hand edge; which side of a real scan is nasal is not known here), before, now; form all.
-> sheets/zoom_<device>_nasal_eyes<...>.png"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
B = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(B.parents[2] / "round3" / "judging" / "anatomy_b" / "pictures"))
device, seeds = sys.argv[1], [int(s) for s in sys.argv[2:]]
sys.argv = sys.argv[:1]
import pic_measure as pm
items = pm.real_items(device)
REAL = {"triton_3mm": (3, 17), "plex_3mm": (2, 9)}


def crop(img):
    n = img.shape[0]
    f = n / 3.0
    return img[int((1.5 - 0.6) * f):int((1.5 + 0.6) * f), int((1.5 + 0.5) * f):int(3.0 * f)]


fig, axes = plt.subplots(len(seeds), 3, figsize=(3 * 5.0, len(seeds) * 6.1), dpi=100, squeeze=False)
for k, seed in enumerate(seeds):
    panels = [(f"real scan {'AB'[k % 2]}, right-hand edge", pm.rd.read_grey(items[REAL[device][k % 2]]["slabs"]["superficial"]))]
    for which in ("before", "now"):
        panels.append((f"{which}, eye {seed}, nasal edge, form all", pm.rd.read_grey(B / "work" / "renders" / f"{which}_{seed}__{device}__all__superficial.png")))
    for ax, (title, img) in zip(axes[k], panels):
        ax.imshow(crop(np.asarray(img)), cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(title, fontsize=10); ax.set_xticks([]); ax.set_yticks([])
fig.suptitle(f"{device}: superficial slab, x 0.5 to 1.5 mm nasal of the fovea, y -0.6 to 0.6 mm, enlarged", fontsize=10)
fig.tight_layout(rect=(0, 0, 1, 0.98))
out = B / "sheets" / f"zoom_{device}_nasal_eyes{'_'.join(str(s) for s in seeds)}.png"
fig.savefig(out); print("wrote", out)
