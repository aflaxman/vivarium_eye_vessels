"""The capillary beds of one field of one eye, built from the units of plan.py.

``build(seed, centre, side, margin)`` returns a ``Net``: graph nodes with depth, links between
them (drawn vessels cut into short pieces, connecting vessels, capillaries) and the units. The
geometry of a place is the same in every field that holds it with its surroundings.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay, cKDTree
from scipy.special import ndtri

import layers as L
import tissue as T
from plan import ARTERY, VEIN, eye_plan

CAPILLARY = 3
NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING = 0, 1, 2, 3, 4
# roles of a link
TREE, A1, V1, MESH, RING, COLLECTING, DOWN, UP, BRIDGE, RPC, BORDER = range(11)
ROLE_NAMES = (
    "drawn vessel", "precapillary arteriole", "postcapillary venule", "capillary", "terminal ring",
    "collecting venule", "descending arteriole", "ascending venule", "capillary between beds",
    "radial peripapillary capillary", "border arcade",
    "capillary between the nerve fibre bed and the superficial bed",  # (round 3, third stage) a link of rule 3.6, item 7
)
LINK = 11

PARAMS: dict[str, Any] = dict(
    # mesh points per mm^2 of each bed where it is fully developed (calibrated so that the length of
    # capillaries per area at 2 mm nasal is that of Chan 2012: 26.9, 23.6, 21.7 mm per mm^2, and its
    # loops are of the size measured there: 3954, 5424, 6867 um^2)
    points=dict(svp=240.0, icp=200.0, dcp=140.0),
    packing=0.62,  # points per area that the thinning leaves, in units of 1 / radius^2
    path_noise=dict(svp=(0.25, 0.20), icp=(0.35, 0.30), dcp=(0.30, 0.10)),  # irregularity of the ways from an arteriole, to a venule
    extra_links=dict(svp=0.7, icp=0.4, dcp=0.3),  # share of the unused mesh edges that lead on towards a venule and are kept as cross-connections
    forward=0.5,  # ... an edge leads on when it makes at least this share of the progress of a vessel on a way
    crossing_cost=8.0,  # a capillary that passes under a drawn vessel counts as this many times its length
    straighten=(3, 0.5, 0.018),  # rounds, share and largest shift (mm) by which mesh points move towards the line between their neighbours
    piece=0.0125,  # mm: longest straight piece of the output (a step of a sprout, 10 um, is one piece)
    tree_piece=0.012,
    warp_um=4.5,  # amplitude of the waviness of capillaries
    sinuous=0.05,  # sideways swing of a capillary between two junctions, as a share of their distance
    warp_lengths=(0.045, 0.14),  # mm
    # where beds exist
    icp_from_um=20.0,  # the intermediate bed begins where the inner retina is this much thicker than at the ring (Wang 2011: one layer of capillaries for about 70 um outside the rim)
    dcp_from_um=32.0,  # the deep bed (Bonnin 2024: its zone is about 110 um wider in radius)
    # how a bed fills in outward from its inner edge: (share of its points at the edge, um of inner retina over which it becomes full).
    # Tam 2010: 30 to 34 mm of capillary per mm^2 in the first 44 um outside the zone; Rosen 2019: the first 200 um hold 0.78 of the plateau
    foveal_rise=dict(svp=(0.08, 60.0), icp=(0.3, 50.0), dcp=(0.4, 40.0)),
    foveal_reach=(0.9, 1.5),  # mm from the fovea: between these distances the rules of the foveal slope fade out
    ring_ease=0.35,  # blood runs along the terminal ring as if it were this much shorter: few vessels leave it
    icp_axes=(7.9, 10.0, 8.5, 7.0),  # mm temporal, nasal, superior, inferior at which it is gone (Lavia 2020)
    icp_fade=(0.685, 2.2),  # length per area = exp(-(e / 0.685) ** 2.2) of the elliptical radius e (Lavia 2020: a quarter at e 0.79, a tenth at e 1)
    # (mm from the fovea, factor on the length per area): Lavia 2020 and Torres-Villaros 2026, temporal meridian, mean of the two samples
    svp_fall=((2.5, 1.0), (4.0, 0.77), (8.0, 0.50), (10.0, 0.36), (13.0, 0.30)),
    dcp_fall=((2.5, 1.0), (4.5, 0.88), (8.0, 0.79), (10.0, 0.66), (13.0, 0.60)),
    ring_spacing=0.032,  # mm between the points of the terminal ring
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
    vein_clearance_um=7.0,
    vein_strip_from_um=15.0,
    # units
    twig_reach=0.30,  # mm of a terminal twig, from its tip, along which vessels of the superficial bed leave or enter it
    branches=dict(svp_feed=2, svp_drain=2, icp_feed=2, icp_drain=2, dcp_feed=2, dcp_path=2, dcp_start=0),  # vessels at one such place (0: any)
    arms=dict(icp_feed=(3, 0.085), icp_drain=(2, 0.085), dcp_feed=(2, 0.085), dcp_drain=(3, 0.085)),  # short vessels of a unit in a bed: number, mm
    landings=(1, 2),  # precapillary arterioles of one pathway into the deep bed
    flow_per_landing=600e-6,  # mm^3 per second: blood for which a pathway gets a second one
    apart=0.10,  # mm kept between where blood enters a bed and where it leaves it
    spare_drains=(0.12, 0.25),  # share of the points along a larger vein at which capillaries may enter it, and how much further (mm) such a place counts
    bridges=dict(svp_icp=9.0, icp_dcp=1.7),  # capillaries to the next bed per mm^2 (units: 4.5 % of 200 and 1.2 % of 140 mesh points per mm^2)
    bridges_edge=8.5,  # ... and per mm of the inner border of a bed (units: a third of its border points, 40 um apart)
    deep_inlets=(25.0, 0.09),  # capillaries from the intermediate bed down to the deep bed per mm^2, at places further than 0.09 mm (along the vessels) from a collecting venule
    points_per_capillary=2.0,  # mesh points that a capillary serves; a vessel of a tree that serves more is wider
    trunk_exponent=0.12,  # ... by this power, when the division of the flow is solved (see assemble.solve)
    junction_exponent=2.15,  # r0^x = r1^x + r2^x at capillary junctions (Neriyanuri 2023: 2.13 and 2.19)
    capillary_flow=(6e-6, 40e-6),  # mm^3 per second: between these flows a vessel has the capillary lumen of the eye (red cells at 0.35 to 2.3 mm/s)
    narrow_exponent=0.25,  # lumen ~ flow^0.25 below that flow (sets the spread of capillary lumens)
    narrowest=0.65,  # lumen of the least perfused capillary that is kept, in capillary lumens
    widest=2.7,  # widest vessel of a unit or a mesh, in capillary lumens (An 2020: a3 2.6, v3 2.7)
    regress_below=0.0,  # mm per second: a capillary whose red cells would be slower is taken out as unperfused (0: none, the default: see design.md 4; the handle for capillary dropout)
    regress_rounds=3,
    # lumens, as multiples of the capillary lumen of the eye (An 2020: capillary 6.9, a1 8.4, a2 10.9, v1 9.8, v2 12.1 um)
    lumen_sd=0.10,  # log SD of the lumen between vessels (units: 0.15; here a part of the spread lies along the vessel: ``ripple``)
    a1=1.22, a2=1.58, a3=2.2, v1=1.42, v2=1.75, v3=2.9,  # (round 2: v3 was 2.7, which is 18.6 um on An's 6.9 um capillary; on the 6.5 um capillary of the eyes 2.9 gives the 18.8 um of target E4)
    collecting_begins=0.8,  # the collecting venule of the deep bed begins with this share of v3 and reaches v3 at the foot of its ascent (units: from v2)
    # radial peripapillary capillaries
    rpc_from_um=17.9,  # Jia 2017
    rpc_full_um=38.0,
    rpc_spacing_um=(46.0, 0.065, 30.0),  # spacing = max(30, 46 - 0.065 NFL) um (Yu 2015)
    rpc_more=0.85,  # candidates are laid this much denser: some find no place to join
    rpc_length=(0.45, 0.35),  # mm: median and log spread
    rpc_join=0.09,  # mm: an end joins a point of the superficial bed no further away than this
    rpc_reach=0.30,  # mm: how far an end looks for a feeding or draining twig where there is no such bed
    rpc_depth=(0.25, 0.90),  # share of the thickness of the fibre layer
)

PARAMS.update(
    # ---- round 2, design "sprouts": beds grown by sprouts. The rules of a tip are sprout.GROW; ``grow`` changes them per bed.
    halo=1.0,  # mm built beyond field and margin and not saved: the reach of growth and regression (design.md, section 5)
    length=dict(svp=26.9, icp=23.6, dcp=21.7),  # mm of capillary per mm^2 that a bed is to hold where it is complete (Chan 2012 at 2 mm nasal)
    rise_power=0.75,  # length ~ (share of the bed that exists) ** this, on the foveal slope (units thins its points by the share: length by its root)
    density_noise=0.12,  # log SD of the patchiness of a bed (specification 3.2: 0.10, "to be judged on pictures")
    density_lengths=(0.25, 0.7),  # mm: its waves
    grow=dict(
        all=dict(
            lumen_base=0.95,  # times the lumen of the eye: with the vessels that are wider by what they gather the mean of a bed is then that lumen
            lattice=0.020,  # mm: pitch of the lattice of seeds
            hard=0.45,  # no two seeds nearer than this over the root of their density
            least_length=3.0,  # mm/mm^2: no seed where a bed is thinner
            response=0.55,  # the length that growth leaves goes with the length it is driven for to this power (measured on all three beds)
            room=0.81,  # a branch leaves a sprout where its side is free of vessels for this over the length per area that the bed is grown for (30 um at 27 mm/mm^2)
            tiny=6.0e-4,  # mm^2: a mesh below this loses one side
            ring_depth=0.08,  # mm: the innermost vessel along a ray from the fovea is of the ring if it lies this near the outline
            gather=0.8,  # mm of vessel that one capillary gathers from; a vessel that gathers more is wider
            gather_reach=0.45,  # mm: a place farther than this along the vessels from where its blood leaves (enters) is not counted
            gather_power=0.4,  # ... by this power (junction exponent 2.5)
            widest_venous=1.75,  # ... to at most v2 (An 2020: 12.1 um)
            widest_arterial=1.3,  # ... or a little over a1 (8.4 um)
            ripple=0.11,  # log SD of the lumen along a vessel
            ripple_lengths=(0.025, 0.07),  # mm
            second_dev_deg=25.0,  # sprouts of the second wave: spread about the axis
            second_turn_deg=0.0,
            seed_dev_tight=0.5,  # the spread of headings about the axis shrinks by this share where the axis is fully coherent
        ),
        # drive: what growth is driven for over what the bed is to hold, calibrated per bed so that the length at 2 mm nasal is that of ``length``
        svp=dict(drive=1.62, seed_c=0.15, third=0.10, third_angle_deg=(70.0, 110.0), seed_dev_deg=18.0, far=1.15, branch_mean=14.0, dive=True, life=(12, 30),
                 wobble_deg=4.0, wobble_steps=6, cone_deg=55.0, align=0.35),
        icp=dict(drive=0.53, seed_c=0.30, third=0.40, third_angle_deg=(60.0, 120.0), seed_dev_deg=45.0, far=1.15, dive=True, life=(12, 30)),
        dcp=dict(drive=0.40, response=0.78, seed_c=0.30, third=0.25, third_angle_deg=(60.0, 110.0), seed_dev_deg=25.0, far=1.1, branch_angle_deg=(40.0, 70.0),
                 wobble_deg=6.0, wobble_steps=6, cone_deg=55.0),
    ),
    vessel_band=0.012,  # mm: margin before a drawn vessel in which a tip turns aside
    thin_clearance_um=4.0,  # beside a vein under 15 um
    ring_band=0.030,  # mm: margin before the outline of the avascular zone
    ring_shift=0.6,  # the margin ends (depth 1) 0.4 of its width inside the outline; a tip that runs along the outline settles at half depth, 3 um outside it
    ring_warp=0.3,  # the innermost vessels of a bed take this share of the waviness of the tissue (units: half)
    rim_site_every=2,  # places on the inner edge of a bed that send out sprouts along it where growth has left it open: every second point of its edge line (64 to 84 um apart)
    axis_rim_share=(0.5, 0.5),  # share of the pull along the edge outside the innermost band: this plus that times a noise of the tissue, between 0 and 1
    axis_rim_lengths=(0.15, 0.4),  # mm, waves of that noise
    axis_rim_always=0.05,  # mm from the edge: here vessels run along the edge everywhere
    edge_band=dict(icp=0.035, dcp=0.045),  # the same for the inner edges of the deeper beds
    edge_shift=0.15,
    edge_rough=dict(icp=0.012, dcp=0.022),  # mm: SD by which the inner edge of a deeper bed lies nearer or farther from place to place (set by eye on real deep slabs: a ragged border)
    edge_rough_lengths=(0.06, 0.18),  # mm: waves of that
    axis_pitch=0.020,  # mm: lattice on which the axis of a bed is laid down
    axis_lengths=(0.4, 1.0),  # mm: waves of the axis that is the tissue's own
    axis_noise=dict(svp=0.25, icp=0.35, dcp=0.2),  # its weight
    axis_av=dict(svp=1.0, icp=0.5),  # weight of the direction from the nearest drawn artery to the nearest drawn vein
    axis_av_reach=0.3,  # mm: how far a place looks for them
    axis_radial=dict(svp=0.8),  # weight of the direction to the fovea outside the rim of the zone (superficial bed), and of the direction along the rim
    axis_around=dict(icp=0.3, dcp=0.6),  # weight of the direction round the fovea in the deeper beds, within axis_radial_reach of their inner edge
    axis_radial_reach=(0.35, 0.70),  # mm outside the edge: full to this distance, none from that
    rise_reach=0.05,  # mm: a tip at the inner edge of a deeper bed joins a vessel of the bed above that is this near (in the plane)
    axis_rim=(0.10, 0.22),  # mm outside the edge: nearer than the first the axis runs along the edge, beyond the second towards the fovea (traced regions: within 300 um of the zone the vessels run along it, cos^2 to the radius 0.30)
    ring_twig_reach=0.035,  # mm: a terminal twig within this distance outside the margin of the zone can be fused with
    twig_ports_under_um=15.0,  # a twig thinner than this takes capillaries anywhere along its last ``twig_reach`` (a pathway vessel has no capillary-free zone: specification D9)
    axis_vortex=2.5,  # weight of the direction to the collecting venule (deep bed)
    axis_vortex_reach=(0.30, 0.50),  # mm
    swirl_deg=30.0,  # the fan of a collecting venule is turned by up to this angle, one way per venule
)

PARAMS.update(
    # ---- round 3, the combined pattern (design.md says where each number comes from)
    drop_undrained=False,  # a part of one bed without a draining place is no longer taken out bed by bed: wire.prune_dead decides on the whole graph
    # the seam beside arteries (specification 3.2 step 3, 3.3; fitted's empty lane, beside arteries only)
    sleeve_kept_um=(12.0, 20.0),  # a kept artery has no sleeve up to the first lumen and the whole sleeve from the second (judge's classes: twigs under 15 um none, I1 from 20 um)
    sleeve_twig_um=(15.0, 20.0),  # the same for a twig (a pathway vessel)
    sleeve_scale=1.0,  # times the trait free_zone_um of the eye (calibrated on eyes 6001 to 6008 with the judge's r2free: width by missing length 25 to 45 um)
    sleeve_ragged=(0.3, 0.1, 0.3),  # the clearance varies along a vessel by this share times a noise of these wavelengths (mm) (specification: Arthur 2019)
    sleeve_from_ring=(0.05, 0.15),  # mm outside the outline of the zone: no sleeve nearer than the first, the whole from the second (specification, sleeve_from_ring)
    sleeve_least_um=2.0,  # a sleeve that reaches less than this beyond the wall is none
    sleeve_band=0.002,  # mm: margin of a sleeve (a tip does not turn along it: it ends, see sprout.grow ``stop``)
    under_gap_um=2.0,  # gap between the wall of a drawn vessel and a capillary of the superficial bed that passes under it
    under_reach_um=(4.0, 20.0),  # beside the wall: the sheet is fully lowered within the first, not at all beyond the second
    # the terminal ring: a chain on the outline
    ring_offset=0.0015,  # mm outside the declared outline (so that the waviness never carries it more than 3 um inside: target D3)
    ring_arc_nodes=6,  # nodes of the chain that share one lumen
    ring_warp_reach=(0.004, 0.034),  # mm outside the outline: nodes nearer than the first take ``ring_warp`` of the waviness, from the second all of it
    # the intermediate bed in two planes
    icp_planes_um=(13.0, 5.0),  # least distance between the two planes (two widest lumens of the bed: 2 x 5.7 um, and a gap); each plane waves away from the other by up to the second
    icp_plane_lengths=(0.05, 0.15),  # mm: waves of that
    icp_link_reach=0.007,  # mm in the plane: a node of the lower plane and a node of the upper that are each other's nearest within this ...
    icp_link_share=0.6,  # ... are joined by a steep capillary at this share of such places
    icp_dive_share=0.35,  # share of the places at which a sprout of the intermediate bed that met no vessel goes down to the deep bed (with deep_inlets: about as many inlets as sprouts had)
    # the deep bed
    axis_foot_lean=0.5,  # share of the direction to the foot of the collecting venule in the heading of the deep bed (the rest: to the nearest point of the venule)
    # ties of the tips of twigs that growth left bare (specification 5.2, item 6)
    tip_tie_reach=0.08,  # mm in the plane
)
PARAMS.update(
    ring_spoke_every=0.07,  # mm of ring per vessel that leaves it outward (judge's table: 4 to 9.5 per mm in the round 2 designs; the band of 45 um outside the zone is to hold 28 to 37 mm/mm2)
    ring_spoke_dev_deg=35.0,  # such a vessel leaves within this angle of the radius
    axis_across=0.0,  # weight of the direction to the fovea outside the rim, as a share of axis_radial (sprouts: 1; the tracings of regions 1 to 30 show no such pull: measure/ringdir.py)
    axis_rim_from=(0.02, 0.08),  # mm outside the edge: no pull along the edge nearer than the first, the whole from the second
    axis_rim=(0.08, 0.16),  # mm outside the edge: the pull along the edge is whole to the first and gone at the second (tracings: cos^2 to the radius 0.34 within 100 um, 0.39 at 100 to 200, 0.41 at 200 to 300 um)
    axis_rim_always=0.0,
    rise_power=dict(svp=0.75, icp=0.5, dcp=0.5),  # length ~ (share of the bed that exists) ** this on the foveal slope (sprouts: 0.75 for all; the two deeper beds began late)
    icp_from_um=12.0,  # (units and sprouts: 20; the zone of the intermediate label was 680 um across where 522 +- 120 is published)
    edge_band=dict(icp=0.020, dcp=0.045),
)
PARAMS["foveal_rise"] = dict(svp=(0.30, 60.0), icp=(0.5, 40.0), dcp=(0.4, 40.0))  # (units: svp (0.08, 60), icp (0.3, 50))
PARAMS["grow"]["svp"].update(drive=1.38)
PARAMS["grow"]["icp"].update(drive=0.33, life=(25, 50))
PARAMS.update(ring_band=0.004, ring_shift=1.0, ring_warp=0.15)
PARAMS["axis_radial"] = dict(svp=0.25)  # weight of the pull along the edge (sprouts: 0.8, and the same weight to the fovea beyond): set on the tracings of regions 1 to 30 with measure/ringdir.py, eye 6001
PARAMS["arms"]["dcp_foot"] = (3, 0.085)  # short venules at the foot of a collecting venule: number, mm (lobules has 3.0 vessels at a foot, sprouts 2.2)
PARAMS["grow"]["svp"].update(cone_deg=45.0, drive=1.30)  # a narrower cone lets a tip run on beside a neighbour (through vessels 153 -> 159 um in eye 6001)
PARAMS["grow"]["icp"].update(wobble_deg=10.0)  # length over chord of a vessel between junctions at least 1.10 (target A7; it was 1.08)
PARAMS["grow"]["dcp"].update(wobble_deg=10.5)
PARAMS["deep_inlets"] = (12.0, 0.09)  # (sprouts: 25 per mm2; the sprouts that come down from two planes add more than those of one)  # the zone is barred from its outline on; a hard edge, not a margin to turn in

STREAMS = dict(svp=41101, icp=41102, dcp=41103, rpc=41104, warp=41120, depth=41121, ring=41122, lumen=41123, turn=41124)


class Net:
    """Graph nodes and links of one field."""

    def __init__(self) -> None:
        self.x: list[np.ndarray] = []
        self.y: list[np.ndarray] = []
        self.z: list[np.ndarray] = []
        self.warp: list[np.ndarray] = []
        self.count = 0
        self.links: dict[str, list[np.ndarray]] = {k: [] for k in ("a", "b", "radius", "kind", "bed", "role", "unit", "before", "after", "side", "strand")}
        self.strands = 0  # vessels between junctions of the grown beds, numbered through the field

    def add_nodes(self, x: np.ndarray, y: np.ndarray, z: np.ndarray, warp: float | np.ndarray = 1.0) -> np.ndarray:
        x = np.atleast_1d(np.asarray(x, float))
        ids = np.arange(self.count, self.count + len(x))
        self.x.append(x)
        self.y.append(np.atleast_1d(np.asarray(y, float)))
        self.z.append(np.broadcast_to(np.asarray(z, float), x.shape).copy())
        self.warp.append(np.broadcast_to(np.asarray(warp, float), x.shape).copy())
        self.count += len(x)
        return ids

    def add_links(self, a, b, radius, kind, bed, role, unit=-1, before=-1, after=-1, side=0, strand=-1) -> None:
        a = np.atleast_1d(np.asarray(a, np.int64))
        if len(a) == 0:
            return
        values = dict(a=a, b=b, radius=radius, kind=kind, bed=bed, role=role, unit=unit, before=before, after=after, side=side, strand=strand)
        for name, value in values.items():
            dtype = float if name == "radius" else np.int64
            self.links[name].append(np.broadcast_to(np.asarray(value, dtype), a.shape).copy())

    def finish(self) -> None:
        self.x, self.y, self.z, self.warp = (np.concatenate(v) for v in (self.x, self.y, self.z, self.warp))
        self.links = {k: np.concatenate(v) for k, v in self.links.items()}
        # two nodes are joined by one vessel: of two links between the same pair (a tie between two beds made
        # by two rules) the one that was made first stays; a link from a node to itself goes
        a, b = self.links["a"], self.links["b"]
        pair = np.minimum(a, b) * np.int64(self.count + 1) + np.maximum(a, b)
        _, first = np.unique(pair, return_index=True)
        keep = np.zeros(len(a), bool)
        keep[first] = True
        keep &= a != b
        self.doubled = int((~keep).sum())
        if self.doubled:
            self.links = {k: v[keep] for k, v in self.links.items()}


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
# one bed: points, the ways from the arterioles and to the venules, the links between them
# ------------------------------------------------------------------------------------------
def _ways(n: int, a: np.ndarray, b: np.ndarray, weight: np.ndarray, roots: np.ndarray, further: np.ndarray | None):
    """Cheapest way from every point to one of ``roots`` over the edges (a, b): cost and the
    next point on the way (-1 at a root and where no way exists). All ways start from one
    point outside the bed that is joined to every root; a root with ``further`` (mm) is that
    much further away, so that it gathers a smaller territory."""
    start = np.full(len(roots), 1e-9) if further is None else 1e-9 + further[roots]
    rows, cols = np.r_[a, b, np.full(len(roots), n)], np.r_[b, a, roots]
    graph = coo_matrix((np.r_[weight, weight, start], (rows, cols)), shape=(n + 1, n + 1)).tocsr()
    cost, parent = dijkstra(graph, indices=n, return_predecessors=True)
    cost, parent = cost[:n], parent[:n]
    parent = np.where((parent < 0) | (parent == n), -1, parent)
    parent[roots] = -1
    return cost, parent


def _subtree(parent: np.ndarray, cost: np.ndarray, member: np.ndarray) -> np.ndarray:
    """Number of member points whose way passes through each point (itself included)."""
    size = member.astype(np.int64)
    order = np.argsort(-np.where(member, cost, -np.inf))
    order = order[: int(member.sum())]
    for node in order:
        up = parent[node]
        if up >= 0:
            size[up] += size[node]
    return size


def forest(
    xy: np.ndarray,
    marks: np.ndarray,
    spacing: np.ndarray,
    drains: np.ndarray,
    sources: np.ndarray,
    limit: np.ndarray,
    forbidden,
    noise_sd: tuple[float, float],
    extra: float,
    forced: np.ndarray | None = None,
    handicap: np.ndarray | None = None,
    overlay: bool = True,
    drop_unused: bool = False,
    penalty=None,
    forward: float = 0.5,
    forced_ease: float = 1.0,
) -> dict[str, np.ndarray]:
    """The mesh of one bed on the points ``xy``.

    The candidate vessels are the Delaunay edges of the points. Every point has a cheapest
    way from a source (a point where an arteriole enters the bed) and a cheapest way to a
    drain (a point where blood leaves it); the cost of an edge is its length times a
    log-normal factor from the marks of its two points, drawn separately for the two kinds
    of way (``noise_sd``: arterial, venous). Every point keeps the first edge of both ways.
    The bed is thus two families of trees laid over each other, one spreading from the
    arterioles and one converging on the venules, and every vessel of it lies on a path
    from an arteriole to a venule. A point left with one vessel gets the best of its other
    edges. Of the remaining short edges those that lead on from the side of the arterioles to
    the side of the venules (by at least ``forward`` of the progress of a vessel on a way) are
    cross-connections, and a share ``extra`` of them is kept: they close the trees into a mesh
    of loops in which blood moves everywhere. ``penalty(a, b)`` is a factor on the cost of
    an edge (a capillary that has to pass under a drawn vessel); such an edge is used by a
    way only where there is no other, and never as a cross-connection. ``limit`` is the
    largest number of edges at a source or drain (0: no limit), ``forbidden(a, b)`` says
    which edges cannot exist and ``forced`` edges (pairs of points) always do. Without
    ``overlay`` only the ways to the drains are laid (the deep bed: vessels that converge on
    a collecting venule) and a source is a point like any other, at which blood happens to
    arrive. With ``drop_unused`` a point through which no way of another point passes is
    not made.

    Returns the links (``a``, ``b``: blood is meant to run from a to b; ``through``: how
    many points the link serves; ``side``: 1 arterial tree, 2 venous tree, 0 neither;
    ``before`` and ``after``: the points next on the way at either end, for a smooth course)
    and per point ``reached``.
    """
    n = len(xy)
    tri = Delaunay(xy)
    s = tri.simplices
    edges = np.vstack([s[:, [0, 1]], s[:, [1, 2]], s[:, [2, 0]]])
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    a, b = edges[:, 0], edges[:, 1]
    length = np.hypot(xy[a, 0] - xy[b, 0], xy[a, 1] - xy[b, 1])
    special = drains | sources
    ok = (length < 2.6 * np.minimum(spacing[a], spacing[b])) & ~forbidden(a, b) & ~(special[a] & special[b])
    a, b, length = a[ok], b[ok], length[ok]
    mark = T.edge_mark(marks[a], marks[b])
    # no more than ``limit`` edges at a source or a drain: the shortest ones
    if (limit > 0).any():
        rank_key = length * (1.0 + 0.5 * mark)
        edge_of = np.r_[np.arange(len(a)), np.arange(len(a))]
        node_of = np.r_[a, b]
        chosen = np.flatnonzero(limit[node_of] > 0)
        order = chosen[np.lexsort((rank_key[edge_of[chosen]], node_of[chosen]))]
        node = node_of[order]
        first = np.r_[True, node[1:] != node[:-1]]
        position = np.arange(len(order)) - np.maximum.accumulate(np.where(first, np.arange(len(order)), 0))
        keep = np.ones(len(a), bool)
        keep[edge_of[order[position >= limit[node]]]] = False
        a, b, length, mark = a[keep], b[keep], length[keep], mark[keep]
    is_forced = np.zeros(len(a), bool)
    if forced is not None and len(forced):
        fa, fb = forced[:, 0], forced[:, 1]
        a, b = np.r_[a, fa], np.r_[b, fb]
        length = np.r_[length, np.hypot(xy[fa, 0] - xy[fb, 0], xy[fa, 1] - xy[fb, 1])]
        mark = np.r_[mark, np.full(len(fa), 0.5)]
        is_forced = np.r_[is_forced, np.ones(len(fa), bool)]
    factor = np.ones(len(a)) if penalty is None else np.where(is_forced, 1.0, penalty(a, b))
    factor = np.where(is_forced, forced_ease, factor)
    mark_a = T.edge_mark(marks[a], marks[b], 0.33)
    weight_a = factor * length * np.exp(noise_sd[0] * ndtri(np.clip(mark_a, 1e-6, 1 - 1e-6)))
    weight_v = factor * length * np.exp(noise_sd[1] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6)))
    cost_v, par_v = _ways(n, a, b, weight_v, np.flatnonzero(drains), handicap)
    reached = np.isfinite(cost_v)
    if sources.any():
        cost_a, par_a = _ways(n, a, b, weight_a, np.flatnonzero(sources), None)
    else:
        cost_a, par_a = np.full(n, np.inf), np.full(n, -1)
    if overlay:
        a_member = reached & ~sources & ~drains & (par_a >= 0) & np.isfinite(cost_a)
        v_member = reached & ~drains & ~sources & (par_v >= 0)
    else:
        a_member = np.zeros(n, bool)
        v_member = reached & ~drains & (par_v >= 0)
    if drop_unused:
        passed = np.bincount(par_a[a_member], minlength=n) + np.bincount(par_v[v_member], minlength=n)
        kept = (passed > 0) | special | (limit < 0)
        reached = reached & kept
        a_member &= kept
        v_member &= kept
    through_a = _subtree(par_a, cost_a, a_member)
    through_v = _subtree(par_v, cost_v, v_member)
    main_a = np.full(n, -1)
    main_a[par_a[a_member]] = np.flatnonzero(a_member)
    main_v = np.full(n, -1)
    main_v[par_v[v_member]] = np.flatnonzero(v_member)
    src_a = np.flatnonzero(a_member)
    src_v = np.flatnonzero(v_member)
    la = np.r_[par_a[src_a], src_v]
    lb = np.r_[src_a, par_v[src_v]]
    through = np.r_[through_a[src_a], through_v[src_v]]
    side = np.r_[np.full(len(src_a), 1), np.full(len(src_v), 2)]
    # a vessel runs on smoothly through a point from the side of its arteriole to the side of its venule
    before = np.r_[par_a[par_a[src_a]], np.where(a_member[src_v], par_a[src_v], main_v[src_v])]
    after = np.r_[np.where(v_member[src_a], par_v[src_a], main_a[src_a]), par_v[par_v[src_v]]]
    # the same edge may serve both trees; an edge that both use in opposite directions is a blind end
    pair = np.minimum(la, lb) * n + np.maximum(la, lb)
    order = np.lexsort((-through, pair))
    first = order[np.r_[True, pair[order][1:] != pair[order][:-1]]]
    la, lb, through, side, before, after, pair = la[first], lb[first], through[first], side[first], before[first], after[first], pair[first]
    key = np.minimum(a, b) * n + np.maximum(a, b)
    used = np.isin(key, pair)
    usable = ~used & reached[a] & reached[b] & ((factor <= 1.0) | is_forced)
    mark2 = T.edge_mark(marks[a], marks[b], 0.71)
    degree = np.bincount(np.r_[la, lb], minlength=n)
    lone = reached & ~drains & (degree <= 1) & (~sources | (not overlay))
    score = np.where(usable, length / np.minimum(spacing[a], spacing[b]) + 0.7 * mark2, np.inf)
    best = np.full(n, np.inf)
    np.minimum.at(best, a, score)
    np.minimum.at(best, b, score)
    lone_link = usable & (((score <= best[a]) & lone[a]) | ((score <= best[b]) & lone[b]))
    short = length < 1.9 * np.minimum(spacing[a], spacing[b])
    # progress along an edge: how much nearer to a venule and further from an arteriole its far end is
    with np.errstate(invalid="ignore"):
        level = np.where(np.isfinite(cost_a) & overlay, cost_a, 0.0) - np.where(np.isfinite(cost_v), cost_v, 0.0)
    gain = level[b] - level[a]
    onward = np.abs(gain) >= forward * (2.0 if overlay else 1.0) * length
    on_chain = (limit[a] < 0) | (limit[b] < 0)  # no cross-connection begins on the terminal ring or on a border arcade
    more = usable & (lone_link | (short & onward & (mark2 < extra) & ~special[a] & ~special[b] & ~on_chain) | is_forced)
    count = int(more.sum())
    # a cross-connection runs from the side of the arterioles to the side of the venules, and on smoothly at both ends
    turn = more & (gain < 0) & ~is_forced
    ea, eb = np.where(turn, b, a)[more], np.where(turn, a, b)[more]
    plain = ~(lone_link | is_forced)[more]
    e_before = np.where(plain & a_member[ea], par_a[ea], -1)
    e_after = np.where(plain & v_member[eb], par_v[eb], -1)
    return dict(
        a=np.r_[la, ea], b=np.r_[lb, eb], through=np.r_[through, np.ones(count, np.int64)],
        side=np.r_[side, np.zeros(count, np.int64)], before=np.r_[before, e_before], after=np.r_[after, e_after],
        reached=reached, cost_v=cost_v, cost_a=cost_a,
        upstream=np.where(a_member, par_a, -1), downstream=np.where(v_member, par_v, -1),
    )
PARAMS["prune_check_shrink"] = (0.3,)  # mm: wire.prune_dead is run again as if the built box were smaller by this on every side; the pieces of what is saved that it then decides otherwise are counted in the description of the field (0 expected; () switches the check off)
PARAMS["grow"]["all"].update(gather_reach=0.30)  # mm (sprouts: 0.45). The lumen of a vessel hangs on the tissue within the reach of growth plus this; with 0.45 a build with a halo of 0.6 mm changed 20 lumens of the deep bed up to 0.39 mm inside what is saved (reach 0.99 mm, and 1.0 mm is built)
PARAMS["grow"]["icp"].update(drive=0.42)  # (0.33 gave 21.2 mm/mm2 at 2 mm nasal in eye 6001 where sprouts has 26.0; length goes with the drive to the power 0.55)
PARAMS.update(icp_planes_um=(13.0, 8.0), icp_plane_lengths=(0.04, 0.12))  # (first 5 um over 0.05 to 0.15 mm: inclination 14 degrees where the superficial bed has 22; with 8 um the two planes stay within the 29 um that the layer model gives the bed: 0.4 of the inner plexiform and 0.45 of the inner nuclear layer)
PARAMS["grow"]["icp"].update(wobble_deg=12.0)  # length over chord of a vessel between junctions at least 1.10 (target A7; 1.089 with 10 degrees)
PARAMS["grow"]["dcp"].update(wobble_deg=12.0)  # (1.095 with 10.5 degrees)
# Longer strands side by side with fewer short pieces across (requirement B8; coordinator's note of 13:45): a narrower cone of the filopodia,
# a stronger turn to the axis, branches farther apart, no third sprout across from a seed; the drive lowered so that the length stays
# (scan on eye 6001: a random place lies on a through vessel of 162 -> 206 um, a vessel between junctions 58 -> 72 um, neighbours side by side 0.095 -> 0.178, ring 32.9 -> 31.2 mm/mm2)
PARAMS["grow"]["svp"].update(cone_deg=30.0, align=0.6, branch_mean=30.0, third=0.0, drive=1.10)
PARAMS["zone_keep_deep"] = 0.015  # mm: the intermediate and the deep bed keep this far outside the declared outline of the zone (in eye 6104 a ragged inner edge of the intermediate bed and the bow of its tie to the ring lay 11 and 12 um inside it; target D3 allows 3 um)
PARAMS["grow"]["icp"].update(drive=0.48)  # (0.42 with the planes and the wobble as they now are: 21.8 mm/mm2 at 2 mm nasal in eye 6001, 28.3 in the ring; the anchor of a bed is its length at 2 mm nasal, target A1)
# 14:40. The change for requirement B8 above is taken back: wiring ranks before B8, and with the longer strands the superficial bed held together
# for 0.900 +- 0.037 of its length (eight eyes, judge's code; at least 0.95 is asked), with the bed as it was before for 0.956 +- 0.017
# (through vessels 190 um against 241, neighbours side by side 0.092 against 0.174, direction from artery to vein 0.66 against 0.72; work/alt.py).
# The variant with the longer strands is params={"grow": {"svp": {"cone_deg": 30.0, "align": 0.6, "branch_mean": 30.0, "third": 0.0, "drive": 1.10}}};
# its networks and all its measurements are kept under variant_longer_strands/.
PARAMS["grow"]["svp"].update(cone_deg=45.0, align=0.35, branch_mean=14.0, third=0.10, drive=1.30)

# ---- round 3, second version (after the judging of the first; design.md, section "What changed since v1")
# The intermediate bed is one net again (two planes grown apart were thin and broken in sparse eyes, left the bed's thickness and ran
# through the deep bed: judge A, faults 1 and 2). Its growth is sprouts' (drive and life as there); its third dimension is in its depth.
PARAMS["grow"]["icp"].update(drive=0.53, life=(12, 30))
PARAMS["deep_inlets"] = (25.0, 0.09)  # as in sprouts (one net above the deep bed again)
PARAMS["icp_keep_um"] = 4.5  # a centre of the intermediate bed keeps this far inside the thickness the layer model gives the bed (the widest lumens are 9 to 12 um)
PARAMS["icp_levels"] = (0.8, 0.2)  # the two levels of the bed lie at this share of the half thickness that is left, above and below its middle; the rest is the waviness of the tissue
PARAMS["icp_level_run"] = 0.025  # mm: a vessel whose level is not that of its junction reaches its own level over this length
PARAMS["prune_reach"] = float("inf")  # mm: wire.prune_dead takes a dead branch out only if it is at most this far across (set below)
PARAMS["prune_reach"] = 0.35  # mm (the widest dead branch that touches what is saved was 0.18 mm in eye 6001; scan of 0.25 to 0.5 mm: what is saved is the same)
# round the zone (judge A, fault 7)
PARAMS["ring_spoke_lean_deg"] = (35.0, 70.0)  # a vessel that leaves the ring outward does so at this angle to the radius, to either side (v1: within 35 degrees of it)
PARAMS["ring_spoke_every"] = 0.11  # mm of ring per such vessel (v1: 0.07; an oblique vessel is longer inside the band of 45 um, which is to hold 28 to 37 mm/mm2)
PARAMS["foveal_dip"] = dict(svp=(0.17, 0.03, 0.27, 0.75), icp=(0.0, 0.03, 0.27, 0.75))  # (depth, from, deepest at, gone at; mm outside the declared outline)
# the superficial bed whole across an artery (judge A, fault 6)
PARAMS["under_artery_every"] = 0.0  # mm of an artery with a sleeve per capillary of the superficial bed that passes under it (0: none)
PARAMS["under_artery_probe"] = 0.012  # mm beyond the sleeve at which the nearest vessel of the bed is looked for on either side
PARAMS["under_artery_reach"] = 0.05  # mm: and how far from there
# the bed of the nerve fibre layer (round 1's rule, not the specification's 3.6: see design.md): two numbers of it
PARAMS["rpc_length_range"] = (0.25, 0.70)  # mm: the length of one of its capillaries, uniform (specification 3.6 item 2; round 1: log-normal about 0.45 mm, up to 1.6 mm; the mean is the same, 0.475 mm)
PARAMS["rpc_more"] = 0.75  # (round 1: 0.85; the judge measured 24.0 mm/mm2 at 2 mm nasal where 21.0 +- 12 % is asked)
# ---- the look, round 1 of the second stage (log.md 16:56): what the pictures showed and what was changed for it
PARAMS["icp_from_um"] = 6.0  # (v1: 12) the intermediate bed begins nearer the zone ...
PARAMS["foveal_rise"] = dict(svp=(0.30, 60.0), icp=(0.25, 60.0), dcp=(0.25, 60.0))  # ... and both deeper beds fill in more slowly from their inner edge (v1: icp (0.5, 40), dcp (0.4, 40)): in a deep slab the hollow of a real scan is soft, the rendered one had a sharp edge
PARAMS["edge_rough"] = dict(icp=0.020, dcp=0.022)  # mm (v1: icp 0.012)
PARAMS["grow"]["svp"].update(lumen_sd=0.14)  # log SD of the lumen between vessels of the superficial bed (all beds: 0.10): the rendered bed was more even than a real one (spread of line brightness 0.055 against 0.080 of the wide-vessel level); the SD of the lumen stays inside 0.9 +- 0.3 um
PARAMS["under_artery_every"] = 0.8
# ---- the look, round 2 of the second stage (log.md 17:06)
PARAMS["grow"]["icp"].update(rim_ends=True)  # no arcade along the inner edge of the two deeper beds: a tip that arrives there goes up to the bed above or ends
PARAMS["grow"]["dcp"].update(rim_ends=True)
PARAMS["icp_from_um"] = 2.0  # (6 in round 1 of the looks; the zone of the intermediate label was 607 and 771 um across in eyes 6001 and 6002, published 522 +- 120)
PARAMS["under_artery_every"] = 0.0  # tried at 0.8 mm (log.md 17:06): B1 0.925 to 0.987 in four eyes, no better than without, and 0.102 of the plateau within 20 um of the wall of arteries of 20 to 30 um in eye 6001 (at most 0.10 asked): set aside
PARAMS["grow"]["all"].update(far_even=0.0)  # see bedgrow.grow_bed (0: as sprouts and v1)
PARAMS["grow"]["icp"].update(far=1.05, far_even=0.5)  # (sprouts: 1.15, 0) the same distance in an eye of mean density, a shorter one in a sparse eye
PARAMS["grow"]["dcp"].update(far=1.00, far_even=0.5)  # (sprouts: 1.10, 0)
# the deep bed converges on its collecting venules as far out as lobules' (requirement B9; experiment E4, log.md 17:19)
PARAMS["grow"]["dcp"].update(align=0.35, seed_dev_deg=18.0)  # (sprouts: 0.22 and 25) a tip turns faster to the heading of its place, and the seeds start nearer to it
PARAMS["axis_noise"] = dict(svp=0.25, icp=0.35, dcp=0.10)  # weight of the tissue's own orientation (dcp: 0.2 in sprouts and v1)
# ---- the look, round 3 of the second stage (log.md 17:28): the bed beside a sleeve and between two arteries
PARAMS["grow"]["svp"].update(stop_turn_deg=(110.0, 140.0, 170.0), stop_turn_share=0.5)  # half of the tips that would enter a sleeve and find no vessel turn back and go on (v1: all end and regress)
PARAMS["sleeve_scale"] = 1.5  # times the trait free_zone_um (v1: 1.0, with a bed that was thin for 70 um beside the sleeve; set on eye 6001 with the judge's r2free so that the width by missing length stays 25 um and more)
PARAMS["prune_reach"] = 0.5  # mm (0.35 before: with the bed fuller beside the sleeves one build left a dangling strand of 0.25 mm standing in what is saved)
# 17:30. The two numbers above are taken back: with tips that turn back the sleeve has to be 1.5 times as wide to keep the width by missing length at 25 um
# (eye 6001: 0.041 of the plateau within 20 um, 25.7 um), and the wider sleeve cuts the bed: its largest part fell to 0.909 in the unseen eye 6104 (0.925
# without). Wiring ranks before the look; the rule stays in sprout.grow as an option (stop_turn_deg, stop_turn_share), off.
PARAMS["grow"]["svp"].update(stop_turn_deg=(), stop_turn_share=1.0)
PARAMS["sleeve_scale"] = 1.0

# ---- stage "dead" (4 December; octa/round3/dead/build/design.md): the mended step 11.
# CHOSEN: what lies on no way goes when its dead branch is at most 1.0 mm across (0.5 mm as delivered), and the bed of the nerve fibre layer is not
# in the graph of the removal (it is laid afterwards). With {"bed0": "before", "dead_wide": "leave"} the copy builds what the prototype as delivered
# builds, to the byte (but for the column `mended` of the segments, which is then 0 everywhere, and the text of the description).
PARAMS["bed0"] = "none"  # "none": no bed of the nerve fibre layer is laid (in the package it is laid after the removal); "before": round 1's bed is laid before the removal and stays in its graph (as delivered)
PARAMS["dead_wide"] = "remove"  # what happens to a dead branch wider than prune_reach: "remove" it (chosen), "leave" it standing (as delivered), "join" it to something live (measured and set aside: wire.POLICIES)
PARAMS["dead_wide_reach"] = 1.0  # mm: ... up to this width; a wider one is left standing and counted. THE BOUND OF THE REMOVAL. Set on the 96 fields of eyes 6001 to 6008 and 6901 to 6916 (the widest dead branch
#                                  that reaches what is saved is 0.71 mm; the judges' eyes 6801 and 6803 have 0.69 and 0.76 mm, read from their report). It may not be above the halo: the built box has to hold the branch whole.
# prune_reach (0.5 mm) is kept as the width up to which the delivered prototype takes a branch out: the description counts what goes beyond it apart.
# The joins (set aside; each measured on the nine wide branches of the shaping eyes, design.md section 4):
PARAMS["join_reach"] = 0.045  # mm in the plane: how far a capillary of a join may reach (the reach of the prototype's capillaries between beds at hashed nodes)
PARAMS["join_tie_reach"] = 0.08  # mm in the plane, from the wall of a drawn vessel: how far a join to a drawn artery or vein may reach (the reach of the ties of bare tips)
PARAMS["join_policy"] = "lack"  # what a join leads to (wire.POLICIES)
PARAMS["join_every"] = 0.3  # mm: a dead branch gets further joins while a node that could have one is this far from where the branch hangs and from every join made (0: one join at every end of its core, no more)
PARAMS["join_only_saved"] = None  # mm: joins only for branches whose box comes this near to what is saved (None: everywhere in the built box)

# ---- round 3, third stage: the bed of the nerve fibre layer by the specification's rule 3.6 (nfl.py; design.md of the stage).
# Every number is the specification's (its appendix, rows rpc_*, length_nfl, disc_inner, disc_edge, fibre_*, place_*, tie_reach,
# tip_reach) unless the comment says otherwise. The names rpc_from_um, rpc_full_um, rpc_spacing_um, rpc_more, rpc_length, rpc_join,
# rpc_reach, rpc_depth and rpc_length_range above were round 1's rule and are read by nothing now.
PARAMS["nfl"] = dict(
    length=30.0,  # mm/mm2: all sheets together where the layer is thick (length_nfl; times the traits density and density_bed)
    rise_um=24.0,  # the length rises as 1 - exp(-(thickness - 17.9 um) / 24 um) (rpc_rise)
    sheets_um=(17.9, 62.0, 125.0),  # thickness of the layer from which the first (rpc_from, Jia 2017), the second and the third sheet are there (rpc_sheets)
    sheet_blend_um=10.0,  # the levels of the sheets move over this much thickness where a sheet is added (rpc_sheet_blend)
    levels=(0.62, 0.24, 0.11, 0.78, 0.23, 0.83),  # shares of the layer: sheet 0 at 0.62 - 0.24 s1 - 0.11 s2, sheet 1 at 0.78 - 0.23 s2, sheet 2 at 0.83 (rpc_levels)
    limits_um=(10.0, 4.0),  # never above the first under the inner limiting membrane nor below the second above the NFL/GCL border (rpc_limits)
    disc_inner=0.55,  # disc radii: no bed inside (the cup)
    disc_edge=1.0,  # disc radii: the nerve head, on which the bed has places of its own
    lattice=0.035, jitter=0.5, candidates=3.0,  # rpc_lattice, rpc_jitter, rpc_candidates
    length_range=(0.25, 0.70),  # mm (rpc_length)
    gap=0.48, gap_limits=(0.014, 0.15),  # gap across the fibres = clip(0.48 / target, 0.014, 0.15) mm (rpc_gap, rpc_gap_limits)
    clash=0.35,  # mm: two places farther apart never clash
    passes=3,  # rpc_passes
    step=0.020,  # mm (rpc_step); written as two pieces of 10 um
    join_every=0.14, join_reach=0.07, join_same=0.040,  # mm (rpc_join_every, rpc_join_reach, rpc_join_same)
    wall_um=4.0,  # a capillary ends this far before the wall of a drawn vessel (rpc_wall)
    depth_gap_um=1.0,  # (not in the specification) "the lumen of the vessel holds the depth of the sheet": widened by the radius of the widest capillary of the eye (1.45 x half its lumen) and this gap
    wall_in_space=True,  # (fourth stage) the wall of a drawn vessel is asked in space too: no piece whose axis comes nearer in space to the axis of a drawn piece than its lumen radius + wall_um
    least_part=0.04,  # mm (not in the specification): a part of a capillary between two interruptions shorter than this is not made
    link_every=0.30, link_reach=0.12, link_keep=0.015,  # mm (rpc_link_every, rpc_link_reach); (fourth stage) link_keep: mm along its vessel that a landing keeps from both junctions (the first rebuild: a fifth of the vessel's length)
    lumen_sd=0.13,  # log SD of the lumen between vessels (specification 5.3)
    fibre_raphe=(-8.0, 0.0), fibre_fovea=0.08, fibre_nasal=(2.0, 3.0),  # the fibre axis of specification 2.1
    wall_join=False,  # (a switch) an end that a drawn wall made is the place of a join
    ear_first=0.45,  # mm: the bound of the first saying of the ears where wall_end is "spare" (a switch of this stage)
    clear_of_beds=True,  # a capillary and a join are not laid through a vessel of the superficial bed or between beds (in space)
    tie_pair=0.50,  # mm: the two places of a stretch on the head take their ties as a pair only when they lie at most this far apart, so that the rule has a reach (probe on the head of eye 6002: 0: 17.6 % of the bed on the head on no ear, 0.2: 15.2, 0.35: 10.7, 0.5 and without a bound: 9.2)
    tie_root_beyond=0.18,  # mm: how far outside the head (disc_edge disc radii) the root of a tie of a place may lie (probe 0, 0.06, 0.18 on the disc fields of eyes 6002 and 6003: design.md)
    tie_reach=0.18,  # mm: how far the root of a tie may lie from its place, and a bare tip from the point it takes (the specification's 5.2 has 0.30; set on the head of eye 6002: design.md)
    # ---- round 3, fourth stage (nfl2/build/design.md says on which eyes each number was set)
    ear=0.45,  # mm: the longest ear, in the plane from one place where the bed hangs on what stands to another, links and ties included; what lies on no ear is not made
    link_ground=False,  # (tried, not kept) a link point lands only on its own ground (nodes to which no other link point is nearer but for two widest lumens and the gap)
    need_bed1=False,  # (the first rebuild's departure 3) off the nerve head a piece only where the superficial bed is within the reach of a link: not needed with the ears
    revive=True,  # a link may land on a vessel that the removal of the other beds left standing on no way, and an ear may run through such a vessel
    link_tries=12, tie_tries=48, tip_tries=16,  # how many of the nearest landings, roots and points are tried (12 roots were too few on the head of eye 6002: they are ends of pieces 12 um apart on one vessel)
    link_reads_joins=True,  # a link is not laid through the lumen of a join of the bed
    link_sides=False,  # (measured, not kept) the link points of a part want the arterial and the venous side of the superficial bed in turn (by the lean of its nodes)
    wall_end="link",  # at an end that a drawn wall made: "link" (a link like at every end; kept), and three that were measured and cost the amount: "none" (no link), "shift" (the capillary stops a hashed 0 to wall_end_back before the wall), "spare" (a link only where the part lies on no ear without it)
    wall_end_back=0.06,  # mm
    gap_end="join",  # at an end that the least gap to a capillary of higher priority made: "join" (no link; the end reaches out with a join) or "link" (the first rebuild: a link like at every end). Set on eyes 6001, 6002, 6005 (closedness 0.199 -> 0.250)
    wander_um=12.0, wander_lengths=(0.15, 0.5),  # the course wanders about the fibre axis: amplitude (um; SD of a noise of the tissue) and its wavelengths (mm). 0, 6 and 12 um tried; set on eyes 6001, 6002, 6005 by the rows and on eye 6001 by an enlarged rendering
    join_shift=(0.0, 0.04),  # mm: the landing of a join is moved along the capillary it lands on by a hashed length between the two, to a hashed side. (0, 0), (0, 0.04) and (0.02, 0.06) tried; set on eyes 6001, 6002, 6005
    join_spacing="even",  # "even": every join_every from a hashed first one (kept); "hashed": every step is the place of a join with the probability step / join_every (measured: loops of 2,566 um2, not kept)
    tip_ties="all",  # which bare tips of drawn vessels take the nearest point of the bed: "all" of the built box, those on the nerve "head", "none"
    check_ways=True,  # the record holds a check of the ears by the rule of the prototype's removal (no bound); nothing is made or taken out by it
    walls_from_um=0.0,  # (for a PROBE only) drawn pieces with a lumen below this are no walls for the bed, as if they were not drawn; the other beds do not change with it
)

# ---- stage "both" (4 December), THE JUDGE'S OWN PROBE (octa/round3/both/judge; no colleague's copy existed when it was made):
# the two mends in one copy. bed0 has one value more, "mended": the bed of rule 3.6 as mended (nfl.py). bed0_order says when it is laid:
#   "after": the removal (bound dead_wide_reach, no bed 0 in its graph), then the ties of bare tips, then the bed (the plan so far);
#   "first": the bed is laid when the three grown beds stand, BEFORE the removal, and is part of the graph of the removal.
# bed0_in_graph (order "first" only): "stays": every piece that the bed made (capillaries, joins, links, ties) is in the graph and never goes
#   (as round 1's bed in the prototype as delivered); "may_go": the pieces of the bed are decided like every other piece.
PARAMS["bed0"] = "mended"
PARAMS["bed0_order"] = "after"
PARAMS["bed0_in_graph"] = "stays"
PARAMS["nfl"]["revive"] = False  # order "after": the bed does not land on what the removal left standing on no way (the judge of the mended bed: "turn revive off")
