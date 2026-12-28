"""Where the ways of the deep bed end: of the cells of the field proper outside the inner edge of its lines, the share whose way
ends on a branch, goes round in a ring, or ends where nothing lies ahead of it. The kept builds are those of the readers of the code
(eye 11, 1.8 mm, and eye 12, 3 mm, both at the fovea); TREE says of which copy of the package the rule is."""
import pickle, sys
import numpy as np
sys.path.insert(0, "agents/check_seams/scripts")
from kit import HOME, deep, downhill
for keep in ("b11_18", "b12_30"):
    b0 = pickle.load(open(f"{HOME}/out/{keep}.pkl", "rb"))
    seen, t1, t2, t3 = {}, downhill.towards_the_feet, downhill._onto, downhill._gathered
    def f(*a):
        out = t1(*a); seen.update(side=a[0], first=a[1], shape=a[2], flow=out); return out
    def g(*a):
        out = t2(*a); seen["allowed"] = a[3]; return out
    def h(onto, allowed, enough):
        out = t3(onto, allowed, enough); seen.update(onto=onto.copy(), count=out, enough=enough); return out
    downhill.towards_the_feet, downhill._onto, downhill._gathered = f, g, h
    try: b, (given, bed) = deep(b0)
    finally: downhill.towards_the_feet, downhill._onto, downhill._gathered = t1, t2, t3
    side, (i0, j0), shape, flow = seen["side"], seen["first"], seen["shape"], seen["flow"]
    x, y = np.meshgrid(side * (np.arange(shape[0]) + i0 + .5), side * (np.arange(shape[1]) + j0 + .5), indexing="ij")
    inside = (np.abs(x - b.centre[0]) < 0.5 * b.side) & (np.abs(y - b.centre[1]) < 0.5 * b.side)
    k = np.zeros(shape, bool); k[inside] = given["outside"](x[inside], y[inside]) > 0; k &= seen["allowed"]
    onto = seen["onto"].ravel(); to = np.where(onto >= 0, onto, np.arange(len(onto)))
    for _ in range(26): to = to[to]
    stops, on = onto[to] < 0, flow.ends.ravel()[to]
    a = k.ravel(); line = a & (seen["count"].ravel() >= seen["enough"])
    print(keep, "cells", int(a.sum()), "| on a branch %.3f %%, in a ring %.3f %%, elsewhere %.3f %%" % tuple(100 * v[a].mean() for v in (stops & on, ~stops, stops & ~on)),
          "| of the cells of lines: elsewhere or in a ring %.3f %%" % (100 * (~(stops & on))[line].mean()), "| within one cell of a node", downhill._ENDS_WITHIN, flush=True)
