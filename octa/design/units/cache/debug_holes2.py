import numpy as np
import field as F, tissue as T
from beds import PARAMS, STREAMS
out = F.build(2001, (0.0, 0.0), 3.0, 0.5)
net = out["net"]
b = out["bed_nodes"]["icp"]
for hx, hy in ((0.262, -1.139), (-0.945, -0.858), (-0.613, 0.166)):
    d = np.hypot(b["xy"][:, 0] - hx, b["xy"][:, 1] - hy)
    print("hole", hx, hy, "mesh nodes within 60 um:", (d < 0.06).sum(), "within 100:", (d < 0.1).sum())
    cand, marks = T.candidates(2001, STREAMS["icp"], (hx - 0.1, hy - 0.1, hx + 0.1, hy + 0.1), 4.0 * PARAMS["points"]["icp"] * 1.25)
    dc = np.hypot(cand[:, 0] - hx, cand[:, 1] - hy)
    print("   candidates within 60 um", (dc < 0.06).sum(), "lowest marks there", np.sort(marks[dc < 0.06])[:5])
    # all nodes of the net near
    dn = np.hypot(net.x - hx, net.y - hy)
    la, lb = net.links["a"], net.links["b"]
    m = (net.links["bed"] == 2) & (dn[la] < 0.08)
    print("   icp links with an end within 80 um", m.sum(), "radii um", np.round(2e3 * net.links["radius"][m], 1)[:12])
