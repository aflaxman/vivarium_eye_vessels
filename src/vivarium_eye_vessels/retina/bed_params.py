"""The parameters of the capillary beds of an eye.

``PARAMS`` holds every number of the beds that a user may want to change: the field
that is built, the rules by which a capillary grows, what the beds read of an eye, where
they meet the trees of arterioles and venules, what a network draws of the node table,
the plan of an eye, the side trees of the drawn vessels with the superficial bed between
them, the bed of the nerve fibre layer, and blood. ``parameters(params)`` merges
overrides into the defaults and refuses what it cannot use.

    params = parameters({"halo": 1.2, "drive": (1.2, 0.53, 0.40)})

The numbers of the retina itself are not here: how thick a layer is, where a bed is, how
much of it is asked for and how deep it lies are parameters of the layer model
(``layers.LAYER_PARAMS``), and so is everything that makes one eye differ from another.
No number is kept twice.

Every entry is a number or a flat tuple of numbers, so that it can be written into a
model specification and checked. A rule of growth that differs between the beds holds
the value of the superficial, of the intermediate and of the deep bed one after the
other; where the value of one bed is a pair, the entry holds six numbers. A switch is 0
or 1. A whole number counts something (rounds, steps, vessels) and stays one. Lengths
are mm, densities per mm^2, angles degrees and pressures mmHg. What is in micrometres
says so in its name, which ends in ``_um``, but for one entry: ``cell_free_layer`` is in
micrometres too. Lumens of vessels that a rule lays are given in capillary lumens of the
eye (the trait ``lumen`` of the layer model).

The module imports nothing of the package, so that every module of the beds can read it.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from numbers import Integral, Real
from typing import Any

PARAMS: dict[str, Any] = dict(
    # --- the field ------------------------------------------------------------------------
    # mm: what is saved beyond the field, on every side
    margin=0.4,
    # mm: what is built beyond the margin and not saved, so that what is saved does not
    # depend on where the field ends: more than growth, a way, the removal of dead
    # branches and the bed of the nerve fibre layer read of the tissue about a place
    halo=1.5,
    # mm: field and margin keep this far inside the finely meshed part of the retina
    fine_inset=0.2,
    # mm: longest straight piece, in space, of a vessel that is not drawn
    piece=0.0125,
    # mm: longest straight piece of a drawn vessel
    tree_piece=0.012,
    # mm: pitch of the lattice at absolute coordinates on which the length asked of a bed
    # and the axis of a bed are read
    axis_pitch=0.020,
    # --- growth: the rules of a tip -------------------------------------------------------
    # "per bed": the values of the superficial, of the intermediate and of the deep bed
    # mm: what a tip advances in a round
    step=0.010,
    # mm: cell of the occupancy, a lattice at absolute coordinates that holds at most one
    # node per cell
    cell=0.012,
    # rounds of growth
    rounds=24,
    # mm: pitch of the lattice of the seeds and of the places of the second wave
    lattice=0.020,
    # no two seeds are nearer than this over the root of the seeds asked for per mm^2
    hard=0.45,
    # mm: the farthest that a candidate for a seed keeps other candidates away. That
    # distance, `hard` over the root of the seeds asked for per mm^2 at the candidate,
    # has no end where a bed fades; it is held at this, so that the seeds of a field do
    # not hang on tissue beyond its halo. With 0 it is not held
    greatest_gap=0.5,
    # mm per mm^2: a bed stands where at least this is asked of it; where less is asked
    # there is no seed and no place of the second wave
    least_length=3.0,
    # per bed: growth is driven for this times the plateau of the bed times (what is
    # asked over the plateau) to the power 1 / response
    drive=(1.30, 0.53, 0.40),
    # per bed: the length that growth leaves goes with the length it is driven for by
    # this power
    response=(0.55, 0.55, 0.78),
    # per bed: the seeds asked for per mm^2 are this times the square of the length that
    # growth is driven for
    seed_c=(0.15, 0.30, 0.30),
    # per bed, degrees: spread of the heading of a seed about the axis of its place
    seed_dev_deg=(18.0, 45.0, 18.0),
    # relative: that spread is smaller by this share where the axis is fully coherent
    seed_dev_tight=0.5,
    # per bed: share of the seeds that send a third tip, across the axis
    third=(0.10, 0.40, 0.25),
    # per bed, degrees: the third tip leaves between these two angles to the heading of
    # its seed
    third_angle_deg=(70.0, 110.0, 60.0, 120.0, 60.0, 110.0),
    # per bed: a place of the second wave sends tips when no vessel and nothing barred
    # lies within this over (asked^(1 - far_even) x plateau^far_even) mm of it
    far=(1.15, 1.05, 1.00),
    # per bed: with 0 that distance goes with one over the length asked, with 0.5 with
    # one over its root, so that sparse tissue is not left with holes as much wider
    far_even=(0.0, 0.5, 0.5),
    # the second wave is made after the round of this number (rounds are counted from 0)
    second_at=12,
    # degrees: spread of the heading of a place of the second wave about the axis
    second_dev_deg=25.0,
    # steps: the least number of steps of a tip between two of its branches
    branch_least=4,
    # per bed, steps: the mean of that number
    branch_mean=(14.0, 9.0, 9.0),
    # per bed, degrees: a branch leaves between these two angles to the heading of its tip
    branch_angle_deg=(50.0, 85.0, 50.0, 85.0, 40.0, 70.0),
    # no branch is born from the round of this number on
    branch_until=14,
    # a branch leaves a tip where its side is free of vessels as far as this over the
    # length that growth is driven for (mm; 30 um at 27 mm per mm^2)
    room=0.81,
    # relative: the side is probed at these shares of that distance
    room_probes=(0.4, 0.7, 1.0),
    # mm: the least and the greatest of that distance
    room_least=0.02,
    room_most=0.08,
    # per bed, a switch: a tip that has met no vessel when its life is over leaves the
    # plane for the bed below, where that bed stands
    dive=(1, 1, 0),
    # steps: where tips may leave the plane, the life of a tip is a whole number from
    # the first to the second
    life=(12, 30),
    # mm: how far the filopodia of a tip reach; a tip fuses with a vessel that it finds
    # so near in front of it
    reach=0.024,
    # per bed, degrees: half the angle of what is in front of a tip
    cone_deg=(45.0, 75.0, 55.0),
    # mm: the end of another live tip that is this near is found in any direction, not
    # only in front
    tip_reach=0.011,
    # steps: a tip may fuse with its own course where that is older than this
    own_after=6,
    # mm: a tip does not fuse with a node this near the place where it was born
    birth_clear=0.004,
    # mm: after the last round a tip fuses with whatever is this near, in any direction
    last_reach=0.024,
    # per bed: share of the angle between its heading and the axis that a tip takes back
    # per step, times the coherence of the axis
    align=(0.35, 0.22, 0.35),
    # the same for a tip that was born across the axis
    align_cross=0.06,
    # per bed, degrees: standard deviation of the turn per step that is the tip's own
    wobble_deg=(4.0, 12.0, 12.0),
    # per bed, steps: that turn is a smooth course through one new number every so many
    # steps
    wobble_steps=(6, 4, 6),
    # degrees: the largest turn of a tip in one step
    turn_cap_deg=40.0,
    # degrees: the largest turn in one step along the edge of what may not be entered
    barrier_turn_deg=38.0,
    # a tip of a deeper bed has arrived at the inner edge of its bed when it stands this
    # deep in the margin of that edge (0 outside the margin, 1 where the bed ends)
    rim_split=0.3,
    # mm^2: a mesh below this area loses one side
    tiny=6.0e-4,
    # mm of vessel that one capillary gathers from; a vessel that gathers from more is
    # wider
    gather=0.8,
    # by this power of what it gathers over that
    gather_power=0.4,
    # mm: a node farther than this along the bed from where its blood leaves, or enters,
    # is not counted
    gather_reach=0.30,
    # capillary lumens: the widest that a vessel becomes by what it gathers on the
    # draining and on the feeding side
    widest_venous=1.75,
    widest_arterial=1.3,
    # capillary lumens: the lumen of a grown vessel before its own number, its ripple and
    # what it gathers; with the wider vessels the mean of a bed is then the lumen of the
    # eye
    lumen_base=0.95,
    # per bed, relative: standard deviation of the logarithm of the lumen between the
    # vessels of a bed
    lumen_sd=(0.14, 0.10, 0.10),
    # relative: the same along one vessel
    ripple=0.11,
    # mm: wavelengths of that ripple
    ripple_lengths=(0.025, 0.07),
    # mm: the innermost vessel of a bed in a direction from the fovea is marked when it
    # lies this near the inner edge of the bed
    ring_depth=0.08,
    # relative: share of the waviness of the tissue that the innermost vessels take
    ring_warp=0.15,
    # --- what the beds read of an eye -----------------------------------------------------
    # relative: standard deviation of the logarithm of the patchiness of a bed
    density_noise=0.12,
    # mm: wavelengths of that patchiness
    density_lengths=(0.25, 0.7),
    # the superficial bed is asked for less in a band outside the avascular zone: by this
    # share at most; then mm outside the declared outline of the zone: where the band
    # begins, where it is deepest and where it ends
    foveal_dip=(0.17, 0.03, 0.27, 0.75),
    # mm: margin before the nerve head, and before the avascular zone for the deeper beds
    vessel_band=0.012,
    # mm between the points of the declared outline of the avascular zone
    ring_spacing=0.032,
    # mm: margin before the avascular zone for the superficial bed
    ring_band=0.004,
    # relative: share of that margin that lies outside the declared outline
    ring_shift=1.0,
    # mm: the terminal ring is laid this far outside the declared outline
    ring_offset=0.0015,
    # nodes of the terminal ring that share one lumen
    ring_arc_nodes=6,
    # mm outside the declared outline: a node nearer than the first takes ring_warp of
    # the waviness of the tissue, one from the second on all of it
    ring_warp_reach=(0.004, 0.034),
    # mm of terminal ring per vessel that leaves it outward
    ring_spoke_every=0.11,
    # degrees: such a vessel leaves between these two angles to the direction from the
    # fovea, to either side
    ring_spoke_lean_deg=(35.0, 70.0),
    # mm: margin before the inner edge of the intermediate and of the deep bed
    edge_band=(0.020, 0.045),
    # relative: share of that margin that lies outside the edge
    edge_shift=0.15,
    # mm: how much nearer or farther such an edge lies from place to place (standard
    # deviation), for the intermediate and for the deep bed
    edge_rough=(0.020, 0.022),
    # mm: wavelengths of that
    edge_rough_lengths=(0.06, 0.18),
    # mm: the intermediate and the deep bed keep this far outside the declared outline,
    # whatever their own edges do
    zone_keep_deep=0.015,
    # mm: wavelengths of the orientation that is the tissue's own
    axis_lengths=(0.4, 1.0),
    # per bed: the weight of that orientation in the axis of a bed
    axis_noise=(0.25, 0.35, 0.10),
    # weight of the direction from the nearest drawn artery to the nearest drawn vein, in
    # the superficial and in the intermediate bed
    axis_av=(1.0, 0.5),
    # mm: how far a place looks for the two
    axis_av_reach=0.3,
    # weight of the direction along the edge of the avascular zone, in the superficial
    # bed
    axis_radial=0.25,
    # mm outside the declared outline: that pull begins at the first distance and is
    # whole from the second
    axis_rim_from=(0.02, 0.08),
    # mm outside the declared outline: it is whole to the first distance and gone at the
    # second
    axis_rim=(0.08, 0.16),
    # it acts in places: its weight is the first number plus the second times a noise of
    # the tissue, held between 0 and 1
    axis_rim_share=(0.5, 0.5),
    # mm: wavelengths of that noise
    axis_rim_lengths=(0.15, 0.4),
    # weight of the direction round the fovea, in the intermediate and in the deep bed
    axis_around=(0.3, 0.6),
    # mm outside the inner edge of the bed: that pull is whole to the first distance and
    # gone at the second
    axis_radial_reach=(0.35, 0.7),
    # weight of the direction to the collecting venule, in the deep bed
    axis_vortex=2.5,
    # mm from the venule: that pull is whole to the first distance and gone at the second
    axis_vortex_reach=(0.3, 0.5),
    # degrees: the fan of a collecting venule is turned by up to this, one way per venule
    swirl_deg=30.0,
    # relative: share of the direction to the foot of the collecting venule in that pull;
    # the rest is the direction to its nearest point
    axis_foot_lean=0.5,
    # mm in the plane: a tip that arrives at the inner edge of a deeper bed joins a
    # vessel of a bed above that is this near
    rise_reach=0.05,
    # um: gap between the wall of a drawn vessel and a capillary of the superficial bed
    # that passes under it
    under_gap_um=2.0,
    # um beside that wall: the sheet is lowered wholly within the first distance and not
    # at all beyond the second
    under_reach_um=(4.0, 20.0),
    # relative: the two levels of the intermediate bed lie at the first share of the half
    # thickness that is left to the bed, above and below its middle; the second share is
    # the variation of the depth from place to place
    icp_levels=(0.8, 0.2),
    # um: a centre of the intermediate bed keeps this far inside the thickness that the
    # layer model gives the bed
    icp_keep_um=4.5,
    # mm: a vessel whose level is not that of its junction reaches its own over this
    # length
    icp_level_run=0.025,
    # the clearance beside an artery, in units of the trait free_zone of the eye
    sleeve_scale=1.0,
    # the clearance varies along a vessel by the first share of itself, with wavelengths
    # between the two others (mm; Arthur 2019)
    sleeve_ragged=(0.3, 0.1, 0.3),
    # um of lumen: an artery has no sleeve up to the first and the whole sleeve from the
    # second
    sleeve_kept_um=(12.0, 20.0),
    # um of lumen: the same on a twig, the last unbranched stretch of a tree
    sleeve_twig_um=(15.0, 20.0),
    # mm outside the declared outline: no sleeve nearer than the first distance, the
    # whole from the second
    sleeve_from_ring=(0.05, 0.15),
    # um: a sleeve that reaches less than this beyond the wall is none
    sleeve_least_um=2.0,
    # mm: margin before a sleeve
    sleeve_band=0.002,
    # share of the crossings at which the artery lies above the vein, temporal and nasal
    # of the centre of the disc (it gives 0.73 and 0.64 on the graph; Feist 1992: 0.74
    # and 0.60)
    artery_on_top=(0.77, 0.62),
    # mm: side of the cells at absolute coordinates that name a crossing
    crossing_cell=0.020,
    # um: gap between the walls of the two vessels of a crossing
    crossing_gap_um=2.0,
    # um: amplitude of the waviness of the tissue, which displaces every node that is not
    # drawn
    warp_um=4.5,
    # mm: its wavelengths
    warp_lengths=(0.045, 0.14),
    # relative: sideways swing of a vessel between two nodes, as a share of its length
    sinuous=0.05,
    # --- places, vessels between beds, lumens, the removal --------------------------------
    # per mm^2: the places of a twig on the superficial bed lie no closer than 0.8 over
    # the root of this, at the density of the eye and of the bed about the terminal
    points=240.0,
    # mm along a twig from its terminal: where vessels of the superficial bed leave or
    # enter it
    twig_reach=0.3,
    # mm kept between a place where blood enters the superficial bed and one where it
    # leaves
    apart=0.10,
    # um of lumen: a drawn vein from this lumen on can take capillaries directly
    vein_strip_from_um=15.0,
    # share of the nodes of such a vein at which it does, where the bed is whole
    spare_drains=0.12,
    # um of lumen: a twig thinner than this takes capillaries anywhere along twig_reach
    twig_ports_under_um=15.0,
    # mm outside the margin of the avascular zone: a twig that comes this near the zone
    # takes capillaries
    ring_twig_reach=0.035,
    # the short vessels that leave a place of a pathway, their number and their length in
    # mm: arterioles at its hub in the intermediate bed, venules where it drains that
    # bed, arterioles where it lands in the deep bed, venules at the beginning and at the
    # foot of its collecting venule
    arms_icp_feed=(3, 0.085),
    arms_icp_drain=(2, 0.085),
    arms_dcp_feed=(2, 0.085),
    arms_dcp_drain=(3, 0.085),
    arms_dcp_foot=(3, 0.085),
    # the least and the greatest number of places at which an arterial pathway lands in
    # the deep bed
    landings=(1, 2),
    # mm^3 per second: the blood of a pathway for which it lands at one place more
    flow_per_landing=6.0e-4,
    # relative: a collecting venule begins with this share of its lumen at the foot
    collecting_begins=0.8,
    # per mm^2: capillaries between beds at nodes of the tissue, from the superficial to
    # the intermediate and from the intermediate to the deep bed
    bridges=(9.0, 1.7),
    # per mm of the inner edge of a deeper bed: the same on that edge
    bridges_edge=8.5,
    # capillaries from the intermediate bed down into the deep bed: per mm^2, and at
    # nodes farther than this along the bed (mm) from where the deep bed is drained
    deep_inlets=(25.0, 0.09),
    # mm in the plane: a terminal at which nothing stands is tied to a node of a bed
    # that is this near
    tip_tie_reach=0.08,
    # capillary lumens (An 2020: 8.4, 10.9, 9.8 and 12.1 um beside a capillary of 6.9
    # um). Arterial: a short arteriole of a bed, an arteriole from a hub to a landing,
    # one from a terminal to its hub. Venous: a short venule of a bed, a venule from the
    # intermediate bed to its terminal, a collecting venule at its foot and in its ascent
    a1=1.22,
    a2=1.58,
    a3=2.2,
    v1=1.42,
    v2=1.75,
    v3=2.9,
    # the factor on its lumen that a capillary has by its own number is held within
    # these: a grown one by the number of its strand, one that a rule lays by its own
    lumen_clip=(0.62, 1.45),
    # relative: standard deviation of the logarithm of the lumen between capillaries that
    # no bed grew: those of the terminal ring, between beds and of the nerve fibre layer
    vessel_lumen_sd=0.10,
    # mm: what lies on no way from a drawn artery to a drawn vein goes when its branch
    # is at most this far across; a wider one stays and is counted
    prune_reach=0.5,
    # mm: the same rule is run again as if the built box were smaller by this on every
    # side, and what of the saved network it decides otherwise is counted
    prune_check_shrink=0.3,
    # --- what a network draws of the node table -------------------------------------------
    # keep_radii, stem_give and stem_tip_share are start values: they have not been run
    # with the pattern of the beds that the other numbers were set on.
    # a switch: 1 draws the segments of the node table that are kept and, below them,
    # stems; 0 draws every row of the node table as it is, which is what the pattern of
    # the beds and its other numbers were set on
    stems=1,
    # um of lumen in an eye of average calibre: a segment of the node table is kept from
    # the first lumen on near the fovea and from the second far from it
    keep_um=(15.0, 23.5),
    # mm from the fovea: near is within the first distance, far beyond the second, and
    # between them the lumen rises from the one to the other
    keep_radii=(0.8, 1.2),
    # mm^2 of tissue per mm of stem: what a stem hands to the bed along its course
    stem_give=1.2,
    # relative: a stem ends where it carries this share of the blood it began with
    stem_tip_share=0.5,
    # mm: longest piece of a stem
    stem_piece=0.025,
    # mm: a branch of a stem shorter than this is not drawn
    stem_least=0.008,
    # um of lumen in an eye of average calibre: a drawn vessel from this lumen on is an
    # arteriole or a venule in a label of large vessels. No rule of the network reads it
    label_um=15.0,
    # --- the plan of an eye ---------------------------------------------------------------
    # share of the arterial pathways that feed the intermediate bed straight (An 2020,
    # Cabral 2022)
    artery_fed_straight=0.21,
    # shares of the venous pathways by the beds they drain: superficial alone;
    # superficial and intermediate; all three; intermediate and deep; intermediate alone;
    # deep alone; superficial and deep (between An 2020 and Cabral 2022)
    venous_kinds=(0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01),
    # mm: a venous pathway with no pathway that drains the deep bed this near drains it
    # as well
    deep_cover=0.45,
    # mm: beginnings of collecting venules that are nearer than this move apart
    collecting_apart=0.40,
    # mm: a collecting venule begins within this distance of the terminal of its pathway
    collecting_from_terminal=0.26,
    # --- side trees, and the superficial bed between them ---------------------------------
    # the numbers of this part are start values, chosen by eye on one field of one eye
    # and fitted to nothing; none of them is read while the switch is 0.
    # a switch: 1 builds a field with the side trees of its eye, small arterioles and
    # venules that leave the drawn vessels and are grown once for the eye, and grows the
    # capillaries of the superficial bed between them; 0 builds it without them. Side
    # trees are built with stems only
    side_trees=0,
    # mm of drawn vessel to one side tree
    side_tree_port_every=0.14,
    # mm that a side tree keeps from the drawn vessels and from the side trees of the
    # other kind
    side_tree_apart=0.06,
    # mm: a point of tissue is served by a node of a side tree of its kind within this
    side_tree_served=0.055,
    # capillary lumens: the widest piece of an arterial and of a venous side tree; the
    # thinnest are a1 and v1
    side_tree_widest=(2.59, 2.72),
    # mm of side tree beyond a piece from which its lumen grows
    side_tree_lumen_length=0.025,
    # mm of side tree to one tip that leaves the side of a tree; with 0 the sides send
    # none, and a tree sends tips from its leaves alone
    side_tree_sprout_every=0.0,
    # the rules of a tip of the superficial bed between side trees: each stands in the
    # place of the first number of the rule whose name follows net_ (the entry of the
    # superficial bed); the two deeper beds keep theirs
    net_drive=0.47,
    net_response=0.78,
    net_seed_c=0.30,
    net_seed_dev_deg=45.0,
    net_third=0.40,
    net_far=1.0,
    net_far_even=0.5,
    net_branch_mean=7.0,
    net_align=0.15,
    net_wobble_deg=18.0,
    net_wobble_steps=4,
    # steps: the life of a tip of the superficial bed between side trees, in the place of
    # life; (0, 0) with net_seed_c 0 and net_far 0 is a bed without a net in its plane
    net_life=(12, 30),
    # --- the bed of the nerve fibre layer -------------------------------------------------
    # um: its capillaries lie the first number less the second times the thickness of
    # the layer apart, across the fibres, and never nearer than the third (Yu 2015)
    rpc_spacing_um=(46.0, 0.065, 30.0),
    # um of nerve fibre layer from which their number is whole (Jia 2017)
    rpc_full_um=38.0,
    # relative: this share of that number is asked for
    rpc_more=0.75,
    # mm along the fibres: a capillary keeps others out of an ellipse of 0.55 of this
    rpc_length=0.45,
    # mm: the length of a capillary lies between these two
    rpc_length_range=(0.25, 0.70),
    # share of the thickness of the layer: its level lies between these two
    rpc_depth=(0.25, 0.90),
    # mm: an end joins a node of the superficial bed that is this near
    rpc_join=0.09,
    # mm: an end that joins none is tied to a drawn vessel that is this near
    rpc_reach=0.30,
    # --- blood ----------------------------------------------------------------------------
    # mm: reach of the kernel with which the demand of the tissue sites is spread
    demand_kernel=0.35,
    # discharge haematocrit in the vessels of the node table and in every other vessel
    haematocrit=(0.42, 0.36),
    # mmHg: pressure at the root of the arterial and of the venous tree
    artery_pressure=62.0,
    vein_pressure=18.0,
    # um: the layer at the wall of a vessel that red cells keep out of
    cell_free_layer=0.9,
)

# The switches: whole numbers that are 0 or 1 and nothing else.
_SWITCHES = ("dive", "stems", "side_trees")
_OWNER = "the capillary beds"


def _number(value: Any) -> float | None:
    """The finite number that a value is, or None: text is none, and neither is true
    or false."""
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    return number if math.isfinite(number) else None


def _whole(value: Any) -> int | None:
    """The whole number that a value is, or None: a number with a fraction counts
    nothing."""
    if isinstance(value, Integral) and not isinstance(value, bool):
        return int(value)
    number = _number(value)
    return int(number) if number is not None and number.is_integer() else None


def _like(value: Any, default: int | float, name: str, shown: Any) -> int | float:
    """One value of a parameter as a number of the kind of its default, or an error
    that names the parameter."""
    counted = isinstance(default, int)
    number = _whole(value) if counted else _number(value)
    if number is None:
        kind = "whole numbers" if counted else "finite numbers"
        raise ValueError(
            f"Parameter {name!r} of {_OWNER} takes {kind}, like {shown!r}; got {value!r}."
        )
    return number


def parameters(params: dict[str, Any] | None = None) -> dict[str, Any]:
    """``PARAMS`` with the entries of ``params`` in place of the defaults.

    ``params`` is a dictionary of overrides, each under its name, or None for the
    defaults; anything else is an error: a name alone, a number or a list would
    otherwise be taken for parameters without a word, or refused in words that do not
    say what was asked. A name that the dictionary does not have is an error: it would
    otherwise build the beds of the defaults without a word. So is a value of another
    kind than its default: text, true or false, a list for a number, a number that is
    not finite, a fraction where the default counts. So is a list of another length than
    its default has, and a switch that is neither 0 nor 1. Every value comes back as a
    number or as a tuple of numbers of the kind of its default, whatever list, array or
    kind of number it was given as.
    """
    if params is not None and not isinstance(params, Mapping):
        raise ValueError(
            f"The parameters of {_OWNER} are given as a dictionary of overrides of "
            "bed_params.PARAMS, each under its name, or as None for the defaults; got "
            f"{type(params).__name__}."
        )
    given = dict(params or {})
    unknown = sorted(set(given) - set(PARAMS), key=str)
    if unknown:
        raise ValueError(
            f"Unknown parameters of {_OWNER}: {unknown}. "
            f"bed_params.PARAMS has: {sorted(PARAMS)}."
        )
    merged = dict(PARAMS)
    for name, value in given.items():
        default = PARAMS[name]
        if not isinstance(default, tuple):
            merged[name] = _like(value, default, name, default)
            continue
        listed = hasattr(value, "__len__") and not isinstance(value, (str, bytes, dict))
        if not listed or len(value) != len(default):
            raise ValueError(
                f"Parameter {name!r} of {_OWNER} takes {len(default)} values, like "
                f"{default}; got {value!r}."
            )
        merged[name] = tuple(
            _like(entry, pattern, name, default) for entry, pattern in zip(value, default)
        )
    for name in _SWITCHES:
        entries = merged[name] if isinstance(merged[name], tuple) else (merged[name],)
        if name in given and any(entry not in (0, 1) for entry in entries):
            raise ValueError(
                f"Parameter {name!r} of {_OWNER} is a switch and takes 0 or 1, like "
                f"{PARAMS[name]!r}; got {given[name]!r}."
            )
    return merged
