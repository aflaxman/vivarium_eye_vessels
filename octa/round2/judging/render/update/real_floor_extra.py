"""Two statistics of the floor between the capillaries that do not sit on whole grey levels, on the real
development pictures (numbers only) -> out/real_floor_extra.json.

    python -I -B real_floor_extra.py

The continuity colleague's grain of the floor is a robust SD of (picture - its 3 x 3 median) over the darker
half of the ring: a median of whole grey levels, which on the AngioVue's lattice of three grey levels takes
two or three values. Beside it, by the same residual in the same pixels (`floor_extra`, applied to real and
rendered pictures alike):
  absres_mean   mean of the absolute residual, over W
  absres_p90    its 90th percentile, over W (the bright and dark ends of the grain)
Sets: ROSE-1 training folders (restricted: numbers only), OCTAGON, AROMA graded Good; superficial and deep; the
ring of the continuity measures (pictures.regions). Nothing is drawn or written but the numbers.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.append(str(OCTA / "continuity" / "real" / "code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402

rd = pc.rd


def floor_extra(img: np.ndarray, region: np.ndarray, w: float) -> dict:
    """Mean and 90th percentile of |picture - its 3 x 3 median| over the darker half of the region, over W
    (the pixels and the residual of cont_measures.floor's grain)."""
    img = np.asarray(img, dtype=float)
    s = ndi.gaussian_filter(img, 0.5)
    rest = np.abs(img - ndi.median_filter(img, size=3, mode="nearest"))
    dark = region & (s <= np.median(s[region]))
    if not dark.any():
        return {}
    return {"absres_mean": float(rest[dark].mean() / w), "absres_p90": float(np.percentile(rest[dark], 90) / w)}


def summary(values: list) -> dict:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    return {"n": int(len(v)), "median": float(np.median(v)), "q25": float(np.percentile(v, 25)), "q75": float(np.percentile(v, 75)), "sd": float(v.std(ddof=1)), "robust_sd": float(1.4826 * np.median(np.abs(v - np.median(v))))}


def main() -> None:
    sets = {"angiovue_3mm": pc.rose1_training(), "triton_3mm": rd.scans("triton_3mm"), "plex_3mm": rd.scans("plex_3mm", quality=("Good",))}
    out: dict = {}
    start = time.time()
    for device, items in sets.items():
        rows: dict = {"superficial": [], "deep": []}
        for item in items:
            pictures = {slab: rd.read_grey(item["slabs"][slab]) for slab in ("superficial", "deep") if slab in item["slabs"]}
            reg = pc.regions(pictures["superficial"], item["um"], item["device"])
            for slab, img in pictures.items():
                w = cm.white(img)
                entry = floor_extra(img, reg["ring"], w)
                entry.update({k: v for k, v in cm.floor(img, reg["ring"], w, item["um"]).items() if k in ("floor_level", "floor_grain", "black_share", "specks_per_mm2_0.4")})
                rows[slab].append(entry)
        out[device] = {slab: {key: summary([r.get(key) for r in rs]) for key in ("absres_mean", "absres_p90", "floor_level", "floor_grain", "black_share", "specks_per_mm2_0.4")} for slab, rs in rows.items() if rs}
        print(device, len(items), "pictures,", round(time.time() - start), "s:", {slab: {k: round(v["median"], 4) for k, v in d.items()} for slab, d in out[device].items()}, flush=True)
    (HERE / "out" / "real_floor_extra.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
