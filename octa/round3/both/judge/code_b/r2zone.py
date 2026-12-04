"""Round 2: the avascular zone and the ring of capillaries round it.

The zone is round 1's (fovea.py): the vessel-free region that holds the foveal centre when the
centrelines of the chosen vessels are projected, on a raster of 1 um. New here, about the ring:

- ring pieces: the pieces of vessel within RING_TOUCH (4 um) of the zone;
- closed by junctions: the segments that hold ring pieces, taken as a graph of their own, must
  still enclose the foveal centre when only the largest connected part of that graph is drawn. If
  they do not, the zone of the projection is closed only by vessels that cross without joining;
- sides: the vessels between junctions that lie on the ring (at least half of their length is ring
  pieces): how many, how long; a real ring is described as a polygon of a few longer segments;
- spokes: junctions on the ring at which a vessel leaves it outward, per mm of ring;
- corners: the outline of the zone smoothed to 10 um and simplified to a polygon whose sides
  deviate at most 8 um from it: number of corners, lengths of the sides;
- lumen along the ring: mean and spread over its sides;
- what lies behind the ring: superficial capillary length per area and direction (cos^2 to the
  radius from the centroid of the zone) in bands from the edge. A second ring concentric with the
  first shows as a band at 20 to 80 um in which capillaries run round the zone (cos^2 well below
  0.5); loops that touch the ring: their number, area and length over width;
- free ends near the ring: nodes with one segment within 150 um of the edge (blind capillaries).
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse import csgraph
from skimage import measure as skm

import fovea as fv
import netlib as nl
import r2graph as rg

RING_TOUCH = 0.004  # mm
BANDS = [(0, 45), (0, 100), (0, 200), (45, 100), (100, 200), (200, 400), (400, 600), (600, 800), (800, 1000)]
RINGS = [(300, 400), (400, 800), (300, 800), (0, 500), (0, 750), (500, 1000), (1000, 1400), (500, 1400)]


def _raster_index(x: np.ndarray, y: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    i = np.floor((x + fv.HALF) / fv.PX).astype(int)
    j = np.floor((y + fv.HALF) / fv.PX).astype(int)
    ok = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    return np.clip(i, 0, n - 1), np.clip(j, 0, n - 1), ok


def zone_distance_function(region: np.ndarray):
    """(x, y) -> um from the edge of the zone, 0 inside it; inf outside the raster."""
    distance = ndimage.distance_transform_edt(~region) * fv.PX * 1000
    n = region.shape[0]

    def f(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        i, j, ok = _raster_index(x, y, n)
        return np.where(ok, distance[j, i], np.inf)

    return f


def polygon_corners(region: np.ndarray, tolerance_um: float = 8.0, sigma_um: float = 10.0) -> dict:
    smooth = ndimage.gaussian_filter(region.astype(float), sigma_um / 1000 / fv.PX)
    contours = skm.find_contours(smooth, 0.5)
    if not contours:
        return {}
    contour = max(contours, key=len)
    poly = skm.approximate_polygon(contour, tolerance_um / 1000 / fv.PX)
    if len(poly) > 1 and np.allclose(poly[0], poly[-1]):
        poly = poly[:-1]
    sides = np.hypot(*(np.roll(poly, -1, axis=0) - poly).T) * fv.PX * 1000
    v1 = poly - np.roll(poly, 1, axis=0)
    v2 = np.roll(poly, -1, axis=0) - poly
    turn = np.degrees(np.abs(np.arctan2(v1[:, 0] * v2[:, 1] - v1[:, 1] * v2[:, 0], (v1 * v2).sum(axis=1))))
    return {
        "corners": int(len(poly)),
        "corners_that_turn_more_than_30deg": int((turn > 30).sum()),
        "side_um_mean": float(sides.mean()),
        "side_um_median": float(np.median(sides)),
        "side_um_longest": float(sides.max()),
        "sides_longer_than_150um": int((sides > 150).sum()),
        "turn_deg_mean": float(turn.mean()),
    }



def ring_block(net: nl.Net, region: np.ndarray, chosen: np.ndarray, p: nl.Pieces, st: rg.Strands) -> dict:
    """The ring round a zone: the pieces of the chosen segments within RING_TOUCH of the region."""
    n = region.shape[0]
    d_out = ndimage.distance_transform_edt(~region) * fv.PX
    i, j, ok = _raster_index(p.x, p.y, n)
    d_piece = np.where(ok & chosen[p.seg], d_out[j, i], np.inf)
    on_ring = d_piece <= RING_TOUCH
    ring_len = float(p.len2[on_ring].sum())
    seg_ring_len = np.bincount(p.seg[on_ring], p.len2[on_ring], net.n_segments)
    seg_is_ring = (seg_ring_len >= 0.5 * np.maximum(net.length2, 1e-9)) & (seg_ring_len > 0)
    roles = net.meta.get("roles") or []
    contour = fv.outline_measures(region, 2.0)
    ring: dict = {
        "length_mm": ring_len,
        "perimeter_of_the_zone_outline_2um_mm": contour.get("perimeter_mm"),
        "share_by_bed": {nl.BEDS[b]: float(p.len2[on_ring & (net.bed[p.seg] == b)].sum() / max(ring_len, 1e-12)) for b in range(5)},
        "share_by_role": {(roles[int(role)] if 0 <= int(role) < len(roles) else str(int(role))): float(p.len2[on_ring & (net.role[p.seg] == role)].sum() / max(ring_len, 1e-12)) for role in np.unique(net.role[p.seg][on_ring])},
        "share_drawn_vessels": float(p.len2[on_ring & net.tree[p.seg]].sum() / max(ring_len, 1e-12)),
        "lumen_um": nl.weighted_stats(net.diameter_um[p.seg][on_ring], p.len2[on_ring]),
        "depth_um": {key: 1000 * v for key, v in nl.weighted_stats(p.depth[on_ring], p.len2[on_ring]).items()},
    }
    idx = np.flatnonzero(seg_is_ring)
    if len(idx) == 0:
        return ring
    # closed by junctions: draw only the largest connected part of the ring segments
    graph = sparse.coo_matrix((np.ones(len(idx), np.int8), (net.a[idx], net.b[idx])), shape=(net.n_nodes, net.n_nodes))
    labels = csgraph.connected_components(graph, directed=False)[1]
    comp = labels[net.a[idx]]
    sizes = np.bincount(comp, net.length2[idx])
    largest = int(np.argmax(sizes))
    part = np.zeros(net.n_segments, bool)
    part[idx[comp == largest]] = True
    reg_part, info_part = fv.zone_region(net, part)
    ring["connected_parts_of_the_ring_segments"] = int((sizes > 0).sum())
    ring["share_of_ring_length_in_the_largest_connected_part"] = float(sizes[largest] / sizes.sum())
    ring["closed_by_junctions (the largest connected part alone encloses the centre)"] = bool(info_part.get("closed"))
    if reg_part is not None:
        ring["area_enclosed_by_that_part_over_zone_area"] = float(reg_part.sum() / region.sum())
    # the same test on wider bands: all chosen vessels that lie (half of their length or more) within 30 and
    # within 60 um of the zone. A ring whose arcs are joined only by a detour behind it is closed there.
    for band in (0.030, 0.060):
        band_len = np.bincount(p.seg[d_piece <= band], p.len2[d_piece <= band], net.n_segments)
        in_band = (band_len >= 0.5 * np.maximum(net.length2, 1e-9)) & (band_len > 0)
        bidx = np.flatnonzero(in_band)
        bgraph = sparse.coo_matrix((np.ones(len(bidx), np.int8), (net.a[bidx], net.b[bidx])), shape=(net.n_nodes, net.n_nodes))
        blabels = csgraph.connected_components(bgraph, directed=False)[1]
        bcomp = blabels[net.a[bidx]]
        bsizes = np.bincount(bcomp, net.length2[bidx])
        bpart = np.zeros(net.n_segments, bool)
        bpart[bidx[bcomp == int(np.argmax(bsizes))]] = True
        _, binfo = fv.zone_region(net, bpart)
        ring[f"closed_by_junctions_within_{int(1000 * band)}um_of_the_zone"] = bool(binfo.get("closed"))
    rows = st.row_of_segment[idx]
    has_row = rows >= 0
    strand_ring_len = np.bincount(rows[has_row], net.length2[idx][has_row], len(st.ids))
    side = (strand_ring_len >= 0.5 * np.maximum(st.len2, 1e-9)) & (strand_ring_len > 0)
    sides_um = 1000 * st.len2[side]
    if side.any():
        mean_lumen = float(np.average(st.lumen_um[side], weights=st.len2[side]))
        straight = st.whole[side] & ~st.loop[side] & (st.chord2[side] > 0.005)
        ring["sides (vessels between junctions on the ring)"] = {
            "count": int(side.sum()),
            "length_um": rg.stats(sides_um),
            "longest_um": float(sides_um.max()),
            "longer_than_100um": int((sides_um > 100).sum()),
            "shorter_than_30um": int((sides_um < 30).sum()),
            "lumen_um_mean": mean_lumen,
            "lumen_um_sd_over_sides": float(np.sqrt(np.average((st.lumen_um[side] - mean_lumen) ** 2, weights=st.len2[side]))),
            "length_over_chord_mean": float((st.len2[side][straight] / st.chord2[side][straight]).mean()) if straight.any() else None,
        }
    # spokes: junctions of ring segments at which a segment that is no ring segment hangs
    ring_nodes = np.zeros(net.n_nodes, bool)
    ring_nodes[net.a[idx]] = True
    ring_nodes[net.b[idx]] = True
    degree = net.degree()
    not_ring = ~seg_is_ring
    outward = np.bincount(np.concatenate([net.a[not_ring], net.b[not_ring]]), minlength=net.n_nodes)
    spokes = ring_nodes & (outward > 0) & (degree >= 3)
    ring["spokes (junctions of the ring where a vessel leaves it)"] = {"count": int(spokes.sum()), "per_mm_of_ring": float(spokes.sum() / max(ring_len, 1e-9)), "mean_distance_between_them_um": float(1000 * ring_len / max(spokes.sum(), 1))}
    ring["junctions_of_four_or_more_on_the_ring"] = int((ring_nodes & (degree >= 4)).sum())
    ring["outline_as_a_polygon (8 um tolerance)"] = polygon_corners(region)
    free = np.flatnonzero(degree == 1)
    fi, fj, fok = _raster_index(net.x[free], net.y[free], n)
    d_free = np.where(fok, d_out[fj, fi], np.inf)
    ring["free_ends_within_150um_of_the_edge"] = int((d_free <= 0.150).sum())
    ring["free_ends_inside_the_zone"] = int((d_free <= 0).sum())
    return ring

def measure(net: nl.Net, st: rg.Strands | None = None) -> dict:
    out: dict = {}
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = nl.in_box(mx, my, (0.0, 0.0), 2 * fv.HALF + 0.9)
    region, info = fv.zone_region(net, near)
    out["zone_all_vessels"] = info
    if region is None:
        region20, info20 = fv.zone_region(net, near, gap=0.02)
        out["zone_all_vessels_gaps_under_20um_closed"] = info20 | (fv.zone_measures(region20) if region20 is not None else {})
        return out
    out["zone_all_vessels"] |= fv.zone_measures(region)
    n = region.shape[0]
    centroid = out["zone_all_vessels"]["centroid_mm"]
    p = nl.pieces(net, near)
    r = np.hypot(p.x, p.y)
    k = int(np.argmin(r))
    out["nearest_vessel_to_foveal_centre"] = {"distance_um": float(1000 * r[k]), "bed": int(net.bed[p.seg[k]]), "role": int(net.role[p.seg[k]]), "lumen_um": float(net.diameter_um[p.seg[k]]), "drawn_vessel": bool(net.tree[p.seg[k]])}
    # ------------------------------------------------------------------ zones of the single beds
    by_bed = {}
    regions_by_bed = {}
    for name, chosen in {
        "superficial (beds 0 and 1 with the drawn vessels)": near & np.isin(net.bed, (0, 1)),
        "superficial bed alone (label 1, not drawn)": near & (net.bed == 1) & ~net.tree,
        "intermediate": near & (net.bed == 2),
        "deep": near & (net.bed == 3),
    }.items():
        reg, inf = fv.zone_region(net, chosen)
        row = dict(inf)
        if reg is None:
            reg, inf20 = fv.zone_region(net, chosen, gap=0.02)
            row["closed_when_gaps_under_20um_are_closed"] = bool(inf20.get("closed"))
        if reg is not None:
            m = fv.zone_measures(reg)
            row |= {key: m[key] for key in ("area_mm2", "effective_diameter_um", "largest_inscribed_circle_um", "axis_ratio")}
            row["acircularity_10um"] = m["outline_10um"].get("acircularity")
            regions_by_bed[name] = reg
        by_bed[name] = row
    out["zones_by_bed"] = by_bed
    # ------------------------------------------------------------------ the ring
    st = st or rg.strand_table(net, __import__("wiring").read(net))
    d_out = ndimage.distance_transform_edt(~region) * fv.PX
    i, j, ok = _raster_index(p.x, p.y, n)
    out["ring_of_the_projection_of_all_vessels"] = ring_block(net, region, near, p, st)
    superficial = near & np.isin(net.bed, (0, 1))
    region_s = regions_by_bed.get("superficial (beds 0 and 1 with the drawn vessels)")
    if region_s is not None:
        out["ring_of_the_superficial_slab (beds 0, 1 and drawn vessels)"] = ring_block(net, region_s, superficial, p, st)
    ring_len = out["ring_of_the_projection_of_all_vessels"]["length_mm"]
    # ------------------------------------------------------------------ behind the ring
    cap = net.capillary[p.seg]
    bed = net.bed[p.seg]
    weights = {
        "all_vessels": p.len2,
        "capillaries_all_beds": np.where(cap, p.len2, 0.0),
        "drawn_vessels": np.where(net.tree[p.seg], p.len2, 0.0),
    } | {f"capillaries_{nl.BEDS[b]}": np.where(cap & (bed == b), p.len2, 0.0) for b in range(5)}
    weights["capillaries_superficial_and_intermediate"] = np.where(cap & np.isin(bed, (1, 2)), p.len2, 0.0)
    out["bands_from_the_outline"] = fv.band_density(net, region, p, weights, BANDS)
    out["rings_about_the_centre"] = fv.annulus_density(p, weights, RINGS)
    # first 200 um outside the outline over the plateau at 400 to 1000 um from the outline (Rosen 2019: rings from the margin)
    b = out["bands_from_the_outline"]
    plateau_area = sum(b[k]["area_mm2"] for k in ("400-600um", "600-800um", "800-1000um"))
    for key in ("capillaries_superficial_and_intermediate", "capillaries_superficial", "capillaries_all_beds"):
        plateau = sum(b[k][key] * b[k]["area_mm2"] for k in ("400-600um", "600-800um", "800-1000um")) / plateau_area
        out[f"first_200um_over_plateau ({key})"] = float(b["0-200um"][key] / plateau) if plateau > 0 else None
    # edge to 500 and 750 um from the centre (Popovic 2011)
    yy, xx = np.mgrid[0:n, 0:n]
    rr = np.hypot((xx + 0.5) * fv.PX - fv.HALF, (yy + 0.5) * fv.PX - fv.HALF)
    piece_in_zone = np.zeros(len(p.x), bool)
    piece_in_zone[ok] = region[j[ok], i[ok]]
    edge = {}
    for limit in (0.5, 0.75):
        area = ((rr < limit) & ~region).sum() * fv.PX**2
        pick = (r < limit) & ~piece_in_zone
        edge[f"edge_to_{int(1000 * limit)}um"] = {"area_mm2": float(area)} | {name: float(wt[pick].sum() / area) for name, wt in weights.items()}
    out["from_the_outline_to_a_radius"] = edge
    del rr, yy, xx
    # direction of the superficial capillaries in bands from the edge, to the radius from the centroid
    seg = np.flatnonzero(near & ~net.tree & (net.diameter_um < 10) & (net.bed == 1))
    xa, ya, xb, yb = net.x[net.a[seg]], net.y[net.a[seg]], net.x[net.b[seg]], net.y[net.b[seg]]
    length = np.hypot(xb - xa, yb - ya)
    good = length > 1e-7
    sx, sy = (xa + xb) / 2, (ya + yb) / 2
    si, sj, sok = _raster_index(sx, sy, n)
    d_seg = np.where(sok, 1000 * d_out[sj, si], np.inf)
    rx, ry = sx - centroid[0], sy - centroid[1]
    rn = np.maximum(np.hypot(rx, ry), 1e-9)
    c2 = ((xb - xa) * rx + (yb - ya) * ry) ** 2 / np.maximum(length, 1e-12) ** 2 / rn**2
    bands = [(0, 10), (10, 30), (30, 60), (60, 100), (100, 150), (150, 200), (200, 300)]
    out["superficial_capillaries_cos2_to_the_radius_in_bands_from_the_edge_um"] = {
        f"{lo}-{hi}": {"length_mm": float(length[good & (d_seg > lo) & (d_seg <= hi)].sum()), "cos2": float(np.average(c2[good & (d_seg > lo) & (d_seg <= hi)], weights=length[good & (d_seg > lo) & (d_seg <= hi)])) if (good & (d_seg > lo) & (d_seg <= hi)).any() else None}
        for lo, hi in bands
    }
    # loops that touch the ring: faces of the superficial projection (beds 0, 1 and drawn) next to the zone
    chosen = near & np.isin(net.bed, (0, 1))
    box = (-fv.HALF, -fv.HALF, fv.HALF, fv.HALF)
    lines = nl.raster(net, chosen, box, fv.PX, half_width=0.75 * fv.PX)
    labels, count = ndimage.label(~lines)
    zone_s = regions_by_bed.get("superficial (beds 0 and 1 with the drawn vessels)")
    if zone_s is not None and count:
        zone_label = int(np.bincount(labels[zone_s]).argmax())
        grown = ndimage.binary_dilation(labels == zone_label, iterations=4)
        touching = np.unique(labels[grown])
        touching = touching[(touching != 0) & (touching != zone_label)]
        border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
        touching = touching[~np.isin(touching, border)]
        if len(touching):
            keep = np.isin(labels, touching)
            relabel = np.where(keep, labels, 0)
            props = skm.regionprops(relabel)
            area = np.array([q.area for q in props], float) * (fv.PX * 1e3) ** 2
            elong = np.array([q.axis_major_length / max(q.axis_minor_length, 1e-9) for q in props])
            # is the long axis along the ring (across the radius)?
            theta = np.pi / 2 - np.array([q.orientation for q in props])
            cxp = box[0] + (np.array([q.centroid[1] for q in props]) + 0.5) * fv.PX - centroid[0]
            cyp = box[1] + (np.array([q.centroid[0] for q in props]) + 0.5) * fv.PX - centroid[1]
            c2l = np.cos(theta - np.arctan2(cyp, cxp)) ** 2
            real = area >= 100
            out["loops_that_touch_the_ring (superficial slab, wall-less centrelines)"] = {
                "count": int(real.sum()),
                "area_um2_mean": float(area[real].mean()) if real.any() else None,
                "area_um2_median": float(np.median(area[real])) if real.any() else None,
                "length_over_width_median": float(np.median(elong[real])) if real.any() else None,
                "share_with_the_long_axis_along_the_ring (cos2 to the radius below 0.25)": float((c2l[real] < 0.25).mean()) if real.any() else None,
                "per_mm_of_ring": float(real.sum() / max(ring_len, 1e-9)),
            }
    # ------------------------------------------------------------------ the outline that the design declares
    polygon = fv.polygon_from_meta(net.meta)
    if polygon is not None:
        inside = fv.points_in_polygon(p.x, p.y, polygon)
        depth_in = np.zeros(len(p.x))
        depth_in[inside] = fv.distance_inside_polygon(p.x[inside], p.y[inside], polygon)
        deep = inside & (depth_in > 0.003)
        declared_area = fv.polygon_area(polygon)
        out["declared_outline"] = {
            "area_mm2": declared_area,
            "measured_over_declared_area": float(out["zone_all_vessels"]["area_mm2"] / declared_area),
            "vessel_length_more_than_3um_inside_mm": float(p.len2[deep].sum()),
            "deepest_vessel_inside_um": float(1000 * depth_in.max()),
            "by_bed_more_than_3um_inside_mm": {nl.BEDS[b]: float(p.len2[deep & (bed == b)].sum()) for b in range(5)},
            "drawn_vessel_length_more_than_3um_inside_mm": float(p.len2[deep & net.tree[p.seg]].sum()),
        }
    out["_region"] = region  # for the caller (directions by distance from the edge); removed before saving
    return out
