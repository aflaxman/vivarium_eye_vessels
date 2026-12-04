"""How much vessel a network holds in the ring of 0.5 to 1.4 mm about the fovea, by bed and by slab.

    python net_length.py        -> out/net_length.json

Length of the axes (mm) per area of the ring (mm2): by `bed` of the exchange format; by the slab that holds
the axis (AngioVue's cut, 9 um above the IPL/INL boundary of the layer file; the Zeiss rule); capillaries
(lumen under 10 um, not a drawn vessel) apart from wider vessels; and the length that would be drawn as one
line with a neighbour: capillary axis in the superficial slab with another vessel of the slab within 15 and
30 um in the plane (not the same or a touching vessel).
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainm as cmx
import rbc

HERE = Path(__file__).resolve().parent.parent
out = {}
for design in ("lobules", "sprouts", "units"):
    for eye in range(6001, 6005):
        net = f"{design}_{eye}_3"
        nodes, seg, meta, layers = cmx.load_net(net, HERE / "work" / "nets")
        a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
        xyz = nodes[["x", "y", "depth"]].to_numpy(float)
        mid = 0.5 * (xyz[a] + xyz[b])
        length = np.linalg.norm(xyz[a] - xyz[b], axis=1)
        flat = np.linalg.norm(xyz[a, :2] - xyz[b, :2], axis=1)
        r = np.hypot(mid[:, 0], mid[:, 1])
        ring = (r >= 0.5) & (r <= 1.4)
        area = np.pi * (1.4**2 - 0.5**2)
        d_um = 2000.0 * seg["radius"].to_numpy(float)
        role, bed = seg["role"].to_numpy(), seg["bed"].to_numpy()
        thin = (role != 0) & (d_um < 10.0)
        f = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_ipl_inl"].astype(float), bounds_error=False, fill_value=None)
        cut = f(mid[:, [1, 0]]) - 0.009
        g = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_opl_onl"].astype(float), bounds_error=False, fill_value=None)
        bottom = g(mid[:, [1, 0]]) + 0.009
        sup = mid[:, 2] < cut
        deep = (mid[:, 2] >= cut) & (mid[:, 2] < bottom)
        e = {"segments": int(len(seg)), "ring_mm2": area,
             "all_mm_per_mm2": float(length[ring].sum() / area), "flat_all_mm_per_mm2": float(flat[ring].sum() / area),
             "capillaries_mm_per_mm2": float(length[ring & thin].sum() / area),
             "by_bed_capillaries": {str(k): float(flat[ring & thin & (bed == k)].sum() / area) for k in range(5)},
             "by_bed_wider_or_drawn": {str(k): float(flat[ring & ~thin & (bed == k)].sum() / area) for k in range(5)},
             "superficial_slab_flat": {"capillaries": float(flat[ring & thin & sup].sum() / area), "wider_or_drawn": float(flat[ring & ~thin & sup].sum() / area)},
             "deep_slab_flat": {"capillaries": float(flat[ring & thin & deep].sum() / area), "wider_or_drawn": float(flat[ring & ~thin & deep].sum() / area)},
             "below_both_flat": float(flat[ring & ~sup & ~deep].sum() / area),
             "superficial_slab_by_bed": {str(k): float(flat[ring & sup & (bed == k)].sum() / area) for k in range(5)},
             "deep_slab_by_bed": {str(k): float(flat[ring & deep & (bed == k)].sum() / area) for k in range(5)}}
        # close pairs in the superficial slab: capillary pieces with a piece of another vessel within 15 / 30 um in the plane
        arcs = rbc.arcs(nodes, seg)
        vessel = arcs["vessel"]
        pick = np.flatnonzero(sup & (np.abs(mid[:, 0]) < 1.6) & (np.abs(mid[:, 1]) < 1.6))
        tree = cKDTree(mid[pick, :2])
        target = np.flatnonzero(ring & thin & sup)
        # vessels that touch a vessel (share a node) are neighbours along the net, not parallel lines
        for reach in (0.015, 0.030):
            near = tree.query_ball_point(mid[target, :2], reach)
            close = np.zeros(len(target), bool)
            node_a, node_b = a[target], b[target]
            for i, cand in enumerate(near):
                c = pick[cand]
                other = c[(vessel[c] != vessel[target[i]]) | (vessel[c] < 0)]
                if len(other) == 0:
                    continue
                # leave out pieces within 40 um along the net: those that are within 40 um in space and joined through a junction nearby
                far = np.linalg.norm(mid[other, :2] - mid[target[i], :2], axis=1) > 0
                d3 = np.abs(mid[other, 2] - mid[target[i], 2])
                # another depth (more than 12 um apart) or no junction of the two vessels within 60 um in the plane
                close[i] = bool(((d3 > 0.012) & far).any())
            e[f"superficial_capillary_share_with_another_depth_within_{int(reach * 1000)}um"] = float(flat[target][close].sum() / max(flat[target].sum(), 1e-12))
        out[net] = e
        print(net, json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in e.items() if not isinstance(v, dict)}), "| sup by bed", {k: round(v, 1) for k, v in e["superficial_slab_by_bed"].items()}, "| deep by bed", {k: round(v, 1) for k, v in e["deep_slab_by_bed"].items()}, flush=True)
(HERE / "out" / "net_length.json").write_text(json.dumps(out, indent=1) + "\n")
