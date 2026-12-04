"""What the mend takes out and what it adds: the pieces of one field built before the mend that the same field built
after it does not hold, and the reverse. Piece by piece as the second judge's same_tissue.py reads a piece (two ends
to 1 nm, in either order), with that file's reader; the matching is done here on every piece that is saved.

    python jd_diff.py BEFORE_PREFIX AFTER_PREFIX OUT.json
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree
import same_tissue as ST

BEDS = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}
KEYS = ["x0", "y0", "z0", "x1", "y1", "z1"]


def lonely(a, b):
    dist, index = cKDTree(b[KEYS].to_numpy()).query(a[KEYS].to_numpy(), distance_upper_bound=1e-3)
    found = dist <= ST.TOLERANCE
    partner = np.minimum(index, len(b) - 1)
    other_lumen = found & (np.abs(b["radius"].to_numpy()[partner] - a["radius"].to_numpy()) > 1e-9)
    other_label = found & ((b["kind"].to_numpy()[partner] != a["kind"].to_numpy()) | (b["bed"].to_numpy()[partner] != a["bed"].to_numpy()) | (b["role"].to_numpy()[partner] != a["role"].to_numpy()))
    return ~found, other_lumen, other_label


def patches(p, mask, cx, cy, half):
    """The pieces of ``mask`` gathered into parts that hang together (shared ends to 1 um)."""
    q = p[mask].reset_index(drop=True)
    if len(q) == 0:
        return []
    ends = np.vstack([q[["x0", "y0", "z0"]].to_numpy(), q[["x1", "y1", "z1"]].to_numpy()])
    _, node = np.unique(np.round(ends / 1e-6).astype(np.int64), axis=0, return_inverse=True)
    node = node.ravel()
    m = len(q)
    n = int(node.max()) + 1
    _, label = csgraph.connected_components(sparse.coo_matrix((np.ones(m), (node[:m], node[m:])), shape=(n, n)), directed=False)
    lab = label[node[:m]]
    length = np.sqrt((q.x1 - q.x0) ** 2 + (q.y1 - q.y0) ** 2 + (q.z1 - q.z0) ** 2).to_numpy()
    in_field = ((np.abs(q.mx - cx) <= half) & (np.abs(q.my - cy) <= half)).to_numpy()
    out = []
    for k in np.unique(lab):
        s = lab == k
        xs = np.r_[q.x0[s], q.x1[s]]; ys = np.r_[q.y0[s], q.y1[s]]
        out.append(dict(pieces=int(s.sum()), mm=round(float(length[s].sum()), 4), mm_in_the_field_proper=round(float(length[s & in_field].sum()), 4),
                        box=[round(float(v), 4) for v in (xs.min(), ys.min(), xs.max(), ys.max())], across_mm=round(float(np.hypot(xs.max() - xs.min(), ys.max() - ys.min())), 4),
                        by_bed_mm={BEDS[int(b)]: round(float(length[s & (q.bed.to_numpy() == b)].sum()), 4) for b in np.unique(q.bed[s])},
                        roles=sorted(int(r) for r in np.unique(q.role[s]))))
    out.sort(key=lambda d: -d["mm"])
    return out


def main():
    before, after, out = sys.argv[1:4]
    a, meta_a = ST.pieces(before)
    b, meta_b = ST.pieces(after)
    (cx, cy), side = meta_a["field"]["centre"], meta_a["field"]["side"]
    half = side / 2
    result = {"before": before, "after": after, "field": meta_a["field"]}
    for name, p, q in (("taken_out (in the field before, not after)", a, b), ("added (in the field after, not before)", b, a)):
        lost, other_lumen, other_label = lonely(p, q)
        length = np.sqrt((p.x1 - p.x0) ** 2 + (p.y1 - p.y0) ** 2 + (p.z1 - p.z0) ** 2).to_numpy()
        in_field = ((np.abs(p.mx - cx) <= half) & (np.abs(p.my - cy) <= half)).to_numpy()
        drawn = (p.role == 0).to_numpy()
        bed = p.bed.to_numpy()
        parts = patches(p, lost, cx, cy, half)
        result[name] = dict(
            pieces=int(len(p)), without_the_same_piece=int(lost.sum()), mm=round(float(length[lost].sum()), 4), mm_in_the_field_proper=round(float(length[lost & in_field].sum()), 4),
            drawn=int((lost & drawn).sum()), with_another_lumen=int(other_lumen.sum()), with_another_label=int(other_label.sum()),
            by_bed={BEDS[k]: dict(pieces=int((lost & (bed == k)).sum()), mm=round(float(length[lost & (bed == k)].sum()), 4), mm_in_the_field_proper=round(float(length[lost & (bed == k) & in_field].sum()), 4),
                                  share_of_the_bed_in_what_is_saved=round(float(length[lost & (bed == k)].sum() / max(length[(bed == k) & ~drawn].sum(), 1e-12)), 6))
                    for k in range(5) if (lost & (bed == k)).any()},
            length_not_drawn_mm_by_bed={BEDS[k]: round(float(length[(bed == k) & ~drawn].sum()), 3) for k in range(5) if ((bed == k) & ~drawn).any()},
            parts=len(parts), parts_wider_than_0_5mm=[d for d in parts if d["across_mm"] > 0.5], largest_parts=parts[:8],
            parts_by_width={f"{lo:g} to {hi:g}": [int(sum(1 for d in parts if lo < d["across_mm"] <= hi)), round(float(sum(d["mm"] for d in parts if lo < d["across_mm"] <= hi)), 3)]
                            for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 1.0), (1.0, 9.9))},
        )
        # the same by window, where the field holds the window: what was taken of each bed and how much of the bed the window has
        wins = {}
        for wname, (wx, wy, ws) in (("3 mm at the fovea", (0.0, 0.0, 3.0)), ("4 mm about (0.5, 0)", (0.5, 0.0, 4.0)), ("6 mm at the fovea", (0.0, 0.0, 6.0))):
            if abs(wx - cx) + ws / 2 > half + 1e-9 or abs(wy - cy) + ws / 2 > half + 1e-9:
                continue
            inw = ((np.abs(p.mx - wx) <= ws / 2) & (np.abs(p.my - wy) <= ws / 2)).to_numpy()
            wins[wname] = {BEDS[k]: dict(mm=round(float(length[lost & inw & (bed == k)].sum()), 4), bed_mm=round(float(length[inw & (bed == k) & ~drawn].sum()), 3)) for k in range(5) if (inw & (bed == k) & ~drawn).any()}
        result[name]["by_window"] = wins
        # the parts of the superficial bed alone among them (pieces of bed 1 that hang together)
        sup = patches(p, lost & (bed == 1) & ~drawn, cx, cy, half)
        result[name]["superficial_parts"] = dict(parts=len(sup), wider_than_0_5mm=[[d["across_mm"], d["mm"], d["mm_in_the_field_proper"], d["box"]] for d in sup if d["across_mm"] > 0.5][:30], widest_mm=max([d["across_mm"] for d in sup], default=0.0),
                                                 largest=[[d["across_mm"], d["mm"], d["mm_in_the_field_proper"], d["box"]] for d in sup[:6]],
                                                 by_width={f"{lo:g} to {hi:g}": [int(sum(1 for d in sup if lo < d["across_mm"] <= hi)), round(float(sum(d["mm"] for d in sup if lo < d["across_mm"] <= hi)), 3)]
                                                           for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.5), (0.5, 0.75), (0.75, 1.0), (1.0, 9.9))})
        if name.startswith("added"):
            rows = p[lost]
            result[name]["rows"] = [dict(x=round(float(r.mx), 4), y=round(float(r.my), 4), bed=int(r.bed), role=int(r.role), kind=int(r.kind), lumen_um=round(2000 * float(r.radius), 2),
                                         mm=round(float(np.sqrt((r.x1 - r.x0) ** 2 + (r.y1 - r.y0) ** 2 + (r.z1 - r.z0) ** 2)), 4)) for r in rows.itertuples()][:60]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    t, ad = result["taken_out (in the field before, not after)"], result["added (in the field after, not before)"]
    print(Path(out).stem, "| taken", t["without_the_same_piece"], "pieces", t["mm"], "mm (field", t["mm_in_the_field_proper"], ")", {k: v["mm"] for k, v in t["by_bed"].items()}, "| parts", t["parts"], "wider than 0.5:",
          [(d["across_mm"], d["mm"]) for d in t["parts_wider_than_0_5mm"]], "| added", ad["without_the_same_piece"], "pieces", ad["mm"], "mm", {k: v["pieces"] for k, v in ad["by_bed"].items()},
          "| other lumen", t["with_another_lumen"], "other label", t["with_another_label"])


main()
