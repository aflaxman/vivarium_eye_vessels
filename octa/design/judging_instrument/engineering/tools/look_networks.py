"""Inventory of the capillary designers' networks: columns, meta keys, field, layer files. Read only."""
import json, sys, time, resource
from pathlib import Path
import numpy as np
import interchange as ix

D = Path(sys.argv[1])
NETS = {
    "mesh": ["2001_fovea3", "57_fovea3", "2001_fovea6", "2001_temporal_superior3", "57_disc4p5"],
    "units": ["2001_fovea3mm", "57_fovea3mm", "2001_fovea6mm", "2001_temporalsuperior3mm", "57_disc4p5mm"],
    "growth": ["2001_fovea3", "57_fovea3", "2001_fovea6", "2001_temporal3", "57_disc4.5"],
    "standin": ["eye2001_3mm", "eye2003_3mm", "eye2001_6mm"],
}
for design, names in NETS.items():
    for name in names:
        prefix = D / design / ("networks" if design != "standin" else "") / name
        nodes, segments, meta = ix.load(prefix)
        print(f"== {design}/{name}: nodes {len(nodes)} cols {list(nodes.columns)} index {nodes.index.dtype} {nodes.index.min()}..{nodes.index.max()} unique {nodes.index.is_unique}")
        print(f"   segments {len(segments)} cols {list(segments.columns)}")
        print(f"   meta keys {list(meta)}")
        f = meta.get("field")
        print(f"   field {f}")
        for c in ("x", "y", "depth"):
            v = nodes[c].to_numpy()
            print(f"   node {c}: min {np.nanmin(v):.4f} max {np.nanmax(v):.4f} nan {int(np.isnan(v).sum())}")
        r = segments["radius"].to_numpy()
        print(f"   radius um: min {1e3*np.nanmin(r):.2f} median {1e3*np.nanmedian(r):.2f} max {1e3*np.nanmax(r):.2f} nan {int(np.isnan(r).sum())}")
        print(f"   kind {dict(zip(*np.unique(segments['kind'], return_counts=True)))} bed {dict(zip(*np.unique(segments['bed'], return_counts=True)))}")
        sp = segments["speed"].to_numpy(float)
        print(f"   speed mm/s: nan {int(np.isnan(sp).sum())} zero {int((sp==0).sum())} neg {int((sp<0).sum())} median {np.nanmedian(np.abs(sp)):.3f} p5 {np.nanpercentile(np.abs(sp),5):.3f} p95 {np.nanpercentile(np.abs(sp),95):.3f}")
        cap = segments["kind"].to_numpy() == 3
        print(f"   capillary radius um median {1e3*np.median(r[cap]):.2f} p5 {1e3*np.percentile(r[cap],5):.2f} p95 {1e3*np.percentile(r[cap],95):.2f}")
        a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
        missing = int((~np.isin(a, nodes.index)).sum() + (~np.isin(b, nodes.index)).sum())
        xa, ya = nodes["x"].reindex(a).to_numpy(), nodes["y"].reindex(a).to_numpy()
        xb, yb = nodes["x"].reindex(b).to_numpy(), nodes["y"].reindex(b).to_numpy()
        L = np.hypot(xa - xb, ya - yb)
        print(f"   segment ends missing from nodes {missing}; segment length um median {1e3*np.nanmedian(L):.1f} p95 {1e3*np.nanpercentile(L,95):.1f} max {1e3*np.nanmax(L):.1f}; zero-length {int((L==0).sum())}")
        if f:
            cx, cy = f["centre"]; side = f["side"]
            print(f"   extent beyond field: x {cx - side/2 - np.nanmin(np.minimum(xa,xb)):.3f} / {np.nanmax(np.maximum(xa,xb)) - cx - side/2:.3f} mm, y {cy - side/2 - np.nanmin(np.minimum(ya,yb)):.3f} / {np.nanmax(np.maximum(ya,yb)) - cy - side/2:.3f} mm")
        for k in ("avascular_zone_outline_deg_mm", "anat", "eye_side", "layers", "seed"):
            if k in meta:
                v = meta[k]
                print(f"   meta[{k}]: {str(v)[:160]}")
        lay = Path(str(prefix) + "_layers.npz")
        if lay.exists():
            z = np.load(lay, allow_pickle=False)
            print(f"   layers npz: " + "; ".join(f"{k} {z[k].shape} {z[k].dtype}" for k in z.files))
        del nodes, segments
