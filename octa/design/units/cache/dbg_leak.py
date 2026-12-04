import numpy as np
from plan import eye_plan
from vivarium_eye_vessels.retina import plexus
plan = eye_plan(2001)
state = plan["state"]; x, y, parent, radius, vtype, site, children, flow = (plan[k] for k in ("x", "y", "parent", "radius", "vtype", "site", "children", "engine_flow"))
n = len(x); has = parent >= 0
child_flow = np.zeros(n); np.add.at(child_flow, parent[has], flow[has])
leak = np.clip(flow - child_flow, 0, None)
pts = state["pts"]; print("sites", len(pts), "drawn nodes", n, "with site", (site >= 0).sum(), "terminals", (children == 0).sum())
print("tree attrs", [k for k in dir(state["trees"][1]) if not k.startswith("_")]); print("mesh", type(state["mesh"]), [k for k in (state["mesh"].keys() if isinstance(state["mesh"], dict) else dir(state["mesh"])) if not str(k).startswith("_")])
for T, name in ((1, "artery"), (2, "vein")):
    tr = state["trees"][T]; par = np.asarray(tr.par); fl = np.asarray(tr.flow); att = np.asarray(tr.attached)
    m = vtype == T
    drawn_sites = np.unique(site[m & (site >= 0)])
    is_drawn = np.zeros(len(pts), bool); is_drawn[drawn_sites] = True
    und_child = att & ~is_drawn & (par >= 0) & is_drawn[np.maximum(par, 0)]
    print(name, "attached sites", att.sum(), "drawn sites", len(drawn_sites), "undrawn sites whose parent is drawn", und_child.sum(), "their flow: median", np.median(fl[und_child]).round(3), "pct 5 95", np.percentile(fl[und_child], [5, 95]).round(3), "sum", fl[und_child].sum().round(1), "root flow", fl[tr.root].round(1))
    term = m & (children == 0)
    print("   leak: total", leak[m].sum().round(1), "at terminals", leak[term].sum().round(1), "at nodes with site, not terminal", leak[m & ~term & (site >= 0)].sum().round(1), "nodes with leak>0.02", (leak[m] > 0.02).sum(),
          "drawn flow at tips: median", np.median(flow[term]).round(3), "min", flow[term].min().round(3), "tip lumen um median", np.median(2e3 * radius[term]).round(1), "pct 5 95", np.percentile(2e3 * radius[term], [5, 95]).round(1))
    # in the central 3 mm
    c = m & (np.abs(x) < 1.5) & (np.abs(y) < 1.5)
    print("   central 3 mm: terminals", (c & term).sum(), "leak at terminals", leak[c & term].sum().round(2), "leak elsewhere", leak[c & ~term].sum().round(2), "nodes with leak elsewhere", (c & ~term & (leak > 0.01)).sum(), "undrawn children of drawn sites", (und_child & (np.abs(pts[:, 0]) < 1.5) & (np.abs(pts[:, 1]) < 1.5)).sum())
print("site spacing: nearest neighbour median mm", np.median(__import__("scipy.spatial").spatial.cKDTree(pts).query(pts, 2)[0][:, 1]).round(3), "in the central 3 mm", np.median(__import__("scipy.spatial").spatial.cKDTree(pts).query(pts[(np.abs(pts[:, 0]) < 1.5) & (np.abs(pts[:, 1]) < 1.5)], 2)[0][:, 1]).round(3))
print("mesh weight in centre vs periphery", np.asarray(state["mesh"]["weight"] if isinstance(state["mesh"], dict) else state["mesh"].weight)[(np.hypot(pts[:, 0], pts[:, 1]) < 1.5)].mean().round(3), np.asarray(state["mesh"]["weight"] if isinstance(state["mesh"], dict) else state["mesh"].weight)[(np.hypot(pts[:, 0], pts[:, 1]) > 8)].mean().round(3))
