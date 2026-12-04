"""A literal reading of capillaries_spec.md, sections 2.2, 2.4, 3.1, 3.2 (steps 1 to 5) and
3.4 (rule 2), put together from the pieces that the specification names:

- units' closed-form layer model (a byte copy of units/proto/layers.py as protos/units/ulayers.py),
- growth's tissue-fixed lattice and hash (a byte copy of growth/proto/tissue.py),
- growth's hard_core / keep_apart / foam (copied below from growth/proto/beds.py, lines 300 to 372;
  the only change is the limit of 0.5 mm on a sound triangle that the specification adds).

Where the specification leaves something open, the choice made here is marked "OPEN:" so
that every such place can be listed. Nothing here is the package; it is a test rig.
"""

from __future__ import annotations

import pickle
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from scipy.spatial import Delaunay, cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "protos" / "growth"))
sys.path.insert(0, str(HERE / "protos" / "units"))
import tissue  # noqa: E402  (growth)
import ulayers  # noqa: E402  (units)

UM = 1e-3
EYES = HERE.parent / "spec_work" / "eyes"

# streams of this rig (one per use)
S_PATCH, S_DEPTH0, S_RING, S_SLEEVE, S_CELL, S_THIN, S_RINGCELL, S_TRAIT = 300, 310, 320, 330, 340, 350, 360, 370

P = dict(
    cell_lattice=0.023, cell_jitter=0.45, cell_candidates=8.0, cell_gap=0.70, cell_gap_most=0.12, cell_passes=2,
    foam_length=1.945, foam_radius=2.2, foam_radius_most=0.5,
    primitive_excess=(1.07, 1.09, 1.10), edge_probe=0.06, least_length=1.5,
    density_noise=(0.10, 0.25, 0.7),
    radial_stretch=(1.5, 1.3, 1.3), radial_reach=(0.05, 0.7),
    free_zone_taper=(6.0, 22.0, 0.25), vein_clearance=7.0,
    sleeve_fade=(30.0, 70.0), sleeve_strip=12.0, sleeve_ragged=(0.3, 0.1, 0.3),
    ring_pitch=0.058, ring_offset=0.024, ring_clear=1.9,
    twig_cut=0.205,
    length=(30.0, 28.0, 26.0, 22.5),
    svp_fall=((0, 2.5, 4, 8, 10, 13), (1, 1, 0.77, 0.50, 0.36, 0.30)),
    dcp_fall=((0, 2.5, 4.5, 8, 10, 13), (1, 1, 0.88, 0.79, 0.66, 0.60)),
    icp_axes=(7.9, 10.0, 8.5, 7.0), icp_fade=(0.685, 2.2), icp_end=0.93,
    rise=((0.08, 60.0, 0.0), (0.3, 50.0, 20.0), (0.4, 40.0, 32.0)),
    foveal_reach=(0.9, 1.5),
    pad=0.75,
)


def smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def spec_noise(seed: int, stream: int, xy: np.ndarray, a: float, b: float, count: int = 24) -> np.ndarray:
    """Section 6.1: sqrt(2 / 24) times the sum over 24 waves of cos(2 pi (x cos psi + y sin psi) / lambda + phi)."""
    k = np.arange(count)
    psi = 2 * np.pi * tissue.hash01(seed, stream, k, np.int64(1))
    phi = 2 * np.pi * tissue.hash01(seed, stream, k, np.int64(2))
    lam = np.exp(np.log(a) + (np.log(b) - np.log(a)) * tissue.hash01(seed, stream, k, np.int64(3)))
    out = np.zeros(len(xy))
    for i in range(count):  # element by element, as the specification asks
        out += np.cos(2 * np.pi * (xy[:, 0] * np.cos(psi[i]) + xy[:, 1] * np.sin(psi[i])) / lam[i] + phi[i])
    return np.sqrt(2.0 / count) * out


class Eye:
    """One eye: landmarks, traits (units' rule), layers (units' closed forms), bed fields of 2.2."""

    def __init__(self, seed: int, source: dict[str, Any] | None = None, traits: dict[str, Any] | None = None) -> None:
        if source is None:
            with open(EYES / f"eye{seed}.pkl", "rb") as handle:
                source = pickle.load(handle)
        self.seed = int(seed)
        self.src = source
        self.anat = source["anat"]
        self.nodes = source.get("nodes")
        self.t = ulayers.eye_traits(seed, self.anat)
        if traits:
            self.t.update(traits)
        self.t["ring_phase"] = float(tissue.hash01(seed, S_TRAIT, np.int64(16)))
        self.disc = np.asarray(self.anat["disc"], float)
        self.disc_radius = float(self.anat["disc_radius"])
        self._theta = np.linspace(0.0, 2 * np.pi, 2881)
        self._edges: dict[float, np.ndarray] = {}

    # ---------------------------------------------------------------- layers (2.1)
    def layers(self, x: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]:
        return ulayers.layers(np.asarray(x, float), np.asarray(y, float), self.t)

    def inner_um(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 1e3 * self.layers(x, y)["inner"]

    # ---------------------------------------------------------------- zone (2.4)
    def zone_smooth(self, theta: np.ndarray, extra_um: float = 0.0) -> np.ndarray:
        return ulayers.zone_radius(theta, self.t, self.t["t_crit"] + extra_um, capped=(extra_um == 0.0))

    def zone_wobble(self, theta: np.ndarray) -> np.ndarray:
        """R_w: the local critical thickness is t_crit (1 + 0.09 n_ring) at the point of the smooth contour."""
        theta = np.asarray(theta, float)
        r0 = self.zone_smooth(theta)
        n_ring = spec_noise(self.seed, S_RING, np.column_stack([r0 * np.cos(theta), r0 * np.sin(theta)]), 0.10, 0.40)
        return ulayers.zone_radius(theta, self.t, self.t["t_crit"] * (1.0 + 0.09 * n_ring), capped=True)

    def edge_radius(self, theta: np.ndarray, extra_um: float | None = None) -> np.ndarray:
        """Inner edge of a bed in the direction theta, from a table (interpolated): the wobbled
        outline for bed 1 (extra_um None), the contour inner = t_crit + extra for beds 2 and 3."""
        key = -1.0 if extra_um is None else float(extra_um)
        if key not in self._edges:
            self._edges[key] = self.zone_wobble(self._theta) if extra_um is None else self.zone_smooth(self._theta, extra_um)
        return np.interp(np.mod(theta, 2 * np.pi), self._theta, self._edges[key])

    # ---------------------------------------------------------------- beds (2.2)
    def fill_in(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        least, span, start = P["rise"][bed - 1]
        r = np.hypot(x, y)
        big_f = smoothstep((r - P["foveal_reach"][0]) / (P["foveal_reach"][1] - P["foveal_reach"][0]))
        g = least + (1.0 - least) * smoothstep((self.inner_um(x, y) - self.t["t_crit"] - start) / span)
        g = g + (1.0 - g) * big_f
        # units' rule is a share of the POINTS of a bed (field.py, rise); its factor on length is the square root
        return np.sqrt(g) if P.get("fill_in_on_cells", False) else g

    def exists(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Column "Exists where" of 2.2 (bed 1: outside the ring is handled by the caller)."""
        from_disc = np.hypot(x - self.disc[0], y - self.disc[1])
        if bed == 1:
            return from_disc > 0.98 * self.disc_radius
        inner = self.inner_um(x, y)
        if bed == 2:
            ax = np.where(x < 0, P["icp_axes"][0], P["icp_axes"][1])
            ay = np.where(y > 0, P["icp_axes"][2], P["icp_axes"][3])
            # OPEN: the table of 2.2 does not take the disc out of bed 2; the bullet below it does.
            return (inner >= self.t["t_crit"] + 20.0) & (np.hypot(x / ax, y / ay) < P["icp_end"]) & (from_disc > self.disc_radius)
        return (inner >= self.t["t_crit"] + 32.0) & (from_disc > self.disc_radius)

    def formula_length(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Target length per area of 2.2 as the formula gives it, whether or not the bed exists there."""
        r = np.hypot(x, y)
        if bed == 1:
            shape = np.interp(r, *P["svp_fall"])
        elif bed == 3:
            shape = np.interp(r, *P["dcp_fall"])
        else:
            ax = np.where(x < 0, P["icp_axes"][0], P["icp_axes"][1])
            ay = np.where(y > 0, P["icp_axes"][2], P["icp_axes"][3])
            shape = np.exp(-((np.hypot(x / ax, y / ay) / P["icp_fade"][0]) ** P["icp_fade"][1]))
        return P["length"][bed] * shape * self.fill_in(bed, x, y) * self.t["density"] * self.t["density_bed"][bed]

    def bed_length(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        value = self.formula_length(bed, x, y) * self.exists(bed, x, y)
        if bed == 1:
            value = value * (np.hypot(x, y) > self.edge_radius(np.arctan2(y, x)))
        return value

    def bed1_sheet_depth(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Depth (mm) of the sheet of bed 1 by 2.2."""
        lay = self.layers(x, y)
        gcl_um = 1e3 * lay["gcl"]
        n0 = spec_noise(self.seed, S_DEPTH0, np.column_stack([x, y]), 0.06, 0.25)
        level = np.clip(0.15 + 0.75 * smoothstep((gcl_um - 15.0) / 25.0) + 0.18 * n0, 0.1, 1.05)
        sheet = lay["z_nfl_gcl"] + level * lay["gcl"]
        r = np.hypot(x, y)
        big_f = smoothstep((r - 0.9) / 0.6)
        w = np.maximum(smoothstep((1e3 * lay["inner"] - self.t["t_crit"]) / 45.0), big_f)
        one = 0.5 * (lay["z_ipl_inl"] + lay["z_inl_opl"])
        return (1.0 - w) * one + w * sheet

    # ---------------------------------------------------------------- drawn vessels (3.4, rule 2)
    def vessel_samples(self, box: tuple[float, float, float, float], step: float = 0.004) -> dict[str, np.ndarray]:
        """Sample points every `step` mm on the segments of the node table that touch the box,
        with radius, type, flow, kept flag, and the depth of 3.4, rule 2 (before crossings)."""
        nodes = self.nodes
        par = nodes["parent"].to_numpy()
        has = par >= 0
        child = np.flatnonzero(has)
        pa = nodes.index.get_indexer(par[child])
        xy = nodes[["x", "y"]].to_numpy(float)
        a, b = xy[pa], xy[child]
        x0, x1, y0, y1 = box
        near = (np.maximum(a[:, 0], b[:, 0]) > x0) & (np.minimum(a[:, 0], b[:, 0]) < x1)
        near &= (np.maximum(a[:, 1], b[:, 1]) > y0) & (np.minimum(a[:, 1], b[:, 1]) < y1)
        a, b, child = a[near], b[near], child[near]
        length = np.hypot(*(b - a).T)
        count = np.maximum(np.ceil(length / step).astype(int), 1)
        seg = np.repeat(np.arange(len(a)), count)
        first = np.cumsum(count) - count
        t = (np.arange(count.sum()) - first[seg] + 0.5) / count[seg]
        pts = a[seg] + (b[seg] - a[seg]) * t[:, None]
        radius = nodes["radius"].to_numpy(float)[child][seg]
        vtype = nodes["vtype"].to_numpy()[child][seg]
        flow = nodes["flow"].to_numpy(float)[child][seg]
        lay = self.layers(pts[:, 0], pts[:, 1])
        on_disc = np.hypot(pts[:, 0] - self.disc[0], pts[:, 1] - self.disc[1]) < self.disc_radius
        boundary = lay["z_nfl_gcl"] + np.where(vtype == 1, -3.0, 8.0) * UM
        riding = radius + 6.0 * UM + 0.3 * np.maximum(lay["nfl"] - 2 * radius - 6.0 * UM, 0.0)
        large = np.where(on_disc, 1.0, smoothstep((2e3 * radius - 20.0) / 40.0))
        depth = np.maximum(radius + 6.0 * UM, (1.0 - large) * boundary + large * riding)
        return dict(xy=pts, radius=radius, vtype=vtype, flow=flow, kept=flow >= P["twig_cut"], depth=depth,
                    row=child[seg], weight=(length / count)[seg], z_inl_opl=lay["z_inl_opl"], inner=lay["inner"])


# ----------------------------------------------------------------------------- growth's generator
def foam(points: np.ndarray, spacing: np.ndarray, radius_most: float | None = P["foam_radius_most"]):
    """growth/proto/beds.py, foam(); `radius_most` is the limit that the specification adds."""
    tri = Delaunay(points)
    simplices, neighbors = tri.simplices, tri.neighbors
    p0, p1, p2 = points[simplices[:, 0]], points[simplices[:, 1]], points[simplices[:, 2]]
    d = 2.0 * (p0[:, 0] * (p1[:, 1] - p2[:, 1]) + p1[:, 0] * (p2[:, 1] - p0[:, 1]) + p2[:, 0] * (p0[:, 1] - p1[:, 1]))
    d = np.where(np.abs(d) < 1e-15, 1e-15, d)
    s0, s1, s2 = (p0**2).sum(1), (p1**2).sum(1), (p2**2).sum(1)
    cx = (s0 * (p1[:, 1] - p2[:, 1]) + s1 * (p2[:, 1] - p0[:, 1]) + s2 * (p0[:, 1] - p1[:, 1])) / d
    cy = (s0 * (p2[:, 0] - p1[:, 0]) + s1 * (p0[:, 0] - p2[:, 0]) + s2 * (p1[:, 0] - p0[:, 0])) / d
    centre = np.column_stack([cx, cy])
    circumradius = np.hypot(*(centre - p0).T)
    good = circumradius < P["foam_radius"] * spacing[simplices].mean(axis=1)
    if radius_most is not None:
        good &= circumradius < radius_most
    t = np.repeat(np.arange(len(simplices)), 3)
    k = np.tile(np.arange(3), len(simplices))
    other = neighbors[t, k]
    use = (other > t) & good[t] & good[np.maximum(other, 0)]
    t, k, other = t[use], k[use], other[use]
    left = simplices[t, (k + 1) % 3]
    right = simplices[t, (k + 2) % 3]
    return centre, np.column_stack([t, other]), left, right, circumradius, good


def keep_apart(n, i, j, priority, passes, chosen=None):
    i, j = np.r_[i, j], np.r_[j, i]
    chosen = np.zeros(n, bool) if chosen is None else chosen
    open_ = ~chosen
    blocked = np.zeros(n, bool)
    blocked[i[chosen[j]]] = True
    open_ &= ~blocked
    for _ in range(passes):
        live = open_[i] & open_[j]
        beaten = np.zeros(n, bool)
        beaten[i[live & (priority[j] > priority[i])]] = True
        new = open_ & ~beaten
        chosen |= new
        blocked = np.zeros(n, bool)
        blocked[i[new[j]]] = True
        open_ &= ~new & ~blocked
    return chosen


def hard_core(points, gap, priority, passes, always=None, axis=None, stretch=None):
    n = len(points)
    chosen = np.zeros(n, bool) if always is None else always.copy()
    if n < 2:
        return np.ones(n, bool)
    near = cKDTree(points).query_ball_point(points, gap if stretch is None else gap * stretch)
    count = np.fromiter((len(c) for c in near), dtype=np.int64, count=n)
    i = np.repeat(np.arange(n), count)
    j = np.fromiter((k for c in near for k in c), dtype=np.int64, count=int(count.sum()))
    m = i != j
    if stretch is not None:
        d = points[j] - points[i]
        along = d[:, 0] * np.cos(axis[i]) + d[:, 1] * np.sin(axis[i])
        across = -d[:, 0] * np.sin(axis[i]) + d[:, 1] * np.cos(axis[i])
        m &= np.hypot(along / stretch[i], across * stretch[i]) < gap[i]
    return keep_apart(n, i[m], j[m], priority, passes, chosen)


def plexus_mesh(
    seed: int, stream: int, box: tuple[float, float, float, float],
    cells_per_area: Callable[[np.ndarray], np.ndarray], axis: Callable[[np.ndarray], np.ndarray],
    stretch: Callable[[np.ndarray], np.ndarray], kind_of_place: Callable[[np.ndarray], np.ndarray],
    always: dict[str, np.ndarray] | None = None, pad: float = P["pad"], radius_most: float | None = P["foam_radius_most"],
    passes: int = P["cell_passes"],
) -> dict[str, np.ndarray]:
    """Section 3.1, steps 1 to 4. Returns the centres that stay and the foam between them."""
    x0, x1, y0, y1 = box
    big = (x0 - pad, x1 + pad, y0 - pad, y1 + pad)
    pts, ci, cj = tissue.lattice(seed, stream, P["cell_lattice"], big, P["cell_jitter"])
    kind = kind_of_place(pts)
    n = cells_per_area(pts)
    least = (P["cell_gap"] / P["cell_gap_most"]) ** 2
    packed = np.maximum(n, least)
    lattice_per_area = 1.0 / (np.sqrt(3.0) / 2.0 * P["cell_lattice"] ** 2)
    stay = tissue.hash01(seed, stream + 1, ci, cj) < P["cell_candidates"] * packed / lattice_per_area
    stay &= n > 0  # the caller returns 0 where no candidate may stand ("no candidate where L_b is below 0.75")
    stay = np.where(kind == 3, True, stay) & (kind != 2)
    pts, ci, cj, kind, n, packed = pts[stay], ci[stay], cj[stay], kind[stay], n[stay], packed[stay]
    is_always = np.zeros(len(pts), bool)
    empty_always = np.zeros(len(pts), bool)
    if always is not None and len(always["xy"]):
        m = (always["xy"][:, 0] >= big[0]) & (always["xy"][:, 0] < big[1]) & (always["xy"][:, 1] >= big[2]) & (always["xy"][:, 1] < big[3])
        pts = np.vstack([pts, always["xy"][m]])
        ci, cj = np.r_[ci, always["cell"][m, 0]], np.r_[cj, always["cell"][m, 1]]
        kind = np.r_[kind, np.where(always["empty"][m], 1, 0)]
        n, packed = np.r_[n, always["cells_per_area"][m]], np.r_[packed, always["cells_per_area"][m]]
        is_always = np.r_[is_always, np.ones(int(m.sum()), bool)]
        empty_always = np.r_[empty_always, always["empty"][m]]
    priority = tissue.hash01(seed, stream + 1, ci, cj, np.int64(1))
    fixed = is_always | (kind == 3)
    kept = hard_core(pts, P["cell_gap"] / np.sqrt(packed), priority, passes, always=fixed, axis=axis(pts), stretch=stretch(pts))
    kept &= fixed | (tissue.hash01(seed, stream + 1, ci, cj, np.int64(2)) < n / packed)
    candidates = len(pts)
    pts, ci, cj, kind, n, is_always = pts[kept], ci[kept], cj[kept], kind[kept], n[kept], is_always[kept]
    empty = (kind == 1) | (kind == 3)
    spacing = np.sqrt(2.0 / (np.sqrt(3.0) * np.maximum(n, 1e-9)))
    vertex, edges, left, right, circumradius, good = foam(pts, spacing, radius_most)
    keep = ~(empty[left] & empty[right])
    edges, left, right = edges[keep], left[keep], right[keep]
    border = empty[left] != empty[right]
    ring = border & is_always[left] & is_always[right]
    inside = (vertex[:, 0] >= x0) & (vertex[:, 0] < x1) & (vertex[:, 1] >= y0) & (vertex[:, 1] < y1)
    inbox = inside[edges[:, 0]] & inside[edges[:, 1]]
    return dict(centres=pts, cell=np.column_stack([ci, cj]), empty=empty, kind=kind, n=n, always=is_always,
                vertex=vertex, edges=edges[inbox], left=left[inbox], right=right[inbox], border=border[inbox], ring=ring[inbox],
                candidates=candidates, circumradius=circumradius, good=good)


def edge_lengths(mesh: dict[str, np.ndarray]) -> np.ndarray:
    v, e = mesh["vertex"], mesh["edges"]
    return np.hypot(*(v[e[:, 0]] - v[e[:, 1]]).T)


def ring_centres(eye: Eye) -> dict[str, np.ndarray]:
    """3.2, step 4: the two rows of `always` centres on the outline R_w."""
    theta = np.linspace(0.0, 2 * np.pi, 1441)
    r = eye.zone_wobble(theta)
    perimeter = float(np.hypot(np.diff(r), 0.5 * (r[1:] + r[:-1]) * np.diff(theta)).sum())
    count = max(int(round(perimeter / P["ring_pitch"])), 12)
    k = np.arange(count)
    h = [tissue.hash01(eye.seed, S_RINGCELL, k, np.int64(j)) for j in range(4)]
    phase = eye.t["ring_phase"]
    t_out = 2 * np.pi * (k + phase + 0.5 + 0.5 * (h[0] - 0.5)) / count
    t_in = 2 * np.pi * (k + phase + 0.5 * (h[1] - 0.5)) / count
    off = P["ring_offset"]
    r_out = eye.zone_wobble(t_out) + off * (0.8 + 0.5 * h[2])
    r_in = eye.zone_wobble(t_in) - off * (0.8 + 0.5 * h[3])
    xy = np.vstack([np.column_stack([r_out * np.cos(t_out), r_out * np.sin(t_out)]),
                    np.column_stack([r_in * np.cos(t_in), r_in * np.sin(t_in)])])
    cell = np.column_stack([np.r_[-(10**6) - k, -(10**6) - k], np.r_[np.full(count, 1), np.full(count, -1)]])
    return dict(xy=xy, cell=cell, empty=np.r_[np.zeros(count, bool), np.ones(count, bool)],
                cells_per_area=np.full(2 * count, 1.0 / (P["ring_pitch"] * 2 * P["ring_offset"])), count=count, perimeter=perimeter)


def bed_fields(eye: Eye, bed: int, vessels: dict[str, np.ndarray] | None = None, probe_all_near: bool = False,
               patch: bool = True, sleeves: bool = True, sleeve_vtypes: tuple[int, ...] = (1, 2)):
    """The four fields of 3.2, steps 1 to 3, for bed 1, 2 or 3, as closures over an eye.

    `probe_all_near`: growth's reading (every cell nearer than 0.06 mm to the inner edge, inside
    or outside, takes the density of the point 0.06 mm outside it). False is the reading of the
    text of the specification (only cells inside the edge)."""
    seed = eye.seed
    extra = {1: None, 2: 20.0, 3: 32.0}[bed]
    tree = radius_s = clear_s = f_s = None
    if bed == 1 and vessels is not None and sleeves:
        keptv = vessels["kept"] & np.isin(vessels["vtype"], sleeve_vtypes)
        pts = vessels["xy"][keptv]
        radius_s = vessels["radius"][keptv]
        lumen_um = 2e3 * radius_s
        lo, hi, least = P["free_zone_taper"]
        share = least + (1.0 - least) * np.clip((lumen_um - lo) / (hi - lo), 0.0, 1.0)
        clear_s = np.where(vessels["vtype"][keptv] == 1, eye.t["free_zone_um"] * share, P["vein_clearance"]) * UM
        sheet = eye.bed1_sheet_depth(pts[:, 0], pts[:, 1])
        lower_wall = vessels["depth"][keptv] + radius_s
        f_s = 1.0 - smoothstep((1e3 * (sheet - lower_wall) - P["sleeve_fade"][0]) / (P["sleeve_fade"][1] - P["sleeve_fade"][0]))
        tree = cKDTree(pts)

    def edge_distance(xy: np.ndarray) -> np.ndarray:
        return np.hypot(xy[:, 0], xy[:, 1]) - eye.edge_radius(np.arctan2(xy[:, 1], xy[:, 0]), extra)

    def sleeve(xy: np.ndarray):
        if tree is None:
            return None
        dist, near = tree.query(xy)
        return dist, radius_s[near], clear_s[near], f_s[near]

    def kind_of_place(xy: np.ndarray) -> np.ndarray:
        x, y = xy[:, 0], xy[:, 1]
        out = edge_distance(xy)
        kind = np.zeros(len(xy), np.int64)
        length = eye.formula_length(bed, x, y)
        kind[(out <= 0) | ~eye.exists(bed, x, y) | (length < P["least_length"])] = 1
        s = sleeve(xy)
        if s is not None:
            dist, radius, clear, f = s
            ragged = np.clip(spec_noise(seed, S_SLEEVE, xy, P["sleeve_ragged"][1], P["sleeve_ragged"][2]), -2.0, 2.0)
            in_sleeve = dist < (radius + clear) * f
            kind[in_sleeve] = 1
            kind[(dist < P["sleeve_strip"] * UM) & (f > 0.5)] = 3
            wide = (2.0 * (radius + clear * (1.0 + P["sleeve_ragged"][0] * ragged)) + P["sleeve_strip"] * UM) * f
            kind[~in_sleeve & (dist < wide) & (kind != 3)] = 2
        if bed == 1:
            kind[np.abs(out) < P["ring_clear"] * P["ring_offset"]] = 2
        return kind

    def cells_per_area(xy: np.ndarray) -> np.ndarray:
        x, y = xy[:, 0], xy[:, 1]
        out = edge_distance(xy)
        probe = xy.copy()
        near = (out < P["edge_probe"]) if probe_all_near else (out <= 0)
        if near.any():
            theta = np.arctan2(y[near], x[near])
            r = eye.edge_radius(theta, extra) + P["edge_probe"]
            probe[near] = np.column_stack([r * np.cos(theta), r * np.sin(theta)])
        length = eye.formula_length(bed, probe[:, 0], probe[:, 1])
        # OPEN: what an empty place on the disc or beyond the end of bed 2 takes is not said;
        # the formula value at the place itself is used here.
        m = spec_noise(seed, S_PATCH + bed, xy, P["density_noise"][1], P["density_noise"][2]) if patch else np.zeros(len(xy))
        wanted = length * P["primitive_excess"][bed - 1] * np.exp(P["density_noise"][0] * m - 0.005 * patch)
        n = (wanted / P["foam_length"]) ** 2
        return np.where(length < 0.5 * P["least_length"], 0.0, n)

    def axis(xy: np.ndarray) -> np.ndarray:
        return np.arctan2(xy[:, 1], xy[:, 0])

    def stretch(xy: np.ndarray) -> np.ndarray:
        out = edge_distance(xy)
        lo, hi = P["radial_reach"]
        return 1.0 + (P["radial_stretch"][bed - 1] - 1.0) * (1.0 - np.clip((out - lo) / (hi - lo), 0.0, 1.0))

    return cells_per_area, axis, stretch, kind_of_place, edge_distance


def length_in_band(mesh: dict[str, np.ndarray], measure: Callable[[np.ndarray], np.ndarray], lo: float, hi: float,
                   select: np.ndarray | None = None, samples: int = 6) -> float:
    """Length of the edges (optionally a subset) whose points have lo <= measure < hi (mm)."""
    v, e = mesh["vertex"], mesh["edges"]
    if select is not None:
        e = e[select]
    a, b = v[e[:, 0]], v[e[:, 1]]
    length = np.hypot(*(b - a).T)
    total = 0.0
    for s in range(samples):
        t = (s + 0.5) / samples
        p = a + (b - a) * t
        m = measure(p)
        total += float((length * ((m >= lo) & (m < hi))).sum()) / samples
    return total
