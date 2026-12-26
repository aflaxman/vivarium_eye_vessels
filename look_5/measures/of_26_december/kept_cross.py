"""kept_cross.py: crossings of a kept artery and a kept vein by the map alone and when the thinner vessels are ironed, eyes 11 and 12"""
import sys, pickle, numpy as np
from vivarium_eye_vessels.retina import wiring, layers as L, bed_params
P = bed_params.parameters({"side_trees": 1})
for e in (11, 12):
    state, table, attrs = pickle.load(open(f"/dev/shm/larger_f/keep/eye_{e}.pkl", "rb")); table.attrs.update(attrs); layers = L.Layers(e, state["anat"], state["params"], L.SIDE_TREE_LAYERS)
    with np.errstate(all="ignore"):
        plan = wiring.eye_plan(state, table, {"side_trees": 1}); t = wiring._node_table(table); t["radius"] = wiring._steep(t["radius"], P); m = wiring._meander(table, layers, P); a = np.column_stack(m.moved(t["x"], t["y"])); b = np.column_stack(wiring._laid(m, t, layers, P)); d = wiring.drawn_with_side_trees(table, layers, P)
    kept = np.zeros(len(a), bool); rows = d.index.to_numpy() if "row" not in d else d["row"].to_numpy()
    # the kept rows of the drawn table are its first ones, each with the row of the node table that it is
    col = [c for c in ("tree_row", "tree_node", "row", "node") if c in d.columns]; print(e, "columns", list(d.columns)[:14], col, d.attrs["drawn"]["rows_kept"])
    r = d[col[0]].to_numpy()[: d.attrs["drawn"]["rows_kept"]] if col else rows[: d.attrs["drawn"]["rows_kept"]]; kept[r] = True
    par, typ = t["parent"], t["vtype"]; up = np.where(kept, par, -1)
    for n, xy in (("map", a), ("ironed", b)):
        q = wiring._crossing_rows(xy, up, np.ones_like(typ)); print("  ", n, int((typ[q[:, 0]] != typ[q[:, 1]]).sum()), "of one type", int((typ[q[:, 0]] == typ[q[:, 1]]).sum()))
