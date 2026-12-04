"""Round 2: densities, loops and their shapes, directions, variation over a field.

Definitions (those of round 1 where round 1 had one; see netlib.py)
- capillary: a vessel that is not drawn (role != 0) with a lumen below 10 um; "by label" is kind 3.
- vessel of bed b: a vessel that is not drawn with the label bed == b.
- length per area: en face centreline length inside a region over the area of the region, by
  pieces of at most 2 um counted where their middle lies.
- loop: a region of the en face plane enclosed by the centrelines of the chosen vessels. "Between
  centrelines": line pixels are given to the nearest region. "Wall to wall": the lumen-free area
  inside (what Chan 2012 traced). A loop counts for a window when its centroid lies in it; the
  raster is PAD wider than the window on every side, so that a loop of the window is not cut by
  the edge of the raster (round 1 rasterised the window alone and corrected by 1 - 2 w; that number
  is also given, as `round1_rule`, because the designers calibrated on it).
- shape of a loop: the two axes of the ellipse with the same second moments (length over width),
  and the direction of the long axis.
- how closed a mesh is: the share of the window that lies inside enclosed loops (any size), and
  inside loops below MESH_MAX (an enclosed region larger than that is a hole, not a mesh).
- direction: cos^2 of the angle en face between a capillary piece and a reference direction,
  weighted by length; 0.5 when there is no order, 1 along, 0 across.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage import measure as skm

import netlib as nl

PAD = 0.2  # mm
PX_LOOP = 0.0005  # mm
MESH_MAX_UM2 = 40000.0
SLIVER_UM2 = 100.0
TARGET_LOOPS = {0: 4940, 1: 3954, 2: 5424, 3: 6867}
TARGET_LENGTH = {0: 21.0, 1: 26.9, 2: 23.6, 3: 21.7}


# ----------------------------------------------------------------------------- densities


def window_density(net: nl.Net, centre: tuple[float, float], side: float) -> dict:
    """Length per area by bed in a square window: capillaries by calibre, by label, all vessels of the
    bed that are not drawn; lumen statistics of the capillaries by calibre."""
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = nl.in_box(mx, my, centre, side + 0.1)
    p = nl.pieces(net, near)
    inside = nl.in_box(p.x, p.y, centre, side)
    seg, len2, len3 = p.seg[inside], p.len2[inside], p.len3[inside]
    area = side * side
    tree, cap, kind, bed, diam = net.tree[seg], net.capillary[seg], net.kind[seg], net.bed[seg], net.diameter_um[seg]
    out: dict = {"window_mm": side, "centre": list(centre), "beds": {}}
    for b in range(5):
        here = bed == b
        out["beds"][nl.BEDS[b]] = {
            "capillaries_by_calibre_mm_per_mm2": float(len2[here & cap].sum() / area),
            "capillaries_by_label_mm_per_mm2": float(len2[here & (kind == 3)].sum() / area),
            "all_vessels_not_drawn_mm_per_mm2": float(len2[here & ~tree].sum() / area),
            "drawn_vessels_mm_per_mm2": float(len2[here & tree].sum() / area),
            "lumen_um_capillaries_by_calibre": nl.weighted_stats(diam[here & cap], len3[here & cap]),
            "lumen_um_all_not_drawn": nl.weighted_stats(diam[here & ~tree], len3[here & ~tree]),
            "share_of_length_not_drawn_10um_or_wider": float(len2[here & ~tree & (diam >= 10)].sum() / max(len2[here & ~tree].sum(), 1e-12)),
        }
    out["all_beds_capillaries_by_calibre_mm_per_mm2"] = float(len2[cap & (bed <= 3)].sum() / area)
    out["drawn_vessels_mm_per_mm2"] = float(len2[tree].sum() / area)
    out["drawn_vessels_under_15um_mm_per_mm2"] = float(len2[tree & (diam < 15)].sum() / area)
    return out


def radial_profile(net: nl.Net, edges_um: np.ndarray, centre: tuple[float, float] = (0.0, 0.0)) -> dict:
    """Capillary length per area (by calibre) in rings about the foveal centre, per bed. Only the
    part of a ring that lies in the field proper counts (rings beyond the half side are cut)."""
    p = nl.pieces(net)
    cx, cy = net.centre
    half = net.side / 2
    inside = (np.abs(p.x - cx) <= half) & (np.abs(p.y - cy) <= half)
    r = 1000 * np.hypot(p.x - centre[0], p.y - centre[1])
    cap, bed, tree = net.capillary[p.seg], net.bed[p.seg], net.tree[p.seg]
    # area of each ring inside the field proper, on a grid of 5 um
    g = np.arange(-half + 0.0025, half, 0.005)
    gx, gy = np.meshgrid(cx + g, cy + g)
    gr = 1000 * np.hypot(gx - centre[0], gy - centre[1]).ravel()
    area, _ = np.histogram(gr, bins=edges_um)
    area = area * 0.005 * 0.005
    out: dict = {"edges_um": [float(v) for v in edges_um], "area_mm2": area.tolist()}
    for name, pick in {
        "nerve fibre layer": cap & (bed == 0),
        "superficial": cap & (bed == 1),
        "intermediate": cap & (bed == 2),
        "deep": cap & (bed == 3),
        "connecting": cap & (bed == 4),
        "all capillaries": cap,
        "drawn vessels": tree,
        "all vessels": np.ones(len(p.x), bool),
    }.items():
        length, _ = np.histogram(r[pick & inside], bins=edges_um, weights=p.len2[pick & inside])
        out[name] = [float(v) if a > 1e-6 else None for v, a in zip(length / np.maximum(area, 1e-12), area)]
    return out


def tile_variation(net: nl.Net, tile: float = 0.3, beyond: float = 0.55, centre: tuple[float, float] = (0.0, 0.0)) -> dict:
    """SD over mean of the length per area over square tiles of the field proper that lie wholly
    farther than `beyond` from the foveal centre. Per bed (capillaries by calibre), for the three
    beds of the inner retina together, and for what a superficial slab holds (beds 0 and 1 with the
    drawn vessels)."""
    p = nl.pieces(net)
    cx, cy = net.centre
    half = net.side / 2
    n = int(round(net.side / tile))
    i = np.floor((p.x - (cx - half)) / tile).astype(int)
    j = np.floor((p.y - (cy - half)) / tile).astype(int)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    tx = cx - half + (np.arange(n) + 0.5) * tile
    ty = cy - half + (np.arange(n) + 0.5) * tile
    gx, gy = np.meshgrid(tx, ty)
    # the nearest point of the tile to the foveal centre must be beyond the limit
    nearest = np.hypot(np.maximum(np.abs(gx - centre[0]) - tile / 2, 0.0), np.maximum(np.abs(gy - centre[1]) - tile / 2, 0.0))
    use = nearest >= beyond
    cap, bed, tree = net.capillary[p.seg], net.bed[p.seg], net.tree[p.seg]
    out: dict = {"tile_mm": tile, "tiles": int(use.sum())}
    for name, pick in {
        "superficial": cap & (bed == 1),
        "intermediate": cap & (bed == 2),
        "deep": cap & (bed == 3),
        "nerve fibre layer": cap & (bed == 0),
        "three beds of the inner retina": cap & np.isin(bed, (1, 2, 3)),
        "superficial slab (beds 0, 1 and drawn vessels)": np.isin(bed, (0, 1)) | tree,
        "deep slab of two beds (2 and 3)": ~tree & np.isin(bed, (2, 3)),
    }.items():
        m = ok & pick
        grid = np.zeros((n, n))
        np.add.at(grid, (j[m], i[m]), p.len2[m])
        d = grid[use] / (tile * tile)
        out[name] = {"mean_mm_per_mm2": float(d.mean()), "sd_over_mean": float(d.std() / d.mean()) if d.mean() > 0 else None, "least": float(d.min()), "most": float(d.max())}
    return out


# ----------------------------------------------------------------------------- loops


def _props(labels: np.ndarray, px: float) -> dict[str, np.ndarray]:
    regions = skm.regionprops(labels)
    out = {
        "label": np.array([r.label for r in regions], int),
        "area_um2": np.array([r.area for r in regions], float) * (px * 1e3) ** 2,
        "row": np.array([r.centroid[0] for r in regions], float),
        "col": np.array([r.centroid[1] for r in regions], float),
        "major": np.array([r.axis_major_length for r in regions], float),
        "minor": np.array([r.axis_minor_length for r in regions], float),
        "orientation": np.array([r.orientation for r in regions], float),  # skimage: angle of the long axis from the row axis
    }
    return out


def loops(
    net: nl.Net,
    seg_mask: np.ndarray,
    window: tuple[float, float, float, float],
    wall_to_wall: bool = False,
    px: float = PX_LOOP,
    pad: float = PAD,
    radial_from: tuple[float, float] | None = None,
    return_areas: bool = False,
) -> dict:
    """Enclosed loops of the chosen vessels whose centroid lies in the window."""
    x0, y0, x1, y1 = window
    box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    if wall_to_wall:
        lines = nl.raster(net, seg_mask, box, px)
        labels, count = ndimage.label(~lines)
        full = labels
    else:
        lines = nl.raster(net, seg_mask, box, px, half_width=0.75 * px)
        labels, count = ndimage.label(~lines)
        _, nearest = ndimage.distance_transform_edt(lines, return_indices=True)
        full = labels[nearest[0], nearest[1]]
        del nearest
    if count == 0:
        return {"loops": 0}
    border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    closed = np.ones(count + 1, bool)
    closed[border] = False
    closed[0] = False
    pr = _props(full, px)
    ny = full.shape[0]
    cx = box[0] + (pr["col"] + 0.5) * px
    cy = box[1] + (pr["row"] + 0.5) * px
    in_window = (cx >= x0) & (cx < x1) & (cy >= y0) & (cy < y1)
    is_closed = closed[pr["label"]]
    chosen = in_window & is_closed
    area = pr["area_um2"]
    real = chosen & (area >= SLIVER_UM2)
    mesh = real & (area <= MESH_MAX_UM2)
    # the share of the window that lies in closed loops: pixel count
    i0, i1 = int(round((x0 - box[0]) / px)), int(round((x1 - box[0]) / px))
    j0, j1 = int(round((y0 - box[1]) / px)), int(round((y1 - box[1]) / px))
    window_labels = full[j0:j1, i0:i1]
    closed_small = closed.copy()
    area_by_label = np.zeros(count + 1)
    area_by_label[pr["label"]] = area
    closed_small &= area_by_label <= MESH_MAX_UM2
    out: dict = {
        "loops": int(real.sum()),
        "slivers_under_100um2": int((chosen & (area < SLIVER_UM2)).sum()),
        "share_of_window_in_closed_loops": float(closed[window_labels].mean()),
        "share_of_window_in_closed_loops_under_40000um2": float(closed_small[window_labels].mean()),
        "share_of_window_under_lumen_or_line": float((window_labels == 0).mean()),
    }
    if real.any():
        a = area[real]
        elong = pr["major"][real] / np.maximum(pr["minor"][real], 1e-9)
        out.update(
            mean_um2=float(a.mean()),
            median_um2=float(np.median(a)),
            p10_um2=float(np.quantile(a, 0.1)),
            p90_um2=float(np.quantile(a, 0.9)),
            cv=float(a.std() / a.mean()),
            largest_um2=float(a.max()),
            mean_um2_of_meshes_under_40000um2=float(area[mesh].mean()) if mesh.any() else None,
            loops_per_mm2_of_window=float(real.sum() / ((x1 - x0) * (y1 - y0))),
            length_over_width_median=float(np.median(elong)),
            length_over_width_mean=float(elong.mean()),
            share_longer_than_twice_their_width=float((elong > 2.0).mean()),
            share_longer_than_three_times_their_width=float((elong > 3.0).mean()),
            equivalent_diameter_um_mean=float((2 * np.sqrt(a / np.pi)).mean()),
        )
        # direction of the long axes: how far they agree with each other (0: none, 1: all the same),
        # weighted by how long a loop is, and, with radial_from, cos^2 of long axis to the radius
        theta = np.pi / 2 - pr["orientation"][real]  # from +x of the raster (rows grow with y)
        weight = np.clip(elong - 1.0, 0.0, 3.0)
        if weight.sum() > 0:
            c, s = np.average(np.cos(2 * theta), weights=weight), np.average(np.sin(2 * theta), weights=weight)
            out["long_axes_agree_0_to_1"] = float(np.hypot(c, s))
        if radial_from is not None:
            rx, ry = cx[real] - radial_from[0], cy[real] - radial_from[1]
            phi = np.arctan2(ry, rx)
            out["long_axis_cos2_to_the_radius"] = float(np.average(np.cos(theta - phi) ** 2, weights=np.maximum(weight, 1e-9)))
        if return_areas:
            out["areas_um2"] = np.round(a).astype(int).tolist()
    return out


def loops_round1_rule(net: nl.Net, seg_mask: np.ndarray, window: tuple[float, float, float, float], wall_to_wall: bool = False, px: float = PX_LOOP) -> dict:
    """Round 1's numbers: the window alone is rasterised, a loop that touches its edge is open, and
    'closedness' is the share of the window in enclosed loops over 1 - 2 w, w the diameter of a
    circle of the mean loop area (build_report.closedness of round 1)."""
    if wall_to_wall:
        lumen = nl.raster(net, seg_mask, window, px)
        labels, count = ndimage.label(~lumen)
        if count == 0:
            return {"loops": 0}
        border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
        area = np.bincount(labels.ravel(), minlength=count + 1).astype(float) * px * px
        closed = np.ones(count + 1, bool)
        closed[border] = False
        closed[0] = False
        areas, share = area[closed], float(area[closed].sum() / (lumen.size * px * px))
    else:
        lines = nl.raster(net, seg_mask, window, px, half_width=0.75 * px)
        areas, share = nl.closed_faces(lines, px)
    um2 = areas * 1e6
    real = um2[um2 >= SLIVER_UM2]
    out: dict = {"loops": int(len(real)), "share_of_window_in_closed_loops": share}
    if len(real):
        mean = float(real.mean())
        w = 2e-3 * np.sqrt(mean / np.pi)
        side = min(window[2] - window[0], window[3] - window[1])
        out.update(mean_um2=mean, median_um2=float(np.median(real)), closedness=float(share / max(1.0 - 2.0 * w / side, 1e-6)))
    return out


def bed_loops(net: nl.Net, window: tuple[float, float, float, float], beds: tuple[int, ...] = (1, 2, 3), radial_from: tuple[float, float] | None = None, round1: bool = False) -> dict:
    """Loops of each bed label in a window: between centrelines and wall to wall; for the superficial
    bed also with the drawn vessels (Chan's network is everything in the slab)."""
    x0, y0, x1, y1 = window
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = (mx > x0 - PAD - 0.05) & (mx < x1 + PAD + 0.05) & (my > y0 - PAD - 0.05) & (my < y1 + PAD + 0.05)
    out: dict = {}
    for b in beds:
        vessels = near & ~net.tree & (net.bed == b)
        row: dict = {
            "between_centrelines": loops(net, vessels, window, False, radial_from=radial_from),
            "wall_to_wall": loops(net, vessels, window, True, radial_from=radial_from),
            "target_mean_um2": TARGET_LOOPS[b],
        }
        if b == 1:
            with_drawn = near & (net.bed == 1)
            row["with_drawn_vessels_between_centrelines"] = loops(net, with_drawn, window, False, radial_from=radial_from)
            row["with_drawn_vessels_wall_to_wall"] = loops(net, with_drawn, window, True, radial_from=radial_from)
        if round1:
            row["round1_rule_between_centrelines"] = loops_round1_rule(net, vessels, window, False)
            row["round1_rule_wall_to_wall"] = loops_round1_rule(net, vessels, window, True)
            if b == 1:
                row["round1_rule_with_drawn_vessels_between_centrelines"] = loops_round1_rule(net, near & (net.bed == 1), window, False)
                row["round1_rule_with_drawn_vessels_wall_to_wall"] = loops_round1_rule(net, near & (net.bed == 1), window, True)
        out[nl.BEDS[b]] = row
    return out


# ----------------------------------------------------------------------------- directions


def _unit(dx: np.ndarray, dy: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n = np.hypot(dx, dy)
    ok = n > 1e-7
    return np.where(ok, dx / np.maximum(n, 1e-12), 0.0), np.where(ok, dy / np.maximum(n, 1e-12), 0.0), ok


def _mean_c2(c2: np.ndarray, weight: np.ndarray, pick: np.ndarray) -> dict:
    if not pick.any() or weight[pick].sum() <= 0:
        return {"length_mm": 0.0, "cos2": None}
    return {"length_mm": float(weight[pick].sum()), "cos2": float(np.average(c2[pick], weights=weight[pick]))}


def directions(net: nl.Net, centre: tuple[float, float] = (0.0, 0.0), zone_distance=None) -> dict:
    """Direction of the capillaries of each bed (by calibre) in the field proper.

    - to the radius from the foveal centre, in rings of distance from the centre and, if a function
      zone_distance(x, y) -> um from the edge of the avascular zone is given, in bands from that edge;
    - to the way from the nearest drawn artery to the nearest drawn vein (both within 0.3 mm, the
      piece between them), all drawn vessels and those of 15 um and more;
    - to the axis of the nearest drawn artery and of the nearest drawn vein, in bands of distance
      from the wall.
    """
    cx, cy = net.centre
    half = net.side / 2
    seg = np.flatnonzero(~net.tree & (net.diameter_um < 10.0))
    xa, ya, xb, yb = net.x[net.a[seg]], net.y[net.a[seg]], net.x[net.b[seg]], net.y[net.b[seg]]
    ux, uy, ok = _unit(xb - xa, yb - ya)
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    inside = ok & (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    seg, ux, uy, mx, my = seg[inside], ux[inside], uy[inside], mx[inside], my[inside]
    weight = net.length2[seg]
    bed = net.bed[seg]
    out: dict = {}
    # --- to the radius
    rx, ry, okr = _unit(mx - centre[0], my - centre[1])
    c2 = (ux * rx + uy * ry) ** 2
    r_um = 1000 * np.hypot(mx - centre[0], my - centre[1])
    rings = [(300, 500), (500, 800), (800, 1200), (1200, 1500), (500, 1400)]
    out["cos2_to_the_radius_by_distance_from_the_centre_um"] = {
        nl.BEDS[b]: {f"{lo}-{hi}": _mean_c2(c2, weight, okr & (bed == b) & (r_um >= lo) & (r_um < hi)) for lo, hi in rings} for b in (0, 1, 2, 3)
    }
    if zone_distance is not None:
        d = zone_distance(mx, my)
        bands = [(0, 10), (10, 45), (45, 100), (100, 200), (200, 300), (30, 300)]
        out["cos2_to_the_radius_by_distance_from_the_zone_edge_um"] = {
            nl.BEDS[b]: {f"{lo}-{hi}": _mean_c2(c2, weight, okr & (bed == b) & (d > lo) & (d <= hi)) for lo, hi in bands} for b in (1, 2, 3)
        }
    # --- to drawn arteries and veins
    tree_mask = net.tree
    p = nl.pieces(net, tree_mask, step=0.004)
    t_seg = p.seg
    tx, ty, _ = _unit(net.x[net.b[t_seg]] - net.x[net.a[t_seg]], net.y[net.b[t_seg]] - net.y[net.a[t_seg]])
    t_radius, t_kind, t_diam = net.radius[t_seg], net.kind[t_seg], net.diameter_um[t_seg]
    pts = np.column_stack([mx, my])
    for label, least in (("all drawn vessels", 0.0), ("drawn vessels of 15 um and more", 15.0)):
        found = {}
        for kind, name in ((1, "artery"), (2, "vein")):
            pick = (t_kind == kind) & (t_diam >= least)
            if not pick.any():
                continue
            tree = cKDTree(np.column_stack([p.x[pick], p.y[pick]]))
            dist, j = tree.query(pts, distance_upper_bound=0.5)
            good = np.isfinite(dist)
            j = np.minimum(j, pick.sum() - 1)
            found[name] = dict(
                good=good,
                x=p.x[pick][j],
                y=p.y[pick][j],
                tx=tx[pick][j],
                ty=ty[pick][j],
                wall=np.where(good, dist - t_radius[pick][j], np.inf),
                dist=dist,
            )
        row: dict = {}
        if "artery" in found and "vein" in found:
            A, V = found["artery"], found["vein"]
            wx, wy, okw = _unit(V["x"] - A["x"], V["y"] - A["y"])
            gap = np.hypot(V["x"] - A["x"], V["y"] - A["y"])
            along = (mx - A["x"]) * wx + (my - A["y"]) * wy
            between = A["good"] & V["good"] & okw & (A["dist"] <= 0.3) & (V["dist"] <= 0.3) & (along > 0) & (along < gap)
            c2w = (ux * wx + uy * wy) ** 2
            row["cos2_to_the_way_from_artery_to_vein"] = {nl.BEDS[b]: _mean_c2(c2w, weight, between & (bed == b)) | {"share_of_bed_length_that_lies_between_such_a_pair": float(weight[between & (bed == b)].sum() / max(weight[bed == b].sum(), 1e-12))} for b in (1, 2, 3)}
            # the same where the gap between the two is short (a capillary's own pair): 60 to 250 um
            near_pair = between & (gap >= 0.06) & (gap <= 0.25)
            row["cos2_to_the_way_from_artery_to_vein_gap_60_to_250um"] = {nl.BEDS[b]: _mean_c2(c2w, weight, near_pair & (bed == b)) for b in (1, 2, 3)}
        bands = [(0, 30), (30, 60), (60, 120), (120, 250)]
        for name, F in found.items():
            c2t = (ux * F["tx"] + uy * F["ty"]) ** 2
            wall_um = 1000 * F["wall"]
            row[f"cos2_to_the_axis_of_the_nearest_{name}_by_distance_from_its_wall_um"] = {
                nl.BEDS[b]: {f"{lo}-{hi}": _mean_c2(c2t, weight, F["good"] & (bed == b) & (wall_um > lo) & (wall_um <= hi)) for lo, hi in bands} for b in (1, 2, 3)
            }
        out[label] = row
    return out


def local_order(net: nl.Net, strand_of_segment: np.ndarray | None = None, centre: tuple[float, float] = (0.0, 0.0), beyond: float = 0.5) -> dict:
    """Do the capillaries of a bed run in rows? Two numbers per bed, in the field proper farther than
    `beyond` from the foveal centre.

    - alignment in blocks: in square blocks of 150 and of 300 um (at absolute coordinates) the
      length of the vector sum of (cos 2 theta, sin 2 theta) over the capillary pieces, weighted by
      length, over their length: 1 when all run one way, near 0 without order (a block holds a
      limited number of vessels, so the number has a floor that depends on how long a vessel is:
      it is given beside the number, as the value for the same pieces with the directions of whole
      vessels turned at random);
    - neighbours side by side: for pairs of pieces of two different vessels between junctions that
      lie 20 to 60 um apart, side by side (the line between them is within 45 degrees of the normal
      of the first), the mean of cos 2 (theta_1 - theta_2): 1 for parallel rows, 0 without order,
      negative when neighbours tend to stand across each other.
    """
    cx, cy = net.centre
    half = net.side / 2
    seg = np.flatnonzero(~net.tree & (net.diameter_um < 10.0) & (net.length2 > 1e-7))
    xa, ya, xb, yb = net.x[net.a[seg]], net.y[net.a[seg]], net.x[net.b[seg]], net.y[net.b[seg]]
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    keep = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half) & (np.hypot(mx - centre[0], my - centre[1]) >= beyond)
    seg, mx, my = seg[keep], mx[keep], my[keep]
    theta = np.arctan2(yb[keep] - ya[keep], xb[keep] - xa[keep])
    weight = net.length2[seg]
    bed = net.bed[seg]
    strand = strand_of_segment[seg] if strand_of_segment is not None else np.arange(len(seg))
    rng = np.random.default_rng(12345)  # only for the floor: a random turn per vessel
    out: dict = {}
    for b in (0, 1, 2, 3):
        m = bed == b
        if m.sum() < 50:
            continue
        row: dict = {}
        for block in (0.15, 0.3):
            bi = np.floor(mx[m] / block).astype(np.int64)
            bj = np.floor(my[m] / block).astype(np.int64)
            key = (bi - bi.min()) * 100000 + (bj - bj.min())
            _, index = np.unique(key, return_inverse=True)
            count = index.max() + 1

            def align(angles: np.ndarray) -> float:
                c = np.bincount(index, weight[m] * np.cos(2 * angles), count)
                s_ = np.bincount(index, weight[m] * np.sin(2 * angles), count)
                w_ = np.bincount(index, weight[m], count)
                full = w_ >= 0.5 * np.median(w_)  # blocks cut by the field or the fovea do not count
                return float(np.average(np.hypot(c, s_)[full] / w_[full], weights=w_[full]))

            turn = rng.uniform(0, np.pi, int(strand[m].max()) + 2)[strand[m]]
            row[f"alignment_in_blocks_of_{int(1000 * block)}um"] = align(theta[m])
            row[f"alignment_floor_{int(1000 * block)}um (whole vessels turned at random)"] = align(theta[m] + turn)
        # neighbours side by side
        pts = np.column_stack([mx[m], my[m]])
        pairs = cKDTree(pts).query_pairs(0.06, output_type="ndarray")
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            dx, dy = pts[j, 0] - pts[i, 0], pts[j, 1] - pts[i, 1]
            dist = np.hypot(dx, dy)
            th_i, th_j = theta[m][i], theta[m][j]
            across = np.abs(-np.sin(th_i) * dx + np.cos(th_i) * dy) / np.maximum(dist, 1e-12)
            use = (strand[m][i] != strand[m][j]) & (dist >= 0.02) & (across >= np.cos(np.pi / 4))
            wt = weight[m][i] * weight[m][j]
            if use.any():
                row["neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)"] = float(np.average(np.cos(2 * (th_i - th_j))[use], weights=wt[use]))
                near = use & (dist < 0.04)
                row["neighbours_side_by_side_20_to_40um"] = float(np.average(np.cos(2 * (th_i - th_j))[near], weights=wt[near])) if near.any() else None
                row["pairs"] = int(use.sum())
        out[nl.BEDS[b]] = row
    return out
