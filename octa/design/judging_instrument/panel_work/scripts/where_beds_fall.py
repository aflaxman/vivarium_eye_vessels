"""Experiment: under the device slab rules laid on each design's own layers, which slab gets each bed?

Length of vessel axis inside the 3 mm field, by bed, split at the slab surfaces (as the export prototype cuts)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_layers as dl

BED = {0: "NFL", 1: "SVP", 2: "ICP", 3: "DCP", 4: "connecting"}
rows = []
for design in dl.DESIGNS:
    for eye in dl.EYES:
        nodes, seg, meta = dl.load_network(design, eye)
        lay = dl.DesignLayers(design, eye)
        xa, ya, za = (nodes[c].reindex(seg["a"]).to_numpy() for c in ("x", "y", "depth"))
        xb, yb, zb = (nodes[c].reindex(seg["b"]).to_numpy() for c in ("x", "y", "depth"))
        inside = (np.abs((xa + xb) / 2) <= 1.5) & (np.abs((ya + yb) / 2) <= 1.5)
        length = np.sqrt((xa - xb) ** 2 + (ya - yb) ** 2 + (za - zb) ** 2)
        bed = seg["bed"].to_numpy()
        kind = seg["kind"].to_numpy()
        gx, gy = np.meshgrid(np.linspace(-1.5, 1.5, 151), np.linspace(-1.5, 1.5, 151))
        for device in ("triton", "zeiss"):
            top, mid, bot = lay.slab_surfaces(device, gx, gy)
            r = np.hypot(gx, gy)
            ring = (r > 0.8) & (r < 1.4)
            print(f"{design} {eye} {device}: surface between the slabs: at the fovea {1000 * mid[75, 75]:.0f} um, parafovea (0.8 to 1.4 mm) {1000 * mid[ring].mean():.0f} um ({1000 * mid[ring].min():.0f} to {1000 * mid[ring].max():.0f}); bottom of the deep slab {1000 * bot[ring].mean():.0f} um ({1000 * bot[ring].min():.0f} to {1000 * bot[ring].max():.0f})")
            # share of each segment's axis in each slab, by relative depth of its two ends
            n = 9
            share = np.zeros((4, len(seg)))  # above, superficial, deep, below
            for t in (np.arange(n) + 0.5) / n:
                x, y, z = xa + t * (xb - xa), ya + t * (yb - ya), za + t * (zb - za)
                tp, md, bt = lay.slab_surfaces(device, x, y)
                which = np.where(z < tp, 0, np.where(z < md, 1, np.where(z < bt, 2, 3)))
                for k in range(4):
                    share[k] += (which == k) / n
            line = []
            for b in range(5):
                for label, pick in (("cap", kind == 3), ("large", kind != 3)):
                    m = inside & (bed == b) & pick
                    if m.sum() == 0:
                        continue
                    total = length[m].sum()
                    parts = [float((share[k][m] * length[m]).sum() / total) for k in range(4)]
                    line.append(f"   {BED[b]:10s} {label:5s} {total:7.1f} mm: above {parts[0]:.3f}  superficial {parts[1]:.3f}  deep {parts[2]:.3f}  below {parts[3]:.3f}")
                    rows.append((design, eye, device, b, label, total, *parts))
            print("\n".join(line))
