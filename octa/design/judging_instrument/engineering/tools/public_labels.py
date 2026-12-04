"""Pixel fraction, stroke width and labelled length per area of the public label sets, measured
with tools/label_measures.py. Run with python -I (the data folders are untrusted input).

    python -I -B public_labels.py OUT.json

Giarratano (open), the OCTA-500 3 mm copy named in the harness protocol (provisional), ROSE-1
(restricted: numbers only; nothing of an image or label is written anywhere).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import label_measures as lm  # noqa: E402

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
GIARRATANO = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
ROSE1 = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1"
OCTA500 = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
UM = 3000.0 / 304.0
ICON = (slice(272, 298), slice(6, 23))  # slab icon of the instrument in ROSE-1 images (harness protocol, section 2)


def mask(path: Path) -> np.ndarray:
    # always through 8-bit grey: a 1-bit PNG read with Pillow 13 gives a numpy bool array whose bytes
    # are 255, and scikit-image 0.26 skeletonize crashes (segmentation fault) on such an array
    a = np.asarray(Image.open(path).convert("L"))
    return a > 127


def main() -> None:
    out = {"pixel_um": UM}
    rows = [lm.measure(mask(p), UM) for p in sorted((GIARRATANO / "segmented_images").glob("*.png"), key=lambda p: int(p.stem))]
    out["giarratano_all"] = lm.summary(rows)
    rows = []
    for part in ("train", "val", "test"):
        for p in sorted((OCTA500 / part / "label").glob("*.bmp")):
            rows.append(lm.measure(mask(p), UM))
    out["octa500_3m_large"] = lm.summary(rows)
    valid = np.ones((304, 304), bool)
    valid[ICON] = False
    thick, thin, both, deep, deep_ring, thin_in_thick = [], [], [], [], [], []
    for part in ("train", "test"):
        folder = ROSE1 / "SVC" / part
        for p in sorted((folder / "thick_gt").glob("*.tif")):
            t = mask(p)
            line = mask(folder / "thin_gt" / p.name)
            g = mask(folder / "gt" / p.name)
            thick.append(lm.measure(t, UM))
            thin.append(lm.measure(line, UM, lines=True))
            both.append(lm.measure(g, UM))
            thin_in_thick.append({"share_of_thin_inside_thick": float((line & t).sum() / max(line.sum(), 1)), "thin_outside_thick_mm_per_mm2": lm.measure(line & ~t, UM, lines=True)["length_mm_per_mm2"], "skeleton_of_thick_mm_per_mm2": lm.measure(t, UM)["length_mm_per_mm2"]})
        folder = ROSE1 / "DVC" / part
        for p in sorted((folder / "gt").glob("*.tif")):
            d = mask(p)
            deep.append(lm.measure(d, UM, lines=True))
            yy, xx = np.nonzero(d)
            r = np.hypot(yy - 151.5, xx - 151.5)
            deep_ring.append({"radius_px_p5": float(np.percentile(r, 5)), "radius_px_p50": float(np.percentile(r, 50)), "radius_px_p95": float(np.percentile(r, 95)), "pixels": float(d.sum())})
    out["rose1_svc_thick"] = lm.summary(thick)
    out["rose1_svc_thin"] = lm.summary(thin)
    out["rose1_svc_gt"] = lm.summary(both)
    out["rose1_svc_thin_against_thick"] = lm.summary(thin_in_thick)
    out["rose1_dvc_gt"] = lm.summary(deep)
    out["rose1_dvc_ring"] = lm.summary(deep_ring)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    for name, s in out.items():
        if isinstance(s, dict):
            print(name, "n", s["n"], {k: (round(v["median"], 3), round(v["q1"], 3), round(v["q3"], 3)) for k, v in s.items() if isinstance(v, dict)})


if __name__ == "__main__":
    main()
