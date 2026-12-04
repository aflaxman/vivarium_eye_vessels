"""inside_drawn.py PREFIX: pieces of the bed (label 0, not drawn) whose axis lies nearer in space to the axis of a drawn piece
than the two radii: where they are, how wide the drawn vessel is, how far apart en face and in depth."""
import sys
import numpy as np
from scipy.spatial import cKDTree
import interchange as ix
from nfl import seg_seg
nodes, seg, meta = ix.load(sys.argv[1])
x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
role, bed, rad = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["radius"].to_numpy()
p0, p1 = np.column_stack([x[a], y[a], z[a]]), np.column_stack([x[b], y[b], z[b]])
mine = np.flatnonzero((bed == 0) & (role != 0))
drawn = np.flatnonzero(role == 0)
tree = cKDTree(0.5 * (p0 + p1)[drawn][:, :2])
out = []
for start in range(0, len(mine), 2000):
    part = mine[start:start + 2000]
    found = tree.query_ball_point(0.5 * (p0 + p1)[part][:, :2], 0.02 + float(rad[drawn].max()))
    cnt = np.fromiter((len(f) for f in found), np.int64, len(found))
    if cnt.sum() == 0:
        continue
    si = np.repeat(part, cnt)
    sj = drawn[np.concatenate([np.asarray(f, np.int64) for f in found if len(f)])]
    d3, s, t = seg_seg(p0[si], p1[si], p0[sj], p1[sj])
    hit = d3 < rad[si] + rad[sj]
    for i, j, d in zip(si[hit], sj[hit], d3[hit]):
        d2 = seg_seg(p0[[i]][:, :2], p1[[i]][:, :2], p0[[j]][:, :2], p1[[j]][:, :2])[0][0]
        out.append((round(float(0.5 * (x[a[i]] + x[b[i]])), 3), round(float(0.5 * (y[a[i]] + y[b[i]])), 3), round(2e3 * float(rad[j]), 1), round(1e3 * float(d), 1), round(1e3 * float(d2), 1),
                    round(1e3 * float(0.5 * (z[a[i]] + z[b[i]])), 1), round(1e3 * float(0.5 * (z[a[j]] + z[b[j]])), 1), int(a[i] in (a[j], b[j]) or b[i] in (a[j], b[j]))))
print(len(out), "pairs; (x, y, drawn lumen um, distance in space um, en face um, depth of the piece um, depth of the drawn piece um, share a node)")
seen = set()
for o in out:
    if (o[0], o[1]) not in seen:
        seen.add((o[0], o[1]))
        if len(seen) <= 14:
            print(o)
disc = np.asarray(meta["traits"]["disc"]); r = np.hypot(np.array([o[0] for o in out]) - disc[0], np.array([o[1] for o in out]) - disc[1]) / meta["traits"]["disc_radius"]
print("distance from the disc centre in disc radii: min, median, max", np.round(np.quantile(r, [0, 0.5, 1]), 2) if len(out) else None, "| pairs that share a node", sum(o[7] for o in out))
