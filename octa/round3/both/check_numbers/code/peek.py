import sys, json, numpy as np, pandas as pd
p = sys.argv[1]
n = pd.read_parquet(p + "_nodes.parquet"); s = pd.read_parquet(p + "_segments.parquet")
print(n.dtypes.to_dict()); print(s.dtypes.to_dict()); print(len(n), len(s))
print(n.head(3)); print(s.head(3))
meta = json.load(open(p + ".json"))
print(list(meta.keys()))
print("field", meta["field"], "built", meta.get("built"))
print("anat", {k: (v if not isinstance(v, dict) else "...") for k, v in meta["anat"].items()})
print("zone outline pts", len(meta["avascular_zone_outline_mm"]))
print("roles", meta.get("roles") or meta.get("description", {}).get("roles"))
for c in ("kind", "bed", "role"):
    print(c, s[c].value_counts().sort_index().to_dict())
print(pd.crosstab(s["role"], s["bed"]))
print("radius um by role", (2000 * s.groupby("role")["radius"].median()).round(2).to_dict())
print("tree_segment>=0 by role", s.assign(t=s["tree_segment"] >= 0).groupby("role")["t"].mean().to_dict())
L = np.load(p + "_layers.npz"); print({k: L[k].shape for k in L.files})
print("growth keys", list(meta["growth"].keys())); print(json.dumps(meta["growth"]["wiring"], default=str)[:1500])
