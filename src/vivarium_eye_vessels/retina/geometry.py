"""Vessel geometry: from the trees on the plexus to the node table of drawable vessels.

This module is the GEOMETRY half of the generator. It reads a
growth state (plexus.init_state / plexus.step) and returns the vessels as they are
at that moment: which channels are vessels (flow above the capillary level), their
calibers (from the flow they carry, so Murray-consistent by construction), and their
paths (plexus zigzag relaxed to smooth courses without creating same-type crossings).

    nodes = vessel_nodes(state)      # the node table (mm) of the package docstring

Flows are in mm^2 of tissue supplied (see plexus.py).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ARTERY, VEIN = 1, 2

GEOMETRY_PARAMS: dict = dict(
    q_min=0.485,  # mm^2 of tissue: flow below which a channel is capillary (not a vessel)
    r_tip=0.0115,  # mm, radius at flow q_min
    murray_k=3.3,  # radius ~ flow**(1/k)
    vein_ratio=1.18,  # vein radius / artery radius at equal flow
    min_twig_nodes=2,  # a side twig of a single plexus edge is not told from the capillary bed
    # (flow in mm^2, rounds of relaxation): larger vessels are straighter
    smooth_levels=((0.0, 1), (1.39, 3), (17.3, 6), (69.3, 10)),
    smooth_lambda=0.5,
)


def _crossing_pairs(
    p0: np.ndarray, p1: np.ndarray, ids: np.ndarray, parents: np.ndarray
) -> np.ndarray:
    """Pairs (i, j) of segments that properly cross and do not share a node."""
    mid = (p0 + p1) / 2
    half = np.linalg.norm(p1 - p0, axis=1) / 2
    pairs = cKDTree(mid).query_pairs(r=2 * float(half.max()) + 1e-9, output_type="ndarray")
    if len(pairs) == 0:
        return pairs
    i, j = pairs[:, 0], pairs[:, 1]
    adjacent = (ids[i] == parents[j]) | (ids[j] == parents[i]) | (parents[i] == parents[j])
    i, j = i[~adjacent], j[~adjacent]

    def cross(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

    d1, d2 = p1[i] - p0[i], p1[j] - p0[j]
    denom = cross(d1, d2)
    ok = np.abs(denom) > 1e-15
    safe = np.where(ok, denom, 1.0)
    t = np.where(ok, cross(p0[j] - p0[i], d2) / safe, -1)
    u = np.where(ok, cross(p0[j] - p0[i], d1) / safe, -1)
    hit = (t > 1e-9) & (t < 1 - 1e-9) & (u > 1e-9) & (u < 1 - 1e-9)
    return np.column_stack([i[hit], j[hit]])


def _main_child(parent: np.ndarray, flow: np.ndarray) -> np.ndarray:
    """The child that carries the most flow (-1 for a terminal)."""
    main = np.full(len(parent), -1, dtype=np.int64)
    has = np.flatnonzero(parent >= 0)
    if len(has) == 0:
        return main
    order = has[np.lexsort((flow[has], parent[has]))]
    last = np.r_[parent[order][1:] != parent[order][:-1], True]
    main[parent[order][last]] = order[last]
    return main


def _extract(tree: Any, pts: np.ndarray, g: dict, vtype: int) -> dict:
    """Vessels (flow above the capillary level) of one system, relaxed to smooth paths."""
    visible = tree.attached & (tree.flow >= g["q_min"])
    visible[tree.root] = True
    if g["min_twig_nodes"] > 1:
        n_vis_children = np.bincount(
            tree.par[visible & (tree.par >= 0)], minlength=len(tree.par)
        )
        lone = visible & (n_vis_children == 0) & (tree.par >= 0)
        lone &= n_vis_children[np.maximum(tree.par, 0)] >= 2
        visible &= ~lone
    ids = np.flatnonzero(visible)
    remap = np.full(len(tree.par), -1, dtype=np.int64)
    remap[ids] = np.arange(len(ids))
    parent = np.where(tree.par[ids] >= 0, remap[np.maximum(tree.par[ids], 0)], -1)
    flow = tree.flow[ids]
    mesh_pos = pts[ids].copy()
    pos = mesh_pos.copy()
    main = _main_child(parent, flow)
    interior = np.flatnonzero((parent >= 0) & (main >= 0))
    lam = g["smooth_lambda"]
    rounds = np.zeros(len(ids), dtype=np.int64)
    for level_flow, level_rounds in g["smooth_levels"]:
        rounds[flow >= level_flow] = level_rounds
    for it in range(int(rounds.max()) if len(rounds) else 0):
        sel = interior[rounds[interior] > it]
        target = 0.5 * (pos[parent[sel]] + pos[main[sel]])
        pos[sel] += lam * (target - pos[sel])
    scale = g["vein_ratio"] if vtype == VEIN else 1.0
    radius = (
        scale * g["r_tip"] * (np.maximum(flow, 1e-12) / g["q_min"]) ** (1.0 / g["murray_k"])
    )
    return dict(
        ids=ids,
        parent=parent,
        flow=flow,
        pos=pos,
        mesh_pos=mesh_pos,
        main=main,
        radius=radius,
        vtype=vtype,
    )


def _subdivide(t: dict) -> dict:
    """Insert one node per segment on a smooth curve through the relaxed nodes."""
    parent, main, n = t["parent"], t["main"], len(t["parent"])
    child = np.flatnonzero(parent >= 0)
    par = parent[child]

    def midpoints(pos: np.ndarray) -> np.ndarray:
        a, b = pos[par], pos[child]
        grand = parent[par]
        on_main = main[par] == child
        before = np.where(
            ((grand >= 0) & on_main)[:, None], pos[np.maximum(grand, 0)], 2 * a - b
        )
        nxt = main[child]
        after = np.where((nxt >= 0)[:, None], pos[np.maximum(nxt, 0)], 2 * b - a)
        return (-before + 9 * a + 9 * b - after) / 16.0

    new_ids = n + np.arange(len(child))
    pos = np.vstack([t["pos"], midpoints(t["pos"])])
    safe = np.vstack([t["mesh_pos"], 0.5 * (t["mesh_pos"][par] + t["mesh_pos"][child])])
    parent2 = np.r_[parent, par]
    parent2[child] = new_ids
    radius = np.r_[t["radius"], t["radius"][child]]
    flow = np.r_[t["flow"], t["flow"][child]]
    site = np.r_[t["ids"], np.full(len(child), -1, dtype=np.int64)]
    return dict(
        pos=pos,
        safe=safe,
        parent=parent2,
        radius=radius,
        flow=flow,
        vtype=t["vtype"],
        site=site,
    )


def _remove_crossings(t: dict) -> int:
    """Undo relaxation where it made two vessels of one system cross: first the
    thinner vessel's node follows the larger vessel's displacement, then nodes fall
    back to their plexus positions (the plexus is planar, so this ends clean)."""
    pos, safe, parent = t["pos"], t["safe"], t["parent"]
    child = np.flatnonzero(parent >= 0)
    if len(child) == 0:
        return 0
    reverted = np.zeros(len(parent), bool)
    for round_ in range(60):
        pairs = _crossing_pairs(pos[parent[child]], pos[child], child, parent[child])
        if len(pairs) == 0:
            return int(reverted.sum())
        a, b = child[pairs[:, 0]], child[pairs[:, 1]]
        if round_ < 6:
            # the thinner vessel keeps its plexus position relative to the larger vessel's
            # segment, which relaxation has moved and turned
            flow = t["flow"]
            for i, j in zip(a, b):
                low, high = (i, j) if flow[i] <= flow[j] else (j, i)
                base = parent[high]
                turn = np.arctan2(*(pos[high] - pos[base])[::-1]) - np.arctan2(
                    *(safe[high] - safe[base])[::-1]
                )
                c, s = np.cos(turn), np.sin(turn)
                twig = [low]
                if parent[low] not in (base, high) and flow[parent[low]] <= flow[low] * 1.001:
                    twig.append(parent[low])
                for node in twig:
                    rel = safe[node] - safe[base]
                    pos[node] = pos[base] + [c * rel[0] - s * rel[1], s * rel[0] + c * rel[1]]
                    reverted[node] = True
            continue
        bad = np.unique(np.r_[a, b])
        bad = np.unique(np.r_[bad, parent[bad]])
        bad = bad[bad >= 0]
        if round_ >= 9:  # widen the neighbourhood that falls back
            grow = np.zeros(len(parent), bool)
            grow[bad] = True
            for _ in range(min(round_ - 8, 20)):
                up = parent[grow & (parent >= 0)]
                grow[up] = True
                grow[child[grow[parent[child]]]] = True
            grow |= reverted
            bad = np.flatnonzero(grow)
        reverted[bad] = True
        pos[bad] = safe[bad]
    pos[:] = safe
    return int(len(parent))


def vessel_nodes(state: dict, params: dict | None = None) -> pd.DataFrame:
    """The node table (mm) of the arteriole and venule trees as they are in ``state``."""
    g = dict(GEOMETRY_PARAMS)
    if params:
        g.update(params)
    frames, offset = [], 0
    stats = {"shared_edges_cut": state.get("shared_edges_cut", 0), "step": state["step"]}
    with np.errstate(all="ignore"):
        for vt in (ARTERY, VEIN):
            t = _subdivide(_extract(state["trees"][vt], state["pts"], g, vt))
            stats[f"reverted_{vt}"] = _remove_crossings(t)
            n = len(t["parent"])
            frames.append(
                pd.DataFrame(
                    {
                        "x": t["pos"][:, 0],
                        "y": t["pos"][:, 1],
                        "z": 0.0,
                        "parent": np.where(t["parent"] >= 0, t["parent"] + offset, -1),
                        "radius": t["radius"],
                        "vtype": vt,
                        "layer": 0,
                        "link": -1,
                        "flow": t["flow"],
                        "site": t["site"],
                    },
                    index=np.arange(offset, offset + n),
                )
            )
            offset += n
    nodes = pd.concat(frames)
    nodes.attrs["stats"] = stats
    anat = state["anat"]
    nodes.attrs["anat"] = {
        "disc": [float(v) for v in anat["disc"]],
        "disc_radius": float(anat["disc_radius"]),
        "fovea": [float(v) for v in anat["fovea"]],
    }
    return nodes
