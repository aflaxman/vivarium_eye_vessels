import sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import octa_render as R
OCTA = Path(__file__).resolve().parents[4]
cached = R.load_network(OCTA / "design/judging_instrument/work/nets/units_2001_3")
raw = R.load_network(OCTA / "design/units/networks/2001_fovea3mm")
za, zb, stats = R.bed_code(raw.nodes, raw.segments)
print("stats", stats)
n = len(raw.segments)
zc = cached.nodes["depth"].to_numpy() * 1000.0
print("cached nodes", len(zc), "segments", len(cached.segments), "raw segments", n)
print("max abs diff a", np.abs(za - zc[:n]).max(), "b", np.abs(zb - zc[n:]).max())
# strands on the raw network
t = time.time(); s = R.strands(raw.segments, len(raw.nodes)); print("strands", round(time.time() - t, 2), "s", len(np.unique(s[s >= 0])), "of", (s >= 0).sum(), "capillary pieces; link column has", raw.segments.loc[raw.segments.kind == 3, "link"].nunique())
import pandas as pd
cap = raw.segments[raw.segments.kind == 3]
pieces = pd.Series(s[s >= 0]).value_counts()
print("pieces per strand: median", pieces.median(), "p90", pieces.quantile(0.9), "max", pieces.max())
# compare with the link column: how many strands does a link span and the reverse
tab = pd.DataFrame({"s": s[s >= 0], "link": cap["link"].to_numpy()})
print("links per strand (max)", tab.groupby("s")["link"].nunique().max(), "strands per link: mean", tab.groupby("link")["s"].nunique().mean(), "max", tab.groupby("link")["s"].nunique().max())
u = R.strand_hash(raw.nodes, raw.segments, s)
print("hash: mean", u[s >= 0].mean(), "share below 0.3 (pieces)", (u[s >= 0] < 0.3).mean(), "non-capillary all 1:", bool((u[s < 0] == 1).all()))
for prefix in ("round2/lobules/networks/6001_fovea3mm", "round2/sprouts/networks/eye6001_3mm_fovea", "round2/fitted/networks/6001_fovea3mm"):
    net = R.load_network(OCTA / prefix)
    za, zb, stats = R.bed_code(net.nodes, net.segments)
    s = R.strands(net.segments, len(net.nodes))
    cap = net.segments[net.segments.kind == 3]
    a, b = net.segments["a"].to_numpy(), net.segments["b"].to_numpy()
    x, y, z = (net.nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2) * 1000
    sl = pd.Series(length[s >= 0]).groupby(s[s >= 0]).sum()
    print(prefix, {k: round(v, 4) if isinstance(v, float) else v for k, v in stats.items()})
    print("   strands", len(sl), "length um median", round(sl.median(), 1), "mean", round(sl.mean(), 1), "p90", round(sl.quantile(0.9), 1), "max", round(sl.max(), 1), "| link column unique among capillaries", cap["link"].nunique(), "| piece length um median", round(float(np.median(length)), 2), "max", round(float(length.max()), 2))
    by_bed = pd.DataFrame({"s": s[s >= 0], "bed": cap["bed"].to_numpy(), "len": length[s >= 0]}).groupby("s").agg(bed=("bed", "first"), len=("len", "sum")).groupby("bed")["len"].agg(["count", "median", "mean"])
    print(by_bed.round(1).to_string())
