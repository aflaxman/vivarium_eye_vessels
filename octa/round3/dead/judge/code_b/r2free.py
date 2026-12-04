"""Measurement 6. The capillary-free zone beside the drawn arteries, by calibre, and beside veins.

Targets (plexuses_verified.md rows 30 to 32, 51): about 30 to 50 um each side in histology
(superficial bed only, "approximately"); 36 to 39 um each side by area on OCTA, 67 um from flow
edge to capillary centre on OCTA, 50 to 59 um from lumen to the nearest loop by AOSLO; no
dependence on calibre between 60 and 130 um of device calibre; "not as pronounced" beside
arterioles; beside veins none prominent in histology (43 um on OCTA by the same measure).
Capillaries of the intermediate and deep beds pass under arteries in all cases.

On the graph. The distance of a place from a drawn vessel is its distance to the centreline
less the radius there (negative under the lumen). Every place of the field and every piece of
capillary is given to the drawn vessel whose wall is nearest. For the vessels of one class the
profile is the length of superficial capillary (bed 1, lumen below 10 um, not drawn; a second
set of numbers adds the bed of the nerve fibre layer, bed 0, which a superficial slab also shows)
per area of tissue, in rings of 5 um of distance from the wall. Its plateau is the mean from 90 to
150 um. The width of the zone is the distance at which the profile first reaches half of the
plateau (and, as a second number, the area missing below the plateau out to 90 um, as a width).

Round 2: round 1's file (m6_free_zone.py) with its definitions unchanged; `measure` also returns
the raw rings (length of superficial capillary and area of tissue per ring of 5 um, per class of
drawn vessel), so that the profiles of several eyes can be added before a width is read
(`pooled`). A single 3 mm field holds too little length of wide artery for a profile of its own.
"""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy.spatial import cKDTree

import netlib as nl

CLASSES = [(0, 12), (12, 15), (15, 20), (20, 30), (30, 45), (45, 70), (70, 400)]
EDGES = np.arange(-10.0, 150.01, 5.0)
GRID = 0.004


def nearest_wall(points: np.ndarray, net: nl.Net, p: nl.Pieces, tree_piece: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For each point: distance to the nearest wall of a drawn vessel (mm), the kind of that
    vessel and its lumen (um)."""
    best = np.full(len(points), np.inf)
    kind = np.zeros(len(points), int)
    lumen = np.zeros(len(points))
    diam = net.diameter_um[p.seg]
    vessel_kind = net.kind[p.seg]
    for k in (1, 2):
        for lo, hi in CLASSES:
            pick = tree_piece & (vessel_kind == k) & (diam >= lo) & (diam < hi)
            if not pick.any():
                continue
            tree = cKDTree(np.column_stack([p.x[pick], p.y[pick]]))
            dist, idx = tree.query(points, k=min(4, int(pick.sum())), distance_upper_bound=0.5)
            if dist.ndim == 1:
                dist, idx = dist[:, None], idx[:, None]
            radius = np.where(np.isfinite(dist), net.radius[p.seg][pick][np.minimum(idx, pick.sum() - 1)], 0.0)
            wall = dist - radius
            j = np.argmin(wall, axis=1)
            w = wall[np.arange(len(points)), j]
            better = w < best
            best[better] = w[better]
            kind[better] = k
            lumen[better] = 2000 * radius[np.arange(len(points)), j][better]
    return best, kind, lumen


def measure(net: nl.Net, exclude: tuple[tuple[float, float], float] | None) -> dict:
    cx, cy = net.centre
    half = net.side / 2
    p = nl.pieces(net)
    tree_piece = net.tree[p.seg]
    gx, gy = np.meshgrid(np.arange(cx - half + GRID / 2, cx + half, GRID), np.arange(cy - half + GRID / 2, cy + half, GRID))
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    if exclude is not None:
        (ex, ey), er = exclude
        grid = grid[np.hypot(grid[:, 0] - ex, grid[:, 1] - ey) > er]
    g_wall, g_kind, g_lumen = nearest_wall(grid, net, p, tree_piece)
    in_field = (np.abs(p.x - cx) <= half) & (np.abs(p.y - cy) <= half)
    if exclude is not None:
        in_field &= np.hypot(p.x - ex, p.y - ey) > er
    cap = net.capillary[p.seg] & in_field
    beds = {
        "superficial": cap & (net.bed[p.seg] == 1),
        "superficial_and_nerve_fibre": cap & np.isin(net.bed[p.seg], (0, 1)),
        "intermediate": cap & (net.bed[p.seg] == 2),
        "deep": cap & (net.bed[p.seg] == 3),
    }
    out: dict = {"profiles": {}, "summary": {}}
    walls = {}
    for name, pick in beds.items():
        pts = np.column_stack([p.x[pick], p.y[pick]])
        walls[name] = (pick, *nearest_wall(pts, net, p, tree_piece))
    centres = (EDGES[:-1] + EDGES[1:]) / 2
    for k, kname in ((1, "arteries"), (2, "veins")):
        for lo, hi in CLASSES:
            cell = (g_kind == k) & (g_lumen >= lo) & (g_lumen < hi)
            area, _ = np.histogram(1000 * g_wall[cell], bins=EDGES)
            area = area * GRID * GRID
            if area[(centres > 90)].sum() < 0.02:
                continue
            key = f"{kname}_{lo}-{hi}um"
            row: dict = {"tissue_nearest_to_these_vessels_mm2": float(area.sum())}
            # length of these drawn vessels in the field
            vessel = tree_piece & in_field & (net.kind[p.seg] == k) & (net.diameter_um[p.seg] >= lo) & (net.diameter_um[p.seg] < hi)
            row["length_of_these_vessels_mm"] = float(p.len2[vessel].sum())
            for name, (pick, c_wall, c_kind, c_lumen) in walls.items():
                mine = (c_kind == k) & (c_lumen >= lo) & (c_lumen < hi)
                length, _ = np.histogram(1000 * c_wall[mine], bins=EDGES, weights=p.len2[pick][mine])
                with np.errstate(divide="ignore", invalid="ignore"):
                    density = np.where(area > 0.002, length / area, np.nan)
                plateau = float(np.nansum(length[centres > 90]) / area[centres > 90].sum())
                if name == "superficial":
                    row["raw_length_mm_per_ring"] = [float(v) for v in length]
                    row["raw_area_mm2_per_ring"] = [float(v) for v in area]
                    row["profile_mm_per_mm2 (rings of 5 um from -10 um)"] = [None if not np.isfinite(v) else round(float(v), 2) for v in density]
                    row["plateau_90_to_150um_mm_per_mm2"] = plateau
                    reach = np.flatnonzero((centres > 0) & (density >= 0.5 * plateau))
                    row["zone_width_um (profile first reaches half of the plateau)"] = float(centres[reach[0]] - 2.5) if len(reach) and plateau > 0 else None
                    inner = (centres > 0) & (centres < 90)
                    missing = np.nansum((plateau * area[inner] - length[inner]))
                    # the missing length as a width: missing / (plateau x length of vessel x 2 sides)
                    row["zone_width_um (missing length below the plateau out to 90 um, per side)"] = float(1000 * missing / max(plateau * 2 * row["length_of_these_vessels_mm"], 1e-12)) if row["length_of_these_vessels_mm"] > 0.3 and plateau > 0 else None
                    row["density_within_20um_of_the_wall_over_plateau"] = float(np.nansum(length[(centres > 0) & (centres < 20)]) / max(area[(centres > 0) & (centres < 20)].sum(), 1e-12) / plateau) if plateau > 0 else None
                    row["density_20_to_40um_over_plateau"] = float(np.nansum(length[(centres > 20) & (centres < 40)]) / max(area[(centres > 20) & (centres < 40)].sum(), 1e-12) / plateau) if plateau > 0 else None
                    row["density_under_the_lumen_over_plateau"] = float(np.nansum(length[centres < 0]) / max(area[centres < 0].sum(), 1e-12) / plateau) if plateau > 0 and area[centres < 0].sum() > 0.002 else None
                elif name == "superficial_and_nerve_fibre":
                    reach = np.flatnonzero((centres > 0) & (density >= 0.5 * plateau))
                    row["with_the_nerve_fibre_bed: plateau_mm_per_mm2"] = plateau
                    row["with_the_nerve_fibre_bed: zone_width_um (half of the plateau)"] = float(centres[reach[0]] - 2.5) if len(reach) and plateau > 0 else None
                    row["with_the_nerve_fibre_bed: density_within_20um_of_the_wall_over_plateau"] = float(np.nansum(length[(centres > 0) & (centres < 20)]) / max(area[(centres > 0) & (centres < 20)].sum(), 1e-12) / plateau) if plateau > 0 else None
                    row["nerve_fibre_bed_share_of_the_plateau"] = 1.0 - row["plateau_90_to_150um_mm_per_mm2"] / plateau if plateau > 0 else None
                else:
                    under = centres < 15
                    row[f"{name}_bed_under_and_within_15um_over_its_plateau"] = float(np.nansum(length[under]) / max(area[under].sum(), 1e-12) / plateau) if plateau > 0 else None
            out["profiles"][key] = row
    # nearest superficial capillary seen from the wall, sampled along the vessels every 20 um, each side
    pick_s = beds["superficial"]
    tree_s = cKDTree(np.column_stack([p.x[pick_s], p.y[pick_s]]))
    seg_tree = np.flatnonzero(net.tree)
    xa, ya, xb, yb = net.x[net.a[seg_tree]], net.y[net.a[seg_tree]], net.x[net.b[seg_tree]], net.y[net.b[seg_tree]]
    length = np.hypot(xb - xa, yb - ya)
    ok = length > 1e-6
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    tx, ty = (xb - xa) / np.maximum(length, 1e-12), (yb - ya) / np.maximum(length, 1e-12)
    inside = ok & (np.abs(mx - cx) <= half - 0.15) & (np.abs(my - cy) <= half - 0.15)
    if exclude is not None:
        inside &= np.hypot(mx - ex, my - ey) > er
    sx, sy = p.x[pick_s], p.y[pick_s]
    samples: dict[str, list[float]] = {}
    for i in np.flatnonzero(inside):
        s = seg_tree[i]
        near = tree_s.query_ball_point([mx[i], my[i]], 0.2)
        if not near:
            continue
        near = np.asarray(near)
        dx, dy = sx[near] - mx[i], sy[near] - my[i]
        along = dx * tx[i] + dy * ty[i]
        across = -dx * ty[i] + dy * tx[i]
        slab = np.abs(along) <= 0.010
        key = None
        d_um = net.diameter_um[s]
        for lo, hi in CLASSES:
            if lo <= d_um < hi:
                key = f"{'arteries' if net.kind[s] == 1 else 'veins'}_{lo}-{hi}um"
        for side in (1, -1):
            sel = slab & (side * across > 0)
            dist = float(np.min(np.abs(across[sel])) - net.radius[s]) if sel.any() else 0.2
            samples.setdefault(key, []).append(1000 * dist)
    for key, values in samples.items():
        v = np.asarray(values)
        if len(v) < 40:
            continue
        out["summary"][key] = {
            "samples": int(len(v)),
            "wall_to_nearest_superficial_capillary_um_median": float(np.median(v)),
            "mean": float(v.mean()),
            "sd": float(v.std()),
            "p25": float(np.quantile(v, 0.25)),
            "p75": float(np.quantile(v, 0.75)),
            "share_under_10um": float((v < 10).mean()),
            "share_under_the_lumen": float((v < 0).mean()),
        }
    return out


def summarise(length: np.ndarray, area: np.ndarray, vessel_length_mm: float) -> dict:
    """Widths of the zone from rings of length and area (one class of drawn vessel)."""
    centres = (EDGES[:-1] + EDGES[1:]) / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        density = np.where(area > 0.002, length / area, np.nan)
    far = centres > 90
    if area[far].sum() <= 0:
        return {}
    plateau = float(np.nansum(length[far]) / area[far].sum())
    row: dict = {"length_of_these_vessels_mm": float(vessel_length_mm), "plateau_90_to_150um_mm_per_mm2": plateau}
    if plateau <= 0:
        return row
    reach = np.flatnonzero((centres > 0) & (density >= 0.5 * plateau))
    row["zone_width_um (profile first reaches half of the plateau)"] = float(centres[reach[0]] - 2.5) if len(reach) else None
    inner = (centres > 0) & (centres < 90)
    missing = np.nansum(plateau * area[inner] - length[inner])
    row["zone_width_um (missing length below the plateau out to 90 um, per side)"] = float(1000 * missing / (plateau * 2 * vessel_length_mm)) if vessel_length_mm > 0.3 else None
    near = (centres > 0) & (centres < 20)
    row["density_within_20um_of_the_wall_over_plateau"] = float(np.nansum(length[near]) / max(area[near].sum(), 1e-12) / plateau)
    mid = (centres > 20) & (centres < 40)
    row["density_20_to_40um_over_plateau"] = float(np.nansum(length[mid]) / max(area[mid].sum(), 1e-12) / plateau)
    under = centres < 0
    row["density_under_the_lumen_over_plateau"] = float(np.nansum(length[under]) / max(area[under].sum(), 1e-12) / plateau) if area[under].sum() > 0.002 else None
    row["profile_mm_per_mm2 (rings of 5 um from -10 um)"] = [None if not np.isfinite(v) else round(float(v), 2) for v in density]
    return row


def pooled(results: list[dict]) -> dict:
    """Add the rings of several networks (each the output of `measure`) and read the widths."""
    keys = sorted({key for r in results for key in r["profiles"]})
    out = {}
    for key in keys:
        rows = [r["profiles"][key] for r in results if key in r["profiles"] and "raw_length_mm_per_ring" in r["profiles"][key]]
        if not rows:
            continue
        length = np.sum([row["raw_length_mm_per_ring"] for row in rows], axis=0)
        area = np.sum([row["raw_area_mm2_per_ring"] for row in rows], axis=0)
        out[key] = summarise(length, area, sum(row["length_of_these_vessels_mm"] for row in rows)) | {"networks": len(rows)}
    return out
