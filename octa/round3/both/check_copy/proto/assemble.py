"""From the graph of a field to the interchange tables: smooth courses, flow, files."""

from __future__ import annotations

import json
import resource
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.special import ndtri

import interchange as ix
import layers as L
import tissue as T
from beds import A1, ARTERY, BORDER, BRIDGE, CAPILLARY, LINK, MESH, PARAMS, RING, ROLE_NAMES, RPC, STREAMS, TREE, V1, VEIN, _hash01
from field import build

PLASMA_PA_S = 1.2e-3
HAEMATOCRIT = 0.40
MMHG = 133.322


def relative_viscosity(diameter_um: np.ndarray, haematocrit: float = HAEMATOCRIT) -> np.ndarray:
    """Apparent viscosity of blood over that of plasma in a living vessel (Pries and Secomb,
    the law for networks in vivo as printed in Secomb and Pries 2013, equations 5 to 7)."""
    d = np.maximum(np.asarray(diameter_um, float), 3.0)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    tail = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + tail) + tail
    shape = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1.0 - haematocrit) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0) * shape) * shape


def courses(out: dict[str, Any]) -> dict[str, np.ndarray]:
    """Cut every link into short straight pieces along a smooth course.

    A capillary on a way to a venule runs through its two points as a Catmull-Rom curve whose
    tangents come from the points before and after it on the way, so that tributaries join
    tangentially; other links bow a little to one side. Everything that is not a drawn vessel
    is then displaced by a smooth field fixed in the tissue (waviness).
    Returns points (x, y, depth), pieces (a, b, link) and the length of every link.
    """
    net, p, seed = out["net"], out["params"], out["plan"]["seed"]
    links = net.links
    a, b = links["a"], links["b"]
    warp = T.Noise(seed, STREAMS["warp"], p["warp_lengths"], components=2)
    amplitude = 1e-3 * p["warp_um"]

    def displaced(x, y, weight):
        return x + amplitude * weight * warp(x, y, 0), y + amplitude * weight * warp(x, y, 1)

    node_x, node_y = displaced(net.x, net.y, net.warp)
    xa, ya, xb, yb = net.x[a], net.y[a], net.x[b], net.y[b]
    flat = np.hypot(xb - xa, yb - ya)
    steep = np.abs(net.z[b] - net.z[a])
    span = np.hypot(flat, steep)
    is_tree = links["role"] == TREE
    pieces = np.where(is_tree, 1, np.maximum(1, np.ceil(span / p["piece"]).astype(int)))
    # (round 3, third stage) a piece that nfl.py laid is written as it was laid: one straight piece of at most 10 um between the
    # places where its two ends are written. (Its last piece ends on a node of the superficial bed, which is written displaced by
    # the waviness of the tissue; measured between the undisplaced places it can seem longer than a piece and would be cut in two.)
    pieces = np.where(links["role"] == LINK, 1, pieces)
    rep = np.repeat(np.arange(len(a)), pieces - 1)
    first = np.cumsum(pieces - 1) - (pieces - 1)
    t = (np.arange(len(rep)) - first[rep] + 1) / pieces[rep]
    before, after = links["before"][rep], links["after"][rep]
    p1x, p1y, p2x, p2y = xa[rep], ya[rep], xb[rep], yb[rep]
    p0x = np.where(before >= 0, net.x[np.maximum(before, 0)], 2 * p1x - p2x)
    p0y = np.where(before >= 0, net.y[np.maximum(before, 0)], 2 * p1y - p2y)
    p3x = np.where(after >= 0, net.x[np.maximum(after, 0)], 2 * p2x - p1x)
    p3y = np.where(after >= 0, net.y[np.maximum(after, 0)], 2 * p2y - p1y)
    t2, t3 = t * t, t * t * t
    sx = 0.5 * (2 * p1x + (-p0x + p2x) * t + (2 * p0x - 5 * p1x + 4 * p2x - p3x) * t2 + (-p0x + 3 * p1x - 3 * p2x + p3x) * t3)
    sy = 0.5 * (2 * p1y + (-p0y + p2y) * t + (2 * p0y - 5 * p1y + 4 * p2y - p3y) * t2 + (-p0y + 3 * p1y - 3 * p2y + p3y) * t3)
    # links that are on no way bow to one side; every capillary swings a little between its ends
    free = (before < 0) & (after < 0)
    mx, my = 0.5 * (p1x + p2x), 0.5 * (p1y + p2y)
    # (round 3: only vessels between beds and of the nerve fibre layer bow; a grown capillary has its course from its tip,
    # and a bow of a short joining piece made it cross the vessel it joins)
    bow = 0.16 * (2.0 * _hash01(mx, my, 31.0) - 1.0) * np.sin(np.pi * t) * free * np.isin(links["bed"][rep], (0, 4))
    ring = np.asarray(out["ring"], float)
    if len(ring) >= 3:  # (round 3) a vessel that joins the ring from a deeper bed does not bow: within 34 um of the declared outline the bow fades to nothing, so that it cannot carry a tie into the zone
        angle = np.arctan2(ring[:, 1], ring[:, 0])
        order = np.argsort(angle)
        outside = np.hypot(mx, my) - np.interp(np.arctan2(my, mx), angle[order], np.hypot(ring[order, 0], ring[order, 1]), period=2 * np.pi)
        lo_, hi_ = p["ring_warp_reach"]
        bow = bow * np.clip((outside - lo_) / (hi_ - lo_), 0.0, 1.0)
    turns = 0.7 + 0.8 * _hash01(mx, my, 32.0)
    swing = p["sinuous"] * (0.5 + _hash01(mx, my, 33.0)) * np.sin(np.pi * t) * np.sin(2 * np.pi * (turns * t + _hash01(mx, my, 34.0)))
    swing = swing * (links["role"][rep] != TREE) * np.minimum(net.warp[a][rep] + net.warp[b][rep], 1.0)
    length = np.maximum(flat[rep], 1e-9)
    sx = sx - (bow + swing) * flat[rep] * (p2y - p1y) / length
    sy = sy + (bow + swing) * flat[rep] * (p2x - p1x) / length
    weight = net.warp[a][rep] * (1 - t) + net.warp[b][rep] * t
    sx, sy = displaced(sx, sy, weight)
    sz = net.z[a][rep] * (1 - t) + net.z[b][rep] * t
    mid = net.count + np.arange(len(rep))
    rep2 = np.repeat(np.arange(len(a)), pieces)
    i = np.arange(len(rep2)) - (np.cumsum(pieces) - pieces)[rep2]
    mid_or = mid if len(mid) else np.zeros(1, np.int64)
    safe = max(len(mid) - 1, 0)
    pa = np.where(i == 0, a[rep2], mid_or[np.clip(first[rep2] + i - 1, 0, safe)])
    pb = np.where(i == pieces[rep2] - 1, b[rep2], mid_or[np.clip(first[rep2] + i, 0, safe)])
    x = np.r_[node_x, sx]
    y = np.r_[node_y, sy]
    z = np.r_[net.z, sz]
    piece_length = np.sqrt((x[pa] - x[pb]) ** 2 + (y[pa] - y[pb]) ** 2 + (z[pa] - z[pb]) ** 2)
    link_length = np.bincount(rep2, piece_length, minlength=len(a))
    return dict(x=x, y=y, z=z, a=pa, b=pb, link=rep2, link_length=link_length, piece_length=piece_length)


SURFACE_LAYER = 0.0009  # mm: the cell-free layer at the wall; red cells travel in the column inside it


def red_cell_speed(flow: np.ndarray, radius: np.ndarray) -> np.ndarray:
    """Speed (mm/s) of the column of red cells in a vessel, which is what adaptive optics
    measures: the flow over the cross-section inside the cell-free layer."""
    return np.abs(flow) / (np.pi * np.maximum(radius - SURFACE_LAYER, 0.25 * radius) ** 2)


def solve(out: dict[str, Any], geometry: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Flow in every link.

    Solved: Poiseuille flow in the twigs of the units, their connecting vessels and all
    capillaries, with the apparent viscosity of blood in living vessels. Each feeding
    pathway brings the blood that the tissue of its territory asks for (plan.py) into the
    base of its twig; the base of every draining twig is held at one venous pressure. A
    capillary in which red cells would move slower than ``regress_below`` is taken out as
    unperfused, with the blind ends that this leaves, and the flow is solved again. The
    other drawn vessels carry the sum of the pathways beyond them.
    """
    net, plan, p = out["net"], out["plan"], out["params"]
    links = net.links
    a, b, role, radius = links["a"], links["b"], links["role"], links["radius"]
    n = net.count
    gid = out["gid"]
    tree_child = np.full(len(a), -1, np.int64)
    tree_child[: out["tree_links"]] = out["tree_child"]
    twig_children, bases = set(), {}
    for u in out["units"]:
        twig = u["twig"]
        twig_children.update(twig[:-1])
        bases[u["index"]] = gid[twig[-1]]
    in_system = (role != TREE) | np.isin(tree_child, np.fromiter(twig_children, np.int64, len(twig_children)))
    fixed = np.zeros(n, bool)
    inflow = np.zeros(n)
    for u in out["units"]:
        base = bases[u["index"]]
        if u["vtype"] == VEIN:
            fixed[base] = True
        else:
            inflow[base] += u["flow"]
    fixed[out["spare_drains"]] = True  # capillaries that enter a larger vein directly
    protected = fixed | (inflow > 0)
    viscosity = PLASMA_PA_S * relative_viscosity(2e3 * radius)
    conductance = np.pi * radius**4 / (8.0 * viscosity * np.maximum(geometry["link_length"], 1e-6))  # mm^3 / (s Pa)

    def without_blind_ends(active):
        while True:
            degree = np.bincount(np.r_[a[active], b[active]], minlength=n)
            blind = active & (role != TREE) & (((degree[a] == 1) & ~protected[a]) | ((degree[b] == 1) & ~protected[b]))
            if not blind.any():
                return active
            active = active & ~blind

    def pressures(active):
        la, lb = a[active], b[active]
        used = np.zeros(n, bool)
        used[la] = True
        used[lb] = True
        _, label = connected_components(coo_matrix((np.ones(len(la)), (la, lb)), shape=(n, n)), directed=False)
        has_sink = np.zeros(label.max() + 1, bool)
        has_sink[label[fixed & used]] = True
        solvable = used & has_sink[label]
        unknown = solvable & ~fixed
        index = np.full(n, -1)
        index[unknown] = np.arange(unknown.sum())
        ok = solvable[la] & solvable[lb]
        ia, ib, g = index[la[ok]], index[lb[ok]], conductance[active][ok]
        m = int(unknown.sum())
        rows, cols, vals = [np.arange(m)], [np.arange(m)], []
        diag = np.zeros(m)
        for i, j in ((ia, ib), (ib, ia)):
            live = i >= 0
            np.add.at(diag, i[live], g[live])
            both = live & (j >= 0)
            rows.append(i[both])
            cols.append(j[both])
            vals.append(-g[both])
        matrix = csr_matrix((np.concatenate([diag] + vals), (np.concatenate(rows), np.concatenate(cols))), shape=(m, m))
        pressure = np.full(n, np.nan)
        pressure[fixed] = 0.0
        pressure[unknown] = spsolve(matrix.tocsc(), inflow[unknown])
        flow = np.full(len(a), np.nan)
        solved = np.flatnonzero(active)[ok]
        flow[solved] = conductance[solved] * (pressure[a[solved]] - pressure[b[solved]])
        return pressure, flow, solvable

    def regress(active, last):
        """Take out the capillaries in which red cells would hardly move, the slowest first."""
        rounds = 0
        for rounds in range(1, p["regress_rounds"] + 1):
            _, flow, _ = pressures(active)
            slow = active & may_regress & np.isfinite(flow) & (red_cell_speed(flow, radius) < p["regress_below"])
            if not slow.any():
                break
            order = np.flatnonzero(slow)[np.argsort(np.abs(flow[slow]))]
            gone = order if (last and rounds == p["regress_rounds"]) else order[: max(1, int(np.ceil(0.6 * len(order))))]
            regressed[gone] = True
            active = without_blind_ends(active & ~regressed)
        return active, rounds

    regressed = np.zeros(len(a), bool)
    may_regress = np.isin(role, (MESH, BRIDGE, BORDER))
    active, rounds = regress(without_blind_ends(in_system.copy()), True)
    pressure, flow, solvable = pressures(active)
    flow[in_system & ~active] = 0.0
    # No lumen follows the solved flow (specification D13): a vessel has the lumen that the bed gave it.
    kind, new_role = links["kind"].copy(), role.copy()
    more_rounds = 0
    # drawn vessels beyond the twigs: the sum of the pathways downstream (arteries) or upstream (veins)
    rest = (role == TREE) & ~in_system
    carried = plan["carried"][np.maximum(tree_child, 0)]
    flow[rest] = np.where(links["kind"][rest] == ARTERY, -carried[rest], carried[rest])
    speed = np.abs(flow) / (np.pi * radius**2)
    unit_pressure = {u["index"]: float(pressure[bases[u["index"]]] / MMHG) for u in out["units"] if u["vtype"] == ARTERY}
    unsolved = [u["index"] for u in out["units"] if u["vtype"] == ARTERY and not solvable[bases[u["index"]]]]
    return dict(flow=flow, speed=speed, pressure=pressure / MMHG, active=active, in_system=in_system, unit_pressure=unit_pressure,
                unsolved_units=unsolved, regressed=regressed, rounds=rounds + more_rounds, radius=radius, kind=kind, role=new_role)


def tables(out: dict[str, Any], geometry: dict[str, np.ndarray], hydraulics: dict[str, np.ndarray]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The two tables of the interchange format, with the columns of this design added."""
    net = out["net"]
    links = net.links
    link = geometry["link"]
    nodes = pd.DataFrame({"x": geometry["x"], "y": geometry["y"], "depth": geometry["z"]})
    nodes.index.name = "node"
    pressure = np.full(len(nodes), np.nan)
    pressure[: net.count] = hydraulics["pressure"]
    nodes["pressure"] = pressure  # mmHg above the venules, at graph nodes only
    # (round 3, requirement C3) no vessel is taken out because of a flow solve: what the solve of one field leaves without
    # flow stays in the tables with the flow it has. (Round 1 dropped ``in_system & ~active`` here; with regress_below 0
    # that was nothing but blind ends, which the rule below takes in both cases, flow or no flow.)
    removed = np.zeros(len(links["a"]), bool)
    strand = links["strand"]
    name = np.where(strand >= 0, strand, net.strands + np.arange(len(strand)))  # the vessel between two junctions
    segments = pd.DataFrame(
        {
            "a": geometry["a"],
            "b": geometry["b"],
            "radius": hydraulics["radius"][link],
            "kind": hydraulics["kind"][link].astype(np.int8),
            "bed": links["bed"][link].astype(np.int8),
            "flow": hydraulics["flow"][link],
            "speed": hydraulics["speed"][link],
            "role": hydraulics["role"][link].astype(np.int8),
            "unit": links["unit"][link].astype(np.int32),
            "link": name[link].astype(np.int32),
            "blind": removed[link],
        }
    )
    # (stage "dead") 1: a vessel that lies on a way only by a join of the mended removal; 2: such a join; 0: every other piece
    mended = np.zeros(len(links["a"]), np.int8)
    given = getattr(net, "mended", None)
    if given is not None:
        mended[: len(given)] = given  # (the ties of bare tips are added after the removal: 0)
    segments["mended"] = mended[link]
    segments = segments[~segments["blind"]].drop(columns="blind").reset_index(drop=True)
    # no vessel of a bed ends blind: what hangs on one node that is not of a drawn vessel goes, back to its junction
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    stay = np.ones(len(a), bool)
    of_tree = np.zeros(len(nodes), bool)
    tree = segments["role"].to_numpy() == TREE
    of_tree[a[tree]] = True
    of_tree[b[tree]] = True
    while True:
        degree = np.bincount(np.r_[a[stay], b[stay]], minlength=len(nodes))
        loose = (degree == 1) & ~of_tree
        gone = stay & ~tree & (loose[a] | loose[b])
        if not gone.any():
            break
        stay &= ~gone
    # what is saved: field and margin (the halo was built for them and is dropped)
    x0, y0, x1, y1 = out["save_box"]
    mx = 0.5 * (nodes["x"].to_numpy()[a] + nodes["x"].to_numpy()[b])
    my = 0.5 * (nodes["y"].to_numpy()[a] + nodes["y"].to_numpy()[b])
    stay &= (mx >= x0) & (mx <= x1) & (my >= y0) & (my <= y1)
    segments = segments[stay].reset_index(drop=True)
    used = np.zeros(len(nodes), bool)
    used[segments["a"].to_numpy()] = True
    used[segments["b"].to_numpy()] = True
    renumber = np.cumsum(used) - 1
    segments["a"] = renumber[segments["a"].to_numpy()]
    segments["b"] = renumber[segments["b"].to_numpy()]
    nodes = nodes[used].reset_index(drop=True)
    nodes.index.name = "node"
    return nodes, segments


def unsolved(out: dict[str, Any]) -> dict[str, Any]:
    """What the tables carry when flow is not solved: no flow, no speed, no pressure."""
    links = out["net"].links
    m = len(links["a"])
    return dict(flow=np.full(m, np.nan), speed=np.full(m, np.nan), pressure=np.full(out["net"].count, np.nan), active=np.ones(m, bool),
                in_system=np.zeros(m, bool), unit_pressure={}, unsolved_units=[], radius=links["radius"], kind=links["kind"], role=links["role"])


def make(seed: int, centre: tuple[float, float], side: float, margin: float = 0.4, prefix: str | Path | None = None,
         params: dict | None = None, flow: bool = False, halo: float | None = None, drawn_rule: Any = None) -> dict[str, Any]:
    """Build and (with ``prefix``) save the network of one field. Flow is solved only when asked
    for (``flow``); the geometry and the lumens do not depend on it. ``drawn_rule``: field.drawn_pieces (None: the
    drawn vessels as the eye has them)."""
    start = time.time()
    out = build(seed, centre, side, margin, params, halo, drawn_rule)
    t_build = time.time() - start
    geometry = courses(out)
    t_course = time.time() - start - t_build
    hydraulics = solve(out, geometry) if flow else unsolved(out)
    t_flow = time.time() - start - t_build - t_course
    nodes, segments = tables(out, geometry, hydraulics)
    eye = out["eye"]
    ring = out["ring"]
    inner = out["bed_nodes"].get("svp", {}).get("inner_polygon", np.zeros((0, 2)))
    meta = dict(
        what="round 3, prototype 'combined': beds grown by sprouts (round 2, 'sprouts') with a seam beside arteries only, a terminal ring laid on the declared outline, an intermediate bed in two planes, and the removal of what no blood can pass; layers, zone outline, drawn trees in depth and units of design 'units'; third stage: the bed of the nerve fibre layer by rule 3.6 of the capillary specification (nfl.py)",
        seed=int(seed),
        field=dict(centre=[float(centre[0]), float(centre[1])], side=float(side), margin=float(margin)),
        built=dict(halo=float(out["halo"]), flow_solved=bool(flow)),
        growth=out["grow_stats"],
        avascular_zone_innermost_mm=[[float(v[0]), float(v[1])] for v in inner],
        anat=out["plan"]["table"].attrs["anat"],
        traits=eye,
        avascular_zone_outline_mm=[[float(v[0]), float(v[1])] for v in ring],
        avascular_zone_outline_deg_mm=[[float(np.degrees(np.arctan2(v[1], v[0])) % 360), float(np.hypot(*v))] for v in ring],
        roles=list(ROLE_NAMES),
        columns=dict(
            nodes="x, y, depth (mm); pressure (mmHg above the draining venules, graph nodes only)",
            segments="a, b, radius (mm), kind, bed, flow (mm^3/s, positive from a to b), speed (mm/s), role (index into roles), "
            "unit (index of the terminal of the eye whose pathway the vessel belongs to, -1 for none), link (the vessel between two junctions), "
            "mended (stage 'dead': 1 a vessel that lies on a way only by a join of the mended removal, 2 such a join, 0 every other piece)",
        ),
        units=[dict(index=u["index"], vessel=u["vtype"], pattern=u["pattern"], x=u["x"], y=u["y"], flow_mm3_s=u["flow"],
                    arterial_pressure_mmhg=hydraulics["unit_pressure"].get(u["index"])) for u in out["units"]],
        crossings=[dict(x=float(cx), y=float(cy), artery_on_top=bool(top)) for cx, cy, top in
                   zip(out["crossings"]["x"], out["crossings"]["y"], out["crossings"]["artery_on_top"])],
        seconds=dict(geometry=round(t_build, 2), courses=round(t_course, 2), flow=round(t_flow, 2)),
        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
        unsolved_units=hydraulics["unsolved_units"],
    )
    if prefix is not None:
        ix.save(prefix, nodes, segments, meta)
        save_layers(prefix, out)
    return dict(out=out, nodes=nodes, segments=segments, meta=meta, geometry=geometry, hydraulics=hydraulics)


def save_layers(prefix: str | Path, out: dict[str, Any], step: float = 0.02) -> None:
    """The layer boundaries of the field on a grid (mm below the inner limiting membrane), for
    the instrument: PREFIX_layers.npz with x, y and one array per boundary."""
    x0, y0, x1, y1 = out["box"]
    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step)
    gx, gy = np.meshgrid(xs, ys)
    lay = L.layers(gx, gy, out["eye"])
    keys = ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")
    np.savez_compressed(f"{prefix}_layers.npz", x=xs, y=ys, **{k: lay[k].astype(np.float32) for k in keys})
