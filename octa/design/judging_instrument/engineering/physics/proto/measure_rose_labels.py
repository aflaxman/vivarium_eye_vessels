"""Label policy and vessel brightness of ROSE-1 (restricted data: numbers only are written).

For each slab: share of labelled pixels, centre-line length per area, stroke width (area over
length), and the grey of the picture on thin (capillary) labels relative to the grey inside
thick labels. Also the same for the Giarratano regions (open data).

    python -I measure_rose_labels.py OUT.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.morphology import skeletonize

import realdata


def line_length_px(lines: np.ndarray) -> float:
    straight = (lines[:, 1:] & lines[:, :-1]).sum() + (lines[1:, :] & lines[:-1, :]).sum()
    diagonal = (lines[1:, 1:] & lines[:-1, :-1] & ~lines[1:, :-1] & ~lines[:-1, 1:]).sum() + (
        lines[1:, :-1] & lines[:-1, 1:] & ~lines[1:, 1:] & ~lines[:-1, :-1]
    ).sum()
    return float(straight + np.sqrt(2.0) * diagonal)


def label_numbers(mask: np.ndarray, um: float) -> dict:
    skeleton = skeletonize(mask)
    length = line_length_px(skeleton)
    area_mm2 = mask.size * (um / 1000.0) ** 2
    return {
        "share": float(mask.mean()),
        "length_mm_per_mm2": float(length * um / 1000.0 / area_mm2),
        "stroke_px": float(mask.sum() / max(length, 1.0)),
        "stroke_um": float(mask.sum() / max(length, 1.0) * um),
    }


def load_mask(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("L")) > 127


def median_rows(rows: list[dict]) -> dict:
    return {key: {"median": float(np.median([r[key] for r in rows])), "q25": float(np.percentile([r[key] for r in rows], 25)), "q75": float(np.percentile([r[key] for r in rows], 75))} for key in rows[0]}


def main() -> None:
    root = realdata.RESTRICTED / "rose/unpacked/ROSE/ROSE-1"
    um = 3000.0 / 304
    out = {}
    rows = {"svc_thick": [], "svc_thin": [], "svc_all": [], "dvc": [], "brightness": []}
    for record in realdata.rose1("SVC"):
        part, stem = record["key"].split("_")
        img, valid = realdata.picture(record)
        thick = load_mask(root / "SVC" / part / "thick_gt" / f"{stem}.tif")
        thin = load_mask(root / "SVC" / part / "thin_gt" / f"{stem}.tif")
        both = load_mask(root / "SVC" / part / "gt" / f"{stem}.tif")
        rows["svc_thick"].append(label_numbers(thick, um))
        rows["svc_thin"].append(label_numbers(thin, um))
        rows["svc_all"].append(label_numbers(both, um))
        inside = ndimage.binary_erosion(thick, iterations=1) & valid
        thin_only = thin & ~ndimage.binary_dilation(thick, iterations=2) & valid
        background = ~ndimage.binary_dilation(both, iterations=2) & valid
        deep_record = {**record, "path": root / "DVC" / part / "img" / f"{stem}.tif"}
        deep, _ = realdata.picture(deep_record)
        deep_lines = load_mask(root / "DVC" / part / "gt" / f"{stem}.tif")
        rows["dvc"].append(label_numbers(deep_lines, um))
        if inside.sum() > 30 and thin_only.sum() > 30:
            thick_grey = float(np.median(img[inside]))
            # the brightest of the 3 x 3 pixels round each centre-line pixel: labels are a pixel off at times
            local_max = ndimage.maximum_filter(img, size=3)
            deep_max = ndimage.maximum_filter(deep, size=3)
            rows["brightness"].append(
                {
                    "thick_inside_grey": thick_grey,
                    "thin_line_grey": float(np.median(img[thin_only])),
                    "thin_line_max3_grey": float(np.median(local_max[thin_only])),
                    "between_grey": float(np.median(img[background])),
                    "thin_over_thick": float(np.median(img[thin_only]) / thick_grey),
                    "thin_max3_over_thick": float(np.median(local_max[thin_only]) / thick_grey),
                    "between_over_thick": float(np.median(img[background]) / thick_grey),
                    "deep_line_grey": float(np.median(deep[deep_lines & valid])),
                    "deep_line_max3_grey": float(np.median(deep_max[deep_lines & valid])),
                    "deep_line_over_svc_thick": float(np.median(deep[deep_lines & valid]) / thick_grey),
                    "deep_line_max3_over_svc_thick": float(np.median(deep_max[deep_lines & valid]) / thick_grey),
                    "deep_between_grey": float(np.median(deep[~ndimage.binary_dilation(deep_lines, iterations=2) & valid])),
                }
            )
    out["rose1"] = {name: median_rows(value) for name, value in rows.items()}
    out["rose1"]["pictures"] = len(rows["svc_thick"])

    g_rows, g_bright = [], []
    for record in realdata.giarratano():
        img, valid = realdata.picture(record)
        mask = load_mask(record["label"])
        g_rows.append(label_numbers(mask, record["um"]))
        skeleton = skeletonize(mask)
        distance = ndimage.distance_transform_edt(mask)
        g_bright.append(
            {
                "on_label_grey": float(np.median(img[mask])),
                "off_label_grey": float(np.median(img[~mask])),
                "centre_grey_thin": float(np.median(img[skeleton & (distance <= 1.5)])) if (skeleton & (distance <= 1.5)).any() else float("nan"),
                "centre_grey_wide": float(np.median(img[skeleton & (distance >= 2.5)])) if (skeleton & (distance >= 2.5)).sum() > 10 else float("nan"),
            }
        )
    out["giarratano"] = {"label": median_rows(g_rows), "pictures": len(g_rows)}
    keep = [r for r in g_bright if np.isfinite(r["centre_grey_wide"])]
    out["giarratano"]["brightness"] = median_rows(keep)
    out["giarratano"]["brightness"]["regions_with_wide_vessels"] = len(keep)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    for group, block in out.items():
        for name, value in block.items():
            if isinstance(value, dict):
                print(group, name, {k: (round(v["median"], 3) if isinstance(v, dict) else v) for k, v in value.items()})


if __name__ == "__main__":
    main()
