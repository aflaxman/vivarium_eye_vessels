"""How much the growth design lowers its beds under wide vessels, and where its deepest nodes are."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
for eye in (2001, 57):
    prefix = D / f"growth/networks/{eye}_fovea3"
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    low = nodes["lowered"].to_numpy() * 1000
    inside = (nodes.x.abs() < 1.5) & (nodes.y.abs() < 1.5)
    print(eye, "nodes", len(nodes), "in field", int(inside.sum()), "lowered > 0:", int((low > 0).sum()), "> 5 um:", int((low > 5).sum()), "> 15.6 um:", int((low > 15.6).sum()), "> 30 um:", int((low > 30).sum()), "max %.1f um" % low.max())
    print("   quantiles of lowered among lowered nodes (um):", np.percentile(low[low > 0], [50, 90, 99]).round(1))
    d = nodes.depth.to_numpy() * 1000
    print("   node depth > 180 um:", int((d > 180).sum()), "> 200:", int((d > 200).sum()), "> 205:", int((d > 205).sum()), "max %.1f" % d.max())
    print("   anat keys", list(meta["anat"].keys()), "eye keys", list(meta["anat"]["eye"].keys()))
    print("   segment roles", meta["roles"])
    da = nodes.depth.reindex(seg.a).to_numpy(); db = nodes.depth.reindex(seg.b).to_numpy()
    la = nodes.lowered.reindex(seg.a).to_numpy(); lb = nodes.lowered.reindex(seg.b).to_numpy()
    mid = (da + db) / 2 * 1000; lmid = (la + lb) / 2 * 1000
    for bed in range(5):
        m = (seg.bed == bed).to_numpy()
        print(f"   bed {bed}: segments {m.sum()}, with lowered > 15.6 um at both ends' mean: {(lmid[m] > 15.6).sum()}, > 30: {(lmid[m] > 30).sum()}; depth max {mid[m].max():.0f}")
