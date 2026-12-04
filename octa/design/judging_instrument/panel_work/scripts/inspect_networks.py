"""Look at the six 3 mm foveal networks and their layer files (read only)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
NETS = {
    ("mesh", 2001): D / "mesh/networks/2001_fovea3",
    ("mesh", 57): D / "mesh/networks/57_fovea3",
    ("units", 2001): D / "units/networks/2001_fovea3mm",
    ("units", 57): D / "units/networks/57_fovea3mm",
    ("growth", 2001): D / "growth/networks/2001_fovea3",
    ("growth", 57): D / "growth/networks/57_fovea3",
}

for (design, eye), prefix in NETS.items():
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    print("=" * 100)
    print(design, eye, prefix)
    print(" nodes", nodes.shape, list(nodes.columns), "index", nodes.index.dtype, nodes.index.min(), nodes.index.max())
    print(" segments", seg.shape, list(seg.columns))
    print(" x", float(nodes.x.min()), float(nodes.x.max()), "y", float(nodes.y.min()), float(nodes.y.max()), "depth", float(nodes.depth.min()), float(nodes.depth.max()))
    print(" nan nodes", int(nodes[["x", "y", "depth"]].isna().any(axis=1).sum()), "nan seg radius", int(seg.radius.isna().sum()))
    print(" meta keys", list(meta.keys()))
    print(" field", meta.get("field"), "seed", meta.get("seed"))
    for k, v in meta.items():
        if k in ("field", "seed"):
            continue
        s = json.dumps(v)
        print(f"   {k}: {s[:260]}")
    da = nodes.depth.reindex(seg.a).to_numpy()
    db = nodes.depth.reindex(seg.b).to_numpy()
    mid = 0.5 * (da + db) * 1000
    seg = seg.assign(mid_um=mid, diam_um=2000 * seg.radius)
    print(" by bed and kind: count, lumen diameter um (median, 5-95), mid depth um (5, 50, 95), speed (share finite, median mm/s)")
    for (bed, kind), g in seg.groupby(["bed", "kind"]):
        sp = g.speed.to_numpy(float) if "speed" in g else np.full(len(g), np.nan)
        fin = np.isfinite(sp)
        print(
            f"   bed {bed} kind {kind}: n {len(g):7d}  d {g.diam_um.median():6.2f} ({g.diam_um.quantile(0.05):5.2f}-{g.diam_um.quantile(0.95):6.2f})"
            f"  depth {g.mid_um.quantile(0.05):6.1f} {g.mid_um.median():6.1f} {g.mid_um.quantile(0.95):6.1f}"
            f"  speed finite {fin.mean():.2f} median {np.nanmedian(sp) if fin.any() else float('nan'):.2f} zero {float((sp == 0).mean()):.3f}"
        )
    lay = Path(f"{prefix}_layers.npz")
    if lay.exists():
        z = np.load(lay, allow_pickle=False)
        print(" layers file:", lay.name)
        for k in z.files:
            a = z[k]
            if a.ndim == 0 or a.size <= 12:
                print(f"   {k}: shape {a.shape} dtype {a.dtype} value {a.tolist()}")
            else:
                if a.dtype.kind in "fiu":
                    print(f"   {k}: shape {a.shape} dtype {a.dtype} min {np.nanmin(a):.4f} max {np.nanmax(a):.4f} mean {np.nanmean(a):.4f}")
                else:
                    print(f"   {k}: shape {a.shape} dtype {a.dtype} first {a.ravel()[:6].tolist()}")
    else:
        print(" no layers file")
