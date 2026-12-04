"""A sheet: a real OCTAGON picture (Topcon Triton, healthy, 3 x 3 mm, superficial slab as the instrument exports it)
beside rendered pictures of a network under the experiment's instrument (the chain, preset triton_3mm, form VL),
each as the whole 3 mm field and as its middle 1.2 mm.

    python sheet.py OUT.png TITLE=PICTURE.png [TITLE=PICTURE.png ...]

No ROSE picture is read here. The real picture is one file of octa/data/octagon, named below.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
REAL = S / "octa/data/octagon/unpacked/OCTAGON2.0/health_labeled/30-39/1/ojo derecho/angio3superf.tif"
out = sys.argv[1]
panels = [("real: OCTAGON (Triton), healthy, 30-39/1, right eye", REAL)] + [(a.split("=", 1)[0], Path(a.split("=", 1)[1])) for a in sys.argv[2:]]
fig, axes = plt.subplots(2, len(panels), figsize=(6.2 * len(panels), 12.6), dpi=110)
for col, (title, path) in enumerate(panels):
    pic = np.asarray(Image.open(path).convert("L"), float)
    n = pic.shape[0]
    side = 3.0
    axes[0, col].imshow(pic, cmap="gray", vmin=0, vmax=np.percentile(pic, 99.7), extent=(-side / 2, side / 2, -side / 2, side / 2), interpolation="nearest")
    axes[0, col].set_title(title + f"\n3 mm field ({n} px)", fontsize=10)
    k = int(round(n * 0.6 / side))
    c = n // 2
    crop = pic[c - k:c + k, c - k:c + k]
    axes[1, col].imshow(crop, cmap="gray", vmin=0, vmax=np.percentile(pic, 99.7), extent=(-0.6, 0.6, -0.6, 0.6), interpolation="nearest")
    axes[1, col].set_title("the middle 1.2 mm", fontsize=10)
    for ax in (axes[0, col], axes[1, col]):
        ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout()
fig.savefig(out)
print("written", out)
