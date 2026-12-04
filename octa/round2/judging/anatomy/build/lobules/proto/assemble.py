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
import strands as S
import tissue as T
from beds import ARTERY, CAPILLARY, PARAMS, ROLE_NAMES, STREAMS, TREE, VEIN, _hash01
from field import Outline, build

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
    warp = S.Waves(S.seed_key(seed), STREAMS["warp"], p["warp_lengths"], components=2)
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
    # the name of a link for its hashes: its middle in whole tenths of a micrometre
    key = S.seed_key(seed)
    name_x, name_y = np.rint(1e4 * mx).astype(np.int64), np.rint(1e4 * my).astype(np.int64)

    def chance(tag: int) -> np.ndarray:
        return S.hash01(key, STREAMS["course"], name_x, name_y, tag)

    bow = p["bow"] * (2.0 * chance(1) - 1.0) * np.sin(np.pi * t) * free
    turns = 0.7 + 0.8 * chance(2)
    swing = p["sinuous"] * (0.5 + chance(3)) * np.sin(np.pi * t) * np.sin(2 * np.pi * (turns * t + chance(4)))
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
    # no vessel of the capillary model lies inside the outline of the avascular zone: a point that a bow or the
    # waviness carried there is put back on the line from the fovea through it, 2 um outside the outline
    ring = out.get("ring")
    if ring is not None and len(ring) >= 3:
        zone = Outline(np.asarray(ring, float))
        drawn = np.zeros(len(x), bool)
        drawn[a[is_tree]] = True
        drawn[b[is_tree]] = True
        r = np.hypot(x, y)
        near = (r < 1.6 * zone.r.max()) & ~drawn
        edge = np.interp(np.arctan2(y[near], x[near]), zone.a, zone.r) + 0.002
        scale = np.where(r[near] < edge, edge / np.maximum(r[near], 1e-9), 1.0)
        x[near], y[near] = x[near] * scale, y[near] * scale
    piece_length = np.sqrt((x[pa] - x[pb]) ** 2 + (y[pa] - y[pb]) ** 2 + (z[pa] - z[pb]) ** 2)
    link_length = np.bincount(rep2, piece_length, minlength=len(a))
    return dict(x=x, y=y, z=z, a=pa, b=pb, link=rep2, link_length=link_length, piece_length=piece_length)


SURFACE_LAYER = 0.0009  # mm: the cell-free layer at the wall; red cells travel in the column inside it


def red_cell_speed(flow: np.ndarray, radius: np.ndarray) -> np.ndarray:
    """Speed (mm/s) of the column of red cells in a vessel, which is what adaptive optics
    measures: the flow over the cross-section inside the cell-free layer."""
    return np.abs(flow) / (np.pi * np.maximum(radius - SURFACE_LAYER, 0.25 * radius) ** 2)


def prune(out: dict[str, Any], geometry: dict[str, np.ndarray]) -> dict[str, Any]:
    """Which links stay: no vessel of the capillary model ends blind, and every connected part of
    it hangs on a drawn artery and on a drawn vein. Returns ``alive`` per link and what was taken
    out (mm)."""
    net = out["net"]
    links = net.links
    a, b, role = links["a"], links["b"], links["role"]
    n = net.count
    tree = role == TREE
    alive = np.ones(len(a), bool)
    while True:
        degree = np.bincount(np.r_[a[alive], b[alive]], minlength=n)
        blind = alive & ~tree & ((degree[a] == 1) | (degree[b] == 1))
        if not blind.any():
            break
        alive &= ~blind
    blind_length = float(geometry["link_length"][~alive].sum())
    # parts without a way to both trees
    on_artery, on_vein = np.zeros(n, bool), np.zeros(n, bool)
    for flag, vessel in ((on_artery, ARTERY), (on_vein, VEIN)):
        given = tree & (links["kind"] == vessel)
        flag[a[given]] = True
        flag[b[given]] = True
    own = alive & ~tree
    _, label = connected_components(coo_matrix((np.ones(int(own.sum())), (a[own], b[own])), shape=(n, n)), directed=False)
    with_artery, with_vein = np.zeros(label.max() + 1, bool), np.zeros(label.max() + 1, bool)
    with_artery[label[on_artery]] = True
    with_vein[label[on_vein]] = True
    island = own & ~(with_artery[label[a]] & with_vein[label[a]])
    alive &= ~island
    kept = float(geometry["link_length"][alive & ~tree].sum())
    # the same within the field proper (the region that is built is wider, and at its border vessels end), by what the vessel is
    (cx, cy), half = out["centre"], out["side"] / 2
    mx, my = 0.5 * (net.x[a] + net.x[b]), 0.5 * (net.y[a] + net.y[b])
    inside = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    length = geometry["link_length"]
    gone = ~alive & ~tree & inside
    capillary = links["kind"] == CAPILLARY
    in_field = dict(
        kept=round(float(length[alive & ~tree & inside].sum()), 3),
        capillaries_of_the_three_beds=round(float(length[gone & capillary & np.isin(links["bed"], (1, 2, 3, 4))].sum()), 4),
        ends_of_arms_and_stems=round(float(length[gone & ~capillary].sum()), 4),
        bed_of_the_nerve_fibre_layer=round(float(length[gone & capillary & (links["bed"] == 0)].sum()), 4),
    )
    in_field["share_of_the_three_beds"] = round(in_field["capillaries_of_the_three_beds"] / max(in_field["kept"], 1e-9), 5)
    return dict(alive=alive, blind_mm=blind_length, island_mm=float(length[island].sum()), kept_mm=kept, in_field=in_field)


def solve(out: dict[str, Any], geometry: dict[str, np.ndarray], alive: np.ndarray) -> dict[str, np.ndarray]:
    """Flow in every link, with the lumens as they are (a check of the wiring: this round does not
    need the flow). Poiseuille flow with the viscosity of blood in living vessels in the twigs of
    the units, their connecting vessels and all capillaries; each feeding pathway brings the blood
    of its territory into the base of its twig; the bases of the draining twigs and the larger
    veins that capillaries enter are held at one venous pressure."""
    net, plan = out["net"], out["plan"]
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
    in_system = alive & ((role != TREE) | np.isin(tree_child, np.fromiter(twig_children, np.int64, len(twig_children))))
    fixed = np.zeros(n, bool)
    inflow = np.zeros(n)
    for u in out["units"]:
        base = bases[u["index"]]
        if u["vtype"] == VEIN:
            fixed[base] = True
        else:
            inflow[base] += u["flow"]
    fixed[out["spare_drains"]] = True  # capillaries that enter a larger vein directly
    viscosity = PLASMA_PA_S * relative_viscosity(2e3 * radius)
    conductance = np.pi * radius**4 / (8.0 * viscosity * np.maximum(geometry["link_length"], 1e-6))  # mm^3 / (s Pa)
    la, lb = a[in_system], b[in_system]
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
    ia, ib, g = index[la[ok]], index[lb[ok]], conductance[in_system][ok]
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
    solved = np.flatnonzero(in_system)[ok]
    flow[solved] = conductance[solved] * (pressure[a[solved]] - pressure[b[solved]])
    rest = (role == TREE) & ~in_system
    carried = plan["carried"][np.maximum(tree_child, 0)]
    flow[rest] = np.where(links["kind"][rest] == ARTERY, -carried[rest], carried[rest])
    speed = np.abs(flow) / (np.pi * radius**2)
    return dict(flow=flow, speed=speed, pressure=pressure / MMHG, in_system=in_system)


def tables(out: dict[str, Any], geometry: dict[str, np.ndarray], alive: np.ndarray, hydraulics: dict[str, np.ndarray] | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The two tables of the interchange format: the pieces whose middle lies in field and margin,
    and the nodes they use."""
    net = out["net"]
    links = net.links
    link = geometry["link"]
    pa, pb = geometry["a"], geometry["b"]
    x, y, z = geometry["x"], geometry["y"], geometry["z"]
    cx, cy = out["centre"]
    half = out["side"] / 2 + out["margin"]
    mx, my = 0.5 * (x[pa] + x[pb]), 0.5 * (y[pa] + y[pb])
    keep = alive[link] & (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    pa, pb, link = pa[keep], pb[keep], link[keep]
    used = np.zeros(len(x), bool)
    used[pa] = True
    used[pb] = True
    new_id = np.cumsum(used) - 1
    nodes = pd.DataFrame({"x": x[used], "y": y[used], "depth": z[used]})
    nodes.index.name = "node"
    flow = np.full(len(link), np.nan)
    speed = np.full(len(link), np.nan)
    if hydraulics is not None:
        flow, speed = hydraulics["flow"][link], hydraulics["speed"][link]
        pressure = np.full(len(x), np.nan)
        pressure[: net.count] = hydraulics["pressure"]
        nodes["pressure"] = pressure[used]  # mmHg above the draining venules, at graph nodes only
    a, b = new_id[pa], new_id[pb]
    # the vessel between two junctions: pieces that meet at a node where nothing else meets
    count = len(a)
    degree = np.bincount(np.r_[a, b], minlength=len(nodes))
    order = np.argsort(np.r_[a, b], kind="stable")
    node_sorted = np.r_[a, b][order]
    piece_sorted = np.r_[np.arange(count), np.arange(count)][order]
    pair = (node_sorted[1:] == node_sorted[:-1]) & (degree[node_sorted[1:]] == 2)
    _, vessel = connected_components(coo_matrix((np.ones(int(pair.sum())), (piece_sorted[:-1][pair], piece_sorted[1:][pair])), shape=(count, count)), directed=False)
    segments = pd.DataFrame(
        {
            "a": a,
            "b": b,
            "radius": links["radius"][link],
            "kind": links["kind"][link].astype(np.int8),
            "bed": links["bed"][link].astype(np.int8),
            "flow": flow,
            "speed": speed,
            "role": links["role"][link].astype(np.int8),
            "unit": links["unit"][link].astype(np.int32),
            "link": vessel.astype(np.int32),
        }
    )
    return nodes, segments


def make(seed: int, centre: tuple[float, float], side: float, margin: float = 0.4, prefix: str | Path | None = None,
         params: dict | None = None, flow: bool = False) -> dict[str, Any]:
    """Build and (with ``prefix``) save the network of one field. ``flow``: also solve the flow."""
    start = time.time()
    out = build(seed, centre, side, margin, params)
    t_build = time.time() - start
    geometry = courses(out)
    t_course = time.time() - start - t_build
    pruned = prune(out, geometry)
    hydraulics = solve(out, geometry, pruned["alive"]) if flow else None
    t_flow = time.time() - start - t_build - t_course
    nodes, segments = tables(out, geometry, pruned["alive"], hydraulics)
    eye = out["eye"]
    ring = out["ring"]
    meta = dict(
        what="prototype 'lobules' (round 2): the drawn trees with depth, the units and the layer model of 'units'; beds laid as strands",
        seed=int(seed),
        field=dict(centre=[float(centre[0]), float(centre[1])], side=float(side), margin=float(margin), halo=float(out["params"]["halo"])),
        anat=out["plan"]["table"].attrs["anat"],
        traits=eye,
        avascular_zone_outline_mm=[[float(v[0]), float(v[1])] for v in ring],
        avascular_zone_outline_deg_mm=[[float(np.degrees(np.arctan2(v[1], v[0])) % 360), float(np.hypot(*v))] for v in ring],
        roles=list(ROLE_NAMES),
        columns=dict(
            nodes="x, y, depth (mm)" + ("; pressure (mmHg above the draining venules, graph nodes only)" if flow else ""),
            segments="a, b, radius (mm), kind, bed, flow (mm^3/s, positive from a to b; NaN: not solved in this round), speed (mm/s; NaN), role (index into roles), "
            "unit (index of the terminal of the eye whose pathway the vessel belongs to, -1 for none), link (the vessel between two junctions)",
        ),
        units=[dict(index=u["index"], vessel=u["vtype"], pattern=u["pattern"], x=u["x"], y=u["y"], flow_mm3_s=u["flow"]) for u in out["units"]],
        crossings=[dict(x=float(cx), y=float(cy), artery_on_top=bool(top)) for cx, cy, top in
                   zip(out["crossings"]["x"], out["crossings"]["y"], out["crossings"]["artery_on_top"])],
        beds=out["report"],
        taken_out_mm=dict(blind=round(pruned["blind_mm"], 4), no_way_to_both_trees=round(pruned["island_mm"], 4), kept=round(pruned["kept_mm"], 2), in_the_field_proper=pruned["in_field"]),
        seconds=dict(geometry=round(t_build, 2), courses=round(t_course, 2), prune_and_flow=round(t_flow, 2), stages=out["clock"]),
        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
    )
    if prefix is not None:
        ix.save(prefix, nodes, segments, meta)
        save_layers(prefix, out)
    return dict(out=out, nodes=nodes, segments=segments, meta=meta, geometry=geometry, hydraulics=hydraulics, pruned=pruned)


def save_layers(prefix: str | Path, out: dict[str, Any], step: float = 0.02) -> None:
    """The layer boundaries of the field on a grid (mm below the inner limiting membrane), for
    the instrument: PREFIX_layers.npz with x, y and one array per boundary."""
    cx, cy = out["centre"]
    half = out["side"] / 2 + out["margin"]
    xs, ys = np.arange(cx - half, cx + half + step / 2, step), np.arange(cy - half, cy + half + step / 2, step)
    gx, gy = np.meshgrid(xs, ys)
    lay = L.layers(gx, gy, out["eye"])
    keys = ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")
    np.savez_compressed(f"{prefix}_layers.npz", x=xs, y=ys, **{k: lay[k].astype(np.float32) for k in keys})
