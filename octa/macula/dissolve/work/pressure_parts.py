"""Where the pressure of a solve is used: along the stems, in the vessels between beds, in the capillaries.

    ../py.sh work/pressure_parts.py PREFIX FLOW.npz
Reads the judge's saved solve (case A). Dissipation = sum over pieces of flow x pressure drop; its share per
class of piece is the share of the pressure that the class uses, weighted by the blood that passes."""
import sys, json
import numpy as np, pandas as pd

prefix, npz = sys.argv[1], sys.argv[2]
seg = pd.read_parquet(f"{prefix}_segments.parquet"); nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); meta = json.load(open(f"{prefix}.json"))
z = np.load(npz)
s, q, p = z["segment"], z["flow"], z["pressure"]
a, b = seg["a"].to_numpy()[s], seg["b"].to_numpy()[s]
role, kind, bed, rad = (seg[k].to_numpy()[s] for k in ("role", "kind", "bed", "radius"))
names = meta["roles"]
dp = p[a] - p[b]
ok = np.isfinite(q) & np.isfinite(dp)
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
infield = (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5)
diss = np.where(ok, q * dp, 0.0)
tot = diss[infield].sum()
print("dissipation by role (share), field proper; length mm; median lumen um")
L = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (nodes['depth'].to_numpy()[a]-nodes['depth'].to_numpy()[b])**2)
for r in np.unique(role):
    m = infield & (role == r)
    print(f"  {names[r]:32s} {diss[m].sum()/tot:6.3f}   {L[m].sum():8.1f} mm   {np.median(2000*rad[m]):5.1f} um")
print("dissipation by bed (not stems):", {int(k): round(float(diss[infield & (bed == k) & (role != len(names)-1)].sum()/tot), 3) for k in np.unique(bed)})
stem = role == names.index("dissolving stem") if "dissolving stem" in names else np.zeros(len(role), bool)
if stem.any():
    for lo, hi in ((0, 8), (8, 10), (10, 12), (12, 15), (15, 20), (20, 30)):
        m = infield & stem & (2000 * rad >= lo) & (2000 * rad < hi)
        print(f"  stems of {lo}-{hi} um: share {diss[m].sum()/tot:.3f}, length {L[m].sum():.1f} mm, median |dp| per piece {np.median(np.abs(dp[m])) if m.any() else 0:.3f} mmHg")
    # pressure at the two ends of the stems: per arterial stem piece chain; take pressure at nodes touched by arterial stems
    art = stem & (kind == 1); ven = stem & (kind == 2)
    for name, m in (("arterial", art & infield), ("venous", ven & infield)):
        pn = np.r_[p[a[m]], p[b[m]]]
        print(f"  pressure at nodes of {name} stems mmHg: p5 {np.nanpercentile(pn,5):.1f} median {np.nanmedian(pn):.1f} p95 {np.nanpercentile(pn,95):.1f}")
cap = (kind == 3)
for k_, nm in ((1, "svp"), (2, "icp"), (3, "dcp"), (4, "between"), (0, "nfl")):
    m = infield & cap & (bed == k_)
    pn = np.r_[p[a[m]], p[b[m]]]
    if m.any():
        print(f"  pressure at capillary nodes of {nm}: p5 {np.nanpercentile(pn,5):.1f} median {np.nanmedian(pn):.1f} p95 {np.nanpercentile(pn,95):.1f}")
