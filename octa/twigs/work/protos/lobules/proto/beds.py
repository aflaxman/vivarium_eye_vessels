"""Parameters, the graph of a field, and the vessels of the units (the arms of an arteriole in a
bed, the stems of a collecting venule) of the prototype "lobules".

The beds themselves are laid by strands.py; field.py puts everything together.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import math

import layers as L
from plan import ARTERY, VEIN
from strands import hash01

CAPILLARY = 3
NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING = 0, 1, 2, 3, 4
# roles of a link
TREE, A1, V1, MESH, RING, COLLECTING, DOWN, UP, BRIDGE, RPC, BORDER = range(11)
ROLE_NAMES = (
    "drawn vessel", "precapillary arteriole", "postcapillary venule", "capillary", "terminal ring",
    "collecting venule", "descending arteriole", "ascending venule", "capillary between beds",
    "radial peripapillary capillary", "border arcade",
)

PARAMS: dict[str, Any] = dict(
    # ---- the pattern of the beds (round 2): strands. Everything else below is the prototype "units" of round 1.
    halo=0.9,  # mm built beyond field and margin and not saved: see design.md, "reach"
    # mm between neighbouring strands where a bed is fully developed (calibrated: length per area at 2 mm nasal, loop areas)
    strand_gap=dict(svp=0.048, icp=0.0625, dcp=0.067),
    strands=dict(svp=dict(weave_own=0.25, link_every=1.2, link_gap=1.9), icp=dict(weave_own=0.8, weave_to=0.4, link_every=1.2, link_gap=1.15), dcp=dict(link_every=1.2, link_gap=2.0)),  # per bed: values of strands.PARAMS other than its defaults
    patch=(0.15, 0.25, 0.7),  # density of a bed varies from place to place: log SD and the wavelengths (mm) of the noise
    widest_gap=4.0,  # where a bed thins out its strands are at most this many times the full spacing apart
    artery_price=0,  # 0: the free zone of an artery of 15 um and more is a wall of the superficial bed (no capillary in it or across the artery)
    twig_price=3,  # a capillary that crosses a thin drawn vessel which the bed does not join counts this many times its length there (it passes under it)
    twig_cut_um=15.0,  # drawn vessels thinner than this have no capillary-free zone (specification, section 4)
    vein_extra=0.12,  # mm: a place on a larger vein counts this much further away than a place on a draining twig
    # a place along a twig, an arm or a stem counts further away by this share of its distance along the vessel (from the base of
    # the twig, the origin of the arm, the foot of the venule): capillaries leave and join it at an angle whose cosine this is
    along=dict(twig=0.6, arm=0.4, stem=0.5),
    edge_soft=0.09,  # mm inside the inner edge of the intermediate and the deep bed in which a capillary may still run ...
    edge_price=4,  # ... counting this many times its length ...
    edge_ring=0.012,  # ... but not nearer than this (mm) to the outline of the avascular zone
    meander_um=dict(svp=11.0, icp=14.0, dcp=11.0),  # the strands of a bed sway by this much (SD) ...
    meander_lengths=(0.09, 0.30),  # ... in waves of these lengths (mm)
    to_wall=(1.3, 6.0, 2.2),  # lattice pitches: a strand within 3.5 of a wall along which strands run is drawn up to 1.3 from it; the pull fades out at 6
    ring_bays=(0.022, 0.10, 0.30),  # the ring leaves the outline of the zone in bays: depth (mm per unit of a smooth field, where it is positive), wave lengths of the field (mm)
    zone_uneven=0.35,  # the free zone of an artery is wider than the trait says by this share times a smooth field where it is positive (waves of the field of the bays), at most 1.8 times
    sheet_reach=(0.06, 0.10),  # mm: a drawn vessel whose lower wall lies less than the first above the superficial sheet is in its way; the free zone of an artery fades out to the second
    waviness=0.8,  # fine waviness of a strand, in units of warp_um
    swirl=dict(svp=0.15, icp=0.30, dcp=0.20),  # rad (SD): the strands of a bed run at this angle to the steepest way, the angle varying ...
    swirl_lengths=(0.25, 0.70),  # ... in waves of these lengths (mm): fans turn into vortices
    wander_lengths=(0.20, 0.60),  # mm: waves of the direction that the strands of a weave have of their own
    # the stems of a collecting venule in the deep bed (design.md, "deep bed")
    stems=dict(
        mains=(1, 2, 0.6),  # further stems at the foot besides the trunk: least, most, share of lobules with the larger number
        mains_alone=(3, 4, 0.4),  # stems of a venule whose trunk is shorter than 30 um
        main_length=(0.11, 0.24),  # mm
        main_curl=8.0,  # rad per mm, largest
        side_first=(0.035, 0.060),  # mm along a stem to its first side branch
        side_every=(0.070, 0.100),  # mm between side branches
        side_angle=(0.8, 1.25),  # rad between a side branch and its stem
        side_length=(0.045, 0.100),  # mm
        clear=0.040,  # mm kept between two stems of one venule
        territory=0.8,  # a stem ends where it would be nearer to another venule than this share of its distance from its own
        wobble=0.9,  # rad per mm^0.5: random turning of a stem
    ),
    arm_curl=7.0,  # rad per mm, largest, of the arms of an arteriole or venule in the intermediate bed
    landing_reach=0.14,  # mm from where an arteriole comes down to the rib of the deep bed that it enters
    landing_apart=0.07,  # mm between two ribs that one arteriole enters
    deep_inlets=(0.20, 0.07),  # share of the ribs of the deep bed that a capillary from the arteriolar side of the intermediate bed enters at the ridge; its reach (mm)
    # ---- courses
    piece=0.010,  # mm: length of a straight piece of the output
    tree_piece=0.012,
    warp_um=4.5,  # amplitude of the waviness of capillaries
    leave_reach=0.10,  # mm: a strand that ends at the inner edge of its bed goes on to the nearest strand of the bed above within this distance
    bow=0.26,  # a vessel that is on no strand (a cross-link) bows to one side by up to this share of its length
    sinuous=0.09,  # sideways swing of a capillary between two junctions, as a share of their distance
    warp_lengths=(0.10, 0.25),  # mm
    # where beds exist
    icp_from_um=8.0,  # the intermediate bed begins where the inner retina is this much thicker than at the ring (Wang 2011: one layer of capillaries for about 70 um outside the rim)
    dcp_from_um=20.0,  # the deep bed (Bonnin 2024: its zone is about 110 um wider in radius)
    # how a bed fills in outward from its inner edge: (share of its length at the edge, um of inner retina over which it becomes full).
    # Tam 2010: 30 to 34 mm of capillary per mm^2 in the first 44 um outside the zone; Rosen 2019: the first 200 um hold 0.78 of the plateau
    foveal_rise=dict(svp=(0.2, 50.0), icp=(0.3, 45.0), dcp=(0.5, 35.0)),
    foveal_reach=(0.9, 1.5),  # mm from the fovea: between these distances the rules of the foveal slope fade out
    icp_axes=(7.9, 10.0, 8.5, 7.0),  # mm temporal, nasal, superior, inferior at which it is gone (Lavia 2020)
    icp_fade=(0.685, 2.2),  # length per area = exp(-(e / 0.685) ** 2.2) of the elliptical radius e (Lavia 2020: a quarter at e 0.79, a tenth at e 1)
    # (mm from the fovea, factor on the length per area): Lavia 2020 and Torres-Villaros 2026, temporal meridian, mean of the two samples
    svp_fall=((2.5, 1.0), (4.0, 0.77), (8.0, 0.50), (10.0, 0.36), (13.0, 0.30)),
    dcp_fall=((2.5, 1.0), (4.5, 0.88), (8.0, 0.79), (10.0, 0.66), (13.0, 0.60)),
    ring_spacing=0.032,  # mm between the points of the recorded outline of the zone
    ring_wobble=0.09,  # spread of the critical thickness along the ring
    # depth
    svp_level=(0.90, 0.18),
    svp_level_thin=(0.15, 15.0, 40.0),  # where the ganglion cell layer is thinner than 40 um the sheet rises, to 0.15 of it at 15 um (Lavia 2020: 70 um above the deep bed at 5 mm, 50 um at 8 mm)  # mean and spread of the place of the superficial sheet in the GCL (0 inner, 1 outer edge)
    icp_spread_um=5.0,
    dcp_spread_um=2.0,
    vessel_cover_um=6.0,  # tissue between the inner limiting membrane and the wall of a large vessel
    artery_above_um=3.0,  # centre of an arteriole above the NFL-GCL boundary, of a venule below it
    vein_below_um=8.0,
    crossing_gap_um=2.0,
    artery_on_top=(0.77, 0.62),  # share of crossings temporal and nasal of the disc; it gives 0.74 and 0.60 in the graph (Feist 1992)
    # capillary-free zone beside arteries (the trait free_zone_um is its full width beside an artery)
    free_zone_taper=(6.0, 22.0, 0.25),  # um: below 6 um a quarter of the width, the full width from 22 um
    vein_strip_from_um=15.0,
    # units
    twig_reach=0.30,  # mm of a terminal twig, from its tip, along which vessels of the superficial bed leave or enter it
    arms=dict(icp_feed=(3, 0.085), icp_drain=(2, 0.085)),  # short vessels of a unit in the intermediate bed: number, mm
    landings=(1, 2),  # ribs of the deep bed that the arteriole of one pathway enters
    flow_per_landing=600e-6,  # mm^3 per second: blood for which a pathway gets a second one
    apart=0.10,  # mm kept between where blood enters a bed and where it leaves it
    bridges=dict(svp_icp=0.045, icp_dcp=0.012),  # share of the points of a bed with a capillary to the next bed
    # lumens, as multiples of the capillary lumen of the eye (An 2020: capillary 6.9, a1 8.4, a2 10.9, v1 9.8, v2 12.1 um)
    lumen_sd=0.13,  # spread of the lumen from capillary to capillary (An 2020: 0.9 um on 6.9)
    a1=1.22, a2=1.58, a3=2.2, v1=1.42, v2=1.75, v3=2.7,
    # radial peripapillary capillaries (as in round 1)
    rpc_from_um=17.9,  # Jia 2017
    rpc_full_um=38.0,
    rpc_spacing_um=(46.0, 0.065, 30.0),  # spacing = max(30, 46 - 0.065 NFL) um (Yu 2015)
    rpc_more=0.85,  # candidates are laid this much denser: some find no place to join
    rpc_length=(0.45, 0.35),  # mm: median and log spread
    rpc_join=0.09,  # mm: an end joins a point of the superficial bed no further away than this
    rpc_reach=0.30,  # mm: how far an end looks for a feeding or draining twig where there is no such bed
    rpc_depth=(0.25, 0.90),  # share of the thickness of the fibre layer
)

STREAMS = dict(loops=41134, course=41135, svp=41101, icp=41102, dcp=41103, rpc=41104, warp=41120, depth=41121, ring=41122, lumen=41123, turn=41124,
               patch=41130, meander=41131, swirl=41132, wander=41133, unit=41140, stems=41150, arms=41160, tie=41170, strand_svp=41200, strand_icp=41210, strand_dcp=41220)


class Net:
    """Graph nodes and links of one field."""

    def __init__(self) -> None:
        self.x: list[np.ndarray] = []
        self.y: list[np.ndarray] = []
        self.z: list[np.ndarray] = []
        self.warp: list[np.ndarray] = []
        self.count = 0
        self.links: dict[str, list[np.ndarray]] = {k: [] for k in ("a", "b", "radius", "kind", "bed", "role", "unit", "before", "after", "side")}

    def add_nodes(self, x: np.ndarray, y: np.ndarray, z: np.ndarray, warp: float | np.ndarray = 1.0) -> np.ndarray:
        x = np.atleast_1d(np.asarray(x, float))
        ids = np.arange(self.count, self.count + len(x))
        self.x.append(x)
        self.y.append(np.atleast_1d(np.asarray(y, float)))
        self.z.append(np.broadcast_to(np.asarray(z, float), x.shape).copy())
        self.warp.append(np.broadcast_to(np.asarray(warp, float), x.shape).copy())
        self.count += len(x)
        return ids

    def add_links(self, a, b, radius, kind, bed, role, unit=-1, before=-1, after=-1, side=0) -> None:
        a = np.atleast_1d(np.asarray(a, np.int64))
        if len(a) == 0:
            return
        values = dict(a=a, b=b, radius=radius, kind=kind, bed=bed, role=role, unit=unit, before=before, after=after, side=side)
        for name, value in values.items():
            dtype = float if name == "radius" else np.int64
            self.links[name].append(np.broadcast_to(np.asarray(value, dtype), a.shape).copy())

    def finish(self) -> None:
        self.x, self.y, self.z, self.warp = (np.concatenate(v) for v in (self.x, self.y, self.z, self.warp))
        self.links = {k: np.concatenate(v) for k, v in self.links.items()}


def _hash01(x: np.ndarray, y: np.ndarray, salt: float = 0.0) -> np.ndarray:
    """A number in (0, 1) fixed by a position."""
    return np.mod(np.sin(np.asarray(x) * 127.1 + np.asarray(y) * 311.7 + salt * 74.7) * 43758.5453123, 1.0)


def _smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _piecewise(r: np.ndarray, table: tuple[tuple[float, float], ...]) -> np.ndarray:
    xs, ys = zip(*table)
    return np.interp(r, xs, ys)


def icp_density(x: np.ndarray, y: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    temporal, nasal, superior, inferior = p["icp_axes"]
    e = np.hypot(x / np.where(x < 0, temporal, nasal), y / np.where(y > 0, superior, inferior))
    return np.exp(-2.0 * (e / p["icp_fade"][0]) ** p["icp_fade"][1])  # points per area: the square of the factor on length


def free_zone(diameter_um: np.ndarray, eye: dict[str, Any], p: dict[str, Any]) -> np.ndarray:
    """Width (mm) of the capillary-free zone beside an arterial vessel of this lumen."""
    lo, hi, least = p["free_zone_taper"]
    share = least + (1.0 - least) * np.clip((diameter_um - lo) / (hi - lo), 0.0, 1.0)
    return 1e-3 * eye["free_zone_um"] * share


def fibre_direction(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> np.ndarray:
    """Unit vector along the nerve fibre bundle through each point (towards the disc): radial
    about the disc, leaning to the temporal side with distance as the ridges of the fibre
    layer do."""
    q = L.NFL
    disc = np.asarray(eye["disc"])
    to_fovea = -disc / np.hypot(*disc)
    vx, vy = np.asarray(x) - disc[0], np.asarray(y) - disc[1]
    d = np.maximum(np.hypot(vx, vy), 1e-6)
    ex, ey = vx / d, vy / d  # radial, away from the disc
    along = ex * to_fovea[0] + ey * to_fovea[1]
    across = -(to_fovea[0] * ey - to_fovea[1] * ex)
    phi = np.arctan2(across, along)
    # the tangential unit vector that turns towards the temporal direction
    tx, ty = -ey, ex  # counter-clockwise
    turn = np.sign(to_fovea[0] * tx + to_fovea[1] * ty)
    leaning = np.sin(phi) ** 2 * (d > q["d_ref"]) * (np.abs(np.degrees(phi)) > q["bend_floor"])
    slope = d * np.deg2rad(q["bend"]) * leaning
    fx, fy = ex + slope * turn * tx, ey + slope * turn * ty
    norm = np.hypot(fx, fy)
    return -np.column_stack([fx / norm, fy / norm])




# ------------------------------------------------------------------------------------------
# vessels of the units: curved lines whose every choice is a hash of whole-number names
# ------------------------------------------------------------------------------------------
STEP = 0.012  # mm between the points of an arm or a stem


def _walk(key, stream: int, names: tuple[int, ...], start: np.ndarray, angle: float, length: float, curl: float, wobble: float = 0.0, allowed=None) -> np.ndarray:
    """A curved line of points STEP apart from ``start``: the heading turns by ``curl`` rad per mm
    and by a small random angle at every step. It ends where ``allowed(point, index)`` says no."""
    count = max(1, int(round(length / STEP)))
    turn = hash01(key, stream, *names, np.arange(count)) - 0.5
    points = [np.asarray(start, float)]
    for k in range(count):
        angle += curl * STEP + wobble * math.sqrt(STEP) * 2.0 * float(turn[k])
        nxt = points[-1] + STEP * np.array([math.cos(angle), math.sin(angle)])
        if allowed is not None and not allowed(nxt, k):
            break
        points.append(nxt)
    return np.array(points)


def arms(key, name: int, tag: int, origin: np.ndarray, count: int, length: float, curl: float, away: np.ndarray | None = None, allowed=None) -> list[np.ndarray]:
    """The short vessels with which an arteriole or a venule begins in a bed: ``count`` curved lines
    from ``origin``, evenly round it, the first one pointing away from ``away``. ``name`` and ``tag``
    (which vessel of the unit) are the whole numbers that every choice is hashed from."""
    stream = STREAMS["arms"]
    phase = 2.0 * math.pi * float(hash01(key, stream, name, tag, 0))
    if away is not None:
        phase = math.atan2(origin[1] - away[1], origin[0] - away[0])
    out = []
    for k in range(count):
        angle = phase + 2.0 * math.pi * k / count + 0.5 * (float(hash01(key, stream, name, tag, 1 + k)) - 0.5)
        bend = curl * (2.0 * float(hash01(key, stream, name, tag, 20 + k)) - 1.0)
        line = _walk(key, stream, (name, tag, 40 + k), origin, angle, length, bend, 0.5, allowed)
        if len(line) >= 3:
            out.append(line)
    return out


def deep_stems(key, name: int, foot: np.ndarray, begin: np.ndarray, others, p: dict[str, Any], exists) -> list[dict[str, Any]]:
    """The venules of one lobule of the deep bed, in its plane: the trunk (from the foot, where the
    collecting venule rises, to where it begins), further stems from the foot, and side branches.

    ``others(point)`` is the distance to the nearest foot or beginning of another collecting
    venule; ``exists(point)`` says whether the deep bed exists there. Returns the lines (each
    from its root outward) with ``kind`` ("trunk", "main", "side") and ``parent`` (index of the
    line it leaves, -1: the foot) and ``at`` (index of the point of the parent where it leaves).
    """
    q = p["stems"]
    stream = STREAMS["stems"]
    foot, begin = np.asarray(foot, float), np.asarray(begin, float)
    lines: list[dict[str, Any]] = []
    placed: list[np.ndarray] = [foot[None, :]]

    def u(*tags: int) -> float:
        return float(hash01(key, stream, name, *tags))

    def between(lo: float, hi: float, *tags: int) -> float:
        return lo + (hi - lo) * u(*tags)

    def allowed_from(root: np.ndarray):
        def allowed(point: np.ndarray, index: int) -> bool:
            if not exists(point):
                return False
            if math.hypot(point[0] - foot[0], point[1] - foot[1]) > q["territory"] * others(point):
                return False
            if index >= 3:  # not into another stem of this venule (its own root apart)
                every = np.vstack(placed)
                near = np.hypot(every[:, 0] - point[0], every[:, 1] - point[1]) < q["clear"]
                if (near & (np.hypot(every[:, 0] - root[0], every[:, 1] - root[1]) > 1.2 * q["clear"])).any():
                    return False
            return True
        return allowed

    span = math.hypot(begin[0] - foot[0], begin[1] - foot[1])
    trunk_angle = None
    if span >= 0.03:
        count = max(2, int(math.ceil(span / STEP)))
        s = np.linspace(0.0, 1.0, count + 1)[:, None]
        bow = 0.12 * span * (2.0 * u(1) - 1.0)
        normal = np.array([-(begin - foot)[1], (begin - foot)[0]]) / span
        trunk = foot + s * (begin - foot) + bow * np.sin(np.pi * s) * normal
        lines.append(dict(points=trunk, kind="trunk", parent=-1, at=0))
        placed.append(trunk)
        trunk_angle = math.atan2(begin[1] - foot[1], begin[0] - foot[0])
        least, most, share = q["mains"]
    else:
        least, most, share = q["mains_alone"]
    extra = most if u(2) < share else least
    for k in range(extra):
        if trunk_angle is None:
            angle = 2.0 * math.pi * (u(3) + k / extra) + 0.6 * (u(10 + k) - 0.5)
        else:
            angle = trunk_angle + 2.0 * math.pi * (k + 1) / (extra + 1) + 0.7 * (u(10 + k) - 0.5)
        line = _walk(key, stream, (name, 100 + k), foot, angle, between(*q["main_length"], 20 + k), q["main_curl"] * (2.0 * u(30 + k) - 1.0), q["wobble"], allowed_from(foot))
        if len(line) >= 4:
            lines.append(dict(points=line, kind="main", parent=-1, at=0))
            placed.append(line)
    for index in range(len(lines)):
        parent = lines[index]["points"]
        length = STEP * (len(parent) - 1)
        along = between(*q["side_first"], 200 + index)
        side = 1.0 if u(210 + index) < 0.5 else -1.0
        number = 0
        while along < length - 0.02:
            at = int(round(along / STEP))
            ahead, behind = parent[min(at + 1, len(parent) - 1)], parent[max(at - 1, 0)]
            heading = math.atan2(ahead[1] - behind[1], ahead[0] - behind[0])
            tags = (1000 * (index + 1) + number,)
            angle = heading + side * between(*q["side_angle"], 300, *tags)
            line = _walk(key, stream, (name, 400, *tags), parent[at], angle, between(*q["side_length"], 310, *tags), 0.6 * q["main_curl"] * (2.0 * u(320, *tags) - 1.0), q["wobble"], allowed_from(parent[at]))
            if len(line) >= 4:
                lines.append(dict(points=line, kind="side", parent=index, at=at))
                placed.append(line)
            side, number = -side, number + 1
            along += between(*q["side_every"], 330, *tags)
    return lines
