"""E8: one planar capillary bed on the real trees of an eye, wired in two ways.

    python e8_line_ports.py SEED OUT_JSON

The bed: a honeycomb (Voronoi edges of a jittered lattice, about 27 mm/mm2, lumen 6.5 um)
over the 3 mm field at the fovea plus 0.4 mm, outside the capillary-free zone (0.69 of the
engine's outline). The trees: the node table of the eye. One bed takes a third of the blood
that the tissue of the field asks for (three beds in the macula); SD over mean and the shares
below a part of the mean speed do not depend on that number.

Wiring "points" (as the three prototypes): the bed meets the trees at single places. Arterial
nodes that carry tissue are thinned to 0.11 mm apart, tips first, and each kept place brings
the blood of the places it replaced; venous ones to 0.15 mm, at pressure 0. A place is tied to
the nearest junction of the bed by one capillary.

Wiring "lines" with a cut (um at average calibre): every drawn vessel below the cut is part of
the bed. Wherever a capillary of the bed crosses it in projection the two join. Its blood
enters where it leaves a vessel at or above the cut (flow given: the flow of the node table),
or, for a vein, leaves there (pressure 0). Its tip is tied to the nearest junction. Tissue
that hangs directly on vessels at or above the cut is served by single places on them, as in
"points". An arterial and a venous twig below the cut do not join where they cross.
Variant "lines, apart": a capillary does not join a twig within `apart` (mm) of a twig of the
other kind, so that no capillary is a short cut from an arteriole to a venule.
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve
from scipy.spatial import Voronoi, cKDTree

from vivarium_eye_vessels.retina import geometry, plexus

HERE = Path(__file__).resolve().parent
seed, out_path = int(sys.argv[1]), sys.argv[2]
PLASMA, MMHG, BASE_UM, CELL_FREE = 1.2e-3, 133.322, 6.5, 0.0009
HALF, INNER = 1.9, 1.2
SPACING = 0.0773
G = geometry.parameters(None)


def relative_viscosity(d_um, h=0.40):
    d = np.maximum(np.asarray(d_um, float), 3.0)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    tail = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + tail) + tail
    shape = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1.0 - h) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * shape) * shape


eye = pickle.load(open(HERE / "eyes" / f"eye{seed}.pkl", "rb"))
nodes = eye["nodes"]
tx, ty = nodes["x"].to_numpy(), nodes["y"].to_numpy()
par = nodes["parent"].to_numpy().astype(int)
vt = nodes["vtype"].to_numpy().astype(int)
tflow = nodes["flow"].to_numpy()
trad = nodes["radius"].to_numpy()
nt = len(nodes)
has = par >= 0
d_avg = np.where(vt == 1, geometry.diameter_um(tflow, 1, G), geometry.diameter_um(tflow, 2, G))
child_flow = np.zeros(nt)
np.add.at(child_flow, par[has], tflow[has])
leak = np.maximum(tflow - child_flow, 0.0)
kids = np.bincount(par[has], minlength=nt)
SCALE = (0.7333 / float(eye["weight"].sum())) / 3.0  # mm^3/s per mm^2 of demand, one bed of three
in_box = (np.abs(tx) <= HALF) & (np.abs(ty) <= HALF)

# ---- the bed
rng = np.random.default_rng([seed, 808])
rows = np.arange(-HALF - 0.3, HALF + 0.3, SPACING * np.sqrt(3) / 2)
pts = []
for i, yy in enumerate(rows):
    xx = np.arange(-HALF - 0.3 + (i % 2) * SPACING / 2, HALF + 0.3, SPACING)
    pts.append(np.column_stack([xx, np.full_like(xx, yy)]))
pts = np.vstack(pts)
pts = pts + rng.uniform(-0.28, 0.28, pts.shape) * SPACING
vor = Voronoi(pts)
V = vor.vertices
ridges = np.array([r for r in vor.ridge_vertices if r[0] >= 0 and r[1] >= 0])
theta = np.arctan2(V[:, 1], V[:, 0])
zone = 0.69 * plexus.avascular_zone_radius(eye["anat"], theta)
okv = (np.abs(V[:, 0]) <= HALF) & (np.abs(V[:, 1]) <= HALF) & (np.hypot(V[:, 0], V[:, 1]) > zone)
ridges = ridges[okv[ridges[:, 0]] & okv[ridges[:, 1]]]
while True:  # no blind ends inside the box (the ring round the zone is what is left of the cut cells)
    deg = np.bincount(ridges.ravel(), minlength=len(V))
    edge_touch = (np.abs(V[:, 0]) > HALF - 0.05) | (np.abs(V[:, 1]) > HALF - 0.05)
    blind = (deg[ridges[:, 0]] == 1) & ~edge_touch[ridges[:, 0]] | (deg[ridges[:, 1]] == 1) & ~edge_touch[ridges[:, 1]]
    if not blind.any():
        break
    ridges = ridges[~blind]
used = np.unique(ridges)
remap = np.full(len(V), -1)
remap[used] = np.arange(len(used))
MV = V[used]
ME = remap[ridges]
mesh_len_density = float(np.hypot(*(MV[ME[:, 0]] - MV[ME[:, 1]]).T).sum() / (2 * HALF) ** 2)
mesh_tree = cKDTree(MV)


def thin(ids: np.ndarray, priority: np.ndarray, apart: float, forbid: np.ndarray | None = None, forbid_d: float = 0.0) -> np.ndarray:
    """Keep places in the order of priority, none within `apart` of one kept before."""
    order = ids[np.argsort(-priority[ids], kind="stable")]
    kept: list[int] = []
    pos = np.column_stack([tx, ty])
    taken = np.zeros((0, 2))
    ftree = cKDTree(pos[forbid]) if forbid is not None and len(forbid) else None
    for i in order:
        if ftree is not None and ftree.query(pos[i])[0] < forbid_d:
            continue
        if len(taken) and np.min(np.hypot(*(taken - pos[i]).T)) < apart:
            continue
        kept.append(int(i))
        taken = np.vstack([taken, pos[i]])
    return np.array(kept, dtype=int)


def places(candidates_a: np.ndarray, candidates_v: np.ndarray):
    """Point places on the trees: feeding ones with the flow they bring, draining ones."""
    prio = (kids == 0) * 10.0 + rng.uniform(0, 1, nt)
    fa = thin(candidates_a, prio, 0.11)
    fv = thin(candidates_v, prio, 0.15, forbid=fa, forbid_d=0.108)
    inflow = np.zeros(len(fa))
    if len(fa) and len(candidates_a):
        _, near = cKDTree(np.column_stack([tx[fa], ty[fa]])).query(np.column_stack([tx[candidates_a], ty[candidates_a]]))
        np.add.at(inflow, near, SCALE * leak[candidates_a])
    return fa, inflow, fv


def run(cut: float | None, apart: float = 0.0) -> dict:
    X = [MV[:, 0]]
    Y = [MV[:, 1]]
    count = len(MV)
    ea, eb, er, ek = [], [], [], []  # edges: ends, radius (mm), kind 0 capillary of the bed, 1 twig artery, 2 twig vein, 3 tie

    def add_nodes(x, y):
        nonlocal count
        x = np.atleast_1d(np.asarray(x, float))
        X.append(x)
        Y.append(np.atleast_1d(np.asarray(y, float)))
        ids = np.arange(count, count + len(x))
        count += len(x)
        return ids

    inflow_nodes, inflow_vals, fixed_nodes = [], [], []
    dem = has & in_box & (d_avg < cut) if cut else np.zeros(nt, bool)
    kept_nodes = in_box & ~dem
    # single places on vessels that stay drawn
    cand_a = np.flatnonzero(kept_nodes & (vt == 1) & (leak > 0))
    cand_v = np.flatnonzero(kept_nodes & (vt == 2) & (leak > 0))
    fa, fin, fv = places(cand_a, cand_v)
    for group, is_art in ((fa, True), (fv, False)):
        if len(group):
            ids = add_nodes(tx[group], ty[group])
            _, near = mesh_tree.query(np.column_stack([tx[group], ty[group]]))
            ea.extend(ids); eb.extend(near); er.extend([0.5e-3 * BASE_UM] * len(ids)); ek.extend([3] * len(ids))
            if is_art:
                inflow_nodes.extend(ids); inflow_vals.extend(fin)
            else:
                fixed_nodes.extend(ids)
    mesh_pieces = [(ME[:, 0], ME[:, 1])]
    n_join = 0
    if cut:
        seg = np.flatnonzero(dem)
        P1 = np.column_stack([tx[par[seg]], ty[par[seg]]])
        P2 = np.column_stack([tx[seg], ty[seg]])
        node_of = {}  # tree node -> graph node
        tn = np.unique(np.concatenate([seg, par[seg]]))
        gids = add_nodes(tx[tn], ty[tn])
        node_of = dict(zip(tn.tolist(), gids.tolist()))
        # crossings of bed capillaries with twigs
        A1, A2 = MV[ME[:, 0]], MV[ME[:, 1]]
        d1 = A2 - A1
        hits_e, hits_s, hits_t, hits_u = [], [], [], []
        for s0 in range(0, len(seg), 400):
            sl = slice(s0, s0 + 400)
            d2 = (P2[sl] - P1[sl])
            den = d1[:, None, 0] * d2[None, :, 1] - d1[:, None, 1] * d2[None, :, 0]
            w = P1[sl][None, :, :] - A1[:, None, :]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (w[..., 0] * d2[None, :, 1] - w[..., 1] * d2[None, :, 0]) / den
                u = (w[..., 0] * d1[:, None, 1] - w[..., 1] * d1[:, None, 0]) / den
            hit = (np.abs(den) > 1e-18) & (t > 0.02) & (t < 0.98) & (u >= 0) & (u < 1)
            ie, isg = np.nonzero(hit)
            hits_e.append(ie); hits_s.append(isg + s0); hits_t.append(t[ie, isg]); hits_u.append(u[ie, isg])
        he, hs, ht, hu = (np.concatenate(v) for v in (hits_e, hits_s, hits_t, hits_u))
        hx, hy = A1[he, 0] + ht * d1[he, 0], A1[he, 1] + ht * d1[he, 1]
        if apart > 0 and len(he):
            # not within `apart` of a drawn vessel of the other kind
            other = {1: cKDTree(np.column_stack([tx[in_box & (vt == 2)], ty[in_box & (vt == 2)]])), 2: cKDTree(np.column_stack([tx[in_box & (vt == 1)], ty[in_box & (vt == 1)]]))}
            keep = np.ones(len(he), bool)
            for k in (1, 2):
                sel = vt[seg[hs]] == k
                keep[sel] = other[k].query(np.column_stack([hx[sel], hy[sel]]))[0] >= apart
            he, hs, ht, hu, hx, hy = he[keep], hs[keep], ht[keep], hu[keep], hx[keep], hy[keep]
        n_join = int(len(he))
        jid = add_nodes(hx, hy)
        # cut the bed capillaries at their joins
        order = np.lexsort((ht, he))
        he_o, jid_o = he[order], jid[order]
        first = np.r_[True, he_o[1:] != he_o[:-1]]
        last = np.r_[he_o[1:] != he_o[:-1], True]
        untouched = np.ones(len(ME), bool)
        untouched[he] = False
        pa = [ME[untouched, 0]]; pb = [ME[untouched, 1]]
        pa.append(ME[he_o[first], 0]); pb.append(jid_o[first])
        pa.append(jid_o[:-1][~last[:-1]]); pb.append(jid_o[1:][~last[:-1]])
        pa.append(jid_o[last]); pb.append(ME[he_o[last], 1])
        mesh_pieces = [(np.concatenate(pa), np.concatenate(pb))]
        # cut the twigs at their joins
        order = np.lexsort((hu, hs))
        hs_o, jid_o = hs[order], jid[order]
        start = np.array([node_of[i] for i in par[seg]])
        end = np.array([node_of[i] for i in seg])
        touched = np.zeros(len(seg), bool)
        touched[hs] = True
        k_of = vt[seg]
        r_of = trad[seg]
        ea.extend(start[~touched]); eb.extend(end[~touched]); er.extend(r_of[~touched]); ek.extend(k_of[~touched])
        if len(hs_o):
            first = np.r_[True, hs_o[1:] != hs_o[:-1]]
            last = np.r_[hs_o[1:] != hs_o[:-1], True]
            ea.extend(start[hs_o[first]]); eb.extend(jid_o[first]); er.extend(r_of[hs_o[first]]); ek.extend(k_of[hs_o[first]])
            mid = ~last[:-1]
            ea.extend(jid_o[:-1][mid]); eb.extend(jid_o[1:][mid]); er.extend(r_of[hs_o[:-1][mid]]); ek.extend(k_of[hs_o[:-1][mid]])
            ea.extend(jid_o[last]); eb.extend(end[hs_o[last]]); er.extend(r_of[hs_o[last]]); ek.extend(k_of[hs_o[last]])
        # where a twig leaves a vessel that stays drawn: flow given (artery) or pressure 0 (vein)
        root = seg[~dem[par[seg]]]
        for i in root:
            g = node_of[int(par[i])]
            if vt[i] == 1:
                inflow_nodes.append(g); inflow_vals.append(SCALE * tflow[i])
            else:
                fixed_nodes.append(g)
        # tips are tied to the bed
        tips = seg[kids[seg] == 0]
        if len(tips):
            _, near = mesh_tree.query(np.column_stack([tx[tips], ty[tips]]))
            ea.extend([node_of[int(i)] for i in tips]); eb.extend(near); er.extend([0.5e-3 * BASE_UM] * len(tips)); ek.extend([3] * len(tips))
    ma, mb = mesh_pieces[0]
    a = np.concatenate([ma, np.array(ea, dtype=int)])
    b = np.concatenate([mb, np.array(eb, dtype=int)])
    radius = np.concatenate([np.full(len(ma), 0.5e-3 * BASE_UM), np.array(er, float)])
    kind = np.concatenate([np.zeros(len(ma), int), np.array(ek, dtype=int)])
    x, y = np.concatenate(X), np.concatenate(Y)
    n = count
    length = np.maximum(np.hypot(x[a] - x[b], y[a] - y[b]), 1e-6)
    inflow = np.zeros(n)
    np.add.at(inflow, np.array(inflow_nodes, dtype=int), np.array(inflow_vals, float))
    fixed = np.zeros(n, bool)
    fixed[np.array(fixed_nodes, dtype=int)] = True
    inflow[fixed] = 0.0
    _, label = csgraph.connected_components(sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    has_sink = np.zeros(label.max() + 1, bool)
    has_sink[label[fixed]] = True
    in_graph = np.zeros(n, bool)
    in_graph[a] = True; in_graph[b] = True
    solvable = in_graph & has_sink[label]
    unknown = solvable & ~fixed
    index = np.full(n, -1)
    index[unknown] = np.arange(unknown.sum())
    ok = solvable[a] & solvable[b]
    g = np.pi * radius**4 / (8.0 * PLASMA * relative_viscosity(2e3 * radius) * length)
    ia, ib, gg = index[a[ok]], index[b[ok]], g[ok]
    k = int(unknown.sum())
    diag = np.zeros(k)
    rws, cls, vls = [np.arange(k)], [np.arange(k)], []
    for i, j in ((ia, ib), (ib, ia)):
        live = i >= 0
        np.add.at(diag, i[live], gg[live])
        bth = live & (j >= 0)
        rws.append(i[bth]); cls.append(j[bth]); vls.append(-gg[bth])
    mat = sparse.csr_matrix((np.concatenate([diag] + vls), (np.concatenate(rws), np.concatenate(cls))), shape=(k, k))
    p = np.zeros(n)
    p[unknown] = spsolve(mat.tocsc(), inflow[unknown])
    q = np.zeros(len(a))
    q[ok] = g[ok] * (p[a[ok]] - p[b[ok]])
    # capillaries: pieces of the bed and ties, joined through nodes where exactly two vessels meet
    cap_edge = (kind == 0) | (kind == 3)
    deg = np.bincount(np.concatenate([a, b]), minlength=n)
    port = fixed | (inflow > 0)
    ends = np.concatenate([a[cap_edge], b[cap_edge]])
    m = int(cap_edge.sum())
    which = np.concatenate([np.arange(m), np.arange(m)])
    through = (deg[ends] == 2) & ~port[ends]
    e2, w2 = ends[through], which[through]
    o = np.argsort(e2, kind="stable")
    e2, w2 = e2[o], w2[o]
    same = e2[:-1] == e2[1:]
    pa2, pb2 = w2[:-1][same], w2[1:][same]
    _, strand = csgraph.connected_components(sparse.coo_matrix((np.ones(len(pa2)), (pa2, pb2)), shape=(m, m)), directed=False)
    ns = strand.max() + 1
    L = length[cap_edge]
    aq = np.abs(q[cap_edge])
    s_len = np.bincount(strand, L, ns)
    s_q = np.bincount(strand, aq * L, ns) / s_len
    mx, my = 0.5 * (x[a] + x[b])[cap_edge], 0.5 * (y[a] + y[b])[cap_edge]
    s_x, s_y = np.bincount(strand, mx * L, ns) / s_len, np.bincount(strand, my * L, ns) / s_len
    inner = (np.abs(s_x) <= INNER) & (np.abs(s_y) <= INNER)
    v = s_q[inner] / (np.pi * (0.5e-3 * BASE_UM) ** 2)
    vr = s_q[inner] / (np.pi * (0.5e-3 * BASE_UM - CELL_FREE) ** 2)
    Lc = s_len[inner]
    mean_lw = float(np.average(v, weights=Lc))
    fed = inflow > 0
    twig = (kind == 1) | (kind == 2)
    jn = (deg >= 3) & (np.abs(x) <= INNER) & (np.abs(y) <= INNER)
    return {
        "bed_mm_per_mm2": mesh_len_density,
        "feeding_places_single_per_mm2": float(len(fa) / (2 * HALF) ** 2),
        "draining_places_single_per_mm2": float(len(fv) / (2 * HALF) ** 2),
        "joins_of_capillaries_with_twigs_per_mm2": float(n_join / (2 * HALF) ** 2),
        "twig_length_in_the_bed_mm_per_mm2": float(length[twig].sum() / (2 * HALF) ** 2),
        "capillaries_in_centre": int(inner.sum()),
        "capillary_between_junctions_um": float(1e3 * Lc.mean()),
        "share_of_junctions_with_four_or_more": float((deg[jn] >= 4).mean()),
        "flow_pl_s_mean": float(1e6 * s_q[inner].mean()),
        "flow_pl_s_median": float(1e6 * np.median(s_q[inner])),
        "speed_rbc_mean_mm_s": float(vr.mean()),
        "cv_speed_per_vessel": float(v.std() / v.mean()),
        "cv_speed_by_length": float(np.sqrt(np.average((v - mean_lw) ** 2, weights=Lc)) / mean_lw),
        "share_length_below_0.1_of_mean_speed": float(Lc[v < 0.1 * mean_lw].sum() / Lc.sum()),
        "share_length_below_0.25_of_mean_speed": float(Lc[v < 0.25 * mean_lw].sum() / Lc.sum()),
        "share_length_below_0.5_of_mean_speed": float(Lc[v < 0.5 * mean_lw].sum() / Lc.sum()),
        "share_length_above_3_of_mean_speed": float(Lc[v > 3 * mean_lw].sum() / Lc.sum()),
        "pressure_at_feeding_places_mmhg_flow_weighted": float(np.average(p[fed], weights=inflow[fed]) / MMHG),
        "pressure_at_feeding_places_mmhg_max": float(p[fed].max() / MMHG),
        "inflow_mm3_s_per_mm2": float(inflow.sum() / (2 * HALF) ** 2),
        "inflow_without_a_drain_share": float(inflow[~solvable].sum() / max(inflow.sum(), 1e-30)),
        "share_of_inflow_through_twigs": float(sum(v for g_, v in zip(inflow_nodes, inflow_vals) if g_ >= len(MV) + len(fa) + len(fv)) / max(inflow.sum(), 1e-30)) if cut else 0.0,
    }


res = {"seed": seed, "caliber": float(eye["anat"]["eye"]["caliber"]), "runs": {}}
res["runs"]["points"] = run(None)
for cut in (12.0, 15.0, 20.0):
    res["runs"][f"lines_cut_{cut:.0f}"] = run(cut)
    res["runs"][f"lines_cut_{cut:.0f}_apart_0.05"] = run(cut, apart=0.05)
res["runs"]["lines_cut_15_apart_0.08"] = run(15.0, apart=0.08)
json.dump(res, open(out_path, "w"), indent=1)
keys = ("joins_of_capillaries_with_twigs_per_mm2", "flow_pl_s_mean", "cv_speed_per_vessel", "cv_speed_by_length", "share_length_below_0.1_of_mean_speed", "share_length_below_0.25_of_mean_speed", "share_length_above_3_of_mean_speed", "pressure_at_feeding_places_mmhg_flow_weighted", "capillary_between_junctions_um")
print(seed, "bed", round(res["runs"]["points"]["bed_mm_per_mm2"], 1), "mm/mm2")
for name, r in res["runs"].items():
    print(f"  {name:28s}", {k: round(r[k], 3) for k in keys})
