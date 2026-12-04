"""How much of the superficial bed the thinning probes of run_models.py keep (the cascade of blind ends takes more than the draw)."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_models as R
import pandas as pd, json
class S: pass
for net in ("lobules_6001_3", "sprouts_6001_3"):
    scene = S()
    scene.net = net
    scene.nodes, scene.segments, scene.meta, _ = R.cmx.load_net(net, R.NETS)
    arcs = R.rbc.arcs(scene.nodes, scene.segments)
    seg = scene.segments
    xyz = scene.nodes[["x", "y"]].to_numpy(float)
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mid = 0.5 * (xyz[a] + xyz[b]); flat = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    r = np.hypot(mid[:, 0], mid[:, 1]); ring = (r >= 0.5) & (r <= 1.4)
    roles = scene.meta["roles"]
    cap1 = np.isin(seg["role"].to_numpy(), [i for i, x in enumerate(roles) if x in R.CAPILLARY_ROLES]) & (seg["bed"].to_numpy() == 1)
    area = np.pi * (1.4**2 - 0.5**2)
    deep = np.isin(seg["role"].to_numpy(), [i for i, x in enumerate(roles) if x in R.CAPILLARY_ROLES]) & np.isin(seg["bed"].to_numpy(), (2, 3))
    for share in (0.9, 0.8):
        d = R.thinned(scene, arcs, share, beds=(2, 3))
        print(net, f"deep beds, draw keeps {share:.0%}: kept length in the ring {flat[ring & deep & d].sum() / flat[ring & deep].sum():.3f} ({flat[ring & deep & d].sum() / area:.1f} of {flat[ring & deep].sum() / area:.1f} mm/mm2)")
    for share in (0.6, 0.4):
        drawn = R.thinned(scene, arcs, share)
        print(net, f"draw keeps {share:.0%}: kept length of the superficial bed's capillaries in the ring {flat[ring & cap1 & drawn].sum() / flat[ring & cap1].sum():.3f} ({flat[ring & cap1 & drawn].sum() / area:.1f} of {flat[ring & cap1].sum() / area:.1f} mm/mm2)")
