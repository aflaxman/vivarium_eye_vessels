"""One field of one eye: the drawn vessels with depth, the units, the four beds."""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

import layers as L
import tissue as T
from beds import (
    A1, ARTERY, BORDER, BRIDGE, CAPILLARY, COLLECTING, CONNECTING, DEEP, DOWN, INTERMEDIATE, MESH, NFL_BED, PARAMS,
    RING, RPC, STREAMS, SUPERFICIAL, TREE, UP, V1, VEIN, Net, _hash01, _piecewise, _smoothstep, fibre_direction,
    forest, free_zone, icp_density,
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


def _inside(points: np.ndarray, polygon: np.ndarray, margin: float = 0.0) -> np.ndarray:
    """Whether points lie inside a star-shaped outline about the fovea (grown by margin)."""
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(angle)
    a, r = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
    a = np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi]
    r = np.r_[r[-1], r, r[0]]
    return np.hypot(points[:, 0], points[:, 1]) < np.interp(np.arctan2(points[:, 1], points[:, 0]), a, r) + margin


def build(seed: int, centre: tuple[float, float], side: float, margin: float = 0.5, params: dict | None = None) -> dict[str, Any]:
    p = dict(PARAMS, **(params or {}))
    start = time.time()
    plan = eye_plan(seed)
    eye = plan["traits"]
    cx, cy = centre
    half = side / 2 + margin
    box = (cx - half, cy - half, cx + half, cy + half)
    lumen = 1e-3 * eye["lumen_um"]
    net = Net()
    disc = np.asarray(eye["disc"])

    def in_box(x, y, pad=0.0):
        return (np.abs(x - cx) <= half + pad) & (np.abs(y - cy) <= half + pad)

    # ---------------------------------------------------------------- drawn vessels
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

    # ---------------------------------------------------------------- the units of the field
    terminals, pattern = plan["terminals"], plan["pattern"]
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
                          vortex=plan["vortex"][k], weight=float(plan["vortex_weight"][k])))
    feeding = [u for u in units if u["vtype"] == ARTERY]
    draining = [u for u in units if u["vtype"] == VEIN]

    # ---------------------------------------------------------------- noise fields and shared helpers
    depth_noise = T.Noise(seed, STREAMS["depth"], (0.06, 0.25), components=3)
    ring = outline(eye, seed, 0.0, p["ring_spacing"], p["ring_wobble"])
    icp_edge = outline(eye, seed, p["icp_from_um"], 0.040, p["ring_wobble"])
    dcp_edge = outline(eye, seed, p["dcp_from_um"], 0.042, p["ring_wobble"])
    fovea_near = (abs(cx) - half < 1.3) and (abs(cy) - half < 1.3)
    art_xy = np.column_stack([tx[art], ty[art]])
    big_ven = ven[t_diam_um[ven] >= p["vein_strip_from_um"]]
    big_ven_tree = cKDTree(np.column_stack([tx[big_ven], ty[big_ven]])) if len(big_ven) else None
    pad_box = (box[0] - 0.08, box[1] - 0.08, box[2] + 0.08, box[3] + 0.08)
    density_eye = eye["density"]

    def lumen_of(xa, ya, xb, yb):
        z = ndtri_clip(_hash01(0.5 * (xa + xb), 0.5 * (ya + yb), 9.0))
        return 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * z), 0.62, 1.45)

    def far_from_fovea(px, py):  # 0 on the foveal slope, 1 where its rules no longer apply
        lo_, hi_ = p["foveal_reach"]
        return _smoothstep((np.hypot(px, py) - lo_) / (hi_ - lo_))

    def rise(px, py, name, start_um):
        """Share of the points of a bed that exist: it fills in outward from its inner edge."""
        least, span = p["foveal_rise"][name]
        tau = 1e3 * L.layers(px, py, eye)["inner"] - eye["t_crit"] - start_um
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

    def depth_svp(px, py):
        lay = L.layers(px, py, eye)
        thin, lo_um, hi_um = p["svp_level_thin"]
        usual = thin + (p["svp_level"][0] - thin) * _smoothstep((1e3 * lay["gcl"] - lo_um) / (hi_um - lo_um))
        level = np.clip(usual + p["svp_level"][1] * depth_noise(px, py, 0), 0.1, 1.05)
        sheet = lay["z_nfl_gcl"] + level * lay["gcl"]
        w = np.maximum(_smoothstep((1e3 * lay["inner"] - eye["t_crit"]) / 45.0), far_from_fovea(px, py))
        return (1 - w) * depth_one(lay) + w * sheet

    def depth_icp(px, py):
        lay = L.layers(px, py, eye)
        z = lay["z_ipl_inl"] + 1e-3 * (1.5 + p["icp_spread_um"] * depth_noise(px, py, 1))
        z = np.clip(z, lay["z_gcl_ipl"] + 0.6 * lay["ipl"], lay["z_ipl_inl"] + 0.45 * lay["inl"])
        w = np.maximum(_smoothstep((1e3 * lay["inner"] - eye["t_crit"] - p["icp_from_um"]) / 30.0), far_from_fovea(px, py))
        return (1 - w) * (depth_one(lay) - 0.002) + w * z

    def depth_dcp(px, py):
        lay = L.layers(px, py, eye)
        return lay["z_inl_opl"] + 1e-3 * (-1.0 + p["dcp_spread_um"] * depth_noise(px, py, 2))

    bed_nodes: dict[str, dict[str, np.ndarray]] = {}
    class Specials:
        """Points that a bed is given besides its mesh points: where arterioles enter it
        ("source"), where venules leave it ("drain"), the chain along its inner edge, and
        the vessels between such points."""

        def __init__(self) -> None:
            self.xy: list[np.ndarray] = []
            self.ident: list[int] = []
            self.what: list[int] = []
            self.limit: list[int] = []
            self.links: list[tuple] = []

        def add(self, point, what, limit, ident=-1) -> int:
            self.xy.append(np.asarray(point, float))
            self.ident.append(int(ident))
            self.what.append(dict(drain=1, source=2, chain=3)[what])
            self.limit.append(int(limit))
            return len(self.xy) - 1

        def link(self, a, b, radius, kind, bed, role, unit, before=-1, after=-1) -> None:
            self.links.append((a, b, radius, kind, bed, role, unit, before, after))

        def arms(self, origin_index, what, count, length, limit, radius, kind, bed, role, unit, salt, avoid=None):
            """Short vessels from a point into its bed: each a row of points a step apart."""
            origin = self.xy[origin_index]
            phase = 2 * np.pi * _hash01(origin[0], origin[1], salt)
            if avoid is not None:  # the first arm points away from this place
                phase = np.arctan2(origin[1] - avoid[1], origin[0] - avoid[0])
            steps = max(1, int(round(length / 0.042)))
            for k in range(count):
                angle = phase + 2 * np.pi * k / count + 0.5 * (_hash01(origin[0], origin[1], salt + k + 1.0) - 0.5)
                previous = origin_index
                for j in range(1, steps + 1):
                    bend = 0.25 * (_hash01(origin[0] + j, origin[1] + k, salt + 9.0) - 0.5)
                    q = origin + j * (length / steps) * np.array([np.cos(angle + bend * j), np.sin(angle + bend * j)])
                    here_ = self.add(q, what, limit)
                    if kind == ARTERY:
                        self.link(previous, here_, radius, kind, bed, role, unit)
                    else:
                        self.link(here_, previous, radius, kind, bed, role, unit)
                    previous = here_

    def make_bed(name, label, density_fn, depth_fn, keep_out, special, closed_chain, edge_ban, handicap=None, overlay=True, edge_cost=None, dip=None):
        """Points of one bed, its two families of trees and its links. Returns the id of
        every special point, or None when the bed has no drain here."""
        base = p["points"][name] * density_eye * eye["density_bed"][label]
        cand, marks = T.candidates(seed, STREAMS[name], pad_box, 6.0 * p["points"][name] * 1.25)
        dens = base * density_fn(cand[:, 0], cand[:, 1])
        ok = (dens > 0.02 * base) & ~keep_out(cand)
        cand, marks, dens = cand[ok], marks[ok], dens[ok]
        sxy = np.array(special.xy, float).reshape(-1, 2)
        s_what = np.array(special.what, np.int8)
        if len(sxy):  # no mesh point on top of a special point
            d, _ = cKDTree(sxy).query(cand, distance_upper_bound=0.05)
            ok = ~(d < 0.016)
            cand, marks, dens = cand[ok], marks[ok], dens[ok]
        stay = T.settle(cand, marks, np.sqrt(p["packing"] / dens))
        pts, marks = cand[stay], marks[stay]
        count = len(pts)
        if not (s_what == 1).any() or count < 4:
            return None
        xy = np.vstack([pts, sxy])
        ids = np.r_[np.full(count, -1), np.array(special.ident, np.int64)]
        what = np.r_[np.zeros(count, np.int8), s_what]
        limits = np.r_[np.zeros(count, np.int64), np.array(special.limit, np.int64)]
        drain, source, chain = what == 1, what == 2, what == 3
        limits[chain] = -1  # the points of a chain are always made
        marks_all = np.r_[marks, _hash01(sxy[:, 0], sxy[:, 1], 5.0)]
        spacing = 1.0 / np.sqrt(np.maximum(base * density_fn(xy[:, 0], xy[:, 1]), 1.0))
        further = None
        if handicap is not None:
            further = np.r_[np.zeros(count), handicap]
        chain_rows = count + np.flatnonzero(s_what == 3)
        forced = np.column_stack([chain_rows, np.roll(chain_rows, -1)]) if closed_chain and len(chain_rows) > 2 else None
        res = forest(xy, marks_all, spacing, drain, source, limits, lambda a, b: edge_ban(xy, a, b, drain | source, chain),
                     p["path_noise"][name], p["extra_links"][name], forced, further, overlay,
                     penalty=None if edge_cost is None else (lambda a, b: edge_cost(xy, a, b, drain | source)), forward=p["forward"], forced_ease=p["ring_ease"])
        reached = res["reached"] | source
        new = reached & (ids < 0)
        passing = np.zeros(len(xy), bool)  # points from which a capillary passes under a drawn vessel
        if edge_cost is not None:
            costly = edge_cost(xy, res["a"], res["b"], drain | source) > 1.0
            passing[res["a"][costly]] = True
            passing[res["b"][costly]] = True
        ids = ids.copy()
        # a mesh point moves towards the line between the point on its way from the arteriole and the
        # point on its way to the venule: the vessels through it run on without a kink
        rounds, share, limit_shift = p["straighten"]
        up_, down_ = res["upstream"], res["downstream"]
        free = (what == 0) & reached & (up_ >= 0) & (down_ >= 0)
        home = xy.copy()
        for _ in range(rounds):
            target = 0.5 * (xy[np.maximum(up_, 0)] + xy[np.maximum(down_, 0)])
            moved = xy + share * (target - xy)
            shift = moved - home
            far = np.maximum(np.hypot(shift[:, 0], shift[:, 1]), 1e-12)
            moved = home + shift * np.minimum(1.0, limit_shift / far)[:, None]
            xy = np.where(free[:, None], moved, xy)
        z_new = depth_fn(xy[new, 0], xy[new, 1])
        if dip is not None:
            z_new = dip(xy[new], z_new, passing[new])
        ids[new] = net.add_nodes(xy[new, 0], xy[new, 1], z_new, 1.0)
        la, lb, through, side = res["a"], res["b"], res["through"], res["side"]
        ok = (ids[la] >= 0) & (ids[lb] >= 0)
        la, lb, through, side = la[ok], lb[ok], through[ok], side[ok]
        before = np.where(res["before"][ok] >= 0, ids[np.maximum(res["before"][ok], 0)], -1)
        after = np.where(res["after"][ok] >= 0, ids[np.maximum(res["after"][ok], 0)], -1)
        # For the solution of the flow a vessel of a tree is as wide as the number of points that it
        # serves asks for by the law of the junctions; its lumen in the tables follows the flow.
        wide = np.minimum(np.maximum(1.0, through / p["points_per_capillary"]) ** p["trunk_exponent"], p["widest"])
        rad = lumen_of(xy[la, 0], xy[la, 1], xy[lb, 0], xy[lb, 1]) * wide
        on_chain = chain[la] & chain[lb]
        if forced is not None:  # the chain runs on smoothly through its points
            place = np.full(len(xy), -1)
            place[chain_rows] = np.arange(len(chain_rows))
            n_chain = len(chain_rows)
            ahead = on_chain & ((place[lb] - place[la]) % n_chain == 1)
            back = on_chain & ((place[la] - place[lb]) % n_chain == 1)
            before = np.where(ahead, ids[chain_rows[(place[la] - 1) % n_chain]], np.where(back, ids[chain_rows[(place[la] + 1) % n_chain]], before))
            after = np.where(ahead, ids[chain_rows[(place[lb] + 1) % n_chain]], np.where(back, ids[chain_rows[(place[lb] - 1) % n_chain]], after))
        role = np.where(on_chain, RING if name == "svp" else BORDER, MESH)
        # the lumen of a vessel of the mesh is set by the flow it turns out to carry (assemble.solve),
        # and with it whether it counts as a precapillary arteriole, a capillary or a postcapillary venule
        net.add_links(ids[la], ids[lb], rad, CAPILLARY, label, role, -1, before, after, side)
        mesh = reached & ~drain & ~source
        with np.errstate(invalid="ignore"):  # positive: nearer to an arteriole
            lean = np.where(np.isfinite(res["cost_a"]) & np.isfinite(res["cost_v"]), res["cost_v"] - res["cost_a"], 0.0)
        ends_here = np.bincount(res["downstream"][res["downstream"] >= 0], minlength=len(xy)) == 0  # no way passes through
        bed_nodes[name] = dict(xy=xy[mesh], id=ids[mesh], chain=chain[mesh], lean=lean[mesh], outer=ends_here[mesh], cost=res["cost_v"][mesh])
        special_ids = ids[count:]
        for a_, b_, radius_, kind_, bed_, role_, unit_, before_, after_ in special.links:
            if special_ids[a_] >= 0 and special_ids[b_] >= 0:
                net.add_links(special_ids[a_], special_ids[b_], radius_, kind_, bed_, role_, unit_,
                              special_ids[before_] if before_ >= 0 else -1, special_ids[after_] if after_ >= 0 else -1)
        return special_ids

    def twig_places(u, reach):
        return [n for n, s in zip(u["twig"], u["along"]) if s <= reach]

    # ---------------------------------------------------------------- superficial bed
    def svp_density(px, py):
        return _piecewise(np.hypot(px, py), p["svp_fall"]) ** 2 * rise(px, py, "svp", 0.0)

    svp_base = p["points"]["svp"] * density_eye * eye["density_bed"][SUPERFICIAL]
    for u in feeding:
        u["svp_places"] = twig_places(u, p["twig_reach"]) if "S" in u["pattern"] else []
    for u in draining:
        u["svp_places"] = twig_places(u, p["twig_reach"]) if "S" in u["pattern"] else []

    # a place where blood enters and a place where it leaves are kept apart
    def spread(givers, takers):
        nodes = np.array([n for u in takers for n in u["svp_places"]], np.int64)
        if len(nodes) == 0:
            return
        tree = cKDTree(np.column_stack([x[nodes], y[nodes]]))
        for u in givers:
            keep = [n for n in u["svp_places"] if tree.query([x[n], y[n]])[0] > p["apart"]]
            u["svp_places"] = keep if keep else u["svp_places"][-1:]

    spread(feeding, draining)
    spread(draining, feeding)
    # capillaries leave a twig no closer together than the points of the bed lie there
    for u in units:
        places = u["svp_places"]
        if len(places) > 1:
            step = 0.8 / np.sqrt(max(svp_base * float(svp_density(np.array([u["x"]]), np.array([u["y"]]))[0]), 1.0))
            kept = [places[0]]
            for n_ in places[1:]:
                if np.hypot(x[n_] - x[kept[-1]], y[n_] - y[kept[-1]]) >= step:
                    kept.append(n_)
            u["svp_places"] = kept
    svp_sources = np.unique(np.array([n for u in feeding for n in u["svp_places"]], np.int64))
    svp_drain_nodes = np.unique(np.array([n for u in draining for n in u["svp_places"]], np.int64))
    svp_special = Specials()
    for n_ in svp_drain_nodes:
        svp_special.add((x[n_], y[n_]), "drain", p["branches"]["svp_drain"], gid[n_])
    for n_ in svp_sources:
        svp_special.add((x[n_], y[n_]), "source", p["branches"]["svp_feed"], gid[n_])
    # A large vessel near the disc rides high in a thick fibre layer and the superficial sheet passes
    # far beneath it: there it leaves no gap in the sheet. ``below`` is how far the sheet lies under
    # the lower wall of each drawn vessel.
    below = depth_svp(tx, ty) - (t_depth + t_radius)
    near_sheet = np.clip(1.0 - (below - 0.03) / 0.04, 0.0, 1.0)  # 1 within 30 um, 0 beyond 70 um
    zone_art = (t_radius[art] + free_zone(t_diam_um[art], eye, p)) * near_sheet[art]
    art_gap = (t_radius[art] + 0.3 * free_zone(t_diam_um[art], eye, p)) * near_sheet[art]
    in_sheet = below < 0.005  # the lumen of the vessel reaches the sheet
    big_ven = big_ven[in_sheet[big_ven]]
    big_ven_tree = cKDTree(np.column_stack([tx[big_ven], ty[big_ven]])) if len(big_ven) else None
    # Where no draining twig is within reach, capillaries enter a larger vein beside them directly:
    # places along such veins that count as much further away than they are.
    spare = big_ven[_hash01(tx[big_ven], ty[big_ven], 15.0) < p["spare_drains"][0] * np.sqrt(svp_density(tx[big_ven], ty[big_ven]))]
    svp_handicap = [0.0] * len(svp_special.xy)
    for node in spare:
        svp_special.add((tx[node], ty[node]), "drain", 1, node)
        svp_handicap.append(p["spare_drains"][1])
    ring_here = ring[in_box(ring[:, 0], ring[:, 1], 0.05)] if fovea_near else np.zeros((0, 2))
    for q in ring_here:
        svp_special.add(q, "chain", 0)
        svp_handicap.append(0.0)

    def svp_keep_out(q):
        out = np.hypot(q[:, 0] - disc[0], q[:, 1] - disc[1]) < 0.98 * eye["disc_radius"]
        if fovea_near:
            out |= _inside(q, ring, 0.016)
        if len(art):
            d, j = art_tree.query(q, distance_upper_bound=0.12)
            ok = np.isfinite(d)
            out[ok] |= d[ok] < zone_art[j[ok]]
        if big_ven_tree is not None:
            d, j = big_ven_tree.query(q, distance_upper_bound=0.12)
            ok = np.isfinite(d)
            out[ok] |= d[ok] < t_radius[big_ven[j[ok]]] + 1e-3 * p["vein_clearance_um"]
        return out

    def crossing(xy, a, b, special):
        """Which edges would run through the free zone of an artery or through a larger vein (hit), and
        which of those cannot pass under that vessel (blocked)."""
        hit_any, blocked = np.zeros(len(a), bool), np.zeros(len(a), bool)
        free = ~special[a] & ~special[b]
        for frac in (0.25, 0.5, 0.75):
            q = xy[a] * (1 - frac) + xy[b] * frac
            if len(art):
                d, j = art_tree.query(q, distance_upper_bound=0.08)
                ok = np.isfinite(d)
                hit = np.zeros(len(a), bool)
                hit[ok] = d[ok] < art_gap[j[ok]]
                hit &= free
                hit_any |= hit
                blocked[hit] |= ~passable[art[j[hit]]]
            if big_ven_tree is not None:
                d, j = big_ven_tree.query(q, distance_upper_bound=0.08)
                ok = np.isfinite(d)
                hit = np.zeros(len(a), bool)
                hit[ok] = d[ok] < 0.9 * t_radius[big_ven[j[ok]]]
                hit &= free
                hit_any |= hit
                blocked[hit] |= ~passable[big_ven[j[hit]]]
        return hit_any, blocked

    memo: dict[str, np.ndarray] = {}

    def crossing_once(xy, a, b, special):
        """crossing(), computed once for every edge of the bed."""
        key = np.minimum(a, b) * len(xy) + np.maximum(a, b)
        if not memo:
            hit, blocked = crossing(xy, a, b, special)
            order = np.argsort(key)
            memo.update(key=key[order], hit=hit[order], blocked=blocked[order])
            return hit, blocked
        pos = np.minimum(np.searchsorted(memo["key"], key), len(memo["key"]) - 1)
        found = memo["key"][pos] == key
        hit, blocked = np.where(found, memo["hit"][pos], False), np.where(found, memo["blocked"][pos], False)
        if not found.all():
            hit[~found], blocked[~found] = crossing(xy, a[~found], b[~found], special)
        return hit, blocked

    def svp_ban(xy, a, b, special, chain):
        banned = crossing_once(xy, a, b, special)[1].copy()
        if fovea_near:
            banned |= _inside(0.5 * (xy[a] + xy[b]), ring, -0.006)
            banned |= chain[a] & chain[b]  # the ring itself is made of its own links
        return banned

    def svp_cost(xy, a, b, special):
        """A capillary whose course lies in the free zone of an artery or under a larger vein passes
        under that vessel: it is made only where the tissue beyond has no other way."""
        hit, blocked = crossing_once(xy, a, b, special)
        return np.where(hit & ~blocked, p["crossing_cost"], 1.0)

    make_bed("svp", SUPERFICIAL, svp_density, depth_svp, svp_keep_out, svp_special,
             fovea_near and len(ring_here) == len(ring), svp_ban, np.array(svp_handicap), edge_cost=svp_cost, dip=under_vessels)

    # ---------------------------------------------------------------- intermediate and deep bed
    def off(u, salt, reach=0.014):
        ang = 2 * np.pi * _hash01(u["x"], u["y"], salt)
        return np.array([u["x"] + reach * np.cos(ang), u["y"] + reach * np.sin(ang)])

    def keep_out_inner(edge, pad):
        def fn(q):
            out = np.hypot(q[:, 0] - disc[0], q[:, 1] - disc[1]) < 1.0 * eye["disc_radius"]
            if fovea_near:
                out |= _inside(q, edge, pad)
            return out
        return fn

    def ban_inner(edge):
        def fn(xy, a, b, special, chain):
            if not fovea_near:
                return np.zeros(len(a), bool)
            return _inside(0.5 * (xy[a] + xy[b]), edge, -0.006) | (chain[a] & chain[b])
        return fn

    def exists(point, edge, extra):
        if np.hypot(point[0] - disc[0], point[1] - disc[1]) < 1.03 * eye["disc_radius"]:
            return False
        return not (fovea_near and _inside(np.asarray(point)[None, :], edge, extra)[0])

    def has_icp(point):
        return exists(point, icp_edge, 0.02) and icp_density(point[0], point[1], p) > 0.04

    a1_r, v1_r, a2_r, a3_r, v2_r, v3_r = (0.5 * lumen * p[k] for k in ("a1", "v1", "a2", "a3", "v2", "v3"))
    icp_special, dcp_special = Specials(), Specials()
    for u in draining:  # beyond the edge of the intermediate bed a venule that would drain it drains the deep bed
        if "I" in u["pattern"] and not u["on_disc"] and not has_icp(off(u, 1.0)) and np.hypot(u["x"], u["y"]) > p["foveal_reach"][1]:
            u["pattern"] = ("S" if "S" in u["pattern"] else "") + "D"
    for u in draining:
        u["icp_drain"] = off(u, 1.0) if "I" in u["pattern"] and has_icp(off(u, 1.0)) else None
        deep = "D" in u["pattern"] and exists(np.asarray(u["vortex"]), dcp_edge, 0.03)
        u["foot"] = off(u, 2.0) if deep and exists(off(u, 2.0), dcp_edge, 0.0) else None
        if deep and u["foot"] is None:
            u["foot"] = np.asarray(u["vortex"], float)
        u["deep"] = deep
    icp_drains = np.array([u["icp_drain"] for u in draining if u["icp_drain"] is not None]).reshape(-1, 2)
    icp_drain_tree = cKDTree(icp_drains) if len(icp_drains) else None
    for u in draining:  # the venule of the intermediate bed begins with two short arms
        if u["icp_drain"] is not None:
            u["icp_row"] = icp_special.add(u["icp_drain"], "drain", p["branches"]["icp_drain"])
            icp_special.arms(u["icp_row"], "drain", p["arms"]["icp_drain"][0], p["arms"]["icp_drain"][1], 2, v1_r, VEIN, INTERMEDIATE, V1, u["index"], 41.0)
    # the arteriole of a feeding pathway goes down beside its tip, on the side away from the nearest venule
    for u in feeding:
        hub = off(u, 6.0)
        nearest = None
        if icp_drain_tree is not None:
            d, j = icp_drain_tree.query([u["x"], u["y"]])
            if d < 1.5 * p["apart"]:
                nearest = icp_drains[j]
                away = np.array([u["x"], u["y"]]) - nearest
                away = away / max(np.hypot(*away), 1e-6) if d > 1e-6 else np.array([1.0, 0.0])
                hub = np.array([u["x"], u["y"]]) + (p["apart"] - 0.5 * d) * away
        u["hub"] = hub if not u["on_disc"] and has_icp(hub) else None
        if u["hub"] is not None:
            u["hub_row"] = icp_special.add(hub, "source", p["branches"]["icp_feed"])
            icp_special.arms(u["hub_row"], "source", p["arms"]["icp_feed"][0], p["arms"]["icp_feed"][1], 2, a1_r, ARTERY, INTERMEDIATE, A1, u["index"], 42.0, nearest)
    icp_here = icp_edge[in_box(icp_edge[:, 0], icp_edge[:, 1], 0.05)] if fovea_near else np.zeros((0, 2))
    for q in icp_here:
        icp_special.add(q, "chain", 0)
    icp_ids = make_bed("icp", INTERMEDIATE, lambda px, py: icp_density(px, py, p) * rise(px, py, "icp", p["icp_from_um"]), depth_icp, keep_out_inner(icp_edge, 0.016), icp_special,
                       fovea_near and len(icp_here) == len(icp_edge), ban_inner(icp_edge))

    # the collecting venule of a deep unit: from where it begins to the foot of its ascent
    handicap = []
    for u in draining:
        if not u["deep"]:
            continue
        begin, foot = np.asarray(u["vortex"], float), u["foot"]
        span = np.hypot(*(foot - begin))
        count = max(1, int(np.ceil(span / 0.04)))
        s_ = np.linspace(0.0, 1.0, count + 1)[:, None]
        bow = 0.12 * span * (2 * _hash01(begin[0], begin[1], 4.0) - 1.0)
        normal = np.array([-(foot - begin)[1], (foot - begin)[0]]) / max(span, 1e-9)
        path = begin + s_ * (foot - begin) + bow * np.sin(np.pi * s_) * normal
        rows = [dcp_special.add(q, "drain", p["branches"]["dcp_start"] if k == 0 else p["branches"]["dcp_path"]) for k, q in enumerate(path)]
        widths = np.linspace(v2_r, v3_r, max(len(rows) - 1, 1))
        for k in range(len(rows) - 1):
            dcp_special.link(rows[k], rows[k + 1], widths[k], VEIN, DEEP, COLLECTING, u["index"], rows[k - 1] if k > 0 else -1, rows[k + 2] if k + 2 < len(rows) else -1)
        before_arms = len(dcp_special.xy)
        dcp_special.arms(rows[0], "drain", p["arms"]["dcp_drain"][0], p["arms"]["dcp_drain"][1], 2, v1_r, VEIN, DEEP, V1, u["index"], 43.0)
        u["deep_rows"] = rows
        handicap += [0.0 if u["weight"] >= 1.0 else 0.07] * (len(dcp_special.xy) - rows[0])
    dcp_drains = np.array([q for q, w in zip(dcp_special.xy, dcp_special.what) if w == 1]).reshape(-1, 2)
    dcp_drain_tree = cKDTree(dcp_drains) if len(dcp_drains) else None
    # where the precapillary arterioles of a feeding pathway reach the deep bed: away from the collecting venules
    lo, hi = p["landings"]
    ring_of_places = np.array([[r * np.cos(t), r * np.sin(t)] for r in (0.06, 0.11) for t in np.linspace(0, 2 * np.pi, 9)[:-1]])
    for u in feeding:
        u["landing_rows"] = []
        if u["on_disc"] or dcp_drain_tree is None:
            continue
        origin = u["hub"] if u["hub"] is not None else off(u, 6.0)
        places = origin + ring_of_places
        places = np.array([q for q in places if exists(q, dcp_edge, 0.02)]).reshape(-1, 2)
        if len(places) == 0:
            continue
        d, _ = dcp_drain_tree.query(places)
        want = int(np.clip(1 + u["flow"] // p["flow_per_landing"], lo, hi))
        chosen = []
        for k in np.argsort(-d - 0.02 * _hash01(places[:, 0], places[:, 1], 8.0)):
            if d[k] > p["apart"] and all(np.hypot(*(places[k] - q)) > 0.08 for q in chosen):
                chosen.append(places[k])
            if len(chosen) == want:
                break
        for q in chosen:
            row = dcp_special.add(q, "source", p["branches"]["dcp_feed"])
            dcp_special.arms(row, "source", p["arms"]["dcp_feed"][0], p["arms"]["dcp_feed"][1], 2, a1_r, ARTERY, DEEP, A1, u["index"], 44.0,
                             dcp_drains[dcp_drain_tree.query(q)[1]])
            u["landing_rows"].append(row)
    handicap += [0.0] * (len(dcp_special.xy) - len(handicap))
    dcp_here = dcp_edge[in_box(dcp_edge[:, 0], dcp_edge[:, 1], 0.05)] if fovea_near else np.zeros((0, 2))
    for q in dcp_here:
        dcp_special.add(q, "chain", 0)
    handicap += [0.0] * len(dcp_here)
    dcp_ids = make_bed("dcp", DEEP, lambda px, py: _piecewise(np.hypot(px, py), p["dcp_fall"]) ** 2 * rise(px, py, "dcp", p["dcp_from_um"]), depth_dcp, keep_out_inner(dcp_edge, 0.016), dcp_special,
                       fovea_near and len(dcp_here) == len(dcp_edge), ban_inner(dcp_edge), np.array(handicap), overlay=False)

    # ---------------------------------------------------------------- the vessels that tie the units to the beds
    for u in draining:
        tip_id = gid[u["tip"]]
        upper = tip_id  # where the ascending venule of the deep unit ends
        if u["icp_drain"] is not None and icp_ids is not None and icp_ids[u["icp_row"]] >= 0:
            net.add_links(icp_ids[u["icp_row"]], tip_id, v2_r, VEIN, CONNECTING, UP, u["index"])
            upper = icp_ids[u["icp_row"]]
        if u["deep"] and dcp_ids is not None and dcp_ids[u["deep_rows"][-1]] >= 0:
            net.add_links(dcp_ids[u["deep_rows"][-1]], upper, v3_r, VEIN, CONNECTING, UP, u["index"])
            u["vortex_node"] = int(dcp_ids[u["deep_rows"][0]])
    for u in feeding:
        tip_id = gid[u["tip"]]
        upper = tip_id
        if u["hub"] is not None and icp_ids is not None and icp_ids[u["hub_row"]] >= 0:
            net.add_links(tip_id, icp_ids[u["hub_row"]], a3_r, ARTERY, CONNECTING, DOWN, u["index"])
            upper = icp_ids[u["hub_row"]]
        for row in u["landing_rows"]:
            if dcp_ids is not None and dcp_ids[row] >= 0:
                net.add_links(upper, dcp_ids[row], a2_r, ARTERY, CONNECTING, DOWN, u["index"])

    # ---------------------------------------------------------------- capillaries between the beds
    trees = {n: cKDTree(b["xy"]) if len(b["xy"]) else None for n, b in bed_nodes.items()}

    def bridges(lower, upper, share, salt, reach=0.045):
        if lower not in bed_nodes or upper not in bed_nodes or trees[upper] is None:
            return
        low, top = bed_nodes[lower], bed_nodes[upper]
        chosen = np.flatnonzero((_hash01(low["xy"][:, 0], low["xy"][:, 1], salt) < share) | (low["chain"] & (_hash01(low["xy"][:, 0], low["xy"][:, 1], salt + 0.5) < 0.34)))
        d, j = trees[upper].query(low["xy"][chosen], distance_upper_bound=reach)
        ok = np.isfinite(d)
        la, lb = low["id"][chosen[ok]], top["id"][j[ok]]
        q = low["xy"][chosen[ok]]
        net.add_links(lb, la, lumen_of(q[:, 0], q[:, 1], q[:, 0], q[:, 1]), CAPILLARY, CONNECTING, BRIDGE)

    bridges("icp", "svp", p["bridges"]["svp_icp"], 11.0)
    bridges("dcp", "icp", p["bridges"]["icp_dcp"], 12.0)
    # the deep bed hangs below the intermediate one: capillaries come down to the outermost points of
    # its units, on the side of the intermediate bed that is nearer to an arteriole
    if "dcp" in bed_nodes and "icp" in bed_nodes and trees["icp"] is not None:
        low, top = bed_nodes["dcp"], bed_nodes["icp"]
        share, far = p["deep_inlets"]
        chosen = np.flatnonzero(low["outer"] & (low["cost"] > far) & (_hash01(low["xy"][:, 0], low["xy"][:, 1], 13.0) < share))
        near = trees["icp"].query_ball_point(low["xy"][chosen], 0.06)
        for k, found in zip(chosen, near):
            if found:
                pick = found[int(np.argmax(top["lean"][found]))]
                q = low["xy"][k]
                net.add_links(top["id"][pick], low["id"][k], lumen_of(q[:1], q[1:], q[:1], q[1:])[0], CAPILLARY, CONNECTING, BRIDGE)

    # ---------------------------------------------------------------- radial peripapillary capillaries
    rpc_count = _radial_capillaries(net, seed, eye, p, pad_box, units, plan, gid, tx, ty, t_radius, t_diam_um, bed_nodes, trees, lumen, svp_drain_nodes)

    net.finish()
    return dict(
        net=net, plan=plan, eye=eye, units=units, gid=gid, tree_links=len(tree_child), tree_child=tree_child, tree_nodes=tree_nodes,
        box=box, centre=centre, side=side, margin=margin, ring=ring, icp_edge=icp_edge, dcp_edge=dcp_edge, crossings=crossings,
        bed_nodes=bed_nodes, params=p, seconds_geometry=time.time() - start, rpc_count=rpc_count, spare_drains=spare,
    )


def ndtri_clip(u: np.ndarray) -> np.ndarray:
    from scipy.special import ndtri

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
    nearest feeding pathway at one end and drained by the nearest venule at the other."""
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
    drain_tree = cKDTree(np.column_stack([x[svp_drain_nodes], y[svp_drain_nodes]])) if len(svp_drain_nodes) else None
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
                net.add_links(end, gid[svp_drain_nodes[direct[k][1]]], 0.5 * lumen * p["v1"], VEIN, NFL_BED, V1, -1)
        made += 1
    return made
