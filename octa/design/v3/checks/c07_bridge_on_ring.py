"""Does a capillary between beds stand on a node of a piece with the role of the ring? (review_builder E2)"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NET = Path(sys.argv[1])
for eye in (6001, 6002, 6003, 6006):
    prefix = NET / f"eye{eye}_3mm_fovea"
    seg = pd.read_parquet(str(prefix) + "_segments.parquet")
    meta = json.loads(Path(str(prefix) + ".json").read_text())
    roles = meta.get("roles") or meta.get("role_names")
    if eye == 6001:
        print("columns", list(seg.columns))
        print("roles", roles)
    role = seg["role"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    names = {v: k for k, v in roles.items()} if isinstance(roles, dict) and not str(next(iter(roles))).isdigit() else None
    counts = np.bincount(role)
    print(eye, "pieces by role", counts.tolist())
    ring_role = 4
    ring_nodes = np.zeros(max(a.max(), b.max()) + 1, bool)
    ring_nodes[a[role == ring_role]] = True
    ring_nodes[b[role == ring_role]] = True
    for r in np.unique(role):
        if r == ring_role:
            continue
        on = (role == r) & (ring_nodes[a] | ring_nodes[b])
        print("   role", int(r), "pieces with an end on a node of a ring piece:", int(on.sum()), "beds", np.unique(seg["bed"].to_numpy()[on]).tolist())
