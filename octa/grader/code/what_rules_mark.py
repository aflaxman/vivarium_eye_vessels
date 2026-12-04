"""What the rules mark on the simulated pictures, read back in the terms of the network: by the lumen of the widest vessel
over a pixel (the renderer's calibre map, kept by the set maker), the share of the lumen pixels that a label covers. The truth
is used here for a table only; no label is changed by it.

    /opt/vev/bin/python -I -B what_rules_mark.py      -> out/what_the_rules_mark_by_lumen.json

Sets: g1_<pattern>_svc (thick, and thin within a pixel), g1_<pattern>_inner (large), every fourth picture.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g

EDGES = [4, 6, 8, 10, 12, 14, 16, 18, 20, 23, 27, 35, 200]
EIGHT = np.ones((3, 3), bool)


def calibre(pattern: str, seed: int, slab: str) -> np.ndarray:
    with np.load(g.KEPT / pattern / f"e{seed}__geometry.npz") as geo:
        if slab == "svc":
            c = geo["calibre_superficial_half_um"].astype(float) / 2.0
        else:
            c = np.maximum(geo["calibre_superficial_half_um"], geo["calibre_deep_half_um"]).astype(float) / 2.0
    return np.ascontiguousarray(c[:, ::-1]) if seed % 2 == 0 else c


out = {}
for pattern in ("units", "sprouts"):
    for slab, labels in (("svc", ("thick", "thin")), ("inner", ("large",))):
        name = f"g1_{pattern}_{slab}"
        ids = sorted(p.stem for p in (g.SETS / name / "images").glob("*.png"))[::4]
        rows = {label: np.zeros((len(EDGES) - 1, 2)) for label in labels}
        for sid in ids:
            cal = calibre(pattern, int(sid[1:5]), slab)
            for label in labels:
                mask = np.asarray(Image.open(g.SETS / name / "labels" / label / f"{sid}.png")) > 127
                if label == "thin":
                    mask = ndi.binary_dilation(mask, structure=EIGHT)
                for i, (lo, hi) in enumerate(zip(EDGES[:-1], EDGES[1:])):
                    pick = (cal >= lo) & (cal < hi)
                    rows[label][i] += (int((pick & mask).sum()), int(pick.sum()))
        out[name] = {}
        for label in labels:
            share = rows[label][:, 0] / np.maximum(rows[label][:, 1], 1)
            centres = np.array([0.5 * (lo + hi) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
            above = np.nonzero(share >= 0.5)[0]
            half = float(np.interp(0.5, share[: above[0] + 1], centres[: above[0] + 1])) if len(above) and above[0] > 0 else None
            out[name][label] = dict(pictures=len(ids), by_lumen_um=[dict(um_from=lo, um_to=hi, lumen_pixels_per_picture=float(n / len(ids)), covered_share=float(s))
                                                                    for lo, hi, n, s in zip(EDGES[:-1], EDGES[1:], rows[label][:, 1], share)], lumen_at_which_half_is_covered_um=half)
            print(name, label + (" (within a pixel)" if label == "thin" else ""), "half covered at", half, "um |", "  ".join(f"{lo}-{hi}: {s:.2f}" for lo, hi, s in zip(EDGES[:-1], EDGES[1:], share)))
(g.OUT / "what_the_rules_mark_by_lumen.json").write_text(json.dumps(out, indent=1))
