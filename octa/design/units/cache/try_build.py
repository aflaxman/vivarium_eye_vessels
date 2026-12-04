import time, sys
import numpy as np
import field as F
t = time.time()
out = F.build(2001, (0.0, 0.0), 3.0, 0.5)
net = out["net"]
print("seconds", time.time() - t, "nodes", net.count, "links", len(net.links["a"]))
import collections
from beds import ROLE_NAMES
role = net.links["role"]; bed = net.links["bed"]
L = np.hypot(net.x[net.links["a"]] - net.x[net.links["b"]], net.y[net.links["a"]] - net.y[net.links["b"]])
mx = 0.5 * (net.x[net.links["a"]] + net.x[net.links["b"]]); my = 0.5 * (net.y[net.links["a"]] + net.y[net.links["b"]])
ins = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5)
for r in range(11):
    for b in range(5):
        m = (role == r) & (bed == b)
        if m.any(): print(ROLE_NAMES[r], "bed", b, "links", m.sum(), "mm/mm2 in field", (L[m & ins].sum() / 9).round(2))
print("units", len(out["units"]), collections.Counter(u["pattern"] for u in out["units"] if u["vtype"] == 1), collections.Counter(u["pattern"] for u in out["units"] if u["vtype"] == 2))
print("rpc", out["rpc_count"], "crossings", len(out["crossings"]["x"]), "artery on top", out["crossings"]["artery_on_top"].mean())
