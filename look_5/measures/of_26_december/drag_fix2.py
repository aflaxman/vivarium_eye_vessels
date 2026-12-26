"""drag_fix2.py: corners where a wide vessel goes on as a thin one, and at the first row of a side branch: before the ironing, by the rule as it was, with wide vessels held, and with a clamp at the row where the wide one ends"""
import sys; sys.argv = ["x"]; sys.path[:0] = ["/dev/shm/look2"]
import pickle, glob, numpy as np
from drag_fix import *
def clamp(from_, parent, radius, stays, bend, widest):
    q = parts(from_, parent, radius, widest); at, m = q["at"], q["main"]; goes_on = (2e3 * radius[at] > widest) & (2e3 * radius[m[at]] <= widest)
    return solve(from_, parent, q, at, np.where(q["thin"] | goes_on, 1., 0.), bend, stays | q["W"], from_)
RULES["clamp"] = clamp
def ends(x, y, parent, radius, widest=32., within=3.):
    pl = np.column_stack([x, y]); q = parts(pl, parent, radius, widest); at, m, t = q["at"], q["main"], q["turns"]; near = np.hypot(x[at], y[at]) < within; g = near & (2e3 * radius[at] > widest) & (2e3 * radius[m[at]] <= widest)
    c = near & (2e3 * np.maximum(radius[at], radius[m[at]]) <= widest) & (2e3 * radius[at] > 16)
    r = at[g]; return np.array([g.sum(), (t[r] > 30).sum(), (t[r] > 60).sum(), (t[r] > 90).sum(), c.sum(), (t[at[c]] > 30).sum(), (t[at[c]] > 60).sum()])
if __name__ == "__main__":
    S = {k: np.zeros(7) for k in RULES}
    for f in sorted(glob.glob("/dev/shm/larger_f/keep/eye_*.pkl")):
        state, table, attrs = pickle.load(open(f, "rb")); table.attrs.update(attrs); seed = int(f.split("_")[-1][:-4]); layers = L.Layers(seed, state["anat"], state["params"], L.SIDE_TREE_LAYERS); tree = wiring._node_table(table); me = wiring._meander(table, layers, P); x0, y0 = me.moved(tree["x"], tree["y"])
        for k, rule in RULES.items():
            if rule is None: x, y = x0, y0
            else: wiring._balanced = rule; x, y = wiring._laid(me, tree, layers, P)
            S[k] += ends(x, y, tree["parent"], tree["radius"])
    print("places where a wide vessel goes on as a thin one; of them turning by more than 30, 60, 90; rows of thin vessels of 16 um and more, more than 30, 60")
    for k, v in S.items(): print(k.ljust(8), v.astype(int).tolist())
