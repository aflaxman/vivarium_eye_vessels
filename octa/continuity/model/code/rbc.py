"""Red cells at the branches of a network in exchange format: a discharge haematocrit per vessel.

The designs solve their flow with one haematocrit. Here the red cells are divided at every diverging
junction by a law, the viscosity follows the haematocrit of each vessel, and pressures and flows are
solved again until both agree (the scheme of Pries and Secomb). The pressure solve and the viscosity are
`hemo.py` of the package branch (read only).

What is solved. The system is every piece of the table that is not a drawn vessel (role 0) and has a
flow. Its boundary is every node at which the flows of the table do not balance over those pieces (a
drawn twig feeds or drains the bed there, or the table is cut there): blood that enters keeps the inflow
of the table and comes with the feeding haematocrit; a node where blood leaves keeps the pressure of the
table when the table has one (a node of the designs' graph), else its outflow. With one haematocrit this
gives the flows of the table again (`reproduce` says how closely), so the only thing that changes the
flows is the haematocrit.

Laws (the share FQE of the red cells of the feeding vessel that enter a daughter which takes the share
FQB of its blood; D in um):
  none        FQE = FQB
  human       logit FQE = 0.088 (Da^2 - Db^2) / (Da^2 + Db^2) + 1.47 logit FQB           Ding et al. 2025, 60 junctions
              of human parafoveal capillaries (doi:10.1167/iovs.66.14.65), no threshold
  rat         logit FQE = A + B logit((FQB - X0) / (1 - 2 X0)), 0 below X0 and 1 above 1 - X0,
              A = -13.29 (Da^2 - Db^2) / (Da^2 + Db^2) (1 - H) / Df, B = 1 + 6.98 (1 - H) / Df,
              X0 = 0.964 (1 - H) / Df                                                    Pries and Secomb 2005 (rat mesentery)
  rat_refit   the same form with -10.11, 5.89 and 0.09                                   Rasmussen et al. 2018 (posterior medians)

Tube haematocrit (the share of the lumen that holds cells at an instant) from the discharge haematocrit
by the Fahraeus relation of Pries et al. 1990: HT / HD = HD + (1 - HD)(1 + 1.7 exp(-0.415 D) - 0.6 exp(-0.011 D)).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components

_HEMO = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/cap_wp2/src/vivarium_eye_vessels/retina/hemo.py")
_spec = importlib.util.spec_from_file_location("hemo_port", _HEMO)
hemo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hemo)

H_FEED = 0.40  # the haematocrit of the designs' own solve
H_MOST = 0.80
LAW_NUMBERS = {"rat": (-13.29, 6.98, 0.964), "rat_refit": (-10.11, 5.89, 0.09)}
RBC_VOLUME_MM3 = 75e-9  # 75 fL (Ding 2025)


def fahraeus(d_um: np.ndarray, hd: np.ndarray) -> np.ndarray:
    """Tube over discharge haematocrit."""
    d_um, hd = np.asarray(d_um, float), np.asarray(hd, float)
    return hd + (1.0 - hd) * (1.0 + 1.7 * np.exp(-0.415 * d_um) - 0.6 * np.exp(-0.011 * d_um))


def cell_share(fqb: float, d_a: float, d_b: float, d_f: float, h_f: float, law: str) -> float:
    """Share of the feeding vessel's red cells that enters daughter a (blood share fqb, lumen d_a um)."""
    fqb = float(min(max(fqb, 0.0), 1.0))
    if law == "none" or fqb in (0.0, 1.0):
        return fqb
    asym = (d_a * d_a - d_b * d_b) / (d_a * d_a + d_b * d_b)
    if law == "human":
        lg = 0.088 * asym + 1.47 * np.log(fqb / (1.0 - fqb))
        return float(1.0 / (1.0 + np.exp(-lg)))
    ca, cb, cx = LAW_NUMBERS[law]
    k = (1.0 - h_f) / max(d_f, 1e-9)
    x0 = min(cx * k, 0.49)
    if fqb <= x0:
        return 0.0
    if fqb >= 1.0 - x0:
        return 1.0
    x = (fqb - x0) / (1.0 - 2.0 * x0)
    lg = ca * asym * k + (1.0 + cb * k) * np.log(x / (1.0 - x))
    return float(1.0 / (1.0 + np.exp(-lg)))


def reduce(n_nodes: int, a: np.ndarray, b: np.ndarray, keep_node: np.ndarray) -> dict:
    """Vessels between junctions of the pieces (a, b): pieces that meet at a node where two pieces meet
    and that is not in `keep_node` are one vessel. Returns piece -> vessel, the two end nodes of every
    vessel (-1, -1 for a closed ring without a junction) and the junction nodes."""
    m = len(a)
    degree = np.bincount(np.r_[a, b], minlength=n_nodes)
    through = (degree == 2) & ~keep_node
    ends = np.r_[a, b]
    piece = np.r_[np.arange(m), np.arange(m)]
    order = np.argsort(ends, kind="stable")
    node_sorted, piece_sorted = ends[order], piece[order]
    pair = (node_sorted[1:] == node_sorted[:-1]) & through[node_sorted[1:]]
    count, vessel = connected_components(sparse.coo_matrix((np.ones(int(pair.sum())), (piece_sorted[:-1][pair], piece_sorted[1:][pair])), shape=(m, m)), directed=False)
    at_junction = ~through[ends]
    v_of, n_of = vessel[piece[at_junction]], ends[at_junction]
    order = np.argsort(v_of, kind="stable")
    v_of, n_of = v_of[order], n_of[order]
    times = np.bincount(v_of, minlength=count)
    first = np.cumsum(times) - times
    end0 = np.full(count, -1)
    end1 = np.full(count, -1)
    two = times == 2
    end0[two], end1[two] = n_of[first[two]], n_of[first[two] + 1]
    return {"vessel": vessel, "count": count, "end0": end0, "end1": end1, "ok": two & (end0 != end1)}


def boundary(n_nodes: int, a: np.ndarray, b: np.ndarray, flow: np.ndarray, pressure: np.ndarray | None, tolerance: float = 1e-6) -> dict:
    """Nodes where the given flows do not balance: `source` (mm^3/s, positive in) and which of them are
    held at their pressure (blood leaves and the table has a pressure there)."""
    net_out = np.bincount(a, weights=flow, minlength=n_nodes) - np.bincount(b, weights=flow, minlength=n_nodes)
    through = np.bincount(a, weights=np.abs(flow), minlength=n_nodes) + np.bincount(b, weights=np.abs(flow), minlength=n_nodes)
    scale = float(np.median(np.abs(flow[np.abs(flow) > 0]))) if (np.abs(flow) > 0).any() else 1.0
    open_node = np.abs(net_out) > tolerance * np.maximum(through, scale)
    has_p = np.isfinite(pressure) if pressure is not None else np.zeros(n_nodes, bool)
    fixed = open_node & (net_out < 0) & has_p
    return {"open": open_node, "net_out": net_out, "fixed": fixed}


def solve_network(nodes, segments, law: str = "human", h_feed: float = H_FEED, rounds: int = 60, relax: float = 0.5, tolerance: float = 2e-4) -> dict:
    """Discharge haematocrit, flow and pressure of every piece of the system (see the module text).

    Returns arrays over the rows of `segments` (NaN outside the system): `hd`, `flow` (mm^3/s, positive
    from a to b), `tube` (tube haematocrit), `red_flux` (mm^3 of red cells per s), `speed_red` (mm/s of the
    red cell column, by the rule of the capillary specification with a cell-free layer of 0.9 um); the
    node pressures (mmHg); and a record of the run."""
    n = len(nodes)
    a_all, b_all = segments["a"].to_numpy(), segments["b"].to_numpy()
    radius_all = segments["radius"].to_numpy(float)
    flow_all = segments["flow"].to_numpy(float)
    in_system = (segments["role"].to_numpy() != 0) & np.isfinite(flow_all) & np.isfinite(radius_all)
    rows = np.flatnonzero(in_system)
    a, b, radius, flow0 = a_all[rows], b_all[rows], radius_all[rows], flow_all[rows]
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)
    length = np.maximum(np.linalg.norm(xyz[a] - xyz[b], axis=1), 1e-6)
    pressure0 = nodes["pressure"].to_numpy(float) if "pressure" in nodes else None
    bc = boundary(n, a, b, flow0, pressure0)
    red = reduce(n, a, b, bc["open"])
    vessel, ok = red["vessel"], red["ok"]
    count = red["count"]
    # junction numbering
    used = np.zeros(n, bool)
    used[red["end0"][ok]] = True
    used[red["end1"][ok]] = True
    jid = np.full(n, -1)
    jid[used] = np.arange(int(used.sum()))
    nj = int(used.sum())
    live = np.flatnonzero(ok)
    e0, e1 = jid[red["end0"][live]], jid[red["end1"][live]]
    vid = np.full(count, -1)
    vid[live] = np.arange(len(live))
    pv = vid[vessel]  # piece -> live vessel or -1
    inside = pv >= 0
    v_length = np.bincount(pv[inside], weights=length[inside], minlength=len(live))
    v_radius = np.bincount(pv[inside], weights=(radius * length)[inside], minlength=len(live)) / np.maximum(v_length, 1e-12)
    v_d_um = 2000.0 * v_radius
    source = np.zeros(nj)
    fixed = np.zeros(nj, bool)
    fixed_value = np.zeros(nj)
    open_j = bc["open"][used]
    source[open_j] = bc["net_out"][used][open_j]
    fixed[:] = bc["fixed"][used]
    if pressure0 is not None:
        fixed_value[fixed] = pressure0[used][fixed]
    source[fixed] = 0.0
    # a part of the network in which no node holds a pressure (blood leaves it only at nodes without a pressure in
    # the table, where the table is cut): its largest outflow is held at pressure 0 instead; its flows are the same
    parts, label = connected_components(sparse.coo_matrix((np.ones(len(e0)), (e0, e1)), shape=(nj, nj)), directed=False)
    grounded = np.zeros(parts, bool)
    grounded[label[fixed]] = True
    floating = np.flatnonzero(~grounded[label] & (source < 0))
    if len(floating):
        order = floating[np.argsort(source[floating])]
        _, first = np.unique(label[order], return_index=True)
        anchors = order[first]
        fixed[anchors] = True
        fixed_value[anchors] = 0.0
        source[anchors] = 0.0
    anchored = int(len(floating) and len(anchors))

    def conduct(h_vessel: np.ndarray) -> np.ndarray:
        g = hemo.conductance(radius[inside], length[inside], h_vessel[pv[inside]]) * hemo.MMHG  # mm^3 / s / mmHg
        return 1.0 / np.maximum(np.bincount(pv[inside], weights=1.0 / g, minlength=len(live)), 1e-300)

    # adjacency of the junctions
    starts = np.argsort(np.r_[e0, e1], kind="stable")
    vessel_at = np.r_[np.arange(len(live)), np.arange(len(live))][starts]
    node_at = np.r_[e0, e1][starts]
    offsets = np.searchsorted(node_at, np.arange(nj + 1))

    h = np.full(len(live), h_feed)
    history = []
    q = np.zeros(len(live))
    pressure = np.zeros(nj)
    solved = np.zeros(nj, bool)
    for it in range(rounds if law != "none" else 1):
        g = conduct(h)
        pressure, solved = hemo.solve(nj, e0, e1, g, source, fixed, fixed_value)
        good = solved[e0] & solved[e1]
        q = np.where(good, g * (np.nan_to_num(pressure[e0]) - np.nan_to_num(pressure[e1])), 0.0)  # positive from e0 to e1
        if law == "none":
            break
        h_new = _propagate(nj, e0, e1, q, v_d_um, source, pressure, solved, offsets, vessel_at, law, h_feed)
        change = np.abs(h_new - h)[np.abs(q) > 0]
        step = float(np.quantile(change, 0.999)) if len(change) else 0.0  # all but a thousandth of the vessels
        moved = float(np.sum(np.abs(h_new - h) * np.abs(q)) / max(np.sum(np.abs(q)), 1e-300))
        history.append((step, moved))
        h = (1.0 - relax) * h + relax * h_new
        if moved < tolerance and step < 20.0 * tolerance and it >= 5:
            break
    if law != "none":
        # the haematocrits that the last flows give, so that the cells balance exactly at every junction
        h = _propagate(nj, e0, e1, q, v_d_um, source, pressure, solved, offsets, vessel_at, law, h_feed)
    # back to the pieces: the pressure inside a vessel from its two ends by the share of the resistance
    hd = np.full(len(segments), np.nan)
    hd[rows[inside]] = h[pv[inside]]
    flow = np.full(len(segments), np.nan)
    flow[rows[inside]] = _piece_flow(n, a[inside], b[inside], pv[inside], red["end0"][live], q)
    d_um = 2000.0 * radius_all
    tube = hd * fahraeus(d_um, hd)
    column = np.maximum(radius_all - 0.0009, 0.25 * radius_all)
    out = {
        "hd": hd, "flow": flow, "tube": tube, "red_flux": np.abs(flow) * hd, "speed_red": np.abs(flow) / (np.pi * column**2),
        "in_system": np.isin(np.arange(len(segments)), rows[inside]),
        "record": {"law": law, "pieces": int(inside.sum()), "vessels": int(len(live)), "junctions": nj, "rounds": len(history), "last_step": history[-1] if history else None,
                   "sources": int((source > 0).sum()), "held_pressures": int(fixed.sum()), "prescribed_outflows": int((source < 0).sum()), "unsolved_junctions": int((~solved).sum()), "parts_held_at_their_largest_outflow": anchored,
                   "pieces_outside_a_vessel": int((~inside).sum())},
    }
    out["vessel_of_piece"] = np.full(len(segments), -1)
    out["vessel_of_piece"][rows[inside]] = pv[inside]
    out["vessel"] = {"length_mm": v_length, "d_um": v_d_um, "hd": h, "flow": np.abs(q)}
    return out


def _walk(n: int, a: np.ndarray, b: np.ndarray, pv: np.ndarray, end0_node: np.ndarray, length: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Every vessel is a chain of pieces: walking each from its end0, a piece is run through from its a to
    its b (sign +1) or from b to a (-1). Returns the sign of every piece and the length walked before it."""
    m = len(a)
    sign = np.zeros(m)
    arc0 = np.zeros(m)
    nv = len(end0_node)
    at = end0_node.copy()
    walked = np.zeros(nv)
    todo = np.ones(m, bool)
    ends = np.r_[a, b]
    piece = np.r_[np.arange(m), np.arange(m)]
    order = np.lexsort((piece, ends))
    node_sorted, piece_sorted = ends[order], piece[order]
    start = np.searchsorted(node_sorted, np.arange(n + 1))
    alive = np.ones(nv, bool)
    for _ in range(m + 1):
        if not alive.any():
            break
        v = np.flatnonzero(alive)
        found = np.full(len(v), -1)
        lo, hi = start[at[v]], start[at[v] + 1]
        width = int((hi - lo).max()) if len(v) else 0
        for k in range(width):  # among the pieces at the node, the one of this vessel that is not walked yet
            idx = lo + k
            valid = (idx < hi) & (found < 0)
            cand = piece_sorted[np.minimum(idx, len(piece_sorted) - 1)]
            hit = valid & (pv[cand] == v) & todo[cand]
            found[hit] = cand[hit]
        got = found >= 0
        alive[v[~got]] = False
        p = found[got]
        vv = v[got]
        forward = a[p] == at[vv]
        sign[p] = np.where(forward, 1.0, -1.0)
        arc0[p] = walked[vv]
        walked[vv] += length[p]
        todo[p] = False
        at[vv] = np.where(forward, b[p], a[p])
    return sign, arc0


def _piece_flow(n: int, a: np.ndarray, b: np.ndarray, pv: np.ndarray, end0_node: np.ndarray, q: np.ndarray) -> np.ndarray:
    """The flow of a vessel on each of its pieces, signed from the piece's a to its b."""
    sign, _ = _walk(n, a, b, pv, end0_node, np.ones(len(a)))
    return sign * q[pv]


def arcs(nodes, segments) -> dict:
    """Where every piece of the system lies on its vessel (the vessels and their numbering are those of
    `solve_network`): per row of `segments` the vessel (-1: none), the length walked along the vessel
    before the piece (mm), whether the walk runs from the piece's a to its b, the length of the piece
    (mm); and the length of every vessel."""
    n = len(nodes)
    flow_all = segments["flow"].to_numpy(float)
    radius_all = segments["radius"].to_numpy(float)
    in_system = (segments["role"].to_numpy() != 0) & np.isfinite(flow_all) & np.isfinite(radius_all)
    rows = np.flatnonzero(in_system)
    a, b = segments["a"].to_numpy()[rows], segments["b"].to_numpy()[rows]
    xyz = nodes[["x", "y", "depth"]].to_numpy(float)
    length = np.maximum(np.linalg.norm(xyz[a] - xyz[b], axis=1), 1e-6)
    bc = boundary(n, a, b, flow_all[rows], nodes["pressure"].to_numpy(float) if "pressure" in nodes else None)
    red = reduce(n, a, b, bc["open"])
    live = np.flatnonzero(red["ok"])
    vid = np.full(red["count"], -1)
    vid[live] = np.arange(len(live))
    pv = vid[red["vessel"]]
    inside = pv >= 0
    sign, arc0 = _walk(n, a[inside], b[inside], pv[inside], red["end0"][live], length[inside])
    vessel = np.full(len(segments), -1)
    arc = np.zeros(len(segments))
    forward = np.ones(len(segments), bool)
    all_length = np.linalg.norm(xyz[segments["a"].to_numpy()] - xyz[segments["b"].to_numpy()], axis=1)
    vessel[rows[inside]] = pv[inside]
    arc[rows[inside]] = arc0
    forward[rows[inside]] = sign > 0
    return {"vessel": vessel, "arc0_mm": arc, "forward": forward, "length_mm": all_length, "vessel_length_mm": np.bincount(pv[inside], weights=length[inside], minlength=len(live)),
            "end0": red["end0"][live], "end1": red["end1"][live], "open_node": bc["open"]}


def _propagate(nj: int, e0, e1, q, d_um, source, pressure, solved, offsets, vessel_at, law: str, h_feed: float) -> np.ndarray:
    """Haematocrit of every vessel from the flows: the junctions in the order of falling pressure."""
    h = np.full(len(q), h_feed)
    up = np.where(q >= 0, e0, e1)  # the junction a vessel leaves
    order = np.argsort(-np.where(solved, np.nan_to_num(pressure), -np.inf), kind="stable")
    absq = np.abs(q)
    known = np.zeros(len(q), bool)
    for node in order:
        if not solved[node]:
            break
        vs = vessel_at[offsets[node] : offsets[node + 1]]
        if len(vs) == 0:
            continue
        leaving = up[vs] == node
        out_v = vs[leaving & (absq[vs] > 0)]
        in_v = vs[~leaving & (absq[vs] > 0)]
        if len(out_v) == 0:
            continue
        blood_in = float(absq[in_v].sum()) + max(float(source[node]), 0.0)
        cells_in = float((absq[in_v] * h[in_v]).sum()) + max(float(source[node]), 0.0) * h_feed
        if blood_in <= 0:
            h[out_v] = h_feed
            known[out_v] = True
            continue
        h_f = min(cells_in / blood_in, H_MOST)
        if len(out_v) == 1 or law == "none" or h_f <= 0:
            h[out_v] = h_f
            known[out_v] = True
            continue
        d_f = float(d_um[in_v].max()) if len(in_v) else float(d_um[out_v].max())
        blood_out = float(absq[out_v].sum())
        shares = np.empty(len(out_v))
        for i, v in enumerate(out_v):
            others = np.delete(out_v, i)
            d_other = float(np.sqrt((d_um[others] ** 2).sum())) if len(others) > 1 else float(d_um[others[0]])
            shares[i] = cell_share(absq[v] / blood_out, float(d_um[v]), d_other, d_f, h_f, law)
        total = shares.sum()
        shares = shares / total if total > 0 else absq[out_v] / blood_out
        # blood that leaves the network at this node takes cells with the mixed haematocrit
        h_out = shares * (h_f * blood_out) / absq[out_v]
        over = h_out > H_MOST
        if over.any() and (~over).any():  # cells that a full vessel cannot take go to the others
            spare = float(((h_out[over] - H_MOST) * absq[out_v][over]).sum())
            h_out[over] = H_MOST
            h_out[~over] += spare / float(absq[out_v][~over].sum())
        h[out_v] = np.minimum(h_out, H_MOST)
        known[out_v] = True
    return h


def reproduce(nodes, segments) -> dict:
    """With one haematocrit the solve has to give the flows of the table: the largest and the median
    relative difference over the pieces of the system."""
    out = solve_network(nodes, segments, law="none")
    given = segments["flow"].to_numpy(float)
    m = out["in_system"] & (np.abs(given) > 0)
    rel = np.abs(out["flow"][m] - given[m]) / np.maximum(np.abs(given[m]), np.percentile(np.abs(given[m]), 20))
    return {"pieces": int(m.sum()), "median": float(np.median(rel)), "p99": float(np.percentile(rel, 99)), "largest": float(rel.max()), "record": out["record"]}
