import sys
import numpy as np, pandas as pd
sys.path.insert(0, "proto")
import same_tissue as ST
small = sys.argv[1]
ns, ss = pd.read_parquet(f"{small}_nodes.parquet"), pd.read_parquet(f"{small}_segments.parquet")
ks, mx, my = ST.keys(ns, ss)
df = pd.DataFrame(ks)
dup = df.duplicated(keep=False).to_numpy()
print("pieces that share both ends with another piece:", int(dup.sum()))
d = ss[dup].assign(mx=mx[dup], my=my[dup], k=[tuple(r) for r in ks[dup]])
d["len_um"] = 1e3 * np.hypot(ns["x"].to_numpy()[d["a"]] - ns["x"].to_numpy()[d["b"]], ns["y"].to_numpy()[d["a"]] - ns["y"].to_numpy()[d["b"]])
d["dz_um"] = 1e3 * (ns["depth"].to_numpy()[d["a"]] - ns["depth"].to_numpy()[d["b"]])
print(d.sort_values("k")[["a", "b", "radius", "kind", "bed", "role", "unit", "link", "mx", "my", "len_um", "dz_um"]].head(12).to_string())
print(d.groupby(["bed", "role"]).size())
