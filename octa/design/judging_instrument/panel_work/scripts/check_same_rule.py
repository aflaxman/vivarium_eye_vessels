"""Check: do both prototypes get the same slab surfaces, and does the flattening of depths for the export
prototype put every piece of vessel into the slab that the surfaces say? (python -B check_same_rule.py)

1. The surfaces the physics prototype computes from the rules handed to it (its own slab_bounds on PanelLayers)
   against design_layers.slab_surfaces, on the A-scan grid: largest difference in um.
2. For the export prototype: slab of every segment by its flattened mid-depth (as the prototype decides) against
   the slab by its true mid-depth and the surfaces at its middle: share of vessel length that differs.
"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "physics"))
import design_layers as dl
import octa_instrument as oi
import render_physics as rp

FLAT_MIDDLE, FLAT_BOTTOM = 0.100, 0.200
def flattened(depth, middle, bottom):
    upper = FLAT_MIDDLE * depth / np.maximum(middle, 1e-6)
    lower = FLAT_MIDDLE + (FLAT_BOTTOM - FLAT_MIDDLE) * (depth - middle) / np.maximum(bottom - middle, 1e-6)
    return np.where(depth < middle, upper, np.where(depth < bottom, lower, FLAT_BOTTOM + (depth - bottom)))

for design in dl.DESIGNS:
    for eye in dl.EYES:
        lay = dl.DesignLayers(design, eye)
        panel = rp.PanelLayers(lay, 3.0)
        nodes, seg, meta = dl.load_network(design, eye)
        x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
        ia, ib = nodes.index.get_indexer(seg["a"]), nodes.index.get_indexer(seg["b"])
        length = np.sqrt((x[ia] - x[ib]) ** 2 + (y[ia] - y[ib]) ** 2 + (z[ia] - z[ib]) ** 2)
        inside = (np.abs((x[ia] + x[ib]) / 2) <= 1.5) & (np.abs((y[ia] + y[ib]) / 2) <= 1.5)
        for device, rule in (("triton", "triton"), ("plex", "zeiss")):
            pixels = oi.PRESETS[rp.PRESET[device]].a_scans
            axis = -1.5 + (np.arange(pixels) + 0.5) * 3.0 / pixels
            gx, gy = np.meshgrid(axis, axis[::-1])
            top, middle, bottom = lay.slab_surfaces(rule, gx, gy)
            worst = 0.0
            for slab, (lo, hi) in (("superficial", (top, middle)), ("deep_complex", (middle, bottom))):
                p_top, p_bottom = oi.slab_bounds(panel, rp.RULES[device][slab], gx, gy)
                worst = max(worst, float(np.abs(p_top - 1000 * lo).max()), float(np.abs(p_bottom - 1000 * hi).max()))
            # export: slab by flattened depth of the segment's middle against slab by true depth at its middle
            tn, mn, bn = lay.slab_surfaces(rule, x, y)
            flat = flattened(z, mn, bn)
            flat_mid = 0.5 * (flat[ia] + flat[ib])
            by_flat = np.digitize(flat_mid, (FLAT_MIDDLE, FLAT_BOTTOM))
            xm, ym, zm = (x[ia] + x[ib]) / 2, (y[ia] + y[ib]) / 2, (z[ia] + z[ib]) / 2
            tm, mm, bm = lay.slab_surfaces(rule, xm, ym)
            by_true = np.where(zm < mm, 0, np.where(zm < bm, 1, 2))
            crossing = (flat[ia] - FLAT_MIDDLE) * (flat[ib] - FLAT_MIDDLE) < 0  # these the prototype cuts in two; leave them out of the comparison
            m = inside & ~crossing
            differ = float((length[m] * (by_flat[m] != by_true[m])).sum() / length[m].sum())
            print(f"{design} {eye} {device}: physics surfaces minus the panel's: largest {worst:.4f} um; export: length in another slab than its true middle says {differ:.5f}; cut in two by the prototype {float(length[inside & crossing].sum() / length[inside].sum()):.4f} of the length; below the deep slab {float((length[inside] * (by_true[inside] == 2)).sum() / length[inside].sum()):.5f}")
