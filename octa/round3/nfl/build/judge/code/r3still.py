"""Round 3, judge A: which vessels carry no blood in the judge's solve (check_dead_against_flow.py says how many)?
    python r3still.py DESIGN PREFIX FLOW.npz
Per vessel between junctions in the field proper with less than 1e-9 of the median flow of a capillary: bed,
length, where its middle and its two ends lie, how far the ends are from the edge of what is saved, and whether
an end is a node with one segment (an end cut by the edge of what is saved: the solve lets nothing through a cut).
"""
import sys

import numpy as np

import netlib as nl
import r2graph as rg
import wiring as wr

design, prefix, flow_path = sys.argv[1:4]
net = nl.load(design, "x", prefix)
f = np.load(flow_path)
q = np.full(net.n_segments, np.nan)
q[f["segment"]] = f["flow"]
st = rg.strand_table(net, wr.read(net))
seg = np.flatnonzero(~net.tree)
row = st.row_of_segment[seg]
s_q = np.bincount(row, np.abs(np.nan_to_num(q[seg])) * net.length3[seg], len(st.ids)) / np.maximum(st.len3, 1e-12)
unsolved = np.bincount(row, np.isnan(q[seg]).astype(float), len(st.ids)) > 0
cx, cy = net.centre
half = net.side / 2
in_field = (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
typical = np.median(s_q[in_field & (st.lumen_um < 10)])
still = np.flatnonzero(in_field & (s_q < 1e-9 * typical))
degree = net.degree()
edge = lambda node: (net.side / 2 + net.margin) - max(abs(net.x[node] - cx), abs(net.y[node] - cy))  # noqa: E731
print(design, "vessels without flow in the field proper:", len(still), "| of them without a pressure in the solve:", int(unsolved[still].sum()))
by_bed = {}
for i in still:
    a, b = int(st.end_a[i]), int(st.end_b[i])
    ends = []
    for node in (a, b):
        ends.append("no junction" if node < 0 else f"({net.x[node]:.3f}, {net.y[node]:.3f}) degree {int(degree[node])}, {1000 * edge(node):.0f} um inside the saved edge")
    by_bed[nl.BEDS[int(st.bed[i])]] = by_bed.get(nl.BEDS[int(st.bed[i])], 0.0) + float(st.len3[i])
    print(f"  bed {nl.BEDS[int(st.bed[i])]}, {1000 * st.len3[i]:.0f} um, middle ({st.x[i]:.3f}, {st.y[i]:.3f}); ends: {ends[0]}; {ends[1]}")
print("  length by bed (mm):", {k: round(v, 3) for k, v in by_bed.items()})
