import sys
import numpy as np
import interchange as ix
for name in sys.argv[1:]:
    n, s, m = ix.load(name)
    x, y = n["x"].to_numpy(), n["y"].to_numpy()
    pick = (s["bed"] == 3) & (s["kind"] == 3) & (s["role"] == 3)
    a, b = s["a"].to_numpy()[pick], s["b"].to_numpy()[pick]
    # chains: consecutive pieces share a node of degree 2
    deg = np.bincount(np.r_[a, b], minlength=len(x))
    nxt = {int(ai): int(bi) for ai, bi in zip(a, b)}
    turns, lens = [], []
    for ai, bi in zip(a, b):
        if deg[bi] == 2 and bi in nxt:
            ci = nxt[bi]
            v1 = np.array([x[bi] - x[ai], y[bi] - y[ai]]); v2 = np.array([x[ci] - x[bi], y[ci] - y[bi]])
            ang = np.arctan2(v1[0] * v2[1] - v1[1] * v2[0], v1 @ v2)
            turns.append(abs(ang)); lens.append(np.hypot(*v1))
    turns = np.degrees(np.array(turns)); lens = np.array(lens)
    print(name.split("/")[-1], "pieces", len(turns), "piece length um: median", round(1e3 * float(np.median(lens)), 2), "p5", round(1e3 * float(np.percentile(lens, 5)), 2),
          "| turn deg: mean", round(float(turns.mean()), 1), "p90", round(float(np.percentile(turns, 90)), 1), "over 30:", round(float((turns > 30).mean()), 3))
