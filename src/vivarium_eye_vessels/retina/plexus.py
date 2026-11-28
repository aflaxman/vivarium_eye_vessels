"""Growth engine: a primitive capillary plexus remodelled into arteriole and venule trees.

A primitive capillary plexus (Delaunay mesh of irregular tissue sites, none in the
foveal avascular zone) spreads from the optic disc as an advancing front that is
slow in the macula. Arterial supply and venous drainage are routed through it:
every plexus site keeps, for each of the two systems, the single mesh edge through
which it is perfused (the winner-take-all limit of flow-adaptive conductances) and
re-selects it each step from the pressures its neighbours feel while it is young.
Conductance follows flow, so pressure gradients are shallow in vessels that carry
much flow: flow self-organises into a hierarchy as the perfused territory grows.

This module is the TOPOLOGY half of the generator (see ../CONTRACT.md):

    state = init_state(seed)          # anatomy, plexus, empty trees
    while step(state): pass           # one developmental time step per call
    # state["trees"][ARTERY | VEIN] now hold parent pointers and flows on the sites

Units: millimetres, days, and FLOW IN mm^2 OF TISSUE SUPPLIED (demand-weighted
area downstream of a site; one unit is the demand of 1 mm^2 of mid-peripheral
retina). geometry.py turns a state into the node table of drawable vessels.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay, cKDTree

ARTERY, VEIN = 1, 2
OTHER = {ARTERY: VEIN, VEIN: ARTERY}

PARAMS: dict = dict(
    # --- plexus -------------------------------------------------------------
    h=0.20,  # mm, spacing of plexus sites in the imaged region
    h_macula=0.12,  # mm, spacing at the centre of the macula
    macula_dense_rho=(0.25, 1.15),  # graded between these fractions of the late zone
    h_coarse=0.60,  # mm, spacing in the far periphery (never imaged)
    relax_iters=12,  # rounds of mutual repulsion that space the plexus sites
    edge_noise=0.35,  # sd of the log hydraulic resistance per unit length of a plexus edge
    fine_axes=(11.2, 8.8),  # mm, semi-axes of the finely meshed ellipse about the fovea
    retina_center=(0.8, 0.0),  # mm, centre of the simulated retina
    retina_radius=16.0,  # mm
    periphery_demand=0.45,  # demand per area in the far periphery relative to the centre
    faz_radius=0.62,  # mm, no plexus inside
    # --- landmarks ----------------------------------------------------------
    disc=(4.7, 0.5),
    disc_sd=(0.15, 0.20),  # between-eye variation of the disc position
    disc_radius=0.85,  # mm, no plexus on the nerve head
    # deg, where the 4 papillary branches cross the rim
    exit_angles=(122.0, 58.0, -58.0, -122.0),
    exit_sd=8.0,  # deg
    pair_offset=(12.0, 26.0),  # deg, vein exit relative to its artery (either side)
    # --- developmental front --------------------------------------------------
    front_speed_mm_per_day=0.1,  # advance of the plexus front outside the macula
    slow_center=(-0.4, 0.0),  # centre of the late (macular) zone
    slow_axes=(4.2, 3.0),  # mm semi-axes of the late zone
    slow_sd=0.08,  # relative between-eye variation of the axes
    slow_kappa=0.92,  # front speed in the zone centre is (1 - kappa) of normal
    slow_power=4.0,
    macula_speed=0.3,  # front speed inside the macular zone once it has opened (relative)
    raphe_halfwidth=0.7,  # mm, late band along the horizontal meridian temporal to the fovea
    raphe_strength=0.85,  # its delay relative to the macular zone
    dt=0.20,  # front advance per step outside the macula, mm (so one step is dt / front speed days)
    # --- flow adaptation (flows in mm^2 of tissue supplied) ---------------------
    alpha=1.0,  # pressure gradient ~ (1 + flow/q0)**(-alpha)
    q0=6.93,  # flow at which adapted conductance overtakes the plexus baseline
    eta=0.10,  # hysteresis of re-selection (fraction of own edge pressure drop)
    p_switch=0.5,  # probability that a site acts on its preference in a sweep
    sweeps_per_step=3,
    plastic_age=3.5,  # mm of front advance during which a capillary-level site may re-select
    plastic_age_vessel=1.5,  # same for a site that carries more than q_mature
    plastic_age_macula=1.0,  # same for every site of the macular zone (little consolidation there)
    zone_roughness=0.10,  # irregularity of the edge of the macular zone (in units of the late field)
    q_mature=5.2,
    macula_demand=0.0,  # extra demand at the fovea (relative)
    macula_demand_sigma=2.0,  # mm
    # --- artery / vein interaction --------------------------------------------
    q_vessel=0.485,  # flow above which a channel counts as a vessel the other system avoids
    beta_touch=1.2,  # resistance penalty on edges touching the other system's vessel
    beta_share=40.0,  # penalty on edges running along the other system's vessel
    halo=0.35,  # fraction of the touch penalty one mesh edge away
    # mm from the disc centre: no avoidance inside, full avoidance outside
    disc_relief=(1.0, 2.5),
)


# ----------------------------------------------------------------------------
# anatomy and plexus
# ----------------------------------------------------------------------------
def anatomy(rng: np.random.Generator, p: dict) -> dict:
    """Landmarks of one eye; between-eye variation is bounded at two standard deviations."""

    def vary(n: int) -> np.ndarray:
        return np.clip(rng.normal(0, 1, n), -2.0, 2.0)

    disc = np.array(p["disc"]) + vary(2) * np.array(p["disc_sd"])
    axes = np.array(p["slow_axes"]) * (1 + p["slow_sd"] * vary(2))
    center = np.array(p["slow_center"]) + 0.15 * vary(2)
    artery = np.array(p["exit_angles"]) + p["exit_sd"] * vary(4)
    side = rng.choice([-1.0, 1.0], 4)
    vein = artery + side * rng.uniform(*p["pair_offset"], 4)
    return dict(
        disc=disc,
        disc_radius=p["disc_radius"],
        fovea=np.zeros(2),
        slow_axes=axes,
        slow_center=center,
        exits={ARTERY: artery, VEIN: vein},
    )


def _relaxed_points(
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    spacing: Callable[[np.ndarray], np.ndarray],
    iters: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Irregular, isotropic points about ``spacing(points)`` apart: random points
    that push each other apart for a few rounds (a local relaxation)."""
    lo, hi = np.array([xlim[0], ylim[0]]), np.array([xlim[1], ylim[1]])
    gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], 60), np.linspace(lo[1], hi[1], 60))
    h_min = float(spacing(np.column_stack([gx.ravel(), gy.ravel()])).min())
    n = int(np.prod(hi - lo) / (0.8660254 * h_min * h_min))
    pts = rng.uniform(lo, hi, (n, 2))
    pts = pts[rng.random(n) < (h_min / spacing(pts)) ** 2]
    for _ in range(iters):
        h = spacing(pts)
        dist, idx = cKDTree(pts).query(pts, k=7)
        dist, idx = dist[:, 1:], idx[:, 1:]
        away = pts[:, None, :] - pts[idx]
        target = 0.55 * (h[:, None] + h[idx])
        push = np.clip(1.0 - dist / target, 0.0, None) / np.maximum(dist, 1e-9)
        pts = np.clip(pts + 0.5 * h[:, None] * (away * push[..., None]).sum(axis=1), lo, hi)
    return pts


def build_plexus(rng: np.random.Generator, p: dict, anat: dict) -> dict:
    h, hc = p["h"], p["h_coarse"]
    ax, ay = p["fine_axes"]
    cx, cy = p["retina_center"]
    radius = p["retina_radius"]
    disc, r_disc = anat["disc"], p["disc_radius"]

    def fine_spacing(q: np.ndarray) -> np.ndarray:
        # the plexus is denser in the macula (thicker inner retina, more demand)
        rho = np.sqrt(
            ((q[:, 0] - anat["slow_center"][0]) / anat["slow_axes"][0]) ** 2
            + ((q[:, 1] - anat["slow_center"][1]) / anat["slow_axes"][1]) ** 2
        )
        lo, hi = p["macula_dense_rho"]
        t = np.clip((rho - lo) / (hi - lo), 0, 1)
        return p["h_macula"] + (h - p["h_macula"]) * t * t * (3 - 2 * t)

    fine = _relaxed_points(
        (-ax - 1, ax + 1), (-ay - 1, ay + 1), fine_spacing, p["relax_iters"], rng
    )
    inside = (fine[:, 0] / ax) ** 2 + (fine[:, 1] / ay) ** 2 <= 1.0
    inside &= np.hypot(fine[:, 0], fine[:, 1]) >= p["faz_radius"]
    inside &= np.hypot(fine[:, 0] - disc[0], fine[:, 1] - disc[1]) >= r_disc + 0.4 * h
    fine = fine[inside]
    coarse = _relaxed_points(
        (cx - radius - 1, cx + radius + 1),
        (cy - radius - 1, cy + radius + 1),
        lambda q: np.full(len(q), hc),
        p["relax_iters"],
        rng,
    )
    outside = (coarse[:, 0] / (ax + 0.6 * hc)) ** 2 + (
        coarse[:, 1] / (ay + 0.6 * hc)
    ) ** 2 > 1.0
    coarse = coarse[outside & (np.hypot(coarse[:, 0] - cx, coarse[:, 1] - cy) <= radius)]

    # where the papillary branches of the central vessels cross the disc rim
    exit_pts, exit_type = [], []
    for vt in (ARTERY, VEIN):
        ang = np.deg2rad(anat["exits"][vt])
        exit_pts.append(disc + r_disc * np.column_stack([np.cos(ang), np.sin(ang)]))
        exit_type += [vt] * 4
    exit_pts = np.vstack(exit_pts)
    n_fine, n_coarse = len(fine), len(coarse)
    pts = np.vstack([fine, coarse, exit_pts])
    is_coarse = np.zeros(len(pts), bool)
    is_coarse[n_fine : n_fine + n_coarse] = True
    exit_ids = n_fine + n_coarse + np.arange(8)

    simplices = Delaunay(pts).simplices
    edges = np.vstack([simplices[:, [0, 1]], simplices[:, [1, 2]], simplices[:, [0, 2]]])
    edges.sort(axis=1)
    edges = np.unique(edges, axis=0)
    a, b = pts[edges[:, 0]], pts[edges[:, 1]]
    length = np.hypot(*(a - b).T)
    scale = np.where(is_coarse[edges[:, 0]] | is_coarse[edges[:, 1]], hc, h)
    keep = length < 1.9 * scale

    def closest_approach(center: np.ndarray) -> np.ndarray:
        t = np.clip(((center - a) * (b - a)).sum(1) / np.maximum(length**2, 1e-12), 0, 1)
        return np.hypot(*(a + t[:, None] * (b - a) - center).T)

    keep &= closest_approach(np.zeros(2)) > 0.9 * p["faz_radius"]  # none through the FAZ
    keep &= closest_approach(disc) > 0.8 * r_disc  # none across the nerve head
    keep &= ~(np.isin(edges[:, 0], exit_ids) & np.isin(edges[:, 1], exit_ids))
    edges, length = edges[keep], length[keep]

    # the central vessels on the nerve head: centre -> superior / inferior -> exits
    stub_pts, stub_edges, roots, own_nodes = [], [], {}, {}
    n_mesh = len(pts)
    for vt, shift in ((ARTERY, 0.10), (VEIN, -0.10)):
        base = n_mesh + len(stub_pts)
        wobble = rng.normal(0, 0.06, (3, 2))
        stub_pts += [
            disc + [shift, 0.0] + wobble[0],
            disc + [shift, 0.28] + wobble[1],
            disc + [shift, -0.28] + wobble[2],
        ]
        roots[vt] = base
        own = exit_ids[np.array(exit_type) == vt]
        own_nodes[vt] = np.r_[base, base + 1, base + 2]
        stub_edges += [(base, base + 1), (base, base + 2)]
        for e in own:
            stub_edges.append((base + 1 if pts[e, 1] > disc[1] else base + 2, e))
    pts = np.vstack([pts, np.array(stub_pts)])
    is_coarse = np.r_[is_coarse, np.zeros(len(stub_pts), bool)]
    stub_edges = np.array(stub_edges)
    stub_len = np.hypot(*(pts[stub_edges[:, 0]] - pts[stub_edges[:, 1]]).T)
    hydraulic = np.r_[
        length * np.exp(p["edge_noise"] * rng.normal(0, 1, len(length))), stub_len
    ]
    edges = np.vstack([edges, stub_edges])
    length = np.r_[length, stub_len]
    n_nodes = len(pts)

    src = np.r_[edges[:, 0], edges[:, 1]]
    dst = np.r_[edges[:, 1], edges[:, 0]]
    half_len = np.r_[length, length]
    half_hyd = np.r_[hydraulic, hydraulic]
    order = np.argsort(src, kind="stable")
    src, dst, half_len, half_hyd = src[order], dst[order], half_len[order], half_hyd[order]
    degree = np.bincount(src, minlength=n_nodes)
    start = np.r_[0, np.cumsum(degree)[:-1]]
    col = np.arange(len(src)) - start[src]
    k = int(degree.max())
    nbr = np.full((n_nodes, k), -1, dtype=np.int64)
    nlen = np.full((n_nodes, k), np.inf)
    nbr[src, col] = dst
    nlen[src, col] = half_hyd  # hydraulic length of each plexus edge
    # demand of each site in mm^2 of mid-peripheral retina: a fine site stands for the
    # area of one cell of the imaged-region mesh, a macular site (denser mesh) for the
    # same demand on a smaller area, a far-peripheral site for a larger, sparser area
    site_area = 0.8660254 * h * h
    weight = site_area * np.where(is_coarse, p["periphery_demand"] * (hc / h) ** 2, 1.0)
    weight[n_mesh:] = 0.0  # the stubs on the nerve head feed no tissue
    depth = rng.random(n_nodes)  # relative depth of each plexus site in the inner retina
    return dict(
        pts=pts,
        nbr=nbr,
        nlen=nlen,
        weight=weight,
        src=src,
        dst=dst,
        half_len=half_len,
        is_coarse=is_coarse,
        depth=depth,
        roots=roots,
        stub_nodes=own_nodes,
        exit_ids=exit_ids,
        exit_type=np.array(exit_type),
        n_mesh=n_mesh,
    )


# ----------------------------------------------------------------------------
# flow on a forest of parent pointers
# ----------------------------------------------------------------------------
def _gradient(flow: np.ndarray, p: dict) -> np.ndarray:
    """Pressure drop per unit length of an edge carrying this flow."""
    return (1.0 + flow / p["q0"]) ** (-p["alpha"])


def _flows_and_pressures(
    par: np.ndarray, weight: np.ndarray, attached: np.ndarray, edge_unit: np.ndarray, p: dict
) -> tuple[np.ndarray, np.ndarray]:
    """Flow through every site's supply edge and the pressure drop from the root.

    ``edge_unit`` is length times penalty of each site's supply edge.
    """
    n_nodes = len(par)
    has_parent = par >= 0
    anc = np.where(has_parent, par, np.arange(n_nodes))
    depth = has_parent.astype(np.int64)
    a = anc.copy()
    while has_parent[a].any():
        depth = depth + depth[a]
        a = a[a]
    flow = np.where(attached, weight, 0.0)
    order = np.argsort(depth, kind="stable")
    max_depth = int(depth.max())
    bounds = np.searchsorted(depth[order], np.arange(max_depth + 2))
    for d in range(max_depth, 0, -1):
        idx = order[bounds[d] : bounds[d + 1]]
        np.add.at(flow, par[idx], flow[idx])
    cost = np.zeros(n_nodes)
    cost[has_parent] = edge_unit[has_parent] * _gradient(flow[has_parent], p)
    pressure = cost.copy()
    a = anc.copy()
    while has_parent[a].any():
        pressure = pressure + pressure[a]
        a = a[a]
    pressure[~attached] = np.inf
    return flow, pressure


class Tree:
    """One of the two vascular systems living on the plexus.

    ``par[i]`` is the site through which site ``i`` is perfused (-1 for the root and
    for sites the system has not reached), ``flow[i]`` the demand downstream of the
    edge (par[i], i) in mm^2 of tissue, ``pressure[i]`` the pressure drop from the root.
    """

    def __init__(self, n_nodes: int, root: int) -> None:
        self.par = np.full(n_nodes, -1, dtype=np.int64)
        self.pk = np.zeros(n_nodes, dtype=np.int64)  # column of the parent in nbr
        self.attached = np.zeros(n_nodes, bool)
        self.attached[root] = True
        self.root = root
        self.flow = np.zeros(n_nodes)
        self.pressure = np.full(n_nodes, np.inf)
        self.pressure[root] = 0.0


def _penalty_matrix(
    other_flow: np.ndarray, nbr: np.ndarray, p: dict, beta_share: float, relief: np.ndarray
) -> np.ndarray:
    """Extra resistance of each plexus edge due to vessels of the other system.

    ``relief`` (0 next to the disc, 1 away from it) scales the avoidance: around the
    nerve head the trunks of the two systems are bundled and cannot avoid each other.
    """
    on = other_flow >= p["q_vessel"]
    on_pad = np.r_[on, False]
    halo = np.where(on, 1.0, p["halo"] * on_pad[nbr].any(axis=1))
    halo_pad = np.r_[halo, 0.0]
    pen = 1.0 + p["beta_touch"] * relief[:, None] * np.maximum(halo[:, None], halo_pad[nbr])
    pen += beta_share * (on[:, None] & on_pad[nbr])
    return pen


def _update(tree: Tree, mesh: dict, pen: np.ndarray, p: dict) -> None:
    rows = np.arange(len(tree.par))
    unit = mesh["nlen"][rows, tree.pk] * pen[rows, tree.pk]
    tree.flow, tree.pressure = _flows_and_pressures(
        tree.par, mesh["weight"], tree.attached, unit, p
    )


def _attach(tree: Tree, arrived: np.ndarray, mesh: dict, pen: np.ndarray, p: dict) -> int:
    """Newly vascularised plexus sites take their first supply edge."""
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    new = np.flatnonzero(arrived & ~tree.attached)
    if len(new) == 0:
        return 0
    press_pad = np.r_[tree.pressure, np.inf]
    cand = (
        press_pad[nbr[new]]
        + nlen[new] * pen[new] * _gradient(mesh["weight"][new], p)[:, None]
    )
    k = cand.argmin(axis=1)
    ok = np.isfinite(cand[np.arange(len(new)), k])
    new, k = new[ok], k[ok]
    tree.par[new] = nbr[new, k]
    tree.pk[new] = k
    tree.attached[new] = True
    return len(new)


def _remodel(
    tree: Tree,
    mesh: dict,
    pen: np.ndarray,
    p: dict,
    rng: np.random.Generator,
    plastic: np.ndarray,
) -> int:
    """Plastic sites re-select their supply edge from the pressures their neighbours feel."""
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    n_nodes = len(tree.par)
    rows = np.arange(n_nodes)
    press = tree.pressure
    press_pad = np.r_[press, np.inf]
    pn = press_pad[nbr]
    cand = pn + nlen * pen * _gradient(tree.flow, p)[:, None]
    cand[~(pn < press[:, None] - 1e-12)] = np.inf
    k = cand.argmin(axis=1)
    best = cand[rows, k]
    movable = tree.attached & (tree.par >= 0) & plastic
    own = np.where(movable, press - press[np.maximum(tree.par, 0)], 0.0)
    switch = movable & (k != tree.pk) & np.isfinite(best) & (best < press - p["eta"] * own)
    switch &= rng.random(n_nodes) < p["p_switch"]
    idx = np.flatnonzero(switch)
    tree.par[idx] = nbr[idx, k[idx]]
    tree.pk[idx] = k[idx]
    return len(idx)


def shared_sites(trees: dict, p: dict) -> np.ndarray:
    """Plexus sites whose venous vessel edge is also an arterial vessel edge."""
    a, v = trees[ARTERY], trees[VEIN]
    n = len(a.par)
    rows = np.arange(n)
    vis_a = a.attached & (a.flow >= p["q_vessel"]) & (a.par >= 0)
    vis_v = v.attached & (v.flow >= p["q_vessel"]) & (v.par >= 0)
    key_a = np.minimum(rows, a.par)[vis_a] * n + np.maximum(rows, a.par)[vis_a]
    idx = np.flatnonzero(vis_v)
    key_v = np.minimum(idx, v.par[idx]) * n + np.maximum(idx, v.par[idx])
    return idx[np.isin(key_v, key_a)]


# ----------------------------------------------------------------------------
# the simulation
# ----------------------------------------------------------------------------
def _front_arrival(
    rng: np.random.Generator, p: dict, anat: dict, mesh: dict
) -> tuple[np.ndarray, np.ndarray]:
    """When the plexus front reaches each site (mm of front advance), and the macular zone."""
    pts, nbr = mesh["pts"], mesh["nbr"]
    n_nodes = len(pts)
    rho2 = ((pts[:, 0] - anat["slow_center"][0]) / anat["slow_axes"][0]) ** 2 + (
        (pts[:, 1] - anat["slow_center"][1]) / anat["slow_axes"][1]
    ) ** 2
    late = np.exp(-(rho2 ** (p["slow_power"] / 2)))
    # the temporal raphe: superior and inferior fronts meet there last
    temporal = pts[:, 0] < anat["slow_center"][0]
    off_meridian = np.abs(pts[:, 1] - anat["slow_center"][1]) / p["raphe_halfwidth"]
    raphe = np.where(temporal, p["raphe_strength"] * np.exp(-(off_meridian**4)), 0.0)
    speed = 1.0 - p["slow_kappa"] * np.maximum(late, raphe)
    src, dst = mesh["src"], mesh["dst"]
    travel = mesh["half_len"] / (0.5 * (speed[src] + speed[dst]))
    # phase 1: the front passes around the macular zone, which stays closed
    rough = rng.normal(0, 1, n_nodes)
    for _ in range(2):  # a smooth random field: neighbours share their value
        rough = 0.5 * rough + 0.5 * np.where(nbr >= 0, np.r_[rough, 0.0][nbr], 0.0).sum(
            axis=1
        ) / np.maximum((nbr >= 0).sum(axis=1), 1)
    rough /= rough[: mesh["n_mesh"]].std()
    closed = late > 0.5 + p["zone_roughness"] * rough
    closed[mesh["n_mesh"] :] = False
    open_edge = ~(closed[src] | closed[dst])
    graph = csr_matrix(
        (travel[open_edge], (src[open_edge], dst[open_edge])), shape=(n_nodes, n_nodes)
    )
    front = dijkstra(graph, indices=mesh["exit_ids"], min_only=True)
    # phase 2: once the plexus has closed around the zone it grows in from all sides
    rim = np.unique(src[closed[dst] & ~closed[src] & np.isfinite(front[src])])
    gate = float(front[rim].max())
    start = np.maximum(front[rim], gate)
    inner = closed[src] | closed[dst]
    travel_in = mesh["half_len"][inner] / p["macula_speed"]
    rows = np.r_[src[inner], np.full(len(rim), n_nodes)]
    cols = np.r_[dst[inner], rim]
    graph_in = csr_matrix(
        (np.r_[travel_in, start], (rows, cols)), shape=(n_nodes + 1, n_nodes + 1)
    )
    inside = dijkstra(graph_in, indices=n_nodes)[:n_nodes]
    front = np.where(closed, inside, front)
    front[mesh["n_mesh"] :] = np.inf
    return front, closed


def init_state(seed: int, params: dict | None = None) -> dict:
    """Anatomy, plexus and empty trees of one eye; nothing has grown yet."""
    with np.errstate(all="ignore"):
        return _init_state(seed, params)


def _init_state(seed: int, params: dict | None) -> dict:
    p = dict(PARAMS)
    if params:
        p.update(params)
    rng = np.random.default_rng(seed)
    anat = anatomy(rng, p)
    mesh = build_plexus(rng, p, anat)
    pts = mesh["pts"]
    n_nodes = len(pts)

    # demand: more near the fovea if asked for
    r_fovea = np.hypot(pts[:, 0], pts[:, 1])
    mesh["weight"] = mesh["weight"] * (
        1.0 + p["macula_demand"] * np.exp(-((r_fovea / p["macula_demand_sigma"]) ** 2))
    )

    front, closed = _front_arrival(rng, p, anat, mesh)
    arrival = {}
    for vt in (ARTERY, VEIN):
        arrival[vt] = front.copy()
        arrival[vt][mesh["stub_nodes"][vt]] = 0.0  # each system owns its stubs on the disc

    d_disc = np.hypot(pts[:, 0] - anat["disc"][0], pts[:, 1] - anat["disc"][1])
    lo, hi = p["disc_relief"]
    relief = np.clip((d_disc - lo) / (hi - lo), 0.0, 1.0)
    trees = {vt: Tree(n_nodes, mesh["roots"][vt]) for vt in (ARTERY, VEIN)}
    t_end = float(front[np.isfinite(front)].max())
    return dict(
        seed=seed,
        params=p,
        rng=rng,
        anat=anat,
        mesh=mesh,
        pts=pts,
        trees=trees,
        arrival=arrival,
        closed=closed,
        relief=relief,
        step=0,
        n_steps=int(np.ceil(t_end / p["dt"])) + 1,
        time_days=0.0,
        done=False,
    )


def step(state: dict) -> bool:
    """Advance development by one time step. Returns False once development is complete."""
    if state["done"]:
        return False
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    nbr = mesh["nbr"]
    state["step"] += 1
    state["time_days"] = state["step"] * p["dt"] / p["front_speed_mm_per_day"]
    now = state["step"] * p["dt"]
    with np.errstate(all="ignore"):
        for vt in (ARTERY, VEIN) if state["step"] % 2 else (VEIN, ARTERY):
            tree = trees[vt]
            arrived = state["arrival"][vt] <= now
            age = now - state["arrival"][vt]
            mature = tree.flow >= p["q_mature"]
            limit = np.where(mature, p["plastic_age_vessel"], p["plastic_age"])
            plastic = age < np.where(
                state["closed"], np.minimum(limit, p["plastic_age_macula"]), limit
            )
            pen = _penalty_matrix(
                trees[OTHER[vt]].flow, nbr, p, p["beta_share"], state["relief"]
            )
            for _ in range(4):
                if _attach(tree, arrived, mesh, pen, p) == 0:
                    break
                _update(tree, mesh, pen, p)
            for _ in range(p["sweeps_per_step"]):
                _remodel(tree, mesh, pen, p, rng, plastic)
                _update(tree, mesh, pen, p)
        if state["step"] >= state["n_steps"]:
            _finish(state)
            state["done"] = True
    return not state["done"]


def _finish(state: dict) -> None:
    """The two systems may not occupy the same plexus edge: sites whose venous edge
    runs along an arterial vessel leave it, whatever their age; where one survives,
    the venous flow below it stays capillary."""
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    nbr = mesh["nbr"]
    n_nodes = len(state["pts"])
    for _ in range(12):
        shared = shared_sites(trees, p)
        if len(shared) == 0:
            break
        tree = trees[VEIN]
        pen = _penalty_matrix(trees[ARTERY].flow, nbr, p, 1e4, state["relief"])
        _update(tree, mesh, pen, p)
        only = np.zeros(n_nodes, bool)
        only[shared] = True
        _remodel(tree, mesh, pen, dict(p, p_switch=1.0), rng, only)
        _update(tree, mesh, pen, p)
    shared = shared_sites(trees, p)
    state["shared_edges_cut"] = int(len(shared))
    if len(shared):
        vein = trees[VEIN]
        cut = np.zeros(len(vein.par), bool)
        cut[shared] = True
        for i in np.argsort(vein.pressure):  # parents come before children
            if vein.par[i] >= 0 and cut[vein.par[i]]:
                cut[i] = True
        vein.flow = np.where(cut, 0.0, vein.flow)


def run(seed: int, params: dict | None = None, verbose: bool = False) -> dict:
    """Grow one eye to completion and return its state."""
    state = init_state(seed, params)
    while step(state):
        if verbose and state["step"] % 20 == 0:
            attached = int(state["trees"][ARTERY].attached.sum())
            print(f"step {state['step']}/{state['n_steps']} attached {attached}", flush=True)
    return state
