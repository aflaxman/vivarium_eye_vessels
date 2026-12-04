"""Are speeds signed? Share negative, zero, NaN; percentiles of |speed| for capillaries; flow sign."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
for p in ["mesh/networks/2001_fovea3", "units/networks/2001_fovea3mm", "growth/networks/2001_fovea3", "mesh/networks/57_fovea3", "units/networks/57_fovea3mm", "growth/networks/57_fovea3"]:
    seg = pd.read_parquet(D / f"{p}_segments.parquet")
    v = seg["speed"].to_numpy(float); f = seg["flow"].to_numpy(float)
    cap = seg["kind"].to_numpy() == 3
    q = np.nanpercentile(np.abs(v[cap]), [1, 5, 25, 50, 75, 95, 99])
    print(f"{p:32s} n={len(seg)} speed<0: {np.mean(v<0):.3f}  ==0: {np.mean(v==0):.4f}  nan: {np.mean(np.isnan(v)):.4f}  flow<0: {np.mean(f<0):.3f}  |v| cap pct 1,5,25,50,75,95,99: {np.round(q,3)}  cap mean {np.nanmean(np.abs(v[cap])):.3f}")
    print("     roles/extra columns:", [c for c in seg.columns if c not in ("a","b","radius","kind","bed","flow","speed")])
