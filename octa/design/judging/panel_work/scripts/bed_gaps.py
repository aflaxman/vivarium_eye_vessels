"""Can a surface separate the superficial complex (beds 0, 1) from the deep one (beds 2, 3)?

For each network: on a 20 um grid, the deepest lumen of beds 0 and 1 (axis + radius) and the
shallowest lumen of beds 2 and 3 (axis - radius); the gap between them where both exist, by
distance from the fovea; and the same with the wide vessels (lumen of 12 um or more) left out.
Also: sign and range of the speeds, lumens, and the connecting vessels.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

B = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design")
NETS = {
    "mesh2001": B / "mesh/networks/2001_fovea3",
    "mesh57": B / "mesh/networks/57_fovea3",
    "units2001": B / "units/networks/2001_fovea3mm",
    "units57": B / "units/networks/57_fovea3mm",
    "growth2001": B / "growth/networks/2001_fovea3",
    "growth57": B / "growth/networks/57_fovea3",
    "standin2001": B / "standin/eye2001_3mm",
    "standin2003": B / "standin/eye2003_3mm",
}
CELL = 0.02
HALF = 1.9


def samples(nodes, seg):
    """Three points per segment (ends and middle): x, y (mm), z (um), radius (um)."""
    xa, ya, za = (nodes[c].reindex(seg["a"]).to_numpy(float) for c in ("x", "y", "depth"))
    xb, yb, zb = (nodes[c].reindex(seg["b"]).to_numpy(float) for c in ("x", "y", "depth"))
    r = 1000.0 * seg["radius"].to_numpy(float)
    length = np.sqrt((xa - xb) ** 2 + (ya - yb) ** 2 + (za - zb) ** 2)
    out = []
    for t in (0.0, 0.5, 1.0):
        out.append((xa + t * (xb - xa), ya + t * (yb - ya), 1000.0 * (za + t * (zb - za)), r))
    x, y, z, r = (np.concatenate(v) for v in zip(*out))
    return x, y, z, r, length


def grid_extreme(x, y, value, how):
    n = int(round(2 * HALF / CELL))
    i = np.floor((y + HALF) / CELL).astype(int)
    j = np.floor((x + HALF) / CELL).astype(int)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    flat = i[ok] * n + j[ok]
    out = np.full(n * n, np.nan)
    if how == "max":
        np.maximum.at(out, flat, value[ok]) if False else None
        order = np.argsort(value[ok])
        out[flat[order]] = value[ok][order]  # the last written is the largest
    else:
        order = np.argsort(-value[ok])
        out[flat[order]] = value[ok][order]
    return out.reshape(n, n)


for name, prefix in NETS.items():
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    print("=====", name, "segments", len(seg))
    speed = seg["speed"].to_numpy(float)
    flow = seg["flow"].to_numpy(float)
    print(f"  speed: nan {np.isnan(speed).mean():.3f} negative {np.nanmean(speed < 0) if not np.isnan(speed).all() else float('nan'):.3f} zero {np.nanmean(speed == 0) if not np.isnan(speed).all() else float('nan'):.4f}"
          + ("" if np.isnan(speed).all() else f" min {np.nanmin(speed):.4f} median {np.nanmedian(speed):.3f} p99 {np.nanpercentile(speed, 99):.2f} max {np.nanmax(speed):.1f}; flow negative {np.nanmean(flow < 0):.3f}"))
    outline = np.array(meta["avascular_zone_outline_deg_mm"], float)
    print(f"  zone outline: {len(outline)} points, radius min {outline[:,1].min():.3f} mean {outline[:,1].mean():.3f} max {outline[:,1].max():.3f} mm")
    x, y, z, r, length = samples(nodes, seg)
    bed = np.tile(seg["bed"].to_numpy(int), 3)
    kind = np.tile(seg["kind"].to_numpy(int), 3)
    wide = r >= 6.0
    upper = (bed <= 1)
    lower = (bed == 2) | (bed == 3)
    n = int(round(2 * HALF / CELL))
    centres = -HALF + (np.arange(n) + 0.5) * CELL
    ecc = np.hypot(*np.meshgrid(centres, centres))
    inside = (np.abs(np.meshgrid(centres, centres)[0]) < 1.5) & (np.abs(np.meshgrid(centres, centres)[1]) < 1.5)
    for label, up in (("all vessels of beds 0, 1", upper), ("beds 0, 1 without lumens >= 12 um", upper & ~wide)):
        zu = grid_extreme(x[up], y[up], (z + r)[up], "max")
        zl = grid_extreme(x[lower], y[lower], (z - r)[lower], "min")
        gap = zl - zu
        both = np.isfinite(gap) & inside
        print(f"  {label}: cells with both {both.sum()} of {inside.sum()}; gap um p1 {np.percentile(gap[both],1):.1f} p5 {np.percentile(gap[both],5):.1f} p25 {np.percentile(gap[both],25):.1f} median {np.median(gap[both]):.1f}; share gap<0 {np.mean(gap[both]<0):.4f} gap<10 {np.mean(gap[both]<10):.4f} gap<20 {np.mean(gap[both]<20):.4f}")
        for lo, hi in ((0.0, 0.5), (0.5, 0.8), (0.8, 1.2), (1.2, 2.2)):
            ring = both & (ecc >= lo) & (ecc < hi)
            if ring.sum():
                print(f"     ecc {lo}-{hi} mm: cells {ring.sum():5d} zU median {np.median(zu[ring]):6.1f} zL median {np.median(zl[ring]):6.1f} gap median {np.median(gap[ring]):6.1f} p5 {np.percentile(gap[ring],5):6.1f} <0: {np.mean(gap[ring]<0):.3f} <20: {np.mean(gap[ring]<20):.3f}")
    # the deep complex: where is its bottom, and bed 2 against bed 3
    b2, b3 = bed == 2, bed == 3
    z2 = grid_extreme(x[b2], y[b2], (z + r)[b2], "max")
    z3 = grid_extreme(x[b3], y[b3], (z - r)[b3], "min")
    gap23 = z3 - z2
    both = np.isfinite(gap23) & inside
    print(f"  bed 2 bottom to bed 3 top: cells {both.sum()} gap p5 {np.percentile(gap23[both],5):.1f} median {np.median(gap23[both]):.1f} <0: {np.mean(gap23[both]<0):.4f} <10: {np.mean(gap23[both]<10):.4f}")
    bottom = (z + r)[lower]
    print(f"  bottom of beds 2, 3: p50 {np.percentile(bottom,50):.1f} p99 {np.percentile(bottom,99):.1f} max {bottom.max():.1f}; share deeper than 181.2 um {np.mean(bottom>181.2):.5f}, than 200 um {np.mean(bottom>200):.5f}")
    c = seg[seg["bed"] == 4]
    if len(c):
        za = 1000 * nodes["depth"].reindex(c["a"]).to_numpy(); zb = 1000 * nodes["depth"].reindex(c["b"]).to_numpy()
        print(f"  bed 4: {len(c)} segments, kinds {dict(c['kind'].value_counts())}, depth of ends p5 {np.percentile(np.r_[za,zb],5):.0f} median {np.median(np.r_[za,zb]):.0f} p95 {np.percentile(np.r_[za,zb],95):.0f}, lumen um median {2000*c['radius'].median():.1f} max {2000*c['radius'].max():.1f}")
    if "role" in seg:
        roles = meta.get("roles")
        print("  roles:", roles if not isinstance(roles, dict) or len(str(roles)) < 600 else list(roles)[:20])
