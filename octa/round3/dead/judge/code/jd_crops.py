"""Crops of rendered pictures about given places, the states side by side.
python jd_crops.py OUT.png SIDE_MM WINDOW_MM "x,y;x,y" NAME=FILE.npz [NAME=FILE.npz ...]
The picture is taken to show SIDE_MM about the centre of the field, row 0 superior, column 0 at the smallest x."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out, side, window = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
places = [tuple(float(v) for v in p.split(",")) for p in sys.argv[4].split(";")]
shots = dict(a.split("=", 1) for a in sys.argv[5:])
data = {k: np.load(v) for k, v in shots.items()}
pictures = [p for p in ("superficial", "deep", "all") if all(p in d.files for d in data.values())][:1] + ["all"]
fig, axes = plt.subplots(len(places) * len(pictures), len(shots), figsize=(4.2 * len(shots), 4.4 * len(places) * len(pictures)), squeeze=False, dpi=80)
for i, (x, y) in enumerate(places):
    for j, pic in enumerate(pictures):
        for k, (name, d) in enumerate(data.items()):
            img = d[pic]
            n = img.shape[0]
            cx, cy = d["centre"]
            col = (x - cx + side / 2) / side * n
            row = (side / 2 - (y - cy)) / side * n
            h = window / side * n / 2
            r0, r1, c0, c1 = int(max(row - h, 0)), int(min(row + h, n)), int(max(col - h, 0)), int(min(col + h, n))
            ax = axes[i * len(pictures) + j, k]
            ax.imshow(img[r0:r1, c0:c1], cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            ax.set_title(f"{name}: '{pic}', {window} mm about ({x}, {y})", fontsize=8)
            ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout()
fig.savefig(out)
print("written", out)
