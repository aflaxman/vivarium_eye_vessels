"""One field of one eye: the drawn vessels with depth, the units, the four beds.

The drawn vessels, their depth and crossings, the units and their vessels between the beds, the
layer model, the outline of the avascular zone and the bed of the nerve fibre layer are those of
the prototype "units" of round 1. The superficial, the intermediate and the deep bed are laid as
strands (strands.py) between the structures of the units.
"""

from __future__ import annotations

import math
import time
from typing import Any

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from scipy.special import ndtri

import layers as L
import strands as S
import tissue as T
from beds import (
    A1, ARTERY, BORDER, BRIDGE, CAPILLARY, COLLECTING, CONNECTING, DEEP, DOWN, INTERMEDIATE, MESH, NFL_BED, PARAMS,
    RING, RPC, STEP, STREAMS, SUPERFICIAL, TREE, UP, V1, VEIN, Net, _hash01, _piecewise, _smoothstep, arms, deep_stems,
    fibre_direction, free_zone, icp_density,
)
from plan import eye_plan


def outline(eye: dict[str, Any], seed: int, extra_um: float, spacing: float, wobble: float) -> np.ndarray:
    """Points (k, 2) of the closed line on which the inner retina has the critical thickness
    of the eye plus ``extra_um``, the thickness varying a little from place to place."""
    capped = extra_um <= 0.0  # only the avascular zone itself is held inside the zone that growth kept free
    smooth = L.zone_radius(np.linspace(0, 2 * np.pi, 73)[:-1], eye, eye["t_crit"] + extra_um, capped)
    count = max(12, int(round(2 * np.pi * smooth.mean() / spacing)))
    theta = 2 * np.pi * (np.arange(count) + eye["outline_phase"]) / count
    radius = L.zone_radius(theta, eye, eye["t_crit"] + extra_um, capped)
    noise = T.Noise(seed, STREAMS["ring"], (0.10, 0.40))
    local = (eye["t_crit"] + extra_um) * (1.0 + wobble * noise(radius * np.cos(theta), radius * np.sin(theta)))
    radius = L.zone_radius(theta, eye, local, capped)
    return np.column_stack([radius * np.cos(theta), radius * np.sin(theta)])


class Outline:
    """A closed outline that is star-shaped about the fovea, prepared for asking what lies inside."""

    def __init__(self, polygon: np.ndarray):
        self.points = polygon
        angle = np.arctan2(polygon[:, 1], polygon[:, 0])
        order = np.argsort(angle)
        a, r = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
        self.a = np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi]
        self.r = np.r_[r[-1], r, r[0]]

    def inside(self, points: np.ndarray, margin: float = 0.0) -> np.ndarray:
        """Whether points lie inside the outline grown by ``margin``."""
        return np.hypot(points[:, 0], points[:, 1]) < np.interp(np.arctan2(points[:, 1], points[:, 0]), self.a, self.r) + margin

    def holds(self, point: np.ndarray, margin: float = 0.0) -> bool:
        return math.hypot(point[0], point[1]) < float(np.interp(math.atan2(point[1], point[0]), self.a, self.r)) + margin


def _inside(points: np.ndarray, outline_: Outline, margin: float = 0.0) -> np.ndarray:
    return outline_.inside(points, margin)


def build(seed: int, centre: tuple[float, float], side: float, margin: float = 0.4, params: dict | None = None) -> dict[str, Any]:
    p = dict(PARAMS, **(params or {}))
    start = time.time()
    clock = {}
    plan = eye_plan(seed)
    eye = plan["traits"]
    key = S.seed_key(seed)
    cx, cy = centre
    half = side / 2 + margin + p["halo"]  # what is built; field and margin are saved
    box = (cx - half, cy - half, cx + half, cy + half)
    lumen = 1e-3 * eye["lumen_um"]
    net = Net()
    disc = np.asarray(eye["disc"])

    def in_box(x, y, pad=0.0):
        return (np.abs(x - cx) <= half + pad) & (np.abs(y - cy) <= half + pad)

    # ---------------------------------------------------------------- drawn vessels (round 1)
    x, y, parent, radius, vtype = plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"]
    near = in_box(x, y, 0.25)
    seg = np.flatnonzero(near & (parent >= 0) & near[np.maximum(parent, 0)])
    originals = np.unique(np.r_[seg, parent[seg]])
    gid = np.full(len(x), -1, np.int64)
    gid[originals] = net.add_nodes(x[originals], y[originals], 0.0, 0.0)
    up = parent[seg]
    seg_len = np.hypot(x[seg] - x[up], y[seg] - y[up])
    pieces = np.maximum(1, np.ceil(seg_len / p["tree_piece"]).astype(int))
    rep = np.repeat(np.arange(len(seg)), pieces - 1)
    first = np.cumsum(pieces - 1) - (pieces - 1)
    t = (np.arange(len(rep)) - first[rep] + 1) / pieces[rep]
    mid = net.add_nodes(x[seg][rep] * (1 - t) + x[up][rep] * t, y[seg][rep] * (1 - t) + y[up][rep] * t, 0.0, 0.0)
    rep2 = np.repeat(np.arange(len(seg)), pieces)
    i = np.arange(len(rep2)) - (np.cumsum(pieces) - pieces)[rep2]
    safe = max(len(mid) - 1, 0)
    mid_or = mid if len(mid) else np.zeros(1, np.int64)
    a = np.where(i == 0, gid[seg][rep2], mid_or[np.clip(first[rep2] + i - 1, 0, safe)])
    b = np.where(i == pieces[rep2] - 1, gid[up][rep2], mid_or[np.clip(first[rep2] + i, 0, safe)])
    net.add_links(a, b, radius[seg][rep2], vtype[seg][rep2], SUPERFICIAL, TREE)
    tree_child = seg[rep2]  # the node of the node table to whose segment each tree link belongs
    tree_nodes = net.count
    tx, ty = np.concatenate(net.x), np.concatenate(net.y)
    t_radius = np.r_[radius[originals], radius[seg][rep]]
    t_type = np.r_[vtype[originals], vtype[seg][rep]]
    t_diam_um = 2e3 * t_radius
    t_lay = L.layers(tx, ty, eye)
    on_disc = np.hypot(tx - disc[0], ty - disc[1]) < eye["disc_radius"]
    seg_place = np.full(len(x), -1, np.int64)
    seg_place[seg] = np.arange(len(seg))

    def nodes_of_segment(child: int) -> np.ndarray:
        """Graph nodes along the drawn segment from ``child`` to its parent (both ends included)."""
        k = seg_place[child]
        if k < 0:
            return np.array([gid[child]], np.int64) if gid[child] >= 0 else np.zeros(0, np.int64)
        return np.r_[gid[child], mid[first[k] : first[k] + pieces[k] - 1], gid[parent[child]]]

    # depth of the drawn vessels
    cover = 1e-3 * p["vessel_cover_um"]
    at_boundary = t_lay["z_nfl_gcl"] + 1e-3 * np.where(t_type == ARTERY, -p["artery_above_um"], p["vein_below_um"])
    riding = t_radius + cover + 0.3 * np.clip(t_lay["nfl"] - 2 * t_radius - cover, 0.0, None)
    large = np.where(on_disc, 1.0, _smoothstep((t_diam_um - 20.0) / 40.0))
    t_depth = np.maximum(t_radius + cover, (1 - large) * at_boundary + large * riding)
    art, ven = np.flatnonzero(t_type == ARTERY), np.flatnonzero(t_type == VEIN)
    art_tree, ven_tree = cKDTree(np.column_stack([tx[art], ty[art]])), cKDTree(np.column_stack([tx[ven], ty[ven]]))
    gap = 1e-3 * p["crossing_gap_um"]
    crossings = _crossings(plan, seg)
    # which vessel is on top where an artery and a vein cross: fixed by the place of the crossing
    nasal = crossings["x"] > disc[0]
    artery_top = _hash01(crossings["x"], crossings["y"], 3.0) < np.where(nasal, p["artery_on_top"][1], p["artery_on_top"][0])
    crossings["artery_on_top"] = artery_top
    # Around a crossing in which the vein is on top (as far as the two vessels are wide) the vein keeps
    # its depth and the artery goes under it; everywhere else a vein goes under the artery that lies
    # over it or closer beside it than their two radii.
    vein_first_v, vein_first_a = np.zeros(len(tx), bool), np.zeros(len(tx), bool)
    if len(crossings["x"]) and (~artery_top).any() and len(art) and len(ven):
        k = np.flatnonzero(~artery_top)
        spots = np.column_stack([crossings["x"][k], crossings["y"][k]])
        reach = 0.02 + 1.5 * (radius[crossings["artery"][k]] + radius[crossings["vein"][k]])
        for flag, members, tree_ in ((vein_first_v, ven, ven_tree), (vein_first_a, art, art_tree)):
            found = tree_.query_ball_point(spots, reach)
            for hits in found:
                flag[members[hits]] = True

    def push(lower, upper, upper_tree, allowed):
        """Lower the vessels ``lower`` under those of ``upper`` that lie over them."""
        d, j = upper_tree.query(np.column_stack([tx[lower], ty[lower]]), k=3, distance_upper_bound=0.3)
        for col in range(3):
            ok = np.isfinite(d[:, col]) & allowed[lower]
            uj = upper[np.minimum(j[:, col], len(upper) - 1)]
            ok &= allowed[uj]
            need = t_radius[uj] + t_radius[lower] + gap
            clear = d[:, col] - (t_radius[uj] + t_radius[lower])
            amount = _smoothstep(1.0 - clear / 0.03) * ok
            t_depth[lower] = np.maximum(t_depth[lower], np.where(amount > 0, t_depth[uj] + need * amount, 0.0))

    if len(art) and len(ven):
        for _ in range(2):
            push(ven, art, art_tree, ~(vein_first_v | vein_first_a))
            push(art, ven, ven_tree, vein_first_v | vein_first_a)
    net.z = [t_depth.copy()]
    clock["drawn"] = time.time() - start

    # ---------------------------------------------------------------- the units of the field (round 1)
    terminals, pattern = plan["terminals"], plan["pattern"]
    site = plan["site"]
    here = np.flatnonzero(in_box(x[terminals], y[terminals], 0.0))
    units = []
    for k in here:
        tip = int(terminals[k])
        twig = [n for n in plan["twigs"][tip] if gid[n] >= 0]
        along = np.r_[0.0, np.cumsum(np.hypot(np.diff(x[twig]), np.diff(y[twig])))] if len(twig) > 1 else np.zeros(1)
        tip_on_disc = np.hypot(x[tip] - disc[0], y[tip] - disc[1]) < 1.02 * eye["disc_radius"]
        kind = pattern[k]
        if tip_on_disc:
            kind = "S"  # on the nerve head there is only the superficial plane
        units.append(dict(index=int(k), tip=tip, vtype=int(vtype[tip]), pattern=kind, flow=float(plan["unit_flow"][k]),
                          twig=twig, along=along, x=float(x[tip]), y=float(y[tip]), on_disc=bool(tip_on_disc),
                          vortex=plan["vortex"][k], weight=float(plan["vortex_weight"][k]),
                          name=int(site[tip]) if site[tip] >= 0 else int(10**9 + k)))  # the tissue site of its tip names a unit
    feeding = [u for u in units if u["vtype"] == ARTERY]
    draining = [u for u in units if u["vtype"] == VEIN]

    # ---------------------------------------------------------------- noise fields and shared helpers
    depth_noise = T.Noise(seed, STREAMS["depth"], (0.06, 0.25), components=3)
    patch_noise = S.Waves(key, STREAMS["patch"], tuple(p["patch"][1:]), components=3)
    meander = S.Waves(key, STREAMS["meander"], tuple(p["meander_lengths"]), components=2)
    swirl_noise = S.Waves(key, STREAMS["swirl"], tuple(p["swirl_lengths"]), components=3)
    wander_noise = S.Waves(key, STREAMS["wander"], tuple(p["wander_lengths"]), components=6)
    loop_noise = S.Waves(key, STREAMS["loops"], tuple(p["ring_bays"][1:]), components=1)
    ring_points = outline(eye, seed, 0.0, p["ring_spacing"], p["ring_wobble"])
    ring = Outline(ring_points)
    icp_edge = Outline(outline(eye, seed, p["icp_from_um"], 0.040, p["ring_wobble"]))
    dcp_edge = Outline(outline(eye, seed, p["dcp_from_um"], 0.042, p["ring_wobble"]))
    fovea_near = (abs(cx) - half < 1.3) and (abs(cy) - half < 1.3)
    big_ven = ven[t_diam_um[ven] >= p["vein_strip_from_um"]]
    pad_box = (box[0] - 0.08, box[1] - 0.08, box[2] + 0.08, box[3] + 0.08)
    density_eye = eye["density"]
    lat = S.Lattice(box)
    lat_x, lat_y = lat.mesh()
    lat_xy = np.column_stack([lat_x.ravel(), lat_y.ravel()])
    lat_r = np.hypot(lat_x, lat_y)
    lat_layers = L.layers(lat_x, lat_y, eye)
    lat_disc = np.hypot(lat_x - disc[0], lat_y - disc[1])

    def on_lattice(noise, component, every=3):
        """A smooth field of the tissue at the nodes of the lattice: worked out at every third node (by absolute
        number, so that it is the same in every field) and filled in between."""
        ci0, cj0 = lat.i0 // every, lat.j0 // every
        ncx = (lat.i0 + lat.nx - 1) // every - ci0 + 2
        ncy = (lat.j0 + lat.ny - 1) // every - cj0 + 2
        gx_, gy_ = np.meshgrid((ci0 + np.arange(ncx)) * every * S.H, (cj0 + np.arange(ncy)) * every * S.H)
        coarse = noise(gx_, gy_, component)
        u = (lat.i0 + np.arange(lat.nx)) / every - ci0
        v = (lat.j0 + np.arange(lat.ny)) / every - cj0
        c0, r0 = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
        fu, fv = (u - c0)[None, :], (v - r0)[:, None]
        top = coarse[r0][:, c0] * (1.0 - fu) + coarse[r0][:, c0 + 1] * fu
        bottom = coarse[r0 + 1][:, c0] * (1.0 - fu) + coarse[r0 + 1][:, c0 + 1] * fu
        return top * (1.0 - fv) + bottom * fv

    def far_from_fovea(px, py):  # 0 on the foveal slope, 1 where its rules no longer apply
        lo_, hi_ = p["foveal_reach"]
        return _smoothstep((np.hypot(px, py) - lo_) / (hi_ - lo_))

    def rise(px, py, name, start_um, lay=None):
        """Share of the length of a bed that exists: it fills in outward from its inner edge."""
        least, span = p["foveal_rise"][name]
        lay = L.layers(px, py, eye) if lay is None else lay
        tau = 1e3 * lay["inner"] - eye["t_crit"] - start_um
        g = least + (1.0 - least) * _smoothstep(tau / span)
        return g + (1.0 - g) * far_from_fovea(px, py)

    def depth_one(lay):  # the single sheet at the edge of the avascular zone: the middle of the INL
        return 0.5 * (lay["z_ipl_inl"] + lay["z_inl_opl"])

    tree_all = cKDTree(np.column_stack([tx, ty])) if len(tx) else None

    # a capillary can pass under a drawn vessel whose lower wall lies above the outer edge of the inner nuclear layer
    passable = (t_depth + t_radius + 0.006) < t_lay["z_inl_opl"]

    def under_vessels(q, z, flag):
        """Depth of the points of the superficial bed from which a capillary passes under a drawn vessel."""
        if not flag.any():
            return z
        d, j = tree_all.query(q[flag], k=4, distance_upper_bound=0.13)
        jj = np.minimum(j, len(tx) - 1)
        need = np.where(np.isfinite(d) & passable[jj], t_depth[jj] + t_radius[jj] + 0.006, 0.0).max(axis=1)
        z = z.copy()
        z[flag] = np.maximum(z[flag], need)
        return z

    def depth_svp(px, py, lay=None):
        lay = L.layers(px, py, eye) if lay is None else lay
        thin, lo_um, hi_um = p["svp_level_thin"]
        usual = thin + (p["svp_level"][0] - thin) * _smoothstep((1e3 * lay["gcl"] - lo_um) / (hi_um - lo_um))
        level = np.clip(usual + p["svp_level"][1] * depth_noise(px, py, 0), 0.1, 1.05)
        sheet = lay["z_nfl_gcl"] + level * lay["gcl"]
        w = np.maximum(_smoothstep((1e3 * lay["inner"] - eye["t_crit"]) / 45.0), far_from_fovea(px, py))
        return (1 - w) * depth_one(lay) + w * sheet

    def depth_icp(px, py, lay=None):
        lay = L.layers(px, py, eye) if lay is None else lay
        z = lay["z_ipl_inl"] + 1e-3 * (1.5 + p["icp_spread_um"] * depth_noise(px, py, 1))
        z = np.clip(z, lay["z_gcl_ipl"] + 0.6 * lay["ipl"], lay["z_ipl_inl"] + 0.45 * lay["inl"])
        w = np.maximum(_smoothstep((1e3 * lay["inner"] - eye["t_crit"] - p["icp_from_um"]) / 30.0), far_from_fovea(px, py))
        return (1 - w) * (depth_one(lay) - 0.002) + w * z

    def depth_dcp(px, py, lay=None):
        lay = L.layers(px, py, eye) if lay is None else lay
        return lay["z_inl_opl"] + 1e-3 * (-1.0 + p["dcp_spread_um"] * depth_noise(px, py, 2))

    # the depth of each bed at the nodes of the lattice; a vessel of the capillary model takes it from there
    depth_lattice = dict(svp=depth_svp(lat_x, lat_y, lat_layers), icp=depth_icp(lat_x, lat_y, lat_layers), dcp=depth_dcp(lat_x, lat_y, lat_layers))

    def bed_depth(name):
        return lambda px, py: lat.interp(depth_lattice[name], px, py)

    def unit01(u, tag):  # a number in [0, 1) for a unit
        return float(S.hash01(key, STREAMS["unit"], u["name"], tag))

    def off(u, tag, reach=0.014):  # a place beside the tip of a unit
        ang = 2 * math.pi * unit01(u, tag)
        return np.array([u["x"] + reach * math.cos(ang), u["y"] + reach * math.sin(ang)])

    def spacing_of(name, label, factor):
        """mm between the strands of a bed at the nodes of the lattice, from the factor on its length per area."""
        patch = np.exp(p["patch"][0] * on_lattice(patch_noise, label - 1) - 0.5 * p["patch"][0] ** 2)
        full = p["strand_gap"][name] / (density_eye * eye["density_bed"][label])
        return full / np.clip(factor * patch, 1.0 / p["widest_gap"], None)

    meander_lattice = (on_lattice(meander, 0), on_lattice(meander, 1))
    chains: list[tuple[np.ndarray, np.ndarray]] = []  # consecutive nodes of every strand, arm and stem
    bed_nodes: dict[str, dict[str, np.ndarray]] = {}
    report: dict[str, dict[str, float]] = {}

    def line_to_net(points, first_id, depth_fn, radii, kind, bed, role, unit, towards_first):
        """A line of a unit (arm, stem) as graph nodes and links. ``first_id``: the node its first
        point is (-1: a new one). Blood runs to its first point (venules) or from it (arterioles)."""
        new = points if first_id < 0 else points[1:]
        ids = net.add_nodes(new[:, 0], new[:, 1], depth_fn(new[:, 0], new[:, 1]), 0.3)
        ids = ids if first_id < 0 else np.r_[first_id, ids]
        chains.append((ids[1:-1], ids[2:]))  # not from its first point: a foot or a hub is a junction as it is
        la, lb = (ids[1:], ids[:-1]) if towards_first else (ids[:-1], ids[1:])
        net.add_links(la, lb, radii, kind, bed, role, unit)
        return ids

    def lay_bed(name, label, price, spacing, depth_fn, drain_xy, drain_ids, drain_extra=None, feed_xy=None, feed_ids=None, feed_extra=None, dip=None, mode=None, glide=None, rim=None,
                also_xy=None, also_ids=None):
        """Lay the strands of one bed between its structures and put them into the graph."""
        began = time.time()
        swirl = np.clip(p["swirl"][name] * on_lattice(swirl_noise, label - 1), -1.0, 1.0)
        wander = (on_lattice(wander_noise, 2 * (label - 1)), on_lattice(wander_noise, 2 * (label - 1) + 1))
        bed = S.Bed(key, STREAMS["strand_" + name], lat, price, spacing, p["strands"][name], swirl, wander, glide, rim).build(drain_xy, drain_extra, feed_xy, feed_extra, mode, also_xy)
        kept = np.flatnonzero(bed.keep)
        if len(kept) == 0:
            bed_nodes[name] = dict(xy=np.zeros((0, 2)), id=np.zeros(0, np.int64), chain=np.zeros(0, bool), lean=np.zeros(0), outer=np.zeros(0, bool), cost=np.zeros(0), name=np.zeros((0, 4), np.int64), seed=np.zeros(0, bool),
                                   edge_id=np.zeros(0, np.int64), edge_xy=np.zeros((0, 2)), edge_name=np.zeros((0, 4), np.int64))
            return bed
        q = bed.xy[kept]
        row, col = lat.node(q[:, 0], q[:, 1])
        wall = lat.interp(bed.wall, q[:, 0], q[:, 1])
        # a strand that runs along a wall is drawn up to it (it was traced a pitch or two away from it)
        nx_, ny_, wn = S._unit(lat.interp(bed.wx, q[:, 0], q[:, 1]), lat.interp(bed.wy, q[:, 0], q[:, 1]))
        near_, far_, most = p["to_wall"]
        shift = np.clip(np.minimum(wall - near_, most * np.clip((far_ - wall) / (far_ - near_ - most), 0.0, 1.0)), 0.0, None) * (wn > 1e-9)
        if rim is not None:
            shift = shift * lat.interp(rim, q[:, 0], q[:, 1])
        q = q - (S.H * shift)[:, None] * np.column_stack([nx_, ny_])
        wall = wall - shift
        # the strands meander: every point is moved by a smooth field fixed in the tissue, less near a wall and near a structure
        d_feed = lat.interp(bed.d_feed, q[:, 0], q[:, 1]) if bed.mode != "ridge" else np.full(len(q), 1.0)
        d_drain = lat.interp(bed.d_drain, q[:, 0], q[:, 1])
        hold = np.clip((wall - 1.0) / 2.5, 0.0, 1.0) * np.clip(np.minimum(d_feed, d_drain) / 0.03, 0.0, 1.0)
        sway = 1e-3 * p["meander_um"][name] * hold
        q = q + sway[:, None] * np.column_stack([lat.interp(meander_lattice[0], q[:, 0], q[:, 1]), lat.interp(meander_lattice[1], q[:, 0], q[:, 1])])
        z = depth_fn(q[:, 0], q[:, 1])
        if dip is not None:
            z = dip(q, z, price[row, col] > 1)
        ids = np.full(len(bed.xy), -1, np.int64)
        ids[kept] = net.add_nodes(q[:, 0], q[:, 1], z, p["waviness"] * np.clip((wall - 1.0) / 2.0, 0.15, 1.0))
        strand = bed.strand
        sname = bed.name[strand[kept]]
        # the lumen of a capillary: one number per strand
        mark = S.hash01(key, STREAMS["lumen"], bed.name[:, 0], bed.name[:, 1], bed.name[:, 2], label)
        wide = 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6))), 0.62, 1.45)
        nxt = (kept[1:] == kept[:-1] + 1) & (strand[kept[1:]] == strand[kept[:-1]])
        la, lb = kept[:-1][nxt], kept[1:][nxt]
        # the terminal ring: the pieces of the superficial bed that run at the wall of the avascular zone (not at the free zone of an artery)
        at_wall = (wall[:-1][nxt] < 2.6) & (wall[1:][nxt] < 2.6)
        if name == "svp" and fovea_near:
            at_ring = at_wall & ring.inside(q[:-1][nxt], 0.09) & ring.inside(q[1:][nxt], 0.09)
        else:
            at_ring = np.zeros(len(la), bool)
        chains.append((ids[la], ids[lb]))
        net.add_links(ids[la], ids[lb], wide[strand[la]], CAPILLARY, label, np.where(at_ring, RING, MESH))
        # ends: tied to a structure, or to another strand
        laid = np.flatnonzero(bed.hi >= bed.lo)
        order = laid[np.lexsort((bed.mark[laid], bed.level[laid]))]
        struct = {"drain": (drain_xy, drain_ids), "feed": (feed_xy, feed_ids)}
        if bed.mode == "weave":
            struct["any"] = (bed.struct_xy["any"], np.r_[drain_ids, feed_ids] if also_ids is None else np.r_[drain_ids, feed_ids, also_ids])
        for side_ in (0, 1):
            which = "any" if bed.mode == "weave" else ("feed" if (bed.mode == "between" and side_ == 0) else "drain")
            sxy, sid = struct[which]
            end = bed.first[order] + (bed.lo[order] if side_ == 0 else bed.hi[order])
            inner = bed.first[order] + (bed.lo[order] + 1 if side_ == 0 else bed.hi[order] - 1)
            before = np.where(bed.hi[order] > bed.lo[order], ids[inner], -1)
            kind_, at_ = bed.end_kind[order, side_], bed.end_at[order, side_]
            # tied to the structure: the nearest of its nodes that no strand of this bed has taken yet
            tied = np.flatnonzero(kind_ == 1)
            target = np.full(len(order), -1, np.int64)
            if len(tied):
                k_near = min(4, len(sxy))
                dist, cand = cKDTree(sxy).query(bed.xy[end[tied]], k=k_near, distance_upper_bound=0.03)
                dist, cand = dist.reshape(len(tied), k_near), cand.reshape(len(tied), k_near)
                taken: set[int] = set()
                for row, k_ in enumerate(tied):
                    pick = int(at_[k_])
                    for c, dd in zip(cand[row], dist[row]):
                        if np.isfinite(dd) and int(sid[c]) not in taken:
                            pick = int(c)
                            break
                    taken.add(int(sid[pick]))
                    target[k_] = sid[pick]
            joined = np.flatnonzero(kind_ == 2)
            target[joined] = ids[at_[joined]]
            ok = target >= 0
            if which == "feed":
                net.add_links(target[ok], ids[end[ok]], wide[order[ok]], CAPILLARY, label, MESH)
            else:
                net.add_links(ids[end[ok]], target[ok], wide[order[ok]], CAPILLARY, label, MESH, -1, before[ok])
        blind = int((bed.end_kind[laid] == 0).sum())
        # ends that leave the bed at its inner edge: they are joined to the bed above (below, where the ties are made)
        leave = [bed.first[laid] + np.where(side_ == 0, bed.lo[laid], bed.hi[laid]) for side_ in (0, 1)]
        leave = np.concatenate([leave[side_][bed.end_kind[laid, side_] == 3] for side_ in (0, 1)])
        leave_name = np.column_stack([bed.name[strand[leave]], bed.within[leave] - bed.seed[strand[leave]]]) if len(leave) else np.zeros((0, 4), np.int64)
        if len(bed.links):
            la, lb = bed.links[:, 0], bed.links[:, 1]
            na = bed.name[strand[la]]
            mark = S.hash01(key, STREAMS["lumen"] + 1, na[:, 0], na[:, 1], na[:, 2], bed.within[la] - bed.seed[strand[la]])
            net.add_links(ids[la], ids[lb], 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6))), 0.62, 1.45), CAPILLARY, label, MESH)
        # what the vessels between the beds and the bed of the nerve fibre layer need to know of this bed
        inner = (bed.within[kept] > bed.lo[strand[kept]] + 1) & (bed.within[kept] < bed.hi[strand[kept]] - 1) & ((bed.within[kept] - bed.seed[strand[kept]]) % 3 == 0)
        lean = (0.5 - lat.interp(bed.height, bed.xy[kept, 0], bed.xy[kept, 1])) if bed.mode != "ridge" else d_drain
        # "chain": the points at the wall of the avascular zone or at the inner edge of a bed (they get more vessels to the bed below, as in round 1)
        chain = (wall < 2.6) & (ring.inside(q, 0.09 if name == "svp" else 0.30) if fovea_near else False)
        bed_nodes[name] = dict(xy=q[inner], id=ids[kept][inner], chain=chain[inner], lean=lean[inner], outer=(d_drain > p["deep_inlets"][1])[inner], cost=d_drain[inner],
                               name=np.column_stack([sname, bed.within[kept] - bed.seed[strand[kept]]])[inner], seed=(bed.within[kept] == bed.seed[strand[kept]])[inner],
                               edge_id=ids[leave], edge_xy=bed.xy[leave].reshape(-1, 2), edge_name=leave_name)
        report[name] = dict(strands=int(len(laid)), by_level=np.bincount(bed.level[laid], minlength=3).tolist(), blind_ends=int(blind), cross_links=int(len(bed.links)),
                            seconds=round(time.time() - began, 2))
        bed.ids = ids
        return bed

    # ---------------------------------------------------------------- superficial bed
    twig_cut = p["twig_cut_um"]

    def twig_nodes(u, reach):
        """Graph nodes of the twig of a unit within ``reach`` (mm along it) of its tip, and how far (mm
        along the twig) each lies from the tip."""
        ids, far = [np.array([gid[u["tip"]]], np.int64)], [np.zeros(1)]
        for n, n_up, s, s_up in zip(u["twig"][:-1], u["twig"][1:], u["along"][:-1], u["along"][1:]):
            if s <= reach:
                piece = nodes_of_segment(n)
                ids.append(piece)
                far.append(np.linspace(s, s_up, len(piece)))
        return np.concatenate(ids), np.concatenate(far)

    def twig_structure(members):
        """Nodes of the twigs of units, each with how much further (mm) it counts than it is: the
        further along a twig towards its tip, the further the blood has come (arteriole) or has to
        go (venule), so that capillaries leave and join a twig at an angle, like the barbs of a feather."""
        ids, extra = [np.zeros(0, np.int64)], [np.zeros(0)]
        for u in members:
            nodes_, far = twig_nodes(u, p["twig_reach"])
            ids.append(nodes_)
            extra.append(p["along"]["twig"] * (far.max() - far))
        ids, extra = np.concatenate(ids), np.concatenate(extra)
        order = np.lexsort((extra, ids))
        ids, extra = ids[order], extra[order]
        first_ = np.r_[True, ids[1:] != ids[:-1]] if len(ids) else np.zeros(0, bool)
        return ids[first_], extra[first_]

    feed_nodes, feed_extra = twig_structure([u for u in feeding if "S" in u["pattern"]])
    drain_nodes, drain_extra = twig_structure([u for u in draining if "S" in u["pattern"]])
    # a place where blood enters and a place where it leaves are kept apart
    if len(feed_nodes) and len(drain_nodes):
        d0 = cKDTree(np.column_stack([tx[drain_nodes], ty[drain_nodes]])).query(np.column_stack([tx[feed_nodes], ty[feed_nodes]]))[0]
        feed_nodes, feed_extra = feed_nodes[d0 > p["apart"]], feed_extra[d0 > p["apart"]]
        if len(feed_nodes):
            d1 = cKDTree(np.column_stack([tx[feed_nodes], ty[feed_nodes]])).query(np.column_stack([tx[drain_nodes], ty[drain_nodes]]))[0]
            drain_nodes, drain_extra = drain_nodes[d1 > p["apart"]], drain_extra[d1 > p["apart"]]
    # A large vessel near the disc rides high in a thick fibre layer and the superficial sheet passes
    # far beneath it: there it leaves no gap in the sheet. ``below`` is how far the sheet lies under
    # the lower wall of each drawn vessel.
    below = depth_svp(tx, ty) - (t_depth + t_radius)
    near_sheet = np.clip(1.0 - (below - p["sheet_reach"][0]) / (p["sheet_reach"][1] - p["sheet_reach"][0]), 0.0, 1.0)
    in_sheet = below < 0.005  # the lumen of the vessel reaches the sheet
    big_ven = big_ven[in_sheet[big_ven]]
    # capillaries enter a larger vein along its course; such a place counts further away than it is
    vein_places = np.setdiff1d(big_ven, drain_nodes)
    svp_drain_ids = np.r_[drain_nodes, vein_places]
    svp_drain_extra = np.r_[drain_extra, np.full(len(vein_places), p["vein_extra"])]
    svp_drain_nodes = drain_nodes  # for the bed of the nerve fibre layer
    spare = vein_places

    svp_price = np.ones(lat.shape, np.int64)
    thick_art = art[(t_diam_um[art] >= twig_cut) & ~np.isin(art, feed_nodes)]
    if len(thick_art):  # the capillary-free zone of an artery
        zone = (t_radius[thick_art] + free_zone(t_diam_um[thick_art], eye, p)) * near_sheet[thick_art]
        d, j = cKDTree(np.column_stack([tx[thick_art], ty[thick_art]])).query(lat_xy, distance_upper_bound=0.15)
        hit = np.isfinite(d)
        # the border of the zone is uneven: along the artery the zone is as wide as the trait says or wider, with a smooth field
        uneven = np.clip(1.0 + p["zone_uneven"] * on_lattice(loop_noise, 0).ravel(), 1.0, 1.8)
        hit[hit] = d[hit] < zone[j[hit]] * uneven[hit]
        svp_price[hit.reshape(lat.shape)] = p["artery_price"]  # 0: a wall. No capillary of this bed lies in the zone or crosses the artery
    structure = np.zeros(len(tx), bool)
    structure[feed_nodes] = True
    structure[svp_drain_ids] = True
    s_twig = np.zeros(len(tx), bool)
    for u in units:
        if "S" in u["pattern"]:
            for n in u["twig"]:
                s_twig[nodes_of_segment(n)] = True
    thin_in_sheet = (t_diam_um < twig_cut) & in_sheet
    # of the twigs of superficial units, what is no structure of the bed (too near a structure of the other kind): a capillary that comes by joins all the same
    svp_also = np.flatnonzero(~structure & s_twig & thin_in_sheet)
    report["thin_drawn_in_sheet"] = dict(pieces=int(thin_in_sheet.sum()), structures=int((thin_in_sheet & structure).sum()), joined_in_passing=int(len(svp_also)),
                                         of_other_units_passed_under=int((thin_in_sheet & ~structure & ~s_twig).sum()))
    structure[svp_also] = True
    others = np.flatnonzero(~structure & thin_in_sheet)
    if len(others):  # thin drawn vessels that this bed does not join
        d, j = cKDTree(np.column_stack([tx[others], ty[others]])).query(lat_xy, distance_upper_bound=0.05)
        hit = np.isfinite(d)
        hit[hit] = d[hit] < t_radius[others][j[hit]] + 0.006
        svp_price[hit.reshape(lat.shape) & (svp_price == 1)] = p["twig_price"]
    svp_price[lat_disc < 0.98 * eye["disc_radius"]] = 0
    if fovea_near:  # the zone, and bays beside it: the outline of the ring is uneven
        in_zone = ring.inside(lat_xy, 0.0).reshape(lat.shape)
        bay = p["ring_bays"][0] * np.clip(on_lattice(loop_noise, 0), 0.0, 2.5)
        svp_price[in_zone | (ndi.distance_transform_edt(~in_zone) * S.H < bay)] = 0
    svp_factor = _piecewise(lat_r, p["svp_fall"]) * rise(lat_x, lat_y, "svp", 0.0, lat_layers)
    svp_bed = lay_bed("svp", SUPERFICIAL, svp_price, spacing_of("svp", SUPERFICIAL, svp_factor), bed_depth("svp"),
                      np.column_stack([tx[svp_drain_ids], ty[svp_drain_ids]]), svp_drain_ids, svp_drain_extra,
                      np.column_stack([tx[feed_nodes], ty[feed_nodes]]), feed_nodes, feed_extra, dip=under_vessels, mode="weave",
                      also_xy=np.column_stack([tx[svp_also], ty[svp_also]]), also_ids=svp_also)
    clock["svp"] = time.time() - start

    # ---------------------------------------------------------------- intermediate and deep bed: the vessels of the units
    def exists(point, edge, extra):
        if math.hypot(point[0] - disc[0], point[1] - disc[1]) < 1.03 * eye["disc_radius"]:
            return False
        return not (fovea_near and edge.holds(point, extra))

    def has_icp(point):
        return exists(point, icp_edge, 0.02) and icp_density(point[0], point[1], p) > 0.04

    a1_r, v1_r, a2_r, a3_r, v2_r, v3_r = (0.5 * lumen * p[k] for k in ("a1", "v1", "a2", "a3", "v2", "v3"))
    for u in draining:  # beyond the edge of the intermediate bed a venule that would drain it drains the deep bed
        if "I" in u["pattern"] and not u["on_disc"] and not has_icp(off(u, 1)) and np.hypot(u["x"], u["y"]) > p["foveal_reach"][1]:
            u["pattern"] = ("S" if "S" in u["pattern"] else "") + "D"
    for u in draining:
        u["icp_drain"] = off(u, 1) if "I" in u["pattern"] and has_icp(off(u, 1)) else None
        deep = "D" in u["pattern"] and exists(np.asarray(u["vortex"]), dcp_edge, 0.03)
        u["foot"] = off(u, 2) if deep and exists(off(u, 2), dcp_edge, 0.0) else None
        if deep and u["foot"] is None:
            u["foot"] = np.asarray(u["vortex"], float)
        u["deep"] = deep
    icp_drains = np.array([u["icp_drain"] for u in draining if u["icp_drain"] is not None]).reshape(-1, 2)
    icp_drain_tree = cKDTree(icp_drains) if len(icp_drains) else None

    icp_drain_xy, icp_drain_ids, icp_feed_xy, icp_feed_ids, icp_drain_extra, icp_feed_extra = [], [], [], [], [], []
    for u in draining:  # the venule of the intermediate bed begins with two short arms
        if u["icp_drain"] is None:
            continue
        origin = np.asarray(u["icp_drain"], float)
        u["icp_node"] = int(net.add_nodes(origin[0], origin[1], bed_depth("icp")(origin[:1], origin[1:]), 0.3)[0])
        icp_drain_xy.append(origin[None, :])
        icp_drain_ids.append(np.array([u["icp_node"]]))
        icp_drain_extra.append(np.zeros(1))
        count, length = p["arms"]["icp_drain"]
        for line in arms(key, u["name"], 1, origin, count, length, p["arm_curl"], None, lambda q_, k_: has_icp(q_)):
            ids = line_to_net(line, u["icp_node"], bed_depth("icp"), v1_r, VEIN, INTERMEDIATE, V1, u["index"], True)
            icp_drain_xy.append(line[1:])
            icp_drain_ids.append(ids[1:])
            icp_drain_extra.append(p["along"]["arm"] * STEP * np.arange(1, len(line)))
    # the arteriole of a feeding pathway goes down beside its tip, on the side away from the nearest venule
    for u in feeding:
        hub = off(u, 6)
        nearest = None
        if icp_drain_tree is not None:
            d, j = icp_drain_tree.query([u["x"], u["y"]])
            if d < 1.5 * p["apart"]:
                nearest = icp_drains[j]
                away = np.array([u["x"], u["y"]]) - nearest
                away = away / max(np.hypot(*away), 1e-6) if d > 1e-6 else np.array([1.0, 0.0])
                hub = np.array([u["x"], u["y"]]) + (p["apart"] - 0.5 * d) * away
        u["hub"] = hub if not u["on_disc"] and has_icp(hub) else None
        if u["hub"] is None:
            continue
        u["hub_node"] = int(net.add_nodes(hub[0], hub[1], bed_depth("icp")(hub[:1], hub[1:]), 0.3)[0])
        icp_feed_xy.append(hub[None, :])
        icp_feed_ids.append(np.array([u["hub_node"]]))
        icp_feed_extra.append(np.zeros(1))
        count, length = p["arms"]["icp_feed"]
        for line in arms(key, u["name"], 2, hub, count, length, p["arm_curl"], nearest, lambda q_, k_: has_icp(q_)):
            ids = line_to_net(line, u["hub_node"], bed_depth("icp"), a1_r, ARTERY, INTERMEDIATE, A1, u["index"], False)
            icp_feed_xy.append(line[1:])
            icp_feed_ids.append(ids[1:])
            icp_feed_extra.append(p["along"]["arm"] * STEP * np.arange(1, len(line)))

    def stacked(parts, width=2):
        return np.vstack(parts) if parts else np.zeros((0, width))

    def soft_edge(price, edge):
        """The inner edge of a bed that has no ring: no strand begins inside the edge, but a strand
        between two structures may cut the corner at a price, so that the border is ragged; further
        in there is no bed at all."""
        inside = _inside(lat_xy, edge, 0.0).reshape(lat.shape)
        price[inside & (price > 0)] = p["edge_price"]
        price[_inside(lat_xy, edge, -p["edge_soft"]).reshape(lat.shape)] = 0
        price[ring.inside(lat_xy, p["edge_ring"]).reshape(lat.shape)] = 0  # and never inside the ring of the superficial bed

    def edge_glide(edge):
        """At its inner edge a bed without a ring has no vessel along the edge: its strands end there."""
        field_ = np.ones(lat.shape)
        if fovea_near:
            field_[(edge.inside(lat_xy, 0.10) | ring.inside(lat_xy, 0.12)).reshape(lat.shape)] = 0.0
        return field_

    icp_price = np.ones(lat.shape, np.int64)
    icp_factor = np.sqrt(icp_density(lat_x, lat_y, p)) * rise(lat_x, lat_y, "icp", p["icp_from_um"], lat_layers)
    icp_price[(lat_disc < 1.0 * eye["disc_radius"]) | (icp_density(lat_x, lat_y, p) <= 0.04)] = 0
    if fovea_near:
        soft_edge(icp_price, icp_edge)
    icp_bed = None
    if icp_drain_xy and icp_feed_xy:
        icp_bed = lay_bed("icp", INTERMEDIATE, icp_price, spacing_of("icp", INTERMEDIATE, icp_factor), bed_depth("icp"),
                          stacked(icp_drain_xy), np.concatenate(icp_drain_ids), np.concatenate(icp_drain_extra),
                          stacked(icp_feed_xy), np.concatenate(icp_feed_ids), np.concatenate(icp_feed_extra), mode="weave", glide=edge_glide(icp_edge), rim=np.zeros(lat.shape))
    clock["icp"] = time.time() - start

    # the lobules of the deep bed: the stems of every collecting venule
    deep_units = [u for u in draining if u["deep"]]
    anchors = np.array([q_ for u in deep_units for q_ in (u["foot"], np.asarray(u["vortex"], float))]).reshape(-1, 2)
    anchor_unit = np.repeat(np.arange(len(deep_units)), 2)
    anchor_tree = cKDTree(anchors) if len(anchors) else None
    dcp_xy, dcp_ids, dcp_extra = [], [], []
    for number, u in enumerate(deep_units):
        foot = np.asarray(u["foot"], float)

        def others(point, number=number):
            d, j = anchor_tree.query(point, k=min(3, len(anchors)))
            d, j = np.atleast_1d(d), np.atleast_1d(j)
            far = d[anchor_unit[j] != number]
            return float(far[0]) if len(far) else np.inf

        u["foot_node"] = int(net.add_nodes(foot[0], foot[1], bed_depth("dcp")(foot[:1], foot[1:]), 0.3)[0])
        dcp_xy.append(foot[None, :])
        dcp_ids.append(np.array([u["foot_node"]]))
        dcp_extra.append(np.zeros(1))
        made: list[np.ndarray] = []
        way: list[np.ndarray] = []  # mm along the stems from the foot to every node
        for line in deep_stems(key, u["name"], foot, np.asarray(u["vortex"], float), others, p, lambda q_: exists(q_, dcp_edge, 0.02)):
            pts = line["points"]
            root = u["foot_node"] if line["parent"] < 0 else int(made[line["parent"]][line["at"]])
            share = np.linspace(0.0, 1.0, len(pts) - 1)  # 0 at the root of the line, 1 at its tip
            # the collecting venule itself rises from the foot (the link upward and the first two pieces here have its lumen);
            # in the plane of the bed its stems are postcapillary venules that thin out to capillaries
            if line["kind"] == "trunk":
                at_foot = np.arange(len(pts) - 1) < 2
                radii, role = np.where(at_foot, v3_r, v2_r + (v1_r - v2_r) * share), np.where(at_foot, COLLECTING, V1)
            elif line["kind"] == "main":
                radii, role = v1_r + (0.58 * lumen - v1_r) * share, V1
            else:
                radii, role = 0.58 * lumen + (0.5 * lumen - 0.58 * lumen) * share, V1
            ids = line_to_net(pts, root, bed_depth("dcp"), radii, VEIN, DEEP, role, u["index"], True)
            made.append(ids)
            way.append((0.0 if line["parent"] < 0 else way[line["parent"]][line["at"]]) + STEP * np.arange(len(pts)))
            dcp_xy.append(pts[1:])
            dcp_ids.append(ids[1:])
            dcp_extra.append(p["along"]["stem"] * way[-1][1:])
    dcp_price = np.ones(lat.shape, np.int64)
    dcp_factor = _piecewise(lat_r, p["dcp_fall"]) * rise(lat_x, lat_y, "dcp", p["dcp_from_um"], lat_layers)
    dcp_price[lat_disc < 1.0 * eye["disc_radius"]] = 0
    if fovea_near:
        soft_edge(dcp_price, dcp_edge)
    dcp_bed = None
    if dcp_xy:
        dcp_bed = lay_bed("dcp", DEEP, dcp_price, spacing_of("dcp", DEEP, dcp_factor), bed_depth("dcp"), stacked(dcp_xy), np.concatenate(dcp_ids), np.concatenate(dcp_extra),
                          glide=edge_glide(dcp_edge), rim=np.zeros(lat.shape))
    clock["dcp"] = time.time() - start

    # ---------------------------------------------------------------- the vessels that tie the units to the beds
    trees = {n: cKDTree(b_["xy"]) if len(b_["xy"]) else None for n, b_ in bed_nodes.items()}

    def leave_to(name, targets):
        """The strands of a bed that end at its inner edge go on into the bed above: towards the fovea the beds become one."""
        b_ = bed_nodes.get(name)
        if b_ is None or len(b_["edge_id"]) == 0:
            return 0
        done = np.zeros(len(b_["edge_id"]), bool)
        mark = S.hash01(key, STREAMS["lumen"] + 2, b_["edge_name"][:, 0], b_["edge_name"][:, 1], b_["edge_name"][:, 2], b_["edge_name"][:, 3])
        wide_ = 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6))), 0.62, 1.45)
        for target in targets:
            if trees.get(target) is None:
                continue
            d, j = trees[target].query(b_["edge_xy"], distance_upper_bound=p["leave_reach"])
            ok = np.isfinite(d) & ~done
            net.add_links(bed_nodes[target]["id"][j[ok]], b_["edge_id"][ok], wide_[ok], CAPILLARY, CONNECTING, BRIDGE)
            done |= ok
        return int(done.sum())

    report["left_at_the_inner_edge"] = dict(icp=leave_to("icp", ("svp",)), dcp=leave_to("dcp", ("icp", "svp")),
                                            icp_ends=int(len(bed_nodes.get("icp", {}).get("edge_id", []))), dcp_ends=int(len(bed_nodes.get("dcp", {}).get("edge_id", []))))
    used_seeds: set[int] = set()
    for u in draining:
        tip_id = gid[u["tip"]]
        upper = tip_id  # where the ascending venule of the deep unit ends
        if u["icp_drain"] is not None:
            net.add_links(u["icp_node"], tip_id, v2_r, VEIN, CONNECTING, UP, u["index"])
            upper = u["icp_node"]
        if u["deep"]:
            net.add_links(u["foot_node"], upper, v3_r, VEIN, CONNECTING, UP, u["index"])
    lo, hi = p["landings"]
    deep = bed_nodes.get("dcp")
    for u in feeding:
        tip_id = gid[u["tip"]]
        upper = tip_id
        if u["hub"] is not None:
            net.add_links(tip_id, u["hub_node"], a3_r, ARTERY, CONNECTING, DOWN, u["index"])
            upper = u["hub_node"]
        if u["on_disc"] or deep is None or trees["dcp"] is None:
            continue
        # the arteriole of the pathway comes down on one or two ribs of the deep bed, at their ridge
        origin = u["hub"] if u["hub"] is not None else off(u, 6)
        found = np.asarray(trees["dcp"].query_ball_point(origin, p["landing_reach"]), np.int64)
        found = found[deep["seed"][found]] if len(found) else found
        want = int(np.clip(1 + u["flow"] // p["flow_per_landing"], lo, hi))
        chosen: list[int] = []
        for k_ in found[np.argsort(-deep["cost"][found], kind="stable")] if len(found) else []:
            if int(deep["id"][k_]) not in used_seeds and all(np.hypot(*(deep["xy"][k_] - deep["xy"][c])) > p["landing_apart"] for c in chosen):
                chosen.append(int(k_))
            if len(chosen) == want:
                break
        for k_ in chosen:
            used_seeds.add(int(deep["id"][k_]))
            net.add_links(upper, deep["id"][k_], a2_r if u["hub"] is not None else a3_r, ARTERY, CONNECTING, DOWN, u["index"])

    # ---------------------------------------------------------------- capillaries between the beds
    def node_mark(b_, tag):
        nm = b_["name"]
        return S.hash01(key, STREAMS["tie"], nm[:, 0], nm[:, 1], nm[:, 2], nm[:, 3], tag)

    def bridges(lower, upper, share, tag, reach=0.045):
        if lower not in bed_nodes or upper not in bed_nodes or trees.get(upper) is None or len(bed_nodes[lower]["xy"]) == 0:
            return
        low, top = bed_nodes[lower], bed_nodes[upper]
        chosen = np.flatnonzero((node_mark(low, tag) < share) | (low["chain"] & (node_mark(low, tag + 100) < 0.34)))
        d, j = trees[upper].query(low["xy"][chosen], distance_upper_bound=reach)
        ok = np.isfinite(d)
        la, lb = low["id"][chosen[ok]], top["id"][j[ok]]
        mark = node_mark(low, tag + 200)[chosen[ok]]
        net.add_links(lb, la, 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6))), 0.62, 1.45), CAPILLARY, CONNECTING, BRIDGE)

    bridges("icp", "svp", p["bridges"]["svp_icp"], 11)
    bridges("dcp", "icp", p["bridges"]["icp_dcp"], 12)
    # the deep bed hangs below the intermediate one: capillaries come down to the ridge of a share of its
    # ribs, from the side of the intermediate bed that is nearer to an arteriole
    if deep is not None and len(deep["xy"]) and trees.get("icp") is not None:
        top = bed_nodes["icp"]
        share, _ = p["deep_inlets"]
        chosen = np.flatnonzero(deep["seed"] & (node_mark(deep, 13) < share) & ~np.isin(deep["id"], np.fromiter(used_seeds, np.int64, len(used_seeds))))
        near_ = trees["icp"].query_ball_point(deep["xy"][chosen], 0.06)
        mark = node_mark(deep, 14)
        for k_, found in zip(chosen, near_):
            if found:
                found = np.asarray(found, np.int64)
                pick = found[np.lexsort((top["id"][found], -top["lean"][found]))[0]]
                wide_ = 0.5 * lumen * float(np.clip(np.exp(p["lumen_sd"] * ndtri(np.clip(mark[k_], 1e-6, 1 - 1e-6))), 0.62, 1.45))
                net.add_links(top["id"][pick], deep["id"][k_], wide_, CAPILLARY, CONNECTING, BRIDGE)
    clock["ties"] = time.time() - start

    # ---------------------------------------------------------------- radial peripapillary capillaries (round 1)
    rpc_count = _radial_capillaries(net, seed, eye, p, pad_box, units, plan, gid, tx, ty, t_radius, t_diam_um, bed_nodes, trees, lumen, svp_drain_nodes)
    clock["rpc"] = time.time() - start

    net.finish()
    report["moved_along_a_strand"] = _stagger(net, chains)
    return dict(
        net=net, plan=plan, eye=eye, units=units, gid=gid, tree_links=len(tree_child), tree_child=tree_child, tree_nodes=tree_nodes,
        box=box, centre=centre, side=side, margin=margin, ring=ring_points, icp_edge=icp_edge.points, dcp_edge=dcp_edge.points, crossings=crossings,
        bed_nodes=bed_nodes, params=p, seconds_geometry=time.time() - start, rpc_count=rpc_count, spare_drains=spare,
        report=report, clock={k_: round(v, 2) for k_, v in clock.items()}, beds=dict(svp=svp_bed, icp=icp_bed, dcp=dcp_bed), lattice=lat,
    )


def _stagger(net: Net, chains: list[tuple[np.ndarray, np.ndarray]]) -> int:
    """No four vessels at one place: where more than one vessel is attached to one point of a strand, an arm or
    a stem, the second and later ones (in the order in which they were made) are moved along it, two points
    each, to and fro. Returns how many ends were moved."""
    count = len(net.x)
    nxt, prv = np.full(count, -1, np.int64), np.full(count, -1, np.int64)
    for first, second in chains:
        nxt[first], prv[second] = second, first
    a, b = net.links["a"], net.links["b"]
    moved = 0
    for _ in range(3):
        degree = np.bincount(np.concatenate([a, b]), minlength=count)
        busy = (degree >= 4) & ((nxt >= 0) | (prv >= 0))
        if not busy.any():
            break
        link = np.concatenate([np.arange(len(a)), np.arange(len(a))])
        side = np.repeat([0, 1], len(a))
        node = np.concatenate([a, b])
        other = np.concatenate([b, a])
        hung = busy[node] & (other != nxt[node]) & (other != prv[node])  # an end at a busy point that is not the strand's own
        link, side, node, other = link[hung], side[hung], node[hung], other[hung]
        order = np.lexsort((link, node))
        link, side, node, other = link[order], side[order], node[order], other[order]
        first = np.r_[True, node[1:] != node[:-1]]
        rank = np.arange(len(node)) - np.maximum.accumulate(np.where(first, np.arange(len(node)), 0))
        go = rank >= 1
        link, side, node, other, rank = link[go], side[go], node[go], other[go], rank[go]
        target = node.copy()
        forward = rank % 2 == 1
        for step in range(2 * int(((rank + 1) // 2).max()) if len(rank) else 0):
            walk = step < 2 * ((rank + 1) // 2)
            ahead = np.where(forward, nxt[target], prv[target])
            target = np.where(walk & (ahead >= 0), ahead, target)
        fine = (target != node) & (target != other)
        a[link[fine & (side == 0)]] = target[fine & (side == 0)]
        b[link[fine & (side == 1)]] = target[fine & (side == 1)]
        moved += int(fine.sum())
        if not fine.any():
            break
    return moved


def ndtri_clip(u: np.ndarray) -> np.ndarray:
    return ndtri(np.clip(u, 1e-4, 1 - 1e-4))


def _crossings(plan: dict[str, Any], seg: np.ndarray) -> dict[str, np.ndarray]:
    """Where a drawn artery crosses a drawn vein among the segments ``seg`` (child nodes)."""
    x, y, parent, vtype = plan["x"], plan["y"], plan["parent"], plan["vtype"]
    a = seg[vtype[seg] == ARTERY]
    v = seg[vtype[seg] == VEIN]
    out = dict(x=[], y=[], artery=[], vein=[])
    if len(a) == 0 or len(v) == 0:
        return {k: np.array(val) for k, val in out.items()}
    ax0, ay0, ax1, ay1 = x[a], y[a], x[parent[a]], y[parent[a]]
    vx0, vy0, vx1, vy1 = x[v], y[v], x[parent[v]], y[parent[v]]
    mid = cKDTree(np.column_stack([0.5 * (vx0 + vx1), 0.5 * (vy0 + vy1)]))
    reach = 0.5 * (np.hypot(ax1 - ax0, ay1 - ay0).max() + np.hypot(vx1 - vx0, vy1 - vy0).max()) + 1e-6
    near = mid.query_ball_point(np.column_stack([0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)]), reach)
    ia = np.repeat(np.arange(len(a)), [len(k) for k in near])
    iv = np.concatenate([np.asarray(k, np.int64) for k in near]) if len(ia) else np.zeros(0, np.int64)
    dx1, dy1 = ax1[ia] - ax0[ia], ay1[ia] - ay0[ia]
    dx2, dy2 = vx1[iv] - vx0[iv], vy1[iv] - vy0[iv]
    den = dx1 * dy2 - dy1 * dx2
    den = np.where(np.abs(den) < 1e-15, np.nan, den)
    s = ((vx0[iv] - ax0[ia]) * dy2 - (vy0[iv] - ay0[ia]) * dx2) / den
    t = ((vx0[iv] - ax0[ia]) * dy1 - (vy0[iv] - ay0[ia]) * dx1) / den
    hit = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    return dict(x=ax0[ia][hit] + s[hit] * dx1[hit], y=ay0[ia][hit] + s[hit] * dy1[hit], artery=a[ia[hit]], vein=v[iv[hit]])


def _radial_capillaries(net, seed, eye, p, box, units, plan, gid, tx, ty, t_radius, t_diam_um, bed_nodes, trees, lumen, svp_drain_nodes) -> int:
    """Long capillaries of the nerve fibre layer along the fibre bundles, each fed by the
    nearest feeding pathway at one end and drained by the nearest venule at the other (round 1)."""
    x, y = plan["x"], plan["y"]
    disc = np.asarray(eye["disc"])
    step = 0.012
    mean_length = p["rpc_length"][0]
    cand, marks = T.candidates(seed, STREAMS["rpc"], box, 520.0)
    nfl_um = 1e3 * L.nfl_thickness(cand[:, 0], cand[:, 1], eye)
    lo, slope, least = p["rpc_spacing_um"]
    per_area = 1e3 / np.maximum(least, lo - slope * nfl_um) * _smoothstep((nfl_um - p["rpc_from_um"]) / (p["rpc_full_um"] - p["rpc_from_um"]))
    per_area = per_area * eye["density"] * eye["density_bed"][0] * p["rpc_more"]
    d_disc = np.hypot(cand[:, 0] - disc[0], cand[:, 1] - disc[1])
    ok = (per_area > 1.5) & (d_disc > 0.55 * eye["disc_radius"])
    cand, marks, per_area = cand[ok], marks[ok], per_area[ok]
    if len(cand) == 0:
        return 0
    direction = fibre_direction(cand[:, 0], cand[:, 1], eye)
    along = np.full(len(cand), 0.55 * mean_length)
    across = 0.567 / per_area
    stay = T.thin(cand, marks, along, across, direction)
    seeds, marks = cand[stay], marks[stay]
    count = len(seeds)
    length = mean_length * np.exp(p["rpc_length"][1] * ndtri_clip(_hash01(seeds[:, 0], seeds[:, 1], 21.0)))
    level = p["rpc_depth"][0] + (p["rpc_depth"][1] - p["rpc_depth"][0]) * _hash01(seeds[:, 0], seeds[:, 1], 22.0)
    steps = int(np.ceil(0.5 * length.max() / step))
    big = np.flatnonzero(t_diam_um >= 30.0)
    big_tree = cKDTree(np.column_stack([tx[big], ty[big]])) if len(big) else None
    wave = T.Noise(seed, STREAMS["rpc"] + 1, (0.12, 0.5))

    def march(sign):
        pos = seeds.copy()
        alive = np.ones(count, bool)
        track = []
        for k in range(1, steps + 1):
            heading = fibre_direction(pos[:, 0], pos[:, 1], eye)
            side = np.column_stack([-heading[:, 1], heading[:, 0]])
            pos = pos + sign * step * heading + 0.0016 * wave(pos[:, 0], pos[:, 1])[:, None] * side
            alive &= k * step <= 0.5 * length
            alive &= 1e3 * L.nfl_thickness(pos[:, 0], pos[:, 1], eye) > p["rpc_from_um"]
            alive &= np.hypot(pos[:, 0] - disc[0], pos[:, 1] - disc[1]) > 0.5 * eye["disc_radius"]
            if big_tree is not None:
                d, j = big_tree.query(pos, distance_upper_bound=0.12)
                hit = np.isfinite(d)
                hit[hit] = d[hit] < t_radius[big[j[hit]]] + 0.004
                alive &= ~hit
            track.append((pos.copy(), alive.copy()))
        return track

    forward, backward = march(+1.0), march(-1.0)
    feed_nodes, feed_owner = [], []
    for u in units:
        if u["vtype"] == ARTERY:
            feed_nodes += u["twig"][:6]
            feed_owner += [u["index"]] * len(u["twig"][:6])
    feed_nodes = np.array(feed_nodes, np.int64)
    feed_tree = cKDTree(np.column_stack([x[feed_nodes], y[feed_nodes]])) if len(feed_nodes) else None
    drain_tree = cKDTree(np.column_stack([tx[svp_drain_nodes], ty[svp_drain_nodes]])) if len(svp_drain_nodes) else None
    mesh = bed_nodes.get("svp")
    mesh_tree = trees.get("svp")
    made = 0
    for s in range(count):
        # the track stops at the first step that is not alive
        nb = next((k for k, (_, alive) in enumerate(backward) if not alive[s]), len(backward))
        nf = next((k for k, (_, alive) in enumerate(forward) if not alive[s]), len(forward))
        pts = np.array([pos[s] for pos, _ in backward[:nb]][::-1] + [seeds[s]] + [pos[s] for pos, _ in forward[:nf]])
        if len(pts) < 8:
            continue
        ends = np.array([pts[0], pts[-1]])
        nfl = L.nfl_thickness(pts[:, 0], pts[:, 1], eye)
        rad = 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * ndtri_clip(_hash01(seeds[s, 0], seeds[s, 1], 23.0))), 0.62, 1.45)
        # each end joins the superficial bed beneath it, one end on the side of an arteriole and the
        # other on the side of a venule; where there is no such bed (on the nerve head) the nearest
        # feeding twig and the nearest draining twig
        joins = [-1, -1]
        if mesh_tree is not None:
            near = [mesh_tree.query_ball_point(ends[k], p["rpc_join"]) for k in range(2)]
            if near[0] and near[1]:
                lean = [mesh["lean"][near[k]] for k in range(2)]
                if lean[0].max() - lean[1].min() >= lean[1].max() - lean[0].min():
                    picks = (near[0][int(np.argmax(lean[0]))], near[1][int(np.argmin(lean[1]))])
                else:
                    picks = (near[0][int(np.argmin(lean[0]))], near[1][int(np.argmax(lean[1]))])
                joins = [int(mesh["id"][picks[0]]), int(mesh["id"][picks[1]])]
            else:
                joins = [int(mesh["id"][near[k][0]]) if near[k] else -1 for k in range(2)]
        direct = [None, None]
        if -1 in joins and feed_tree is not None and drain_tree is not None:
            fd, fj = feed_tree.query(ends)
            dd, dj = drain_tree.query(ends)
            feed_end = 0 if fd[0] + dd[1] <= fd[1] + dd[0] else 1
            if joins[feed_end] < 0 and fd[feed_end] <= p["rpc_reach"]:
                direct[feed_end] = ("feed", int(fj[feed_end]))
            if joins[1 - feed_end] < 0 and dd[1 - feed_end] <= p["rpc_reach"]:
                direct[1 - feed_end] = ("drain", int(dj[1 - feed_end]))
        if any(joins[k] < 0 and direct[k] is None for k in range(2)):
            continue
        ids = net.add_nodes(pts[:, 0], pts[:, 1], np.maximum(0.010, level[s] * nfl), 0.35)
        net.add_links(ids[:-1], ids[1:], rad, CAPILLARY, NFL_BED, RPC, -1, np.r_[-1, ids[:-2]], np.r_[ids[2:], -1])
        for k, end in enumerate((ids[0], ids[-1])):
            if joins[k] >= 0:
                net.add_links(end, joins[k], rad, CAPILLARY, NFL_BED, RPC)  # the end of the capillary dips to the bed below
            elif direct[k][0] == "feed":
                net.add_links(gid[feed_nodes[direct[k][1]]], end, 0.5 * lumen * p["a1"], ARTERY, NFL_BED, A1, feed_owner[direct[k][1]])
            else:
                net.add_links(end, svp_drain_nodes[direct[k][1]], 0.5 * lumen * p["v1"], VEIN, NFL_BED, V1, -1)
        made += 1
    return made
