"""Task 3: the blood, by a solve of my own (nothing of flow_solve.py, hemo.py, jb_flowstat.py or the judges' libraries is imported).

    cn_blood.py OUT.json EYE.pkl FIRST_PREFIX AFTER_PREFIX [--small FIRST_SMALL AFTER_SMALL] [--part X Y] [--their-flow FLOW.npz]

FIRST is a network of order first (G), AFTER the same field under order after (A): "what only order first keeps" are the
pieces of FIRST without a partner in AFTER (cn_lib.only_in).
THE SOLVE: Poiseuille in every piece that is not drawn (length in space, the lumen as saved, in vivo viscosity of Pries and
Secomb as I write it down from the published formula, plasma 1.2 cP, discharge haematocrit 0.36); one sparse direct solve of
the pressures. A part of the graph that touches no node of given pressure is not solved. Three treatments:
  T1 (as the second judge): every node where a vessel that is not drawn hangs on a drawn vein holds the pressure of the venous
     tree there (Poiseuille along the eye's node table up from 18 mmHg at the nerve head, haematocrit 0.42, the eye carrying
     44 uL/min x caliber^3); every node on a drawn artery receives the demand of the tissue nearer to it than to any other
     such node (site demands under a quartic kernel of 0.35 mm, on a grid of 20 um over what is saved). A vessel that is cut
     by the edge of what is saved ends blind there.
  T2 (another treatment of what drives the blood): no inflow is given; the nodes on drawn arteries hold the pressure of the
     arterial tree (62 mmHg at the nerve head less Poiseuille along the node table), the nodes on drawn veins as in T1.
  T3 (another treatment of the edge; with --small): the pieces of the SMALL field are read from the solve of the LARGE field,
     in which the edge lies 1.5 mm further out, beside the small field's own solve.
SPEED of the red cells in a piece: abs(flow) / (pi (radius - 0.9 um)^2) (the rule of the exchange format), and the plain
mean over the lumen. THE BED'S MEAN: the mean by length over the capillaries (lumen under 10 um) of the superficial bed in the
field proper, in the same solve."""
import json
import pickle
import sys
import time

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

import cn_lib as L

T0 = time.time()
MMHG = 133.322
PLASMA = 1.2e-3  # Pa s
CELL_FREE = 0.0009


def relative_viscosity(d_um: np.ndarray, hd: float) -> np.ndarray:
    d = np.maximum(np.asarray(d_um, float), 2.0)
    eta45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    k = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + k) + k
    wall = (d / (d - 1.1)) ** 2
    return (1.0 + (eta45 - 1.0) * ((1.0 - hd) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * wall) * wall


def conductance(radius: np.ndarray, length: np.ndarray, hd: float) -> np.ndarray:
    """mm^3 per s per Pa."""
    return np.pi * radius**4 / (8.0 * PLASMA * relative_viscosity(2000.0 * radius, hd) * length)


def tree_pressures(table, blood_flow: float) -> tuple[np.ndarray, float]:
    parent = table["parent"].to_numpy().astype(np.int64)
    xy = table[["x", "y"]].to_numpy(float)
    radius, vtype, flow = table["radius"].to_numpy(float), table["vtype"].to_numpy(), table["flow"].to_numpy(float)
    per = blood_flow / float(flow[(parent < 0) & (vtype == 1)].sum())
    length = np.where(parent >= 0, np.hypot(*(xy - xy[np.maximum(parent, 0)]).T), 0.0)
    drop = np.where(parent >= 0, flow * per / conductance(np.maximum(radius, 1e-4), np.maximum(length, 1e-5), 0.42), 0.0) / MMHG
    fall = drop.copy()  # the sum from every node to its root, by pointer doubling
    p = parent.copy()
    while (p >= 0).any():
        live = np.flatnonzero(p >= 0)
        fall[live] = fall[live] + fall[p[live]]
        p[live] = p[p[live]]
    return np.where(vtype == 1, 62.0 - fall, 18.0 + fall), per


def pressure_on_tree(px: np.ndarray, py: np.ndarray, table, pressure: np.ndarray, vtype: int) -> np.ndarray:
    parent = table["parent"].to_numpy().astype(np.int64)
    xy = table[["x", "y"]].to_numpy(float)
    child = np.flatnonzero((parent >= 0) & (table["vtype"].to_numpy() == vtype))
    a, b = xy[parent[child]], xy[child]
    tree = cKDTree(0.5 * (a + b))
    pts = np.column_stack([px, py])
    _, near = tree.query(pts, k=min(12, len(child)))
    best = np.full(len(pts), np.inf)
    value = np.full(len(pts), np.nan)
    for j in range(near.shape[1]):
        c = near[:, j]
        d = b[c] - a[c]
        t = np.clip(((pts - a[c]) * d).sum(axis=1) / np.maximum((d * d).sum(axis=1), 1e-18), 0.0, 1.0)
        dist = np.hypot(*(a[c] + t[:, None] * d - pts).T)
        better = dist < best
        best[better] = dist[better]
        value[better] = (pressure[parent[child[c]]] + t * (pressure[child[c]] - pressure[parent[child[c]]]))[better]
    return value, best


def demand_to_roots(state: dict, per: float, box: tuple, rx: np.ndarray, ry: np.ndarray) -> np.ndarray:
    h, grid = 0.35, 0.02
    pts = np.asarray(state["pts"], float)
    weight = np.asarray(state["mesh"]["weight"], float) * per
    x0, y0, x1, y1 = box
    gx, gy = np.meshgrid(np.arange(x0 + grid / 2, x1, grid), np.arange(y0 + grid / 2, y1, grid))
    g = np.column_stack([gx.ravel(), gy.ravel()])
    near = (pts[:, 0] > x0 - h) & (pts[:, 0] < x1 + h) & (pts[:, 1] > y0 - h) & (pts[:, 1] < y1 + h)
    d = cKDTree(g).sparse_distance_matrix(cKDTree(pts[near]), h, output_type="coo_matrix")
    rho = np.bincount(d.row, 3.0 / (np.pi * h * h) * (1.0 - (d.data / h) ** 2) ** 2 * weight[near][d.col], len(g))
    _, nearest = cKDTree(np.column_stack([rx, ry])).query(g)
    return np.bincount(nearest, rho * grid * grid, len(rx))


def solve(n: int, a: np.ndarray, b: np.ndarray, g: np.ndarray, source: np.ndarray, fixed: np.ndarray, value: np.ndarray) -> np.ndarray:
    """Pressures by one direct solve. The nodes of degree 2 that are neither fixed nor fed are taken out first (pieces in a
    row are one conductance), the junctions are solved, and the nodes in between are solved from the junctions: the same
    linear system, in two steps."""
    w = sparse.coo_matrix((g, (a, b)), shape=(n, n)).tocsr()
    w = w + w.T
    _, comp = csgraph.connected_components(w, directed=False)
    has_fixed = np.zeros(comp.max() + 1, bool)
    has_fixed[comp[fixed]] = True
    deg = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    used = deg > 0
    solvable = used & has_fixed[comp]
    key = solvable & ((deg != 2) | fixed | (source != 0))
    inner = solvable & ~key
    # chains: pieces that share an inner node
    m = len(a)
    piece_ok = solvable[a]
    ia, ib = inner[a] & piece_ok, inner[b] & piece_ok
    node_rows = np.r_[a[ia], b[ib]]
    piece_cols = np.r_[np.flatnonzero(ia), np.flatnonzero(ib)]
    inc = sparse.coo_matrix((np.ones(len(node_rows)), (node_rows, piece_cols)), shape=(n, m)).tocsr()
    _, chain = csgraph.connected_components(inc.T @ inc + sparse.identity(m), directed=False)
    nchain = int(chain.max()) + 1
    resist = np.bincount(chain[piece_ok], 1.0 / g[piece_ok], nchain)
    ends_node = np.r_[a[key[a] & piece_ok], b[key[b] & piece_ok]]
    ends_chain = np.r_[chain[key[a] & piece_ok], chain[key[b] & piece_ok]]
    order = np.argsort(ends_chain, kind="stable")
    ends_node, ends_chain = ends_node[order], ends_chain[order]
    count = np.bincount(ends_chain, minlength=nchain)
    start = np.cumsum(count) - count
    two = np.flatnonzero(count == 2)
    e1, e2 = ends_node[start[two]], ends_node[start[two] + 1]
    real = e1 != e2
    e1, e2, gc = e1[real], e2[real], 1.0 / resist[two][real]
    wk = sparse.coo_matrix((gc, (e1, e2)), shape=(n, n)).tocsr()
    wk = wk + wk.T
    p = np.full(n, np.nan)
    p[fixed] = value[fixed]
    idx = np.flatnonzero(key & ~fixed)
    fx = np.flatnonzero(fixed)
    lap = sparse.diags(np.asarray(wk.sum(axis=1)).ravel()) - wk
    p[idx] = spsolve(lap[idx][:, idx].tocsc(), source[idx] + wk[idx][:, fx] @ value[fx], permc_spec="MMD_AT_PLUS_A")
    # the nodes in between, from the junctions (path graphs: no fill)
    idx2 = np.flatnonzero(inner)
    if len(idx2):
        known = np.flatnonzero(key)
        lap2 = sparse.diags(np.asarray(w.sum(axis=1)).ravel()) - w
        rhs = w[idx2][:, known] @ p[known]
        p[idx2] = spsolve(lap2[idx2][:, idx2].tocsc(), rhs, permc_spec="MMD_AT_PLUS_A")
    return p


class Solved:
    def __init__(self, net: dict, eye) -> None:
        state, table = eye
        self.net = net
        traits = net["meta"].get("traits") or {}
        blood = float(traits["blood_flow_ul_min"]) / 60.0 if "blood_flow_ul_min" in traits else 44.0 / 60.0 * float(state["anat"]["eye"]["caliber"]) ** 3
        tree_p, per = tree_pressures(table, blood)
        n = len(net["x"])
        seg = np.flatnonzero(~net["drawn"])
        self.seg = seg
        a, b = net["a"][seg], net["b"][seg]
        touched = np.zeros(n, bool)
        touched[a] = True
        touched[b] = True
        on = {}
        for kind in (1, 2):
            m = np.zeros(n, bool)
            d = net["drawn"] & (net["kind"] == kind)
            m[net["a"][d]] = True
            m[net["b"][d]] = True
            on[kind] = m
        art = np.flatnonzero(touched & on[1] & ~on[2])
        vein = np.flatnonzero(touched & on[2])
        vp, vdist = pressure_on_tree(net["x"][vein], net["y"][vein], table, tree_p, 2)
        ap, adist = pressure_on_tree(net["x"][art], net["y"][art], table, tree_p, 1)
        half = net["side"] / 2 + net["margin"]
        box = (net["cx"] - half, net["cy"] - half, net["cx"] + half, net["cy"] + half)
        inflow = demand_to_roots(state, per, box, net["x"][art], net["y"][art])
        length = np.maximum(net["len3"][seg], 1e-6)
        self.radius = net["radius"][seg]
        g = conductance(self.radius, length, 0.36) * MMHG  # mm^3/s per mmHg
        self.info = {"arterial_roots": int(len(art)), "venous_roots": int(len(vein)), "blood_flow_of_the_eye_ul_min": round(60 * blood, 2), "inflow_given_ul_min": round(60 * float(inflow.sum()), 4),
                     "venous_root_pressure_mmhg (5 %, median, 95 %)": np.quantile(vp, [0.05, 0.5, 0.95]).round(2).tolist(), "arterial_tree_pressure_at_the_roots_mmhg (5 %, median, 95 %)": np.quantile(ap, [0.05, 0.5, 0.95]).round(2).tolist(),
                     "roots_farthest_from_the_node_table_um (venous, arterial)": [round(1000 * float(vdist.max()), 2), round(1000 * float(adist.max()), 2)]}
        self.q, self.p = {}, {}
        print('prepared', round(time.time() - T0, 1), 's', flush=True)
        for name in ("T1", "T2"):
            fixed = np.zeros(n, bool)
            value = np.zeros(n)
            source = np.zeros(n)
            fixed[vein] = True
            value[vein] = vp
            if name == "T1":
                source[art] = inflow
            else:
                fixed[art] = True
                value[art] = ap
            p = solve(n, a, b, g, source, fixed, value)
            q = g * (p[a] - p[b])
            ok = np.isfinite(q)
            net_out = np.bincount(a[ok], q[ok], n) - np.bincount(b[ok], q[ok], n)
            through = np.bincount(a[ok], np.abs(q[ok]), n) + np.bincount(b[ok], np.abs(q[ok]), n)
            freeb = np.isfinite(p) & ~fixed & (through > 1e-12)
            self.info[name] = {"not_solved_mm_field_proper": round(float(length[~ok & net["proper"][seg]].sum()), 3),
                               "largest_imbalance_over_throughput_at_a_free_node": float((np.abs(net_out[freeb] - source[freeb]) / through[freeb]).max()),
                               "into_the_veins_ul_min": round(-60 * float(net_out[vein][np.isfinite(net_out[vein])].sum()), 4),
                               "out_of_the_arterial_roots_ul_min": round(60 * float(net_out[art][np.isfinite(net_out[art])].sum()), 4)}
            if name == "T1":
                pa = p[art]
                self.info[name]["solved_pressure_at_arterial_roots_mmhg (5 %, median, 95 %, max)"] = np.r_[np.nanquantile(pa, [0.05, 0.5, 0.95]), np.nanmax(pa)].round(1).tolist()
            self.q[name], self.p[name] = q, p
            print('solved', name, round(time.time() - T0, 1), 's', flush=True)

    def speed(self, name: str) -> np.ndarray:
        return np.abs(self.q[name]) / (np.pi * np.maximum(self.radius - CELL_FREE, 0.25 * self.radius) ** 2)


def share_below(v: np.ndarray, ln: np.ndarray, limit: float) -> float:
    ok = np.isfinite(v)
    return float(ln[ok & (v < limit)].sum() / max(ln[ok].sum(), 1e-12))


def stats(sol: Solved, lonely_all: np.ndarray, name: str, speed: np.ndarray | None = None, region: np.ndarray | None = None) -> dict:
    net, seg = sol.net, sol.seg
    v = sol.speed(name) if speed is None else speed
    ln = net["len3"][seg]
    bed, role, proper = net["bed"][seg], net["role"][seg], (net["proper"][seg] if region is None else region[seg])
    cap = 2000 * net["radius"][seg] < 10.0
    lone = lonely_all[seg]
    r = np.hypot(net["mx"][seg], net["my"][seg])
    out = {}
    for b, label in ((1, "superficial"), (0, "nerve fibre layer")):
        sel = cap & (bed == b) & proper & np.isfinite(v)
        if sel.sum() < 20:
            continue
        ref = float(np.average(v[sel], weights=ln[sel]))
        m = lone & (bed == b) & np.isfinite(v)
        row = {"bed_mean_speed_mm_s (capillaries, field proper)": round(ref, 4), "bed_median_speed_mm_s": round(float(np.median(v[sel])), 4), "bed_mm": round(float(ln[sel].sum()), 2),
               "bed: share_of_length_below_a_tenth_of_its_mean": round(share_below(v[sel], ln[sel], 0.1 * ref), 4),
               "bed outside the kept parts: share_below_a_tenth": round(share_below(v[sel & ~lone], ln[sel & ~lone], 0.1 * ref), 4),
               "bed in the ring 1.5 to 3 mm: share_below_a_tenth_of_the_bed_mean": round(share_below(v[sel & (r >= 1.5) & (r < 3.0)], ln[sel & (r >= 1.5) & (r < 3.0)], 0.1 * ref), 4) if (sel & (r >= 1.5) & (r < 3.0)).sum() > 20 else None,
               "only order first keeps: mm (solved)": round(float(ln[m].sum()), 3), "only order first keeps: mm not solved": round(float(ln[lone & (bed == b) & ~np.isfinite(v)].sum()), 3),
               "only order first keeps: mean_speed_over_the_bed_mean": round(float(np.average(v[m], weights=ln[m]) / ref), 4) if m.any() else None,
               "only order first keeps: share_of_length_below_a_tenth_of_the_bed_mean (piece by piece)": round(share_below(v[m], ln[m], 0.1 * ref), 4) if m.any() else None,
               "only order first keeps: share_below_a_quarter": round(share_below(v[m], ln[m], 0.25 * ref), 4) if m.any() else None,
               "only order first keeps: share_below_a_hundredth": round(share_below(v[m], ln[m], 0.01 * ref), 4) if m.any() else None,
               "only order first keeps, in the field proper: mm; share_below_a_tenth": [round(float(ln[m & proper].sum()), 3), round(share_below(v[m & proper], ln[m & proper], 0.1 * ref), 4)] if (m & proper).any() else None}
        out[label] = row
    return out


def part_table(sol: Solved, lonely_all: np.ndarray, name: str) -> tuple[list[dict], dict]:
    """The superficial parts that only order first keeps, each with what joins it to the rest and the blood through that."""
    net, seg = sol.net, sol.seg
    v, q = sol.speed(name), sol.q[name]
    ln = net["len3"][seg]
    pos = np.full(len(net["a"]), -1, np.int64)
    pos[seg] = np.arange(len(seg))
    cap = 2000 * net["radius"][seg] < 10.0
    sel = cap & (net["bed"][seg] == 1) & net["proper"][seg] & np.isfinite(v)
    ref = float(np.average(v[sel], weights=ln[sel]))
    idx_all = np.flatnonzero(lonely_all & ~net["drawn"] & (net["bed"] == 1))
    ps = L.parts(net, idx_all)
    node_part = np.full(len(net["x"]), -1, np.int64)
    in_part = np.zeros(len(net["a"]), bool)
    in_part[idx_all] = True
    for k, p in enumerate(ps):
        node_part[p["nodes"]] = k
    rows = []
    a_all, b_all = net["a"], net["b"]
    out_idx = np.flatnonzero(~in_part & ~net["drawn"])
    pa, pb = node_part[a_all[out_idx]], node_part[b_all[out_idx]]
    drawn_idx = np.flatnonzero(net["drawn"])
    drawn_touch = np.r_[node_part[a_all[drawn_idx]], node_part[b_all[drawn_idx]]]
    drawn_kind2 = np.r_[net["kind"][drawn_idx], net["kind"][drawn_idx]]
    for k, p in enumerate(ps):
        s = pos[p["idx"]]
        okp = np.isfinite(v[s])
        t = out_idx[(pa == k) | (pb == k)]
        qt = q[pos[t]]
        into = np.where(pa[(pa == k) | (pb == k)] == k, -qt, qt)  # flow a->b positive; into the part when the part is at b
        both_ends = (pa[(pa == k) | (pb == k)] == k) & (pb[(pa == k) | (pb == k)] == k)
        link = net["role"][t] == L.LINK
        own = (net["bed"][t] == 1) & ~link
        bed0 = (net["bed"][t] == 0) & ~link
        other = ~link & ~own & ~bed0
        mean = float(np.average(v[s][okp], weights=ln[s][okp])) if okp.any() else float("nan")
        rows.append(dict(mm=round(p["mm"], 4), mm_field_proper=round(p["mm_field_proper"], 4), pieces=p["pieces"], box_diagonal_mm=round(p["box_diagonal_mm"], 4), across_mm=round(p["across_mm"], 4), x=round(p["x"], 3), y=round(p["y"], 3),
                         nearest_to_fovea_mm=round(p["nearest_to_fovea_mm"], 3), mean_speed_over_the_bed_mean=round(mean / ref, 4), share_below_a_tenth=round(share_below(v[s], ln[s], 0.1 * ref), 4),
                         joined_by=dict(links=int(link.sum()), its_own_bed=int(own.sum()), bed_0=int(bed0.sum()), other=int(other.sum()), drawn_vessels_at_its_nodes=int((drawn_touch == k).sum()), drawn_veins=int(((drawn_touch == k) & (drawn_kind2 == 2)).sum()), drawn_arteries=int(((drawn_touch == k) & (drawn_kind2 == 1)).sum()), pieces_with_both_ends_on_it=int(both_ends.sum())),
                         blood_in_pl_s=round(1e6 * float(np.nansum(np.maximum(into, 0.0))), 4), blood_out_pl_s=round(1e6 * float(np.nansum(np.maximum(-into, 0.0))), 4),
                         blood_through_links_pl_s=round(1e6 * float(np.nansum(np.abs(qt[link]))), 4), blood_through_its_own_bed_pl_s=round(1e6 * float(np.nansum(np.abs(qt[own]))), 4),
                         blood_through_other_pl_s=round(1e6 * float(np.nansum(np.abs(qt[other | bed0]))), 4)))
    tot = sum(r["mm"] for r in rows)
    summary = {"parts": len(rows), "mm": round(tot, 3), "bed_mean_speed_mm_s": round(ref, 4),
               "parts_with_a_link": int(sum(1 for r in rows if r["joined_by"]["links"] > 0)),
               "parts_on_links_and_nothing_else": int(sum(1 for r in rows if r["joined_by"]["links"] > 0 and r["joined_by"]["its_own_bed"] + r["joined_by"]["bed_0"] + r["joined_by"]["other"] + r["joined_by"]["drawn_vessels_at_its_nodes"] == 0)),
               "share_of_length_in_parts_on_links_and_nothing_else": round(sum(r["mm"] for r in rows if r["joined_by"]["links"] > 0 and r["joined_by"]["its_own_bed"] + r["joined_by"]["bed_0"] + r["joined_by"]["other"] + r["joined_by"]["drawn_vessels_at_its_nodes"] == 0) / max(tot, 1e-12), 4),
               "parts_with_no_link": int(sum(1 for r in rows if r["joined_by"]["links"] == 0)),
               "the stage's count (drawn vessels not looked at): parts_on_links_and_no_other_piece": int(sum(1 for r in rows if r["joined_by"]["links"] > 0 and r["joined_by"]["its_own_bed"] + r["joined_by"]["bed_0"] + r["joined_by"]["other"] == 0)),
               "the stage's count: share_of_length_in_such_parts": round(sum(r["mm"] for r in rows if r["joined_by"]["links"] > 0 and r["joined_by"]["its_own_bed"] + r["joined_by"]["bed_0"] + r["joined_by"]["other"] == 0) / max(tot, 1e-12), 4),
               "parts_that_sit_on_a_drawn_vessel": int(sum(1 for r in rows if r["joined_by"]["drawn_vessels_at_its_nodes"] > 0)),
               "share_of_length_in_parts_that_sit_on_a_drawn_vessel": round(sum(r["mm"] for r in rows if r["joined_by"]["drawn_vessels_at_its_nodes"] > 0) / max(tot, 1e-12), 4),
               "drawn_veins_and_arteries_at_the_parts (pieces of kind 2, kind 1)": [int(sum(r["joined_by"].get("drawn_veins", 0) for r in rows)), int(sum(r["joined_by"].get("drawn_arteries", 0) for r in rows))],
               "share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean": round(sum(r["mm"] for r in rows if r["mean_speed_over_the_bed_mean"] < 0.1) / max(tot, 1e-12), 4),
               "share_of_length_in_parts_at_0.1_to_0.5": round(sum(r["mm"] for r in rows if 0.1 <= r["mean_speed_over_the_bed_mean"] < 0.5) / max(tot, 1e-12), 4),
               "share_of_length_in_parts_above_0.5": round(sum(r["mm"] for r in rows if r["mean_speed_over_the_bed_mean"] >= 0.5) / max(tot, 1e-12), 4),
               "share_of_the_blood_through_links": round(sum(r["blood_through_links_pl_s"] for r in rows) / max(sum(r["blood_through_links_pl_s"] + r["blood_through_its_own_bed_pl_s"] + r["blood_through_other_pl_s"] for r in rows), 1e-30), 4)}
    return rows, summary


def main() -> None:
    args = sys.argv[1:]
    small = part_at = their = None
    if "--small" in args:
        k = args.index("--small")
        small = (args[k + 1], args[k + 2])
        del args[k : k + 3]
    if "--part" in args:
        k = args.index("--part")
        part_at = (float(args[k + 1]), float(args[k + 2]))
        del args[k : k + 3]
    if "--their-flow" in args:
        k = args.index("--their-flow")
        their = args[k + 1]
        del args[k : k + 2]
    out, eye_path, first_prefix, after_prefix = args[:4]
    with open(eye_path, "rb") as handle:
        eye = pickle.load(handle)
    first, after = L.load(first_prefix), L.load(after_prefix)
    nets = [first, after]
    if small:
        first_s, after_s = L.load(small[0]), L.load(small[1])
        nets += [first_s, after_s]
    L.give_ids(nets)
    lonely, cut = L.only_in(first, after)
    lonely &= ~cut
    sol = Solved(first, eye)
    res = {"seed": first["meta"]["seed"], "field": first["meta"]["field"], "solve": sol.info, "treatments": {}}
    for name in ("T1", "T2"):
        rows, summary = part_table(sol, lonely, name)
        res["treatments"][name] = {"pieces": stats(sol, lonely, name), "superficial_parts": summary, "all_parts": rows}
    v1, v2 = sol.speed("T1"), sol.speed("T2")
    okb = np.isfinite(v1) & np.isfinite(v2) & (first["bed"][sol.seg] == 1) & first["proper"][sol.seg]
    res["T1 against T2, superficial pieces of the field proper"] = {"correlation_of_log_speed": round(float(np.corrcoef(np.log(v1[okb] + 1e-9), np.log(v2[okb] + 1e-9))[0, 1]), 4),
                                                                   "median_of_T2_over_T1": round(float(np.median(v2[okb] / np.maximum(v1[okb], 1e-12))), 4)}
    if small:
        lonely_s, cut_s = L.only_in(first_s, after_s)
        lonely_s &= ~cut_s
        sol_s = Solved(first_s, eye)
        res["small_field"] = {"field": first_s["meta"]["field"], "solve": sol_s.info, "its own solve": {}, "read from the solve of the large field": {}}
        # the speed of every piece of the small network in the solve of the large one (partner by the two ends)
        order = np.argsort(first["pid"][sol.seg])
        sorted_pid = first["pid"][sol.seg][order]
        at = np.searchsorted(sorted_pid, first_s["pid"][sol_s.seg])
        at = np.clip(at, 0, len(sorted_pid) - 1)
        found = sorted_pid[at] == first_s["pid"][sol_s.seg]
        res["small_field"]["pieces_of_the_small_field_with_a_partner_in_the_large (not drawn)"] = [int(found.sum()), int(len(found))]
        for name in ("T1", "T2"):
            rows, summary = part_table(sol_s, lonely_s, name)
            res["small_field"]["its own solve"][name] = {"pieces": stats(sol_s, lonely_s, name), "superficial_parts": summary, "all_parts": rows}
            big = np.where(found, sol.speed(name)[order][at], np.nan)
            res["small_field"]["read from the solve of the large field"][name] = {"pieces": stats(sol_s, lonely_s, name, speed=big)}
            own = sol_s.speed(name)
            both = np.isfinite(big) & np.isfinite(own) & (first_s["bed"][sol_s.seg] == 1) & first_s["proper"][sol_s.seg]
            ratio = big[both] / np.maximum(own[both], 1e-12)
            res["small_field"]["read from the solve of the large field"][name]["superficial pieces of the small field proper: large-field speed over own speed (5 %, 25 %, median, 75 %, 95 %)"] = np.quantile(ratio, [0.05, 0.25, 0.5, 0.75, 0.95]).round(3).tolist()
            lone_both = both & lonely_s[sol_s.seg]
            if lone_both.any():
                res["small_field"]["read from the solve of the large field"][name]["the kept pieces: the same (5 %, 25 %, median, 75 %, 95 %)"] = np.quantile(big[lone_both] / np.maximum(own[lone_both], 1e-12), [0.05, 0.25, 0.5, 0.75, 0.95]).round(3).tolist()
    if part_at is not None:
        net, seg = first, sol.seg
        idx_all = np.flatnonzero(lonely & ~net["drawn"] & (net["bed"] == 1))
        ps = L.parts(net, idx_all)
        k = int(np.argmin([np.hypot(p["x"] - part_at[0], p["y"] - part_at[1]) - 0.0 for p in ps]))
        p = ps[k]
        pos = np.full(len(net["a"]), -1, np.int64)
        pos[seg] = np.arange(len(seg))
        in_part_node = np.zeros(len(net["x"]), bool)
        in_part_node[p["nodes"]] = True
        in_part = np.zeros(len(net["a"]), bool)
        in_part[p["idx"]] = True
        t = np.flatnonzero(~in_part & (in_part_node[net["a"]] | in_part_node[net["b"]]))
        theirs = None
        if their:
            f = np.load(their)
            theirs = np.full(len(net["a"]), np.nan)
            theirs[f["segment"]] = f["flow"]
        joins = []
        for i in t:
            at_b = bool(in_part_node[net["b"][i]])
            both = bool(in_part_node[net["a"][i]] and in_part_node[net["b"][i]])
            sign = -1.0 if (in_part_node[net["a"][i]] and not at_b) else 1.0
            node = net["b"][i] if at_b else net["a"][i]
            far = net["a"][i] if at_b else net["b"][i]
            row = dict(piece=int(i), role=int(net["role"][i]), bed=int(net["bed"][i]), kind=int(net["kind"][i]), lumen_um=round(2000 * float(net["radius"][i]), 2), piece_mm=round(float(net["len3"][i]), 4), vessel=int(net["link"][i]),
                       at=[round(float(net["x"][node]), 4), round(float(net["y"][node]), 4), round(1000 * float(net["z"][node]), 1)], both_ends_on_the_part=both,
                       drawn=bool(net["drawn"][i]), partner_in_order_after=bool(not lonely[i]))
            if not net["drawn"][i]:
                for name in ("T1", "T2"):
                    row[f"into_the_part_pl_s_{name}"] = round(1e6 * sign * float(sol.q[name][pos[i]]), 4)
                    row[f"pressure_mmhg_{name} (on the part, at the other end)"] = [round(float(sol.p[name][node]), 3), round(float(sol.p[name][far]), 3)]
                if theirs is not None:
                    row["into_the_part_pl_s_second_judge"] = round(1e6 * sign * float(theirs[i]), 4)
            joins.append(row)
        s = pos[p["idx"]]
        ln = net["len3"][p["idx"]]
        block = {"part": L.strip(p), "joining_pieces": joins, "by_role": {}}
        for name in ("T1", "T2"):
            v = sol.speed(name)
            cap = 2000 * net["radius"][seg] < 10.0
            sel = cap & (net["bed"][seg] == 1) & net["proper"][seg] & np.isfinite(v)
            ref = float(np.average(v[sel], weights=ln_all[sel])) if (ln_all := net["len3"][seg]) is not None else None
            into = np.array([j.get(f"into_the_part_pl_s_{name}", 0.0) for j in joins if not j["both_ends_on_the_part"]])
            block[name] = {"bed_mean_speed_mm_s": round(ref, 4), "part_mean_speed_mm_s": round(float(np.average(v[s], weights=ln)), 5), "part_mean_over_bed_mean": round(float(np.average(v[s], weights=ln)) / ref, 4),
                           "share_of_the_part_below_a_tenth": round(share_below(v[s], ln, 0.1 * ref), 4), "blood_in_pl_s": round(float(into[into > 0].sum()), 4), "blood_out_pl_s": round(float(-into[into < 0].sum()), 4),
                           "pressure_on_the_part_mmhg (min, median, max)": [round(float(np.nanmin(sol.p[name][p["nodes"]])), 3), round(float(np.nanmedian(sol.p[name][p["nodes"]])), 3), round(float(np.nanmax(sol.p[name][p["nodes"]])), 3)],
                           "median_flow_of_a_superficial_capillary_pl_s": round(1e6 * float(np.median(np.abs(sol.q[name][sel]))), 4), "pieces_of_the_part_speed_quantiles_over_bed_mean (5, 25, 50, 75, 95 %)": (np.quantile(v[s], [0.05, 0.25, 0.5, 0.75, 0.95]) / ref).round(4).tolist()}
        if theirs is not None:
            vt = np.abs(theirs[seg]) / (np.pi * np.maximum(sol.radius - CELL_FREE, 0.25 * sol.radius) ** 2)
            cap = 2000 * net["radius"][seg] < 10.0
            sel = cap & (net["bed"][seg] == 1) & net["proper"][seg] & np.isfinite(vt)
            ref = float(np.average(vt[sel], weights=net["len3"][seg][sel]))
            block["second judge's solve (its saved flows, read by my code)"] = {"bed_mean_speed_mm_s": round(ref, 4), "part_mean_over_bed_mean": round(float(np.average(vt[s], weights=ln)) / ref, 4), "share_of_the_part_below_a_tenth": round(share_below(vt[s], ln, 0.1 * ref), 4),
                                                                              "correlation_of_log_flow_with_my_T1 (pieces not drawn)": round(float(np.corrcoef(np.log(np.abs(theirs[seg][np.isfinite(theirs[seg]) & np.isfinite(sol.q['T1'])]) + 1e-12), np.log(np.abs(sol.q['T1'][np.isfinite(theirs[seg]) & np.isfinite(sol.q['T1'])]) + 1e-12))[0, 1]), 4),
                                                                              "median_of_abs_flow_mine_T1_over_theirs": round(float(np.nanmedian(np.abs(sol.q['T1']) / np.maximum(np.abs(theirs[seg]), 1e-15))), 4)}
        for role in sorted(set(j["role"] for j in joins)):
            js = [j for j in joins if j["role"] == role]
            block["by_role"][str(role)] = {"pieces": len(js), "of_them_with_both_ends_on_the_part": int(sum(j["both_ends_on_the_part"] for j in js)), "beds": sorted(set(j["bed"] for j in js)),
                                           "lumen_um (min, max)": [min(j["lumen_um"] for j in js), max(j["lumen_um"] for j in js)],
                                           "sum_abs_into_T1_pl_s": round(sum(abs(j.get("into_the_part_pl_s_T1", 0.0)) for j in js if not j["both_ends_on_the_part"]), 4),
                                           "sum_abs_into_T2_pl_s": round(sum(abs(j.get("into_the_part_pl_s_T2", 0.0)) for j in js if not j["both_ends_on_the_part"]), 4)}
        res["the_part_by_hand"] = block
    json.dump(res, open(out, "w"), indent=1, default=float)
    for name in ("T1", "T2"):
        t = res["treatments"][name]
        s = t["pieces"].get("superficial", {})
        print(name, "| bed mean", s.get("bed_mean_speed_mm_s (capillaries, field proper)"), "bed below a tenth", s.get("bed: share_of_length_below_a_tenth_of_its_mean"), "| kept mm", s.get("only order first keeps: mm (solved)"),
              "below a tenth", s.get("only order first keeps: share_of_length_below_a_tenth_of_the_bed_mean (piece by piece)"), "mean/bed", s.get("only order first keeps: mean_speed_over_the_bed_mean"), "| parts", t["superficial_parts"])
    if small:
        for where in ("its own solve", "read from the solve of the large field"):
            for name in ("T1", "T2"):
                s = res["small_field"][where][name]["pieces"].get("superficial", {})
                print("small field,", where, name, "| bed below a tenth", s.get("bed: share_of_length_below_a_tenth_of_its_mean"), "| kept mm", s.get("only order first keeps: mm (solved)"), "below a tenth", s.get("only order first keeps: share_of_length_below_a_tenth_of_the_bed_mean (piece by piece)"))


if __name__ == "__main__":
    main()
