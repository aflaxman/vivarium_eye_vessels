"""Scratch: the nodes of the design mesh at which blood appears. Read with pandas from the designer's own files."""
import json, sys
import numpy as np, pandas as pd
from pathlib import Path
prefix = sys.argv[1]
nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet"); meta = json.loads(Path(f"{prefix}.json").read_text())
print("roles:", meta.get("roles"))
print("node columns", list(nodes.columns), "segment columns", list(seg.columns))
f = seg["flow"].to_numpy(); ok = np.isfinite(f)
net = pd.Series(0.0, index=nodes.index)
net = net.add(seg[ok].groupby("b")["flow"].sum(), fill_value=0).sub(seg[ok].groupby("a")["flow"].sum(), fill_value=0)   # inflow minus outflow
tree_nodes = set(seg.loc[seg.role == 0, "a"]) | set(seg.loc[seg.role == 0, "b"])
off = ~nodes.index.isin(list(tree_nodes))
half = meta["field"]["side"] / 2; cx, cy = meta["field"]["centre"]
inside = (np.abs(nodes.x - cx) < half) & (np.abs(nodes.y - cy) < half)
src = off & inside.to_numpy() & (net.to_numpy() < -1e-9)
snk = off & inside.to_numpy() & (net.to_numpy() > 1e-9)
print("nodes off the drawn vessels in the field:", int((off & inside.to_numpy()).sum()), "with blood appearing:", int(src.sum()), "sum pL/s", round(-1e6 * net.to_numpy()[src].sum(), 1), "; with blood vanishing:", int(snk.sum()))
ids = nodes.index[src]
deg = pd.concat([seg.a, seg.b]).value_counts()
print("degree of those nodes:", deg.reindex(ids).value_counts().to_dict())
roles = meta.get("roles")
name = (lambda r: roles[str(r)] if isinstance(roles, dict) else roles[r]) if roles else (lambda r: r)
combos = {}
for n in ids:
    s = seg[(seg.a == n) | (seg.b == n)]
    key = tuple(sorted(f"{name(r)}/bed{b}" for r, b in zip(s.role, s.bed)))
    combos[key] = combos.get(key, 0) + 1
for key, c in sorted(combos.items(), key=lambda kv: -kv[1])[:8]:
    print("  ", c, key)
n = ids[0]
s = seg[(seg.a == n) | (seg.b == n)]
print("example node", n, nodes.loc[n].to_dict())
print(s.assign(lumen_um=2000 * s.radius, flow_pl_s=1e6 * s.flow)[["a", "b", "lumen_um", "kind", "bed", "role", "flow_pl_s"]].to_string())
extra = [c for c in nodes.columns if c not in ("x", "y", "depth")]
print("extra node columns at the sources:", nodes.loc[ids, extra].describe().round(3).to_string() if extra else None)
print("flow keys of the description:", {k: (v if not isinstance(v, (list, dict)) else type(v).__name__) for k, v in meta.get("flow", {}).items()})
