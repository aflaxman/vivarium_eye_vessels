"""What the superficial slab of a network holds by calibre and by role, in the ring of 0.5 to 1.4 mm:
projected length of the axes per area (mm/mm2). -> out/net_calibre.json"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainm as cmx

HERE = Path(__file__).resolve().parent.parent
EDGES = (0, 5, 6, 7, 8, 10, 12, 15, 20, 30, 1000)
out = {}
for design in ("lobules", "sprouts", "units"):
    for eye in (6001, 6002):
        net = f"{design}_{eye}_3"
        nodes, seg, meta, layers = cmx.load_net(net, HERE / "work" / "nets")
        a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
        xyz = nodes[["x", "y", "depth"]].to_numpy(float)
        mid = 0.5 * (xyz[a] + xyz[b])
        flat = np.linalg.norm(xyz[a, :2] - xyz[b, :2], axis=1)
        r = np.hypot(mid[:, 0], mid[:, 1])
        ring = (r >= 0.5) & (r <= 1.4)
        area = np.pi * (1.4**2 - 0.5**2)
        d_um = 2000.0 * seg["radius"].to_numpy(float)
        role = seg["role"].to_numpy()
        f = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_ipl_inl"].astype(float), bounds_error=False, fill_value=None)
        cut = f(mid[:, [1, 0]]) - 0.009
        g = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_opl_onl"].astype(float), bounds_error=False, fill_value=None)
        bottom = g(mid[:, [1, 0]]) + 0.009
        slabs = {"superficial": mid[:, 2] < cut, "deep": (mid[:, 2] >= cut) & (mid[:, 2] < bottom)}
        e = {}
        for slab, pick in slabs.items():
            by_d = {f"{lo}-{hi}": float(flat[ring & pick & (d_um >= lo) & (d_um < hi)].sum() / area) for lo, hi in zip(EDGES[:-1], EDGES[1:])}
            by_role = {meta["roles"][k]: [float(flat[ring & pick & (role == k)].sum() / area), float(np.median(d_um[ring & pick & (role == k)])) if (ring & pick & (role == k)).any() else None] for k in range(len(meta["roles"]))}
            e[slab] = {"by_diameter_um": by_d, "by_role (mm/mm2, median diameter um)": by_role}
        out[net] = e
        print(net)
        for slab in slabs:
            print("  ", slab, "by diameter:", {k: round(v, 2) for k, v in e[slab]["by_diameter_um"].items()})
            print("  ", slab, "by role:", {k: (round(v[0], 2), None if v[1] is None else round(v[1], 1)) for k, v in e[slab]["by_role (mm/mm2, median diameter um)"].items() if v[0] > 0.005})
(HERE / "out" / "net_calibre.json").write_text(json.dumps(out, indent=1))
