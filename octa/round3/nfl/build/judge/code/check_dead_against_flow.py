"""Do the vessels that the graph rule calls dead (on no way from an artery to a vein) carry no blood in the solve?
python check_dead_against_flow.py DESIGN PREFIX FLOW.npz"""
import sys
import numpy as np
import netlib as nl
import wiring as wr
import r2graph as rg

design, prefix, flow_path = sys.argv[1:4]
net = nl.load(design, "x", prefix)
f = np.load(flow_path)
q = np.full(net.n_segments, np.nan)
q[f["segment"]] = f["flow"]
st = rg.strand_table(net, wr.read(net))
seg = np.flatnonzero(~net.tree)
row = st.row_of_segment[seg]
s_q = np.bincount(row, np.abs(np.nan_to_num(q[seg])) * net.length3[seg], len(st.ids)) / np.maximum(st.len3, 1e-12)
cx, cy = net.centre
half = net.side / 2
in_field = (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
typical = np.median(s_q[in_field & (st.lumen_um < 10)])
still = in_field & (s_q < 1e-9 * typical)
print(design, "median flow of a capillary pL/s", round(1e6 * typical, 2))
print("  vessels between junctions in the field proper with less than 1e-9 of the median flow:", int(still.sum()), "length mm", round(float(st.len3[still].sum()), 3))
for limit in (1e-6, 1e-3, 1e-2):
    m = in_field & (s_q < limit * typical)
    print(f"  below {limit:g} of the median: {int(m.sum())} vessels, {st.len3[m].sum():.2f} mm ({100 * st.len3[m].sum() / st.len3[in_field].sum():.2f} % of the length)")
