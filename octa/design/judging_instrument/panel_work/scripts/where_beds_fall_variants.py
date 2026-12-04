"""Experiment: which surface between the two slabs keeps the intermediate bed above and the deep bed below, in all six networks?"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_layers as dl

VARIANTS = {
    "Zeiss 0.7 (RPE-110)": lambda lay, x, y: 0.7 * (lay.surface("rpe", x, y) - 0.110),
    "Zeiss 0.6 (RPE-110)": lambda lay, x, y: 0.6 * (lay.surface("rpe", x, y) - 0.110),
    "IPL/INL + 15.6 um": lambda lay, x, y: lay.surface("ipl_inl", x, y) + 0.0156,
    "middle of the INL": lambda lay, x, y: 0.5 * (lay.surface("ipl_inl", x, y) + lay.surface("inl_opl", x, y)),
}
print(f"{'network':14s} " + "  ".join(f"{name:>22s}" for name in VARIANTS) + "    (share of capillary length above the surface: ICP / DCP)")
for design in dl.DESIGNS:
    for eye in dl.EYES:
        nodes, seg, meta = dl.load_network(design, eye)
        lay = dl.DesignLayers(design, eye)
        xa, ya, za = (nodes[c].reindex(seg["a"]).to_numpy() for c in ("x", "y", "depth"))
        xb, yb, zb = (nodes[c].reindex(seg["b"]).to_numpy() for c in ("x", "y", "depth"))
        xm, ym, zm = (xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2
        inside = (np.abs(xm) <= 1.5) & (np.abs(ym) <= 1.5)
        length = np.sqrt((xa - xb) ** 2 + (ya - yb) ** 2 + (za - zb) ** 2)
        bed, kind = seg["bed"].to_numpy(), seg["kind"].to_numpy()
        cells = []
        for name, surface in VARIANTS.items():
            above = zm < surface(lay, xm, ym)
            parts = []
            for b in (2, 3):
                m = inside & (bed == b) & (kind == 3)
                parts.append(float((length[m] * above[m]).sum() / length[m].sum()))
            cells.append(f"{parts[0]:10.3f} /{parts[1]:9.3f}")
        # distance of the deep bed above the Zeiss surface
        m = inside & (bed == 3) & (kind == 3)
        gap = 1000 * (0.7 * (lay.surface("rpe", xm[m], ym[m]) - 0.110) - zm[m])
        print(f"{design + ' ' + str(eye):14s} " + "  ".join(cells) + f"    deep bed above the 0.7 surface by {np.median(gap):+.1f} um (5 to 95 %: {np.percentile(gap, 5):+.1f} to {np.percentile(gap, 95):+.1f})")
