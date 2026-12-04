"""Flow in the vessels of a network that are not wide drawn vessels, before and after a rule.

    plan = Plan(eye, net.meta)                      # nominal flows and tree pressures of the eye
    case = solve(net, drawn20, plan)                # inflows given (the specification's conditions)
    held = solve(net2, drawn20, plan, hold=case)    # the same boundary nodes held at the pressures of `case`

What is solved: every piece that is not a drawn piece of 20 um or more (average lumen): the beds, the
vessels between beds, and the drawn vessels below 20 um, the same set for every rule and every cut, so
that rules can be compared. Law: Poiseuille with the in vivo viscosity of Pries and Secomb (hemo.py of
the design "growth"; plasma 1.2 cP; discharge haematocrit 0.42 in drawn vessels, 0.36 in the others),
true three-dimensional length of every piece.

Boundary conditions (section 5.4 of the capillary specification, on the trees that these networks have):
- arterial: where a solved arterial drawn piece leaves a drawn artery of 20 um or more, or enters the box,
  the nominal flow of its row of the node table comes in (the flow of the node table, mm2 of tissue,
  times blood flow of the eye over the flow of the arterial root); where a solved arterial drawn piece
  leaves the box, the nominal flow of the rows beyond goes out;
- venous: every node of a drawn vein of 20 um or more that a solved piece touches, and every end of a
  solved venous drawn piece at the box, is held at the pressure of the venous tree there: Poiseuille
  from 18 mmHg at the root of the venous tree with the nominal flows, along the node table.
The pressure of the arterial tree (from 62 mmHg at its root, computed the same way) is reported beside
the pressure that the solve needs at each arterial inlet; it is not imposed.

`hold`: the second question. The arterial inlets are held at the pressures that an earlier solve found
there, instead of being given their flows: what the bed gets if the trees keep their pressure.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

GROWTH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/growth/proto")
if str(GROWTH) not in sys.path:
    sys.path.append(str(GROWTH))
import hemo  # noqa: E402

import twigs as T  # noqa: E402

H_DRAWN, H_OTHER = 0.42, 0.36
P_VEIN_ROOT, P_ARTERY_ROOT = 18.0, 62.0
SOLVE_BELOW_UM = 20.0


@dataclass
class Plan:
    """Nominal flow (mm3/s) of every row of the node table and the pressures (mmHg) of the two trees."""

    flow: np.ndarray
    pressure: np.ndarray  # at the node of the row
    scale: float

    def __init__(self, eye: pd.DataFrame, meta: dict):
        parent = eye["parent"].to_numpy().astype(np.int64)
        vtype = eye["vtype"].to_numpy().astype(np.int64)
        q_mm2 = eye["flow"].to_numpy(float)
        root_a = np.nonzero((parent < 0) & (vtype == 1))[0]
        blood = float(meta["traits"]["blood_flow_ul_min"]) / 60.0  # mm3 per second
        self.scale = blood / float(q_mm2[root_a].sum())
        self.flow = q_mm2 * self.scale
        x, y = eye["x"].to_numpy(float), eye["y"].to_numpy(float)
        has = parent >= 0
        length = np.where(has, np.hypot(x - x[np.maximum(parent, 0)], y - y[np.maximum(parent, 0)]), 0.0)
        g = hemo.conductance(eye["radius"].to_numpy(float), np.maximum(length, 1e-6), H_DRAWN)
        drop = np.where(has, self.flow / g / hemo.MMHG, 0.0)
        total = hemo.path_sum(parent, drop)
        self.pressure = np.where(vtype == 2, P_VEIN_ROOT + total, P_ARTERY_ROOT - total)
        self.drop = drop


@dataclass
class Case:
    pressure: np.ndarray  # mmHg at every node of the network (NaN: not solved)
    flow: np.ndarray  # mm3/s in every piece, positive from a to b (NaN: not solved)
    speed: np.ndarray  # mm/s, mean over the lumen
    solved: np.ndarray  # pieces that were solved
    inlets: pd.DataFrame  # arterial inlets: node, row, inflow given, pressure found, pressure of the tree
    drains: np.ndarray  # nodes held at venous pressure
    info: dict


def solve(net: T.Network, drawn20: T.Drawn, plan: Plan, hold: "Case | None" = None) -> Case:
    """See the top of the file. `drawn20` is twigs.drawn_of(net, eye, 20.0): the drawn pieces with the
    cut at 20 um, which says what is solved and where the boundary is."""
    seg, nodes = net.segments, net.nodes
    n_nodes = len(nodes)
    a, b = seg["a"].to_numpy().astype(np.int64), seg["b"].to_numpy().astype(np.int64)
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    radius = seg["radius"].to_numpy(float)
    tree = drawn20.tree
    is_drawn = np.zeros(len(seg), dtype=bool)
    is_drawn[drawn20.index] = True
    wide_idx, thin_idx = drawn20.index[~drawn20.pathway], drawn20.index[drawn20.pathway]
    wide = np.zeros(len(seg), dtype=bool)
    wide[wide_idx] = True
    solved_piece = ~wide & np.isfinite(radius) & (radius > 0) & (length > 0)
    g = hemo.conductance(radius, length, np.where(is_drawn, H_DRAWN, H_OTHER))
    # --- the drawn pieces on the trees
    row_of = np.full(len(seg), -1, dtype=np.int64)
    child_of = np.full(len(seg), -1, dtype=np.int64)
    par_of = np.full(len(seg), -1, dtype=np.int64)
    t_child, t_par = np.zeros(len(seg)), np.zeros(len(seg))
    row_of[drawn20.index], child_of[drawn20.index], par_of[drawn20.index] = drawn20.row, drawn20.child, drawn20.par
    t_child[drawn20.index], t_par[drawn20.index] = drawn20.t_child, drawn20.t_par

    def tree_pressure(piece: np.ndarray, t: np.ndarray) -> np.ndarray:
        """Pressure of its tree at the place t of the row of a drawn piece (linear along the row; the
        pressure of the plan is that at the node of the row, t = 1)."""
        row = row_of[piece]
        return plan.pressure[row] + np.where(tree.vtype[row] == 2, -1.0, 1.0) * (1.0 - t) * plan.drop[row]

    node_tree_pressure = np.full(n_nodes, np.nan)
    for group in (wide_idx, thin_idx):
        node_tree_pressure[child_of[group]] = tree_pressure(group, t_child[group])
        node_tree_pressure[par_of[group]] = tree_pressure(group, t_par[group])
    wide_kind = tree.vtype[row_of[wide_idx]]
    on_wide_vein = np.zeros(n_nodes, dtype=bool)
    on_wide_artery = np.zeros(n_nodes, dtype=bool)
    for end in (a, b):
        on_wide_vein[end[wide_idx[wide_kind == 2]]] = True
        on_wide_artery[end[wide_idx[wide_kind == 1]]] = True
    touched = np.zeros(n_nodes, dtype=bool)
    touched[a[solved_piece]] = True
    touched[b[solved_piece]] = True
    # --- venous boundary: nodes of wide veins that a solved piece touches
    drain = on_wide_vein & touched
    # --- thin drawn pieces: where blood enters them and where the box cuts them
    thin_kind = tree.vtype[row_of[thin_idx]]
    brought = np.zeros(n_nodes, dtype=bool)  # nodes that a thin piece ends in on its tip side
    brought[child_of[thin_idx]] = True
    carried_on = np.zeros(n_nodes, dtype=bool)  # nodes that a thin piece starts from on its root side
    carried_on[par_of[thin_idx]] = True
    rows_present = np.zeros(len(tree.parent), dtype=bool)
    rows_present[row_of[drawn20.index]] = True
    missing = (tree.parent >= 0) & ~rows_present
    flow_beyond = np.zeros(len(tree.parent))  # nominal flow of the child rows of a row that the network does not hold
    np.add.at(flow_beyond, tree.parent[missing], plan.flow[missing])
    inlet_rows, outflows = [], []
    for piece, kind in zip(thin_idx.tolist(), thin_kind.tolist()):
        top, bottom, row = int(par_of[piece]), int(child_of[piece]), int(row_of[piece])
        if not brought[top]:  # no thin piece above: the twig leaves a wide vessel here, or the box cuts it
            if kind == 1:
                inlet_rows.append((top, row, float(plan.flow[row]), bool(on_wide_artery[top])))
            elif not on_wide_vein[top]:
                drain[top] = True
        if kind == 1 and not carried_on[bottom]:  # no thin piece below: a tip, or the box cuts the twig
            beyond = float(flow_beyond[row]) if t_child[piece] > 1.0 - 1e-9 else float(plan.flow[row])
            if beyond > 0.0:
                outflows.append((bottom, beyond))
    inlets = pd.DataFrame(inlet_rows, columns=["node", "row", "inflow", "on_wide_artery"])
    source = np.zeros(n_nodes)
    for node, q in outflows:
        source[node] -= q
    fixed = drain.copy()
    value = np.zeros(n_nodes)
    value[drain] = np.where(np.isfinite(node_tree_pressure[drain]), node_tree_pressure[drain], P_VEIN_ROOT)
    inlet_nodes = inlets["node"].to_numpy().astype(np.int64)
    if hold is None:
        np.add.at(source, inlet_nodes, inlets["inflow"].to_numpy())
    else:
        held = hold.inlets.drop_duplicates("node").set_index("node")["pressure"].reindex(inlet_nodes).to_numpy()
        ok = np.isfinite(held) & ~fixed[inlet_nodes]
        fixed[inlet_nodes[ok]] = True
        value[inlet_nodes[ok]] = held[ok]
        np.add.at(source, inlet_nodes[~ok], inlets["inflow"].to_numpy()[~ok])
    sa, sb, sg = a[solved_piece], b[solved_piece], g[solved_piece]
    pressure_pa, solved_node = hemo.solve(n_nodes, sa, sb, sg, source, fixed, value * hemo.MMHG)
    pressure = pressure_pa / hemo.MMHG
    live = solved_piece & solved_node[a] & solved_node[b]
    flow = np.full(len(seg), np.nan)
    flow[live] = g[live] * (pressure_pa[a[live]] - pressure_pa[b[live]])
    speed = np.abs(flow) / (np.pi * radius**2)
    leaves = np.zeros(n_nodes)  # what leaves each node through solved pieces
    np.add.at(leaves, a[live], flow[live])
    np.add.at(leaves, b[live], -flow[live])
    inlets["pressure"] = pressure[inlet_nodes]
    inlets["flow_found"] = leaves[inlet_nodes]
    inlets["tree_pressure"] = node_tree_pressure[inlet_nodes]
    info = {
        "pieces_solved": int(live.sum()), "pieces_not_solved": int((solved_piece & ~live).sum()), "nodes_unknown": int((solved_node & ~fixed).sum()),
        "inlets": int(len(inlets)), "inlets_on_wide_arteries": int(inlets["on_wide_artery"].sum()), "drain_nodes": int(drain.sum()),
        "inflow_given_mm3_s": float(inlets["inflow"].sum()), "outflow_at_the_box_mm3_s": float(sum(q for _, q in outflows)),
        "held": hold is not None,
    }  # fmt: skip
    return Case(pressure, flow, speed, live, inlets, np.nonzero(drain)[0], info)
