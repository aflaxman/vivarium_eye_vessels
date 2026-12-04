import sys, json
import numpy as np, pandas as pd
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
prefixes = {
 "lobules": base + "/round2/lobules/networks/6001_fovea3mm",
 "sprouts": base + "/round2/sprouts/networks/eye6001_3mm_fovea",
 "fitted": base + "/round2/fitted/networks/6001_fovea3mm",
}
for name, p in prefixes.items():
    n = pd.read_parquet(p + "_nodes.parquet"); s = pd.read_parquet(p + "_segments.parquet")
    m = json.load(open(p + ".json"))
    print("=====", name)
    print("nodes", n.shape, list(n.columns), n.index.name)
    print(n.head(3).to_string())
    print("segments", s.shape, list(s.columns))
    print(s.head(3).to_string())
    print("meta keys", list(m.keys()))
    for k in m:
        v = m[k]
        t = json.dumps(v)
        print("  ", k, ":", t[:300])
    for col in ("kind", "bed", "role"):
        if col in s:
            print(col, s[col].value_counts().sort_index().to_dict())
    if "role" in s:
        g = s.assign(d=2000*s.radius).groupby(["role","kind","bed"]).d.describe()
        print(g.to_string())
    z = np.load(p + "_layers.npz")
    print("layers", {k: z[k].shape for k in z.files})
