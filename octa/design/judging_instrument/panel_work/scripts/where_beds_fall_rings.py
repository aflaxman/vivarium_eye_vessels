"""Experiment: with the Zeiss rule at 0.7 and at 0.6, how much of the deep bed lies in the deep slab at each distance from the fovea?"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_layers as dl

RINGS = ((0.0, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.1), (1.1, 2.2))
print("share of the deep bed's capillary length that lies BELOW the surface f x (RPE - 110 um), by distance from the fovea (mm); and of the intermediate bed (whole field)")
print(f"{'network':13s} {'f':>4s} " + " ".join(f"{a:.1f}-{b:.1f}" .rjust(9) for a, b in RINGS) + "   all   | ICP below | deep slab thick (um, parafovea)")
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
        r = np.hypot(xm, ym)
        opl = lay.surface("rpe", xm, ym) - 0.110
        for f in (0.7, 0.6):
            below = zm >= f * opl
            cells = []
            for a, b in RINGS:
                m = inside & (bed == 3) & (kind == 3) & (r >= a) & (r < b)
                cells.append(f"{(length[m] * below[m]).sum() / max(length[m].sum(), 1e-9):9.3f}" if m.any() else "        -")
            m = inside & (bed == 3) & (kind == 3)
            total = (length[m] * below[m]).sum() / length[m].sum()
            m2 = inside & (bed == 2) & (kind == 3)
            icp = (length[m2] * below[m2]).sum() / length[m2].sum()
            ring = inside & (r > 0.8) & (r < 1.4)
            print(f"{design + ' ' + str(eye):13s} {f:4.1f} " + " ".join(cells) + f" {total:6.3f} | {icp:9.4f} | {1000 * np.median((1 - f) * opl[ring]):.0f}")
