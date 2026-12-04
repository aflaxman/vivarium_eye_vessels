import sys, time
import numpy as np
import twigs as T, eyes, flow as F
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
prefixes = {"lobules": base + "/round2/lobules/networks/6001_fovea3mm", "sprouts": base + "/round2/sprouts/networks/eye6001_3mm_fovea", "fitted": base + "/round2/fitted/networks/6001_fovea3mm"}
eye = eyes.node_table(6001)
name = sys.argv[1] if len(sys.argv) > 1 else "lobules"
net = T.load(prefixes[name])
plan = F.Plan(eye, net.meta)
print("scale mm3/s per mm2:", plan.scale, "| arterial tree pressure in the field (drawn rows) and venous:")
d20 = T.drawn_of(net, eye, 20.0)
rows = np.unique(d20.row)
va = plan.pressure[rows][d20.tree.vtype[rows] == 1]; vv = plan.pressure[rows][d20.tree.vtype[rows] == 2]
print("   arteries %.1f to %.1f (median %.1f) mmHg; veins %.1f to %.1f (median %.1f)" % (va.min(), va.max(), np.median(va), vv.min(), vv.max(), np.median(vv)))
t = time.time(); case = F.solve(net, d20, plan); print("solved in", round(time.time() - t, 1), "s", case.info)
inl = case.inlets
print(inl.describe().to_string())
seg = net.segments
cap = (seg.kind.to_numpy() == 3) & case.solved
x, y = net.nodes.x.to_numpy(), net.nodes.y.to_numpy()
mid_in = (np.abs(0.5 * (x[seg.a] + x[seg.b])) <= 1.5) & (np.abs(0.5 * (y[seg.a] + y[seg.b])) <= 1.5)
length = np.hypot(x[seg.a] - x[seg.b], y[seg.a] - y[seg.b])
for bed in (0, 1, 2, 3):
    pick = cap & mid_in & (seg.bed.to_numpy() == bed)
    v = case.speed[pick]; w = length[pick]
    mean = np.average(v, weights=w); sd = np.sqrt(np.average((v - mean) ** 2, weights=w))
    order = np.argsort(v); cw = np.cumsum(w[order]) / w.sum()
    print(f"bed {bed}: capillary pieces {int(pick.sum())}, speed mean {mean:.2f} mm/s, median {v[order][np.searchsorted(cw, 0.5)]:.2f}, SD/mean {sd / mean:.2f}, share of length below a tenth of the mean {w[v < 0.1 * mean].sum() / w.sum():.3f}, flow per capillary pL/s median {1e6 * np.median(np.abs(case.flow[pick])):.1f}")
print("pressure of solved nodes: min %.1f max %.1f" % (np.nanmin(case.pressure), np.nanmax(case.pressure)))
