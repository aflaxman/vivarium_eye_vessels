"""What the graders of ROSE-O marked as junctions: counts per image and the width of the
labelled vessels at the marks (restricted data: numbers only; run with python -I).

The width of a labelled vessel at a point is twice the largest distance to the background of
the vessel label within 2 pixels of the point (pixel 3 mm / 304 = 9.87 um).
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
PX = 3000.0 / 304
rows = []
for split in ("train", "test"):
    base = root / split
    for path in sorted((base / "gt" / "junctions").glob("*.mat")):
        name = path.stem
        mat = loadmat(path)
        bif = np.asarray(mat.get("bifurcation", np.zeros((0, 2))), float).reshape(-1, 2)
        cro = np.asarray(mat.get("crossing", np.zeros((0, 2))), float).reshape(-1, 2)
        label = np.asarray(Image.open(base / "gt" / "vessel" / "SCC" / f"{name}.tif")) > 0
        whole = np.asarray(Image.open(base / "gt" / "vessel" / f"{name}.png").convert("L")) > 0
        faz = np.asarray(Image.open(base / "gt" / "FAZ" / f"{name}.png")) > 0
        edt = ndimage.distance_transform_edt(label)
        local = ndimage.maximum_filter(edt, size=5)
        skeleton = skeletonize(label)
        neighbours = ndimage.convolve(skeleton.astype(int), np.ones((3, 3), int), mode="constant") - 1
        skeleton_junctions = ndimage.label((skeleton & (neighbours >= 3)), structure=np.ones((3, 3)))[1]
        skeleton_ends = int((skeleton & (neighbours == 1)).sum())
        # length of the skeleton: axial steps 1, diagonal steps sqrt(2)
        horizontal = (skeleton[:, 1:] & skeleton[:, :-1]).sum() + (skeleton[1:, :] & skeleton[:-1, :]).sum()
        diagonal = (skeleton[1:, 1:] & skeleton[:-1, :-1]).sum() + (skeleton[1:, :-1] & skeleton[:-1, 1:]).sum()
        skeleton_mm = (horizontal + np.sqrt(2) * diagonal) * PX / 1000
        width_on_skeleton = 2 * edt[skeleton] * PX

        def at(points: np.ndarray, order: str) -> np.ndarray:
            if len(points) == 0:
                return np.zeros(0)
            p = np.clip(np.round(points).astype(int) - 1, 0, 303)  # MATLAB counts from 1
            r, c = (p[:, 0], p[:, 1]) if order == "rc" else (p[:, 1], p[:, 0])
            return local[r, c]

        on_rc = float((at(bif, "rc") > 0).mean()) if len(bif) else np.nan
        on_xy = float((at(bif, "xy") > 0).mean()) if len(bif) else np.nan
        order = "rc" if (on_rc >= on_xy or np.isnan(on_xy)) else "xy"
        rows.append(
            dict(
                image=f"{split}/{name}",
                bifurcations=len(bif),
                crossings=len(cro),
                on_label_rc=on_rc,
                on_label_xy=on_xy,
                width_at_bifurcations_um=(2 * at(bif, order) * PX).tolist(),
                width_at_crossings_um=(2 * at(cro, order) * PX).tolist(),
                label_share=float(label.mean()),
                whole_label_share=float(whole.mean()),
                faz_mm2=float(faz.sum() * (PX / 1000) ** 2),
                skeleton_mm_per_mm2=float(skeleton_mm / 9.0),
                skeleton_junctions=int(skeleton_junctions),
                skeleton_ends=skeleton_ends,
                skeleton_width_um_quantiles=np.quantile(width_on_skeleton, [0.1, 0.25, 0.5, 0.75, 0.9, 0.97]).tolist(),
                skeleton_mm_per_mm2_wider_than={str(w): float((horizontal + np.sqrt(2) * diagonal) * PX / 1000 / 9.0 * (width_on_skeleton >= w).mean()) for w in (15, 20, 25, 30, 40)},
            )
        )

b = np.array([r["bifurcations"] for r in rows])
c = np.array([r["crossings"] for r in rows])
wb = np.concatenate([r["width_at_bifurcations_um"] for r in rows])
wc = np.concatenate([r["width_at_crossings_um"] for r in rows])
summary = dict(
    images=len(rows),
    bifurcations=dict(mean=b.mean(), sd=b.std(ddof=1), median=float(np.median(b)), min=int(b.min()), max=int(b.max())),
    crossings=dict(mean=c.mean(), sd=c.std(ddof=1), median=float(np.median(c)), min=int(c.min()), max=int(c.max())),
    marks_on_label_share=dict(rc=float(np.nanmean([r["on_label_rc"] for r in rows])), xy=float(np.nanmean([r["on_label_xy"] for r in rows]))),
    label_width_at_bifurcations_um=dict(zip(["p5", "p10", "p25", "p50", "p75", "p90"], np.quantile(wb[wb > 0], [0.05, 0.1, 0.25, 0.5, 0.75, 0.9]).tolist())),
    label_width_at_crossings_um=dict(zip(["p5", "p10", "p25", "p50", "p75", "p90"], np.quantile(wc[wc > 0], [0.05, 0.1, 0.25, 0.5, 0.75, 0.9]).tolist())),
    superficial_label_share=float(np.mean([r["label_share"] for r in rows])),
    skeleton_mm_per_mm2=dict(mean=float(np.mean([r["skeleton_mm_per_mm2"] for r in rows])), sd=float(np.std([r["skeleton_mm_per_mm2"] for r in rows], ddof=1))),
    skeleton_junctions_per_image=float(np.mean([r["skeleton_junctions"] for r in rows])),
    skeleton_width_um_quantiles_mean=np.mean([r["skeleton_width_um_quantiles"] for r in rows], axis=0).tolist(),
    skeleton_mm_per_mm2_wider_than={w: float(np.mean([r["skeleton_mm_per_mm2_wider_than"][w] for r in rows])) for w in ("15", "20", "25", "30", "40")},
    faz_mm2=dict(mean=float(np.mean([r["faz_mm2"] for r in rows])), sd=float(np.std([r["faz_mm2"] for r in rows], ddof=1))),
)
for row in rows:
    row.pop("width_at_bifurcations_um")
    row.pop("width_at_crossings_um")
out.write_text(json.dumps(dict(summary=summary, images=rows), indent=1, default=float) + "\n")
print(json.dumps(summary, indent=1, default=float))
