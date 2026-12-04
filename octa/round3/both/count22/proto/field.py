"""One field of one eye: the drawn vessels with depth, the units, the four beds.

Round 2, design "sprouts": the superficial, the intermediate and the deep bed and the terminal
ring are grown by sprouts (sprout.py, bedgrow.py). The layer model, the outline of the zone, the
drawn vessels in depth, the units of the eye and the bed of the nerve fibre layer are those of
the prototype "units".
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

import hashing as H
import layers as L
import sprout as SP
import tissue as T
from bedgrow import LatticeField, blend_axes, grow_bed
from beds import (
    A1, ARTERY, BORDER, BRIDGE, CAPILLARY, COLLECTING, CONNECTING, DEEP, DOWN, INTERMEDIATE, MESH, NFL_BED, PARAMS,
    RING, RPC, STREAMS, SUPERFICIAL, TREE, UP, V1, VEIN, Net, _hash01, _piecewise, _smoothstep, fibre_direction,
    free_zone, icp_density,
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


def merged(base: dict, changes: dict | None, also: tuple = ()) -> dict:
    """The parameters with changes; a change of a group (a dictionary) changes the named entries of the
    group. A name that the parameters do not have is refused (the groups of ``grow`` also take the
    names of sprout.GROW, the rules of a tip, and a bed may change any name of the group ``all``)."""
    out = dict(base)
    for name, value in (changes or {}).items():
        if name not in base and name not in also:
            raise ValueError(f"unknown parameter {name}")
        if isinstance(base.get(name), dict) and isinstance(value, dict):
            out[name] = merged(base[name], value, tuple(SP.GROW) + tuple(PARAMS["grow"]["all"]) + ("lumen_sd",) if name in ("grow", "all", "svp", "icp", "dcp") else ())
        else:
            out[name] = value
    return out


def _inside(points: np.ndarray, polygon: np.ndarray, margin: float = 0.0) -> np.ndarray:
    """Whether points lie inside a star-shaped outline about the fovea (grown by margin)."""
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(angle)
    a, r = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
    a = np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi]
    r = np.r_[r[-1], r, r[0]]
    return np.hypot(points[:, 0], points[:, 1]) < np.interp(np.arctan2(points[:, 1], points[:, 0]), a, r) + margin


def drawn_pieces(plan: dict[str, Any], eye: dict[str, Any], rule: Any = None) -> dict[str, np.ndarray]:
    """(Round 3) Every drawn piece passes through this one function before anything else is done with it: before its
    depth is set, before crossing vessels are separated in depth and before a bed is laid. ``rule`` None is the
    identity: the pieces as the plan of the eye has them (the node table of the eye and the cut of section 4 of the
    specification). A rule is a function of the pieces (x, y, parent, radius, vtype, with ``twigs``, ``children``
    and the traits of the eye to read) that returns x, y, parent, radius and vtype of the same length; it may read
    the plan of the eye and nothing of a field, so that two fields cannot answer differently. Only the identity has
    been run (coordinator's note of 13:11: the rule for thin twigs is off by default and not verified)."""
    pieces = {k: plan[k] for k in ("x", "y", "parent", "radius", "vtype")}
    if rule is None:
        return pieces
    changed = rule(dict(pieces, twigs=plan["twigs"], children=plan["children"], traits=eye))
    if any(len(changed[k]) != len(pieces[k]) for k in pieces):
        raise ValueError("a rule for drawn pieces must return as many pieces as it was given")
    return {k: changed[k] for k in pieces}


def build(seed: int, centre: tuple[float, float], side: float, margin: float = 0.4, params: dict | None = None, halo: float | None = None,
          drawn_rule: Any = None) -> dict[str, Any]:
    """The graph of one field. It is built on the field, its margin and a halo beyond the margin
    (the reach of growth); what is saved is cut to field and margin (assemble.tables)."""
    p = merged(PARAMS, params)
    halo = p["halo"] if halo is None else halo
    start = time.time()
    plan = eye_plan(seed)
    eye = plan["traits"]
    cx, cy = centre
    half = side / 2 + margin + halo
    box = (cx - half, cy - half, cx + half, cy + half)
    save_box = (cx - side / 2 - margin, cy - side / 2 - margin, cx + side / 2 + margin, cy + side / 2 + margin)
    lumen = 1e-3 * eye["lumen_um"]
    net = Net()
    disc = np.asarray(eye["disc"])

    def in_box(x, y, pad=0.0):
        return (np.abs(x - cx) <= half + pad) & (np.abs(y - cy) <= half + pad)

    # ---------------------------------------------------------------- drawn vessels
    drawn = drawn_pieces(plan, eye, drawn_rule)
    x, y, parent, radius, vtype = drawn["x"], drawn["y"], drawn["parent"], drawn["radius"], drawn["vtype"]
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

    def icp_node_depth(x_, y_, ea_, eb_, chain_, chain_hash_, end_a_, end_b_, held_):
        """Round 3, second version (after the judging of the first: two planes grown apart were thin and broken in sparse
        eyes, left the thickness the layer model gives the bed and ran through the deep bed). The intermediate bed is one
        net again, grown as in sprouts, and its third dimension lies in its depth alone: every vessel between two
        junctions keeps to one of two levels of the bed's thickness (a hash of the vessel's name), every junction to one
        of the two (a hash of its 1 um cell), and a vessel whose level is not that of its junction runs obliquely over
        its first ``icp_level_run`` mm. The levels are shares of the thickness that the layer model gives the bed
        (z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl, specification 2.2) less ``icp_keep_um`` at either limit, so a
        centre never lies outside it. Loops close across the levels, hardly ever within one."""
        n_ = len(x_)
        degree_ = np.bincount(np.r_[ea_, eb_], minlength=n_)
        end_ = (degree_ != 2) | held_
        seg_ = np.hypot(x_[ea_] - x_[eb_], y_[ea_] - y_[eb_])
        strand_level = np.where(H.hash01(tissue, H.STREAMS["planes"], chain_hash_, 21) < 0.5, -1.0, 1.0)
        ci_, cj_ = H.cell_names(x_, y_)
        node_level = np.where(H.hash01(tissue, H.STREAMS["planes"], ci_, cj_, 22) < 0.5, -1.0, 1.0)
        chain_of = np.zeros(n_, np.int64)
        chain_of[ea_] = chain_
        chain_of[eb_] = chain_
        own = strand_level[chain_of]
        length_ = np.bincount(chain_, seg_, minlength=len(chain_hash_))[chain_of]
        ends_ = np.flatnonzero(end_)
        level = own.copy()
        if len(ends_) and len(ea_):
            graph_ = coo_matrix((np.r_[seg_, seg_], (np.r_[ea_, eb_], np.r_[eb_, ea_])), shape=(n_, n_)).tocsr()
            near_, _, src_ = dijkstra(graph_, directed=True, indices=ends_, min_only=True, return_predecessors=True)
            ok_ = np.isfinite(near_) & ~end_
            src_ = np.where(ok_, src_, 0)
            ca_, cb_ = end_a_[chain_of], end_b_[chain_of]
            other_ = np.where(src_ == ca_, cb_, ca_)
            far_ = np.maximum(length_ - near_, 0.0)
            run_ = p["icp_level_run"]
            # the same number whichever of two ends at one distance is called the near one
            pull = (node_level[src_] - own) * (1.0 - _smoothstep(np.where(ok_, near_, 1.0) / run_)) + (node_level[np.maximum(other_, 0)] - own) * (1.0 - _smoothstep(np.where(ok_, far_, 1.0) / run_)) * (other_ >= 0)
            level = np.where(ok_, np.clip(own + pull, -1.0, 1.0), own)
        level = np.where(end_, node_level, level)
        lay = L.layers(x_, y_, eye)
        keep_ = 1e-3 * p["icp_keep_um"]
        top_, bottom_ = lay["z_gcl_ipl"] + 0.6 * lay["ipl"] + keep_, lay["z_ipl_inl"] + 0.45 * lay["inl"] - keep_
        half_ = np.maximum(0.5 * (bottom_ - top_), 0.0)
        share_, wave_ = p["icp_levels"]
        z = 0.5 * (top_ + bottom_) + half_ * np.clip(share_ * level + wave_ * depth_noise(x_, y_, 1), -1.0, 1.0)
        w = np.maximum(_smoothstep((1e3 * lay["inner"] - eye["t_crit"] - p["icp_from_um"]) / 30.0), far_from_fovea(x_, y_))
        return (1 - w) * (depth_one(lay) - 0.002) + w * z

    def depth_dcp(px, py):
        lay = L.layers(px, py, eye)
        return lay["z_inl_opl"] + 1e-3 * (-1.0 + p["dcp_spread_um"] * depth_noise(px, py, 2))

    bed_nodes: dict[str, dict[str, np.ndarray]] = {}
    grow_stats: dict[str, dict] = {}
    roles = dict(ARTERY=ARTERY, VEIN=VEIN, CAPILLARY=CAPILLARY, MESH=MESH, A1=A1, V1=V1, RING=RING, BORDER=BORDER)
    step = {**SP.GROW, **p["grow"]["all"]}["step"]
    tissue = H.seed_key(seed)

    def lumen_at(px, py, salt):
        """Radius of a capillary that is named by the 1 um cell of a place."""
        ci, cj = H.cell_names(px, py)
        return 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * H.hash_normal(tissue, H.STREAMS["lumen"], ci, cj, salt)), 0.62, 1.45)

    class Specials:
        """Where the units of the eye meet a bed: points where arterioles enter it ("source") and
        venules leave it ("drain"), the vessels of a unit between such points, and the sprouts
        that leave them."""

        def __init__(self) -> None:
            self.xy: list[np.ndarray] = []
            self.ident: list[int] = []
            self.what: list[int] = []
            self.port: list[bool] = []
            self.capture: list[bool] = []
            self.links: list[tuple] = []
            self.sprouts: list[tuple] = []  # (point, angle, free steps, steps as a vessel of its unit, which vessel, number at the point)
            self.arm_attrs: list[tuple] = []  # (radius, kind, role, unit)
            self.numbers: dict[int, int] = {}

        def add(self, point, what, limit=0, ident=-1, port=False) -> int:
            self.xy.append(np.asarray(point, float))
            self.ident.append(int(ident))
            self.what.append({"drain": 1, "source": 2, "pass": 0}[what])
            self.port.append(bool(port))
            self.capture.append(True)
            return len(self.xy) - 1

        def link(self, a, b, radius, kind, bed, role, unit, before=-1, after=-1) -> None:
            self.links.append((a, b, radius, kind, bed, role, unit, before, after))

        def sprout(self, row, angle, free=0, arm_steps=0, attr=-1, stays=False) -> None:
            number = self.numbers.get(row, 0)
            self.numbers[row] = number + 1
            self.sprouts.append((row, float(angle), int(free), int(arm_steps), int(attr), number, bool(stays)))

        def arms(self, origin_index, what, count, length, limit, radius, kind, bed, role, unit, salt, avoid=None):
            """Short vessels of a unit that leave a point into its bed: sprouts whose first steps
            (``length``) are that vessel."""
            origin = self.xy[origin_index]
            ci, cj = H.cell_names(origin[0], origin[1])
            phase = 2 * np.pi * float(H.hash01(tissue, H.STREAMS["place"], ci, cj, int(salt)))
            if avoid is not None:  # the first arm points away from this place
                phase = float(np.arctan2(origin[1] - avoid[1], origin[0] - avoid[0]))
            self.arm_attrs.append((float(radius), int(kind), int(role), int(unit)))
            attr = len(self.arm_attrs) - 1
            for k in range(count):
                angle = phase + 2 * np.pi * k / count + 0.5 * (float(H.hash01(tissue, H.STREAMS["place"], ci, cj, int(salt), k + 1)) - 0.5)
                self.sprout(origin_index, angle, 0, max(1, int(round(length / step))), attr)

    def polar(polygon):
        """A closed line round the fovea as radius against angle."""
        angle = np.arctan2(polygon[:, 1], polygon[:, 0])
        order = np.argsort(angle)
        a_, r_ = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
        return np.r_[a_[-1] - 2 * np.pi, a_, a_[0] + 2 * np.pi], np.r_[r_[-1], r_, r_[0]]

    def edge_barrier(px, py, line, band, shift):
        """Margin before an inner edge of a bed: depth 1 lies ``(1 - shift) * band`` inside the line."""
        r = np.hypot(px, py)
        limit = np.interp(np.arctan2(py, px), line[0], line[1])
        safe = np.maximum(r, 1e-9)
        return (limit + shift * band - r) / band, px / safe, py / safe

    def disc_barrier(px, py, band):
        d = np.hypot(px - disc[0], py - disc[1])
        safe = np.maximum(d, 1e-9)
        return (0.98 * eye["disc_radius"] + band - d) / band, (px - disc[0]) / safe, (py - disc[1]) / safe

    def deepest(*parts):
        depth, ox, oy = parts[0]
        for d2, nx_, ny_ in parts[1:]:
            use = d2 > depth
            depth, ox, oy = np.where(use, d2, depth), np.where(use, nx_, ox), np.where(use, ny_, oy)
        return np.maximum(depth, 0.0), ox, oy

    axis_noise = H.Noise(tissue, H.STREAMS["axis"], tuple(p["axis_lengths"]), components=6)
    patch_noise = H.Noise(tissue, H.STREAMS["density_noise"], tuple(p["density_lengths"]), components=3)
    rim_noise = H.Noise(tissue, H.STREAMS["rim"], tuple(p["axis_rim_lengths"]))

    def noise_axis(px, py, component, weight):
        """An axis that is the tissue's own: two smooth fields are the two parts of its doubled angle."""
        ca, cb = axis_noise(px, py, 2 * component), axis_noise(px, py, 2 * component + 1)
        angle = 0.5 * np.arctan2(cb, ca)
        return np.cos(angle), np.sin(angle), weight * np.clip(np.hypot(ca, cb), 0.0, 1.0)

    def edge_axes(px, py, line, weight, ring_bed=True):
        """At the edge of the avascular zone the vessels of the superficial bed run along the edge; outside that rim,
        and in the deeper beds up to their inner edge, they run towards the fovea."""
        r = np.maximum(np.hypot(px, py), 1e-9)
        lo_, hi_ = p["axis_radial_reach"]
        limit = np.interp(np.arctan2(py, px), line[0], line[1])
        rim_lo, rim_hi = p["axis_rim"]
        beyond = _smoothstep((r - limit - rim_lo) / (rim_hi - rim_lo)) if ring_bed else np.ones(np.shape(r))
        weight_across = weight * p["axis_across"] if ring_bed else weight
        share = np.clip(p["axis_rim_share"][0] + p["axis_rim_share"][1] * rim_noise(px, py), 0.0, 1.0)  # arcs along the edge in places, not all round
        near_ring = _smoothstep((r - limit - p["axis_rim_from"][0]) / (p["axis_rim_from"][1] - p["axis_rim_from"][0])) if ring_bed else 1.0  # (round 3) no pull along the edge right behind the ring: no second ring
        along = (-py / r, px / r, weight * near_ring * (1.0 - beyond) * np.where(r - limit < p["axis_rim_always"], 1.0, share))
        across = (px / r, py / r, weight_across * beyond * (1.0 - _smoothstep((r - limit - lo_) / (hi_ - lo_))))
        if not ring_bed:  # a deeper bed: a pull round the fovea instead (deep slabs of real scans: lines run round it rather than to it)
            return [(-py / r, px / r, weight * (1.0 - _smoothstep((r - limit - lo_) / (hi_ - lo_))))]
        return [along, across]

    def patch(px, py, component):
        """Density is a little uneven over the field (waves of a quarter to two thirds of a millimetre)."""
        return np.exp(p["density_noise"] * np.clip(patch_noise(px, py, component), -2.0, 2.0))

    # tangent of every drawn vessel at its nodes (it points towards the root)
    tan_x, tan_y = np.zeros(tree_nodes), np.zeros(tree_nodes)
    if len(a):
        ddx, ddy = tx[b] - tx[a], ty[b] - ty[a]
        norm = np.maximum(np.hypot(ddx, ddy), 1e-12)
        for ends in (a, b):
            np.add.at(tan_x, ends, ddx / norm)
            np.add.at(tan_y, ends, ddy / norm)
        norm = np.maximum(np.hypot(tan_x, tan_y), 1e-12)
        tan_x, tan_y = tan_x / norm, tan_y / norm

    def edge_sites(polygon, rim_fn, band, every):
        """Places on the inner edge of a bed, at every ``every``-th point of its edge line, set where a tip settles
        in the margin before the edge. One that is still without a vessel after the first wave of growth sends a
        sprout each way along the edge."""
        pts = polygon[::every]
        r = np.hypot(pts[:, 0], pts[:, 1])
        ux, uy = pts[:, 0] / r, pts[:, 1] / r
        for _ in range(3):  # out to where the margin is half deep (the depth falls by 1 / band per mm)
            depth, _, _ = rim_fn(r * ux, r * uy)
            r = r + (depth - 0.5) * band
        inside = in_box(r * ux, r * uy, 0.07)
        return dict(x=(r * ux)[inside], y=(r * uy)[inside], hx=-uy[inside], hy=ux[inside])

    def twig_places(u, reach):
        return [n for n, s in zip(u["twig"], u["along"]) if s <= reach]

    # ---------------------------------------------------------------- superficial bed
    def svp_density(px, py):
        return _piecewise(np.hypot(px, py), p["svp_fall"]) ** 2 * rise(px, py, "svp", 0.0)

    def on_lattice(fn):
        """A function of the place, laid down once on the lattice of the axes and read there."""
        table = LatticeField(pad_box, p["axis_pitch"], lambda px, py: (fn(px, py),))
        return lambda px, py: table(px, py)[0]

    zone_line = polar(ring) if fovea_near else None

    def dip(px, py, name):
        """(Round 3, second version) Less length is asked for in a band outside the zone, where the bed came out fuller
        than farther out (judge A, fault 7: a hump of the superficial bed 0.4 to 0.8 mm from the centre in every design;
        the places on the many twigs that end round the zone send sprouts on top of those of the lattice). The band is
        measured from the declared outline: (depth, from, deepest at, gone at) in mm outside it."""
        depth_, lo_, mid_, hi_ = p["foveal_dip"][name]
        if zone_line is None or depth_ <= 0.0:
            return 1.0
        outside_ = np.hypot(px, py) - np.interp(np.arctan2(py, px), zone_line[0], zone_line[1])
        return 1.0 - depth_ * _smoothstep((outside_ - lo_) / (mid_ - lo_)) * (1.0 - _smoothstep((outside_ - mid_) / (hi_ - mid_)))

    svp_length = on_lattice(lambda px, py: p["length"]["svp"] * density_eye * eye["density_bed"][SUPERFICIAL] * _piecewise(np.hypot(px, py), p["svp_fall"])
                            * rise(px, py, "svp", 0.0) ** p["rise_power"]["svp"] * patch(px, py, 0) * dip(px, py, "svp"))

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
            gap_ = 0.8 / np.sqrt(max(svp_base * float(svp_density(np.array([u["x"]]), np.array([u["y"]]))[0]), 1.0))
            kept = [places[0]]
            for n_ in places[1:]:
                if np.hypot(x[n_] - x[kept[-1]], y[n_] - y[kept[-1]]) >= gap_:
                    kept.append(n_)
            u["svp_places"] = kept
    svp_sources = np.unique(np.array([n for u in feeding for n in u["svp_places"]], np.int64))
    svp_drain_nodes = np.unique(np.array([n for u in draining for n in u["svp_places"]], np.int64))
    # A large vessel near the disc rides high in a thick fibre layer and the superficial sheet passes
    # far beneath it: there it leaves no gap in the sheet. ``below`` is how far the sheet lies under
    # the lower wall of each drawn vessel.
    below = depth_svp(tx, ty) - (t_depth + t_radius)
    near_sheet = np.clip(1.0 - (below - 0.03) / 0.04, 0.0, 1.0)  # 1 within 30 um, 0 beyond 70 um
    # how far from its axis a drawn vessel keeps the sprouts of the superficial bed: an artery by its
    # capillary-free zone, a vein by a narrow strip
    band_v = p["vessel_band"]
    # Round 3, the seam: only an artery keeps the superficial bed away, by a sleeve of its radius and the clearance
    # of the eye (specification 3.2, step 3, and 3.3). A twig (a pathway vessel: the last unbranched stretch of a
    # tree) under 15 um has none, a kept artery under 12 um has none, the sleeve is whole from 20 um; veins have
    # none. No sleeve within 50 um of the ring. The clearance is wider and narrower along the vessel by a noise of
    # the tissue.
    twig_child = np.zeros(len(x), bool)
    for chain_ in plan["twigs"].values():
        twig_child[chain_[:-1]] = True
    twig_node = np.zeros(tree_nodes, bool)
    twig_node[a[twig_child[tree_child]]] = True
    (lo_k, hi_k), (lo_t, hi_t) = p["sleeve_kept_um"], p["sleeve_twig_um"]
    share_s = np.where(twig_node, np.clip((t_diam_um - lo_t) / (hi_t - lo_t), 0.0, 1.0), np.clip((t_diam_um - lo_k) / (hi_k - lo_k), 0.0, 1.0))
    ring_line = polar(ring) if fovea_near else None
    f_ring = np.ones(tree_nodes)
    if ring_line is not None:
        outside = np.hypot(tx, ty) - np.interp(np.arctan2(ty, tx), ring_line[0], ring_line[1])
        f_ring = _smoothstep((outside - p["sleeve_from_ring"][0]) / (p["sleeve_from_ring"][1] - p["sleeve_from_ring"][0]))
    sleeve_noise = H.Noise(tissue, H.STREAMS["sleeve"], tuple(p["sleeve_ragged"][1:]))
    clearance = 1e-3 * p["sleeve_scale"] * eye["free_zone_um"] * (1.0 + p["sleeve_ragged"][0] * np.clip(sleeve_noise(tx, ty), -2.0, 2.0))
    zone_all = np.zeros(tree_nodes)
    zone_all[art] = ((t_radius + clearance) * share_s * near_sheet * f_ring)[art]
    sleeve = np.flatnonzero(zone_all > t_radius + 1e-3 * p["sleeve_least_um"])  # (a sleeve narrower than a few um beside the wall keeps nothing away)
    sleeve_xy = np.column_stack([tx[sleeve], ty[sleeve]])
    sleeve_tree = cKDTree(sleeve_xy) if len(sleeve) else None
    band_s = p["sleeve_band"]
    ven_xy = np.column_stack([tx[ven], ty[ven]])

    def sleeve_barrier(q):
        if sleeve_tree is None:
            zero = np.zeros(len(q))
            return zero, zero, zero
        d, j = sleeve_tree.query(q, distance_upper_bound=0.2)
        ok = np.isfinite(d)
        jj = np.minimum(j, len(sleeve) - 1)
        zone = zone_all[sleeve[jj]]
        safe = np.maximum(np.where(ok, d, 1.0), 1e-9)
        return np.where(ok, (zone + band_s - safe) / band_s, 0.0), (q[:, 0] - sleeve_xy[jj, 0]) / safe, (q[:, 1] - sleeve_xy[jj, 1]) / safe

    def svp_stop(px, py):
        """The seam beside an artery: a tip that would enter the sleeve ends (no capillary runs along its border)."""
        return sleeve_barrier(np.column_stack([np.asarray(px, float), np.asarray(py, float)]))[0] >= 1.0

    in_sleeve = svp_stop(tx, ty)  # drawn nodes inside the sleeve of an artery (the artery's own nodes among them): no place there

    def svp_barrier(px, py):
        px, py = np.asarray(px, float), np.asarray(py, float)
        q = np.column_stack([px, py])
        parts = [disc_barrier(px, py, band_v), sleeve_barrier(q)]
        if ring_line is not None:
            parts.append(edge_barrier(px, py, ring_line, p["ring_band"], p["ring_shift"]))
        return deepest(*parts)

    # The superficial sheet passes under a drawn vessel that it meets without a place: its depth there is at least the
    # lower wall of the vessel, the widest capillary and a gap (specification 3.2, step 10).
    all_tree = cKDTree(np.column_stack([tx, ty])) if tree_nodes else None
    under = t_depth + t_radius + 0.5 * lumen * 1.5 + 1e-3 * p["under_gap_um"]

    def depth_svp_clear(px, py):
        z = depth_svp(px, py)
        if all_tree is None:
            return z
        d, j = all_tree.query(np.column_stack([px, py]), distance_upper_bound=0.08)
        ok = np.isfinite(d)
        jj = np.minimum(j, tree_nodes - 1)
        w = np.where(ok, 1.0 - _smoothstep((np.where(ok, d, 1.0) - t_radius[jj] - 1e-3 * p["under_reach_um"][0]) / (1e-3 * (p["under_reach_um"][1] - p["under_reach_um"][0]))), 0.0)
        return np.maximum(z, z + (under[jj] - z) * w)

    def svp_warp(px, py):
        """The ring and what joins it take little of the waviness of the tissue, so that nothing is pushed into the zone."""
        if ring_line is None:
            return np.ones(np.shape(px))
        outside_ = np.hypot(px, py) - np.interp(np.arctan2(py, px), ring_line[0], ring_line[1])
        return p["ring_warp"] + (1.0 - p["ring_warp"]) * _smoothstep((outside_ - p["ring_warp_reach"][0]) / (p["ring_warp_reach"][1] - p["ring_warp_reach"][0]))

    def av_axis(px, py, weight):
        """The direction from the nearest drawn artery to the nearest drawn vein: capillaries bridge the gap between them."""
        if not (len(art) and len(ven)) or weight <= 0:
            return []
        q = np.column_stack([px, py])
        da, ja = art_tree.query(q, distance_upper_bound=p["axis_av_reach"])
        dv, jv = ven_tree.query(q, distance_upper_bound=p["axis_av_reach"])
        ok = np.isfinite(da) & np.isfinite(dv)
        ja, jv = np.minimum(ja, len(art) - 1), np.minimum(jv, len(ven) - 1)
        da, dv = np.maximum(np.where(ok, da, 1.0), 1e-9), np.maximum(np.where(ok, dv, 1.0), 1e-9)
        gx = (px - art_xy[ja, 0]) / da - (px - ven_xy[jv, 0]) / dv
        gy = (py - art_xy[ja, 1]) / da - (py - ven_xy[jv, 1]) / dv
        g_ = np.maximum(np.hypot(gx, gy), 1e-9)
        return [(gx / g_, gy / g_, np.where(ok, 0.5 * g_, 0.0) * weight)]

    def svp_axis_raw(px, py):
        """Across the gap from the artery to the vein beside it; along the rim of the zone, and towards the fovea outside the rim."""
        parts = [noise_axis(px, py, 0, p["axis_noise"]["svp"])] + av_axis(px, py, p["axis_av"]["svp"])
        if ring_line is not None:
            parts += edge_axes(px, py, ring_line, p["axis_radial"]["svp"])
        return blend_axes(parts)

    svp_axis = LatticeField(pad_box, p["axis_pitch"], svp_axis_raw)

    def place_sprouts(special, row, node, count):
        """Capillaries leave a place on a twig to both sides, at its tip forward."""
        base = np.arctan2(tan_y[node], tan_x[node])
        ci, cj = H.cell_names(tx[node], ty[node])
        free = int(np.ceil((zone_all[node] + band_v) / step)) + 2
        at_tip = is_tip_node[node]
        for k in range(count):
            u01 = float(H.hash01(tissue, H.STREAMS["place"], ci, cj, 20 + k))
            sign = 1.0 if (k % 2 == 0) == (float(H.hash01(tissue, H.STREAMS["place"], ci, cj, 19)) < 0.5) else -1.0
            if at_tip:
                angle = base + np.pi + sign * np.deg2rad(25.0 + 30.0 * u01)
            else:
                angle = base + sign * np.deg2rad(75.0 + 30.0 * u01)
            special.sprout(row, angle, free)

    is_tip_node = np.zeros(tree_nodes, bool)
    tips_here = originals[plan["children"][originals] == 0]
    is_tip_node[gid[tips_here]] = True
    svp_special = Specials()
    for n_ in svp_drain_nodes:
        if in_sleeve[gid[n_]]:
            continue
        row = svp_special.add((x[n_], y[n_]), "drain", p["branches"]["svp_drain"], gid[n_], port=True)
        place_sprouts(svp_special, row, gid[n_], p["branches"]["svp_drain"])
    for n_ in svp_sources:
        if in_sleeve[gid[n_]]:
            continue
        row = svp_special.add((x[n_], y[n_]), "source", p["branches"]["svp_feed"], gid[n_], port=True)
        place_sprouts(svp_special, row, gid[n_], p["branches"]["svp_feed"])
    # Where no draining twig is within reach, capillaries enter a larger vein beside them directly:
    # places along such veins, named by the lattice cell that holds them.
    in_sheet = below < 0.005  # the lumen of the vessel reaches the sheet
    big_ven = big_ven[in_sheet[big_ven]]
    ci, cj = H.cell_names(tx[big_ven], ty[big_ven])
    spare = big_ven[H.hash01(tissue, H.STREAMS["place"], ci, cj, 15) < p["spare_drains"][0] * np.sqrt(svp_density(tx[big_ven], ty[big_ven]))]
    for node in spare:
        if in_sleeve[node]:
            continue
        row = svp_special.add((tx[node], ty[node]), "drain", 1, node, port=True)
        place_sprouts(svp_special, row, node, 1)

    # A thin terminal twig of a unit that meets the superficial bed takes capillaries anywhere along its last
    # stretch: a sprout that reaches it fuses with it. And a terminal twig that reaches the rim of the zone is
    # part of the ring: the arcs of the ring fuse with it.
    taken = set(int(v) for v in svp_special.ident)
    for u in units:
        if "S" not in u["pattern"] or len(u["twig"]) < 2:
            continue
        on_twig = np.unique(a[np.isin(tree_child, np.array(u["twig"][:-1], np.int64))])
        near_tip = np.hypot(tx[on_twig] - u["x"], ty[on_twig] - u["y"]) <= p["twig_reach"]
        for node in on_twig[near_tip & (t_diam_um[on_twig] < p["twig_ports_under_um"]) & ~in_sleeve[on_twig]]:
            if int(node) not in taken:
                taken.add(int(node))
                svp_special.add((tx[node], ty[node]), "drain" if u["vtype"] == VEIN else "source", 0, node, port=True)
    if ring_line is not None:
        twig_children = np.array(sorted({n for u in units for n in u["twig"][:-1]}), np.int64)
        on_twig = np.unique(a[np.isin(tree_child, twig_children)])
        rim_depth, _, _ = edge_barrier(tx[on_twig], ty[on_twig], ring_line, p["ring_band"], p["ring_shift"])
        for node in on_twig[(rim_depth > -p["ring_twig_reach"] / p["ring_band"]) & ~in_sleeve[on_twig]]:
            if int(node) not in taken:
                taken.add(int(node))
                svp_special.add((tx[node], ty[node]), "drain" if t_type[node] == VEIN else "source", 0, node, port=True)
        # Round 3, the terminal ring: one closed chain of capillary laid on the outline of the zone (a little outside
        # it), a function of the eye. Tips that arrive fuse with it; nothing of any bed stands inside it.
        chord = np.hypot(*(ring - np.roll(ring, 1, axis=0)).T).sum()
        n_ring = max(24, int(round(chord / step)))
        k_ring = np.arange(n_ring)
        ang_ring = -np.pi + 2 * np.pi * (k_ring + 0.5) / n_ring
        r_ring = np.interp(ang_ring, ring_line[0], ring_line[1]) + p["ring_offset"]
        rx_, ry_ = r_ring * np.cos(ang_ring), r_ring * np.sin(ang_ring)
        there = in_box(rx_, ry_, 0.07)
        ring_rows = np.full(n_ring, -1, np.int64)
        for k in np.flatnonzero(there):
            ring_rows[k] = svp_special.add((rx_[k], ry_[k]), "pass", 0, -1, port=True)
        arc = k_ring // p["ring_arc_nodes"]  # one lumen per arc of the chain
        ring_radius = 0.5 * lumen * p["grow"]["all"]["lumen_base"] * np.clip(np.exp(p["lumen_sd"] * H.hash_normal(tissue, H.STREAMS["ring_lumen"], arc)), 0.62, 1.45)
        for k in np.flatnonzero(there & np.roll(there, -1)):
            svp_special.link(ring_rows[k], ring_rows[(k + 1) % n_ring], ring_radius[k], CAPILLARY, SUPERFICIAL, RING, -1)
        # vessels leave the ring outward at places that a hash of the node of the chain names, at an angle to the radius
        spoke = H.hash01(tissue, H.STREAMS["ring_lumen"], k_ring, 1) < step / p["ring_spoke_every"]
        for k in np.flatnonzero(there & spoke):
            # (round 3, second version) it leaves obliquely, to one side or the other: within ``ring_spoke_dev_deg`` of the radius it
            # made spokes on the ring (judge A, fault 7: cos^2 to the radius 0.65 in the first 30 um; the tracings have 0.34)
            lo_deg, hi_deg = p["ring_spoke_lean_deg"]
            side_ = 1.0 if float(H.hash01(tissue, H.STREAMS["ring_lumen"], int(k), 3)) < 0.5 else -1.0
            lean_ = side_ * np.deg2rad(lo_deg + (hi_deg - lo_deg) * float(H.hash01(tissue, H.STREAMS["ring_lumen"], int(k), 2)))
            svp_special.sprout(ring_rows[k], float(ang_ring[k] + lean_), 1)
    centre_face = (0.0, 0.0) if fovea_near and abs(cx) < half and abs(cy) < half else None
    grow_box = pad_box

    def svp_rim(px, py):
        return edge_barrier(np.asarray(px, float), np.asarray(py, float), ring_line, p["ring_band"], p["ring_shift"])

    # ---------------------------------------------------------------- intermediate and deep bed
    def off(u, salt, reach=0.014):
        ci_, cj_ = H.cell_names(u["x"], u["y"])
        ang = 2 * np.pi * float(H.hash01(tissue, H.STREAMS["place"], ci_, cj_, 30 + int(salt)))
        return np.array([u["x"] + reach * np.cos(ang), u["y"] + reach * np.sin(ang)])

    def exists(point, edge, extra):
        if np.hypot(point[0] - disc[0], point[1] - disc[1]) < 1.03 * eye["disc_radius"]:
            return False
        return not (fovea_near and _inside(np.asarray(point)[None, :], edge, extra)[0])

    def has_icp(point):
        return exists(point, icp_edge, 0.02) and icp_density(point[0], point[1], p) > 0.04

    edge_noise = H.Noise(tissue, H.STREAMS["edge"], tuple(p["edge_rough_lengths"]), components=2)

    def inner_rim(edge_line, band, shift, rough, component):
        """The inner edge of a deeper bed is ragged: its margin lies nearer or farther by a noise of the tissue."""
        def fn(px, py):
            px, py = np.asarray(px, float), np.asarray(py, float)
            depth, ox, oy = edge_barrier(px, py, edge_line, band, shift)
            return depth + rough / band * np.clip(edge_noise(px, py, component), -2.0, 2.0), ox, oy
        return fn

    def inner_barrier(rim_fn):
        def fn(px, py):
            px, py = np.asarray(px, float), np.asarray(py, float)
            parts = [disc_barrier(px, py, band_v)]
            if rim_fn is not None:
                parts.append(rim_fn(px, py))
            if ring_line is not None:  # (round 3) no deeper bed nearer the declared outline of the zone than ``zone_keep_deep``, however ragged its own edge is
                r_ = np.hypot(px, py)
                safe_ = np.maximum(r_, 1e-9)
                parts.append(((np.interp(np.arctan2(py, px), ring_line[0], ring_line[1]) + p["zone_keep_deep"] + band_v - r_) / band_v, px / safe_, py / safe_))
            return deepest(*parts)
        return fn

    icp_line = polar(icp_edge) if fovea_near else None
    dcp_line = polar(dcp_edge) if fovea_near else None

    icp_length = on_lattice(lambda px, py: p["length"]["icp"] * density_eye * eye["density_bed"][INTERMEDIATE] * np.sqrt(icp_density(px, py, p))
                            * rise(px, py, "icp", p["icp_from_um"]) ** p["rise_power"]["icp"] * patch(px, py, 1) * dip(px, py, "icp"))
    dcp_length = on_lattice(lambda px, py: p["length"]["dcp"] * density_eye * eye["density_bed"][DEEP] * _piecewise(np.hypot(px, py), p["dcp_fall"])
                            * rise(px, py, "dcp", p["dcp_from_um"]) ** p["rise_power"]["dcp"] * patch(px, py, 2))

    def icp_axis_raw(px, py):
        parts = [noise_axis(px, py, 1, p["axis_noise"]["icp"])] + av_axis(px, py, p["axis_av"]["icp"])
        if icp_line is not None:
            parts += edge_axes(px, py, icp_line, p["axis_around"]["icp"], ring_bed=False)
        return blend_axes(parts)

    icp_rim = inner_rim(icp_line, p["edge_band"]["icp"], p["edge_shift"], p["edge_rough"]["icp"], 0) if fovea_near else None
    dcp_rim = inner_rim(dcp_line, p["edge_band"]["dcp"], p["edge_shift"], p["edge_rough"]["dcp"], 1) if fovea_near else None
    icp_barrier, dcp_barrier = inner_barrier(icp_rim), inner_barrier(dcp_rim)
    least = p["grow"]["all"]["least_length"]

    def below_exists(barrier_fn, length_fn):
        """Where a sprout may leave its plane: where the bed below stands."""
        return lambda px, py: (barrier_fn(px, py)[0] <= 0.0) & (length_fn(px, py) >= least)

    grow_bed(key=tissue, net=net, name="svp", label=SUPERFICIAL, box=grow_box, length_fn=svp_length, depth_fn=depth_svp_clear, barrier=svp_barrier,
             axis=svp_axis, special=svp_special, p=p, lumen=lumen, roles=roles, centre=centre_face, stats=grow_stats, out=bed_nodes,
             inner_limit=None if ring_line is None else (lambda angle: np.interp(angle, ring_line[0], ring_line[1])),
             can_dive=below_exists(icp_barrier, icp_length), stop=svp_stop, warp_fn=svp_warp)

    def above(names):
        """Where a vessel of a bed above is within reach of a tip that arrives at the inner edge of its own bed."""
        pts = [bed_nodes[n_]["xy"] for n_ in names if n_ in bed_nodes and len(bed_nodes[n_]["xy"])]
        if not pts:
            return None, None, None
        ids_ = np.concatenate([bed_nodes[n_]["id"] for n_ in names if n_ in bed_nodes and len(bed_nodes[n_]["xy"])])
        tree_ = cKDTree(np.vstack(pts))
        return (lambda px, py: np.isfinite(tree_.query(np.column_stack([px, py]), distance_upper_bound=p["rise_reach"])[0])), tree_, ids_

    def tie_rises(name, tree_, ids_):
        """The capillary from the end of a sprout at the inner edge of a deeper bed up to the bed above."""
        if name not in bed_nodes or tree_ is None:
            return
        r_ = bed_nodes[name]["rises"]
        if len(r_["x"]) == 0:
            return
        d, j = tree_.query(np.column_stack([r_["x"], r_["y"]]), distance_upper_bound=p["rise_reach"] * 1.0001)
        ok = np.isfinite(d)
        net.add_links(ids_[j[ok]], r_["id"][ok], lumen_at(r_["x"][ok], r_["y"][ok], 12), CAPILLARY, CONNECTING, BRIDGE)

    def take_dives(special, upper, what, plane=None):
        """The sprouts that left the bed above arrive here: each goes on in this plane from the place below its end.
        ``plane``: of the two planes of the intermediate bed the one that the 1 um cell of the place names."""
        d = bed_nodes[upper]["dives"]
        pick = np.arange(len(d["x"]))
        if plane is not None and len(pick):
            ci_, cj_ = H.cell_names(d["x"], d["y"])
            pick = pick[(H.hash01(tissue, H.STREAMS["planes"], ci_, cj_, 3) < 0.5) == (plane == 0)]
        rows = []
        for k in pick:
            row = special.add((d["x"][k], d["y"][k]), what)
            special.sprout(row, float(np.arctan2(d["hy"][k], d["hx"][k])))
            rows.append(row)
        return np.array(rows, np.int64), {key: d[key][pick] for key in d}

    def tie_dives(rows, d, ids_):
        """The capillary between the two planes."""
        if ids_ is None or len(rows) == 0:
            return
        ok = ids_[rows] >= 0
        net.add_links(d["id"][ok], ids_[rows][ok], lumen_at(d["x"][ok], d["y"][ok], 11), CAPILLARY, CONNECTING, BRIDGE)

    a1_r, v1_r, a2_r, a3_r, v2_r, v3_r = (0.5 * lumen * p[k] for k in ("a1", "v1", "a2", "a3", "v2", "v3"))
    icp_special, dcp_special = Specials(), Specials()
    icp_arrivals = take_dives(icp_special, "svp", "pass")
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
    icp_up = above(("svp",))
    icp_axis = LatticeField(pad_box, p["axis_pitch"], icp_axis_raw)
    deep_below = below_exists(dcp_barrier, dcp_length)
    icp_ids = grow_bed(key=tissue, net=net, name="icp", label=INTERMEDIATE, box=grow_box, length_fn=icp_length, depth_fn=depth_icp,
                       barrier=icp_barrier, axis=icp_axis, special=icp_special, p=p, lumen=lumen, roles=roles, centre=centre_face,
                       stats=grow_stats, out=bed_nodes, inner_limit=None if icp_line is None else (lambda angle: np.interp(angle, icp_line[0], icp_line[1])),
                       can_dive=deep_below, rim=icp_rim, rise=icp_up[0] if fovea_near else None, depth_nodes=icp_node_depth)
    tie_dives(*icp_arrivals, icp_ids)
    tie_rises("icp", icp_up[1], icp_up[2])
    dcp_arrivals = [take_dives(dcp_special, "icp", "source")]  # the deep bed is fed from the intermediate bed

    # the collecting venule of a deep unit: from where it begins to the foot of its ascent
    swirl_of: list[float] = []
    foot_of: list[np.ndarray] = []
    for u in draining:
        if not u["deep"]:
            continue
        begin, foot = np.asarray(u["vortex"], float), u["foot"]
        span = np.hypot(*(foot - begin))
        count = max(1, int(np.ceil(span / step))) if span > 1e-6 else 0
        ci_, cj_ = H.cell_names(begin[0], begin[1])
        s_ = np.linspace(0.0, 1.0, count + 1)[:, None]
        bow = 0.12 * span * (2 * float(H.hash01(tissue, H.STREAMS["vortex"], ci_, cj_, 4)) - 1.0)
        normal = np.array([-(foot - begin)[1], (foot - begin)[0]]) / max(span, 1e-9)
        path = begin + s_ * (foot - begin) + bow * np.sin(np.pi * s_) * normal
        rows = [dcp_special.add(q, "drain", p["branches"]["dcp_start"] if k == 0 else p["branches"]["dcp_path"]) for k, q in enumerate(path)]
        widths = np.linspace(p["collecting_begins"] * v3_r, v3_r, max(len(rows) - 1, 1))
        for k in range(len(rows) - 1):
            dcp_special.link(rows[k], rows[k + 1], widths[k], VEIN, DEEP, COLLECTING, u["index"])
        dcp_special.arms(rows[0], "drain", p["arms"]["dcp_drain"][0], p["arms"]["dcp_drain"][1], 2, v1_r, VEIN, DEEP, V1, u["index"], 43.0,
                         foot if span > 1e-6 else None)
        if span > 1e-6 and p["arms"]["dcp_foot"][0] > 0:  # (round 3) short venules at the foot too: capillaries converge on the foot itself
            dcp_special.arms(rows[-1], "drain", p["arms"]["dcp_foot"][0], p["arms"]["dcp_foot"][1], 2, v1_r, VEIN, DEEP, V1, u["index"], 45.0, begin)
        u["deep_rows"] = rows
        swirl_of += [np.deg2rad(p["swirl_deg"]) * (2 * float(H.hash01(tissue, H.STREAMS["swirl"], ci_, cj_)) - 1.0)] * len(rows)
        foot_of += [np.asarray(foot, float)] * len(rows)
    dcp_drains = np.array([q for q, w in zip(dcp_special.xy, dcp_special.what) if w == 1]).reshape(-1, 2)
    dcp_drain_tree = cKDTree(dcp_drains) if len(dcp_drains) else None
    swirl_of = np.array(swirl_of, float)
    foot_of = np.array(foot_of, float).reshape(-1, 2)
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
        ci_, cj_ = H.cell_names(places[:, 0], places[:, 1])
        for k in np.argsort(-d - 0.02 * H.hash01(tissue, H.STREAMS["place"], ci_, cj_, 8), kind="stable"):
            if d[k] > p["apart"] and all(np.hypot(*(places[k] - q)) > 0.08 for q in chosen):
                chosen.append(places[k])
            if len(chosen) == want:
                break
        for q in chosen:
            row = dcp_special.add(q, "source", p["branches"]["dcp_feed"])
            dcp_special.arms(row, "source", p["arms"]["dcp_feed"][0], p["arms"]["dcp_feed"][1], 2, a1_r, ARTERY, DEEP, A1, u["index"], 44.0,
                             dcp_drains[dcp_drain_tree.query(q)[1]])
            u["landing_rows"].append(row)

    def dcp_axis_raw(px, py):
        """Towards the collecting venule of the place, with the turn of that venule's lobule."""
        parts = [noise_axis(px, py, 2, p["axis_noise"]["dcp"])]
        if dcp_drain_tree is not None:
            d, j = dcp_drain_tree.query(np.column_stack([px, py]), distance_upper_bound=p["axis_vortex_reach"][1])
            ok = np.isfinite(d)
            j = np.minimum(j, len(dcp_drains) - 1)
            safe = np.maximum(np.where(ok, d, 1.0), 1e-9)
            # (round 3) a capillary heads for the collecting venule and leans down it, to the foot of its ascent: ribs
            # that join the stem at an acute angle and an order about the foot that holds out to the reach of the venule
            nx_, ny_ = (dcp_drains[j, 0] - px) / safe, (dcp_drains[j, 1] - py) / safe
            fx_, fy_ = foot_of[j, 0] - px, foot_of[j, 1] - py
            fn_ = np.maximum(np.hypot(fx_, fy_), 1e-9)
            lean_ = p["axis_foot_lean"]
            gx_, gy_ = (1.0 - lean_) * nx_ + lean_ * fx_ / fn_, (1.0 - lean_) * ny_ + lean_ * fy_ / fn_
            gn_ = np.maximum(np.hypot(gx_, gy_), 1e-9)
            vx, vy = SP._rotate(gx_ / gn_, gy_ / gn_, swirl_of[j] * np.clip(safe / 0.15, 0.0, 1.0))
            lo_, hi_ = p["axis_vortex_reach"]
            weight = p["axis_vortex"] * (1.0 - _smoothstep((safe - lo_) / (hi_ - lo_))) * np.clip(safe / 0.03, 0.0, 1.0)
            parts.append((vx, vy, np.where(ok, weight, 0.0)))
        if dcp_line is not None:
            parts += edge_axes(px, py, dcp_line, p["axis_around"]["dcp"], ring_bed=False)
        return blend_axes(parts)

    dcp_up = above(("icp", "svp"))
    dcp_ids = grow_bed(key=tissue, net=net, name="dcp", label=DEEP, box=grow_box, length_fn=dcp_length, depth_fn=depth_dcp,
                       barrier=dcp_barrier, axis=LatticeField(pad_box, p["axis_pitch"], dcp_axis_raw),
                       special=dcp_special, p=p, lumen=lumen, roles=roles, centre=centre_face, stats=grow_stats, out=bed_nodes,
                       inner_limit=None if dcp_line is None else (lambda angle: np.interp(angle, dcp_line[0], dcp_line[1])), rim=dcp_rim,
                       rise=dcp_up[0] if fovea_near else None)
    for arrivals in dcp_arrivals:
        tie_dives(*arrivals, dcp_ids)
    tie_rises("dcp", dcp_up[1], dcp_up[2])

    # ---------------------------------------------------------------- the vessels that tie the units to the beds
    for u in draining:
        tip_id = gid[u["tip"]]
        upper = tip_id  # where the ascending venule of the deep unit ends
        if u["icp_drain"] is not None and icp_ids[u["icp_row"]] >= 0:
            net.add_links(icp_ids[u["icp_row"]], tip_id, v2_r, VEIN, CONNECTING, UP, u["index"])
            upper = icp_ids[u["icp_row"]]
        if u["deep"] and dcp_ids is not None and dcp_ids[u["deep_rows"][-1]] >= 0:
            net.add_links(dcp_ids[u["deep_rows"][-1]], upper, v3_r, VEIN, CONNECTING, UP, u["index"])
            u["vortex_node"] = int(dcp_ids[u["deep_rows"][0]])
    for u in feeding:
        tip_id = gid[u["tip"]]
        upper = tip_id
        if u["hub"] is not None and icp_ids[u["hub_row"]] >= 0:
            net.add_links(tip_id, icp_ids[u["hub_row"]], a3_r, ARTERY, CONNECTING, DOWN, u["index"])
            upper = icp_ids[u["hub_row"]]
        for row in u["landing_rows"]:
            if dcp_ids is not None and dcp_ids[row] >= 0:
                net.add_links(upper, dcp_ids[row], a2_r, ARTERY, CONNECTING, DOWN, u["index"])

    # ---------------------------------------------------------------- capillaries between the beds
    if "icp" in bed_nodes:
        bed_nodes["icp2"] = bed_nodes["icp"]  # (the name under which the ties of bare twig tips look for the intermediate bed)
    trees = {n: cKDTree(b_["xy"]) if len(b_["xy"]) else None for n, b_ in bed_nodes.items()}
    lengths = dict(svp=svp_length, icp=icp_length, dcp=dcp_length)

    def chosen_nodes(nodes, per_mm2, length_fn, salt):
        """Nodes of a bed, so many per mm^2, chosen by the lattice cell that holds each."""
        ci_, cj_ = H.cell_names(nodes["xy"][:, 0], nodes["xy"][:, 1])
        share = per_mm2 * step / np.maximum(length_fn(nodes["xy"][:, 0], nodes["xy"][:, 1]), 1.0)
        return H.hash01(tissue, H.STREAMS["bridge"], ci_, cj_, salt) < share

    def bridges(lower, upper, per_mm2, salt, reach=0.045):
        if lower not in bed_nodes or upper not in bed_nodes or trees[upper] is None or trees[lower] is None:
            return
        low, top = bed_nodes[lower], bed_nodes[upper]
        pick = np.flatnonzero(chosen_nodes(low, per_mm2, lengths[lower], salt) | (low["chain"] & chosen_nodes(low, p["bridges_edge"] * lengths[lower](low["xy"][:, 0], low["xy"][:, 1]), lengths[lower], salt + 1)))
        d, j = trees[upper].query(low["xy"][pick], distance_upper_bound=reach)
        ok = np.isfinite(d)
        la, lb = low["id"][pick[ok]], top["id"][j[ok]]
        q = low["xy"][pick[ok]]
        net.add_links(lb, la, lumen_at(q[:, 0], q[:, 1], salt), CAPILLARY, CONNECTING, BRIDGE)

    if True:  # beside the sprouts that leave their plane: capillaries between beds at hashed places, as in units
        bridges("icp", "svp", p["bridges"]["svp_icp"], 11)
        bridges("dcp", "icp", p["bridges"]["icp_dcp"], 13)
        # the deep bed hangs below the intermediate one: capillaries come down to places of its units far
        # from their venule, from the side of the intermediate bed that is nearer to an arteriole
        if "dcp" in bed_nodes and "icp" in bed_nodes and trees["icp"] is not None and trees["dcp"] is not None:
            low, top = bed_nodes["dcp"], bed_nodes["icp"]
            per_mm2, far = p["deep_inlets"]
            pick = np.flatnonzero((low["cost"] > far) & chosen_nodes(low, per_mm2, dcp_length, 15))
            near = trees["icp"].query_ball_point(low["xy"][pick], 0.06)
            for k, found in zip(pick, near):
                if found:
                    found = sorted(found)
                    best = found[int(np.argmax(top["lean"][found]))]
                    q = low["xy"][k]
                    net.add_links(top["id"][best], low["id"][k], lumen_at(q[:1], q[1:], 16)[0], CAPILLARY, CONNECTING, BRIDGE)

    # (Round 3, second version) The superficial bed is kept whole across an artery with a sleeve (judge A, fault 6: what
    # lies behind an artery that leaves the field fell off the bed). At places along such an artery that a hash of the
    # 1 um cell of its node names (about one per ``under_artery_every`` mm), one capillary of the bed passes under it:
    # from the vessel of the bed that stands nearest beyond the sleeve on one side to the nearest on the other, through
    # a node under the artery that lies below its wall, the widest capillary and a gap.
    under_made = 0
    if sleeve_tree is not None and p["under_artery_every"] > 0 and trees.get("svp") is not None:
        ci_, cj_ = H.cell_names(tx[sleeve], ty[sleeve])
        chosen = sleeve[H.hash01(tissue, H.STREAMS["tie"], ci_, cj_, 31) < 0.75 * p["tree_piece"] / p["under_artery_every"]]
        svp_nodes = bed_nodes["svp"]
        for node in chosen:
            ends_ = []
            for sign in (1.0, -1.0):
                reach_ = zone_all[node] + p["under_artery_probe"]
                q_ = np.array([tx[node] - sign * reach_ * tan_y[node], ty[node] + sign * reach_ * tan_x[node]])
                d_, j_ = trees["svp"].query(q_, distance_upper_bound=p["under_artery_reach"])
                ends_.append(int(svp_nodes["id"][j_]) if np.isfinite(d_) else -1)
            if min(ends_) < 0 or ends_[0] == ends_[1]:
                continue
            at_x, at_y = tx[node : node + 1], ty[node : node + 1]
            mid_ = net.add_nodes(at_x, at_y, np.maximum(depth_svp(at_x, at_y), under[node]), p["ring_warp"])
            radius_ = lumen_at(at_x, at_y, 19)
            net.add_links(np.array([ends_[0]]), mid_, radius_, CAPILLARY, SUPERFICIAL, MESH)
            net.add_links(mid_, np.array([ends_[1]]), radius_, CAPILLARY, SUPERFICIAL, MESH)
            under_made += 1
    grow_stats["capillaries_under_an_artery"] = under_made

    # ---------------------------------------------------------------- radial peripapillary capillaries
    # (stage "dead") bed0 "none": no bed of the nerve fibre layer is laid; the removal sees the three beds and what joins them, as it will in the package
    rpc_count = _radial_capillaries(net, seed, eye, p, pad_box, units, plan, gid, tx, ty, t_radius, t_diam_um, bed_nodes, trees, lumen, svp_drain_nodes) if p["bed0"] == "before" else 0

    import nfl as NF
    import wire

    tip_ids = gid[tips_here]
    net.finish()
    # (stage "both", the judge's probe) per link: a piece that the mended bed of the nerve fibre layer made
    net.bed0_made = np.zeros(len(net.links["a"]), bool)
    if p["bed0"] == "mended" and p["bed0_order"] == "first":
        # ORDER "first": the bed is laid when the three grown beds stand, BEFORE the removal; nothing is flagged as left standing yet
        # (net.left_on_no_way does not exist), so the bed lands on every vessel of the superficial bed that growth left
        grow_stats["nfl"] = NF.lay(net=net, seed=seed, key=tissue, eye=eye, p=p, box=box, save_box=save_box, tree_nodes=tree_nodes, tip_node=is_tip_node, bed1=bed_nodes.get("svp"))
        rpc_count = grow_stats["nfl"].get("capillaries", {}).get("traced", 0)
        net.bed0_made = np.r_[net.bed0_made, np.ones(len(net.links["a"]) - len(net.bed0_made), bool)]
    t_wire = time.time()
    wiring = wire.prune_dead(net, tree_nodes, t_type, ARTERY, VEIN, TREE, box=box, save_box=save_box, check_shrink=tuple(p["prune_check_shrink"]), reach=p["prune_reach"],
                             wide=p["dead_wide"], wide_reach=p["dead_wide_reach"], join_reach=p["join_reach"], tie_reach=p["join_tie_reach"], policy=p["join_policy"],
                             t_radius=t_radius, lumen_at=lumen_at, tie_radius=(0.5 * lumen * p["a1"], 0.5 * lumen * p["v1"]),
                             labels=dict(CAPILLARY=CAPILLARY, CONNECTING=CONNECTING, SUPERFICIAL=SUPERFICIAL, BRIDGE=BRIDGE, MESH=MESH, A1=A1, V1=V1, DOWN=DOWN, UP=UP),
                             only_saved=p["join_only_saved"], barriers={SUPERFICIAL: svp_barrier, INTERMEDIATE: icp_barrier, DEEP: dcp_barrier}, join_every=p["join_every"],
                             # (stage "dead") the capillary under an artery of this file (``under_artery_every``), for the removal to make where a part of the bed is cut off:
                             # the nodes of arteries with a sleeve, how far the sleeve reaches, the tangent, where the nearest vessel is looked for, and the depth under the artery
                             seam=dict(nodes=sleeve, zone=zone_all, tan_x=tan_x, tan_y=tan_y, probe=p["under_artery_probe"], reach=p["under_artery_reach"], warp=p["ring_warp"],
                                       depth=lambda nodes_: np.maximum(depth_svp(tx[nodes_], ty[nodes_]), under[nodes_])),
                             bed0_made=net.bed0_made, bed0_in_graph=p["bed0_in_graph"])
    wiring["seconds"] = round(time.time() - t_wire, 2)
    wiring.update(wire.tie_bare_tips(net, tip_ids[tip_ids >= 0], t_type, bed_nodes, trees, p, lumen,
                                     dict(svp=SUPERFICIAL, icp2=CONNECTING, dcp=CONNECTING), dict(ARTERY=ARTERY, VEIN=VEIN, A1=A1, V1=V1, DOWN=DOWN, UP=UP)))
    grow_stats["wiring"] = wiring
    if p["bed0"] == "mended" and p["bed0_order"] == "after":
        # ORDER "after" (as in octa/round3/nfl2/build/proto/field.py): the bed is laid when the removal has run and the bare tips are tied
        grow_stats["nfl"] = NF.lay(net=net, seed=seed, key=tissue, eye=eye, p=p, box=box, save_box=save_box, tree_nodes=tree_nodes, tip_node=is_tip_node, bed1=bed_nodes.get("svp"))
        rpc_count = grow_stats["nfl"].get("capillaries", {}).get("traced", 0)
    grow_stats["bed0"] = dict(bed0=p["bed0"], order=p["bed0_order"] if p["bed0"] == "mended" else None, in_graph=p["bed0_in_graph"] if (p["bed0"], p["bed0_order"]) == ("mended", "first") else None,
                              revive=bool(p["nfl"]["revive"]) if p["bed0"] == "mended" else None)
    return dict(
        net=net, plan=plan, eye=eye, units=units, gid=gid, tree_links=len(tree_child), tree_child=tree_child, tree_nodes=tree_nodes,
        box=box, save_box=save_box, centre=centre, side=side, margin=margin, halo=halo, ring=ring, icp_edge=icp_edge, dcp_edge=dcp_edge, crossings=crossings,
        bed_nodes=bed_nodes, params=p, seconds_geometry=time.time() - start, rpc_count=rpc_count, spare_drains=spare, grow_stats=grow_stats,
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
    if p["rpc_length_range"] is None:
        length = mean_length * np.exp(p["rpc_length"][1] * ndtri_clip(_hash01(seeds[:, 0], seeds[:, 1], 21.0)))
    else:  # (round 3, second version) a length between two limits (specification 3.6, item 2): no capillary of a millimetre and more, whose two far ends decided whether it exists
        length = p["rpc_length_range"][0] + (p["rpc_length_range"][1] - p["rpc_length_range"][0]) * _hash01(seeds[:, 0], seeds[:, 1], 21.0)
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
            # (round 2: the nodes in reach are put in an order that is the tissue's, so that equal leans and the
            # choice of "the first" do not depend on the field; the first is the nearest)
            near = [mesh_tree.query_ball_point(ends[k], p["rpc_join"]) for k in range(2)]
            near = [sorted(near[k], key=lambda i: (float(np.hypot(*(mesh["xy"][i] - ends[k]))), float(mesh["xy"][i, 0]), float(mesh["xy"][i, 1]))) for k in range(2)]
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
