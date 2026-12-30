"""How long the rings are in which ways of the deep bed end that come to no crown (docs/model.md, 12.15): of the cells of the
field proper outside the inner edge of the lines, those that lie on a ring themselves, and the rings by their number of cells."""
import pickle, sys
import numpy as np
sys.path.insert(0, "ways_final/scripts")
from kit import HOME, deep, downhill
for keep in ("b11_18", "b12_30"):
    b0 = pickle.load(open(f"{HOME}/out/{keep}.pkl", "rb"))
    seen, t2, t3 = {}, downhill._onto, downhill._gathered
    def h(onto, allowed, enough):
        out = t3(onto, allowed, enough); seen.update(onto=onto.copy(), count=out, enough=enough, shape=allowed.shape); return out
    downhill._gathered = h
    try: b, (given, bed) = deep(b0)
    finally: downhill._gathered = t3
    onto = seen["onto"].ravel(); n = len(onto); on = onto >= 0
    # the cells on a ring: take away cells to which nothing leads, again and again
    into = np.bincount(onto[on], minlength=n); left = np.ones(n, bool); front = np.flatnonzero(into == 0)
    while len(front):
        left[front] = False; to = onto[front]; to = to[to >= 0]
        np.subtract.at(into, to, 1); to = np.unique(to); front = to[(into[to] == 0) & left[to]]
    left &= on; cells = np.flatnonzero(left); name = np.full(n, -1); sizes = []
    for c in cells:
        if name[c] >= 0: continue
        k, m = c, 0
        while name[k] < 0: name[k] = len(sizes); k = onto[k]; m += 1
        sizes.append(m)
    sizes = np.array(sizes); area = b0.side ** 2 if hasattr(b0, "side") else float("nan")
    print(keep, "cells of the box", n, "| on a ring", len(cells), "| rings", len(sizes), "| cells of a ring: least", sizes.min(), "median", np.median(sizes), "most", sizes.max(),
          "| of 2 or 3 cells", int((sizes <= 3).sum()), "| of 12 or more", int((sizes >= 12).sum()), flush=True)
