"""The plan of the units of one eye: which drawn terminal is which kind of feeding or draining
pathway, how much blood it carries and where the collecting venules of the deep bed begin.

Made once per eye from the growth state and the node table; nothing in it depends on a field
of view, so two fields of one eye share their units.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

import dissolve
import layers as L
from grow import grown

ARTERY, VEIN = 1, 2
STREAM_FEED, STREAM_DRAIN, STREAM_VORTEX = 41011, 41012, 41013

# An 2020 (150 arterioles) and Cabral 2022 (422 connections): 79 and 78 % of the arterioles
# feed the superficial bed and go on to the intermediate one, 21 and 22 % dive straight to it.
FEED_DIRECT = 0.21
# Share of the venules by the beds they drain; between An 2020 (150 pathways) and Cabral 2022
# (459), which give 34.2 and 32, 18.9 and 30, 17.9 and 13, 15.6 and 21, 7.6 and 3, 4.0 and 1,
# 1.7 and 0 %.
DRAIN_PATTERNS = (("S", 0.33), ("SI", 0.25), ("SID", 0.155), ("ID", 0.18), ("I", 0.05), ("D", 0.025), ("SD", 0.01))
VORTEX_REACH = 0.26  # mm: how far from its venule a collecting venule can begin
VORTEX_APART = 0.40  # mm: collecting venules closer than this push each other apart
MAJOR, MINOR = 1.0, 0.55  # weight of a vortex whose venule is a deep venule / a tributary
DEEP_COVER = 0.45  # mm: a venule with no deep-draining venule this near drains the deep bed as well


def _depths(parent: np.ndarray) -> np.ndarray:
    depth = np.zeros(len(parent), np.int32)
    current = parent.copy()
    while True:
        alive = current >= 0
        if not alive.any():
            return depth
        depth[alive] += 1
        current[alive] = parent[current[alive]]


@lru_cache(maxsize=4)
def eye_plan(seed: int) -> dict[str, Any]:
    state, nodes = grown(seed)
    traits = L.eye_traits(seed, state["anat"])
    node_table = nodes
    nodes = dissolve.apply(node_table, traits)  # design "dissolve": the drawn table takes the place of the node table
    n = len(nodes)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    parent = nodes["parent"].to_numpy().astype(np.int64)
    radius = nodes["radius"].to_numpy()
    vtype = nodes["vtype"].to_numpy().astype(np.int8)
    flow = nodes["flow"].to_numpy()
    site = nodes["site"].to_numpy().astype(np.int64)
    has_parent = parent >= 0
    children = np.zeros(n, np.int32)
    np.add.at(children, parent[has_parent], 1)
    child_flow = np.zeros(n)
    np.add.at(child_flow, parent[has_parent], flow[has_parent])
    leak = np.clip(flow - child_flow, 0.0, None)  # what leaves (enters) the tree at this node
    length = np.zeros(n)
    length[has_parent] = np.hypot(x[has_parent] - x[parent[has_parent]], y[has_parent] - y[parent[has_parent]])
    terminal = children == 0

    # every node hands what leaves the tree at it to the nearest terminal downstream of it
    depth = _depths(parent)
    order = np.argsort(-depth, kind="stable")
    best_distance = np.where(terminal, 0.0, np.inf)
    best_terminal = np.where(terminal, np.arange(n), -1)
    for node in order:
        up = parent[node]
        if up >= 0 and best_distance[node] + length[node] < best_distance[up]:
            best_distance[up] = best_distance[node] + length[node]
            best_terminal[up] = best_terminal[node]
    unit_flow = np.zeros(n)
    np.add.at(unit_flow, best_terminal, leak)
    # flow of every drawn segment (from its parent to the node), in units of the engine
    carried = unit_flow.copy()
    for node in order:
        up = parent[node]
        if up >= 0:
            carried[up] += carried[node]
    root_flow = float(carried[~has_parent & (vtype == ARTERY)].sum())
    per_unit = traits["blood_flow_ul_min"] / 60.0 / root_flow  # mm^3 per second per engine unit

    terminals = np.flatnonzero(terminal)
    twigs = {}
    for tip in terminals:
        chain = [int(tip)]
        node = tip
        while parent[node] >= 0 and children[parent[node]] == 1 and parent[parent[node]] >= 0:
            node = parent[node]
            chain.append(int(node))
        twigs[int(tip)] = chain

    # the kind of every pathway: one number per tissue site and system, read at the site of the tip
    sites = len(state["pts"])
    u_feed = np.random.default_rng([seed, STREAM_FEED]).random(sites)
    u_drain = np.random.default_rng([seed, STREAM_DRAIN]).random(sites)
    rng_vortex = np.random.default_rng([seed, STREAM_VORTEX])
    v_angle, v_reach = rng_vortex.uniform(0, 2 * np.pi, sites), rng_vortex.uniform(0.25, 1.0, sites)
    key = np.where(site[terminals] >= 0, site[terminals], terminals % sites)
    pattern = np.empty(len(terminals), dtype=object)
    edges = np.cumsum([share for _, share in DRAIN_PATTERNS])
    for i, tip in enumerate(terminals):
        if vtype[tip] == ARTERY:
            pattern[i] = "I" if u_feed[key[i]] < FEED_DIRECT else "SI"
        else:
            pattern[i] = DRAIN_PATTERNS[int(np.searchsorted(edges, u_drain[key[i]], side="right").clip(0, len(edges) - 1))][0]

    # The shares above were counted where pathways are dense (9 to 11 per mm^2). Where they are sparse
    # the deep bed would be left without a venule: a venule that has no deep-draining venule within
    # DEEP_COVER takes the deep bed too. The venules are asked in the order of the node table.
    cell = DEEP_COVER
    taken: dict[tuple[int, int], list[tuple[float, float]]] = {}

    def covered(px: float, py: float) -> bool:
        cx_, cy_ = int(np.floor(px / cell)), int(np.floor(py / cell))
        for i in (cx_ - 1, cx_, cx_ + 1):
            for j in (cy_ - 1, cy_, cy_ + 1):
                for qx, qy in taken.get((i, j), ()):
                    if (qx - px) ** 2 + (qy - py) ** 2 < DEEP_COVER**2:
                        return True
        return False

    venous = [i for i, tip in enumerate(terminals) if vtype[tip] == VEIN]
    for i in venous:
        if "D" in pattern[i]:
            taken.setdefault((int(np.floor(x[terminals[i]] / cell)), int(np.floor(y[terminals[i]] / cell))), []).append((x[terminals[i]], y[terminals[i]]))
    for i in venous:
        px, py = float(x[terminals[i]]), float(y[terminals[i]])
        if "D" not in pattern[i] and not covered(px, py):
            pattern[i] = pattern[i] + "D"
            taken.setdefault((int(np.floor(px / cell)), int(np.floor(py / cell))), []).append((px, py))

    # where the collecting venule of a deep unit begins: off its venule, away from the others
    deep = np.array([vtype[t] == VEIN and "D" in p for t, p in zip(terminals, pattern)])
    tips = np.column_stack([x[terminals], y[terminals]])
    centre = tips.copy()
    offset = VORTEX_REACH * v_reach[key] * 0.7
    centre[deep, 0] += offset[deep] * np.cos(v_angle[key][deep])
    centre[deep, 1] += offset[deep] * np.sin(v_angle[key][deep])
    weight = np.array([MAJOR if p in ("ID", "D") else MINOR for p in pattern])
    idx = np.flatnonzero(deep)
    for _ in range(12):
        c = centre[idx]
        tree = cKDTree(c)
        pairs = tree.query_pairs(VORTEX_APART, output_type="ndarray")
        push = np.zeros_like(c)
        if len(pairs):
            delta = c[pairs[:, 0]] - c[pairs[:, 1]]
            dist = np.maximum(np.hypot(delta[:, 0], delta[:, 1]), 1e-6)
            force = (VORTEX_APART - dist)[:, None] * delta / dist[:, None] * 0.25
            np.add.at(push, pairs[:, 0], force)
            np.add.at(push, pairs[:, 1], -force)
        c = c + push
        away = c - tips[idx]
        far = np.maximum(np.hypot(away[:, 0], away[:, 1]), 1e-9)
        c = tips[idx] + away * np.minimum(1.0, VORTEX_REACH / far)[:, None]
        centre[idx] = c
    # no collecting venule begins where the deep bed does not exist: near the fovea, on the disc
    lay = L.layers(centre[idx, 0], centre[idx, 1], traits)
    thin_place = (1e3 * lay["inner"] < traits["t_crit"] + 45.0) & (np.hypot(centre[idx, 0], centre[idx, 1]) < 1.5)
    on_disc = np.hypot(centre[idx, 0] - traits["disc"][0], centre[idx, 1] - traits["disc"][1]) < 1.05 * traits["disc_radius"]
    back = idx[thin_place | on_disc]
    centre[back] = tips[back]

    return dict(
        seed=seed,
        state=state,
        table=nodes,
        traits=traits,
        x=x, y=y, parent=parent, radius=radius, vtype=vtype, site=site, children=children,
        engine_flow=flow,
        carried=carried * per_unit,  # mm^3 per second in every drawn segment, by the units
        per_unit=per_unit,
        terminals=terminals,
        pattern=pattern,
        unit_flow=unit_flow[terminals] * per_unit,
        twigs=twigs,
        vortex=centre,
        vortex_weight=weight,
        depth=depth,
        node_table=node_table,  # design "dissolve": the node table of the eye, unchanged
        stem=nodes["stem"].to_numpy(), origin=nodes["origin"].to_numpy(), stem_base_um=nodes["base"].to_numpy(),
    )
