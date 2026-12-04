"""From the graph of a field to the interchange tables: what stays, smooth courses, files.

Round 2 ("fitted"): no flow is solved and no lumen follows a flow. A vessel stays when it lies
on a way between a drawn artery and a drawn vein; ``flow`` and ``speed`` are written as NaN.
(``assemble_units.py.txt`` is the file of the prototype "units" with its solve.)
"""

from __future__ import annotations

import json
import resource
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import interchange as ix
import layers as L
import pattern as PT
from beds import ARTERY, ROLE_NAMES, STREAMS, TREE, VEIN
from field import build


def settle(out: dict[str, Any]) -> np.ndarray:
    """Which links stay: every vessel that is not drawn must lie on a way from a drawn artery to
    a drawn vein. Blind ends go, again and again; then every connected part of the vessels
    that are not drawn which does not touch both a drawn artery and a drawn vein."""
    net = out["net"]
    links = net.links
    a, b, role = links["a"], links["b"], links["role"]
    n = net.count
    is_tree = role == TREE
    tree_node = np.zeros(n, bool)
    tree_node[: out["tree_nodes"]] = True
    alive = PT.without_blind_ends(n, a, b, np.ones(len(a), bool), tree_node)
    alive |= is_tree
    # parts of the beds, joined through their own vessels only
    sel = alive & ~is_tree
    graph = coo_matrix((np.ones(int(sel.sum())), (a[sel], b[sel])), shape=(n, n))
    _, label = connected_components(graph, directed=False)
    tree_type = np.zeros(n, np.int8)
    tree_type[: out["tree_nodes"]] = out["tree_type"]
    touches_a, touches_v = np.zeros(label.max() + 1, bool), np.zeros(label.max() + 1, bool)
    touches_a[label[tree_type == ARTERY]] = True
    touches_v[label[tree_type == VEIN]] = True
    # a part touches a tree where one of its links ends on a point of the tree
    part = label[np.where(tree_node[a], b, a)]
    good = touches_a[part] & touches_v[part]
    stays = alive & (is_tree | good)
    out["report"]["blind_links"] = int((~alive).sum())
    out["report"]["links_in_parts_without_a_way"] = int((alive & ~is_tree & ~good).sum())
    return stays


def courses(out: dict[str, Any], stays: np.ndarray) -> dict[str, np.ndarray]:
    """Cut every link into short straight pieces along a smooth course (pattern.course_pieces)."""
    net, p, f, seed = out["net"], out["params"], out["fitted"], out["plan"]["seed"]
    links = {k: v[stays] for k, v in net.links.items()}
    stream = STREAMS["warp"] + PT.S_SWING
    k1, k2 = links["key1"], links["key2"]
    swing = links["sway"] * (0.5 + PT.hash01(seed, stream, k1, k2, 1)) * np.where(PT.hash01(seed, stream, k1, k2, 2) < 0.5, -1.0, 1.0)
    phase = PT.hash01(seed, stream, k1, k2, 3)
    turns = 0.35 + 0.5 * PT.hash01(seed, stream, k1, k2, 4)
    warp = PT.Noise(seed, STREAMS["warp"], f["warp_lengths"], components=2)
    geo = PT.course_pieces(net.x, net.y, net.z, links["a"], links["b"], links["before"], links["after"], links["role"] == TREE,
                           swing, phase, turns, net.warp, warp, 1e-3 * f["warp_um"], p["piece"])
    geo["links"] = links
    return geo


def tables(out: dict[str, Any], geo: dict[str, np.ndarray]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The two tables of the interchange format, cut to the box (field and margin) by the middles
    of the pieces; nodes that no piece uses are left out."""
    links, link = geo["links"], geo["link"]
    x, y, z, a, b = geo["x"], geo["y"], geo["z"], geo["a"], geo["b"]
    x0, y0, x1, y1 = out["box"]
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    keep = (mx >= x0) & (mx <= x1) & (my >= y0) & (my <= y1)
    a, b, link = a[keep], b[keep], link[keep]
    used = np.zeros(len(x), bool)
    used[a] = True
    used[b] = True
    new_id = np.cumsum(used) - 1
    nodes = pd.DataFrame({"x": x[used], "y": y[used], "depth": z[used]})
    nodes.index.name = "node"
    nodes["pressure"] = np.nan  # not solved in this round
    segments = pd.DataFrame(
        {
            "a": new_id[a],
            "b": new_id[b],
            "radius": links["radius"][link],
            "kind": links["kind"][link].astype(np.int8),
            "bed": links["bed"][link].astype(np.int8),
            "flow": np.nan,
            "speed": np.nan,
            "role": links["role"][link].astype(np.int8),
            "unit": links["unit"][link].astype(np.int32),
            "link": link.astype(np.int32),
        }
    )
    return nodes, segments


def ring_polygon(nodes: pd.DataFrame, segments: pd.DataFrame) -> list[list[float]]:
    """The terminal ring as it is written: the middles of its pieces, in order of their angle about the fovea."""
    ring = segments[segments["role"] == 4]
    if len(ring) == 0:
        return []
    mx = 0.5 * (nodes["x"].to_numpy()[ring["a"]] + nodes["x"].to_numpy()[ring["b"]])
    my = 0.5 * (nodes["y"].to_numpy()[ring["a"]] + nodes["y"].to_numpy()[ring["b"]])
    order = np.argsort(np.arctan2(my, mx))
    return [[float(mx[k]), float(my[k])] for k in order]


def make(seed: int, centre: tuple[float, float], side: float, margin: float = 0.6, prefix: str | Path | None = None,
         params: dict | None = None) -> dict[str, Any]:
    """Build and (with ``prefix``) save the network of one field."""
    start = time.time()
    out = build(seed, centre, side, margin, params)
    t_build = time.time() - start
    stays = settle(out)
    geo = courses(out, stays)
    t_course = time.time() - start - t_build
    nodes, segments = tables(out, geo)
    eye = out["eye"]
    ring = out["ring"]
    meta = dict(
        what="design 'fitted' (round 2): the trees, units, layers and nerve-fibre bed of 'units'; the superficial, intermediate and deep bed "
             "and the terminal ring as foams between islands of tissue; no flow solved",
        seed=int(seed),
        field=dict(centre=[float(centre[0]), float(centre[1])], side=float(side), margin=float(margin)),
        anat=out["plan"]["table"].attrs["anat"],
        traits=eye,
        avascular_zone_outline_mm=ring_polygon(nodes, segments) or [[float(v[0]), float(v[1])] for v in ring],
        avascular_zone_planned_mm=[[float(v[0]), float(v[1])] for v in ring],
        avascular_zone_outline_deg_mm=sorted([float(np.degrees(np.arctan2(v[1], v[0])) % 360), float(np.hypot(*v))] for v in ring),
        roles=list(ROLE_NAMES),
        columns=dict(
            nodes="x, y, depth (mm); pressure (not solved: NaN)",
            segments="a, b, radius (mm), kind, bed, flow and speed (not solved: NaN), role (index into roles), "
            "unit (index of the terminal of the eye whose pathway the vessel belongs to, -1 for none), link (the vessel between two nodes of the graph)",
        ),
        units=[dict(index=u["index"], vessel=u["vtype"], pattern=u["pattern"], x=u["x"], y=u["y"], flow_mm3_s=u["flow"]) for u in out["units"]],
        crossings=[dict(x=float(cx), y=float(cy), artery_on_top=bool(top)) for cx, cy, top in
                   zip(out["crossings"]["x"], out["crossings"]["y"], out["crossings"]["artery_on_top"])],
        report=out["report"],
        fitted=out["fitted"],
        seconds=dict(geometry=round(t_build, 2), courses=round(t_course, 2), flow=0.0),
        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
        unsolved_units=[],
    )
    if prefix is not None:
        ix.save(prefix, nodes, segments, meta)
        save_layers(prefix, out)
    return dict(out=out, nodes=nodes, segments=segments, meta=meta, geometry=geo)


def save_layers(prefix: str | Path, out: dict[str, Any], step: float = 0.02) -> None:
    """The layer boundaries of the field on a grid (mm below the inner limiting membrane), for
    the instrument: PREFIX_layers.npz with x, y and one array per boundary."""
    x0, y0, x1, y1 = out["box"]
    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step)
    gx, gy = np.meshgrid(xs, ys)
    lay = L.layers(gx, gy, out["eye"])
    keys = ("z_nfl_gcl", "z_gcl_ipl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")
    np.savez_compressed(f"{prefix}_layers.npz", x=xs, y=ys, **{k: lay[k].astype(np.float32) for k in keys})
