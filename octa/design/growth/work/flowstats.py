"""Flow statistics of a network (parafoveal annulus 0.5 to 1.4 mm), per bed."""
import sys
import numpy as np, pandas as pd
import interchange as ix
prefix = sys.argv[1]
nodes, seg, meta = ix.load(prefix)
x, y, d, P = (nodes[k].to_numpy() for k in ("x", "y", "depth", "pressure"))
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
L = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (d[a]-d[b])**2)
mx, my = 0.5*(x[a]+x[b]), 0.5*(y[a]+y[b])
r = np.hypot(mx, my)
ann = (r > 0.5) & (r < 1.4)
seg = seg.assign(L=L, D=2000*seg["radius"], q=np.abs(seg["flow"])*1e6, P=0.5*(P[a]+P[b]))
area = np.pi*(1.4**2-0.5**2)
def wq(v, w, qs):
    o = np.argsort(v); c = np.cumsum(w[o]); return [float(v[o][np.searchsorted(c, q*c[-1])]) for q in qs]
for bed, name in ((1, "svp"), (2, "icp"), (3, "dcp"), (0, "nfl")):
    m = ann & (seg["bed"] == bed) & seg["role"].isin([2, 3, 4, 5]) & (seg["D"] < 8)
    s = seg[m]
    if len(s) == 0: continue
    w = s["L"].to_numpy(); v = s["speed"].to_numpy(); q = s["q"].to_numpy()
    mean = np.average(v, weights=w); sd = np.sqrt(np.average((v-mean)**2, weights=w))
    print(f"{name}: capillaries <8um {w.sum()/area:.1f} mm/mm2; speed mean {mean:.2f} mm/s, CV {sd/mean:.2f}, median {wq(v,w,[.5])[0]:.2f}; flow pL/s median {wq(q,w,[.5])[0]:.1f}, mean {np.average(q,weights=w):.1f}; below 0.1 mm/s {100*w[v<0.1].sum()/w.sum():.1f} %, below 0.5 pL/s {100*w[q<0.5].sum()/w.sum():.1f} %; pressure 5-50-95: {[round(t,1) for t in wq(s['P'].to_numpy(), w, [.05,.5,.95])]}")
allcap = seg[ann & seg["role"].isin([2,3,4,5,7]) & (seg["D"] < 8)]
w = allcap["L"].to_numpy(); v = allcap["speed"].to_numpy()
mean = np.average(v, weights=w); sd = np.sqrt(np.average((v-mean)**2, weights=w))
print(f"all capillaries: speed mean {mean:.2f}, CV {sd/mean:.2f}; flow mean {np.average(allcap['q'], weights=w):.1f} pL/s; total length {w.sum()/area:.1f} mm/mm2")
feed = seg[seg["role"].isin([1, 6])]
# feeders: pressure at the bed end against the tree pressure at the anchor
t = nodes["tree_node"].to_numpy()
fa, fb = feed["a"].to_numpy(), feed["b"].to_numpy()
first = t[fa] >= 0
print("feeding sprouts leaving the tree:", int(first.sum()), "; inflow per area of annulus nL/s/mm2:",
      round(float(feed["q"][first & (np.hypot(x[fa], y[fa]) > 0.5) & (np.hypot(x[fa], y[fa]) < 1.4)].sum())/area/1000, 2))
tree = seg[seg["role"] == 0]
ta = tree[tree["kind"] == 1]; tv = tree[tree["kind"] == 2]
print("tree pressure in annulus: arteries", [round(v,1) for v in np.percentile(ta["P"][ann[ta.index]], [5, 50, 95])], "veins", [round(v,1) for v in np.percentile(tv["P"][ann[tv.index]], [5, 50, 95])])
col = seg[(seg["role"] == 10) & ann]
print("collecting venules: flow pL/s median", round(float(col["q"].median()), 0), "speed median", round(float(col["speed"].median()), 2))
print(meta["notes"]["feeding"], meta["notes"]["wiring"]["draining_pathways"], meta["notes"]["wiring"]["collecting_venules"], "made beyond", meta.get("made_this_far_beyond_the_field_mm"))
