"""The attacker's rig (attack_work/speclib.py, imported unchanged) with the remedies that the
answers put into the specification, so that each remedy is run before it is written down.

Remedies switched on here (each by an option, so that one can be taken out again):
- beds 2 and 3 exist outside a closed contour about the fovea (fault 9), not where the retina is thick;
- one disc radius for beds 1 to 3, no cut of bed 2 at e = 0.93, the bed ends at `least_length`
  and its empty cells beyond the end keep the density of the end (fault 6);
- the fill-in of a bed multiplies cells per area (fault 11);
- sleeves beside kept arteries only (fault 10);
- a place of the plan exists where the target length of its bed is at least `place_least`,
  and a place whose point is not of kind 0 is moved to the nearest point of kind 0 by a fixed
  rule (fault 2).
Nothing here is the package; it is a test rig.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ATTACK = HERE.parent / "attack_work"
sys.path.insert(0, str(ATTACK))
import speclib as sl  # noqa: E402
from speclib import P, UM, smoothstep, spec_noise  # noqa: E402
from tissue import hash01  # noqa: E402

OPT: dict[str, Any] = dict(
    least_length=5.0,        # mm/mm2: a bed ends where its target falls below this (was 1.5)
    disc_edge=1.0,           # disc radii: beds 1 to 3 do not exist nearer to the disc centre
    fill_on_cells=True,
    sleeve_vtypes=(1,),
    contour_edges=True,
    place_least=5.0,         # mm/mm2: a place of the plan exists where the target length is at least this
    place_move_step=0.02,    # mm
    place_move_rings=6,
    ring_by_arc=True,        # the two rows of the ring by arc length along the outline (found in X9)
    ring_smooth=0.12,        # mm: the outline is low-passed along its arc before the rows are laid
    ring_clear_vessel=0.045, # mm: the outline stays this far inside the wall of every drawn vessel (before the low-pass)
    ring_notch=0.5,          # mm per mm of arc: how fast that limit rises to both sides of a vessel
    sleeve_from_ring=(0.05, 0.15),  # mm outside the outline: no sleeve nearer than the first, the whole sleeve from the second
)


def formula_length(eye: sl.Eye, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Target length per area of 2.2 as the formula gives it at a place, whether the bed is present there or not."""
    r = np.hypot(x, y)
    if bed == 1:
        shape = np.interp(r, *P["svp_fall"])
    elif bed == 3:
        shape = np.interp(r, *P["dcp_fall"])
    else:
        ax = np.where(x < 0, P["icp_axes"][0], P["icp_axes"][1])
        ay = np.where(y > 0, P["icp_axes"][2], P["icp_axes"][3])
        shape = np.exp(-((np.hypot(x / ax, y / ay) / P["icp_fade"][0]) ** P["icp_fade"][1]))
    least, span, start = P["rise"][bed - 1]
    big_f = smoothstep((r - P["foveal_reach"][0]) / (P["foveal_reach"][1] - P["foveal_reach"][0]))
    g = least + (1.0 - least) * smoothstep((eye.inner_um(x, y) - eye.t["t_crit"] - start) / span)
    g = g + (1.0 - g) * big_f
    fill = np.sqrt(g) if OPT["fill_on_cells"] else g
    return P["length"][bed] * shape * fill * eye.t["density"] * eye.t["density_bed"][bed]


def bed_fields(eye: sl.Eye, bed: int, vessels: dict[str, np.ndarray] | None = None, patch: bool = True,
               hole: Callable[[np.ndarray], np.ndarray] | None = None):
    """The fields of 3.2, steps 1 to 3, with the remedies. Returns cells_per_area, axis, stretch,
    kind_of_place, edge_distance, target_length (the length of the plan: 0 where the bed is not)."""
    seed = eye.seed
    extra = {1: None, 2: 20.0, 3: 32.0}[bed]
    tree = radius_s = clear_s = f_s = None
    if bed == 1 and vessels is not None:
        keptv = vessels["kept"] & np.isin(vessels["vtype"], OPT["sleeve_vtypes"])
        pts = vessels["xy"][keptv]
        radius_s = vessels["radius"][keptv]
        lumen_um = 2e3 * radius_s
        lo, hi, least = P["free_zone_taper"]
        share = least + (1.0 - least) * np.clip((lumen_um - lo) / (hi - lo), 0.0, 1.0)
        clear_s = np.where(vessels["vtype"][keptv] == 1, eye.t["free_zone_um"] * share, P["vein_clearance"]) * UM
        sheet = eye.bed1_sheet_depth(pts[:, 0], pts[:, 1])
        lower_wall = vessels["depth"][keptv] + radius_s
        f_s = 1.0 - smoothstep((1e3 * (sheet - lower_wall) - P["sleeve_fade"][0]) / (P["sleeve_fade"][1] - P["sleeve_fade"][0]))
        lo_r, hi_r = OPT["sleeve_from_ring"]
        f_s = f_s * smoothstep((np.hypot(pts[:, 0], pts[:, 1]) - eye.edge_radius(np.arctan2(pts[:, 1], pts[:, 0])) - lo_r) / (hi_r - lo_r))
        tree = cKDTree(pts)

    def edge_distance(xy: np.ndarray) -> np.ndarray:
        return np.hypot(xy[:, 0], xy[:, 1]) - eye.edge_radius(np.arctan2(xy[:, 1], xy[:, 0]), extra)

    def present(xy: np.ndarray) -> np.ndarray:
        from_disc = np.hypot(xy[:, 0] - eye.disc[0], xy[:, 1] - eye.disc[1])
        ok = (edge_distance(xy) > 0) & (from_disc > OPT["disc_edge"] * eye.disc_radius)
        if not OPT["contour_edges"] and bed > 1:
            ok &= eye.inner_um(xy[:, 0], xy[:, 1]) >= eye.t["t_crit"] + extra
        if hole is not None:
            ok &= ~hole(xy)
        return ok

    def length_at(xy: np.ndarray) -> np.ndarray:
        """The formula at the place; inside the inner edge, at the point 0.06 mm outside it."""
        out = edge_distance(xy)
        probe = xy.copy()
        near = out <= 0
        if near.any():
            theta = np.arctan2(xy[near, 1], xy[near, 0])
            r = eye.edge_radius(theta, extra) + P["edge_probe"]
            probe[near] = np.column_stack([r * np.cos(theta), r * np.sin(theta)])
        return formula_length(eye, bed, probe[:, 0], probe[:, 1])

    def target_length(xy: np.ndarray) -> np.ndarray:
        """What the plan reads: the target length of the bed, 0 where the bed is not."""
        length = formula_length(eye, bed, xy[:, 0], xy[:, 1])
        return np.where(present(xy) & (length >= OPT["least_length"]), length, 0.0)

    def sleeve(xy: np.ndarray):
        if tree is None:
            return None
        dist, near = tree.query(xy)
        return dist, radius_s[near], clear_s[near], f_s[near]

    def kind_of_place(xy: np.ndarray) -> np.ndarray:
        out = edge_distance(xy)
        kind = np.zeros(len(xy), np.int64)
        kind[~present(xy) | (length_at(xy) < OPT["least_length"])] = 1
        s = sleeve(xy)
        if s is not None:
            dist, radius, clear, f = s
            ragged = np.clip(spec_noise(seed, sl.S_SLEEVE, xy, P["sleeve_ragged"][1], P["sleeve_ragged"][2]), -2.0, 2.0)
            in_sleeve = dist < (radius + clear) * f
            kind[in_sleeve] = 1
            kind[(dist < P["sleeve_strip"] * UM) & (f > 0.5)] = 3
            wide = (2.0 * (radius + clear * (1.0 + P["sleeve_ragged"][0] * ragged)) + P["sleeve_strip"] * UM) * f
            kind[~in_sleeve & (dist < wide) & (kind != 3) & (kind != 1)] = 2
        if bed == 1:
            band = (outline_distance(eye, xy) if OPT.get("ring_by_arc", True) else np.abs(out)) < P["ring_clear"] * P["ring_offset"]
            kind[band & (kind != 3)] = 2
        return kind

    def cells_per_area(xy: np.ndarray) -> np.ndarray:
        length = length_at(xy)
        m = spec_noise(seed, sl.S_PATCH + bed, xy, P["density_noise"][1], P["density_noise"][2]) if patch else np.zeros(len(xy))
        # an empty place beyond the end of a bed keeps the density of the end; no candidate below half of it
        wanted = np.maximum(length, OPT["least_length"]) * P["primitive_excess"][bed - 1] * np.exp(P["density_noise"][0] * m - 0.005 * patch)
        n = (wanted / P["foam_length"]) ** 2
        return np.where(length < 0.5 * OPT["least_length"], 0.0, n)

    def axis(xy: np.ndarray) -> np.ndarray:
        return np.arctan2(xy[:, 1], xy[:, 0])

    def stretch(xy: np.ndarray) -> np.ndarray:
        out = edge_distance(xy)
        lo, hi = P["radial_reach"]
        return 1.0 + (P["radial_stretch"][bed - 1] - 1.0) * (1.0 - np.clip((out - lo) / (hi - lo), 0.0, 1.0))

    return cells_per_area, axis, stretch, kind_of_place, edge_distance, target_length


def prune(vertex: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """3.2, step 8: vessels that end at a junction with one vessel go, until none is left. Returns the mask of what stays."""
    alive = np.ones(len(edges), bool)
    while True:
        deg = np.bincount(edges[alive].ravel(), minlength=len(vertex))
        bad = alive & ((deg[edges[:, 0]] == 1) | (deg[edges[:, 1]] == 1))
        if not bad.any():
            return alive
        alive &= ~bad


def lattice(seed: int, pitch: float, jitter: float, box: tuple[float, float, float, float], stream: int = 901,
            angle: float | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """5.1, item 1: square lattice at absolute coordinates, turned by the trait lattice_angle; the points
    in the box and the two indices of their cells."""
    if angle is None:
        angle = 0.5 * np.pi * float(hash01(seed, 900, np.int64(17)))
    x0, x1, y0, y1 = box
    reach = np.hypot(max(abs(x0), abs(x1)), max(abs(y0), abs(y1))) + pitch
    span = int(np.ceil(reach / pitch)) + 1
    i, j = np.meshgrid(np.arange(-span, span), np.arange(-span, span))
    i, j = i.ravel(), j.ravel()
    rad = jitter * pitch * np.sqrt(hash01(seed, stream, i, j, np.int64(1)))
    ang = 2 * np.pi * hash01(seed, stream, i, j, np.int64(2))
    ax, ay = pitch * (i + 0.5), pitch * (j + 0.5)
    q = np.column_stack([ax * np.cos(angle) - ay * np.sin(angle) + rad * np.cos(ang),
                         ax * np.sin(angle) + ay * np.cos(angle) + rad * np.sin(ang)])
    m = (q[:, 0] >= x0) & (q[:, 0] < x1) & (q[:, 1] >= y0) & (q[:, 1] < y1)
    return q[m], i[m], j[m]


def move_to_kind0(seed: int, q: np.ndarray, i: np.ndarray, j: np.ndarray, kind_fn: Callable, length_fn: Callable,
                  least: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A place whose point is not of kind 0 (or where the bed is too thin) is moved to the first point
    of kind 0 with enough bed on rings of 8 directions (the first direction hashed from the cell),
    20 um apart, out to 0.12 mm. Returns the places, whether each exists, and how far it moved."""
    q = q.copy()
    ok = (kind_fn(q) == 0) & (length_fn(q) >= least)
    moved = np.zeros(len(q))
    first = 2 * np.pi * hash01(seed, 905, i, j)
    for ring in range(1, OPT["place_move_rings"] + 1):
        for m in range(8):
            todo = np.flatnonzero(~ok)
            if not len(todo):
                return q, ok, moved
            a = first[todo] + 2 * np.pi * m / 8.0
            trial = q[todo] + ring * OPT["place_move_step"] * np.column_stack([np.cos(a), np.sin(a)])
            good = (kind_fn(trial) == 0) & (length_fn(trial) >= least)
            q[todo[good]] = trial[good]
            moved[todo[good]] = ring * OPT["place_move_step"]
            ok[todo[good]] = True
    return q, ok, moved


def to_segments(points: np.ndarray, a: np.ndarray, b: np.ndarray, k: int = 24) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Distance from each point to the nearest of the segments (a, b), which segment, and the nearest point on it."""
    if len(a) == 0:
        return np.full(len(points), np.inf), np.full(len(points), -1), points.copy()
    mid = 0.5 * (a + b)
    k = min(k, len(mid))
    _, cand = cKDTree(mid).query(points, k=k)
    cand = cand.reshape(len(points), -1)
    best = np.full(len(points), np.inf)
    which = np.full(len(points), -1)
    foot = points.copy()
    for c in range(k):
        s0, s1 = a[cand[:, c]], b[cand[:, c]]
        d = s1 - s0
        t = np.clip(((points - s0) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0.0, 1.0)
        p = s0 + d * t[:, None]
        dist = np.hypot(*(points - p).T)
        better = dist < best
        best[better], which[better], foot[better] = dist[better], cand[better, c], p[better]
    return best, which, foot


# ----------------------------------------------------------------------------- the ring, by arc length (found in X9)
def outline_polygon(eye: sl.Eye, count: int = 2880) -> tuple[np.ndarray, np.ndarray, float]:
    """The outline of the ring as a closed polygon, counter-clockwise, with the arc length at each
    point and the perimeter: R_w of 2.4, kept inside every drawn vessel (if `install_ring` gave the
    eye its vessels), then low-passed along its arc."""
    if getattr(eye, "_ring_polygon", None) is not None:
        return eye._ring_polygon
    theta = np.linspace(0.0, 2 * np.pi, count, endpoint=False)
    r = eye.zone_wobble(theta)
    guard = getattr(eye, "_ring_guard", None)
    if guard is not None and len(guard[0]):
        gr, gt, gcl = guard                                   # radius of the wall, angle, clearance of each vessel sample near the fovea
        limit = np.full(count, np.inf)
        for k in range(0, len(gr), 4000):
            d = np.abs((theta[:, None] - gt[None, k:k + 4000] + np.pi) % (2 * np.pi) - np.pi)
            limit = np.minimum(limit, (gr[None, k:k + 4000] - gcl[None, k:k + 4000] + OPT["ring_notch"] * gr[None, k:k + 4000] * d).min(axis=1))
        eye._ring_guard_moved = float((limit < r).mean()), float(1e3 * np.maximum(r - limit, 0).max())
        r = np.minimum(r, limit)
    p = np.column_stack([r * np.cos(theta), r * np.sin(theta)])
    width = OPT.get("ring_smooth", 0.0)
    if width > 0:      # low-pass along the arc: a Hann window of this full width at half height
        step = float(np.hypot(*(np.roll(p, -1, axis=0) - p).T).mean())
        half = max(int(round(width / step)), 1)
        kernel = np.hanning(2 * half + 1); kernel /= kernel.sum()
        p = np.column_stack([np.convolve(np.r_[p[-half:, c], p[:, c], p[:half, c]], kernel, mode="valid") for c in (0, 1)])
    seg = np.hypot(*(np.roll(p, -1, axis=0) - p).T)
    s = np.r_[0.0, np.cumsum(seg)[:-1]]
    return p, s, float(seg.sum())


def install_ring(eye: sl.Eye, vessels: dict[str, np.ndarray] | None) -> None:
    """Make the outline of the ring (guarded by the drawn vessels, low-passed) the inner edge of bed 1 of this eye."""
    eye._ring_polygon = None
    eye._ring_guard = None
    if vessels is not None:
        r = np.hypot(*vessels["xy"].T)
        near = r < 1.2
        eye._ring_guard = (r[near] - vessels["radius"][near], np.arctan2(vessels["xy"][near, 1], vessels["xy"][near, 0]), np.full(int(near.sum()), OPT["ring_clear_vessel"]))
    eye._ring_polygon = outline_polygon(eye)
    p = eye._ring_polygon[0]
    ang = np.mod(np.arctan2(p[:, 1], p[:, 0]), 2 * np.pi)
    order = np.argsort(ang)
    eye._edges[-1.0] = np.interp(eye._theta, np.r_[ang[order][-1] - 2 * np.pi, ang[order], ang[order][0] + 2 * np.pi], np.r_[np.hypot(*p[order][-1]), np.hypot(*p[order].T), np.hypot(*p[order][0])])
    eye._outline_tree = cKDTree(p)


def on_outline(p: np.ndarray, s: np.ndarray, perimeter: float, where: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Point of the outline at the arc length `where` (wrapped) and the outward unit normal there."""
    w = np.mod(where, perimeter)
    px = np.interp(w, np.r_[s, perimeter], np.r_[p[:, 0], p[0, 0]])
    py = np.interp(w, np.r_[s, perimeter], np.r_[p[:, 1], p[0, 1]])
    h = 0.004
    ax = np.interp(np.mod(w + h, perimeter), np.r_[s, perimeter], np.r_[p[:, 0], p[0, 0]]) - np.interp(np.mod(w - h, perimeter), np.r_[s, perimeter], np.r_[p[:, 0], p[0, 0]])
    ay = np.interp(np.mod(w + h, perimeter), np.r_[s, perimeter], np.r_[p[:, 1], p[0, 1]]) - np.interp(np.mod(w - h, perimeter), np.r_[s, perimeter], np.r_[p[:, 1], p[0, 1]])
    norm = np.maximum(np.hypot(ax, ay), 1e-12)
    return np.column_stack([px, py]), np.column_stack([ay / norm, -ax / norm])


def ring_centres_arc(eye: sl.Eye) -> dict[str, np.ndarray]:
    """3.2, step 4, with the two rows spaced by arc length along the outline and set off along its normal."""
    p, s, perimeter = outline_polygon(eye)
    count = max(int(round(perimeter / P["ring_pitch"])), 12)
    k = np.arange(count)
    h = [hash01(eye.seed, sl.S_RINGCELL, k, np.int64(j)) for j in range(4)]
    phase = eye.t["ring_phase"]
    step = perimeter / count
    jit = OPT.get("ring_jitter", 0.3)
    q_out, n_out = on_outline(p, s, perimeter, (k + phase + 0.5 + jit * (h[0] - 0.5)) * step)
    q_in, n_in = on_outline(p, s, perimeter, (k + phase + jit * (h[1] - 0.5)) * step)
    off = P["ring_offset"]
    xy = np.vstack([q_out + (off * (0.8 + 0.5 * h[2]))[:, None] * n_out, q_in - (off * (0.8 + 0.5 * h[3]))[:, None] * n_in])
    cell = np.column_stack([np.r_[-(10**6) - k, -(10**6) - k], np.r_[np.full(count, 1), np.full(count, -1)]])
    return dict(xy=xy, cell=cell, empty=np.r_[np.zeros(count, bool), np.ones(count, bool)],
                cells_per_area=np.full(2 * count, 1.0 / (P["ring_pitch"] * 2 * P["ring_offset"])), count=count, perimeter=perimeter, polygon=p)


def outline_distance(eye: sl.Eye, xy: np.ndarray) -> np.ndarray:
    """Distance (not signed) from each point to the outline polygon."""
    if not hasattr(eye, "_outline_tree"):
        p, s, perimeter = outline_polygon(eye)
        eye._outline_tree = cKDTree(p)
    return eye._outline_tree.query(xy)[0]


def foveal_ring(mesh: dict[str, np.ndarray]) -> np.ndarray:
    """The terminal ring as the border of the empty region that holds the inner row: the edges
    between a cell of the bed and an empty cell that is joined to the inner row through empty
    cells. Closed by construction, whichever centres take part (found in X9)."""
    from scipy import sparse
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import Delaunay
    c, empty, always = mesh["centres"], mesh["empty"], mesh["always"]
    tri = Delaunay(c)
    s = tri.simplices
    pairs = np.vstack([s[:, [0, 1]], s[:, [1, 2]], s[:, [0, 2]]])
    both = empty[pairs[:, 0]] & empty[pairs[:, 1]]
    # two empty cells are joined only if their centres are near (the zone and a sleeve that passes it are different regions otherwise)
    near = np.hypot(*(c[pairs[:, 0]] - c[pairs[:, 1]]).T) < 0.5
    g = sparse.coo_matrix((np.ones(int((both & near).sum())), (pairs[both & near, 0], pairs[both & near, 1])), shape=(len(c), len(c)))
    _, label = connected_components(g, directed=False)
    seeds = np.unique(label[empty & always])
    in_zone = empty & np.isin(label, seeds)
    left, right = mesh["left"], mesh["right"]
    return (in_zone[left] & ~empty[right]) | (in_zone[right] & ~empty[left])


def zone_ring(eye: sl.Eye, mesh: dict[str, np.ndarray]) -> np.ndarray:
    """The terminal ring: the border edges whose empty cell has its centre inside the outline of the ring."""
    c, empty = mesh["centres"], mesh["empty"]
    inside = np.hypot(c[:, 0], c[:, 1]) < eye.edge_radius(np.arctan2(c[:, 1], c[:, 0]))
    left, right = mesh["left"], mesh["right"]
    return (empty[left] & inside[left] & ~empty[right]) | (empty[right] & inside[right] & ~empty[left])
