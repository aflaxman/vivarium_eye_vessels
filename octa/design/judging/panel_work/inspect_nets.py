import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

B = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
prefixes = {
    "mesh2001": B / "mesh/networks/2001_fovea3",
    "mesh57": B / "mesh/networks/57_fovea3",
    "units2001": B / "units/networks/2001_fovea3mm",
    "units57": B / "units/networks/57_fovea3mm",
    "growth2001": B / "growth/networks/2001_fovea3",
    "growth57": B / "growth/networks/57_fovea3",
    "standin2001": B / "standin/eye2001_3mm",
    "standin2003": B / "standin/eye2003_3mm",
}
for name, prefix in prefixes.items():
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    print("=====", name)
    print(" nodes", nodes.shape, list(nodes.columns), "index", nodes.index.name, nodes.index.dtype)
    print(" segs ", seg.shape, list(seg.columns))
    print(" x", nodes.x.min().round(3), nodes.x.max().round(3), "y", nodes.y.min().round(3), nodes.y.max().round(3), "depth", nodes.depth.min().round(4), nodes.depth.max().round(4))
    print(" meta keys", list(meta.keys()))
    print(" field", meta.get("field"))
    da = nodes["depth"].reindex(seg["a"]).to_numpy(); db = nodes["depth"].reindex(seg["b"]).to_numpy()
    mid = 1000 * (da + db) / 2
    seg = seg.assign(mid=mid, diam=2000 * seg["radius"])
    g = seg.groupby(["bed", "kind"]).agg(n=("mid", "size"), dmin=("mid", "min"), d5=("mid", lambda s: s.quantile(0.05)), dmed=("mid", "median"), d95=("mid", lambda s: s.quantile(0.95)), dmax=("mid", "max"), diam_med=("diam", "median"), diam_min=("diam", "min"), diam_max=("diam", "max"), speed_nan=("speed", lambda s: s.isna().mean()), speed_med=("speed", "median"))
    print(g.round(2).to_string())
    lay = Path(f"{prefix}_layers.npz")
    if lay.exists():
        z = np.load(lay, allow_pickle=True)
        print(" layers npz:", {k: (z[k].shape, str(z[k].dtype)) for k in z.files})
    else:
        print(" no layers npz")
