"""The prototype against the verified targets, each measured on the graph by the definition
of its source.

    python measure.py            (reads ../networks and ../work/pop, writes ../measured.json)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

import build
import interchange as ix
import layers as layer_model
import overlap
import trees as tree_model
from grow import grown
from vivarium_eye_vessels.retina import ARTERY, VEIN, plexus

HERE = Path(__file__).resolve().parent
NETWORKS = HERE.parent / "networks"
POPULATION = HERE.parent / "work" / "pop"
CAPILLARY_UM = 10.0  # a vessel thinner than this counts as a capillary where a source counted capillaries (Chan 2012: below 10 um)
BEDS = {"nfl": ix.NFL_BED, "svp": ix.SUPERFICIAL, "icp": ix.INTERMEDIATE, "dcp": ix.DEEP}


def stat(values, weights=None) -> dict:
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return {"n": 0}
    if weights is None:
        return {"mean": float(values.mean()), "sd": float(values.std()), "median": float(np.median(values)), "min": float(values.min()), "max": float(values.max()), "n": int(len(values))}
    mean = float(np.average(values, weights=weights))
    sd = float(np.sqrt(np.average((values - mean) ** 2, weights=weights)))
    return {"mean": mean, "sd": sd, "min": float(values.min()), "max": float(values.max()), "n": int(len(values)), "weighted_by": "length"}


class Graph:
    def __init__(self, nodes: pd.DataFrame, segs: pd.DataFrame, meta: dict) -> None:
        self.nodes, self.segs, self.meta = nodes, segs, meta
        self.xyz = nodes[["x", "y", "depth"]].to_numpy()
        self.a, self.b = segs["a"].to_numpy(), segs["b"].to_numpy()
        self.length = np.linalg.norm(self.xyz[self.a] - self.xyz[self.b], axis=1)
        self.mid = 0.5 * (self.xyz[self.a] + self.xyz[self.b])
        self.d_um = 2000.0 * segs["radius"].to_numpy()
        self.kind, self.bed, self.role = segs["kind"].to_numpy(), segs["bed"].to_numpy(), segs["role"].to_numpy()
        self.strand, self.path = segs["strand"].to_numpy(), segs["path"].to_numpy()
        self.speed = segs["speed"].to_numpy() if "speed" in segs else np.full(len(segs), np.nan)
        self.flow = segs["flow"].to_numpy() if "flow" in segs else np.full(len(segs), np.nan)
        self.centre = np.array(meta["field"]["centre"])
        self.side = meta["field"]["side"]

    @classmethod
    def load(cls, name: str) -> "Graph":
        return cls(*ix.load(NETWORKS / name))

    def inside(self, cx: float, cy: float, half: float) -> np.ndarray:
        return (np.abs(self.mid[:, 0] - cx) < half) & (np.abs(self.mid[:, 1] - cy) < half)

    def in_field(self) -> np.ndarray:
        return self.inside(self.centre[0], self.centre[1], self.side / 2)

    def capillary_like(self) -> np.ndarray:
        """Capillaries and the vessels of capillary size that hang on them (not the drawn trees)."""
        return (self.role != build.TREE) & (self.d_um < CAPILLARY_UM)


def union_fraction(g: Graph, pick: np.ndarray, cx: float, cy: float, half: float, width_um: float | None = None, pixel: float = 0.001) -> tuple[float, np.ndarray]:
    """Share of the window that the chosen vessels cover in projection (their lumen, or tubes
    of ``width_um``), and the raster."""
    size = int(round(2 * half / pixel))
    canvas = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(canvas)
    near = pick & g.inside(cx, cy, half + 0.03)
    for i in np.flatnonzero(near):
        u0, v0 = (g.xyz[g.a[i], 0] - cx + half) / pixel, (cy + half - g.xyz[g.a[i], 1]) / pixel
        u1, v1 = (g.xyz[g.b[i], 0] - cx + half) / pixel, (cy + half - g.xyz[g.b[i], 1]) / pixel
        width = (width_um if width_um is not None else g.d_um[i]) / 1000.0 / pixel
        draw.line([(u0, v0), (u1, v1)], fill=255, width=max(1, int(round(width))))
    mask = np.asarray(canvas) > 0
    return float(mask.mean()), mask


def loops(mask: np.ndarray, pixel: float = 0.001) -> np.ndarray:
    """Areas (um^2) of the regions of tissue that the drawn vessels enclose (Chan 2012:
    "enclosed loops on the projection"): regions that touch the edge of the window are left out."""
    labels, count = ndimage.label(~mask)
    if count == 0:
        return np.zeros(0)
    edge = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    areas = np.bincount(labels.ravel())[1:] * (1000.0 * pixel) ** 2
    keep = np.ones(count, bool)
    keep[edge[edge > 0] - 1] = False
    return areas[keep & (areas > 200.0)]  # slivers under 200 um^2 between touching lumens are not loops


def chan_window(seed: int, where: tuple[float, float], half: float = 0.32, eye=None) -> dict:
    """Length per area, area fraction and loop areas of each bed in one window (Chan 2012:
    one field of about 0.64 mm, 2 mm nasal of the fovea)."""
    eye = eye or grown(seed)
    nodes, segs, meta = build.make_network(seed, where, 2 * half + 0.1, eye=eye, with_flow=False)
    g = Graph(nodes, segs, meta)
    out = {"seed": seed}
    area = (2 * half) ** 2
    for name, code in BEDS.items():
        pick = (g.bed == code) & g.capillary_like()
        in_window = pick & g.inside(where[0], where[1], half)
        lumen, mask = union_fraction(g, pick, where[0], where[1], half)
        tube, _ = union_fraction(g, pick, where[0], where[1], half, width_um=8.3)
        loop = loops(mask)
        out[name] = {
            "length_mm_per_mm2": float(g.length[in_window].sum() / area),
            "lumen_area_percent": 100.0 * lumen,
            "area_percent_as_8p3um_tubes": 100.0 * tube,
            "mean_lumen_um": float(np.average(g.d_um[in_window], weights=g.length[in_window])) if in_window.any() else float("nan"),
            "loops": int(len(loop)),
            "loop_area_um2_mean": float(loop.mean()) if len(loop) else float("nan"),
            "loop_area_um2_median": float(np.median(loop)) if len(loop) else float("nan"),
            "loop_area_um2_sd": float(loop.std()) if len(loop) else float("nan"),
        }
    return out


def over_eyes(rows: list[dict], bed: str, key: str) -> dict:
    values = np.array([r[bed][key] for r in rows], dtype=float)
    values = values[np.isfinite(values)]
    return {"mean": float(values.mean()), "sd_between_eyes": float(values.std(ddof=1)) if len(values) > 1 else 0.0, "cv_between_eyes": float(values.std(ddof=1) / values.mean()) if len(values) > 1 and values.mean() > 0 else 0.0, "eyes": int(len(values))}


def lumens(g: Graph) -> dict:
    field = g.in_field()
    out = {}
    capillary = field & (g.kind == ix.CAPILLARY)
    out["capillaries_um"] = stat(g.d_um[capillary], g.length[capillary])
    for name, code in BEDS.items():
        pick = capillary & (g.bed == code)
        if pick.any():
            out[f"capillaries_{name}_um"] = stat(g.d_um[pick], g.length[pick])
    for role in (build.A1, build.V1, build.DIVE, build.ICP_VENULE, build.COLLECTING, build.FEEDER, build.SPOKE):
        pick = field & (g.role == role)
        if pick.any():
            out[f"{build.ROLE_NAMES[role]}_um"] = stat(g.d_um[pick], g.length[pick])
    tree = field & (g.role == build.TREE)
    out["drawn_arterioles_um"] = stat(g.d_um[tree & (g.kind == ARTERY)], g.length[tree & (g.kind == ARTERY)])
    out["drawn_venules_um"] = stat(g.d_um[tree & (g.kind == VEIN)], g.length[tree & (g.kind == VEIN)])
    return out


def pathways(g: Graph, seed: int) -> dict:
    """Feeding and draining pathways (An 2020; Cabral 2022): a pathway is a vessel thinner
    than 20 um that leaves an artery or vein of 20 um or more, with all that hangs on it.
    It is classed by the beds into which it sends blood directly (or from which it takes it)."""
    state, table = grown(seed)
    T = tree_model.read(state, table)
    half = g.side / 2
    area = g.side**2
    out = {}
    for vt, name in ((ARTERY, "feeding"), (VEIN, "draining")):
        roots = np.unique(T.pathway[vt][T.pathway[vt] >= 0])
        where = T.end_xy[vt][roots]
        inside = (np.abs(where[:, 0] - g.centre[0]) < half) & (np.abs(where[:, 1] - g.centre[1]) < half)
        roots = roots[inside]
        sites = np.bincount(T.pathway[vt][T.pathway[vt] >= 0], minlength=len(T.pts))[roots]
        ported = (g.path >= 0) & np.isin(g.role, [build.A1, build.V1, build.DIVE, build.ICP_VENULE, build.COLLECTING]) & (g.kind == vt)
        frame = pd.DataFrame({"path": g.path[ported], "role": g.role[ported], "bed": g.bed[ported]})
        frame = frame[frame["path"].isin(roots)]
        beds = {}
        for path, group in frame.groupby("path"):
            s = bool(((group["role"].isin([build.A1, build.V1])) & (group["bed"].isin([ix.SUPERFICIAL, ix.NFL_BED]))).any())
            i = bool(group["role"].isin([build.DIVE, build.ICP_VENULE]).any())
            d = bool((group["role"] == build.COLLECTING).any())
            beds[int(path)] = (s, i, d)
        out[name] = {
            "pathways_per_mm2": float(len(roots) / area),
            "pathways_with_a_port_per_mm2": float(len(beds) / area),
            "sites_per_pathway_median": float(np.median(sites)) if len(sites) else float("nan"),
        }
        classes = pd.Series(list(beds.values())).value_counts()
        total = max(len(beds), 1)
        label = lambda key: "+".join(n for n, on in zip(("superficial", "intermediate", "deep"), key) if on)
        out[name]["share_by_beds_percent"] = {label(key): round(100.0 * count / total, 1) for key, count in classes.items()}
    return out


def collecting_venules(g: Graph) -> dict:
    xy = np.array(g.meta["wiring"].get("collecting_xy", [])).reshape(-1, 2)
    spacing, count = float("nan"), 0
    if len(xy) > 3:
        inside = (np.abs(xy[:, 0] - g.centre[0]) < g.side / 2) & (np.abs(xy[:, 1] - g.centre[1]) < g.side / 2)
        count = int(inside.sum())
        dist, _ = cKDTree(xy).query(xy[inside], k=2)
        spacing = float(np.median(dist[:, 1]))
    spoke = g.in_field() & (g.role == build.SPOKE)
    return {"per_mm2": count / g.side**2, "count": count, "nearest_neighbour_mm_median": spacing, "widened_strands_that_converge_on_them_mm_per_mm2": float(g.length[spoke].sum() / g.side**2)}


def bed_depths(g: Graph, where: tuple[float, float], half: float = 0.15) -> dict:
    out = {}
    box = g.inside(where[0], where[1], half)
    for name, code in BEDS.items():
        pick = box & (g.bed == code) & (g.role != build.TREE)
        if pick.sum() > 20:
            out[name] = 1000.0 * float(np.average(g.mid[pick, 2], weights=g.length[pick]))
    if "svp" in out and "icp" in out:
        out["svp_to_icp"] = out["icp"] - out["svp"]
    if "icp" in out and "dcp" in out:
        out["icp_to_dcp"] = out["dcp"] - out["icp"]
    if "svp" in out and "dcp" in out:
        out["svp_to_dcp"] = out["dcp"] - out["svp"]
    return {k: round(v, 1) for k, v in out.items()}


def model_depths(L: layer_model.Layers, places_mm=(1, 2, 3, 4, 5, 6, 7, 8, 10)) -> dict:
    out = {}
    for e in places_mm:
        xy = np.array([[-float(e), 0.02]])
        d = {b: 1000.0 * float(L.bed_depth(b, xy)[0]) for b in ("svp", "icp", "dcp")}
        out[f"{e} mm temporal"] = {"svp": round(d["svp"], 1), "icp": round(d["icp"], 1), "dcp": round(d["dcp"], 1), "svp_to_icp": round(d["icp"] - d["svp"], 1), "icp_to_dcp": round(d["dcp"] - d["icp"], 1), "svp_to_dcp": round(d["dcp"] - d["svp"], 1)}
    return out


def icp_limits(L: layer_model.Layers, floor: float) -> dict:
    """Eccentricity (mm) on each meridian at which the intermediate bed has fallen to a share of its plateau."""
    out = {}
    e = np.linspace(1.5, 14.0, 2501)
    for name, angle in (("temporal", np.pi), ("nasal", 0.0), ("superior", np.pi / 2), ("inferior", -np.pi / 2)):
        xy = np.column_stack([e * np.cos(angle), e * np.sin(angle)])
        share = L.icp_extent(xy)
        density = L.bed_density("icp", xy)
        first = lambda cond: float(e[np.argmax(cond)]) if cond.any() else float("nan")
        out[name] = {"share_0p26_mm": first(share < 0.26), "share_0p105_mm": first(share < 0.105), "prototype_cut_mm": first((density < floor) & (e > 2.0) & ~L.on_disc(xy, 1.6))}
    return out


def icp_on_graph(g: Graph, L: layer_model.Layers) -> list[dict]:
    """Length per area of the intermediate bed against the share that the model gives it, on the graph."""
    field = g.in_field() & (g.bed == ix.INTERMEDIATE) & (g.role != build.TREE)
    cells = []
    step = 0.5
    for cx in np.arange(g.centre[0] - g.side / 2 + step / 2, g.centre[0] + g.side / 2, step):
        for cy in np.arange(g.centre[1] - g.side / 2 + step / 2, g.centre[1] + g.side / 2, step):
            pick = field & g.inside(cx, cy, step / 2)
            cells.append((float(L.icp_extent(np.array([[cx, cy]]))[0]), float(np.hypot(cx, cy)), float(g.length[pick].sum() / step**2)))
    cells = np.array(cells)
    out = []
    for lo, hi in ((0.0, 0.1), (0.1, 0.2), (0.2, 0.35), (0.35, 0.5), (0.5, 0.7), (0.7, 1.01)):
        pick = (cells[:, 0] >= lo) & (cells[:, 0] < hi)
        if pick.any():
            out.append({"model_share_of_plateau": f"{lo:g} to {hi:g}", "cells": int(pick.sum()), "eccentricity_mm_mean": round(float(cells[pick, 1].mean()), 2), "length_mm_per_mm2": round(float(cells[pick, 2].mean()), 1)})
    return out


def rpc_against_nfl(g: Graph, L: layer_model.Layers) -> dict:
    """The radial peripapillary bed against the thickness of the nerve fibre layer.

    Spacing is measured as Yu 2015 measured it: on the projection of all capillaries of the
    nerve fibre layer, the length of a line across their direction over the number of
    capillaries it crosses. A line across the fibres crosses, per mm, the sum over segments
    of their extent along the fibre direction, over the area."""
    field = g.in_field() & (g.bed == ix.NFL_BED) & g.capillary_like()
    along = np.abs(((g.xyz[g.b, :2] - g.xyz[g.a, :2]) * L.fibre_direction(g.mid[:, :2])).sum(axis=1))
    step = 0.25
    rows = []
    for cx in np.arange(g.centre[0] - g.side / 2 + step / 2, g.centre[0] + g.side / 2, step):
        for cy in np.arange(g.centre[1] - g.side / 2 + step / 2, g.centre[1] + g.side / 2, step):
            centre = np.array([[cx, cy]])
            if L.on_disc(centre, 1.25)[0]:
                continue
            pick = field & g.inside(cx, cy, step / 2)
            depth = 1000.0 * float(np.average(g.mid[pick, 2], weights=g.length[pick])) if pick.any() else float("nan")
            rows.append((float(L.nfl(centre)[0]), float(g.length[pick].sum() / step**2), float(L.bed_density("rpc", centre)[0]), depth, float(np.hypot(cx - L.disc[0], cy - L.disc[1])), float(along[pick].sum() / step**2), float(np.arctan2(cy - L.disc[1], cx - L.disc[0]))))
    rows = np.array(rows)
    table = []
    for lo, hi in ((0, 17.9), (17.9, 27), (27, 40), (40, 60), (60, 80), (80, 110), (110, 400)):
        pick = (rows[:, 0] >= lo) & (rows[:, 0] < hi)
        if pick.any():
            crossed = float(rows[pick, 5].mean())
            table.append({"nfl_um": f"{lo:g} to {hi:g}", "cells": int(pick.sum()), "rpc_mm_per_mm2": round(float(rows[pick, 1].mean()), 1), "rule_mm_per_mm2": round(float(rows[pick, 2].mean()), 1), "share_of_cells_with_rpc": round(float((rows[pick, 1] > 1.0).mean()), 2), "spacing_across_the_fibres_um": round(1000.0 / crossed, 0) if crossed > 1 else None, "mean_depth_um": round(float(np.nanmean(rows[pick, 3])), 0) if np.isfinite(rows[pick, 3]).any() else None})
    near = (rows[:, 4] > L.disc_radius) & (rows[:, 4] < L.disc_radius + 1.0)
    out = {"by_nfl_thickness": table, "correlation_density_with_nfl": round(float(np.corrcoef(rows[:, 0], rows[:, 1])[0, 1]), 2)}
    if near.sum() > 12:
        # six sectors about the disc, as in Yu 2015
        sector = np.floor((rows[near, 6] + np.pi) / (np.pi / 3)).astype(int) % 6
        spacing = np.array([1000.0 / max(rows[near, 5][sector == k].mean(), 1e-9) for k in range(6)])
        thick = np.array([rows[near, 0][sector == k].mean() for k in range(6)])
        out["within_1mm_of_disc_edge"] = {
            "rpc_mm_per_mm2": round(float(rows[near, 1].mean()), 1),
            "spacing_across_the_fibres_um": round(1000.0 / float(rows[near, 5].mean()), 1),
            "spacing_by_sector_um": [round(float(v), 1) for v in spacing],
            "nfl_by_sector_um": [round(float(v), 0) for v in thick],
            "slope_spacing_per_um_nfl_over_sectors": round(float(np.polyfit(thick, spacing, 1)[0]), 3),
            "share_of_length_along_the_fibres": round(float(rows[near, 5].sum() / rows[near, 1].sum()), 2),
        }
    return out


def free_zone(g: Graph, L: layer_model.Layers) -> dict:
    """Distance from the wall of an artery (a vein) to the nearest centreline of a capillary
    of the superficial mesh, at points every 15 um along the vessel (Arthur 2019; Balaratnasingam 2018)."""
    field = g.in_field()
    mesh = (g.bed == ix.SUPERFICIAL) & (g.strand >= 0)
    capillary_nodes = np.unique(np.concatenate([g.a[mesh], g.b[mesh]]))
    kd = cKDTree(g.xyz[capillary_nodes, :2])
    out = {}
    for vt, name in ((ARTERY, "arteries"), (VEIN, "veins")):
        tree = field & (g.role == build.TREE) & (g.kind == vt)
        pts, which = build.sample_lines(g.xyz[g.a[tree], :2], g.xyz[g.b[tree], :2], 0.015)
        diameter = g.d_um[tree][which]
        keep = (L.beyond_faz(pts) > 0.2) & ~L.on_disc(pts, 1.1)
        dist, _ = kd.query(pts)
        wall = 1000.0 * dist - diameter / 2
        out[name] = {}
        for lo, hi in ((0, 14), (14, 20), (20, 30), (30, 45), (45, 70), (70, 400)):
            pick = keep & (diameter >= lo) & (diameter < hi)
            if pick.sum() > 30:
                out[name][f"{lo} to {hi} um"] = {"mean_um": round(float(wall[pick].mean()), 1), "sd_over_points_um": round(float(wall[pick].std()), 1), "points": int(pick.sum()), "mean_diameter_um": round(float(diameter[pick].mean()), 1)}
    return out


def flows(g: Graph) -> dict:
    field = g.in_field()
    out = {}
    capillary = field & (g.kind == ix.CAPILLARY)
    solved = np.isfinite(g.speed)
    for name, pick in (("all_beds", capillary), ("svp", capillary & (g.bed == ix.SUPERFICIAL)), ("icp", capillary & (g.bed == ix.INTERMEDIATE)), ("dcp", capillary & (g.bed == ix.DEEP)), ("nfl", capillary & (g.bed == ix.NFL_BED))):
        ok = pick & solved
        if not ok.any():
            continue
        w, v = g.length[ok], g.speed[ok]
        mean = float(np.average(v, weights=w))
        sd = float(np.sqrt(np.average((v - mean) ** 2, weights=w)))
        order = np.argsort(v)
        median = float(v[order][np.searchsorted(np.cumsum(w[order]), 0.5 * w.sum())])
        out[name] = {
            "bulk_speed_mm_s_mean": round(mean, 3), "bulk_speed_mm_s_median": round(median, 3), "sd_over_mean": round(sd / mean, 2),
            "red_cell_speed_mm_s_mean_if_bulk_is_0p75_of_it": round(mean / 0.75, 3),
            "share_of_length_slower_than_0p1_mm_s": round(float(np.average(v < 0.1, weights=w)), 3),
            "share_of_length_slower_than_0p02_mm_s": round(float(np.average(v < 0.02, weights=w)), 3),
            "share_of_length_not_solved": round(float(g.length[pick & ~solved].sum() / g.length[pick].sum()), 4),
            "flow_pl_s_median": round(float(np.median(np.abs(g.flow[ok]))) * 1e6, 1),
            "flow_pl_s_mean": round(float(np.average(np.abs(g.flow[ok]), weights=w)) * 1e6, 1),
        }
    if "dcp" in out and "svp" in out and "icp" in out:
        both = capillary & solved & np.isin(g.bed, [ix.SUPERFICIAL, ix.INTERMEDIATE])
        out["speed_dcp_over_svp_and_icp"] = round(out["dcp"]["bulk_speed_mm_s_mean"] / float(np.average(g.speed[both], weights=g.length[both])), 2)
    # blood that enters per area of the field, and the length of capillary a parcel passes
    stats = g.meta["flow"]
    half = g.side / 2 + g.meta["field"]["margin"]
    out["inflow_ul_per_min_per_mm2_of_field"] = round(stats["arterial_inflow_mm3_per_s"] * 60.0 / (2 * half) ** 2, 4)
    out["demand_mm2_per_mm2_of_field"] = round(stats["demand_mm2"] / (2 * half) ** 2, 2)
    small = (g.role != build.TREE) & solved
    whole = (np.abs(g.mid[:, 0] - g.centre[0]) < half) & (np.abs(g.mid[:, 1] - g.centre[1]) < half)
    out["capillary_path_mm_per_parcel"] = round(float((np.abs(g.flow[small & whole]) * g.length[small & whole]).sum() / stats["arterial_inflow_mm3_per_s"]), 3)
    pressure = g.nodes["pressure"].to_numpy()
    arterial_port = field & np.isin(g.role, [build.A1, build.DIVE]) & (g.path >= 0)
    venous_port = field & np.isin(g.role, [build.V1, build.ICP_VENULE, build.COLLECTING]) & (g.path >= 0)
    if arterial_port.any() and venous_port.any():
        out["pressure_mmhg_at_arteriolar_ports_mean"] = round(float(np.nanmean(pressure[g.a[arterial_port]])), 1)
        out["pressure_mmhg_at_venular_ports_mean"] = round(float(np.nanmean(pressure[g.b[venous_port]])), 1)
        out["pressure_drop_over_the_beds_mmhg"] = round(out["pressure_mmhg_at_arteriolar_ports_mean"] - out["pressure_mmhg_at_venular_ports_mean"], 1)
    # transit of one strand
    ok = capillary & solved & (g.strand >= 0) & (g.speed > 1e-4)
    frame = pd.DataFrame({"strand": g.strand[ok], "time": g.length[ok] / g.speed[ok], "length": g.length[ok]}).groupby("strand").sum()
    out["strand_transit_ms_median"] = round(float(1000.0 * frame["time"].median()), 0)
    # which side: capillaries above the mean of the two port pressures are on the arterial side
    if "pressure_drop_over_the_beds_mmhg" in out:
        middle = 0.5 * (out["pressure_mmhg_at_arteriolar_ports_mean"] + out["pressure_mmhg_at_venular_ports_mean"])
        ok = capillary & solved
        out["share_of_capillary_length_on_the_arterial_side"] = round(float(np.average(0.5 * (pressure[g.a[ok]] + pressure[g.b[ok]]) > middle, weights=g.length[ok])), 2)
    tree = field & (g.role == build.TREE)
    out["drawn_vessel_speed_mm_s_median_by_lumen"] = {}
    for lo, hi in ((0, 12), (12, 20), (20, 40), (40, 80), (80, 400)):
        for vt, name in ((ARTERY, "arteries"), (VEIN, "veins")):
            pick = tree & (g.kind == vt) & (g.d_um >= lo) & (g.d_um < hi) & solved
            if pick.sum() > 10:
                out["drawn_vessel_speed_mm_s_median_by_lumen"][f"{name} {lo} to {hi} um"] = round(float(np.median(g.speed[pick])), 2)
    return out


def feeder_distance(g: Graph, within: float = 0.6) -> dict:
    """Length of the way along the graph from capillaries near the fovea to the nearest vessel
    of the arterial side that is wider than 8 um (Neriyanuri 2023: 447 um, 178 to 817, for
    capillaries next to the avascular zone; there the way was followed upstream, here it is
    the shortest way, so this is a lower bound)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra

    n = len(g.nodes)
    graph = coo_matrix((np.r_[g.length, g.length], (np.r_[g.a, g.b], np.r_[g.b, g.a])), shape=(n, n)).tocsr()
    wide = (g.kind == ARTERY) & (g.d_um > 8.0)
    sources = np.unique(np.concatenate([g.a[wide], g.b[wide]]))
    dist = dijkstra(graph, directed=False, indices=sources, min_only=True)
    r = np.hypot(g.mid[:, 0], g.mid[:, 1])
    pick = (g.kind == ix.CAPILLARY) & (r < within) & np.isfinite(dist[g.a]) & np.isfinite(dist[g.b])
    way = 1000.0 * 0.5 * (dist[g.a[pick]] + dist[g.b[pick]])
    order = np.argsort(way)
    cum = np.cumsum(g.length[pick][order])
    at = lambda q: float(way[order][np.searchsorted(cum, q * cum[-1])])
    return {"um_median": round(at(0.5), 0), "um_5th": round(at(0.05), 0), "um_95th": round(at(0.95), 0), "um_mean": round(float(np.average(way, weights=g.length[pick])), 0), "within_mm_of_the_foveal_centre": within}


def clean(value):
    """NaN and infinity become null, so that the file is valid JSON."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, (np.floating, float)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return clean(value.tolist())
    return value


def strands(g: Graph) -> dict:
    """Length between junctions and length over chord of the capillary strands (Neriyanuri 2023)."""
    field = g.in_field() & (g.strand >= 0)
    frame = pd.DataFrame({"strand": g.strand[field], "length": g.length[field], "a": g.a[field], "b": g.b[field], "bed": g.bed[field]})
    out = {}
    for name, code in BEDS.items():
        part = frame[frame["bed"] == code]
        if len(part) < 50:
            continue
        length = part.groupby("strand")["length"].sum()
        degree = pd.concat([part[["strand", "a"]].rename(columns={"a": "n"}), part[["strand", "b"]].rename(columns={"b": "n"})])
        counts = degree.groupby(["strand", "n"]).size()
        ends = counts[counts == 1].reset_index()
        firsts = ends.groupby("strand")["n"].agg(["first", "last", "size"])
        firsts = firsts[firsts["size"] == 2]
        chord = np.linalg.norm(g.xyz[firsts["first"].to_numpy(), :2] - g.xyz[firsts["last"].to_numpy(), :2], axis=1)
        own = length.reindex(firsts.index).to_numpy()
        ok = chord > 0.01
        out[name] = {"strand_length_um": {"mean": round(1000.0 * float(own.mean()), 0), "sd": round(1000.0 * float(own.std()), 0), "n": int(len(own))}, "length_over_chord": {"mean": round(float((own[ok] / chord[ok]).mean()), 2), "sd": round(float((own[ok] / chord[ok]).std()), 2)}}
    return out


def population() -> dict:
    rows = []
    for path in sorted(POPULATION.glob("*.jsonl")):
        rows += [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if not rows:
        return {"eyes": 0}
    frame = pd.DataFrame([{k: v for k, v in r.items() if k not in ("traits", "centroid")} for r in rows])
    summary = lambda column: {"mean": round(float(frame[column].mean()), 4), "sd": round(float(frame[column].std(ddof=1)), 4), "median": round(float(frame[column].median()), 4), "min": round(float(frame[column].min()), 4), "max": round(float(frame[column].max()), 4)}
    relation = lambda x, y: {"r": round(float(np.corrcoef(frame[x], frame[y])[0, 1]), 3), "slope": float(np.polyfit(frame[x], frame[y], 1)[0])}
    angle = frame["axis_deg"].to_numpy()
    out = {
        "eyes": int(len(frame)),
        "seeds": f"{int(frame['seed'].min())} to {int(frame['seed'].max())}",
        "all_closed": bool(frame["closed"].all()),
        "area_mm2": summary("area"),
        "area_mm2_of_the_designed_outline": summary("design_area"),
        "area_mm2_of_the_engine_zone": summary("engine_zone_area"),
        "area_skewness": round(float(((frame["area"] - frame["area"].mean()) ** 3).mean() / frame["area"].std() ** 3), 2),
        "effective_diameter_um": summary("effective_diameter_um"),
        "horizontal_um": summary("horizontal_um"),
        "vertical_um": summary("vertical_um"),
        "acircularity_fine_outline": summary("acircularity"),
        "acircularity_polygon_72_directions": summary("polygon72_acircularity"),
        "acircularity_outline_at_15_um": summary("coarse_acircularity"),
        "axis_ratio": summary("axis_ratio"),
        "axis_direction_deg": {"mean": round(float(angle.mean()), 1), "median": round(float(np.median(angle)), 1), "sd": round(float(angle.std(ddof=1)), 1), "iqr": round(float(np.percentile(angle, 75) - np.percentile(angle, 25)), 1), "share_more_than_15_deg_from_both_axes": round(float(((np.abs(angle) > 15) & (np.abs(angle) < 75)).mean()), 3)},
        "inner_retina_um_at_the_edge_horizontal": summary("inner_retina_horizontal_um"),
        "inner_retina_um_at_the_edge_vertical": summary("inner_retina_vertical_um"),
        "inner_retina_against_area_r": relation("area", "inner_retina_horizontal_um")["r"],
        "area_against_central_subfield_thickness": {**relation("central_subfield_um", "area"), "unit": "mm2 per um"},
        "effective_diameter_against_central_point_thickness_r": relation("central_point_um", "effective_diameter_um")["r"],
        "central_subfield_um": summary("central_subfield_um"),
        "central_point_um": summary("central_point_um"),
        "area_against_engine_zone_area_r": relation("engine_zone_area", "area")["r"],
        "measured_over_designed_area": summary_ratio(frame["area"], frame["design_area"]),
        "largest_circle_um": {bed: summary(f"largest_circle_{bed}_um") for bed in ("svp", "icp", "dcp")},
        "length_per_area_mm_per_mm2": {k: summary(k) for k in ("edge_band_45um", "edge_band_45um_centred", "ring_300_400um", "ring_400_800um", "ring_300_800um", "edge_to_500um", "edge_to_750um", "from_edge_0_200um", "from_edge_200_400um") if k in frame},
        "cv_between_eyes_ring_300_800um": round(float(frame["ring_300_800um"].std(ddof=1) / frame["ring_300_800um"].mean()), 3),
        "nearest_arteriole_or_venule_mm": summary("nearest_arteriole_or_venule_mm"),
        "seconds_per_eye": {"grow": round(float(frame["seconds_grow"].mean()), 1), "network_1p7mm": round(float(frame["seconds_network"].mean()), 1)},
    }
    if "from_edge_0_200um" in frame and "from_edge_200_400um" in frame:
        out["first_200um_ring_over_second"] = round(float((frame["from_edge_0_200um"] / frame["from_edge_200_400um"]).mean()), 2)
    return out


def summary_ratio(top: pd.Series, bottom: pd.Series) -> dict:
    ratio = top / bottom
    return {"mean": round(float(ratio.mean()), 3), "sd": round(float(ratio.std(ddof=1)), 3)}


def trait_population(count: int = 4000) -> dict:
    """The designed outline and the pit over many seeds, without growing an eye."""
    p = plexus.parameters(None)
    theta = np.linspace(0, 2 * np.pi, 361)[:-1]
    rows = []
    for seed in range(1, count + 1):
        L = layer_model.Layers(seed, plexus.anatomy(np.random.default_rng(seed), p))
        r = L.faz_radius(theta)
        area = 0.5 * float(np.mean(r**2)) * 2 * np.pi
        x, y = r * np.cos(theta), r * np.sin(theta)
        perimeter = float(np.hypot(x - np.roll(x, -1), y - np.roll(y, -1)).sum())
        rows.append((area, perimeter / (2 * np.sqrt(np.pi * area)), L.pit, L.eye["t_crit"], L.eye["density"], L.eye["lumen"], L.eye["cfz"]))
    rows = np.array(rows)
    return {
        "seeds": f"1 to {count}",
        "designed_area_mm2": {"mean": round(float(rows[:, 0].mean()), 3), "sd": round(float(rows[:, 0].std()), 3), "min": round(float(rows[:, 0].min()), 3), "max": round(float(rows[:, 0].max()), 3), "median": round(float(np.median(rows[:, 0])), 3)},
        "designed_outline_acircularity_mean": round(float(rows[:, 1].mean()), 3),
        "pit_width_factor": {"mean": round(float(rows[:, 2].mean()), 3), "sd": round(float(rows[:, 2].std()), 3)},
        "trait_sd": {"density": round(float(rows[:, 4].std()), 3), "lumen": round(float(rows[:, 5].std()), 3), "free_zone": round(float(rows[:, 6].std()), 3)},
    }


def main() -> None:
    started = time.time()
    target = HERE.parent / "measured.json"
    if len(sys.argv) > 1 and sys.argv[1] == "--population":
        # only the part that needs the eyes of the population run is made again
        out = json.loads(target.read_text())
        out["avascular_zone_and_fovea_over_eyes"] = population()
        target.write_text(json.dumps(clean(out), indent=1, allow_nan=False) + "\n")
        print("population part written", out["avascular_zone_and_fovea_over_eyes"].get("eyes"))
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--rpc":
        out = json.loads(target.read_text())
        g57, g2001 = Graph.load("57_disc4p5"), Graph.load("2001_fovea6")
        out["radial_peripapillary_bed"] = rpc_against_nfl(g57, layer_model.Layers(57, grown(57)[0]["anat"]))
        out["radial_peripapillary_bed"]["macula_6mm_field_seed_2001"] = rpc_against_nfl(g2001, layer_model.Layers(2001, grown(2001)[0]["anat"]))["by_nfl_thickness"]
        target.write_text(json.dumps(clean(out), indent=1, allow_nan=False) + "\n")
        print(json.dumps(clean(out["radial_peripapillary_bed"]), indent=0)[:6000])
        return
    out: dict = {"what": "design 'mesh': the prototype measured on its graphs", "definitions": {"capillary": f"a vessel that is not part of the node table and has a lumen below {CAPILLARY_UM:g} um", "bulk_speed": "flow over lumen area"}}
    graphs = {name: Graph.load(name) for name in ("2001_fovea3", "57_fovea3", "2001_fovea6", "57_disc4p5", "2001_temporal_superior3")}
    layers = {seed: layer_model.Layers(seed, grown(seed)[0]["anat"]) for seed in (2001, 57)}

    out["networks"] = {
        name: {"nodes": g.meta["counts"]["nodes"], "segments": g.meta["counts"]["segments"], "seconds_from_a_grown_eye": g.meta["seconds"]["network"], "seconds_by_stage": g.meta["seconds"], "peak_memory_mb": g.meta["peak_memory_mb"],
               "length_mm_per_mm2_by_bed_and_kind": ix.length_per_area(g.nodes, g.segs, tuple(g.centre), g.side).round(2).to_dict("records")}
        for name, g in graphs.items()
    }
    out["same_vessels_where_fields_overlap"] = {
        "3_mm_against_6_mm_field_of_seed_2001": {"whole_overlap_with_margin": overlap.compare(str(NETWORKS / "2001_fovea3"), str(NETWORKS / "2001_fovea6"), 0.02), "inside_the_3_mm_field": overlap.compare(str(NETWORKS / "2001_fovea3"), str(NETWORKS / "2001_fovea6"), 0.4)},
    }

    eyes = [int(s) for s in (sys.argv[1].split(",") if len(sys.argv) > 1 else "2001,57,2003,11,12,13,14,15".split(","))]
    windows = [chan_window(seed, (2.0, 0.0)) for seed in eyes]
    out["two_mm_nasal_of_the_fovea"] = {
        "source": "Chan 2012: one field 2 mm nasal of the fovea in each of 11 specimens; window here 0.64 x 0.64 mm",
        "eyes": eyes,
        **{bed: {key: over_eyes(windows, bed, key) for key in ("length_mm_per_mm2", "lumen_area_percent", "area_percent_as_8p3um_tubes", "mean_lumen_um", "loop_area_um2_mean", "loop_area_um2_median", "loops")} for bed in BEDS},
        "sum_of_four_beds_length": {"mean": float(np.mean([sum(w[b]["length_mm_per_mm2"] for b in BEDS) for w in windows])), "cv_between_eyes": float(np.std([sum(w[b]["length_mm_per_mm2"] for b in BEDS) for w in windows], ddof=1) / np.mean([sum(w[b]["length_mm_per_mm2"] for b in BEDS) for w in windows]))},
        "per_eye": windows,
    }
    out["lumen_diameters"] = {name: lumens(graphs[name]) for name in ("2001_fovea3", "57_fovea3")}
    out["pathways"] = {name: pathways(graphs[name], int(name.split("_")[0])) for name in ("2001_fovea3", "57_fovea3", "2001_fovea6", "2001_temporal_superior3")}
    out["collecting_venules_of_the_deep_bed"] = {name: collecting_venules(g) for name, g in graphs.items()}
    out["deep_bed_feeders"] = {name: {"from_intermediate_bed": g.meta["wiring"].get("dcp_feeders_from_icp", 0), "from_superficial_bed": g.meta["wiring"].get("dcp_feeders_from_svp", 0)} for name, g in graphs.items()}
    out["depth_of_beds_um"] = {
        "on_the_graph": {
            "2001: 1 mm temporal": bed_depths(graphs["2001_fovea3"], (-1.0, 0.0)), "57: 1 mm temporal": bed_depths(graphs["57_fovea3"], (-1.0, 0.0)),
            "2001: 2 mm temporal": bed_depths(graphs["2001_fovea6"], (-2.0, 0.0)), "2001: 2.8 mm temporal": bed_depths(graphs["2001_fovea6"], (-2.8, 0.0)),
            "2001: 0.4 mm temporal": bed_depths(graphs["2001_fovea3"], (-0.4, 0.0), 0.06), "2001: 6 mm temporal-superior": bed_depths(graphs["2001_temporal_superior3"], (-4.24, 4.24), 0.4),
        },
        "layer_model_seed_2001": model_depths(layers[2001]),
        "layer_model_seed_57": model_depths(layers[57]),
    }
    out["where_the_intermediate_bed_ends"] = {
        "model_seed_2001": icp_limits(layers[2001], build.PARAMS["min_density"]),
        "graph_temporal_superior_field": icp_on_graph(graphs["2001_temporal_superior3"], layers[2001]),
        "graph_disc_field": icp_on_graph(graphs["57_disc4p5"], layers[57]),
    }
    out["radial_peripapillary_bed"] = rpc_against_nfl(graphs["57_disc4p5"], layers[57])
    out["radial_peripapillary_bed"]["macula_6mm_field_seed_2001"] = rpc_against_nfl(graphs["2001_fovea6"], layers[2001])["by_nfl_thickness"]
    out["capillary_free_zone"] = {"2001_fovea6": free_zone(graphs["2001_fovea6"], layers[2001]), "2001_temporal_superior3": free_zone(graphs["2001_temporal_superior3"], layers[2001]), "57_disc4p5": free_zone(graphs["57_disc4p5"], layers[57])}
    out["flow"] = {name: flows(g) for name, g in graphs.items()}
    out["strands"] = {name: strands(graphs[name]) for name in ("2001_fovea3", "57_fovea3")}
    out["way_from_the_nearest_arteriole_over_8um"] = {name: feeder_distance(graphs[name]) for name in ("2001_fovea3", "57_fovea3")}
    out["crossings_of_artery_and_vein"] = {name: {**g.meta["crossings"], "artery_on_top_share": round(g.meta["crossings"]["artery_on_top"] / max(g.meta["crossings"]["places"], 1), 2)} for name, g in graphs.items()}
    out["avascular_zone_and_fovea_over_eyes"] = population()
    out["designed_outline_over_seeds_without_growth"] = trait_population()
    out["seconds_to_measure"] = round(time.time() - started, 1)
    (HERE.parent / "measured.json").write_text(json.dumps(clean(out), indent=1, allow_nan=False) + "\n")
    print("written", HERE.parent / "measured.json")


if __name__ == "__main__":
    main()
