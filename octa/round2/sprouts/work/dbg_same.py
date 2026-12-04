import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "proto")
import same_tissue as ST
small, large = sys.argv[1], sys.argv[2]
ns, ss = pd.read_parquet(f"{small}_nodes.parquet"), pd.read_parquet(f"{small}_segments.parquet")
nl, sl = pd.read_parquet(f"{large}_nodes.parquet"), pd.read_parquet(f"{large}_segments.parquet")
ks, mx, my = ST.keys(ns, ss); kl, _, _ = ST.keys(nl, sl)
tl = pd.DataFrame(kl).assign(row=np.arange(len(kl))).drop_duplicates(subset=list(range(6)))
j = pd.DataFrame(ks).assign(row_s=np.arange(len(ks))).merge(tl, on=list(range(6)), how="left")
found = ~j["row"].isna().to_numpy()
rs = np.flatnonzero(found); rl = j["row"].to_numpy()[rs].astype(int)
dr = np.abs(ss["radius"].to_numpy()[rs] - sl["radius"].to_numpy()[rl]) > 1e-12
print("other radius by bed/role (small):"); print(ss.iloc[rs[dr]].groupby(["bed", "role"]).size())
dk = ss["kind"].to_numpy()[rs] != sl["kind"].to_numpy()[rl]
print("other kind by bed/role:"); print(ss.iloc[rs[dk]].groupby(["bed", "role"]).size())
d = rs[dr]
edge = 1.9 - np.maximum(np.abs(mx[d]), np.abs(my[d]))
print("distance inside the saved edge of radius differences:", np.sort(edge).round(2))
print("radius small/large:", np.c_[2e3 * ss["radius"].to_numpy()[rs[dr]], 2e3 * sl["radius"].to_numpy()[rl[dr]]][:10].round(2))
