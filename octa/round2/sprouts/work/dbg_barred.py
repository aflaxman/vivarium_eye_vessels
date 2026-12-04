import numpy as np
import sprout as SP
import bedgrow as BG
orig = SP.grow
store = {}
def spy(key, box, fixed, seeds, axis, barrier, params=None, second=None):
    g = orig(key, box, fixed, seeds, axis, barrier, params, second)
    if "svp" not in store:
        store["svp"] = (g, seeds, fixed, barrier)
    return g
SP.grow = spy
import assemble as A
res = A.make(6001, (0.0, 0.0), 3.0, 0.4)
g, seeds, fixed, barrier = store["svp"]
ns = len(seeds["node"])
ended = g["ended"]
free0 = seeds["free"]
print("seed sprouts", ns, "with free>0:", int((free0 > 0).sum()))
print("ended==2 among place sprouts:", int((ended[:ns][free0 > 0] == 2).sum()), "among lattice:", int((ended[:ns][free0 == 0] == 2).sum()), "branches/second:", int((ended[ns:] == 2).sum()))
# where are the place sprouts' birth nodes in the barrier?
pl = np.flatnonzero(free0 > 0)
bx, by = fixed["x"][seeds["node"][pl]], fixed["y"][seeds["node"][pl]]
d, ox, oy = barrier(bx, by)
print("depth at birth: quantiles", np.quantile(d, [0, 0.1, 0.5, 0.9, 1]).round(2), "free steps", np.bincount(free0[pl]))
# follow where they end: last node of each sprout
own = g["own"]; order = g["order"]
last = np.full(g["sprouts"], -1)
np.maximum.at(last, own[own >= 0], order[own >= 0])
print("age at end of place sprouts that were barred:", np.bincount(np.maximum(last[pl][ended[pl] == 2], 0)))
for k in pl[ended[pl] == 2][:5]:
    mine = np.flatnonzero(own == k)
    xs, ys = g["x"][mine], g["y"][mine]
    dd, _, _ = barrier(xs, ys)
    print(" sprout", k, "free", free0[k], "path depth", dd.round(2), "dist from birth um", (1e3 * np.hypot(xs - fixed["x"][seeds["node"][k]], ys - fixed["y"][seeds["node"][k]])).round(0))
