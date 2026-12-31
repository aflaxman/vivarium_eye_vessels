"""The parameters of the capillary beds of an eye.

``PARAMS`` holds every number of the beds that a user may want to change: the field
that is built, the rules by which a capillary grows, what the beds read of an eye, where
they meet the trees of arterioles and venules, what a network draws of the node table,
the plan of an eye, the side trees of the drawn vessels with the three beds in lines that
belong to them, the bed of the nerve fibre layer, and blood. ``parameters(params)``
merges overrides into the defaults and refuses what it cannot use.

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

What a comment says of pictures of the model was counted on the eyes that the seeds gave before
the template of the growth engine leaned round the fovea (docs/model.md, 4.2), where it does not
name docs/validation.md, 7.9, whose tables are of the eyes as they are now.

The module imports nothing of the package, so that every module of the beds can read it.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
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
    # there is no seed and no place of the second wave, and beyond the foveal slope no line
    # of a deeper bed in lines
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
    # begins, where it is deepest and where it ends. A field with side trees has no such
    # band and does not read it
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
    # capillary lumens: the terminal ring
    ring_lumen=1.0,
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
    # per mm of the inner edge of a deeper bed: the same on that edge. A bed in lines marks no
    # node as one of its edge, so with side trees this is not read and the edge has no
    # capillaries more than the rest of its bed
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
    # --- side trees: the drawn vessels under them -----------------------------------------
    # side_tree_*, line_*, middle_*, crown_*, deep_line_*, deep_edge_*, deep_rim_*,
    # deep_sway_*, deep_drain_*, downhill_* and *_patch_*: the numbers of a field with side
    # trees, none of which is read while the switch is 0. While it is 1 the three beds are laid
    # in lines: no arm (arms_*), no v3 and no bridges_edge is read, and of the rules of a tip
    # three alone. least_length says where a deeper bed stands; step is the distance of the
    # nodes of the terminal ring and enters the chance by which the capillaries between beds are
    # chosen; and ring_depth says whether a halo is wide enough for a field beside the fovea. a1
    # and v1 are read as in every field: they are the lumens of the ties of bare terminals and
    # of the ends of the capillaries of the nerve fibre layer that stand on a drawn vessel.
    #
    # S1 to S4 and D1 to D4 name the steps in which numbers of the superficial and of the two
    # deeper beds were set together, last in December 2026: readers, AI vision models, who had
    # saved scans of eyes without a disease of the macula beside them, put pictures with the
    # numbers of a step before pictures without them. docs/validation.md, section 7.12, has the
    # counts. "Before" is the number that a step replaced.
    #
    # a switch: 1 builds a field with the side trees of its eye, branches of the drawn vessels
    # down to capillaries that are grown once for the eye, lays the capillaries of the
    # superficial bed in lines between them and those of the two deeper beds in lines too; 0
    # builds it without them. Side trees are built with stems only
    side_trees=0,
    # um of lumen: the knee about which the lumens of the node table are drawn apart
    side_tree_knee_um=1.0,
    # a lumen over the knee goes with these powers of itself, the first below the knee and
    # the second from it on: above 1, thin vessels become thinner and wide ones wider
    side_tree_knee_powers=(1.0, 1.05),
    # um of lumen: that law makes no vessel thinner than the first and none wider than the
    # second
    side_tree_held_um=(9.0, 90.0),
    # um: the drawn vessels wind: every row of the node table is displaced by two smooth
    # noises of the tissue, one along x and one along y, with this standard deviation each;
    # 0: the vessels stand where the node table has them. An eye in which that would change by
    # more than 0.95 mm a mm takes all of it smaller, so that its vessels do not come to cross;
    # so much for the wavelengths that they would in every eye is refused (S1; 12 before)
    side_tree_meander_um=30.0,
    # mm: the wavelengths of these noises (S1; 0.28 and 0.7 before)
    side_tree_meander_lengths=(0.45, 1.0),
    # mm from the avascular zone and from the rim of the nerve head outward over which the
    # displacement comes in; nearer to either there is none
    side_tree_meander_fade=0.3,
    # mm: and where that brings them the courses of the thinner drawn vessels are ironed:
    # each is an elastic rod of this bending length, which the tissue holds, so that a zigzag
    # of the wavelength w keeps the share 1 / (1 + (2 pi x this / w)^4) of its height; 0: they
    # keep the corners that the edges of the tissue mesh give them (S1; 0.12 before)
    side_tree_course_mm=0.05,
    # um of lumen: the widest vessels that are ironed. A wider one keeps its course, and the
    # thinner ones that leave it hang on it. Both were set on pictures (docs/model.md, 12.6):
    # between two branches a larger vessel turned by more than 80 degrees within 0.12 mm
    # about as often as in published pictures of 3 mm, but for the brightest vessels, where
    # without this it did so 1.5 to 2.5 times as often; and with wider ones ironed as well a
    # picture was less like those in the statistics of its
    # structures of 0.1 to 0.3 mm
    side_tree_course_um=32.0,
    # um of lumen in an eye of average calibre, by that law: a segment of the node table is
    # kept from this lumen on, at every distance from the fovea, in the place of keep_um
    side_tree_keep_um=18.0,
    # mm from axis to axis: an end of a kept vessel goes where it runs into a wider vessel
    # of the other type that is nearer than this; 0: none does
    side_tree_end_apart=0.12,
    # degrees: it goes where its own course turns round by more than this within about 0.3
    # mm; 0: none does
    side_tree_end_turn_deg=48.0,
    # degrees: and it goes whole where it leaves its vessel backwards, by more than this from
    # the way on of that vessel; 0: none does
    side_tree_end_leave_deg=125.0,
    # mm from axis to axis: it goes where it runs beside another vessel of its own type that
    # is nearer than this; 0: none does
    side_tree_end_twin=0.186,
    # um of lumen per mm: where a branch went by one of these three rules a kept vessel goes
    # on with the lumen that it had and thins by this until it has that of its row; 0: it has
    # that lumen at once
    side_tree_lost_taper_um=12.0,
    # um of lumen, and um of lumen per mm: a kept vessel has at most the first at its end and
    # the second more for every mm of its longest way on to an end
    side_tree_taper_um=(23.0, 26.7),
    # um of lumen in an eye of average calibre: a kept vessel is no wider than this at the
    # avascular zone, and no wider than so much more for every mm from it
    side_tree_zone_um=11.7,
    side_tree_zone_rise_um=53.1,
    # um of lumen per mm: the main stem at the end of a kept vessel begins with the lumen of
    # that end and thins by this until it has the lumen of its blood; 0: it has that lumen
    # from its beginning
    side_tree_stem_taper_um=30.3,
    # --- side trees: how they branch ------------------------------------------------------
    # mm: a step of a branch, which is the length of a piece of a side tree
    side_tree_step=0.008,
    # mm along one side of a drawn vessel of 20 um, from branch to branch. Chosen by readers,
    # AI vision models: of versions with the same lines they marked the finest vessels of this
    # one as more like small trees than those of one with 0.265 mm here and 0.295 mm below
    # (docs/validation.md, section 7.9). By a count nine pictures of the model, of the eyes of
    # before, had a little too much of branches: in the mean 3.65 mm to a mm^2 of lines that
    # are 1.45 times as bright as the mean, where four published ones have 3.15 to 3.42
    side_tree_every=0.17,
    # mm along a branch, its two sides together, from branch to branch
    side_tree_every_branch=0.19,
    # standard deviation of the logarithm of these two distances
    side_tree_uneven=0.415,
    # mm: the least and the greatest length that is planned for a branch
    side_tree_shortest=0.08,
    side_tree_longest=0.367,
    # a length is planned the less often by this power of it
    side_tree_power=1.46,
    # lumens of the vessel: the longest branch that a drawn vessel sends
    side_tree_per_lumen=35.1,
    # share of what a branch has left: the longest branch that it sends
    side_tree_of_host=0.597,
    # degrees: the angle to its vessel at which a longest and at which a shortest branch
    # leaves it (S1; 42.3 and 59.3 before), and the standard deviation of that angle
    side_tree_leave_long=60.0,
    side_tree_leave_short=70.0,
    side_tree_leave_sd=9.0,
    # mm: within so much of its place along the vessel a branch leaves where the vessel turns
    # most away from the side of the branch, so on the outer side of a bend: one at the side
    # of a drawn vessel, and one that fills a free place at the side of another such; 0: at
    # that place
    side_tree_bend_within=0.08,
    # degrees: standard deviation of the bend that a step adds to a shortest branch
    side_tree_wind=10.0,
    # share of that which a longest branch has
    side_tree_wind_long=0.66,
    # share of its last bend that a step keeps
    side_tree_wind_kept=0.72,
    # share of the turn back to its first direction that a branch makes in a step
    side_tree_back=0.07,
    # radians by which a step turns from a side where something is near to a free one
    side_tree_room=0.0605,
    # degrees: the farthest from its first direction, of an end of a drawn vessel that goes
    # on and of every other branch
    side_tree_turn_run=50.0,
    side_tree_turn=50.0,
    # mm: the radius of the tightest curve of a longest and of a shortest branch; with 0 for
    # the longest a branch may turn in any curve
    side_tree_curve_long=0.16,
    side_tree_curve_short=0.05,
    # passes that draw the nodes of a branch between their neighbours; and of those that
    # fill free places, of ends that go on and of vessels on their way to the avascular zone
    side_tree_even=12,
    side_tree_even_long=24,
    # mm: a branch that is planned at least so long forks,
    side_tree_fork_from=0.12,
    # between these two shares of its planned length,
    side_tree_fork_low=0.45,
    side_tree_fork_high=0.80,
    # degrees: and each arm turns off by an angle between these two
    side_tree_fork_deg_low=24.0,
    side_tree_fork_deg_high=46.7,
    # generations of branches: the first leave drawn vessels, and the last have none
    side_tree_generations=4,
    # mm in a straight line: no node of a side tree lies farther from the node of the drawn
    # vessel that its tree leaves. The halo of a field is not below it
    side_tree_farthest=1.4,
    # mm: the longest and the shortest length that is planned for a branch that fills a wide
    # free place; with 0 for the longest none does
    side_tree_fill_long=1.67,
    side_tree_fill_short=0.406,
    # these branches run in classes of length: the shortest of a class over its longest
    side_tree_fill_ratio=0.72,
    # share of its planned length that such a branch keeps from vessels; from those of its
    # own type so many times that, and from those of the other one over it
    side_tree_fill_apart=0.235,
    side_tree_fill_same=1.39,
    # longest lengths of the class, from place to place at which one may leave a side
    side_tree_fill_every=0.998,
    # share of the shortest length of its class: one that ends before that is taken away
    side_tree_fill_least=0.60,
    # lumens of the vessel: the longest such branch that a drawn vessel sends
    side_tree_fill_per_lumen=61.2,
    # mm: a place that is this far from every vessel after that gets a branch of the nearest
    # vessel of the type that is the farther away, in so many rounds at the most; with 0
    # none does
    side_tree_fill_farthest=0.21,
    side_tree_fill_rounds=6,
    # degrees: the farthest from its first direction that such a branch turns, and the angle
    # to its vessel at which it leaves
    side_tree_fill_turn=60.0,
    side_tree_fill_leave=72.5,
    # share of these branches that does not keep from the vessels of the other type and may
    # become 1.6 times as long as planned, so that it can come up to a wall of theirs
    side_tree_fill_reach=0.31,
    # mm: at its end such a branch parts into two that are planned about so long; 0: it
    # does not
    side_tree_fill_fan=0.16,
    # mm that a shortest and that a longest branch keeps from others
    side_tree_clear_short=0.0195,
    side_tree_clear_long=0.0506,
    # mm: the end of a drawn vessel of 20 um goes on over a length between these two; a wider
    # one goes farther. Chosen by readers, AI vision models (docs/validation.md, section 7.9)
    side_tree_run_low=0.4,
    side_tree_run_high=0.75,
    # mm: an end that is this near to the middle of the avascular zone turns towards it,
    side_tree_aim_from=2.2,
    # degrees: by so much at the most,
    side_tree_aim_deg=0.0,
    # and goes on over a share of the way there between these two,
    side_tree_aim_low=0.55,
    side_tree_aim_high=0.95,
    # mm: but no farther than this
    side_tree_aim_most=1.2,
    # capillary lumens: a branch at its end, and the thinnest piece of a side tree (S1; 1.08
    # before)
    side_tree_end_lumen=1.2,
    # mm of side tree beyond a piece from which its lumen grows,
    side_tree_beyond=0.0364,
    # with one over this power of that length (S1; 2.55 before),
    side_tree_law=4.0,
    # capillary lumens: to this at the most
    side_tree_widest=5.54,
    # lumens of the vessel: a branch at the side of a drawn vessel at the most
    side_tree_of_wall=0.80,
    # mm over which an end that goes on comes from the lumen of its vessel to that law
    side_tree_ease=0.42,
    # mm of lumen per mm: no vessel thins faster than this towards its end, a drawn vessel
    # and the side tree that goes on from its end taken as one; 0: this is not held
    side_tree_thin=0.0379,
    # share of the waviness of the tissue that a node of a side tree takes
    side_tree_waviness=0.32,
    # um: where a branch leaves it, a drawn vessel or a side tree makes a corner whose tip is
    # on the side of the branch: the place moves by this towards the branch, and what lies
    # about it by the less the farther off; by less too where the branch has less than 0.6 of
    # the lumen of the vessel, or more than 0.9; 0: no vessel has corners. A device of the
    # drawing, chosen because the larger vessels of published pictures have them
    side_tree_pull_um=16.0,
    # mm: from so far off the place on nothing moves
    side_tree_pull_mm=0.11,
    # --- side trees: the avascular zone ---------------------------------------------------
    # mm: an end of a drawn vessel that is this near to the line at which the vessels arrive
    # (side_tree_ring_farther) goes on to it,
    side_tree_rim_ends=0.488,
    # mm: but not to a place that is this near to one at which another arrives
    side_tree_rim_apart=0.372,
    # mm: the longest stretch of the outline to which nothing comes; a longer one gets a
    # branch
    side_tree_rim_gap=0.782,
    # mm: such a branch leaves a vessel between so near and so far from its goal
    side_tree_rim_from_low=0.10,
    side_tree_rim_from_high=1.3,
    # capillary lumens: the thinnest vessel that comes to the outline, where it arrives and
    # farther out
    side_tree_rim_lumen=1.17,
    side_tree_rim_lumen_out=1.8,
    # mm between the two
    side_tree_rim_over=0.35,
    # mm of lumen per mm: no side tree is wider than side_tree_rim_lumen at the outline and
    # so much more for every mm from it, but for a vessel on its way there; 0: this is not
    # held
    side_tree_rim_slope=0.042,
    # share of the angle to its goal that a vessel on its way there takes back in a step
    side_tree_rim_pull=0.10,
    # degrees: the farthest that it points beside its goal
    side_tree_rim_turn=65.0,
    # mm that it keeps from others
    side_tree_rim_clear=0.022,
    # mm before the outline: no branch leaves it nearer than this
    side_tree_rim_bare=0.16,
    # mm that every other branch keeps from the outline
    side_tree_rim_keep=0.10,
    # share of a bare stretch over which the goal of its branch is drawn
    side_tree_rim_aside=0.60,
    # mm: the rim, the line from arrival to arrival on which the superficial bed ends, lies
    # at most so far inside the outline,
    side_tree_rim_deepest=0.08,
    # at this share, in the mean, of the way from the outline to the chord of two arrivals:
    # every stretch between two has a share of its own, drawn evenly within 0.45 of this and
    # held from 0 to 1. At 0 it is the outline, at 1 it is straight, as far as the number above
    # lets it, with a corner at either arrival. The dark middle of published pictures of the
    # superficial slab has corners and nearly straight sides. With 0.2 here and 0.045 mm above
    # it was nearly an ellipse in some eyes, and readers, AI vision models, held a picture the
    # less real the nearer it was to one (docs/validation.md, section 7.9). It was 0.55 for
    # that; beside saved scans they preferred a rim that is less taut, strays by more and has
    # more gaps (S3)
    side_tree_rim_taut=0.15,
    # mm: and strays by this (S3; 0.006 before)
    side_tree_rim_wavy=0.016,
    # capillary lumens, times lumen_base: the terminal ring, in the place of ring_lumen. With
    # 1.05 too few lines were seen along the dark middle (docs/validation.md, section 7.12)
    side_tree_ring_lumen=1.25,
    # mm: the line at which the vessels arrive lies so far outside the declared outline. A
    # taut rim lies inside that line, so this sets the size of the dark middle as well: 0.36
    # mm^2 in the mean of nine pictures of the model, 0.35 of four published ones
    side_tree_ring_farther=0.035,
    # share of the terminal ring that has no capillary, in stretches of about 0.1 mm away
    # from the vessels that arrive (S3; 0.03 before)
    side_tree_ring_broken=0.1,
    # --- the superficial bed in lines between side trees ----------------------------------
    # mm: a cell of the lattice on which lines are found
    line_cell=0.005,
    # the distance between lines, times the mm of vessel per mm^2 that the bed is asked for:
    # with less than 1 the bed holds more than the layer model asks of it (S1; 1.01 before)
    line_amount=0.75,
    # mm: the least and the greatest distance between lines
    line_between=(0.024, 0.2),
    # standard deviation of the logarithm of the distance from place to place (S1; 0.125
    # before), and mm: the wavelengths of that
    line_uneven=0.0,
    line_uneven_lengths=(0.368, 0.84),
    # mm: the distance between lines at the edge of the avascular zone, whatever is asked
    # for there,
    line_edge_between=0.09,
    # and mm outside the edge over which it goes over to that of the bed, and over which
    # line_steer_edge fades
    line_edge_between_mm=0.174,
    # share, of 0.35 of that distance, by which the lines lie closer on the sides of the
    # edge that they do not follow
    line_edge_sides=1.0,
    # relative: how sharply the lines keep to their distance (S1; 0.379 before)
    line_distance_sd=0.1,
    # standard deviations of the filtered noise above which it is a ridge, whose middle is a
    # line
    line_level=0.22,
    # degrees: how sharply a filter keeps to its direction, and so many over half a turn
    line_direction_sd_deg=31.1,
    line_directions=16,
    # how closely a line keeps to the direction of its place, standard deviation of the
    # logarithm of that from place to place, and mm: the wavelengths of that
    line_steer=6.4,
    line_steer_uneven=0.088,
    line_steer_lengths=(0.50, 1.20),
    # relative: by so much more closely at a wall, and mm beyond the wall over which that
    # fades
    line_steer_wall=1.19,
    line_steer_wall_mm=0.06,
    # how closely at the edge of the avascular zone
    line_steer_edge=8.0,
    # mm: a vessel that is farther away than this says nothing of the direction of a line,
    line_sight=0.622,
    # capillary lumens: and neither does one that is thinner than this (S4; 3.3 before)
    line_way_lumen=1.5,
    # a line leaves a wall at a slant towards the tip of its vessel: the part along the
    # vessel over the part away from it, and mm beyond the wall over which the slant fades
    # (S4; 1.31 and 0.0788 before)
    line_lean=1.8,
    line_lean_mm=0.12,
    # mm over which the directions are smoothed between the vessels
    line_smooth=0.053,
    # degrees: standard deviation by which the directions stray over a long way and over a
    # short one, and mm: the wavelengths of the two
    line_wander_deg=4.1,
    line_wander_lengths=(0.25, 0.60),
    line_wiggle_deg=7.3,
    line_wiggle_lengths=(0.106, 0.234),
    # mm outside the edge of the avascular zone within which lines run along it
    line_edge_mm=0.133,
    # they do so on some sides: their share of a side is the first number (S1; 0.75 before)
    # plus the second times a noise of the tissue, held between 0 and 1, and mm: the
    # wavelengths of that
    line_edge_level=0.6,
    line_edge_contrast=0.5,
    line_edge_lengths=(0.35, 0.80),
    # weight of the direction round the zone farther out, and mm over which it fades. The fine
    # lines of four published pictures of the superficial slab run round the fovea out to the
    # corners, and across from the larger vessels as well. Where both are asked at once, of
    # the lines that lie more than 0.5 mm outside the dark middle and 70 to 260 um from the
    # nearest vessel that is 1.75 times as bright as the mean, the mean of cos 2a is 0.05 to
    # 0.07 with a the angle from the circle about the fovea, and 0.03 to 0.06 with a that from
    # the way across. With 1.24, the number before (S1), it was 0.03 to 0.06 and 0.02 to 0.05
    # in nine pictures of the model (docs/validation.md, section 7.9). With a weight of 1.5
    # that faded over 2 mm, and directions that strayed by 26 and 20 degrees, few lines ran
    # across: 0.02
    line_around=0.9,
    line_around_mm=0.98,
    # share of their straying, over the long way and over the short one, that the directions
    # do without at the edge of the avascular zone, and mm outside it over which it comes
    # back. In published pictures of the superficial slab two to four long threads run side by
    # side along the rim of the dark middle: of the length of the fine lines within 0.2 mm of
    # it 0.62 to 0.64 lies within 30 degrees of the rim (S1; 0.9 before)
    line_edge_calm=0.6,
    line_edge_calm_mm=0.3,
    # mm beyond the wall of an artery and of a vein: there a line is cut and stands on the
    # vessel,
    line_beyond_artery=0.0185,
    line_beyond_vein=0.0116,
    # standard deviation of the logarithm of that strip from place to place, and mm: the
    # wavelengths of that
    line_beyond_uneven=0.588,
    line_beyond_lengths=(0.40, 0.90),
    # lumens of that vessel: but no farther than this from its wall
    line_beyond_lumens=1.0,
    # share of the lines between two junctions that are left out, and mm: none that is longer
    # than this; 0: whatever their length
    line_left_out=0.00348,
    line_left_out_most=0.12,
    # mm: lines that are joined to each other and are together shorter than this go
    line_shortest=0.03,
    # mm: an end in the open goes on to a line ahead that is this near, with this chance
    line_join_mm=0.045,
    line_join_share=0.908,
    # mm of lines that stand on arteries alone or on veins alone to one that leaves the
    # plane for the intermediate bed; 0: none does
    line_dive_every=0.35,
    # mm: where no such bed is, they are tied to another vessel or line that is this near;
    # 0: they are not
    line_rung_mm=0.0545,
    # share of its length by which such a tie counts as longer where it is square to the line
    # on which it stands, and as much again where it is to the line at its other end; by the
    # first also the way of an end that goes on there
    line_rung_aside=2.5,
    # mm: from the end of a side tree a capillary goes on to a line, or to a vessel of another
    # type, that lies ahead of it within this; 0: none does
    line_tip_mm=0.09,
    # share of its length by which such a capillary counts as longer where it is square to
    # the branch
    line_tip_aside=2.0,
    # share of the distance of the lines: a round gap between them whose radius is above this
    # is crossed by a fine capillary; 0: none is (S2; 0.55 before)
    line_gap=1.3,
    # mm: and one whose radius is above this and above the same share of the distance that the
    # lines would have if the branches brought nothing of what is asked: beside a crowd of
    # branches they lie far apart. This length is the greater of the two where the layer model
    # asks for 34.8 mm per mm^2 and more, as it does of the whole bed in 5 of 400 eyes; 0: the
    # share alone counts
    line_gap_most=0.028,
    # mm outside the edge of the avascular zone: nearer to it a gap stays open, for the dark
    # between the lines about the zone belongs to its look,
    line_gap_outside=0.35,
    # mm: unless its radius is above this; 0: every one stays open there. With 0.038 pictures
    # of twelve eyes held 15.3 mm of lines per mm^2 at 0.06 to 0.15 mm from the dark middle, with
    # 0.055 14.0 and with 0.075 no fewer; the 73 saved scans named at line_edge_lumen hold 11.5
    # in the median. That was read before the steps S1 to S4
    line_gap_edge=0.055,
    # mm: standard deviation of the bow and of the swing of such a capillary
    line_gap_bow=0.004,
    # capillary lumens: such a capillary (S2; 0.7 before), and the standard deviation of the
    # logarithm of that
    line_gap_lumen=1.0,
    line_gap_lumen_sd=0.25,
    # rounds that draw a line towards the middle of its neighbours, and the share of that way
    # in a round
    line_ease_rounds=30,
    line_ease=0.2,
    # mm: two pieces of a line that are together no longer than this become one
    line_piece=0.0125,
    # capillary lumens: a line in the open (S1; 0.76 before)
    line_lumen=0.9,
    # relative: a line is wider by this where it stands on a vessel, and mm beyond the wall
    # over which that fades. Of the length of the fine lines that are 1.4 times as bright as
    # the mean and more, 0.27 to 0.31 hangs on a larger vessel in four published pictures and
    # 0.30 in the mean of nine of the model before the steps S1 to S4 (docs/validation.md,
    # 7.9); with 0.08 over 0.055 mm, and fewer side trees, it was 0.25 on the eyes of before
    line_foot=0.425,
    line_foot_mm=0.074,
    # relative: and by this at the edge of the avascular zone, and mm over which that fades.
    # Few branches lie there. With 0.25 the lines beside the dark middle were as many as
    # farther out and too thin to be seen: a picture looked empty there, which 73 saved scans
    # of eyes without a disease of the macula do not (docs/validation.md, section 7.12). S1;
    # 0.65 before, with thinner lines everywhere
    line_edge_lumen=0.5,
    line_edge_lumen_mm=0.5,
    # standard deviation of the logarithm of the factor by which the lumens of the lines stray
    # (S3; 0.085 before)
    line_lumen_sd=0.22,
    # mm along a line: the strands of a line, its stretches from junction to junction, share
    # that factor with those before and behind them, by the less the farther off: at this
    # distance by 0.37; 0: every strand has its own. A device of the drawing, chosen because
    # the threads of published pictures keep their brightness from junction to junction
    line_lumen_along=0.14,
    # share of its lumen that a strand has which stands on another line at both ends, a tie
    line_lumen_tie=0.85,
    # what that factor is held within, before a tie is made thinner
    line_lumen_held=(0.6, 1.7),
    # mm beyond the wall over which a line comes from the depth of the vessel to that of the
    # bed
    line_sink=0.05,
    # share of the waviness of the tissue that a node of a line takes, in the two deeper beds
    # as well (S1; 0.21 before)
    line_waviness=0.4,
    # standard deviation of the logarithm of the lumens of the superficial bed from place to
    # place, its lines and its ring among them, and mm: the wavelengths of that. Smoothed over
    # 0.2 and 0.3 mm the net between the larger vessels of four published pictures of the
    # superficial slab goes up and down over the field by 0.070 and 0.057 of its mean grey; it
    # did so by 0.041 and 0.029 in pictures of a model with even lumens (S1; 0.12 before)
    superficial_patch_sd=0.06,
    superficial_patch_lengths=(0.8, 2.0),
    # --- the intermediate and the deep bed in lines ----------------------------------------
    # A number of the lines of the deep bed is deep_line_*, and where there is none of that
    # name it is the line_* of the superficial bed. A number of the lines of the intermediate
    # bed is middle_line_*, and else that of the deep bed. They mean what line_* mean.
    #
    # the intermediate bed: the distance between lines, times the mm of vessel per mm^2 that
    # the bed is asked for: with more than 1 it holds less than the layer model asks of it. A
    # choice for the pictures, in which much of this bed lay as a haze behind the deep one, and
    # no measurement of the bed (D1; 0.95 before)
    middle_line_amount=1.8,
    # share of its inner edge along which lines run
    middle_line_edge_level=0.2,
    # the slant at which a line leaves the point at which the bed is fed or drained
    middle_line_lean=1.0,
    # mm of lines that stand on arteries alone or on veins alone to one that leaves the plane
    # for the deep bed; 0: none does. A net of this bed runs on beyond the box of a field, and
    # a field cannot say on what it stands out there
    middle_line_dive_every=0.0,
    # no fine capillary crosses a gap of this bed
    middle_line_gap=0.0,
    # capillary lumens: a line of this bed in the open. It is hardly wider at a vessel and no
    # wider at the inner edge, so that most of the bed is thinner than the superficial one and
    # shows more faintly in a picture of the deep slab; it is no measurement of its capillaries
    middle_line_lumen=0.80,
    # um: the bed goes up and down about its depth by this (standard deviation), so that a slab
    # that begins at the deep bed holds it here and there, as a second net behind the first
    middle_level_um=12.0,
    # mm: the wavelengths of that
    middle_level_lengths=(0.2, 0.5),
    # standard deviation of the logarithm of the lumens of its lines from place to place, mm:
    # the wavelengths of that, and the least and the most times that it makes a lumen what it
    # was. A deep slab that begins at the deep bed holds little of this one, and what it shows
    # does not ask for more than this
    middle_patch_sd=0.1,
    middle_patch_lengths=(0.4, 1.6),
    middle_patch_lumens=(0.22, 1.5),
    # mm: its lines begin so far outside its inner edge. The bed reaches farther in than the
    # deep one, and what a deep slab holds of it there would lie in short pieces inside the
    # rim of the dark middle, of which published pictures have few
    middle_edge_farther=0.13,
    # the lines of the deep bed, and those of the intermediate one where it has no number of its
    # own above. Where the deep bed drains on ways (downhill_*, below), as it does wherever a
    # branch of a crown lies within their reach, its lines take their course from these. Then
    # deep_line_level, _steer_wall and _steer_uneven say nothing of it, and _way_lumen, _sight,
    # _lean, _smooth, _around and _around_mm only where no foot holds its lines (downhill_free;
    # nowhere with 0). All are read for the intermediate bed, but for _lean, of which that bed
    # has a number of its own, and for the deep one with a downhill_from_mm2 of 0.
    #
    # the distance between lines, times the mm of vessel per mm^2 that the bed is asked for,
    # and standard deviation of its logarithm from place to place. For the deep bed that is the
    # distance in the noise by which its ways go, and from which its gaps are measured; how far
    # its lines lie apart follows from downhill_from_mm2 as well (D2; 0.92 before)
    deep_line_amount=0.9,
    deep_line_uneven=0.12,
    # mm: the distance between lines at the inner edge of the bed, and mm outside the edge
    # over which it goes over to that of the bed
    deep_line_edge_between=0.12,
    deep_line_edge_between_mm=0.6,
    # relative: how sharply the lines keep to their distance, and standard deviations of the
    # filtered noise above which it is a ridge
    deep_line_distance_sd=0.33,
    deep_line_level=0.376,
    # how closely a line keeps to the direction of its place, and relative: by so much more
    # closely at a wall
    deep_line_steer=4.0,
    deep_line_steer_wall=1.93,
    # standard deviation of the logarithm of that from place to place. Like the numbers of the
    # way round the fovea and of the foot below, it stands here so that the two deeper beds
    # keep the number with which they were set and do not take that of the superficial bed
    deep_line_steer_uneven=0.586,
    # capillary lumens: a crown that is thinner says nothing of the direction of a line, and
    # mm: neither does one that is farther away
    deep_line_way_lumen=0.7,
    deep_line_sight=0.9,
    # the slant at which a line leaves a branch of a crown
    deep_line_lean=1.16,
    # mm over which the directions are smoothed between the crowns
    deep_line_smooth=0.113,
    # degrees: standard deviation by which the directions stray over a long way, mm: the
    # wavelengths of that, and degrees: the same over a short way. The first was 26 before:
    # readers, AI vision models, put pictures of the deep bed with 14 before those with 26 in
    # 38 of 48 orders (docs/validation.md, 7.9), for a vessel then runs straighter to where the
    # bed drains. The last was 3 (D1)
    deep_line_wander_deg=14.0,
    deep_line_wander_lengths=(0.15, 0.45),
    deep_line_wiggle_deg=9.0,
    # share of the inner edge along which lines run, where beside the rest of it they lie closer
    # (the ways turn along all of the edge, so of the lines of the deep bed that a foot holds it
    # says the second alone), and weight of the direction round the fovea farther out
    deep_line_edge_level=0.4,
    # share of their straying that the directions do without at the inner edge of the bed; it
    # stands here so that the two deeper beds do not take that of the superficial bed
    deep_line_edge_calm=0.0,
    deep_line_around=0.6,
    # mm outside the edge over which that weight fades; the superficial bed has another
    deep_line_around_mm=2.0,
    # share of the lines between two junctions that are left out, whatever their length (D2;
    # 0.05 before)
    deep_line_left_out=0.0,
    deep_line_left_out_most=0.0,
    # share of the distance of the lines: from this radius on a gap is crossed by a fine
    # capillary
    deep_line_gap=0.75,
    # mm: it is measured by that share alone; mm outside the inner edge: nearer to it a gap
    # stays open unless its radius (mm) is above the next, so that the dark between the vessels
    # along the edge is no mesh; and capillary lumens: its capillary is finer than one of the
    # superficial bed. They stand here so that the two deeper beds do not take those of the
    # superficial bed
    deep_line_gap_most=0.0,
    deep_line_gap_outside=0.35,
    deep_line_gap_edge=0.06,
    deep_line_gap_lumen=0.52,
    # mm: an end in the open goes on to a line ahead that is this near, with this chance (D2;
    # 0.3 before); and where no bed lies below, which is so of the deep bed everywhere, every
    # end goes on to a line that is as near as the last, also to one that lies a little aside
    # (D4; 0 before, for which none did)
    deep_line_join_mm=0.0476,
    deep_line_join_share=0.1,
    deep_line_rung_mm=0.06,
    # mm: a capillary goes on this far at the most from the end of a branch of a crown, from
    # an arrival and from the place of a pathway
    deep_line_tip_mm=0.0877,
    # relative: a line is wider by this at the inner edge, or narrower where it is below 0,
    # and mm over which that fades. Four published pictures of the deep slab have, in the
    # mean, 0.66, 0.81, 0.87 and 0.92 of the brightness that they have farther out 0 to 0.06,
    # to 0.12, to 0.2 and to 0.3 mm outside the rim of the dark middle. Those of a slab whose
    # upper bound cuts the bed there fade so by themselves, those of one that holds the bed do
    # not (D1; 0 before)
    deep_line_edge_lumen=-0.4,
    deep_line_edge_lumen_mm=0.2,
    # capillary lumens: a line in the open, before what follows makes it wider or thinner: its
    # own factor (the four numbers below), that of the place, that of the inner edge, that of
    # what drains through it and that of its way. A picture whose lines all are as bright as the
    # next was taken for a simulated one by readers, AI vision models, in 89 of 96 cases (D2;
    # 0.80 before)
    deep_line_lumen=0.9,
    # standard deviation of the logarithm of the factor by which the lumens of the lines stray
    # (D2; 0.25 before)
    deep_line_lumen_sd=0.2,
    # mm along a line over which its strands share that factor, and share of its lumen that a
    # tie has: in a picture a line that keeps its lumen, with thinner ties, keeps its
    # direction farther along itself, as those of published pictures do. They stand here so
    # that the two deeper beds do not take those of the superficial bed
    deep_line_lumen_along=0.3,
    deep_line_lumen_tie=0.7,
    # relative: so much wider a line is where it stands on a vessel, and mm beyond the wall
    # over which that fades; the superficial bed has others
    deep_line_foot=0.0816,
    deep_line_foot_mm=0.055,
    # what the factor of the strands is held within
    deep_line_lumen_held=(0.45, 1.8),
    # mm: the lines of the deep bed begin so far outside its inner edge, by the second farther
    # along the horizontal through the fovea, which falls to none on the vertical with the
    # square of the cosine between, more or less by the third (standard deviation), and the
    # wavelengths of that. The dark middle of the deep slab is 1.46 to 1.78 mm wide and 1.13
    # to 1.38 mm high in four published pictures; 1.01 and 0.82 mm of 30 eyes (Hussain 2016).
    # The last two were 0.055 and (0.35, 1.19) before (D3)
    deep_edge_farther=0.0,
    deep_edge_wide=0.13,
    deep_edge_rough=0.1,
    deep_edge_lengths=(0.25, 0.9),
    # mm outside that edge of the lines: nearer to it neither the foot of a collecting venule
    # nor the landing of an arteriole lies, though capillaries of the bed above arrive there,
    # and nearer than the second no branch of a crown stands. In the dark middle of published
    # pictures no star of vessels lies at its rim, and what runs there runs along it
    deep_points_from_edge_mm=0.15,
    deep_crowns_from_edge_mm=0.06,
    # standard deviation of the logarithm of the lumens of the deep bed from place to place,
    # its crowns among them, and mm: the wavelengths of that
    deep_patch_sd=0.18,
    deep_patch_lengths=(0.3, 0.9),
    # relative: the vessels of the deep bed, its crowns among them, are wider by this at the
    # inner edge of the lines, and mm over which that fades as a bell; 0: they are not. In four
    # published pictures of the deep slab the bright lines stand near the dark middle: the
    # stretches 120 to 250, 250 to 450, 450 to 700, 700 to 1,000 and 1,000 to 1,500 um outside
    # its rim have 1.19, 1.20, 1.05, 0.85 and 0.73 times their share of the brightest tenth of
    # all lines, in the mean, and this was 0.35 for that. In saved scans the lines are dimmest
    # at the rim (docs/validation.md, section 7.12), and it was taken out (D1)
    deep_rim_wider=0.0,
    deep_rim_wider_mm=0.8,
    # standard deviation of the logarithm of a factor that makes a vessel of the deep and of the
    # intermediate bed wider and narrower along its way, for every strand between two junctions
    # its own, and mm: the wavelengths of that. A device of the drawing: with one lumen from
    # junction to junction every bright vessel of a picture stayed bright for long. Of the lines
    # 1.2 times as bright as the picture is in the mean, 0.45 to 0.49 of the length lay in
    # connected pieces of more than 0.6 mm in four published pictures, 0.50 to 0.60 in nine of
    # the model without this and 0.42 to 0.58 with 0.30. That was read while the lines of the
    # deep bed were no ways yet (downhill_*, below), and not again since (D2; 0.30 before)
    deep_sway_sd=0.2,
    deep_sway_lengths=(0.12, 0.40),
    # um: no vessel of the two deeper beds, those of the crowns among them, is thinner or wider
    # than this, whatever the factors above and that of what drains through it come to. Chosen,
    # so that these beds hold capillaries and no wide vessels: the factors alone would make some
    # of them 0.5 and 41 um wide. The first was 3 um before: readers, AI vision models, put
    # pictures of the deep bed with 4.5 um in its place before those with 3 in 43 of 48 orders,
    # and those with 6 um before those with 4.5 in 38 of 48 (docs/validation.md, 7.9), for the
    # fine vessels of the outer field broke into dots. It was 6 before D2, which has more lines
    deep_held_um=(5.5, 12.0),
    # --- the drainage of the deep bed -------------------------------------------------------
    # A vessel of the deep bed is the wider the more of the bed drains through it on the way
    # to the foot of a collecting venule: the length of bed (mm) over the second number, to
    # the power of the first, held between the two of the third, times the lumen that the
    # line or the crown gives it. A power of 0 leaves every lumen as it is. So what gathers at a
    # foot is a small tree, with a stem and with branches that come in one after another.
    # Readers of pictures without this, AI vision models, had seen stars of equal spokes and
    # lines of one brightness everywhere. The numbers were chosen by pictures; no lumens of a
    # retina were measured for them
    deep_drain_power=0.18,
    deep_drain_unit=0.1,
    deep_drain_held=(0.55, 1.9),
    # --- the ways of the deep bed: how its lines run to the feet ------------------------------
    # From every cell of the lattice of the lines a way runs downhill to the foot of a
    # collecting venule, by the crown of that foot, and two ways that meet are one from there
    # on; a line is a way on which enough of the bed drains. So fine vessels join one after
    # another and gather like the twigs of a small tree, where the ridges of a noise pass and
    # cross each other like the threads of a web. The numbers were chosen by readers, AI vision
    # models, who ordered versions of the same eyes by their likeness to four published pictures
    # (docs/validation.md, 7.9). None was measured on a retina.
    #
    # mm^2: a line begins where so much of the bed drains through one cell; with 0 no line is
    # such a way, and each is the middle of a ridge
    downhill_from_mm2=0.0016,
    # a mm along a branch of a crown costs so much of one beside it: a way meets a branch at
    # the angle whose cosine this is
    downhill_road=0.7,
    # mm: what lies farther from every branch drains nowhere, and its lines are ridges
    downhill_reach=0.9,
    # mm: so much more costs a crown whose branches together are no longer than the first of
    # the two mm below it, and nothing more one from the second on: so a strong crown takes
    # more of the bed than a weak one beside it
    downhill_weak=0.3,
    downhill_weak_mm=(0.3, 1.2),
    # mm: the width of the bell in which the ways turn along the inner edge of the bed
    downhill_edge_mm=0.16,
    # a mm of a way that leads round the fovea costs so much of one that leads towards it: the
    # vessels of published pictures are drawn out round the dark middle; and so much at the
    # inner edge, going over to the first as a bell of so many mm outside it
    downhill_around=0.75,
    downhill_around_edge=0.45,
    downhill_around_edge_mm=0.25,
    # at the inner edge so many times downhill_from_mm2 has to come together for a line to
    # begin, the less the farther outside it, as a bell of so many mm: so the vessels there are
    # fewer and lie farther apart. A line that has begun goes on to the end of its way
    downhill_from_edge=2.5,
    downhill_from_edge_mm=0.30,
    # mm: the foot of a collecting venule holds the lines about it, so that they keep to the ways
    # that lead to it, over a length of its own between these two, more often near the first; and
    # mm over which it lets them go beyond that. These and the three below were set on scans of
    # six eyes drawn beside the 73 saved scans that are named at line_edge_lumen, by how far
    # lines point at the places where they gather, how they turn and how alike neighbours run
    downhill_hold_mm=(0.03, 0.30),
    downhill_hold_over_mm=0.10,
    # share with which a line that no foot holds takes the direction that it would have in a bed
    # without ways, in the sense that leads downhill; 0: every line keeps to its way from where
    # it begins, and all of them point at the feet. And degrees by which that direction strays
    # more than the lines do anyway (standard deviation), and mm: the wavelengths of that
    downhill_free=1.0,
    downhill_free_deg=35.0,
    downhill_free_lengths=(0.14, 0.45),
    # and the power of the cosine between that direction and the way downhill with which the
    # share falls where the two are square to each other: with a small one nearly none falls
    downhill_across=0.15,
    # mm: a way that has run less far as a line where it joins another, or where it ends, is
    # left out; 0: none is
    downhill_shortest_mm=0.0,
    # --- the deep bed of one eye beside that of another ---------------------------------------
    # 1: every eye has numbers of its own for its deep bed, each of the 24 entries of
    # DEEP_OF_AN_EYE at the one or at the other of its two values, by a hash of the eye; 0:
    # all eyes have those above. Read with side trees alone. With one pattern for all eyes
    # readers, AI vision models, knew the pictures of the deep slab by it (docs/validation.md,
    # 7.12). The two values of an entry are the ends of what was tried, no spread of retinas
    deep_eyes_differ=0,
    # --- the crowns of the deep bed: what gathers at the foot of a collecting venule --------
    # The numbers of the arms, of their length, of a trunk and of what is wider for the crown
    # that hangs on it are those of a crown of strength 1 (crown_unequal). A crown has each
    # times its own strength s, or the root of it, held as is said there: none of the bounds
    # here binds a weak or a strong one. A crown is a small tree: a trunk that goes out from the
    # foot and a few arms, most often on one side of it, that fork soon and often, and the ways
    # of the bed (above) run to them. How many arms there are, on how many sides they stand, how
    # long they are, how far they bend and how unequal the crowns are was chosen by readers, AI
    # vision models, who ordered versions of the same eyes by their likeness to four published
    # pictures of the deep slab (docs/validation.md, 7.9). Every crown has a trunk since they
    # wrote of stars of equal spokes where those pictures have small trees. A count that was no
    # target of that: the lines which cross a circle of 0.05, 0.11 and 0.2 mm about a gathering
    # place, of which docs/validation.md, 7.9, has the table.
    #
    # how many arms leave a foot, the least and the most at strength 1; times the root of s, by
    # 1.3 at the most, and never planned fewer than 3
    crown_arms=(2, 4),
    # share of the crowns that have their arms on one side of the foot alone
    crown_fans=0.9,
    # mm: the usual length of an arm at strength 1, times the root of s, by 1.4 at the most;
    # and standard deviation of its logarithm
    crown_long=0.16,
    crown_spread=0.35,
    # mm: no branch is longer, and none comes farther from its foot; the halo of a field is
    # not below three times this and crown_clear
    crown_longest=0.48,
    # mm: a branch that would be shorter is none
    crown_shortest=0.045,
    # standard deviation of the logarithm of the strength of a crown, a normal number that is
    # not held: a strong one has more and longer arms, and wider ones with crown_more above 0
    crown_unequal=0.8,
    # share of the crowns with a trunk, a vessel with arms at its side and at its end, and mm:
    # the least and the greatest length of one at strength 1; times s, by 1.5 at the most
    crown_trunks=1.0,
    crown_trunk=(0.12, 0.4),
    # mm that a crown keeps from that of another foot, and that a branch looks to keep from
    # other branches of its own: where no way does it takes the farthest that it finds, and it
    # ends below 0.8 of this. And mm from its beginning, as far as which a branch keeps
    # nothing but crosses none
    crown_clear=0.024,
    crown_free=0.05,
    # degrees: standard deviation of what a branch strays in a step of 0.01 mm, and of what it
    # bends to one side over 0.3 mm
    crown_wander_deg=10.0,
    crown_bend_deg=45.0,
    # share of the turn away from the foot that a branch makes in a step
    crown_outward=0.12,
    # a branch forks between these two shares of its length, by an angle (degrees) between
    # these two
    crown_fork=(0.12, 0.45),
    crown_fork_deg=(18.0, 34.0),
    # share of the branches beyond a fork that fork again
    crown_fork_again=0.85,
    # capillary lumens: no piece of a crown is grown wider, whatever the strength of the
    # crown; in a field four factors move the lumens of crowns and lines after that, and
    # deep_held_um holds what comes of them
    crown_widest=1.46,
    # capillary lumens: a branch at its end; and so much more at strength 1, times s, by 1.6
    # at the most, where so many mm of its crown or more hang on it, by this power of that
    # length: nothing, as what a branch and a trunk are wider for follows from what of the
    # whole bed drains through them (deep_drain_power)
    crown_lumen=0.77,
    crown_more=0.0,
    crown_more_mm=0.50,
    crown_more_power=0.60,
    # capillary lumens: a trunk, at the least; what is above 1 of it goes times s, by 1.4 at
    # the most
    crown_trunk_lumen=0.77,
    # capillary lumens: the collecting venule that goes up from a foot, in the place of v3
    crown_venule=2.08,
    # share of their lumens (a2, a3, v2 and crown_venule) that the vessels between the beds
    # have in a field with side trees
    pathway_lumen=0.6,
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

# With ``deep_eyes_differ`` 1: what of the deep bed is an eye's own. Every entry has parameters
# with two values each, and an eye has the first of all of them or the second. A field builds its
# drawn vessels, its side trees and the two beds above with the parameters that it was given, and
# what comes after with these in their place; one that was given another value than its default
# keeps it. A new entry goes to the end: which value an eye has follows from the place here.
# No bed of a retina was measured for these values.
DEEP_OF_AN_EYE: tuple[dict[str, tuple[Any, Any]], ...] = (
    {"downhill_hold_mm": ((0.03, 0.1), (0.03, 0.28))},
    {"downhill_free_deg": (15.0, 35.0)},
    {"downhill_free_lengths": ((0.1, 0.32), (0.2, 0.63))},
    {"deep_line_around": (0.6, 1.3), "deep_line_around_mm": (2.0, 1.4)},
    {"deep_line_rung_mm": (0.06, 0.12)},
    {"deep_edge_farther": (0.0, -0.06), "deep_edge_wide": (0.13, 0.08)},
    {"deep_line_uneven": (0.1, 0.4)},
    {"downhill_shortest_mm": (0.02, 0.1), "line_shortest": (0.03, 0.07)},
    {"downhill_from_mm2": (0.0018, 0.0009)},
    {"deep_line_amount": (0.8, 1.0)},
    {"deep_line_lumen": (0.8, 1.0)},
    {"deep_line_lumen_sd": (0.1, 0.35)},
    {"deep_line_gap": (0.55, 0.95)},
    {"deep_line_distance_sd": (0.2, 0.46)},
    {"deep_line_smooth": (0.085, 0.141)},
    {"deep_line_steer": (2.5, 5.5)},
    {"deep_line_wander_deg": (8.0, 20.0)},
    {"deep_line_wiggle_deg": (5.0, 13.0)},
    {
        "crown_long": (0.12, 0.2),
        "crown_longest": (0.38, 0.5),
        "crown_trunk": ((0.09, 0.3), (0.15, 0.5)),
    },
    {"deep_held_um": ((4.7, 12.0), (6.3, 12.0))},
    {"deep_drain_power": (0.08, 0.28)},
    {"line_ease_rounds": (15, 50)},
    {"downhill_weak": (0.1, 0.6)},
    {"downhill_hold_over_mm": (0.05, 0.12)},
    {"downhill_across": (0.02, 0.02)},
)

# The switches: whole numbers that are 0 or 1 and nothing else.
_SWITCHES = ("dive", "stems", "side_trees", "deep_eyes_differ")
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


def of_the_deep_bed(params: dict[str, Any], second: Sequence[bool]) -> dict[str, Any]:
    """The parameters with which the deep bed of an eye is built: ``params``, which are in force,
    with the first or, where ``second`` says so, the second value of every entry of
    ``DEEP_OF_AN_EYE`` for each parameter that stands at its default."""
    own = {
        name: values[int(bool(takes_the_second))]
        for entry, takes_the_second in zip(DEEP_OF_AN_EYE, second, strict=True)
        for name, values in entry.items()
        if params[name] == PARAMS[name]
    }
    return {**params, **own}
