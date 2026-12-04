"""The prototype against the verified targets, each measured on the graph by the definition of
its source. Writes measured.json and prints the table.

    python measure.py DESIGN_DIR

Needs the five networks of the brief under DESIGN_DIR/networks, the fields of the further
grown eyes under DESIGN_DIR/networks/more (make_more.sh) and DESIGN_DIR/work/population.json
(population.py).
"""

from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import interchange as ix
import population
import same_tissue
from beds import A1, COLLECTING, DIVE, FEEDER, ICP_VENULE, LINK, MESH, RING, RPC, SPOKE, TREE, VEN_STUB, Field
from layers import UM, Layers

BEDS = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep"}
OWN = (RPC, MESH, RING, VEN_STUB, LINK, SPOKE)  # vessels of the beds that the model makes
ANNULUS = (0.5, 1.4)  # mm from the foveal centre: the parafovea of An 2020


class Net:
    def __init__(self, prefix: str | Path):
        self.prefix = str(prefix)
        self.nodes, self.seg, self.meta = ix.load(prefix)
        n, s = self.nodes, self.seg
        self.x, self.y, self.depth, self.pressure = (n[k].to_numpy() for k in ("x", "y", "depth", "pressure"))
        self.tree_node = n["tree_node"].to_numpy()
        self.lowered = n["lowered"].to_numpy()
        self.a, self.b = s["a"].to_numpy(), s["b"].to_numpy()
        dx, dy, dd = self.x[self.a] - self.x[self.b], self.y[self.a] - self.y[self.b], self.depth[self.a] - self.depth[self.b]
        self.len2, self.len3 = np.hypot(dx, dy), np.sqrt(dx**2 + dy**2 + dd**2)
        self.mx, self.my = 0.5 * (self.x[self.a] + self.x[self.b]), 0.5 * (self.y[self.a] + self.y[self.b])
        self.r = np.hypot(self.mx, self.my)
        self.D = 2000.0 * s["radius"].to_numpy()
        self.q = np.abs(s["flow"].to_numpy()) * 1e6  # pL per second
        self.speed = s["speed"].to_numpy()
        self.role, self.bed, self.kind = s["role"].to_numpy(), s["bed"].to_numpy(), s["kind"].to_numpy()
        self.seed = self.meta["seed"]
        (self.cx, self.cy), self.side = self.meta["field"]["centre"], self.meta["field"]["side"]
        self.own = np.isin(self.role, OWN)

    def in_field(self) -> np.ndarray:
        return (np.abs(self.mx - self.cx) < self.side / 2) & (np.abs(self.my - self.cy) < self.side / 2)

    def in_window(self, centre: tuple[float, float], side: float) -> np.ndarray:
        return (np.abs(self.mx - centre[0]) < side / 2) & (np.abs(self.my - centre[1]) < side / 2)

    def in_annulus(self) -> np.ndarray:
        return (self.r > ANNULUS[0]) & (self.r < ANNULUS[1])

    def lines(self, mask: np.ndarray) -> np.ndarray:
        return np.column_stack([self.x[self.a[mask]], self.y[self.a[mask]], self.x[self.b[mask]], self.y[self.b[mask]]])


def weighted(values: np.ndarray, weights: np.ndarray) -> dict[str, float]:
    if len(values) == 0 or weights.sum() <= 0:
        return dict(mean=float("nan"), sd=float("nan"), median=float("nan"), p5=float("nan"), p95=float("nan"))
    mean = float(np.average(values, weights=weights))
    sd = float(np.sqrt(np.average((values - mean) ** 2, weights=weights)))
    order = np.argsort(values)
    cum = np.cumsum(weights[order]) / weights.sum()
    pick = lambda q: float(values[order][min(np.searchsorted(cum, q), len(values) - 1)])
    return dict(mean=mean, sd=sd, median=pick(0.5), p5=pick(0.05), p95=pick(0.95))


def raster(lines: np.ndarray, width_um: np.ndarray, box: tuple[float, float, float, float], pixel_um: float) -> np.ndarray:
    x0, x1, y0, y1 = box
    scale = 1000.0 / pixel_um
    canvas = Image.new("L", (int(round((x1 - x0) * scale)), int(round((y1 - y0) * scale))), 0)
    draw = ImageDraw.Draw(canvas)
    for (xa, ya, xb, yb), w in zip(lines, width_um):
        draw.line([((xa - x0) * scale, (y1 - ya) * scale), ((xb - x0) * scale, (y1 - yb) * scale)], fill=255,
                  width=max(int(round(w / pixel_um)), 1))
    return np.asarray(canvas) > 0


# ------------------------------------------------------------------ beds in a window (Chan 2012)
def bed_in_window(net: Net, centre: tuple[float, float], side: float, bed: int) -> dict[str, float]:
    """Capillaries of one bed in a window, as Chan 2012 measured them on a projection of one
    network: vessels below 10 um; length per area, share of the area that is lumen, and
    the areas of the enclosed loops (the vessel-free area inside each; every vessel of the
    bed bounds a loop, a wide one too)."""
    pad = 0.06
    of_bed = net.in_window(centre, side + 2 * pad) & (net.bed == bed)
    near = of_bed & net.own & (net.D < 10.0)
    inside = near & net.in_window(centre, side)
    box = (centre[0] - side / 2 - pad, centre[0] + side / 2 + pad, centre[1] - side / 2 - pad, centre[1] + side / 2 + pad)
    pixel = 0.5
    lumen = raster(net.lines(near), net.D[near], box, pixel)
    cut = int(round(1000 * pad / pixel))
    core = lumen[cut:-cut, cut:-cut]
    labels, count = ndimage.label(~raster(net.lines(of_bed), net.D[of_bed], box, pixel))
    edge = np.unique(np.r_[labels[cut, cut:-cut], labels[-cut - 1, cut:-cut], labels[cut:-cut, cut], labels[cut:-cut, -cut - 1]])
    area = ndimage.sum_labels(np.ones_like(labels), labels, np.arange(1, count + 1)) * pixel**2
    whole = np.ones(count + 1, bool)
    whole[edge] = False  # a loop that the border of the window cuts is not a loop
    inside_core = np.zeros(count + 1, bool)
    inside_core[np.unique(labels[cut:-cut, cut:-cut])] = True
    loops = area[(whole & inside_core)[1:]]
    loops = loops[loops > 300.0]  # slivers between two vessels that touch are not loops
    return dict(
        length_mm_per_mm2=float(net.len2[inside].sum() / side**2),
        lumen_area_share=float(core.mean()),
        mean_lumen_um=float(np.average(net.D[inside], weights=net.len2[inside])) if inside.any() else float("nan"),
        loops=int(len(loops)),
        loop_area_mean_um2=float(loops.mean()) if len(loops) else float("nan"),
        loop_area_median_um2=float(np.median(loops)) if len(loops) else float("nan"),
        loop_area_cv=float(loops.std() / loops.mean()) if len(loops) else float("nan"),
        all_vessels_of_the_bed_mm_per_mm2=float(net.len2[net.in_window(centre, side) & (net.bed == bed)].sum() / side**2),
    )


# ------------------------------------------------------------------ chains between junctions
def chains_between_junctions(net: Net, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Length (mm) and length over chord of every capillary between two junctions, among the
    segments of ``mask``: pieces that follow each other through a node which nothing else
    touches belong to one capillary."""
    index = np.flatnonzero(mask)
    n = len(net.x)
    degree = np.bincount(net.a, minlength=n) + np.bincount(net.b, minlength=n)
    ends = np.r_[net.a[index], net.b[index]]
    piece = np.r_[np.arange(len(index)), np.arange(len(index))]
    order = np.argsort(ends, kind="stable")
    ends, piece = ends[order], piece[order]
    same = (ends[1:] == ends[:-1]) & (degree[ends[1:]] == 2)
    graph = sparse.coo_matrix((np.ones(same.sum()), (piece[:-1][same], piece[1:][same])), shape=(len(index), len(index)))
    count, label = connected_components(graph, directed=False)
    length = np.bincount(label, weights=net.len3[index], minlength=count)
    # the two ends of a chain: nodes that one piece of it touches only once
    pair = np.r_[label, label].astype(np.int64) * n + np.r_[net.a[index], net.b[index]]
    unique, counts = np.unique(pair, return_counts=True)
    once = unique[counts == 1]
    chain, node = once // n, once % n
    two = np.bincount(chain, minlength=count) == 2
    first = np.full(count, -1)
    last = np.full(count, -1)
    first[chain[::-1]] = node[::-1]
    last[chain] = node
    ok = two & (first >= 0) & (last >= 0) & (first != last)
    chord = np.sqrt((net.x[first] - net.x[last]) ** 2 + (net.y[first] - net.y[last]) ** 2 + (net.depth[first] - net.depth[last]) ** 2)
    return length[ok], length[ok] / np.maximum(chord[ok], 1e-9)


# ------------------------------------------------------------------ the avascular zone on the graph
def zone_of_graph(net: Net) -> dict[str, float]:
    """The largest vessel-free region round the fovea with the vessels of the nerve fibre
    layer and of the superficial bed projected (the superficial slab), and of each bed."""
    out = {}
    near = net.in_window((0.0, 0.0), 1.7)
    for name, beds in (("superficial_slab", (0, 1)), ("intermediate", (2,)), ("deep", (3,))):
        use = near & np.isin(net.bed, beds)
        mask, pixel = population.free_region(net.lines(use), net.D[use])
        shape = population.zone_shape(mask, pixel)
        out[name] = shape
    return out


# ------------------------------------------------------------------ the capillary-free zone
def free_zone(net: Net, least_um: float = 30.0, kind: int = ix.ARTERY) -> dict[str, Any]:
    """Distance from the wall of an artery (or vein) of the node table to the nearest
    capillary centreline of the superficial bed on either side, sampled along the vessel."""
    vessel = np.flatnonzero((net.role == TREE) & (net.kind == kind) & (net.D >= least_um) & net.in_field())
    cap = np.flatnonzero((net.bed == 1) & np.isin(net.role, (MESH, RING, VEN_STUB)))
    if len(vessel) == 0 or len(cap) == 0:
        return dict(sides=0)
    points = np.column_stack([net.mx[cap], net.my[cap]])
    tree = cKDTree(points)
    widths, calibers = [], []
    for i in vessel:
        p = np.array([net.mx[i], net.my[i]])
        t = np.array([net.x[net.b[i]] - net.x[net.a[i]], net.y[net.b[i]] - net.y[net.a[i]]])
        if np.hypot(*t) < 1e-9:
            continue
        t = t / np.hypot(*t)
        normal = np.array([-t[1], t[0]])
        near = tree.query_ball_point(p, 0.25)
        if not near:
            continue
        rel = points[near] - p
        along, across = rel @ t, rel @ normal
        beside = np.abs(along) < 0.02
        for sign in (1.0, -1.0):
            side = beside & (sign * across > 0)
            if side.any():
                widths.append(1000.0 * (np.abs(across[side]).min()) - 0.5 * net.D[i])
                calibers.append(net.D[i])
    widths = np.array(widths)
    return dict(sides=int(len(widths)), mean_um=float(widths.mean()), sd_um=float(widths.std()), median_um=float(np.median(widths)),
                mean_caliber_um=float(np.mean(calibers)))


# ------------------------------------------------------------------ flow
def flow_in_annulus(net: Net) -> dict[str, Any]:
    ann = net.in_annulus()
    area = np.pi * (ANNULUS[1] ** 2 - ANNULUS[0] ** 2)
    out: dict[str, Any] = {}
    cap = ann & net.own & (net.D < 8.0)
    for bed, name in BEDS.items():
        m = cap & (net.bed == bed)
        if not m.any():
            continue
        w = net.len3[m]
        speed, q = weighted(net.speed[m], w), weighted(net.q[m], w)
        out[name] = dict(
            speed_mean_mm_s=speed["mean"], speed_cv=speed["sd"] / speed["mean"], speed_median_mm_s=speed["median"],
            flow_mean_pl_s=q["mean"], flow_median_pl_s=q["median"],
            share_slower_than_0p1_mm_s=float(w[net.speed[m] < 0.1].sum() / w.sum()),
            share_without_flow=float(w[net.q[m] < 0.5].sum() / w.sum()),
            pressure_mmhg=[weighted(0.5 * (net.pressure[net.a[m]] + net.pressure[net.b[m]]), w)[k] for k in ("p5", "median", "p95")],
        )
    w = net.len3[cap]
    speed, q = weighted(net.speed[cap], w), weighted(net.q[cap], w)
    out["all_capillaries"] = dict(speed_mean_mm_s=speed["mean"], speed_cv=speed["sd"] / speed["mean"], speed_median_mm_s=speed["median"],
                                  flow_mean_pl_s=q["mean"], flow_median_pl_s=q["median"],
                                  share_slower_than_0p1_mm_s=float(w[net.speed[cap] < 0.1].sum() / w.sum()),
                                  share_without_flow=float(w[net.q[cap] < 0.5].sum() / w.sum()))
    out["speed_deep_over_superficial_and_intermediate"] = out["deep"]["speed_mean_mm_s"] / float(
        np.average(net.speed[cap & np.isin(net.bed, (1, 2))], weights=net.len3[cap & np.isin(net.bed, (1, 2))]))
    # the flow that enters the beds of the annulus from the arterioles
    leaves_tree = np.isin(net.role, (FEEDER, DIVE)) & (net.tree_node[net.a] >= 0) & ann
    inflow = float(net.q[leaves_tree].sum() / area)  # pL/s per mm^2
    out["inflow_nl_s_per_mm2"] = inflow / 1000.0
    out["feeding_sprouts_per_mm2"] = float(leaves_tree.sum() / area)
    # the way of the blood from arteriole to venule, weighted by flow, and where it is spent
    parts = {
        "capillaries_below_8um": ann & net.own & (net.D < 8.0),
        "bed_vessels_of_8um_and_more": ann & net.own & (net.D >= 8.0),
        "feeding_and_terminal_arterioles": ann & np.isin(net.role, (FEEDER, DIVE, A1)),
        "venules_of_the_beds": ann & np.isin(net.role, (ICP_VENULE, COLLECTING)),
    }
    path = {k: float((net.q[m] * net.len3[m]).sum() / area / inflow) for k, m in parts.items()}
    out["flow_weighted_path_mm"] = dict(path, total=float(sum(path.values())))
    volume = float((np.pi * (net.D[parts["capillaries_below_8um"]] / 2000.0) ** 2 * net.len3[parts["capillaries_below_8um"]]).sum() / area)
    out["capillary_blood_volume_mm3_per_mm2"] = volume
    out["capillary_transit_s"] = volume / (inflow * 1e-6)
    col = ann & (net.role == COLLECTING)
    out["collecting_venule_flow_pl_s_median"] = float(np.median(net.q[col])) if col.any() else float("nan")
    tree = (net.role == TREE) & ann
    for kind, name in ((ix.ARTERY, "arteries"), (ix.VEIN, "veins")):
        m = tree & (net.kind == kind)
        out[f"tree_pressure_{name}_mmhg"] = [float(v) for v in np.percentile(0.5 * (net.pressure[net.a[m]] + net.pressure[net.b[m]]), [5, 50, 95])]
    # the pressure that the solved bed has where an arteriole opens into it, against the pressure of that arteriole
    first = np.flatnonzero(leaves_tree)
    second = {int(a): i for i, a in zip(np.flatnonzero(np.isin(net.role, (FEEDER, DIVE)) & (net.tree_node[net.a] < 0)), net.a[np.isin(net.role, (FEEDER, DIVE)) & (net.tree_node[net.a] < 0)])}
    excess = [net.pressure[net.b[second[int(net.b[i])]]] - net.pressure[net.a[i]] for i in first if int(net.b[i]) in second]
    out["bed_minus_arteriole_pressure_at_feeding_points_mmhg"] = [float(v) for v in np.percentile(excess, [5, 50, 95])] if excess else []
    out["share_of_feeding_points_where_the_bed_is_above_its_arteriole"] = float(np.mean(np.array(excess) > 0)) if excess else float("nan")
    return out


# ------------------------------------------------------------------ pathways (An 2020, Cabral 2022)
def pathways(net: Net) -> dict[str, Any]:
    area = np.pi * (ANNULUS[1] ** 2 - ANNULUS[0] ** 2)
    in_ann = lambda item: ANNULUS[0] < np.hypot(item["x"], item["y"]) < ANNULUS[1]
    feeds = [f for f in net.meta["feeding_pathways"] if in_ann(f) and f["first_bed"] != "none"]
    drains = [d for d in net.meta["draining_pathways"] if in_ann(d)]
    roots: dict[int, str] = {}
    for f in feeds:
        roots.setdefault(f["pathway"], f["first_bed"])
    out: dict[str, Any] = dict(
        places_where_arterioles_open_per_mm2=len(feeds) / area,
        arteriolar_pathways_per_mm2=len(roots) / area,
        share_of_arteriolar_pathways_straight_to_the_intermediate_bed=float(np.mean([v == "icp" for v in roots.values()])) if roots else float("nan"),
        draining_pathways_per_mm2=len(drains) / area,
    )
    names = ("svp", "svp+icp", "svp+icp+dcp", "icp+dcp", "icp", "dcp", "svp+dcp")
    out["draining_pattern_shares"] = {k: float(np.mean([d["beds"] == k for d in drains])) for k in names}
    out["share_of_draining_pathways_that_take_up_the_deep_bed"] = float(np.mean(["dcp" in d["beds"] for d in drains]))
    hubs = [v for v in net.meta["collecting_venules"] if in_ann(v)]
    out["collecting_venules_per_mm2"] = len(hubs) / area
    out["collecting_venule_lumen_um"] = [float(np.mean([v["lumen_um"] for v in hubs])), float(np.std([v["lumen_um"] for v in hubs]))] if hubs else []
    # by the caliber of the vessels of the node table: a pathway is what hangs on the first
    # vessel thinner than a limit on the way from the disc
    tree = np.flatnonzero(net.role == TREE)
    segment_into = {int(net.b[i]): i for i in tree}
    for limit in (15.0, 20.0):
        for kind, name in ((ix.ARTERY, "arteriolar"), (ix.VEIN, "venular")):
            count = 0
            for i in tree[(net.kind[tree] == kind) & (net.D[tree] < limit) & net.in_annulus()[tree]]:
                up = segment_into.get(int(net.a[i]))
                if up is not None and net.D[up] >= limit:
                    count += 1
            out[f"{name}_branches_under_{limit:g}um_leaving_wider_vessels_per_mm2"] = count / area
    # every hub lies on a vein: is the nearest vessel of the node table a vein?
    tv = np.flatnonzero((net.role == TREE) & (net.kind == ix.VEIN))
    ta = np.flatnonzero((net.role == TREE) & (net.kind == ix.ARTERY))
    if hubs and len(tv) and len(ta):
        h = np.array([[v["x"], v["y"]] for v in hubs])
        dv = cKDTree(np.column_stack([net.mx[tv], net.my[tv]])).query(h)[0]
        da = cKDTree(np.column_stack([net.mx[ta], net.my[ta]])).query(h)[0]
        out["share_of_collecting_venules_nearer_a_vein_than_an_artery"] = float(np.mean(dv < da))
    return out


# ------------------------------------------------------------------ depth
def depths(net: Net, centre: tuple[float, float], side: float = 0.3) -> dict[str, float]:
    out = {}
    w = net.in_window(centre, side) & net.own
    for bed, name in BEDS.items():
        m = w & (net.bed == bed) & np.isin(net.role, (MESH, RING, RPC))
        if m.any():
            # (without what a wide vessel above adds: the papers measure beside the wide vessels)
            where = 0.5 * (net.depth[net.a[m]] - net.lowered[net.a[m]] + net.depth[net.b[m]] - net.lowered[net.b[m]]) / UM
            out[name] = weighted(where, net.len3[m])["median"]
    return out


# ------------------------------------------------------------------ rings round the fovea
def rings(net: Net) -> dict[str, float]:
    """Capillary length per area (all beds projected) in rings round the foveal centre, and
    in a band of 43 um (0.15 degrees) outside the edge of the avascular zone."""
    cap = net.own & (net.D < 10.0)
    out = {}
    for lo, hi in ((0.3, 0.4), (0.4, 0.8), (0.3, 0.8)):
        m = cap & (net.r >= lo) & (net.r < hi)
        out[f"{lo:g}_to_{hi:g}_mm"] = float(net.len2[m].sum() / (np.pi * (hi**2 - lo**2)))
        out[f"{lo:g}_to_{hi:g}_mm_without_the_deep_bed"] = float(net.len2[m & (net.bed != 3)].sum() / (np.pi * (hi**2 - lo**2)))
    near = net.in_window((0.0, 0.0), 1.7)
    use = near & np.isin(net.bed, (0, 1))
    mask, pixel = population.free_region(net.lines(use), net.D[use])
    reach = 0.043
    distance = ndimage.distance_transform_edt(~mask) * pixel
    band = (distance > 0) & (distance <= reach)
    half = 0.8
    col = np.clip(((net.mx + half) / pixel).astype(int), 0, mask.shape[1] - 1)
    row = np.clip(((half - net.my) / pixel).astype(int), 0, mask.shape[0] - 1)
    inside = cap & near & band[row, col]
    out["band_at_the_edge"] = float(net.len2[inside].sum() / (band.sum() * pixel**2))
    return out


# ------------------------------------------------------------------ radial capillaries round the disc
def radial_capillaries(net: Net, cache: Path) -> dict[str, Any]:
    with open(cache / f"eye{net.seed}.pkl", "rb") as handle:
        state, _ = pickle.load(handle)
    lay = Layers(state["anat"], net.seed)
    rpc = (net.role == RPC) & net.in_field()
    thick = lay.nfl(net.mx[rpc], net.my[rpc]) / UM
    out: dict[str, Any] = dict(thinnest_layer_with_radial_capillaries_um=float(thick.min()))
    # length per area against the thickness of the layer, in cells of 0.15 mm
    cell = 0.15
    half = net.side / 2
    edges = np.arange(-half, half + 1e-9, cell)
    gx, gy = np.meshgrid(net.cx + edges[:-1] + cell / 2, net.cy + edges[:-1] + cell / 2, indexing="ij")
    density = np.histogram2d(net.mx[rpc] - net.cx, net.my[rpc] - net.cy, bins=[edges, edges], weights=net.len2[rpc])[0] / cell**2
    layer = lay.nfl(gx.ravel(), gy.ravel()).reshape(gx.shape) / UM
    off_disc = np.hypot(gx - lay.disc[0], gy - lay.disc[1]) > lay.disc_radius + 0.15
    out["length_per_area_against_layer_thickness"] = {}
    for lo, hi in ((0, 17.9), (17.9, 30), (30, 48), (48, 62), (62, 90), (90, 125), (125, 400)):
        m = off_disc & (layer >= lo) & (layer < hi)
        if m.any():
            out["length_per_area_against_layer_thickness"][f"{lo:g}_to_{hi:g}_um"] = dict(cells=int(m.sum()), mm_per_mm2=float(density[m].mean()))
    # spacing on the projection within 1 mm of the disc edge: a circle round the disc lies across the capillaries
    spacings = []
    for extra in (0.25, 0.5, 0.75, 1.0):
        radius = lay.disc_radius + extra
        ra = np.hypot(net.x[net.a] - lay.disc[0], net.y[net.a] - lay.disc[1]) - radius
        rb = np.hypot(net.x[net.b] - lay.disc[0], net.y[net.b] - lay.disc[1]) - radius
        crossed = (net.role == RPC) & (ra * rb < 0)
        angle = np.arctan2(net.my[crossed] - lay.disc[1], net.mx[crossed] - lay.disc[0])
        for lo in np.arange(-np.pi, np.pi, np.pi / 3):  # six sectors
            n = int(((angle >= lo) & (angle < lo + np.pi / 3)).sum())
            if n > 3:
                spacings.append(1000.0 * radius * np.pi / 3 / n)
    out["spacing_on_the_projection_um"] = dict(mean=float(np.mean(spacings)), least=float(np.min(spacings)), most=float(np.max(spacings)), sectors=len(spacings))
    return out


# ------------------------------------------------------------------ crossings of the whole fundus
def crossings(seed: int, cache: Path) -> list[dict[str, Any]]:
    with open(cache / f"eye{seed}.pkl", "rb") as handle:
        state, table = pickle.load(handle)
    field = Field(state, table, seed, (0.0, 0.0), 40.0)
    field.trees()
    disc = field.layers.disc
    return [dict(c, nasal=bool(c["x"] > disc[0]), superior=bool(c["y"] > disc[1])) for c in field.crossings]


# ------------------------------------------------------------------ what a test would hold
def invariants(net: Net) -> dict[str, Any]:
    inside = net.in_field()
    n = len(net.x)
    degree = np.bincount(net.a, minlength=n) + np.bincount(net.b, minlength=n)
    x0, x1 = net.cx - net.side / 2, net.cx + net.side / 2
    y0, y1 = net.cy - net.side / 2, net.cy + net.side / 2
    node_in = (net.x > x0) & (net.x < x1) & (net.y > y0) & (net.y < y1)
    touched_by_own = np.zeros(n, bool)
    touched_by_own[net.a[net.own]] = True
    touched_by_own[net.b[net.own]] = True
    blind = node_in & (degree == 1) & touched_by_own & (net.tree_node < 0)
    deep_side = (net.bed == 3) & ~np.isin(net.role, (MESH, RING, SPOKE))
    return dict(
        segments_in_field=int(inside.sum()),
        bed_vessels_that_end_blind=int(blind.sum()),
        segments_without_solved_flow=int((inside & np.isnan(net.seg["flow"].to_numpy())).sum()),
        roles_that_bring_blood_into_the_deep_bed=sorted(int(r) for r in np.unique(net.role[deep_side & inside])),
        capillaries_wider_than_17um=int((inside & net.own & (net.D > 17.5) & (net.role != SPOKE)).sum()),
        least_depth_um=float(net.depth[node_in].min() / UM),
        share_of_segments_identical_in_every_field=float(net.seg["exact"].to_numpy()[inside].mean()),
    )


def mean_sd(values: list[float]) -> dict[str, float]:
    v = np.array(values, dtype=float)
    return dict(mean=float(np.nanmean(v)), sd=float(np.nanstd(v)), least=float(np.nanmin(v)), most=float(np.nanmax(v)), eyes=int(np.isfinite(v).sum()))


def main(design: Path) -> None:
    cache = design / "cache"
    nets = design / "networks"
    out: dict[str, Any] = {}
    # the grown eyes: for each the field that holds the fovea and the place 2 mm nasal of it
    macula = {2001: Net(nets / "2001_fovea6")}
    for path in sorted((nets / "more").glob("*_macula4.json")):
        net = Net(str(path)[: -len(".json")])
        macula[net.seed] = net
    out["grown_eyes"] = sorted(macula)
    out["traits_of_the_grown_eyes"] = {seed: dict(net.meta["bed_traits"], **net.meta["layer_traits"]) for seed, net in macula.items()}

    # --- beds 2 mm nasal of the fovea (Chan 2012) ---
    per_eye: dict[int, Any] = {}
    for seed, net in macula.items():
        per_eye[seed] = {BEDS[bed]: bed_in_window(net, (2.0, 0.0), 1.0, bed) for bed in BEDS}
        per_eye[seed]["chan_field_0p64"] = {BEDS[bed]: bed_in_window(net, (2.0, 0.0), 0.64, bed) for bed in BEDS}
    out["beds_2mm_nasal_per_eye"] = per_eye
    summary = {}
    for bed in BEDS.values():
        summary[bed] = {key: mean_sd([per_eye[s][bed][key] for s in per_eye]) for key in
                        ("length_mm_per_mm2", "lumen_area_share", "mean_lumen_um", "loop_area_mean_um2", "loop_area_median_um2", "loop_area_cv")}
        density = np.array([macula[s].meta["bed_traits"]["density"] for s in per_eye])
        summary[bed]["length_at_the_density_of_an_average_eye"] = float(np.mean([per_eye[s][bed]["length_mm_per_mm2"] for s in per_eye] / density))
    out["beds_2mm_nasal"] = summary

    # --- lumens, capillaries between junctions ---
    lumen: dict[str, Any] = {}
    pooled = {k: [] for k in ("capillary", "a1", "feeder", "icp_venule", "spoke", "collecting", "length", "tortuosity")}
    for seed, net in macula.items():
        ann = net.in_annulus()
        m = ann & np.isin(net.role, (MESH, RING, RPC, VEN_STUB, LINK))
        lumen[seed] = dict(bed_vessels=weighted(net.D[m], net.len3[m]), share_of_length_of_8um_and_more=float(net.len3[m & (net.D >= 8)].sum() / net.len3[m].sum()))
        pooled["capillary"].append(lumen[seed]["bed_vessels"]["mean"])
        for key, role in (("a1", A1), ("feeder", FEEDER), ("icp_venule", ICP_VENULE), ("spoke", SPOKE), ("collecting", COLLECTING)):
            mm = ann & (net.role == role)
            if mm.any():
                pooled[key].append(float(np.average(net.D[mm], weights=net.len3[mm])))
        length, tort = chains_between_junctions(net, ann & np.isin(net.role, (MESH, RING)) & (net.D < 8.0))
        pooled["length"].append(float(1000 * length.mean()))
        pooled["tortuosity"].append(float(tort.mean()))
        lumen[seed]["capillary_between_junctions_um"] = dict(mean=float(1000 * length.mean()), sd=float(1000 * length.std()), count=int(len(length)))
        lumen[seed]["length_over_chord"] = dict(mean=float(tort.mean()), sd=float(tort.std()))
    out["lumens_per_eye"] = lumen
    out["lumens"] = {k: mean_sd(v) for k, v in pooled.items()}
    net = macula[2001]
    m = net.in_annulus() & np.isin(net.role, (MESH, RING, RPC, VEN_STUB, LINK))
    out["lumen_spread_within_eye_2001_um"] = weighted(net.D[m & (net.D < 8)], net.len3[m & (net.D < 8)])

    # --- pathways and collecting venules ---
    out["pathways_per_eye"] = {seed: pathways(net) for seed, net in macula.items()}
    keys = [k for k, v in out["pathways_per_eye"][2001].items() if isinstance(v, float)]
    out["pathways"] = {k: mean_sd([out["pathways_per_eye"][s][k] for s in macula]) for k in keys}
    out["pathways"]["draining_pattern_shares"] = {k: float(np.mean([out["pathways_per_eye"][s]["draining_pattern_shares"][k] for s in macula]))
                                                  for k in out["pathways_per_eye"][2001]["draining_pattern_shares"]}
    out["pathways"]["collecting_venule_lumen_um"] = [float(np.mean([out["pathways_per_eye"][s]["collecting_venule_lumen_um"][i] for s in macula])) for i in (0, 1)]

    # --- depth ---
    out["depth_1mm_temporal_per_eye_um"] = {seed: depths(net, (-1.0, 0.0)) for seed, net in macula.items()}
    out["depth_1mm_temporal_um"] = {bed: mean_sd([v[bed] for v in out["depth_1mm_temporal_per_eye_um"].values() if bed in v]) for bed in ("superficial", "intermediate", "deep")}
    far = Net(nets / "2001_temporal3")
    out["depth_6mm_superotemporal_eye_2001_um"] = depths(far, (far.cx, far.cy), 1.0)
    with open(cache / "eye2001.pkl", "rb") as handle:
        state, _ = pickle.load(handle)
    lay = Layers(state["anat"], 2001)
    field = Field(state, None, 2001, (far.cx, far.cy), 3.0)
    here = np.array([[far.cx, far.cy]])
    out["beds_6mm_superotemporal_eye_2001"] = {
        name: dict(target_mm_per_mm2=float(field.target(name, here)[0]),
                   got_mm_per_mm2=float(far.len2[far.in_window((far.cx, far.cy), 2.0) & (far.bed == code) & np.isin(far.role, (MESH, RING, RPC))].sum() / 4.0))
        for name, code in (("nfl", 0), ("svp", 1), ("icp", 2), ("dcp", 3))}
    # where the intermediate bed ends: relative density of the bed along the four meridians
    ends = {}
    fall = lambda pts: field.target("icp", pts) / (field.p["length"]["icp"] * field.traits["density"])
    for name, direction in (("temporal", (-1, 0)), ("nasal", (1, 0)), ("superior", (0, 1)), ("inferior", (0, -1))):
        d = np.linspace(2.5, 12.0, 951)
        pts = np.column_stack([direction[0] * d, direction[1] * d])
        rel = fall(pts)
        if name == "nasal":
            rel = np.where(np.hypot(pts[:, 0] - lay.disc[0], pts[:, 1] - lay.disc[1]) < 1.3 * lay.disc_radius, 1.0, rel)
        ends[name] = dict(below_0p26_of_plateau_from_mm=float(d[np.argmax(rel < 0.26)]), below_0p105_from_mm=float(d[np.argmax(rel < 0.105)]))
    out["where_the_intermediate_bed_ends"] = ends

    # --- radial capillaries ---
    disc = Net(nets / "57_disc4.5")
    out["radial_capillaries_disc_field_eye_57"] = radial_capillaries(disc, cache)

    # --- rings round the fovea, the avascular zone, the capillary-free zone, flow ---
    out["capillary_length_round_the_fovea_per_eye"] = {seed: rings(net) for seed, net in macula.items()}
    out["capillary_length_round_the_fovea"] = {k: mean_sd([v[k] for v in out["capillary_length_round_the_fovea_per_eye"].values()])
                                               for k in out["capillary_length_round_the_fovea_per_eye"][2001]}
    zones = {seed: zone_of_graph(net) for seed, net in macula.items()}
    planned = {seed: population.planned_zone(seed) for seed in macula}
    out["avascular_zone_grown_eyes"] = {seed: dict(zones[seed], planned_without_growing=planned[seed]) for seed in macula}
    out["avascular_zone_planned_against_grown"] = dict(
        area_ratio=mean_sd([planned[s]["area_mm2"] / zones[s]["superficial_slab"]["area_mm2"] for s in macula]),
        acircularity_difference=mean_sd([planned[s]["acircularity"] - zones[s]["superficial_slab"]["acircularity"] for s in macula]),
        axis_ratio_difference=mean_sd([planned[s]["axis_ratio"] - zones[s]["superficial_slab"]["axis_ratio"] for s in macula]),
    )
    out["avascular_zone_by_bed_largest_circle_um"] = {name: mean_sd([zones[s][name]["largest_circle_um"] for s in macula]) for name in ("superficial_slab", "intermediate", "deep")}
    with open(design / "work" / "population.json") as handle:
        out["population_without_growing"] = json.load(handle)["summary"]
    out["capillary_free_zone_per_eye"] = {seed: dict(arteries_30um_and_more=free_zone(net, 30.0), arteries_15_to_30um=free_zone_between(net, 15.0, 30.0),
                                                     veins_30um_and_more=free_zone(net, 30.0, ix.VEIN), trait_um=net.meta["bed_traits"]["free_zone_um"])
                                          for seed, net in macula.items()}
    out["flow_per_eye"] = {seed: flow_in_annulus(net) for seed, net in macula.items()}
    flat = lambda f: {**{f"{b}_{k}": v for b in ("superficial", "intermediate", "deep", "all_capillaries") for k, v in f[b].items() if isinstance(v, float)},
                      **{k: v for k, v in f.items() if isinstance(v, float)}, "path_total_mm": f["flow_weighted_path_mm"]["total"],
                      "path_in_capillaries_mm": f["flow_weighted_path_mm"]["capillaries_below_8um"]}
    flats = {s: flat(f) for s, f in out["flow_per_eye"].items()}
    out["flow"] = {k: mean_sd([flats[s][k] for s in flats]) for k in flats[2001]}

    # --- crossings of the whole fundus of the grown eyes ---
    every = [c for seed in macula for c in crossings(seed, cache)]
    share = lambda items: dict(crossings=len(items), artery_on_top=float(np.mean([c["artery_on_top"] for c in items])) if items else float("nan"))
    out["crossings"] = dict(all=share(every), temporal_of_disc=share([c for c in every if not c["nasal"]]), nasal_of_disc=share([c for c in every if c["nasal"]]),
                            superotemporal=share([c for c in every if not c["nasal"] and c["superior"]]),
                            inferotemporal=share([c for c in every if not c["nasal"] and not c["superior"]]))

    # --- one tissue, two fields; what a test would hold; cost ---
    out["same_tissue_3mm_against_6mm_eye_2001"] = same_tissue.compare(str(nets / "2001_fovea3"), str(nets / "2001_fovea6"))
    out["invariants"] = {name: invariants(Net(nets / name)) for name in ("2001_fovea3", "57_fovea3", "2001_fovea6", "57_disc4.5", "2001_temporal3")}
    out["cost"] = {name: json.loads((nets / f"{name}.json").read_text())["cost"] for name in ("2001_fovea3", "57_fovea3", "2001_fovea6", "57_disc4.5", "2001_temporal3")}
    with open(design / "measured_numbers.json", "w") as handle:
        json.dump(out, handle, indent=1, default=float)
    print("written", design / "measured_numbers.json")


def free_zone_between(net: Net, least: float, most: float) -> dict[str, Any]:
    keep = net.D.copy()
    net.D = np.where((net.role == TREE) & (keep >= most), 0.0, keep)
    try:
        return free_zone(net, least)
    finally:
        net.D = keep


if __name__ == "__main__":
    main(Path(sys.argv[1]))
