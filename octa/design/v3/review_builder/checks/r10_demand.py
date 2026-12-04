"""5.4, item 3: "scaled so that their sum over the eye is blood_flow". The solve that was measured scales the
demands of the sites by blood_flow over the flow of the node table at the arterial roots. Are the two the same?
And 5.4, item 1: is the flow of the plan the flow of the node table (no row carries less than its children)?"""
import pickle

import numpy as np

OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
for seed in (6001, 6002, 6003):
    with open(f"{OCTA}/round3/combined/cache/eye{seed}.pkl", "rb") as handle:
        state, nodes = pickle.load(handle)
    parent = nodes["parent"].to_numpy().astype(np.int64)
    flow = nodes["flow"].to_numpy()
    vtype = nodes["vtype"].to_numpy()
    demand = np.asarray(state["mesh"]["weight"], float)
    at_roots = flow[(parent < 0) & (vtype == 1)].sum()
    at_vein_roots = flow[(parent < 0) & (vtype == 2)].sum()
    child_flow = np.zeros(len(nodes))
    np.add.at(child_flow, parent[parent >= 0], flow[parent >= 0])
    short = (flow - child_flow) < 0
    print(f"eye {seed}: sum of the demands of all sites {demand.sum():.4f}; flow of the node table at the arterial roots {at_roots:.4f}, "
          f"at the venous roots {at_vein_roots:.4f}; ratio {demand.sum() / at_roots:.6f}; rows that carry less than their children together: "
          f"{int(short.sum())} (largest lack {float((child_flow - flow)[short].max()) if short.any() else 0.0:.3g})")
