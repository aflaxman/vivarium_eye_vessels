"""Lumens through lumens, counted for the bed of the nerve fibre layer and its links apart from everything else.

    through.py PREFIX OUT.json

Mine (the builder's), by the judge's definition (r2wiring.crossings_without_a_junction): two pieces that cross en face
(a proper intersection in the plane) without a node in common, at one depth when the distance of their centres in
depth at the crossing is less than the sum of their radii; counted in the field proper. Classes: bed 0 (label 0, not
drawn), link (the role "capillary between the nerve fibre bed and the superficial bed"), superficial, intermediate,
deep, other vessel between beds, drawn artery, drawn vein. And, by a second definition of my own: pieces of bed 0 or
of a link whose axis comes nearer in space than the sum of the two radii to the axis of a piece of another vessel that
is not within three pieces along the graph (two lumens in one place without crossing en face)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "proto"))
import crossings as CR
import interchange as ix
from nfl import seg_seg

prefix, out = sys.argv[1], sys.argv[2]
nodes, seg, meta = ix.load(prefix)
(cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
half = side / 2
x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
role, bed, kind, rad = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["kind"].to_numpy(), seg["radius"].to_numpy()
names = meta.get("roles", [])
link_role = [i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n]
cls = np.where(role == 0, np.where(kind == 1, 6, 7), np.where(np.isin(role, link_role), 1, np.where(bed == 0, 0, np.where(bed == 4, 5, bed + 1))))
CL = ["bed 0", "link", "superficial", "intermediate", "deep", "other vessel between beds", "drawn artery", "drawn vein"]
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
near_field = (np.abs(mx - cx) <= half + 0.05) & (np.abs(my - cy) <= half + 0.05)
mine = np.flatnonzero(near_field & (cls <= 1))
rest = np.flatnonzero(near_field)
res = {"field": meta["field"], "crossings_en_face_without_a_node_in_common": {}, "at_one_depth": {}}
if len(mine):
    ia, ib, t, u, px, py = CR.cross_points(x[a[mine]], y[a[mine]], x[b[mine]], y[b[mine]], x[a[rest]], y[a[rest]], x[b[rest]], y[b[rest]])
    si, sj = mine[ia], rest[ib]
    share = (a[si] == a[sj]) | (a[si] == b[sj]) | (b[si] == a[sj]) | (b[si] == b[sj]) | (si == sj)
    inside = (np.abs(px - cx) <= half) & (np.abs(py - cy) <= half) & ~share
    si, sj, t, u, px, py = si[inside], sj[inside], t[inside], u[inside], px[inside], py[inside]
    # a pair of two pieces of mine is found twice
    twice = (cls[sj] <= 1) & (si > sj)
    si, sj, t, u, px, py = si[~twice], sj[~twice], t[~twice], u[~twice], px[~twice], py[~twice]
    zi = z[a[si]] + t * (z[b[si]] - z[a[si]])
    zj = z[a[sj]] + u * (z[b[sj]] - z[a[sj]])
    one = np.abs(zi - zj) < rad[si] + rad[sj]
    for p in (0, 1):
        for q in range(8):
            m = ((cls[si] == p) & (cls[sj] == q)) | ((cls[si] == q) & (cls[sj] == p) & (q <= 1) & (p != q))
            if m.any():
                res["crossings_en_face_without_a_node_in_common"][f"{CL[p]} x {CL[q]}"] = int(m.sum())
                res["at_one_depth"][f"{CL[p]} x {CL[q]}"] = int((m & one).sum())
    res["examples_at_one_depth (x, y, classes)"] = [[round(float(px[k]), 4), round(float(py[k]), 4), CL[cls[si[k]]], CL[cls[sj[k]]]] for k in np.flatnonzero(one)[:12]]
# two lumens in one place without a crossing: nearest approach in space. In parts (the note of the coordinator of 22:46):
# a few thousand pieces of mine at a time, the other pieces in two classes of lumen so that the wide vessels of the nerve
# head do not set the search radius of every pair.
res["lumens_in_one_place"] = {}
if len(mine) and "--crossings-only" not in sys.argv:
    p0 = np.column_stack([x[a], y[a], z[a]]); p1 = np.column_stack([x[b], y[b], z[b]])
    mid = 0.5 * (p0 + p1)
    length3 = np.linalg.norm(p0 - p1, axis=1)
    n = len(x)
    one = coo_matrix((np.ones(2 * len(a) + n, np.int8), (np.r_[a, b, np.arange(n)], np.r_[b, a, np.arange(n)])), shape=(n, n)).tocsr()
    one.data[:] = 1
    pairs_i, pairs_j = [], []
    for group in (rest[rad[rest] <= 0.012], rest[rad[rest] > 0.012]):
        if len(group) == 0:
            continue
        tree = cKDTree(mid[group])
        reach = 0.5 * float(length3[group].max()) + 0.5 * float(length3[mine].max()) + float(rad[group].max()) + float(rad[mine].max())
        chunk = 500 if float(rad[group].max()) <= 0.012 else 150
        for start in range(0, len(mine), chunk):
            part = mine[start:start + chunk]
            found = tree.query_ball_point(mid[part], reach)
            cnt = np.fromiter((len(f) for f in found), np.int64, len(found))
            if cnt.sum() == 0:
                continue
            si = np.repeat(part, cnt)
            sj = group[np.concatenate([np.asarray(f, np.int64) for f in found if len(f)])]
            keep = si != sj
            si, sj = si[keep], sj[keep]
            dist, _, _ = seg_seg(p0[si], p1[si], p0[sj], p1[sj])
            hit = dist < rad[si] + rad[sj]
            si, sj = si[hit], sj[hit]
            if len(si) == 0:
                continue
            # not counted: pieces that are near each other along the graph (within three pieces: they meet at a junction)
            near_graph = np.zeros(len(si), bool)
            two = one[np.r_[a[si], b[si]]] @ one
            reached = (two @ one).tocsr()
            m_ = len(si)
            for k_, u in enumerate((a[si], b[si])):
                for v in (a[sj], b[sj]):
                    near_graph |= np.asarray(reached[k_ * m_ + np.arange(m_), v]).ravel() > 0
            pairs_i.append(si[~near_graph]); pairs_j.append(sj[~near_graph])
    si = np.concatenate(pairs_i) if pairs_i else np.zeros(0, np.int64)
    sj = np.concatenate(pairs_j) if pairs_j else np.zeros(0, np.int64)
    in_field = (np.abs(mx[si] - cx) <= half) & (np.abs(my[si] - cy) <= half)
    si, sj = si[in_field], sj[in_field]
    for p in (0, 1):
        for q in range(8):
            m = (cls[si] == p) & (cls[sj] == q)
            if m.any():
                res["lumens_in_one_place"][f"{CL[p]} within the lumen of {CL[q]}"] = dict(pieces=int(len(np.unique(si[m]))), mm=round(float(length3[np.unique(si[m])].sum()), 4))
    res["examples_in_one_place (x, y, classes)"] = [[round(float(mx[si[k]]), 4), round(float(my[si[k]]), 4), CL[cls[si[k]]], CL[cls[sj[k]]]] for k in range(min(12, len(si)))]
json.dump(res, open(out, "w"), indent=1)
print(prefix.split("/")[-1])
print("  en face:", res["crossings_en_face_without_a_node_in_common"])
print("  at one depth:", {k: v for k, v in res["at_one_depth"].items() if v})
print("  lumens in one place:", res["lumens_in_one_place"])
import resource
print("  peak MB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
