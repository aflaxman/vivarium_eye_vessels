"""Blood in a network by the second judge's solve (flow_solve.py, unchanged, as it saves its flows), read per vessel between
junctions as jd_flowstat.py of the judge of the removal reads it, with the bed of the nerve fibre layer and its links added.

    python jb_flowstat.py NAME PREFIX FLOW.npz OUT.json [--other PREFIX2]

Per bed (0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep) and for the links of bed 0 (role 11), field proper,
capillaries by calibre (lumen under 10 um), by length: mean speed of the red cells (abs(flow) / (pi (radius - 0.9 um)^2)), the
share of the length below a tenth of that mean and below 0.1 mm/s.
With --other: THE PIECES OF THIS NETWORK THAT THE OTHER DOES NOT HOLD (what one order keeps and the other takes), by bed: length,
mean speed, the share of the length below a tenth of the mean of their bed IN THIS NETWORK, and without flow. And for the
SUPERFICIAL parts among them (pieces that hang together, shared nodes), each by itself: length, width, mean speed, and what joins
it to the rest of the network: links of bed 0 (role 11) and other pieces, with the blood that enters or leaves through each kind
(sum of abs(flow) over the pieces that touch it from outside, pL/s)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree
import netlib as nl, r2graph as rg, wiring as wr

CELL_FREE = 0.0009
LINK = 11
name, prefix, flow_path, out = sys.argv[1:5]
other = sys.argv[sys.argv.index("--other") + 1] if "--other" in sys.argv else None
net = nl.load("both", name, prefix)
f = np.load(flow_path)
q = np.full(net.n_segments, np.nan)
q[f["segment"]] = f["flow"]
st = rg.strand_table(net, wr.read(net))
seg = np.flatnonzero(~net.tree)
row = st.row_of_segment[seg]
count = len(st.ids)
length = net.length3[seg]
ok = np.isfinite(q[seg])
absq = np.abs(np.nan_to_num(q[seg]))
s_q = np.bincount(row, absq * length, count) / np.maximum(st.len3, 1e-12)
radius = net.radius[seg]
rbc = absq / (np.pi * np.maximum(radius - CELL_FREE, 0.25 * radius) ** 2)
s_rbc = np.bincount(row, rbc * length, count) / np.maximum(st.len3, 1e-12)
s_solved = np.bincount(row, np.where(ok, length, 0.0), count) >= 0.999 * st.len3
cx, cy = net.centre
half = net.side / 2
in_field = (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
cap = st.lumen_um < 10
typical = float(np.median(s_q[in_field & cap & (st.bed >= 1) & (st.bed <= 3)]))
r = {"network": name, "median_flow_of_a_capillary_of_beds_1_to_3_pl_s": 1e6 * typical, "vessels_between_junctions_in_the_field_proper": int(in_field.sum()),
     "not_solved_in_the_field_proper": {"vessels": int((in_field & ~s_solved).sum()), "mm": float(st.len3[in_field & ~s_solved].sum())}}
for limit in (1e-9, 1e-3):
    m = in_field & (s_q < limit * typical)
    r[f"below_{limit:g}_of_the_median_flow"] = {"vessels": int(m.sum()), "mm": float(st.len3[m].sum()), "by_bed_mm": {nl.BEDS[b]: round(float(st.len3[m & (st.bed == b)].sum()), 4) for b in range(5) if (m & (st.bed == b)).any()}}
beds = {}
is_link = st.role == LINK
for label, pick in (("nerve fibre layer", (st.bed == 0)), ("superficial", (st.bed == 1)), ("intermediate", (st.bed == 2)), ("deep", (st.bed == 3)), ("links of bed 0", is_link)):
    for where, region in (("", in_field), (" (ring 0.5 to 1.4 mm)", (np.hypot(st.x, st.y) >= 0.5) & (np.hypot(st.x, st.y) < 1.4))):
        sel = region & cap & pick & s_solved
        if sel.sum() < 20:
            continue
        v, L = s_rbc[sel], st.len3[sel]
        mean = float(np.average(v, weights=L))
        beds[label + where] = {"vessels": int(sel.sum()), "mm": float(L.sum()), "mean_speed_mm_s": mean, "median_speed_mm_s": float(np.median(v)),
                               "share_of_length_below_a_tenth_of_the_mean": float(L[v < 0.1 * mean].sum() / L.sum()), "share_of_length_below_0.1_mm_s": float(L[v < 0.1].sum() / L.sum()),
                               "share_of_length_above_3_times_the_mean": float(L[v > 3 * mean].sum() / L.sum())}
r["beds_field_proper"] = beds
if other:
    import same_tissue as ST
    a, _ = ST.pieces(prefix)
    b, _ = ST.pieces(other)
    keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
    dist, _ = cKDTree(b[keys].to_numpy()).query(a[keys].to_numpy(), distance_upper_bound=1e-3)
    lonely_all = ~(dist <= ST.TOLERANCE)
    lone = lonely_all[seg]
    bed, role = net.bed[seg], net.role[seg]
    mxs, mys = 0.5 * (net.x[net.a[seg]] + net.x[net.b[seg]]), 0.5 * (net.y[net.a[seg]] + net.y[net.b[seg]])
    seg_field = (np.abs(mxs - cx) <= half) & (np.abs(mys - cy) <= half)
    block = {"pieces": int(lone.sum()), "mm": float(length[lone].sum()), "mm_in_the_field_proper": float(length[lone & seg_field].sum())}
    for b_, label in ((0, "nerve fibre layer"), (1, "superficial"), (2, "intermediate"), (3, "deep"), (4, "between beds")):
        m = lone & (bed == b_)
        if m.any():
            ref = beds.get(label, {}).get("mean_speed_mm_s")
            block[label] = {"pieces": int(m.sum()), "mm": float(length[m].sum()), "mm_in_the_field_proper": float(length[m & seg_field].sum()), "mean_speed_mm_s": float(np.average(rbc[m], weights=length[m])),
                            "mean_speed_of_the_bed_mm_s": ref,
                            "share_of_length_below_a_tenth_of_the_bed_mean": None if ref is None else float(length[m & (rbc < 0.1 * ref)].sum() / length[m].sum()),
                            "share_of_length_below_0.1_mm_s": float(length[m & (rbc < 0.1)].sum() / length[m].sum()),
                            "share_of_length_with_no_flow (below 1e-9 of the median flow)": float(length[m & (absq < 1e-9 * typical)].sum() / length[m].sum()),
                            "not_solved_pieces": int((m & ~ok).sum())}
    # ---- the superficial parts that only this network holds, each by itself, and what joins it to the rest
    m1 = lone & (bed == 1)
    parts = []
    if m1.any():
        idx = np.flatnonzero(m1)
        na, nb = net.a[seg][idx], net.b[seg][idx]
        nodes, inv = np.unique(np.r_[na, nb], return_inverse=True)
        k = len(idx)
        _, lab_node = csgraph.connected_components(sparse.coo_matrix((np.ones(k), (inv[:k], inv[k:])), shape=(len(nodes), len(nodes))), directed=False)
        lab = lab_node[inv[:k]]
        part_of_node = np.full(net.n_nodes, -1, np.int64)
        part_of_node[nodes] = lab_node
        # the pieces that touch a part from outside (not lonely superficial themselves)
        outside = np.flatnonzero(~m1)
        pa, pb = part_of_node[net.a[seg][outside]], part_of_node[net.b[seg][outside]]
        touch = np.maximum(pa, pb)
        ref = beds.get("superficial", {}).get("mean_speed_mm_s")
        for p in range(int(lab.max()) + 1):
            s = idx[lab == p]
            xs = np.r_[net.x[net.a[seg][s]], net.x[net.b[seg][s]]]
            ys = np.r_[net.y[net.a[seg][s]], net.y[net.b[seg][s]]]
            t = outside[touch == p]
            t_link = t[role[t] == LINK]
            t_drawn = np.zeros(0, np.int64)
            t_bed0 = t[(bed[t] == 0) & (role[t] != LINK)]
            t_same = t[(bed[t] == 1)]
            t_else = t[(bed[t] != 0) & (bed[t] != 1) & (role[t] != LINK)]
            L = length[s]
            parts.append(dict(mm=round(float(L.sum()), 4), mm_in_the_field_proper=round(float(L[seg_field[s]].sum()), 4), pieces=int(len(s)),
                              across_mm=round(float(np.hypot(xs.max() - xs.min(), ys.max() - ys.min())), 4), x=round(float(xs.mean()), 3), y=round(float(ys.mean()), 3),
                              mean_speed_mm_s=round(float(np.average(rbc[s], weights=L)), 5), over_the_bed_mean=None if not ref else round(float(np.average(rbc[s], weights=L)) / ref, 4),
                              share_below_a_tenth_of_the_bed_mean=None if not ref else round(float(L[rbc[s] < 0.1 * ref].sum() / L.sum()), 4),
                              joined_by=dict(links_of_bed_0=int(len(t_link)), pieces_of_bed_0=int(len(t_bed0)), pieces_of_its_own_bed_that_both_networks_hold=int(len(t_same)), other=int(len(t_else))),
                              blood_through_pl_s=dict(links_of_bed_0=round(1e6 * float(absq[t_link].sum()), 3), its_own_bed=round(1e6 * float(absq[t_same].sum()), 3), other=round(1e6 * float(absq[t_else].sum() + absq[t_bed0].sum()), 3))))
        parts.sort(key=lambda d: -d["mm"])
    L_all = np.array([d["mm"] for d in parts])
    block["superficial_parts"] = dict(
        parts=len(parts), mm=round(float(L_all.sum()), 3) if len(parts) else 0.0,
        with_a_link_of_bed_0=int(sum(1 for d in parts if d["joined_by"]["links_of_bed_0"] > 0)),
        mm_with_a_link_of_bed_0=round(float(sum(d["mm"] for d in parts if d["joined_by"]["links_of_bed_0"] > 0)), 3),
        share_of_the_blood_through_links=(round(float(sum(d["blood_through_pl_s"]["links_of_bed_0"] for d in parts) / max(sum(sum(d["blood_through_pl_s"].values()) for d in parts), 1e-30)), 4) if parts else None),
        by_width={f"{lo:g} to {hi:g} mm": [int(sum(1 for d in parts if lo < d["across_mm"] <= hi)), round(float(sum(d["mm"] for d in parts if lo < d["across_mm"] <= hi)), 3)] for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 1.0), (1.0, 9.9))},
        largest=parts[:12])
    r["pieces_that_the_other_network_does_not_hold"] = block
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(nl.rounded(r, 6), indent=1) + "\n")
print(name, "| no flow:", r["below_1e-09_of_the_median_flow"]["vessels"], r["below_1e-09_of_the_median_flow"]["by_bed_mm"], "| beds", {k: (round(v["mean_speed_mm_s"], 3), round(v["share_of_length_below_a_tenth_of_the_mean"], 4)) for k, v in beds.items() if "ring" not in k},
      "| lonely", {k: (round(v["mm"], 2), round(v["mean_speed_mm_s"], 3), v["share_of_length_below_a_tenth_of_the_bed_mean"]) for k, v in r.get("pieces_that_the_other_network_does_not_hold", {}).items() if isinstance(v, dict) and "mean_speed_mm_s" in v})
