"""Check C27: the largest radius of the declared outline and of the inner edges of beds 2 and 3 (3.2, step 1, gives
0.35, 0.41, 0.41 mm and 0.48, 0.54, 0.56 mm for eyes 6001 to 6003), and the reach of the second wave (3.1; 6.2)."""
import os
import sys
from pathlib import Path

import numpy as np

import grow

grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import beds as B
import field as F
import layers as L
from plan import eye_plan

p = B.PARAMS
for seed in [int(s) for s in sys.argv[1:]]:
    plan = eye_plan(seed)
    eye = plan["traits"]
    ring = F.outline(eye, seed, 0.0, p["ring_spacing"], p["ring_wobble"])
    icp = F.outline(eye, seed, p["icp_from_um"], 0.040, p["ring_wobble"])
    dcp = F.outline(eye, seed, p["dcp_from_um"], 0.042, p["ring_wobble"])
    r = [np.hypot(*q.T) for q in (ring, icp, dcp)]
    chord = np.hypot(*(ring - np.roll(ring, 1, axis=0)).T).sum()
    print(f"eye {seed}: declared outline {len(ring)} points, radius {r[0].min():.3f} to {r[0].max():.3f} mm, perimeter {chord:.3f} mm ({max(24, int(round(chord / 0.01)))} nodes of the chain);"
          f" inner edge of bed 2: {len(icp)} points, {r[1].min():.3f} to {r[1].max():.3f}; of bed 3: {len(dcp)} points, {r[2].min():.3f} to {r[2].max():.3f} mm;"
          f" t_crit {eye['t_crit']:.1f} um, density {eye['density']:.3f}, lumen {eye['lumen_um']:.2f} um")
    print(f"      largest radius of the three + 0.75 = {max(q.max() for q in r) + 0.75:.3f} mm (the prototype's constant: 1.3); largest radius of the edge of bed 3 + ring_depth = {r[2].max() + 0.08:.3f} mm")
