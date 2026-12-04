import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit")
import interchange as ix
for prefix in sys.argv[1:]:
    print("=====", prefix)
    nodes, segments, meta = ix.load(prefix)
    print("nodes", nodes.shape, list(nodes.columns), nodes.index.dtype, nodes.index.min(), nodes.index.max(), "index is range:", bool((nodes.index.to_numpy() == np.arange(len(nodes))).all()))
    print(nodes.describe().T[["min", "max", "mean"]])
    print("segments", segments.shape, list(segments.columns))
    print(segments.dtypes.to_dict())
    for c in ("kind", "bed", "role"):
        if c in segments:
            print(c, segments[c].value_counts().sort_index().to_dict())
    print("radius um by kind: ", {k: [round(float(v), 2) for v in np.percentile(2000 * g["radius"], [0, 5, 50, 95, 100])] for k, g in segments.groupby("kind")})
    print("radius um by bed (diam): ", {k: [round(float(v), 2) for v in np.percentile(2000 * g["radius"], [0, 5, 50, 95, 100])] for k, g in segments.groupby("bed")})
    for c in ("speed", "flow"):
        if c in segments: print(c, "finite share", float(np.isfinite(segments[c]).mean()))
    for c in ("strand", "link", "tree_segment"):
        if c in segments: print(c, "n unique", segments[c].nunique(), "min", segments[c].min(), "max", segments[c].max(), "share -1", float((segments[c] == -1).mean()))
    print("meta keys", list(meta.keys()))
    for k, v in meta.items():
        s = json.dumps(v, default=float)
        print("  ", k, ":", s[:300] + (" ..." if len(s) > 300 else ""))
    try:
        L = np.load(prefix + "_layers.npz")
        print("layers", {k: (L[k].shape, float(np.nanmin(L[k])), float(np.nanmax(L[k]))) for k in L.files})
    except Exception as e:
        print("no layers", e)
