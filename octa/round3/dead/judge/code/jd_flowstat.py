"""Blood in a network by the second judge's solve (flow_solve.py, unchanged; its case A as it saves it), read per vessel
between junctions as that judge's check_dead_against_flow.py reads it; a count of the judge of this stage that needs
no graph rule: a vessel in which nothing flows.

    python jd_flowstat.py NAME PREFIX FLOW.npz OUT.json [--other PREFIX2]

Per bed, field proper, capillaries by calibre (lumen under 10 um), by length: mean speed of the red cells, the share of
the length below a tenth of that mean, and below 0.1 mm/s. The vessels between junctions in the field proper with less
than 1e-9 (1e-6, 1e-3) of the median flow of a capillary. With --other: the same for the pieces of this network that
the other network does not hold (what a mend took out, or added), by themselves.
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import netlib as nl, r2graph as rg, wiring as wr

CELL_FREE = 0.0009
name, prefix, flow_path, out = sys.argv[1:5]
other = sys.argv[sys.argv.index("--other") + 1] if "--other" in sys.argv else None
net = nl.load("dead", name, prefix)
f = np.load(flow_path)
q = np.full(net.n_segments, np.nan)
q[f["segment"]] = f["flow"]
st = rg.strand_table(net, wr.read(net))
seg = np.flatnonzero(~net.tree)
row = st.row_of_segment[seg]
count = len(st.ids)
length = net.length3[seg]
ok = np.isfinite(q[seg])
s_q = np.bincount(row, np.abs(np.nan_to_num(q[seg])) * length, count) / np.maximum(st.len3, 1e-12)
radius = net.radius[seg]
rbc = np.abs(np.nan_to_num(q[seg])) / (np.pi * np.maximum(radius - CELL_FREE, 0.25 * radius) ** 2)
s_rbc = np.bincount(row, rbc * length, count) / np.maximum(st.len3, 1e-12)
s_solved = np.bincount(row, np.where(ok, length, 0.0), count) >= 0.999 * st.len3
cx, cy = net.centre
half = net.side / 2
in_field = (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
cap = st.lumen_um < 10
typical = float(np.median(s_q[in_field & cap]))
r = {"network": name, "median_flow_of_a_capillary_pl_s": 1e6 * typical, "vessels_between_junctions_in_the_field_proper": int(in_field.sum()),
     "not_solved_in_the_field_proper": {"vessels": int((in_field & ~s_solved).sum()), "mm": float(st.len3[in_field & ~s_solved].sum())}}
for limit in (1e-9, 1e-6, 1e-3, 1e-2):
    m = in_field & (s_q < limit * typical)
    r[f"below_{limit:g}_of_the_median_flow"] = {"vessels": int(m.sum()), "mm": float(st.len3[m].sum()), "by_bed_mm": {nl.BEDS[b]: round(float(st.len3[m & (st.bed == b)].sum()), 4) for b in range(5) if (m & (st.bed == b)).any()}}
beds = {}
for b_, label in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
    sel = in_field & cap & (st.bed == b_) & s_solved
    if sel.sum() < 20:
        continue
    v, L = s_rbc[sel], st.len3[sel]
    mean = float(np.average(v, weights=L))
    beds[label] = {"vessels": int(sel.sum()), "mm": float(L.sum()), "mean_speed_mm_s": mean, "median_speed_mm_s": float(np.median(v)),
                   "share_of_length_below_a_tenth_of_the_mean": float(L[v < 0.1 * mean].sum() / L.sum()), "share_of_length_below_0.1_mm_s": float(L[v < 0.1].sum() / L.sum()),
                   "share_of_length_above_3_times_the_mean": float(L[v > 3 * mean].sum() / L.sum())}
r["beds_field_proper"] = beds
if other:
    import same_tissue as ST
    a, _ = ST.pieces(prefix)
    b, _ = ST.pieces(other)
    keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
    dist, _ = cKDTree(b[keys].to_numpy()).query(a[keys].to_numpy(), distance_upper_bound=1e-3)
    lonely = ~(dist <= ST.TOLERANCE)
    lone = lonely[seg] & ~net.tree[seg]
    bed = net.bed[seg]
    block = {"pieces": int(lone.sum()), "mm": float(length[lone].sum())}
    if lone.any():
        block["largest_flow_over_the_median_flow_of_a_capillary"] = float(np.abs(np.nan_to_num(q[seg]))[lone].max() / max(typical, 1e-30))
        block["not_solved_pieces"] = int((lone & ~ok).sum())
        block["mean_speed_mm_s_by_length"] = float(np.average(rbc[lone], weights=length[lone]))
        for b_, label in ((1, "superficial"), (2, "intermediate"), (3, "deep"), (4, "between beds")):
            m = lone & (bed == b_)
            if m.any():
                ref = beds.get(label, {}).get("mean_speed_mm_s")
                block[label] = {"pieces": int(m.sum()), "mm": float(length[m].sum()), "mean_speed_mm_s": float(np.average(rbc[m], weights=length[m])),
                                "share_of_length_below_a_tenth_of_the_bed_mean": None if ref is None else float(length[m & (rbc < 0.1 * ref)].sum() / length[m].sum()),
                                "share_of_length_with_no_flow (below 1e-9 of the median flow)": float(length[m & (np.abs(np.nan_to_num(q[seg])) < 1e-9 * typical)].sum() / length[m].sum())}
    r["pieces_that_the_other_network_does_not_hold"] = block
    if "--box" in sys.argv:  # the same for the pieces of them whose middle lies in a box: one part by itself
        x0, y0, x1, y1 = (float(v) for v in sys.argv[sys.argv.index("--box") + 1].split(","))
        mx, my = (net.x[net.a[seg]] + net.x[net.b[seg]]) / 2, (net.y[net.a[seg]] + net.y[net.b[seg]]) / 2
        m = lone & (bed == 1) & (mx >= x0) & (mx <= x1) & (my >= y0) & (my <= y1)
        ref = beds.get("superficial", {}).get("mean_speed_mm_s")
        part = {"box": [x0, y0, x1, y1], "pieces": int(m.sum()), "mm": float(length[m].sum())}
        if m.any():
            v = rbc[m]
            order = np.argsort(v)
            cum = np.cumsum(length[m][order]) / length[m].sum()
            part.update({"mean_speed_mm_s": float(np.average(v, weights=length[m])), "median_speed_mm_s (by length)": float(v[order][np.searchsorted(cum, 0.5)]), "bed_mean_speed_mm_s": ref,
                         "share_of_length_below_a_tenth_of_the_bed_mean": None if ref is None else float(length[m & (rbc < 0.1 * ref)].sum() / length[m].sum()),
                         "share_of_length_below_a_hundredth_of_the_bed_mean": None if ref is None else float(length[m & (rbc < 0.01 * ref)].sum() / length[m].sum()),
                         "share_of_length_with_no_flow": float(length[m & (np.abs(np.nan_to_num(q[seg])) < 1e-9 * typical)].sum() / length[m].sum())})
        r["the_part_in_the_box"] = part
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(nl.rounded(r, 6), indent=1) + "\n")
print(name, "| box part:", r.get("the_part_in_the_box"), "| no flow (below 1e-9 of the median):", r["below_1e-09_of_the_median_flow"], "| beds", {k: (round(v["mean_speed_mm_s"], 3), round(v["share_of_length_below_a_tenth_of_the_mean"], 4)) for k, v in beds.items()},
      "| lonely", {k: v for k, v in r.get("pieces_that_the_other_network_does_not_hold", {}).items() if not isinstance(v, dict)})
