"""First look at the networks: tables, depth, radius, speed by kind and bed; layer files."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
D = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
sets = {
 "standin": ["standin/eye2001_3mm", "standin/eye2003_3mm", "standin/eye2001_6mm"],
 "mesh": ["mesh/networks/2001_fovea3", "mesh/networks/57_fovea3", "mesh/networks/2001_fovea6"],
 "units": ["units/networks/2001_fovea3mm", "units/networks/57_fovea3mm", "units/networks/2001_fovea6mm"],
 "growth": ["growth/networks/2001_fovea3", "growth/networks/57_fovea3", "growth/networks/2001_fovea6"],
}
pd.set_option("display.width", 250)
for name, prefixes in sets.items():
    for p in prefixes:
        prefix = D / p
        nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
        seg = pd.read_parquet(f"{prefix}_segments.parquet")
        meta = json.loads(Path(f"{prefix}.json").read_text())
        print("=" * 20, p, "nodes", len(nodes), "segments", len(seg))
        print(" node cols", list(nodes.columns), "seg cols", list(seg.columns))
        print(" meta keys", list(meta.keys()))
        print(" field", meta.get("field"), "seed", meta.get("seed"))
        za = nodes["depth"].reindex(seg["a"]).to_numpy(); zb = nodes["depth"].reindex(seg["b"]).to_numpy()
        xa = nodes["x"].reindex(seg["a"]).to_numpy(); xb = nodes["x"].reindex(seg["b"]).to_numpy()
        ya = nodes["y"].reindex(seg["a"]).to_numpy(); yb = nodes["y"].reindex(seg["b"]).to_numpy()
        L = np.sqrt((xa-xb)**2+(ya-yb)**2+(za-zb)**2)
        seg = seg.assign(zmid=(za+zb)/2*1000, L=L*1000, d=2000*seg["radius"])
        print(" x range", nodes.x.min(), nodes.x.max(), "y range", nodes.y.min(), nodes.y.max(), "nan nodes", int(nodes.isna().any(axis=1).sum()))
        g = seg.groupby(["kind", "bed"])
        t = g.agg(n=("d", "size"), d_min=("d", "min"), d_med=("d", "median"), d_max=("d", "max"), z_p05=("zmid", lambda v: np.percentile(v, 5)), z_med=("zmid", "median"), z_p95=("zmid", lambda v: np.percentile(v, 95)), L_med=("L", "median"), L_max=("L", "max"),
                  speed_nan=("speed", lambda v: float(np.mean(np.isnan(v)))), speed_med=("speed", lambda v: float(np.nanmedian(np.abs(v))) if np.isfinite(v).any() else np.nan), speed_zero=("speed", lambda v: float(np.mean(v == 0))))
        print(t.round(2).to_string())
        lay = Path(f"{prefix}_layers.npz")
        if lay.exists():
            z = np.load(lay, allow_pickle=False)
            print(" layers.npz:", {k: (z[k].shape, str(z[k].dtype)) for k in z.files})
