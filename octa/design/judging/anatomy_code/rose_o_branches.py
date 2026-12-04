"""Which vessels meet at the junction marks of ROSE-O: for every mark, the label widths of the
branches that leave it (restricted data: numbers only; run with python -I).

A branch is a connected piece of the label's skeleton in the ring of 4 to 7 pixels about the
mark; its width in pixels is 2 d - 1, d the largest distance to the background on that piece
(a line 1 or 2 pixels wide has d = 1, 3 or 4 pixels d = 2).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.io import loadmat
from skimage.morphology import skeletonize

root, out = Path(sys.argv[1]), Path(sys.argv[2])
yy, xx = np.mgrid[0:304, 0:304]
records = {"bifurcation": [], "crossing": []}
per_image = []
for split in ("train", "test"):
    base = root / split
    for path in sorted((base / "gt" / "junctions").glob("*.mat")):
        name = path.stem
        mat = loadmat(path)
        label = np.asarray(Image.open(base / "gt" / "vessel" / "SCC" / f"{name}.tif")) > 0
        edt = ndimage.distance_transform_edt(label)
        skeleton = skeletonize(label)
        counts = {}
        for key in ("bifurcation", "crossing"):
            points = np.asarray(mat.get(key, np.zeros((0, 2))), float).reshape(-1, 2)
            n_thick = 0
            for px_, py_ in points:
                cx, cy = px_ - 1, py_ - 1
                rr = np.hypot(xx - cx, yy - cy)
                ring = skeleton & (rr >= 4) & (rr <= 7)
                lab, n = ndimage.label(ring, structure=np.ones((3, 3)))
                widths = sorted((2 * ndimage.maximum(edt, lab, index=np.arange(1, n + 1)) - 1).tolist()) if n else []
                centre = float(edt[max(int(round(cy)) - 1, 0) : int(round(cy)) + 2, max(int(round(cx)) - 1, 0) : int(round(cx)) + 2].max())
                records[key].append(dict(branches=n, widths=widths, centre=2 * centre - 1))
                n_thick += int(len(widths) >= 3 and widths[0] >= 3)
            counts[key] = len(points)
            counts[key + "_all_branches_3px"] = n_thick
        per_image.append(counts)

summary = {}
for key, items in records.items():
    n = np.array([r["branches"] for r in items])
    thinnest = np.array([r["widths"][0] if r["widths"] else np.nan for r in items])
    widest = np.array([r["widths"][-1] if r["widths"] else np.nan for r in items])
    second = np.array([r["widths"][-2] if len(r["widths"]) >= 2 else np.nan for r in items])
    centre = np.array([r["centre"] for r in items])
    summary[key] = dict(
        marks=len(items),
        branches_in_ring={str(k): float((n == k).mean()) for k in range(0, 7)},
        thinnest_branch_px={str(w): float(np.nanmean(thinnest == w)) for w in (1, 3, 5, 7)},
        thinnest_branch_at_least_3px=float(np.nanmean(thinnest >= 3)),
        second_widest_at_least_3px=float(np.nanmean(second >= 3)),
        widest_branch_px={str(w): float(np.nanmean(widest == w)) for w in (1, 3, 5, 7, 9)},
        label_at_mark_px={str(w): float(np.mean(centre == w)) for w in (-1, 1, 3, 5, 7)},
    )
summary["per_image_marks_where_every_branch_is_3px_or_wider"] = dict(
    bifurcation=dict(mean=float(np.mean([c["bifurcation_all_branches_3px"] for c in per_image])), sd=float(np.std([c["bifurcation_all_branches_3px"] for c in per_image], ddof=1))),
    crossing=dict(mean=float(np.mean([c["crossing_all_branches_3px"] for c in per_image])), sd=float(np.std([c["crossing_all_branches_3px"] for c in per_image], ddof=1))),
)
out.write_text(json.dumps(summary, indent=1) + "\n")
print(json.dumps(summary, indent=1))
