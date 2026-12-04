"""The design "dissolve": what the three-dimensional network draws between capillary and arteriole.

The node table of an eye is read and never changed. From it a second table is made, the *drawn table*, which
the bed generator takes in the place of the node table (plan.eye_plan):

1. A segment of the node table whose flow is that of a lumen of ``cut_um`` or more in an eye of average calibre
   is kept as it is: course, lumen, type, flow.
2. A segment below the cut is no long pipe. Where it leaves a kept vessel it begins a *stem*: the stem follows
   the course of the node table, hands ``give_per_mm`` of blood (mm2 of tissue per mm of its length) to the bed
   on its way, and its lumen is the lumen that the node table gives the blood it still carries (the law of
   lumen against flow of this eye, read from its node table; never wider than the node table at that place).
   At a fork of the node table the blood that is left is shared as the node table shares it, and each branch
   goes on as a stem.
3. A stem ends where it carries no more than ``tip_share`` of what it began with: there the vessels that go
   down to the deeper beds (or come up from them) hang, and the last capillaries of the superficial bed leave.
   What the node table has beyond that point is not drawn: the tissue there is supplied by the beds.
4. A stem is cut into pieces of at most ``step``; the bed generator sets its places on the nodes of a stem.
5. (``wave_um`` > 0) The course of a stem swings about the course of the node table by a smooth field fixed
   in the tissue, with an amplitude that grows from nothing at the foot of the stem to ``wave_um`` after
   ``wave_rise`` of its length.

Everything here is a function of the node table and the traits of the eye: no field of view, no order of
building, no generator with state. The one pseudo-random ingredient (the field of rule 5) is a sum of plane
waves whose numbers are hashes of whole numbers (hashing.Noise).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

ARTERY, VEIN = 1, 2
STEM_ROLE_NAME = "dissolving stem"
STREAM_WAVE = 61001

PARAMS: dict[str, Any] = dict(
    cut_um=23.5,  # average lumen (um) from which a segment of the node table is kept as it is; below, it dissolves. 23.5 um is the lumen below which no fundus photograph shows a vessel (geometry.GEOMETRY_PARAMS["twig"]): the highest cut that leaves the fundus picture alone
    cut_inner_um=15.0,  # the same cut near the fovea, nearer than ``cut_radii[0]`` mm (the label cut of the specification: 0.205 mm2 of tissue); between the two radii the cut rises linearly to ``cut_um``
    cut_radii=(0.8, 1.2),  # mm from the fovea (real pictures show as many vessels on the circles of 0.6 and 0.8 mm as the node tables hold from 15 um, on 1.2 mm as they hold from about 22 um)
    give_per_mm=1.2,  # mm2 of tissue (the flow unit of the node table) that a stem hands to the bed per mm of its length: two capillaries at 1.3 mm/s every 27 um in eye 6001 (0.6 and 2.4 were tried: log, rounds 1 and 3)
    tip_share=0.5,  # a stem ends where it carries this share of the blood it began with: what leaves at its tip, down to the two deeper beds, which hold about half of the capillary length (0.2 and 0.7 were tried)
    floor_lumens=(0.0, 0.0),  # a stem is never thinner than this many capillary lumens of the eye (arterial, venous), unless the node table is thinner there (0: no floor)
    step=0.025,  # mm: longest piece of a stem
    least=0.008,  # mm: a branch of a stem shorter than this is not drawn
    wave_um=0.0,  # amplitude (um) of the swing of a stem about the course of the node table (0: none, the design; 8 um was tried on three eyes and moved no count of spokes: log, round 3)
    wave_lengths=(0.06, 0.18),  # mm: wavelengths of that swing
    wave_rise=0.06,  # mm along a stem from its foot over which the swing grows from nothing to its whole amplitude
)

# What the design changes in the parameters of the bed generator (beds.PARAMS), and why. Nothing else of the
# generator's parameters is touched; a caller's own changes win over these.
BED_PARAMS: dict[str, Any] = dict(
    # A stem carries the blood of three to five twigs of the node table, so the vessels by which its blood enters the
    # two deeper beds are more: one landing in the deep bed per 80 pL/s of the pathway (the generator: per 600), up to
    # six (two), each with three short arterioles (two); six short arterioles at the hub in the intermediate bed
    # (three), five short venules where a venule of that bed begins (two).
    landings=(1, 6),
    flow_per_landing=0.8e-4,
    arms=dict(icp_feed=(6, 0.085), icp_drain=(5, 0.085), dcp_feed=(3, 0.085)),
    # The superficial bed fills the room that the thin vessels leave; its drive is lowered so that the slab holds no
    # more capillary than the generator laid beside the whole node table (39.6 mm/mm2 in the ring of eye 6001).
    grow=dict(svp=dict(drive=1.04)),
)


def bed_params(params: dict[str, Any] | None) -> dict[str, Any]:
    """BED_PARAMS with a caller's changes laid over them (group by group)."""

    def over(base: dict, changes: dict) -> dict:
        out = dict(base)
        for name, value in changes.items():
            out[name] = over(out[name], value) if isinstance(out.get(name), dict) and isinstance(value, dict) else value
        return out

    return over(BED_PARAMS, params or {})


def depths(parent: np.ndarray) -> np.ndarray:
    depth = np.zeros(len(parent), np.int32)
    current = parent.copy()
    while True:
        alive = current >= 0
        if not alive.any():
            return depth
        depth[alive] += 1
        current[alive] = parent[current[alive]]


def lumen_law(flow: np.ndarray, average_um: np.ndarray, floor_um: float):
    """Average lumen (um) against flow as the node table of the eye has it for one type of vessel; below the
    least flow of the table Murray's law (lumen ~ flow ** (1/3)) down to ``floor_um``."""
    order = np.argsort(flow, kind="stable")
    f, d = flow[order], average_um[order]
    fu, start = np.unique(f, return_index=True)
    du = np.maximum.accumulate(np.maximum.reduceat(d, start))  # one lumen per flow, never falling with flow

    def law(q: np.ndarray) -> np.ndarray:
        q = np.maximum(np.asarray(q, float), 1e-12)
        inside = np.interp(q, fu, du)
        below = du[0] * (q / fu[0]) ** (1.0 / 3.0)
        return np.maximum(np.where(q < fu[0], below, inside), floor_um)

    return law


def apply(table: pd.DataFrame, traits: dict[str, Any], params: dict[str, Any] | None = None) -> pd.DataFrame:
    """The drawn table of an eye: the kept rows of the node table and the stems. Columns x, y, parent, radius,
    vtype, flow, site as the node table has them, and: ``stem`` (the segment to this node is a piece of a stem),
    ``origin`` (the row of the node table: the row itself for a kept node, for a node of a stem the row on whose
    segment it lies), ``base`` (lumen in um, average eye, with which its stem began; 0 for kept rows)."""
    p = {**PARAMS, **(params or {})}
    unknown = set(p) - set(PARAMS)
    if unknown:
        raise ValueError(f"unknown parameter of dissolve: {sorted(unknown)}")
    x, y = table["x"].to_numpy(float), table["y"].to_numpy(float)
    parent = table["parent"].to_numpy().astype(np.int64)
    radius = table["radius"].to_numpy(float)
    vtype = table["vtype"].to_numpy().astype(np.int8)
    flow = table["flow"].to_numpy(float)
    site = table["site"].to_numpy().astype(np.int64)
    n = len(x)
    eye = table.attrs["anat"]["eye"]
    trait = np.where(vtype == VEIN, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    has_parent = parent >= 0
    average = np.where(has_parent, 2000.0 * radius / trait, np.inf)
    order = np.argsort(depths(parent), kind="stable")
    r0, r1 = p["cut_radii"]
    cut = p["cut_inner_um"] + (p["cut_um"] - p["cut_inner_um"]) * np.clip((np.hypot(x, y) - r0) / max(r1 - r0, 1e-9), 0.0, 1.0)
    kept = ~has_parent | (average >= cut)
    for node in order:  # a kept segment hangs on kept segments (lumens never grow away from the root)
        if has_parent[node] and not kept[parent[node]]:
            kept[node] = False
    floor_um = float(traits["lumen_um"])  # the capillary lumen of the eye
    laws = {}
    for kind in (ARTERY, VEIN):
        rows = has_parent & (vtype == kind) & np.isfinite(radius)
        laws[kind] = lumen_law(flow[rows], average[rows], floor_um / float(np.median(trait[rows])))
    # children of every row, in the order of the node table
    child_order = np.argsort(parent, kind="stable")
    child_order = child_order[parent[child_order] >= 0]
    first = np.searchsorted(parent[child_order], np.arange(n), side="left")
    last = np.searchsorted(parent[child_order], np.arange(n), side="right")

    new_id = np.full(n, -1, np.int64)
    new_id[kept] = np.arange(int(kept.sum()))
    kept_rows = np.flatnonzero(kept)
    out = dict(
        x=list(x[kept_rows]), y=list(y[kept_rows]), parent=[int(new_id[parent[k]]) if parent[k] >= 0 else -1 for k in kept_rows],
        radius=list(radius[kept_rows]), vtype=list(vtype[kept_rows]), flow=list(flow[kept_rows]), site=list(site[kept_rows]),
        stem=[False] * len(kept_rows), origin=list(kept_rows), base=[0.0] * len(kept_rows), along=[0.0] * len(kept_rows),
    )
    give, step, least = float(p["give_per_mm"]), float(p["step"]), float(p["least"])
    count = len(kept_rows)
    stems = 0
    for begin in np.flatnonzero(~kept & has_parent & kept[np.maximum(parent, 0)]):
        stems += 1
        base_um = float(average[begin])
        stack = [(int(begin), int(new_id[parent[begin]]), float(flow[begin]), float(p["tip_share"] * flow[begin]), 0.0)]
        while stack:
            node, up, carried, floor, run = stack.pop()
            carried = min(carried, float(flow[node]))  # never more blood, so never wider, than the node table
            px, py, qx, qy = x[parent[node]], y[parent[node]], x[node], y[node]
            length = float(np.hypot(qx - px, qy - py))
            if carried <= floor or length <= 0.0:
                continue
            share = min(1.0, (carried - floor) / max(give * length, 1e-12))  # the part of this segment that the stem runs
            if share * length < least and share < 1.0:
                continue
            pieces = max(1, int(np.ceil(share * length / step)))
            kind = int(vtype[node])
            for i in range(1, pieces + 1):
                t = share * i / pieces
                left = carried - give * length * t
                out["x"].append(px + t * (qx - px))
                out["y"].append(py + t * (qy - py))
                out["parent"].append(up)
                radius_here = 0.5e-3 * float(laws[kind](left)) * float(trait[node])
                floor_here = float(p["floor_lumens"][0 if kind == ARTERY else 1]) * floor_um
                if floor_here > 0.0:  # (off in the design) never thinner than the floor, never wider than the node table
                    radius_here = max(radius_here, min(0.5e-3 * floor_here, float(radius[node])))
                out["radius"].append(radius_here)
                out["vtype"].append(kind)
                out["flow"].append(left)
                out["site"].append(int(site[node]) if (share == 1.0 and i == pieces) else -1)
                out["stem"].append(True)
                out["origin"].append(int(node))
                out["base"].append(base_um)
                out["along"].append(run + t * length)
                up = count
                count += 1
            if share < 1.0:
                continue  # the stem ends inside this segment
            left = carried - give * length
            kids = child_order[first[node]:last[node]]
            total = float(flow[kids].sum())
            if len(kids) == 0 or total <= 0.0:
                continue
            for kid in kids[::-1]:  # the first child of the node table is walked first
                part = float(flow[kid]) / total
                stack.append((int(kid), up, left * part, floor * part, run + length))
    drawn = pd.DataFrame({k: np.asarray(v) for k, v in out.items()})
    drawn["parent"] = drawn["parent"].astype(np.int64)
    drawn["vtype"] = drawn["vtype"].astype(np.int8)
    drawn["site"] = drawn["site"].astype(np.int64)
    drawn["origin"] = drawn["origin"].astype(np.int64)
    # a stem piece is never wider than the piece it hangs on
    par = drawn["parent"].to_numpy()
    rad = drawn["radius"].to_numpy().copy()
    is_stem = drawn["stem"].to_numpy()
    for k in np.flatnonzero(is_stem):
        if par[k] >= 0 and np.isfinite(rad[par[k]]) and par[par[k]] >= 0:
            rad[k] = min(rad[k], rad[par[k]])
    drawn["radius"] = rad
    if p["wave_um"] > 0 and is_stem.any():
        _wave(drawn, int(traits["seed"]), p)
    drawn.index.name = table.index.name
    drawn.attrs = dict(table.attrs)
    drawn.attrs["dissolve"] = dict(params={k: (list(v) if isinstance(v, tuple) else v) for k, v in p.items()}, stems=int(stems),
                                   rows_of_the_node_table=int(n), rows_kept=int(len(kept_rows)), nodes_of_stems=int(is_stem.sum()))
    return drawn


def _wave(drawn: pd.DataFrame, seed: int, p: dict[str, Any]) -> None:
    """Rule 5: the nodes of a stem are moved by a smooth field of the tissue (two components, each a sum of plane
    waves whose numbers are hashes of whole numbers), by an amplitude that grows from nothing at the foot of the stem
    to ``wave_um`` after ``wave_rise`` of its length. The foot stays on the kept vessel; a kept vessel is not moved."""
    import hashing as H

    noise = H.Noise(H.seed_key(int(seed)), STREAM_WAVE, tuple(p["wave_lengths"]), components=2)
    x, y = drawn["x"].to_numpy(float).copy(), drawn["y"].to_numpy(float).copy()
    k = np.flatnonzero(drawn["stem"].to_numpy())
    amplitude = 1e-3 * p["wave_um"] * np.clip(drawn["along"].to_numpy(float)[k] / max(p["wave_rise"], 1e-9), 0.0, 1.0)
    dx, dy = noise(x[k], y[k], 0), noise(x[k], y[k], 1)
    x[k] += amplitude * dx
    y[k] += amplitude * dy
    drawn["x"], drawn["y"] = x, y
