"""What the delivered networks hold: columns, roles, meta keys (3 mm field of eye 2001)."""
import json
import sys

import numpy as np
import pandas as pd

D = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design"
P = {"mesh": f"{D}/mesh/networks/2001_fovea3", "units": f"{D}/units/networks/2001_fovea3mm", "growth": f"{D}/growth/networks/2001_fovea3"}
for name, prefix in P.items():
    n = pd.read_parquet(prefix + "_nodes.parquet")
    s = pd.read_parquet(prefix + "_segments.parquet")
    m = json.load(open(prefix + ".json"))
    print("=====", name, len(n), "nodes", len(s), "segments")
    print(" node cols:", {c: str(n[c].dtype) for c in n.columns})
    print(" seg cols:", {c: str(s[c].dtype) for c in s.columns})
    print(" meta keys:", list(m.keys()))
    for k in ("field", "roles", "role_names", "units_note", "flow", "format"):
        if k in m:
            print("  ", k, ":", json.dumps(m[k])[:600])
    if "role" in s:
        L = np.hypot(n.x.reindex(s.a).to_numpy() - n.x.reindex(s.b).to_numpy(), n.y.reindex(s.a).to_numpy() - n.y.reindex(s.b).to_numpy())
        g = s.assign(L=L).groupby(["role", "kind", "bed"]).agg(n=("L", "size"), mm=("L", "sum"), d_um=("radius", lambda r: 2000 * r.mean()), flow_nan=("flow", lambda f: f.isna().mean()))
        print(g.to_string())
    if "pressure" in n:
        print(" pressure: finite share", np.isfinite(n.pressure).mean(), "range", np.nanmin(n.pressure), np.nanmax(n.pressure))
