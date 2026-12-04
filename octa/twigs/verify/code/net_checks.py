"""Verification, part 3: what the recommended rule does to one network, checked with my own code.

    run.sh verify/code/net_checks.py DESIGN EYE [RULE]     -> verify/work/net_checks_DESIGN_EYE_RULE.json

The rule is applied with the colleague's twigs.apply (the thing under test). Everything that looks at the
result is mine: the drawn pieces are put on the rows of the node table by my own search, on the network as
delivered (a rule keeps the rows of the segment table and their order, so the same piece is the same row
afterwards).

A. What changed: nodes moved, pieces whose bed, lumen or role changed, the length of the treated pieces
   before and after, pieces that became shorter than 1 um or more than twice as long, and the sharpest
   turns between two consecutive treated pieces before and after (the jog of note N4).
B. Flow, with boundary conditions that are NOT the colleague's: the whole network of the field is one
   network of Poiseuille conductances (hemo.py: in vivo viscosity of Pries and Secomb; haematocrit 0.42 in
   drawn vessels, 0.36 elsewhere; true three-dimensional lengths). Every node of a drawn piece of 20 um or
   more (lumen in an eye of average calibre) is held at the pressure of its tree there (the node table
   solved by Poiseuille with the nominal flows, from 62 mmHg at the arterial and 18 mmHg at the venous
   root: section 5.4 of the specification). Nothing else is given: the twigs below 20 um and the beds take
   what these pressures drive through them. The same held nodes and pressures before and after the rule.
   Read: blood that leaves the held arterial nodes; capillary flow per bed (flow times length, summed) and
   its distribution over tiles of 0.5 mm; speed in the capillaries of each bed.
C. Targets of section 4 with the label cut at 15 um, before and after: kept length in the superficial bed,
   kept vessels across the 1.2 mm circle, twigs below the cut where they leave a kept vessel (all, and those
   whose kept vessel still lies in the superficial bed), artery-vein crossings among kept vessels of the
   superficial bed, and how many of them have lumens that overlap in depth.
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "code"))  # the colleague's twigs.py
sys.path.insert(0, str(OCTA / "design/growth/proto"))
import hemo  # noqa: E402
import twigs as T  # noqa: E402

PREFIX = {"lobules": str(OCTA / "round2/lobules/networks/{eye}_fovea{mm}mm"), "fitted": str(OCTA / "round2/fitted/networks/{eye}_fovea{mm}mm"), "sprouts": str(OCTA / "round2/sprouts/networks/eye{eye}_{mm}mm_fovea")}


def eye_table(seed: int):
    return pickle.loads((HERE / "work" / "eyes" / f"eye{seed}.pkl").read_bytes())


def on_rows(net: T.Network, eye) -> dict:
    """Every drawn piece (role "drawn vessel") on its row of the node table: my own search."""
    seg, nodes = net.segments, net.nodes
    roles = net.meta["roles"]
    drawn = np.nonzero(seg["role"].to_numpy() == roles.index("drawn vessel"))[0]
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    a, b = seg["a"].to_numpy()[drawn], seg["b"].to_numpy()[drawn]
    mid = np.c_[0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])]
    ex, ey = eye["x"].to_numpy(float), eye["y"].to_numpy(float)
    par = eye["parent"].to_numpy().astype(int)
    vt = eye["vtype"].to_numpy().astype(int)
    rows = np.nonzero(par >= 0)[0]
    lo, hi = mid.min(0) - 0.5, mid.max(0) + 0.5
    rows = rows[(ex[rows] > lo[0]) & (ex[rows] < hi[0]) & (ey[rows] > lo[1]) & (ey[rows] < hi[1])]
    p, q = np.c_[ex[par[rows]], ey[par[rows]]], np.c_[ex[rows], ey[rows]]
    finder = cKDTree(0.5 * (p + q))
    _, near = finder.query(mid, k=12)
    best = np.full(len(drawn), np.inf)
    which = np.full(len(drawn), -1)
    kind = seg["kind"].to_numpy()[drawn]
    for j in range(near.shape[1]):
        r = near[:, j]
        d = q[r] - p[r]
        l2 = np.maximum((d * d).sum(1), 1e-30)
        t = ((mid - p[r]) * d).sum(1) / l2
        off = np.abs((mid[:, 0] - p[r, 0]) * d[:, 1] - (mid[:, 1] - p[r, 1]) * d[:, 0]) / np.sqrt(l2)
        off = np.where((t >= -1e-9) & (t <= 1 + 1e-9) & (vt[rows[r]] == kind), off, np.inf)
        better = off < best
        best[better], which[better] = off[better], rows[r[better]]
    d = np.c_[ex[which] - ex[par[which]], ey[which] - ey[par[which]]]
    l2 = np.maximum((d * d).sum(1), 1e-30)
    ta = ((x[a] - ex[par[which]]) * d[:, 0] + (y[a] - ey[par[which]]) * d[:, 1]) / l2
    tb = ((x[b] - ex[par[which]]) * d[:, 0] + (y[b] - ey[par[which]]) * d[:, 1]) / l2
    traits = eye.attrs["anat"]["eye"]
    trait = np.where(vt == 2, traits["caliber"] * traits["vein_to_artery"], traits["caliber"])
    average = 2000.0 * eye["radius"].to_numpy(float) / trait
    return {"piece": drawn, "row": which, "off_mm": best, "ta": np.clip(ta, 0, 1), "tb": np.clip(tb, 0, 1), "average_um": average[which], "vtype": vt[which], "a": a, "b": b}


def tree_plan(eye, blood_mm3_s: float) -> dict:
    par = eye["parent"].to_numpy().astype(int)
    vt = eye["vtype"].to_numpy().astype(int)
    q = eye["flow"].to_numpy(float)
    scale = blood_mm3_s / float(q[(par < 0) & (vt == 1)].sum())
    flow = q * scale
    x, y = eye["x"].to_numpy(float), eye["y"].to_numpy(float)
    has = par >= 0
    length = np.where(has, np.hypot(x - x[np.maximum(par, 0)], y - y[np.maximum(par, 0)]), 0.0)
    g = hemo.conductance(eye["radius"].to_numpy(float), np.maximum(length, 1e-6), 0.42)
    drop = np.where(has, flow / g / hemo.MMHG, 0.0)
    total = hemo.path_sum(par, drop)
    return {"flow": flow, "drop": drop, "pressure": np.where(vt == 2, 18.0 + total, 62.0 - total)}


def lengths(net: T.Network) -> np.ndarray:
    n = net.nodes
    x, y, z = (n[c].to_numpy(float) for c in ("x", "y", "depth"))
    a, b = net.segments["a"].to_numpy(), net.segments["b"].to_numpy()
    return np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)


def flow_case(net: T.Network, rows: dict, plan: dict) -> dict:
    seg, nodes = net.segments, net.nodes
    n = len(nodes)
    a, b = seg["a"].to_numpy().astype(np.int64), seg["b"].to_numpy().astype(np.int64)
    length = lengths(net)
    radius = seg["radius"].to_numpy(float)
    is_drawn = np.zeros(len(seg), dtype=bool)
    is_drawn[rows["piece"]] = True
    g = hemo.conductance(radius, np.maximum(length, 1e-6), np.where(is_drawn, 0.42, 0.36))
    wide = rows["average_um"] >= 20.0
    fixed = np.zeros(n, dtype=bool)
    value = np.zeros(n)
    sign = np.where(rows["vtype"][wide] == 2, -1.0, 1.0)
    row = rows["row"][wide]
    for end, t in ((rows["a"][wide], rows["ta"][wide]), (rows["b"][wide], rows["tb"][wide])):
        fixed[end] = True
        value[end] = plan["pressure"][row] + sign * (1.0 - t) * plan["drop"][row]
    arterial = np.zeros(n, dtype=bool)
    arterial[rows["a"][wide][rows["vtype"][wide] == 1]] = True
    arterial[rows["b"][wide][rows["vtype"][wide] == 1]] = True
    ok = np.isfinite(g) & (g > 0)
    pressure_pa, solved = hemo.solve(n, a[ok], b[ok], g[ok], np.zeros(n), fixed, value * hemo.MMHG)
    live = ok & solved[a] & solved[b]
    flow = np.where(live, g * (pressure_pa[a] - pressure_pa[b]), np.nan)
    out_of = np.zeros(n)
    np.add.at(out_of, a[live], flow[live])
    np.add.at(out_of, b[live], -flow[live])
    return {"flow": flow, "pressure": pressure_pa / hemo.MMHG, "live": live, "length": length, "from_arteries": float(out_of[arterial & fixed].sum()), "into_veins": float(-out_of[~arterial & fixed].sum()), "fixed_nodes": int(fixed.sum()), "solved_pieces": int(live.sum()), "unsolved_pieces": int((ok & ~live).sum())}


def bed_stats(net: T.Network, case: dict) -> dict:
    seg, nodes = net.segments, net.nodes
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5) & case["live"]
    out = {}
    speed = np.abs(case["flow"]) / (np.pi * seg["radius"].to_numpy(float) ** 2)
    for bed in (1, 2, 3):
        pick = inside & (seg["kind"].to_numpy() == 3) & (seg["bed"].to_numpy() == bed)
        w = case["length"][pick]
        s = speed[pick]
        mean = float((s * w).sum() / w.sum())
        order = np.argsort(s)
        cum = np.cumsum(w[order]) / w.sum()
        median = float(s[order][np.searchsorted(cum, 0.5)])
        sd = float(np.sqrt(((s - mean) ** 2 * w).sum() / w.sum()))
        tiles = np.zeros((6, 6))
        ix = np.clip(((mx[pick] + 1.5) / 0.5).astype(int), 0, 5)
        iy = np.clip(((my[pick] + 1.5) / 0.5).astype(int), 0, 5)
        np.add.at(tiles, (iy, ix), np.abs(case["flow"][pick]) * w)
        out[str(bed)] = {"flow_times_length": float((np.abs(case["flow"][pick]) * w).sum()), "mean_speed_mm_s": mean, "median_speed_mm_s": median, "sd_over_mean": sd / mean, "slow_share": float(w[s < 0.1 * mean].sum() / w.sum()), "tiles": tiles.tolist()}
    return out


def segments_cross(p1, p2, q1, q2) -> np.ndarray:
    """Proper intersection of the segments p1-p2 (one) with q1-q2 (many)."""
    d1 = p2 - p1
    d2 = q2 - q1
    den = d1[0] * d2[:, 1] - d1[1] * d2[:, 0]
    w = q1 - p1
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (w[:, 0] * d2[:, 1] - w[:, 1] * d2[:, 0]) / den
        u = (w[:, 0] * d1[1] - w[:, 1] * d1[0]) / den
    return (np.abs(den) > 1e-18) & (t > 0) & (t < 1) & (u > 0) & (u < 1)


def targets(net: T.Network, rows: dict, eye, label_cut: float = 15.0) -> dict:
    seg, nodes = net.segments, net.nodes
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    a, b = rows["a"], rows["b"]
    bed = seg["bed"].to_numpy()[rows["piece"]]
    radius = seg["radius"].to_numpy(float)[rows["piece"]]
    kept = rows["average_um"] >= label_cut
    sup = np.isin(bed, (0, 1))
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5)
    plane = np.hypot(x[a] - x[b], y[a] - y[b])
    out = {"kept_length_superficial_mm_per_mm2": float(plane[kept & sup & inside].sum() / 9.0), "kept_length_all_beds_mm_per_mm2": float(plane[kept & inside].sum() / 9.0), "below_cut_length_superficial_mm_per_mm2": float(plane[~kept & sup & inside].sum() / 9.0), "drawn_length_not_superficial_mm_per_mm2": float(plane[~sup & inside].sum() / 9.0)}
    ra, rb = np.hypot(x[a], y[a]), np.hypot(x[b], y[b])
    across = (ra - 1.2) * (rb - 1.2) < 0
    for name, vt in (("arterial", 1), ("venous", 2)):
        out[f"kept_across_1.2mm_superficial_{name}"] = int((across & kept & sup & (rows["vtype"] == vt)).sum())
        out[f"kept_across_1.2mm_all_beds_{name}"] = int((across & kept & (rows["vtype"] == vt)).sum())
    # twigs below the label cut where they leave a kept vessel: rows below the cut whose parent row is kept
    par = eye["parent"].to_numpy().astype(int)
    vt_e = eye["vtype"].to_numpy().astype(int)
    traits = eye.attrs["anat"]["eye"]
    average = 2000.0 * eye["radius"].to_numpy(float) / np.where(vt_e == 2, traits["caliber"] * traits["vein_to_artery"], traits["caliber"])
    ex, ey = eye["x"].to_numpy(float), eye["y"].to_numpy(float)
    base = (par >= 0) & (average < label_cut) & (average[np.maximum(par, 0)] >= label_cut)
    bx, by = ex[np.maximum(par, 0)], ey[np.maximum(par, 0)]
    in_field = base & (np.abs(bx) <= 1.5) & (np.abs(by) <= 1.5)
    # is the kept vessel superficial at that place after the rule? the bed of the kept piece that ends on the base node
    row_sup = np.zeros(len(par), dtype=bool)  # a row counts as superficial if any of its pieces is
    np.logical_or.at(row_sup, rows["row"], sup)
    for name, vt in (("arterial", 1), ("venous", 2)):
        pick = in_field & (vt_e == vt)
        out[f"twigs_below_cut_per_mm2_{name}"] = float(pick.sum() / 9.0)
        out[f"twigs_below_cut_on_a_superficial_kept_vessel_per_mm2_{name}"] = float((pick & row_sup[np.maximum(par, 0)]).sum() / 9.0)
        out[f"twigs_below_cut_themselves_superficial_per_mm2_{name}"] = float((pick & row_sup).sum() / 9.0)
    # artery-vein crossings among kept pieces of the superficial bed, in the field
    art = np.nonzero(kept & sup & inside & (rows["vtype"] == 1))[0]
    ven = np.nonzero(kept & sup & (rows["vtype"] == 2))[0]
    q1, q2 = np.c_[x[a[ven]], y[a[ven]]], np.c_[x[b[ven]], y[b[ven]]]
    finder = cKDTree(0.5 * (q1 + q2))
    places, overlap = [], 0
    for i in art:
        p1, p2 = np.array([x[a[i]], y[a[i]]]), np.array([x[b[i]], y[b[i]]])
        near = finder.query_ball_point(0.5 * (p1 + p2), 0.05)
        if not near:
            continue
        near = np.array(near)
        hit = segments_cross(p1, p2, q1[near], q2[near])
        for j in near[hit]:
            places.append(0.5 * (p1 + p2))
            gap = abs(0.5 * (z[a[i]] + z[b[i]]) - 0.5 * (z[a[ven[j]]] + z[b[ven[j]]]))
            overlap += bool(gap < radius[i] + radius[ven[j]])
    # two hits closer than 20 um are one crossing
    places = np.array(places) if places else np.zeros((0, 2))
    keep = []
    for k, pl in enumerate(places):
        if all(np.hypot(*(pl - places[m])) > 0.02 for m in keep):
            keep.append(k)
    out["artery_vein_crossings_kept_superficial"] = len(keep)
    out["piece_pairs_crossing"] = int(len(places))
    out["of_them_lumens_overlap_in_depth"] = int(overlap)
    return out


def turns(net: T.Network, rows: dict, treated: np.ndarray) -> dict:
    """Angles between consecutive treated drawn pieces that share a node (degrees), and lengths of pieces."""
    nodes = net.nodes
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    a, b = rows["a"][treated], rows["b"][treated]
    by_node: dict = {}
    for k, (na, nb) in enumerate(zip(a.tolist(), b.tolist())):
        by_node.setdefault(na, []).append((k, nb))
        by_node.setdefault(nb, []).append((k, na))
    angles = []
    for node, ends in by_node.items():
        if len(ends) < 2:
            continue
        for i in range(len(ends)):
            for j in range(i + 1, len(ends)):
                u = np.array([x[ends[i][1]] - x[node], y[ends[i][1]] - y[node]])
                v = np.array([x[node] - x[ends[j][1]], y[node] - y[ends[j][1]]])
                nu, nv = np.hypot(*u), np.hypot(*v)
                if nu > 1e-9 and nv > 1e-9:
                    angles.append((np.degrees(np.arccos(np.clip(float(u @ v) / (nu * nv), -1, 1))), len(ends)))
    ang = np.array([q[0] for q in angles])
    deg = np.array([q[1] for q in angles])
    two = ang[deg == 2]
    return {"turn_between_two_pieces_deg": {"median": float(np.median(two)), "p99": float(np.percentile(two, 99)), "max": float(two.max()), "over_45": int((two > 45).sum()), "over_90": int((two > 90).sum()), "n": int(len(two))}}


def rotation(net0: T.Network, net1: T.Network, rows: dict, treated: np.ndarray) -> dict:
    """By how much the rule turned each treated piece in the plane (degrees), and where the worst lie."""
    out = []
    for net in (net0, net1):
        x, y = net.nodes["x"].to_numpy(float), net.nodes["y"].to_numpy(float)
        out.append(np.c_[x[rows["b"][treated]] - x[rows["a"][treated]], y[rows["b"][treated]] - y[rows["a"][treated]]])
    u, v = out
    nu, nv = np.hypot(u[:, 0], u[:, 1]), np.hypot(v[:, 0], v[:, 1])
    ok = (nu > 1e-9) & (nv > 1e-9)
    ang = np.degrees(np.arccos(np.clip((u[ok] * v[ok]).sum(1) / (nu[ok] * nv[ok]), -1, 1)))
    return {"median": float(np.median(ang)), "p90": float(np.percentile(ang, 90)), "p99": float(np.percentile(ang, 99)), "max": float(ang.max()), "over_45": int((ang > 45).sum()), "over_90": int((ang > 90).sum()), "n": int(ok.sum()), "plane_length_ratio_max": float((nv[ok] / nu[ok]).max()), "plane_length_ratio_min": float((nv[ok] / nu[ok]).min())}


def main(design: str, eye_id: int, rule: str = "T6+T3@20") -> None:
    start = time.time()
    net0 = T.load(PREFIX[design].format(eye=eye_id, mm=3))
    eye = eye_table(eye_id)
    net1 = T.apply(net0, rule, eye)
    rows = on_rows(net0, eye)
    cut = float(rule.partition("@")[2] or 15.0)
    treated = rows["average_um"] < cut
    out = {"design": design, "eye": eye_id, "rule": rule, "drawn_pieces": int(len(rows["piece"])), "largest_distance_of_a_drawn_piece_from_its_row_mm": float(rows["off_mm"].max()), "treated_pieces": int(treated.sum())}
    # --- A
    n0, n1, s0, s1 = net0.nodes, net1.nodes, net0.segments, net1.segments
    moved = np.hypot(n1["x"].to_numpy() - n0["x"].to_numpy(), n1["y"].to_numpy() - n0["y"].to_numpy()) * 1000
    l0, l1 = lengths(net0), lengths(net1)
    ratio = l1[rows["piece"][treated]] / np.maximum(l0[rows["piece"][treated]], 1e-12)
    other = np.ones(len(s0), dtype=bool)
    other[rows["piece"]] = False
    changed_other = other & (np.abs(l1 - l0) > 1e-9)
    out["A"] = {
        "nodes_moved_in_the_plane": int((moved > 1e-9).sum()), "largest_move_um": float(moved.max()), "rms_move_um": float(np.sqrt(np.mean(moved[moved > 1e-9] ** 2))) if (moved > 1e-9).any() else 0.0,
        "nodes_moved_in_depth": int((np.abs(n1["depth"].to_numpy() - n0["depth"].to_numpy()) > 1e-12).sum()),
        "pieces_bed_changed": int((s1["bed"].to_numpy() != s0["bed"].to_numpy()).sum()), "pieces_lumen_changed": int((np.abs(s1["radius"].to_numpy() - s0["radius"].to_numpy()) > 1e-15).sum()),
        "role_pathway_pieces": int((s1["role"].to_numpy() == net1.meta["roles"].index("pathway vessel")).sum()), "pieces_below_15": int((rows["average_um"] < 15.0).sum()),
        "treated_length_ratio": {"total": float(l1[rows["piece"][treated]].sum() / l0[rows["piece"][treated]].sum()), "median": float(np.median(ratio)), "p99": float(np.percentile(ratio, 99)), "max": float(ratio.max()), "min": float(ratio.min()), "over_2": int((ratio > 2).sum()), "under_half": int((ratio < 0.5).sum())},
        "treated_pieces_shorter_than_1um_before_after": [int((l0[rows["piece"][treated]] < 0.001).sum()), int((l1[rows["piece"][treated]] < 0.001).sum())],
        "other_pieces_whose_length_changed": int(changed_other.sum()), "other_pieces_shorter_than_1um_before_after": [int((l0[other] < 0.001).sum()), int((l1[other] < 0.001).sum())],
        "other_pieces_stretched_over_2": int((l1[changed_other] > 2 * l0[changed_other]).sum()), "other_pieces_length_ratio_total": float(l1[changed_other].sum() / max(l0[changed_other].sum(), 1e-12)) if changed_other.any() else 1.0,
        "turns_before": turns(net0, rows, treated), "turns_after": turns(net1, rows, treated), "rotation_of_treated_pieces_deg": rotation(net0, net1, rows, treated), "t3": net1.meta.get("t3"),
    }
    # --- B
    blood = float(net0.meta["traits"]["blood_flow_ul_min"]) / 60.0
    plan = tree_plan(eye, blood)
    c0, c1 = flow_case(net0, rows, plan), flow_case(net1, rows, plan)
    b0, b1 = bed_stats(net0, c0), bed_stats(net1, c1)
    out["B"] = {"held_nodes": c0["fixed_nodes"], "from_arteries_mm3_s": [c0["from_arteries"], c1["from_arteries"]], "into_veins_mm3_s": [c0["into_veins"], c1["into_veins"]], "ratio_from_arteries": c1["from_arteries"] / c0["from_arteries"], "unsolved_pieces": [c0["unsolved_pieces"], c1["unsolved_pieces"]], "beds": {}}
    for bed in ("1", "2", "3"):
        t0, t1 = np.array(b0[bed]["tiles"]), np.array(b1[bed]["tiles"])
        r = t1[t0 > 0] / t0[t0 > 0]
        out["B"]["beds"][bed] = {"flow_ratio": b1[bed]["flow_times_length"] / b0[bed]["flow_times_length"], "mean_speed": [b0[bed]["mean_speed_mm_s"], b1[bed]["mean_speed_mm_s"]], "median_speed": [b0[bed]["median_speed_mm_s"], b1[bed]["median_speed_mm_s"]], "sd_over_mean": [b0[bed]["sd_over_mean"], b1[bed]["sd_over_mean"]], "slow_share": [b0[bed]["slow_share"], b1[bed]["slow_share"]], "tile_ratio_min_median_max": [float(r.min()), float(np.median(r)), float(r.max())]}
    # --- C
    out["C"] = {"before": targets(net0, rows, eye), "after": targets(net1, rows, eye)}
    out["seconds"] = round(time.time() - start, 1)
    path = HERE / "work" / f"net_checks_{design}_{eye_id}_{rule.replace('+', '_').replace('@', 'at')}.json"
    path.write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), *(sys.argv[3:4]))
