"""Every end of a drawn vessel (kept or stem) in the field and what goes on from it.
   python ends_list.py NET.pkl"""
import pickle, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
import numpy as np
nodes, seg, meta, grid = pickle.load(open(sys.argv[1], "rb"))
xy = nodes[["x", "y"]].to_numpy()
d = seg[seg.role.isin((0, 1))]; t = seg[seg.role.isin((2, 3))]
n = len(nodes)
deg = np.bincount(np.r_[d.a, d.b], minlength=n)
ends = np.flatnonzero(deg == 1)
inside = (np.abs(xy[ends]) < 1.5).all(axis=1)
ends = ends[inside]
da, db, dr, dro = d.a.to_numpy(), d.b.to_numpy(), 2000 * d.radius.to_numpy(), d.role.to_numpy()
ta, tb, tr = t.a.to_numpy(), t.b.to_numpy(), 2000 * t.radius.to_numpy()
print("end at pixel (x, y), role of the last piece, its lumen; lumens of the branches there")
rows = []
for e in ends:
    k = np.flatnonzero((da == e) | (db == e))[0]
    b = np.flatnonzero((ta == e) | (tb == e))
    rows.append((dr[k], int(dro[k]), (xy[e, 0] + 1.5) * 100, (1.5 - xy[e, 1]) * 100, int(d.kind.to_numpy()[k]), np.round(np.sort(tr[b])[::-1], 1).tolist()))
rows.sort(key=lambda r: -r[0])
for r in rows[:45]:
    print(f"{r[2]:6.0f}{r[3]:6.0f}  {'AV'[r[4] - 1]} role {r[1]}  {r[0]:5.1f} um  ->  {r[5]}")
v = np.array([r[0] for r in rows]); first = np.array([r[5][0] if r[5] else 0 for r in rows])
print(len(rows), "ends;", (v > 13).sum(), "wider than 13 um;", ((v > 13) & (first < 0.75 * v)).sum(), "of them with no branch of three quarters of that")
