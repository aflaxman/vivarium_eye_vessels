"""Lumens of the nerve fibre bed and of its links through other lumens, IN SPACE (second judge of round 3's third stage).

    python jm_through.py PREFIX OUT.json

Judge B's rows count crossings en face that lie at one depth at the crossing point. This is a second, stricter measure of my
own, beside those rows and never in their place: a pair of straight pieces whose axes come nearer to each other in space than
the sum of their two radii ("lumens overlap"), and of these the pairs in which the axis of one lies inside the lumen of the
other (nearer than the larger radius: "one runs through the other"). A pair does not count when the two pieces share a node
or when a third piece joins a node of the one to a node of the other (within one piece of a junction two lumens that meet
must overlap). Pieces count where their middle lies in the field proper.
Every count is given twice: for all such pairs, and for the pairs that are also not joined by a way of two pieces (about
20 um from a junction they share, the excuse of judge B's rule for lumens side by side): "beyond 20 um".

Given for the pieces of the bed (bed label 0, not drawn) and for the links (the role named "capillary between the nerve fibre
bed and the superficial bed"), by what the other piece is: a drawn artery, a drawn vein, the superficial bed, the intermediate
or deep bed, a vessel between beds that is no link, the nerve fibre bed, a link. Per class: pairs, pieces of the first kind
that are in at least one pair, their length (mm), the deepest overlap (um).
Memory: pairs are found with a tree on the middles of the pieces, 4,000 pieces of the first kind at a time.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

LINK_NAME = "capillary between the nerve fibre bed and the superficial bed"


def seg_seg(p0, p1, q0, q1):
    """Least distance of the segments p0-p1 and q0-q1, row by row (the closest points of two segments)."""
    d1, d2, r = p1 - p0, q1 - q0, p0 - q0
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    c, b = (d1 * r).sum(1), (d1 * d2).sum(1)
    a_, e_ = np.maximum(a, 1e-300), np.maximum(e, 1e-300)
    den = a * e - b * b
    s = np.where(den > 1e-24, np.clip((b * f - c * e) / np.where(den > 1e-24, den, 1.0), 0.0, 1.0), 0.0)
    t = (b * s + f) / e_
    s = np.where(t < 0.0, np.clip(-c / a_, 0.0, 1.0), np.where(t > 1.0, np.clip((b - c) / a_, 0.0, 1.0), s))
    t = np.clip(t, 0.0, 1.0)
    gap = (p0 + s[:, None] * d1) - (q0 + t[:, None] * d2)
    return np.sqrt((gap * gap).sum(1))


def main() -> None:
    prefix, out_path = sys.argv[1], Path(sys.argv[2])
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    index = pd.Index(nodes.index)
    a, b = index.get_indexer(seg["a"].to_numpy()), index.get_indexer(seg["b"].to_numpy())
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)
    pa, pb = xyz[a], xyz[b]
    radius = seg["radius"].to_numpy(float)
    kind, bed, role = seg["kind"].to_numpy(int), seg["bed"].to_numpy(int), seg["role"].to_numpy(int)
    roles = meta.get("roles", [])
    link_role = roles.index(LINK_NAME) if LINK_NAME in roles else -99
    drawn = role == 0
    cls = np.full(len(a), "", dtype=object)
    cls[drawn & (kind == 1)] = "a drawn artery"
    cls[drawn & (kind == 2)] = "a drawn vein"
    cls[~drawn & (bed == 0)] = "the nerve fibre bed"
    cls[~drawn & (bed == 1)] = "the superficial bed"
    cls[~drawn & ((bed == 2) | (bed == 3))] = "the intermediate or the deep bed"
    cls[~drawn & (bed == 4) & (role != link_role)] = "a vessel between beds that is no link"
    cls[role == link_role] = "a link"
    (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2
    mid = 0.5 * (pa + pb)
    in_field = (np.abs(mid[:, 0] - cx) <= half) & (np.abs(mid[:, 1] - cy) <= half)
    length3 = np.linalg.norm(pb - pa, axis=1)
    length2 = np.hypot(*(pb - pa)[:, :2].T)
    # pieces joined by a third piece: the set of node pairs that a piece joins
    n = len(nodes)
    edge_key = np.unique(np.minimum(a, b).astype(np.int64) * n + np.maximum(a, b))

    def joined(u, v):
        key = np.minimum(u, v).astype(np.int64) * n + np.maximum(u, v)
        pos = np.searchsorted(edge_key, key)
        return (pos < len(edge_key)) & (edge_key[np.minimum(pos, len(edge_key) - 1)] == key)

    from scipy.sparse import coo_matrix
    adj = coo_matrix((np.ones(2 * len(a), np.int32), (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()
    adj2 = (adj @ adj).tocsr()

    def two_apart(u, v):
        """Whether a way of two pieces joins node u to node v (they have a neighbour in common)."""
        if len(u) == 0:
            return np.zeros(0, bool)
        return np.asarray(adj2[u, v]).ravel() > 0

    thin = np.flatnonzero(radius <= 0.008)
    wide = np.flatnonzero(radius > 0.008)
    groups = [(k, cKDTree(mid[k]), float(radius[k].max()), float(0.5 * length3[k].max())) for k in (thin, wide) if len(k)]
    out: dict = {"prefix": prefix, "field": meta["field"], "area_mm2": float(4 * half * half), "what": {}}
    for first_name, first_mask in (("the nerve fibre bed", ~drawn & (bed == 0)), ("links", role == link_role)):
        first = np.flatnonzero(first_mask & in_field)
        res = {"pieces in the field proper": int(len(first)), "mm (en face)": float(length2[first].sum()), "against": {}}
        pi_all, pj_all, d_all = [], [], []
        for start in range(0, len(first), 4000):
            chunk = first[start : start + 4000]
            for k, tree, r_most, h_most in groups:
                reach = float(radius[chunk].max()) + r_most + float(0.5 * length3[chunk].max()) + h_most + 1e-6
                found = cKDTree(mid[chunk]).sparse_distance_matrix(tree, reach, output_type="ndarray")
                if len(found) == 0:
                    continue
                i, j = chunk[found["i"]], k[found["j"]]
                keep = (i != j) & (a[i] != a[j]) & (a[i] != b[j]) & (b[i] != a[j]) & (b[i] != b[j])
                i, j = i[keep], j[keep]
                near = joined(a[i], a[j]) | joined(a[i], b[j]) | joined(b[i], a[j]) | joined(b[i], b[j])
                i, j = i[~near], j[~near]
                d = seg_seg(pa[i], pb[i], pa[j], pb[j])
                hit = d < radius[i] + radius[j]
                pi_all.append(i[hit]), pj_all.append(j[hit]), d_all.append(d[hit])
        pi_ = np.concatenate(pi_all) if pi_all else np.zeros(0, np.int64)
        pj_ = np.concatenate(pj_all) if pj_all else np.zeros(0, np.int64)
        d_ = np.concatenate(d_all) if d_all else np.zeros(0)
        far = ~(two_apart(a[pi_], a[pj_]) | two_apart(a[pi_], b[pj_]) | two_apart(b[pi_], a[pj_]) | two_apart(b[pi_], b[pj_]))
        # a pair of two pieces of the first kind is found from both sides: count it once
        same_kind = first_mask[pj_]
        once = ~same_kind | (pi_ < pj_)
        for other in ("a drawn artery", "a drawn vein", "the superficial bed", "the intermediate or the deep bed", "a vessel between beds that is no link", "the nerve fibre bed", "a link"):
            m = cls[pj_] == other
            through = m & (d_ < np.maximum(radius[pi_], radius[pj_]))
            res["against"][other] = {
                "lumens overlap: pairs": int((m & once).sum()), "pieces": int(len(np.unique(pi_[m]))), "mm of them": float(length2[np.unique(pi_[m])].sum()),
                "deepest overlap (um)": float(1e3 * (radius[pi_[m]] + radius[pj_[m]] - d_[m]).max()) if m.any() else 0.0,
                "one runs through the other: pairs": int((through & once).sum()), "pieces of the first kind": int(len(np.unique(pi_[through]))), "mm": float(length2[np.unique(pi_[through])].sum()),
                "examples (x, y mm)": [[round(float(mid[i, 0]), 4), round(float(mid[i, 1]), 4)] for i in np.unique(pi_[through])[:4]],
                "beyond 20 um: lumens overlap, pieces": int(len(np.unique(pi_[m & far]))), "beyond 20 um: mm": float(length2[np.unique(pi_[m & far])].sum()),
                "beyond 20 um: one runs through the other, pieces": int(len(np.unique(pi_[through & far]))), "beyond 20 um: deepest overlap (um)": float(1e3 * (radius[pi_[m & far]] + radius[pj_[m & far]] - d_[m & far]).max()) if (m & far).any() else 0.0,
            }
        every = np.unique(pi_)
        res["pieces with any overlap"] = int(len(every))
        res["mm with any overlap"] = float(length2[every].sum())
        res["pieces that run through another lumen or have one run through them"] = int(len(np.unique(pi_[d_ < np.maximum(radius[pi_], radius[pj_])])))
        res["beyond 20 um: pieces with any overlap"] = int(len(np.unique(pi_[far])))
        res["beyond 20 um: pieces that run through another lumen or have one run through them"] = int(len(np.unique(pi_[far & (d_ < np.maximum(radius[pi_], radius[pj_]))])))
        out["what"][first_name] = res
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1) + "\n")
    for name, res in out["what"].items():
        print(Path(prefix).name, name, res["pieces in the field proper"], "pieces | pieces that overlap / run through, beyond 20 um of a shared junction:", {k: (v["beyond 20 um: lumens overlap, pieces"], v["beyond 20 um: one runs through the other, pieces"]) for k, v in res["against"].items() if v["pieces"]}, "| within 10 to 20 um too:", {k: (v["pieces"], v["pieces of the first kind"]) for k, v in res["against"].items() if v["pieces"]})


if __name__ == "__main__":
    main()
