import sys, json
import numpy as np, pandas as pd
for prefix in sys.argv[1:]:
    seg = pd.read_parquet(prefix + "_segments.parquet"); nodes = pd.read_parquet(prefix + "_nodes.parquet")
    meta = json.loads(open(prefix + ".json").read())
    print("==", prefix)
    print(" seg columns", list(seg.columns), "| node columns", list(nodes.columns))
    print(" meta keys", list(meta.keys()))
    print(" roles", meta.get("roles"), "| field", meta.get("field"))
    print(" eye", meta.get("anat", {}).get("eye"))
    d = 2000 * seg["radius"].to_numpy(float)
    if "role" in seg:
        t = pd.crosstab(seg["role"], [seg["kind"], seg["bed"]]); print(t.to_string())
        r0 = seg["role"].to_numpy() == 0
        print(" role 0 diameter quantiles", np.round(np.quantile(d[r0], [0, .05, .25, .5, .75, .95, 1]), 2), " kinds", np.unique(seg["kind"][r0], return_counts=True))
        print(" role!=0 diameter quantiles", np.round(np.quantile(d[~r0], [0, .05, .25, .5, .75, .95, 1]), 2), " kinds", np.unique(seg["kind"][~r0], return_counts=True))
    else:
        print(pd.crosstab(seg["kind"], seg["bed"]).to_string())
    large = seg["kind"].to_numpy() != 3
    print(" kind 1/2 diameter quantiles", np.round(np.quantile(d[large], [0, .05, .25, .5, .75, .95, 1]), 2))
