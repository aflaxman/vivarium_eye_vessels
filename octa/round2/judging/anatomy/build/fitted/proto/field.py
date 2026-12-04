"""One field of one eye: the drawn vessels with depth, the units, the four beds.

Round 2 ("fitted"): the superficial, the intermediate and the deep bed and the terminal ring are
foams between islands of tissue (pattern.py). The drawn vessels and their depth, the units of
the plan, the layer model, the outline of the zone and the bed of the nerve fibre layer are
those of the prototype "units" (field_units.py.txt is its file as it was).
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

import layers as L
import pattern as PT
import tissue as T
from beds import (
    A1, ARTERY, BORDER, BRIDGE, CAPILLARY, COLLECTING, CONNECTING, DEEP, DOWN, FITTED, INTERMEDIATE, MESH, NFL_BED, PARAMS,
    RING, RPC, STREAMS, SUPERFICIAL, TREE, UP, V1, VEIN, Net, _hash01, _piecewise, _smoothstep, fibre_direction,
    free_zone, icp_density,
)
from plan import eye_plan

BUILD_PAD = 0.30  # mm round the box on which the beds are made, so that the box holds what every field would hold
# kinds of seams (cells that are no islands)
ZONE, ARTERY_KEPT, ARTERY_TWIG, VEIN_TWIG, VEIN_KEPT, STEM = range(6)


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


def _radius_at(polygon: np.ndarray, theta: np.ndarray) -> np.ndarray:
    """Radius of a star-shaped outline about the fovea in the directions theta."""
    angle = np.arctan2(polygon[:, 1], polygon[:, 0])
    order = np.argsort(angle)
    a, r = angle[order], np.hypot(polygon[order, 0], polygon[order, 1])
    a = np.r_[a[-1] - 2 * np.pi, a, a[0] + 2 * np.pi]
    r = np.r_[r[-1], r, r[0]]
    return np.interp(theta, a, r)


def _inside(points: np.ndarray, polygon: np.ndarray, margin: float = 0.0) -> np.ndarray:
    """Whether points lie inside a star-shaped outline about the fovea (grown by margin)."""
    return np.hypot(points[:, 0], points[:, 1]) < _radius_at(polygon, np.arctan2(points[:, 1], points[:, 0])) + margin


def _polyline(points: np.ndarray, step: float) -> np.ndarray:
    """Points every ``step`` (or less) along the straight pieces through ``points``."""
    out = [points[:1]]
    for k in range(len(points) - 1):
        span = float(np.hypot(*(points[k + 1] - points[k])))
        count = max(1, int(np.ceil(span / step)))
        s = (np.arange(1, count + 1) / count)[:, None]
        out.append(points[k] + s * (points[k + 1] - points[k]))
    return np.vstack(out)


def build(seed: int, centre: tuple[float, float], side: float, margin: float = 0.6, params: dict | None = None) -> dict[str, Any]:
    params = dict(params or {})
    f = dict(FITTED, **params.pop("fitted", {}))
    pat = dict(PT.PATTERN, **params.pop("pattern", {}))
    p = dict(PARAMS, **params)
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

    # ---------------------------------------------------------------- drawn vessels (units)
    x, y, parent, radius, vtype = plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"]
    site = plan["site"]
    near = in_box(x, y, BUILD_PAD + 0.12)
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
    # a whole-number name for every point of a drawn vessel: its place in nanometres (the node table is the eye's)
    t_key = np.round(tx * 1e6).astype(np.int64) * 40000003 + np.round(ty * 1e6).astype(np.int64)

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

    # ---------------------------------------------------------------- the units of the field (units)
    terminals, pattern = plan["terminals"], plan["pattern"]
    here = np.flatnonzero(in_box(x[terminals], y[terminals], BUILD_PAD) & (gid[terminals] >= 0))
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
                          key=int(site[tip]) if site[tip] >= 0 else int(10**7 + tip)))
    feeding = [u for u in units if u["vtype"] == ARTERY]
    draining = [u for u in units if u["vtype"] == VEIN]

    # ---------------------------------------------------------------- noise fields and shared helpers
    depth_noise = T.Noise(seed, STREAMS["depth"], (0.06, 0.25), components=3)
    ring = outline(eye, seed, 0.0, p["ring_spacing"], p["ring_wobble"])
    ring_fine = outline(eye, seed, 0.0, 0.010, p["ring_wobble"])
    icp_edge = outline(eye, seed, p["icp_from_um"], 0.040, p["ring_wobble"])
    dcp_edge = outline(eye, seed, p["dcp_from_um"], 0.042, p["ring_wobble"])
    fovea_near = (abs(cx) - half < 1.3 + BUILD_PAD) and (abs(cy) - half < 1.3 + BUILD_PAD)
    density_eye = eye["density"]
    a1_r, v1_r, a2_r, a3_r, v2_r, v3_r = (0.5 * lumen * p[k] for k in ("a1", "v1", "a2", "a3", "v2", "v3"))

    def lumen_of(stream, key1, key2):
        """Radius of a capillary: the lumen of the eye times a factor fixed by the name of the vessel."""
        z = PT.hash_normal(seed, stream + PT.S_LUMEN, key1, key2)
        return 0.5 * lumen * np.clip(np.exp(p["lumen_sd"] * z), 0.62, 1.45)

    def far_from_fovea(px, py):  # 0 on the foveal slope, 1 where its rules no longer apply
        lo_, hi_ = p["foveal_reach"]
        return _smoothstep((np.hypot(px, py) - lo_) / (hi_ - lo_))

    def rise(px, py, name, start_um):
        """Share of the cells of a bed that exist: it fills in outward from its inner edge."""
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

    def depth_dcp(px, py):
        lay = L.layers(px, py, eye)
        return lay["z_inl_opl"] + 1e-3 * (-1.0 + p["dcp_spread_um"] * depth_noise(px, py, 2))

    # ---------------------------------------------------------------- the pattern of a bed
    bed_nodes: dict[str, dict[str, np.ndarray]] = {}
    pending: dict[str, dict[str, np.ndarray]] = {}
    report: dict[str, Any] = {}

    def direction_fields(name, edge, inner_axis_weight):
        """The axis and the aspect of the islands of a bed where only the tissue gives them: a
        smooth random direction, and along the inner edge of the bed near it. Returned as a
        vector whose angle is twice the axis and whose length is the aspect less one."""
        waves = T.Noise(seed, STREAMS[name] + 900, f["axis_waves"], components=2)
        mean, at_edge = f["aspect"][name], f["aspect_edge"][name]
        lo_, hi_ = f["edge_reach"]

        def vector(q):
            vx, vy = waves(q[:, 0], q[:, 1], 0), waves(q[:, 0], q[:, 1], 1)
            strength = np.clip(np.hypot(vx, vy) / 1.2533, 0.0, 1.8)  # 1 on average; 0 where the field has no direction
            norm = np.maximum(np.hypot(vx, vy), 1e-9)
            ux, uy = (mean - 1.0) * strength * vx / norm, (mean - 1.0) * strength * vy / norm
            if fovea_near and inner_axis_weight > 0:
                theta = np.arctan2(q[:, 1], q[:, 0])
                outside = np.hypot(q[:, 0], q[:, 1]) - _radius_at(edge, theta)
                w = inner_axis_weight * f["edge_weight"][name] * (1.0 - _smoothstep((outside - lo_) / (hi_ - lo_)))
                along = 2.0 * (theta + 0.5 * np.pi)
                ux = (1 - w) * ux + w * (at_edge - 1.0) * np.cos(along)
                uy = (1 - w) * uy + w * (at_edge - 1.0) * np.sin(along)
            return ux, uy

        return vector

    def finish_fields(name, label, length_fn, vector_fn, kind_fn):
        patch = T.Noise(seed, STREAMS[name] + 910, f["patch"][1])
        base = f["length"][name] * density_eye * eye["density_bed"][label]
        patch_sd = f["patch"][0][name]

        def fields(q):
            ux, uy = vector_fn(q)
            aspect = np.clip(1.0 + np.hypot(ux, uy), 1.0, f["aspect_most"])
            axis = 0.5 * np.arctan2(uy, ux)
            length = base * length_fn(q[:, 0], q[:, 1]) * np.exp(patch_sd * patch(q[:, 0], q[:, 1]) - 0.5 * patch_sd**2)
            kind = kind_fn(q)
            n = PT.islands_for_length(np.maximum(length, 1e-9), aspect, pat)
            n = np.where((length < 0.02 * base) | (kind == 2), 0.0, n)
            return dict(n=n, aspect=aspect, axis=axis, kind=kind)

        return fields

    def make_bed(name, label, fields, depth_fn, seams, seam_class, seam_node, seam_points=None, seam_point_node=None):
        """The foam of one bed and what becomes of it at the seams.

        ``seam_class`` and ``seam_node`` per seam: what the seam is (ZONE ... STEM) and the node of the
        net that a capillary which enters it is tied to (-1: the nearest of ``seam_points``).
        Leaves the vessels of the bed in ``pending[name]`` and its junctions in ``bed_nodes[name]``.
        """
        stream = STREAMS[name]
        mesh = PT.bed_mesh(seed, stream, box, fields, pat, seams, pad=BUILD_PAD)
        v, ea, eb, left, right = mesh["vertex"], mesh["a"], mesh["b"], mesh["left"], mesh["right"]
        nv = len(v)
        cell_seam, cell_empty = mesh["cell_seam"], mesh["cell_empty"]
        n_cells = len(cell_empty)
        cls = np.full(n_cells, -1, np.int64)
        target = np.full(n_cells, -1, np.int64)
        if seams is not None and len(seam_class):
            is_seam = cell_seam >= 0
            cls[is_seam] = seam_class[cell_seam[is_seam]]
            target[is_seam] = seam_node[cell_seam[is_seam]]
        vessel_cell = cls > ZONE  # a drawn vessel or a stem
        zone_cell = cls == ZONE
        # --- capillaries that reach a vessel: the vertices between one vessel cell and two other cells
        corner = mesh["vertex_cells"]
        cv = vessel_cell[corner]
        one = cv.sum(axis=1) == 1
        which = np.argmax(cv, axis=1)
        rows = np.arange(nv)
        xcell = corner[rows, which]
        c1, c2 = corner[rows, (which + 1) % 3], corner[rows, (which + 2) % 3]
        rib_end = one & (c1 != c2) & ~(cell_empty[c1] & cell_empty[c2])
        on_ring = rib_end & (zone_cell[c1] | zone_cell[c2])
        share = np.zeros(nv)
        join_of = np.array([0.0, f["join"]["artery"], f["join"]["artery_twig"], f["join"]["vein_twig"], f["join"]["vein"], 1.0])
        share[rib_end] = join_of[cls[xcell[rib_end]]]
        joined = rib_end & ((PT.hash01(seed, stream + PT.S_TIE, mesh["vertex_name"]) < share) | on_ring)
        # --- a cell keeps its capillary along a vessel when one of the two ends of that capillary does not enter the vessel
        open_cell = np.zeros(n_cells, bool)
        loose = rib_end & ~joined
        open_cell[c1[loose]] = True
        open_cell[c2[loose]] = True
        lv, rv = vessel_cell[left], vessel_cell[right]
        along_vessel = lv != rv
        bed_side = np.where(lv, right, left)
        keep = np.where(along_vessel, open_cell[bed_side], ~(lv & rv))
        ea, eb, left, right = ea[keep], eb[keep], left[keep], right[keep]
        along_vessel = along_vessel[keep]
        role = np.full(len(ea), MESH, np.int64)
        role[zone_cell[left] | zone_cell[right]] = RING
        role[(cell_empty[left] != cell_empty[right]) & (role != RING) & ~along_vessel] = BORDER
        role[along_vessel] = BORDER
        # --- blind ends go; a vertex with a tie may hold one capillary
        alive = PT.without_blind_ends(nv, ea, eb, np.ones(len(ea), bool), joined)
        ea, eb, left, right, role = ea[alive], eb[alive], left[alive], right[alive], role[alive]
        degree = np.bincount(np.r_[ea, eb], minlength=nv)
        joined &= degree >= 1
        v = PT.relax(v, ea, eb, np.ones(nv, bool), rounds=f["relax_rounds"], pull2=0.5)
        used = np.flatnonzero(degree > 0)
        ids = np.full(nv, -1, np.int64)
        ids[used] = net.add_nodes(v[used, 0], v[used, 1], depth_fn(v[used, 0], v[used, 1]), f["waviness"][name])
        key = mesh["cell_key"]
        one_ = key[left, 0] * 2097169 + key[left, 1]
        two_ = key[right, 0] * 2097169 + key[right, 1]
        k1, k2 = np.minimum(one_, two_), np.maximum(one_, two_)
        # --- ties: from the end of a capillary to the vessel it enters
        tie_v = np.flatnonzero(joined)
        tie_cell = xcell[tie_v]
        tie_node = target[tie_cell].copy()
        if seam_points is not None and len(seam_points) and (tie_node < 0).any():
            lost = tie_node < 0
            _, j = cKDTree(seam_points).query(v[tie_v[lost]])
            tie_node[lost] = seam_point_node[j]
        ok = tie_node >= 0
        tie_v, tie_cell, tie_node = tie_v[ok], tie_cell[ok], tie_node[ok]
        tie_cls = cls[tie_cell]
        arterial = np.isin(tie_cls, (ARTERY_KEPT, ARTERY_TWIG))
        res = dict(
            a=np.r_[ids[ea], np.where(arterial, tie_node, ids[tie_v])],
            b=np.r_[ids[eb], np.where(arterial, ids[tie_v], tie_node)],
            radius=np.r_[lumen_of(stream, k1, k2), np.where(arterial, a1_r, v1_r) * np.ones(len(tie_v))],
            kind=np.full(len(ea) + len(tie_v), CAPILLARY, np.int64),
            role=np.r_[role, np.where(arterial, A1, V1)],
            key1=np.r_[k1, mesh["vertex_name"][tie_v]],
            key2=np.r_[k2, np.full(len(tie_v), 1 << 41)],
            sway=np.r_[np.zeros(len(ea)), np.full(len(tie_v), 0.5 * f["swing_tie"])],
            bed=np.full(len(ea) + len(tie_v), label, np.int64),
            unit=np.full(len(ea) + len(tie_v), -1, np.int64),
        )
        pending[name] = res
        mesh_vertex = degree > 0
        on_chain = np.zeros(nv, bool)
        chain_edge = role != MESH
        on_chain[ea[chain_edge]] = True
        on_chain[eb[chain_edge]] = True
        bed_nodes[name] = dict(
            xy=v[mesh_vertex], id=ids[mesh_vertex], chain=on_chain[mesh_vertex], name=mesh["vertex_name"][mesh_vertex], degree=degree[mesh_vertex],
            edges=(ids[ea], ids[eb]),
        )
        report[name] = dict(islands=int(mesh["islands"]), vertices=int(mesh_vertex.sum()), ties=int(len(tie_v)), ring_edges=int((role == RING).sum()))
        return mesh

    def lean_of(name, feed_xy, drain_xy):
        """How much nearer to a place where blood enters the bed than to one where it leaves it (mm)."""
        b_ = bed_nodes[name]
        df = cKDTree(feed_xy).query(b_["xy"])[0] if len(feed_xy) else np.full(len(b_["xy"]), 1.0)
        dd = cKDTree(drain_xy).query(b_["xy"])[0] if len(drain_xy) else np.full(len(b_["xy"]), 1.0)
        b_["lean"] = dd - df
        b_["cost"] = dd
        return b_

    def place(name, point, taken=None, apart=0.0, avoid=None, avoid_reach=0.0):
        """The junction of a bed at which a vessel from another bed arrives: the nearest junction of
        three capillaries within reach that is not ``taken`` and not near ``avoid``; row in bed_nodes."""
        b_ = bed_nodes.get(name)
        if b_ is None or len(b_["xy"]) == 0:
            return -1
        if "tree3" not in b_:
            b_["three"] = np.flatnonzero((b_["degree"] >= 3) & ~b_["chain"])
            b_["tree3"] = cKDTree(b_["xy"][b_["three"]]) if len(b_["three"]) else None
        if b_["tree3"] is None:
            return -1
        count = min(12, len(b_["three"]))
        d, j = b_["tree3"].query(np.asarray(point, float), k=count)
        d, j = np.atleast_1d(d), np.atleast_1d(j)
        for dist, jj in zip(d, j):
            if dist > f["place_reach"] * (2.0 if apart else 1.0):
                break
            row = int(b_["three"][jj])
            q = b_["xy"][row]
            if taken is not None and len(taken) and np.min(np.hypot(*(np.asarray(taken) - q).T)) < apart:
                continue
            if avoid is not None and avoid.query(q)[0] < avoid_reach:
                continue
            return row
        return -1

    def widen_at(name, row, radius_, role_):
        """The capillaries of a bed that meet at a place are its precapillary arterioles or postcapillary venules."""
        b_, res = bed_nodes[name], pending[name]
        node = b_["id"][row]
        hit = (res["a"] == node) | (res["b"] == node)
        hit &= np.isin(res["role"], (MESH,))
        res["radius"][hit] = np.maximum(res["radius"][hit], radius_)
        res["role"][hit] = role_

    # ---------------------------------------------------------------- superficial bed
    def svp_length(px, py):
        return _piecewise(np.hypot(px, py), p["svp_fall"]) * np.sqrt(rise(px, py, "svp", 0.0))

    # A large vessel near the disc rides high in a thick fibre layer and the superficial sheet passes far beneath
    # it: there it is no part of the sheet. ``below`` is how far the sheet lies under the lower wall of a vessel.
    below = depth_svp(tx, ty) - (t_depth + t_radius)
    near_sheet = np.clip(1.0 - (below - 0.03) / 0.04, 0.0, 1.0)  # 1 within 30 um, 0 beyond 70 um
    in_sheet = (near_sheet > f["seam_near_sheet"]) & ~on_disc
    seam_idx = np.flatnonzero(in_sheet)
    # Where an arterial and a venous vessel of the node table lie on one line (the engine leaves them in one plexus
    # edge in places), two points of drawn vessels have one place. One cell can stand there: the venous point is taken.
    if len(seam_idx):
        qx, qy = np.round(tx[seam_idx] * 2e3).astype(np.int64), np.round(ty[seam_idx] * 2e3).astype(np.int64)  # half micrometres
        order_ = np.lexsort((-t_type[seam_idx], qy, qx))
        first_ = np.r_[True, (qx[order_][1:] != qx[order_][:-1]) | (qy[order_][1:] != qy[order_][:-1])]
        seam_idx = np.sort(seam_idx[order_[first_]])
    is_art = t_type[seam_idx] == ARTERY
    kept = t_diam_um[seam_idx] >= f["kept_from_um"]
    wall = np.where(is_art, free_zone(t_diam_um[seam_idx], eye, p) * near_sheet[seam_idx], 1e-3 * f["vein_wall_um"])
    clear = t_radius[seam_idx] + wall  # from the axis of the vessel to the nearest capillary of the bed
    # The capillary between a vessel and an island lies half way between them. A vessel with a narrow clearance is a
    # line of points on its axis; one with a wide clearance (an artery with its capillary-free zone) has a line of
    # points on either side as well, so that the islands beside it are as wide as any.
    flank = 1e-3 * f["flank_um"]
    wide = clear > 1.5 * flank
    svp_seam_gap = np.where(wide, 2.0 * flank, 2.0 * clear)
    svp_seam_class = np.where(is_art, np.where(kept, ARTERY_KEPT, ARTERY_TWIG), np.where(kept, VEIN_KEPT, VEIN_TWIG))
    seam_xy = np.column_stack([tx[seam_idx], ty[seam_idx]])
    seam_cell = np.arange(len(seam_idx))
    if wide.any():
        la_, lb_ = net.links["a"][0], net.links["b"][0]  # the pieces of the drawn vessels
        ddx, ddy = tx[lb_] - tx[la_], ty[lb_] - ty[la_]
        norm = np.maximum(np.hypot(ddx, ddy), 1e-12)
        dir_x, dir_y = np.zeros(len(tx)), np.zeros(len(tx))
        dir_x[lb_], dir_y[lb_] = ddx / norm, ddy / norm
        dir_x[la_], dir_y[la_] = ddx / norm, ddy / norm
        w_ = np.flatnonzero(wide)
        off_ = clear[w_] - flank
        nx_, ny_ = -dir_y[seam_idx[w_]], dir_x[seam_idx[w_]]
        base_ = seam_xy[w_]
        seam_xy = np.vstack([seam_xy, base_ + (off_ * nx_)[:, None] * [1, 0] + (off_ * ny_)[:, None] * [0, 1],
                             base_ - (off_ * nx_)[:, None] * [1, 0] - (off_ * ny_)[:, None] * [0, 1]])
        seam_cell = np.r_[seam_cell, w_, w_]
    seam_gap, seam_empty, seam_key = svp_seam_gap, np.ones(len(seam_idx), bool), t_key[seam_idx]
    seam_class, seam_node = svp_seam_class, seam_idx.astype(np.int64)  # the points of drawn vessels are the first nodes of the net
    inset = f["ring_inset"]
    if fovea_near:
        r_fine = np.hypot(ring_fine[:, 0], ring_fine[:, 1])
        zone_line = ring_fine * ((r_fine - inset) / r_fine)[:, None]
        seam_xy = np.vstack([seam_xy, zone_line])
        seam_cell = np.r_[seam_cell, np.full(len(zone_line), len(seam_idx))]
        seam_gap, seam_empty, seam_key = np.r_[seam_gap, 2.0 * inset], np.r_[seam_empty, True], np.r_[seam_key, -7]
        seam_class, seam_node = np.r_[seam_class, ZONE], np.r_[seam_node, -1]
        # A row of cells of the bed stands on the outline: each a straight line between two points a little outside
        # it, of a hashed length. The capillary between the zone and a cell of the row is a piece of the terminal
        # ring: the ring is a polygon of longer and shorter straight sides that lies on the planned outline.
        count_ = len(ring_fine)
        step_ = float(np.hypot(*(ring_fine[1] - ring_fine[0])))
        lo_, hi_ = f["ring_side"]
        row_xy, row_cell, row_keys = [], [], []
        vessel_tree = cKDTree(np.column_stack([tx[seam_idx], ty[seam_idx]])) if len(seam_idx) else None
        k_, n_row = 0, 0
        while k_ < count_ - 2:
            h1 = float(PT.hash01(seed, STREAMS["svp"] + PT.S_RING, n_row, 1))
            h2 = float(PT.hash01(seed, STREAMS["svp"] + PT.S_RING, n_row, 2))
            span_ = max(2, int(round((lo_ + (hi_ - lo_) * h1) / step_)))
            end_ = min(k_ + span_, count_ - 1)
            if count_ - 1 - end_ < 3:
                end_ = count_ - 1
            out_ = inset * (0.8 + 0.9 * h2)
            p0_, p1_ = ring_fine[k_], ring_fine[end_]
            p0_ = p0_ * (1.0 + out_ / np.hypot(*p0_))
            p1_ = p1_ * (1.0 + out_ / np.hypot(*p1_))
            line_ = _polyline(np.array([p0_, p1_]), 0.010)
            if vessel_tree is not None:  # not on a drawn vessel
                d_, j_ = vessel_tree.query(line_)
                line_ = line_[d_ > t_radius[seam_idx][j_] + 0.008]
            if len(line_) >= 2:
                row_xy.append(line_)
                row_cell.append(np.full(len(line_), len(seam_gap) + len(row_keys)))
                row_keys.append(10**6 + n_row)
            k_ = end_ + int(round(f["ring_side_gap"] / step_))
            n_row += 1
        if row_xy:
            seam_xy = np.vstack([seam_xy] + row_xy)
            seam_cell = np.r_[seam_cell, np.concatenate(row_cell)]
            m_ = len(row_keys)
            seam_gap, seam_empty, seam_key = np.r_[seam_gap, np.full(m_, 1.2 * inset)], np.r_[seam_empty, np.zeros(m_, bool)], np.r_[seam_key, row_keys]
            seam_class, seam_node = np.r_[seam_class, np.full(m_, -1)], np.r_[seam_node, np.full(m_, -1)]

    def svp_kind(q):
        kind = np.zeros(len(q), np.int64)
        kind[np.hypot(q[:, 0] - disc[0], q[:, 1] - disc[1]) < 0.98 * eye["disc_radius"]] = 2
        if fovea_near:
            kind[_inside(q, ring_fine, inset)] = 2
        return kind

    svp_fields = finish_fields("svp", SUPERFICIAL, svp_length, direction_fields("svp", ring_fine, 1.0), svp_kind)
    make_bed("svp", SUPERFICIAL, svp_fields, depth_svp,
             dict(xy=seam_xy, cell=seam_cell, gap=seam_gap, empty=seam_empty, key=seam_key), seam_class, seam_node)
    lean_of("svp", np.column_stack([tx[art], ty[art]]), np.column_stack([tx[ven], ty[ven]]))
    svp_drain_nodes = np.unique(np.array([n for u in draining for n in u["twig"][:6]], np.int64))

    # ---------------------------------------------------------------- intermediate bed
    def off(u, salt, reach=0.014):
        ang = 2 * np.pi * float(PT.hash01(seed, STREAMS["turn"], u["key"], salt))
        return np.array([u["x"] + reach * np.cos(ang), u["y"] + reach * np.sin(ang)])

    def absent_kind(edge, pad_in):
        def fn(q):
            kind = np.zeros(len(q), np.int64)
            d_disc = np.hypot(q[:, 0] - disc[0], q[:, 1] - disc[1])
            kind[d_disc < 1.0 * eye["disc_radius"]] = 1
            kind[d_disc < 1.0 * eye["disc_radius"] - 0.2] = 2
            if fovea_near:
                r_ = np.hypot(q[:, 0], q[:, 1])
                edge_r = _radius_at(edge, np.arctan2(q[:, 1], q[:, 0]))
                kind[r_ < edge_r] = 1  # empty islands inside the edge: the bed ends with a ragged border
                kind[r_ < edge_r - pad_in] = 2
            return kind
        return fn

    def exists(point, edge, extra):
        if np.hypot(point[0] - disc[0], point[1] - disc[1]) < 1.03 * eye["disc_radius"]:
            return False
        return not (fovea_near and _inside(np.asarray(point)[None, :], edge, extra)[0])

    def has_icp(point):
        return exists(point, icp_edge, 0.02) and icp_density(point[0], point[1], p) > 0.04

    def icp_length(px, py):
        fall = np.sqrt(icp_density(px, py, p))
        inside = _inside(np.column_stack([px, py]), icp_edge, 0.0) if fovea_near else np.zeros(len(px), bool)
        return fall * np.where(inside, 1.0, np.sqrt(rise(px, py, "icp", p["icp_from_um"])))  # empty islands inside the edge: small, so that the border stays at the edge

    for u in draining:  # beyond the edge of the intermediate bed a venule that would drain it drains the deep bed
        if "I" in u["pattern"] and not u["on_disc"] and not has_icp(off(u, 1)) and np.hypot(u["x"], u["y"]) > p["foveal_reach"][1]:
            u["pattern"] = ("S" if "S" in u["pattern"] else "") + "D"

    def swirl_of(u):
        h_ = float(PT.hash01(seed, STREAMS["dcp"] + PT.S_STEM, u["key"], 90))
        s_ = 1.0 if float(PT.hash01(seed, STREAMS["dcp"] + PT.S_STEM, u["key"], 91)) < 0.5 else -1.0
        return s_ * np.deg2rad(f["stem_swirl"][0] + (f["stem_swirl"][1] - f["stem_swirl"][0]) * h_)

    icp_wanted = [u for u in draining if "I" in u["pattern"] and has_icp(off(u, 1))]
    icp_points = np.array([off(u, 1) for u in icp_wanted]).reshape(-1, 2)
    icp_swirl = np.array([swirl_of(u) for u in icp_wanted])
    icp_point_tree = cKDTree(icp_points) if len(icp_points) else None
    icp_vector0 = direction_fields("icp", icp_edge, 1.0)

    def icp_vector(q):
        ux, uy = icp_vector0(q)
        if icp_point_tree is None:
            return ux, uy
        d, j = icp_point_tree.query(q)
        lo_, hi_ = f["icp_venule_reach"]
        w = 1.0 - _smoothstep((d - lo_) / (hi_ - lo_))
        toward = np.arctan2(icp_points[j, 1] - q[:, 1], icp_points[j, 0] - q[:, 0]) + icp_swirl[j]
        ux = (1 - w) * ux + w * (f["icp_venule_aspect"] - 1.0) * np.cos(2 * toward)
        uy = (1 - w) * uy + w * (f["icp_venule_aspect"] - 1.0) * np.sin(2 * toward)
        return ux, uy

    icp_fields = finish_fields("icp", INTERMEDIATE, icp_length, icp_vector, absent_kind(icp_edge, 0.12))
    make_bed("icp", INTERMEDIATE, icp_fields, depth_icp, None, np.zeros(0, np.int64), np.zeros(0, np.int64))
    icp_taken: list[np.ndarray] = []
    for u in draining:  # the venule of the intermediate bed begins at a junction of the bed under its tip
        u["icp_row"] = -1
        if "I" in u["pattern"] and has_icp(off(u, 1)):
            u["icp_row"] = place("icp", off(u, 1), icp_taken, 0.03)
            if u["icp_row"] >= 0:
                icp_taken.append(bed_nodes["icp"]["xy"][u["icp_row"]])
    icp_drain_xy = np.array(icp_taken).reshape(-1, 2)
    icp_drain_tree = cKDTree(icp_drain_xy) if len(icp_drain_xy) else None
    hub_taken: list[np.ndarray] = []
    for u in feeding:  # the arteriole of a feeding pathway goes down beside its tip, away from the nearest venule
        hub = off(u, 6)
        if icp_drain_tree is not None:
            d, j = icp_drain_tree.query([u["x"], u["y"]])
            if d < 1.5 * p["apart"]:
                away = np.array([u["x"], u["y"]]) - icp_drain_xy[j]
                away = away / max(np.hypot(*away), 1e-6) if d > 1e-6 else np.array([1.0, 0.0])
                hub = np.array([u["x"], u["y"]]) + (p["apart"] - 0.5 * d) * away
        u["hub_row"] = -1
        if not u["on_disc"] and has_icp(hub):
            u["hub_row"] = place("icp", hub, hub_taken, 0.03, icp_drain_tree, 0.06)
            if u["hub_row"] >= 0:
                hub_taken.append(bed_nodes["icp"]["xy"][u["hub_row"]])
    for u in draining:
        if u["icp_row"] >= 0:
            widen_at("icp", u["icp_row"], v1_r, V1)
    for u in feeding:
        if u["hub_row"] >= 0:
            widen_at("icp", u["hub_row"], a1_r, A1)
    lean_of("icp", np.array(hub_taken).reshape(-1, 2), icp_drain_xy)

    # ---------------------------------------------------------------- deep bed: the stems of the collecting venules
    step = f["stem_step"]
    stem_xy: list[np.ndarray] = []
    stem_node: list[np.ndarray] = []
    stem_unit: list[np.ndarray] = []
    stem_seams_gap, stem_seams_key = [], []
    deep_units = []

    def stem_line(points, r_from, r_to, unit_index, first_node=-1, last_node=-1):
        """Nodes and links of one line of a stem, from its far end to where it joins (blood runs that way)."""
        line = _polyline(np.asarray(points, float), step)
        if last_node >= 0:
            line = line[:-1]
        if len(line) == 0:
            return np.zeros(0, np.int64), line
        ids = net.add_nodes(line[:, 0], line[:, 1], depth_dcp(line[:, 0], line[:, 1]), 0.3)
        chain = ids if last_node < 0 else np.r_[ids, last_node]
        widths = np.linspace(r_from, r_to, max(len(chain) - 1, 1))
        if len(chain) > 1:
            net.add_links(chain[:-1], chain[1:], widths, VEIN, DEEP, COLLECTING, unit_index,
                          np.r_[-1, chain[:-2]], np.r_[chain[2:], -1])
        return ids, line

    def bowed(p0, p1, bow, count=6):
        s_ = np.linspace(0.0, 1.0, count + 1)[:, None]
        d_ = p1 - p0
        span_ = max(float(np.hypot(*d_)), 1e-9)
        normal = np.array([-d_[1], d_[0]]) / span_
        return p0 + s_ * d_ + bow * span_ * np.sin(np.pi * s_) * normal

    for u in draining:
        deep = "D" in u["pattern"] and exists(np.asarray(u["vortex"]), dcp_edge, 0.03) and not u["on_disc"]
        u["deep"] = deep
        if not deep:
            continue
        key = u["key"]
        h = lambda salt: float(PT.hash01(seed, STREAMS["dcp"] + PT.S_STEM, key, salt))  # noqa: E731
        begin = np.asarray(u["vortex"], float)
        foot = off(u, 2) if exists(off(u, 2), dcp_edge, 0.0) else begin.copy()
        span = float(np.hypot(*(foot - begin)))
        nodes_u, pts_u = [], []
        if span > 0.03:
            main = bowed(begin, foot, 0.24 * (h(1) - 0.5))
            ids, line = stem_line(main, v2_r, v3_r, u["index"])
            direction = (foot - begin) / span
        else:
            ids = net.add_nodes(foot[:1], foot[1:], depth_dcp(foot[:1], foot[1:]), 0.3)
            line = foot[None, :]
            ang = 2 * np.pi * h(2)
            direction = np.array([np.cos(ang), np.sin(ang)])
        nodes_u.append(ids)
        pts_u.append(line)
        foot_node, begin_node = int(ids[-1]), int(ids[0])
        base = np.arctan2(-direction[1], -direction[0])  # away from the foot
        # arms at the far end
        count_arms, lo_, hi_ = f["stem_arms"]
        count_arms = count_arms if span > 0.06 else count_arms + 1
        for k in range(count_arms):
            spread = (k - 0.5 * (count_arms - 1)) * np.deg2rad(160.0 / count_arms if span > 0.06 else 360.0 / count_arms)
            ang = base + spread + np.deg2rad(30.0) * (h(10 + k) - 0.5)
            length = lo_ + (hi_ - lo_) * h(20 + k)
            tip_ = line[0] + length * np.array([np.cos(ang), np.sin(ang)])
            if not exists(tip_, dcp_edge, 0.0):  # no arm into the hollow of the deep bed
                continue
            ids_a, line_a = stem_line(bowed(tip_, line[0], 0.5 * (h(30 + k) - 0.5)), v1_r, v2_r, u["index"], last_node=begin_node)
            nodes_u.append(ids_a)
            pts_u.append(line_a)
        # side branches along the stem
        count_br, lo_, hi_ = f["stem_branches"]
        if span > 0.10 and len(line) > 6:
            for k in range(count_br):
                s_at = (0.3 + 0.4 * k / max(count_br - 1, 1)) + 0.12 * (h(40 + k) - 0.5)
                j = int(np.clip(round(s_at * (len(line) - 1)), 2, len(line) - 3))
                side_ = 1.0 if (k + int(h(50) < 0.5)) % 2 == 0 else -1.0
                ang = base + side_ * np.deg2rad(110.0 + 30.0 * (h(60 + k) - 0.5))
                # (the branch points away from the foot at 55 to 85 degrees from the stem)
                ang = np.arctan2(direction[1], direction[0]) + np.pi - side_ * np.deg2rad(55.0 + 30.0 * h(60 + k))
                length = lo_ + (hi_ - lo_) * h(70 + k)
                tip_ = line[j] + length * np.array([np.cos(ang), np.sin(ang)])
                if not exists(tip_, dcp_edge, 0.0):
                    continue
                ids_b, line_b = stem_line(bowed(tip_, line[j], 0.5 * (h(80 + k) - 0.5)), v1_r, v2_r, u["index"], last_node=int(ids[j]))
                nodes_u.append(ids_b)
                pts_u.append(line_b)
        u["foot_node"], u["vortex_node"] = foot_node, begin_node
        u["swirl"] = swirl_of(u)
        ids_all, pts_all = np.concatenate(nodes_u), np.vstack(pts_u)
        stem_xy.append(pts_all)
        stem_node.append(ids_all)
        stem_unit.append(np.full(len(ids_all), len(deep_units)))
        stem_seams_gap.append(2.0 * (v3_r + 1e-3 * f["stem_wall_um"]))
        stem_seams_key.append(key)
        deep_units.append(u)
    stem_pts = np.vstack(stem_xy) if stem_xy else np.zeros((0, 2))
    stem_ids = np.concatenate(stem_node) if stem_node else np.zeros(0, np.int64)
    stem_of = np.concatenate(stem_unit) if stem_unit else np.zeros(0, np.int64)
    stem_tree = cKDTree(stem_pts) if len(stem_pts) else None
    swirl = np.array([u["swirl"] for u in deep_units]) if deep_units else np.zeros(0)
    dcp_vector0 = direction_fields("dcp", dcp_edge, 0.6)

    def dcp_vector(q):
        ux, uy = dcp_vector0(q)
        if stem_tree is None:
            return ux, uy
        d, j = stem_tree.query(q)
        lo_, hi_ = f["stem_reach"]
        w = 1.0 - _smoothstep((d - lo_) / (hi_ - lo_))
        toward = np.arctan2(stem_pts[j, 1] - q[:, 1], stem_pts[j, 0] - q[:, 0]) + swirl[stem_of[j]]
        ux = (1 - w) * ux + w * (f["stem_aspect"] - 1.0) * np.cos(2 * toward)
        uy = (1 - w) * uy + w * (f["stem_aspect"] - 1.0) * np.sin(2 * toward)
        return ux, uy

    def dcp_length(px, py):
        fall = _piecewise(np.hypot(px, py), p["dcp_fall"])
        if stem_tree is not None:  # the bed is denser round its venules than between them
            d_, _ = stem_tree.query(np.column_stack([px, py]))
            near_, far_ = f["stem_density"]
            fall = fall * (far_ + (near_ - far_) * (1.0 - _smoothstep((d_ - f["stem_reach"][0]) / (f["stem_reach"][1] - f["stem_reach"][0]))))
        inside = _inside(np.column_stack([px, py]), dcp_edge, 0.0) if fovea_near else np.zeros(len(px), bool)
        return fall * np.where(inside, 1.0, np.sqrt(rise(px, py, "dcp", p["dcp_from_um"])))  # empty islands inside the edge: small, so that the border stays at the edge

    dcp_fields = finish_fields("dcp", DEEP, dcp_length, dcp_vector, absent_kind(dcp_edge, 0.12))
    dcp_seams = None
    if len(stem_pts):
        dcp_seams = dict(xy=stem_pts, cell=stem_of, gap=np.array(stem_seams_gap), empty=np.ones(len(deep_units), bool), key=np.array(stem_seams_key, np.int64))
    make_bed("dcp", DEEP, dcp_fields, depth_dcp, dcp_seams, np.full(len(deep_units), STEM, np.int64), np.full(len(deep_units), -1, np.int64), stem_pts, stem_ids)

    # where the precapillary arterioles of a feeding pathway reach the deep bed: away from the collecting venules
    lo, hi = p["landings"]
    ring_of_places = np.array([[r * np.cos(t_), r * np.sin(t_)] for r in (0.06, 0.11) for t_ in np.linspace(0, 2 * np.pi, 9)[:-1]])
    landing_xy: list[np.ndarray] = []
    for u in feeding:
        u["landing_rows"] = []
        if u["on_disc"] or stem_tree is None or "dcp" not in bed_nodes:
            continue
        origin = bed_nodes["icp"]["xy"][u["hub_row"]] if u["hub_row"] >= 0 else off(u, 6)
        places = origin + ring_of_places
        places = np.array([q for q in places if exists(q, dcp_edge, 0.02)]).reshape(-1, 2)
        if len(places) == 0:
            continue
        d, _ = stem_tree.query(places)
        want = int(np.clip(1 + u["flow"] // p["flow_per_landing"], lo, hi))
        chosen: list[np.ndarray] = []
        tie_break = PT.hash01(seed, STREAMS["dcp"] + PT.S_TIE, u["key"], np.arange(len(places)))
        for k in np.argsort(-d - 0.02 * tie_break):
            if d[k] > p["apart"] and all(np.hypot(*(places[k] - q)) > 0.08 for q in chosen):
                row = place("dcp", places[k], landing_xy, 0.03, stem_tree, 0.06)
                if row >= 0:
                    chosen.append(places[k])
                    landing_xy.append(bed_nodes["dcp"]["xy"][row])
                    u["landing_rows"].append(row)
            if len(chosen) == want:
                break
    for u in feeding:
        for row in u["landing_rows"]:
            widen_at("dcp", row, a1_r, A1)
    lean_of("dcp", np.array(landing_xy).reshape(-1, 2), stem_pts)
    if stem_tree is not None and "dcp" in pending:  # capillaries widen as they come to a venule
        res = pending["dcp"]
        nx_, ny_ = np.concatenate(net.x), np.concatenate(net.y)
        mid_ = np.column_stack([0.5 * (nx_[res["a"]] + nx_[res["b"]]), 0.5 * (ny_[res["a"]] + ny_[res["b"]])])
        d_, _ = stem_tree.query(mid_)
        more, reach_ = f["stem_widen"]
        res["radius"] = res["radius"] * (1.0 + more * np.clip(1.0 - d_ / reach_, 0.0, 1.0))
    if "dcp" in bed_nodes:
        bed_nodes["dcp"]["outer"] = bed_nodes["dcp"]["cost"] > p["deep_inlets"][1]

    # ---------------------------------------------------------------- the vessels of the beds
    for name in ("svp", "icp", "dcp"):
        res = pending[name]
        before, after = PT.run_on(np.column_stack([np.concatenate(net.x), np.concatenate(net.y)]), res["a"], res["b"])
        net.add_links(res["a"], res["b"], res["radius"], res["kind"], res["bed"], res["role"], res["unit"], before, after, 0, res["key1"], res["key2"], res["sway"])

    # ---------------------------------------------------------------- the vessels that tie the units to the beds (units)
    sway = f["swing_tie"]
    for u in draining:
        tip_id = gid[u["tip"]]
        upper = tip_id  # where the ascending venule of the deep unit ends
        if u["icp_row"] >= 0:
            upper = int(bed_nodes["icp"]["id"][u["icp_row"]])
            net.add_links(upper, tip_id, v2_r, VEIN, CONNECTING, UP, u["index"], key1=u["key"], key2=101, sway=sway)
        if u["deep"]:
            net.add_links(u["foot_node"], upper, v3_r, VEIN, CONNECTING, UP, u["index"], key1=u["key"], key2=102, sway=sway)
    for u in feeding:
        tip_id = gid[u["tip"]]
        upper = tip_id
        if u["hub_row"] >= 0:
            upper = int(bed_nodes["icp"]["id"][u["hub_row"]])
            net.add_links(tip_id, upper, a3_r, ARTERY, CONNECTING, DOWN, u["index"], key1=u["key"], key2=103, sway=sway)
        for k, row in enumerate(u["landing_rows"]):
            net.add_links(upper, int(bed_nodes["dcp"]["id"][row]), a2_r, ARTERY, CONNECTING, DOWN, u["index"], key1=u["key"], key2=110 + k, sway=sway)

    # ---------------------------------------------------------------- capillaries between the beds (units' rule, hashed by the names of junctions)
    trees = {n: cKDTree(b_["xy"]) if len(b_["xy"]) else None for n, b_ in bed_nodes.items()}

    def bridges(lower, upper, share, salt, reach=0.045):
        if lower not in bed_nodes or upper not in bed_nodes or trees[upper] is None or trees[lower] is None:
            return
        low, top = bed_nodes[lower], bed_nodes[upper]
        u1 = PT.hash01(seed, STREAMS["turn"] + salt, low["name"], 1)
        u2 = PT.hash01(seed, STREAMS["turn"] + salt, low["name"], 2)
        chosen = np.flatnonzero((low["degree"] >= 2) & ((u1 < share) | (low["chain"] & (u2 < 0.34 * 0.3))))
        d, j = trees[upper].query(low["xy"][chosen], distance_upper_bound=reach)
        ok = np.isfinite(d)
        la, lb = low["id"][chosen[ok]], top["id"][j[ok]]
        net.add_links(lb, la, lumen_of(STREAMS["turn"] + salt, low["name"][chosen[ok]], 3), CAPILLARY, CONNECTING, BRIDGE,
                      key1=low["name"][chosen[ok]], key2=200 + salt, sway=sway)

    # (a share of the junctions, not of mesh points as in units: a junction is one of three vertices of the foam here)
    bridges("icp", "svp", p["bridges"]["svp_icp"], 11)
    bridges("dcp", "icp", p["bridges"]["icp_dcp"], 12)
    # the deep bed hangs below the intermediate one: capillaries come down to the outermost junctions of
    # its units, on the side of the intermediate bed that is nearer to an arteriole
    if "dcp" in bed_nodes and "icp" in bed_nodes and trees["icp"] is not None and trees["dcp"] is not None:
        low, top = bed_nodes["dcp"], bed_nodes["icp"]
        share, _far = p["deep_inlets"]
        u1 = PT.hash01(seed, STREAMS["turn"] + 13, low["name"])
        chosen = np.flatnonzero(low["outer"] & (low["degree"] >= 3) & (u1 < 0.25 * share))
        near_ = trees["icp"].query_ball_point(low["xy"][chosen], 0.06)
        for k, found in zip(chosen, near_):
            if found:
                pick = found[int(np.argmax(top["lean"][found]))]
                net.add_links(top["id"][pick], low["id"][k], float(lumen_of(STREAMS["turn"] + 13, low["name"][k], 3)), CAPILLARY, CONNECTING, BRIDGE,
                              key1=int(low["name"][k]), key2=213, sway=sway)

    # ---------------------------------------------------------------- radial peripapillary capillaries (units)
    pad_box = (box[0] - 0.08, box[1] - 0.08, box[2] + 0.08, box[3] + 0.08)
    rpc_count = _radial_capillaries(net, seed, eye, p, pad_box, units, plan, gid, tx, ty, t_radius, t_diam_um, bed_nodes, trees, lumen, svp_drain_nodes)

    net.finish()
    return dict(
        net=net, plan=plan, eye=eye, units=units, gid=gid, tree_links=len(tree_child), tree_child=tree_child, tree_nodes=tree_nodes,
        box=box, centre=centre, side=side, margin=margin, ring=ring, ring_fine=ring_fine, icp_edge=icp_edge, dcp_edge=dcp_edge, crossings=crossings,
        bed_nodes=bed_nodes, params=p, fitted=f, pattern=pat, seconds_geometry=time.time() - start, rpc_count=rpc_count, report=report,
        tree_type=t_type, deep_units=len(deep_units),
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
    nearest feeding pathway at one end and drained by the nearest venule at the other.
    (The bed of the prototype "units", unchanged in round 2.)"""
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
