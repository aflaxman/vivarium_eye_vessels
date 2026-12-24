"""blood.py BUILD ...: the blood of a build solved, and which nodes of the solve are out of balance by how much of what passes."""
import pickle
import sys

import numpy as np
from common import eye, plan_of

from vivarium_eye_vessels.retina import capillaries, interchange

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    seed, given = getattr(build, "of", (12, {"side_trees": 1, "side_tree_pull_um": 16.0, "line_lumen_along": 0.15, "line_lumen_tie": 0.7}))
    build.state, build.table = eye(seed)
    build.plan = plan_of(seed, given)
    build.with_flow = True
    np.seterr(all="raise")
    with np.errstate(all="ignore"):
        build = capillaries._flow(build)
    np.seterr(all="warn")
    nodes, segments, meta, _ = build.result
    print(name, "largest imbalance", meta["flow"]["largest_imbalance"], "unsolved", meta["flow"]["unsolved"])
    a, b, flow, role = (segments[k].to_numpy() for k in ("a", "b", "flow", "role"))
    made = np.isfinite(flow) & (role != 0)
    n = len(nodes)
    leaving = np.bincount(a[made], flow[made], n) - np.bincount(b[made], flow[made], n)
    through = np.bincount(a[made], np.abs(flow[made]), n) + np.bincount(b[made], np.abs(flow[made]), n)
    is_root = np.zeros(n, bool)
    is_root[[root["node"] for root in meta["flow"]["roots"]]] = True
    inner = (through > 1e-12) & ~is_root
    share = np.zeros(n)
    share[inner] = np.abs(leaving[inner]) / through[inner]
    x, y, d = (nodes[k].to_numpy() for k in ("x", "y", "depth"))
    long = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (d[a] - d[b]) ** 2)
    print("  nodes out by more than 1e-7, 1e-8, 1e-9, 1e-10 of what passes:", [int((share > t).sum()) for t in (1e-7, 1e-8, 1e-9, 1e-10)], "of", int(inner.sum()), "; shortest pieces um", np.round(1000 * np.sort(long[made])[:6], 5).tolist())
    p = nodes["pressure"].to_numpy()
    for node in np.argsort(-share)[:6].tolist():
        of = np.flatnonzero(((a == node) | (b == node)) & made)
        print(f"   node {node} out by {share[node]:.2e} of {through[node]:.2e} mm3/s at {p[node]:.3f} mmHg: pieces (role, um long, um wide, flow)", [(int(role[k]), round(1000 * float(long[k]), 5), round(2000 * float(segments['radius'].iloc[k]), 2), f"{flow[k]:.2e}") for k in of])
