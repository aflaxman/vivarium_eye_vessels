"""What the growth state and the node table give the capillary model: the drawn arterioles
and venules, the channels below the drawn level, the pathways they form, and their depth.

Nothing here changes the state or the node table.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import hashing
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry

PATHWAY_UM = 20.0  # a vessel thinner than this that leaves a wider one starts a pathway (An 2020: a3 against a4)
CHANNEL_STEP = 0.012  # mm between the nodes of a channel
CHANNEL_BOW = 0.10  # lateral bow of a channel over its length (sd)
WOBBLE = 0.007  # mm, sd of the sway of a channel about that course


@dataclass
class Trees:
    """Arrays over tissue sites (``site_*``) and the vessel pieces in a box."""

    pts: np.ndarray
    weight: np.ndarray
    par: dict[int, np.ndarray]
    flow: dict[int, np.ndarray]
    diameter_um: dict[int, np.ndarray]  # by the caliber law of the eye, for every site and system
    drawn: dict[int, np.ndarray]  # bool: the site has a node of this system in the node table
    end_xy: dict[int, np.ndarray]  # where the vessel of the system is at the site (drawn node, else the site)
    end_node: dict[int, np.ndarray]  # node id of the node table there, or -1
    pathway: dict[int, np.ndarray]  # root site of the pathway of the site, -1 on arteries and veins
    root: dict[int, int]
    perfusion: float  # mm^3 per second per mm^2 of demand
    anchor: dict[int, np.ndarray] = None  # the drawn site that the site hangs on (itself if drawn)
    level: dict[int, np.ndarray] = None  # channels between the site and that vessel; -1 if it hangs on none


def read(state: dict[str, Any], nodes: pd.DataFrame, total_flow_ul_min: float = 44.0) -> Trees:
    pts = np.asarray(state["pts"], dtype=float)
    n = len(pts)
    g = geometry._of_eye(geometry.parameters(None), state["anat"])
    out = Trees(pts, np.asarray(state["mesh"]["weight"], dtype=float), {}, {}, {}, {}, {}, {}, {}, {}, 0.0, {}, {})
    out.perfusion = total_flow_ul_min / 60.0 / float(out.weight.sum())
    for vt in (ARTERY, VEIN):
        tree = state["trees"][vt]
        par = np.asarray(tree.par).copy()
        flow = np.asarray(tree.flow, dtype=float)
        diameter = geometry.diameter_um(flow, vt, g)
        rows = nodes[(nodes["vtype"] == vt) & (nodes["site"] >= 0)]
        drawn = np.zeros(n, bool)
        drawn[rows["site"].to_numpy()] = True
        end_xy = pts.copy()
        end_xy[rows["site"].to_numpy()] = rows[["x", "y"]].to_numpy()
        end_node = np.full(n, -1, dtype=np.int64)
        end_node[rows["site"].to_numpy()] = rows.index.to_numpy()
        # the drawn diameter is that of the node table (the law, but exactly as drawn)
        diameter[rows["site"].to_numpy()] = 2000.0 * rows["radius"].to_numpy()
        thin = (diameter < PATHWAY_UM) & (par >= 0) & np.asarray(tree.attached)
        starts = thin & ~thin[np.maximum(par, 0)]
        jump = np.where(starts | ~thin, np.arange(n), par)
        for _ in range(40):
            nxt = jump[jump]
            if (nxt == jump).all():
                break
            jump = nxt
        # the drawn vessel that every site hangs on, and the number of channels between them
        hop = np.where(drawn | (par < 0), np.arange(n), par)
        level = np.where(drawn | (par < 0), 0, 1)
        for _ in range(40):
            nxt = hop[hop]
            if (nxt == hop).all():
                break
            level = level + np.where(nxt != hop, level[hop], 0)
            hop = nxt
        out.anchor[vt], out.level[vt] = hop, np.where(drawn[hop], level, -1)
        out.par[vt], out.flow[vt], out.diameter_um[vt] = par, flow, diameter
        out.drawn[vt], out.end_xy[vt], out.end_node[vt] = drawn, end_xy, end_node
        out.pathway[vt] = np.where(thin, jump, -1)
        out.root[vt] = int(tree.root)
    return out


def drawn_segments(nodes: pd.DataFrame, box: tuple[float, float, float, float]) -> pd.DataFrame:
    """Rows of the node table whose segment (parent to node) touches the box, with the
    position of the parent. Roots are kept as rows without a parent."""
    parent = nodes["parent"].to_numpy()
    index = nodes.index.to_numpy()
    lookup = pd.Series(np.arange(len(nodes)), index=index)
    has = parent >= 0
    prow = np.where(has, lookup.reindex(np.where(has, parent, index[0])).to_numpy(), 0)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    px, py = np.where(has, x[prow], x), np.where(has, y[prow], y)

    def inside(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        return (u >= box[0]) & (u <= box[2]) & (v >= box[1]) & (v <= box[3])

    keep = inside(x, y) | inside(px, py)
    out = nodes.loc[keep, ["x", "y", "parent", "radius", "vtype", "flow", "site"]].copy()
    out["px"], out["py"] = px[keep], py[keep]
    out["in"], out["parent_in"] = inside(x, y)[keep], (inside(px, py) & has)[keep]
    return out


def channels(trees: Trees, seed: int, box: tuple[float, float, float, float], vt: int):
    """The channels below the drawn level that touch the box, as gently bowed polylines from
    the vessel they hang on to their tissue site. Returns (site of each channel, list of
    (k, 2) arrays, diameter in um, flow in mm^2)."""
    par, drawn, end = trees.par[vt], trees.drawn[vt], trees.end_xy[vt]
    is_channel = (par >= 0) & ~drawn & (trees.flow[vt] > 0)
    start = end[np.maximum(par, 0)]
    stop = trees.pts

    def inside(p: np.ndarray) -> np.ndarray:
        return (p[:, 0] >= box[0]) & (p[:, 0] <= box[2]) & (p[:, 1] >= box[1]) & (p[:, 1] <= box[3])

    sites = np.flatnonzero(is_channel & (inside(start) | inside(stop)))
    lines = []
    wave_x = hashing.waves(seed, hashing.CHANNEL + 10 * vt, (0.04, 0.07, 0.11))
    wave_y = hashing.waves(seed, hashing.CHANNEL + 10 * vt + 1, (0.04, 0.07, 0.11))
    bow = CHANNEL_BOW * np.clip(hashing.normal(seed, hashing.CHANNEL, sites, vt), -2, 2)
    for k, s in enumerate(sites):
        a, b = start[s], stop[s]
        chord = b - a
        length = float(np.hypot(chord[0], chord[1]))
        pieces = max(int(round(length / CHANNEL_STEP)), 2)
        t = np.linspace(0.0, 1.0, pieces + 1)[:, None]
        normal = np.array([-chord[1], chord[0]])
        line = a + t * chord + 4.0 * t * (1.0 - t) * bow[k] * normal
        sway = WOBBLE * np.column_stack([hashing.noise(line, wave_x), hashing.noise(line, wave_y)])
        lines.append(line + np.sin(np.pi * t) * sway)
    return sites, lines, trees.diameter_um[vt][sites], trees.flow[vt][sites]


def crossing_order(
    seed: int,
    xy: np.ndarray,
    radius: np.ndarray,
    artery: np.ndarray,
    depth: np.ndarray,
    key: np.ndarray,
    disc_x: float,
    share_temporal: float = 0.74,
    share_nasal: float = 0.60,
    wall: float = 0.004,
    cover: float = 0.006,
) -> tuple[np.ndarray, int, int]:
    """Depth of the vessel nodes after arteries and veins that would run into each other
    have been put over and under. A node of an artery and a node of a vein conflict when
    their lumens overlap in projection and in depth. The artery is on top in 74 % of the
    conflicts temporal of the disc and 60 % nasal of it (Feist 1992); the choice is made
    per place of a 0.2 mm grid (a tissue-fixed number), the upper vessel rises to the inner
    limit, the lower one dives below it. Returns (depth, conflicts, artery on top)."""
    depth = depth.copy()
    a_idx, v_idx = np.flatnonzero(artery), np.flatnonzero(~artery)
    if len(a_idx) == 0 or len(v_idx) == 0:
        return depth, 0, 0
    reach = float(radius.max()) * 2 + wall
    found = cKDTree(xy[a_idx]).sparse_distance_matrix(cKDTree(xy[v_idx]), reach, output_type="ndarray")
    ia, iv = a_idx[found["i"]], v_idx[found["j"]]
    clash = (found["v"] < radius[ia] + radius[iv]) & (np.abs(depth[ia] - depth[iv]) < radius[ia] + radius[iv] + wall)
    ia, iv = ia[clash], iv[clash]
    if len(ia) == 0:
        return depth, 0, 0
    mid = 0.5 * (xy[ia] + xy[iv])
    cell_x, cell_y = np.floor(mid[:, 0] / 0.2).astype(np.int64), np.floor(mid[:, 1] / 0.2).astype(np.int64)
    share = np.where(mid[:, 0] < disc_x, share_temporal, share_nasal)
    artery_top = hashing.uniform(seed, hashing.CROSSING, cell_x, cell_y) < share
    top = np.where(artery_top, ia, iv)
    bottom = np.where(artery_top, iv, ia)
    top_depth = np.minimum(depth[top], np.maximum(radius[top] + cover, depth[top] - 0.5 * (radius[bottom] + wall)))
    np.minimum.at(depth, top, top_depth)
    np.maximum.at(depth, bottom, depth[top] + radius[top] + radius[bottom] + wall)
    events = len(np.unique(cell_x * 100003 + cell_y))
    return depth, events, int(len(np.unique((cell_x * 100003 + cell_y)[artery_top])))
