"""Growth engine: a capillary plexus that spreads over the retina and is remodelled by flow.

The retina of the model is a sheet of tissue sites, irregularly spaced and joined to
their neighbours by the edges of a Delaunay mesh. An edge is a channel that the
primitive capillary plexus can occupy. Development is the spread of that plexus from
the optic disc and, behind its front, the selection by flow of the channels that become
arterioles and venules. Its stages, in the order in which this module has them:

**The eye** (:func:`anatomy`). A seed stands for one eye: where its optic disc lies and
how large it is, the cup of its nerve head and the plan of the vessels on it, the
outline of its foveal avascular zone, the extent of the region around the macula that
is vascularised late, the foveal core at the centre of that region and the watershed of
each vascular system temporal to the fovea. An eye also has traits of its own, drawn
from fixed distributions: how wide its vessels are, how wide its veins are for its
arteries, how much its macula asks for and how far from the disc its trunks run as
couples.

**The tissue** (:func:`build_plexus`). The sites are closest where the inner retina
asks most of its vessels, in the macula, and along the temporal raphe, where the last
branches of the superior and the inferior vessels meet. They are far apart in the
periphery that no fundus photograph shows, and there is none in the foveal avascular
zone. Every site stands for the oxygen demand of a patch of retina. The retina thins
towards the periphery and nasal of the disc, and its demand per area falls with it;
the nerve head is tissue too and has a demand of its own. The channels are not all
alike: the vessels follow the template that the nerve fibres and the astrocytes along
them have laid before, so a channel along that template conducts better than one
across it (:func:`_direction_field`). The fibres leave the disc radially, all round it
and far into the nasal retina, and round the fovea everything converges on it.

**The nerve head** (:func:`_nerve_head_plan`, :func:`_nerve_head_vessels`). The nerve
head has a cup, the pale pit temporal of its centre, and the central artery and the
central vein surface side by side on the nasal wall of that cup. From there each
system sends a temporal and a nasal main branch to the rim of the disc above and below:
separate from the start, or as one stem that divides on the disc, or as one vessel that
divides only in the retina, differently at either pole and in every eye. An artery and
a vein share an exit, so they leave the disc together. Side branches, thin vessels
towards the macula and towards the nasal retina and fine twigs reach the rest of the
rim. The main branches go round the cup; a thin vessel towards the macula may cross it.
These vessels are there before the retinal plexus and they conduct well from the start,
the main branches unequally: that is why the trunks of an eye differ in caliber. Their
channels carry the demand of the nerve head from the first moment. Everything in the
retina is grown, and so are the calibers: which of the planned vessels becomes a trunk
and which stays a capillary path is decided by the flow that the retina sends through
it.

**The spread of the plexus** (:func:`_colonise`). An unvascularised site next to
perfused ones is entered at a rate that is the product of two things. The competence of
the tissue says how readily it admits vessels: it is low on the nerve head and beside
the disc on its nasal and temporal side, so that the plexus leaves the disc at its poles
first, and low in the late field around the macula, which stays nearly closed until the
plexus has grown round it, as the arcades do. The innermost part of that field, the
foveal core, is closed until it is encircled and then matures towards the fovea, here
sooner and there later. The supply says how well the front is fed: a site is entered
the faster the more flow the channel that would feed it carries, so that the front runs
ahead along the trunks and lags where it is fed through capillaries.

**Supply and drainage** (:func:`_attach`, :func:`_remodel`). Arterial supply and
venous drainage are routed through the plexus as two trees. Every site keeps, for each
system, the one channel through which it is perfused, which is the limit of
conductances that adapt to flow until one of them has taken all of it. A new site takes
the channel with the least pressure drop from the root. While it is young it selects
again from the pressures that its neighbours feel. The conductance of a channel follows
the flow it carries, so the pressure gradient is shallow along channels with much flow,
which makes them the way of choice for still more: the flow sorts itself into trunks,
branches and twigs. Selection ends with age: some time after the plexus entered its
site a channel is consolidated, sooner if it carries much flow, and stays. In the
foveal core that age varies from place to place, so the end branches of the macula are
unequal.

**Artery and vein** (:func:`_avoidance`, :func:`_couple_lanes`). The two systems shape
each other in three ways. At the small scale they avoid each other, so that arterioles
and venules alternate: a channel that touches a vessel of the other system has a higher
resistance and one that runs along it a prohibitive one. Next to the disc the opposite
holds for trunks: a channel in the lane beside a trunk of the other system has a lower
resistance, so that the first arterioles and venules run as couples, for a distance
that differs between eyes. And each system has a watershed of its own temporal to the
fovea, displaced to one side of the horizontal meridian (the arteries to one side, the
veins to the other) and undulating: a channel across it resists flow the more it is
asked to carry, so that capillaries cross and vessels do not. The end twigs of the two
systems therefore overlap on the meridian instead of leaving a vessel-free stripe along
it.

**The end** (:func:`_finish`). Development is complete when no tissue is left to enter
and remodelling has gone on for a while after the last site was reached. A venous vessel
that then lies in the same plexus edge as an arterial vessel leaves it if it can; one
that cannot stays, and the state counts it.

    state = init_state(seed)          # the eye, its tissue and the vessels of its nerve head
    while step(state):                # one developmental time step per call
        pass
    # state["trees"][ARTERY | VEIN] hold parent pointers and flows on the tissue sites

Lengths are in millimetres and flows in mm^2 of tissue supplied: the demand downstream
of a channel, one unit being the demand of 1 mm^2 of mid-peripheral retina. The clock of
development is the advance of a fully supplied front in fully competent tissue, ``dt``
mm per step, which ``front_speed_mm_per_day`` turns into days: one day per step at the
defaults. :mod:`~vivarium_eye_vessels.retina.geometry` turns a state into the node table
of drawable vessels.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay, cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, check_lengths

OTHER = {ARTERY: VEIN, VEIN: ARTERY}

# Area of the cell of a triangular lattice of unit spacing.
LATTICE_CELL = 0.8660254
# Random variation, between eyes and from place to place in one, is a normal variate
# cut off at this many standard deviations.
VARIATION_LIMIT = 2.0
# The planned vessels of the nerve head end this far from its centre, in disc radii.
RIM = 0.97
# A vessel of the plan that leaves from where its central vessel surfaces starts at a
# site of its system within this distance of the root, in mm.
ROOT_REACH = 0.22
# A vessel of the plan that leaves the nearest vessel of its system starts within this
# distance of the centre of the disc, in disc radii.
INNER_DISC = 0.7
# Sites, the nearest to its target first, from which a vessel of the plan may start.
STARTING_SITES = 6
# A vessel of the plan has arrived if it ends within this distance of its target, in
# disc radii.
ARRIVED = 0.25
# The plexus exists from the start within this distance of the place where the central
# vessels surface, in mm.
ROOT_PLEXUS = 0.25
# The vessels of the nerve head are laid in this order: the main branches of both
# systems, then their side branches and the thin vessels, then the fine twigs.
LAYING_ORDER = (
    ("stem", "trunk"),
    ("side", "papillomacular", "nasal", "cilioretinal"),
    ("fine",),
)
# Kinds of planned vessel that may run through the cup.
THROUGH_THE_CUP = ("papillomacular", "cilioretinal")
# The outline of the avascular zone has a second harmonic, its elongation, and these.
FAZ_LOBE_ORDERS = (3, 4)
# The radial template of the nerve fibres nasal of the disc reaches its full effect
# this far outside the rim of the disc, in mm.
FIBRE_ONSET = 0.5
# Wavelengths in mm of the three undulations of a watershed line.
WATERSHED_WAVELENGTHS = (1.7, 2.9, 4.6)
# Rounds of attachment per system and step: sites that the plexus entered in this step
# and whose neighbours were perfused only in the round before.
ATTACH_ROUNDS = 4
# Steps after which a late field or a core whose rim the plexus cannot complete is
# opened all the same, once nothing else is left to grow.
PATIENCE_STEPS = 20
# Closing development: rounds in which venous vessels leave the plexus edges they share
# with arterial vessels, and the resistance that drives them out.
UNSHARING_ROUNDS = 12
UNSHARING_PENALTY = 1e4
# Parameters that are lists of any length, none included; every other list has as many
# values as its default.
ANY_LENGTH = ("carry_levels", "refine_carry")

PARAMS: dict[str, Any] = dict(
    # --- the tissue sites ---------------------------------------------------------------
    # mm: spacing of the tissue sites in the imaged region. Every site there stands for
    # the demand of LATTICE_CELL * h * h mm^2 of mid-peripheral retina.
    h=0.20,
    # mm: spacing at the centre of the macula, the mean over eyes; a denser mesh is more
    # demand per area
    h_macula=0.118,
    # mm: between-eye standard deviation of that spacing
    h_macula_sd=0.005,
    # semi-axes of the late field: the spacing rises from h_macula to h between these two
    # elliptical radii about the centre of the densely meshed zone
    macula_dense_rho=(0.25, 1.35),
    # mm: that zone is centred this far temporal of the centre of the late field
    macula_dense_shift=0.5,
    # mm: spacing in a strip along the horizontal meridian from 1 mm temporal of the fovea
    # outwards, the temporal raphe, where the end branches of both systems meet
    h_raphe=0.17,
    # mm: width of that strip; the spacing returns to h over as much again on either side
    raphe_band=0.5,
    # mm: spacing in the far periphery, which no fundus photograph shows
    h_coarse=0.60,
    # mm: spacing on the nerve head, fine enough for the vessels of its plan
    h_disc=0.10,
    # count: rounds of mutual repulsion that space the randomly thrown sites evenly
    relax_iters=12,
    # relative: standard deviation of the logarithm of the hydraulic resistance per unit
    # length of a plexus edge, the irregularity of the primitive plexus
    edge_noise=0.35,
    # mm: semi-axes (horizontal, vertical) of the finely meshed ellipse about the fovea
    fine_axes=(11.2, 8.8),
    # mm: centre of the simulated retina
    retina_center=(0.8, 0.0),
    # mm: radius of the simulated retina
    retina_radius=16.0,
    # --- the demand of the tissue (1 per area in the mid-periphery) ----------------------
    # relative: demand per area of the far periphery
    periphery_demand=0.55,
    # mm from the fovea: the retina thins towards the periphery, and its demand per area
    # falls from 1 to periphery_demand between these two eccentricities
    demand_fall=(7.0, 10.0),
    # (mm, mm, relative): nasal of the disc the demand per area falls by the third number,
    # a share of itself, between the first two distances nasal of the centre of the disc
    nasal_fall=(2.2, 4.6, 0.5),
    # relative: demand per area of the nerve head, whose surface is fed by small branches
    # of the retinal vessels
    disc_demand=3.0,
    # --- the foveal avascular zone -------------------------------------------------------
    # mm: radius of the zone, the median over eyes; no tissue site lies inside
    faz_radius=0.42,
    # relative: between-eye standard deviation of the logarithm of that radius
    faz_radius_sd=0.12,
    # relative: between-eye range of the elongation of the zone, the amplitude of the
    # second harmonic of its outline
    faz_oval=(0.0, 0.15),
    # relative: greatest amplitude of the third and of the fourth harmonic of its outline
    faz_lobes=0.07,
    # --- the optic disc --------------------------------------------------------------------
    # mm: mean position of the centre of the disc; the fovea is the origin
    disc=(4.7, 0.5),
    # mm: between-eye standard deviation of that position
    disc_sd=(0.28, 0.26),
    # mm: mean radius of the disc
    disc_radius=0.90,
    # relative: between-eye standard deviation of the radius of the disc
    disc_radius_sd=0.05,
    # --- the cup of the nerve head and where the central vessels surface -----------------
    # disc radii: mean radius of the cup, the pale pit of the nerve head
    cup_rel=0.55,
    # disc radii: between-eye standard deviation of that radius
    cup_rel_sd=0.055,
    # disc radii: least and greatest radius of the cup
    cup_rel_range=(0.46, 0.67),
    # disc radii: the centre of the cup lies this far temporal of the centre of the disc
    # (mean, between-eye standard deviation)
    cup_offset=(0.27, 0.08),
    # disc radii: the central vessels surface this far outside the edge of the cup, on
    # its nasal side (mean, between-eye standard deviation)
    hub_margin=(0.11, 0.07),
    # degrees: between-eye standard deviation of the direction of that place as seen from
    # the centre of the cup, about the nasal horizontal
    hub_angle_sd=10.0,
    # mm: distance between the points where the central artery and the central vein
    # surface; either may lie to any side of the other
    root_sep=0.16,
    # mm: between-eye standard deviation of each coordinate of those two points
    root_sd=0.05,
    # cup radii: between-eye range, drawn for each system, of the part of the cup that
    # its main branches, side branches, nasal and fine twigs stay out of; the artery and
    # the vein therefore do not follow the same wall
    cup_keep_out=(0.45, 1.0),
    # --- the plan of the vessels on the nerve head (angles about the centre of the disc) -
    # degrees: where the temporal main branches of a pole cross the rim, from the pole
    # towards the temporal side (mean, between-eye standard deviation)
    exit_temporal=(14.0, 9.0),
    # degrees: the same for the nasal main branches, towards the nasal side
    exit_nasal=(42.0, 10.0),
    # degrees: between-eye range of the angle between the artery and the vein of one exit
    exit_gap=(8.0, 24.0),
    # probability that the arteries and the veins of a pole leave in the order in which
    # their straight ways cross least; otherwise the order is left to chance
    exit_order=0.85,
    # probability that the temporal and the nasal main branch of a system at a pole are
    # separate from where the central vessel surfaces
    division_apart=0.45,
    # probability that they are one stem that divides on the disc. In the remaining cases
    # one vessel reaches the rim undivided, and its division is grown.
    division_fork=0.30,
    # relative: between-eye range of the place of that division on the way to the rim
    fork_fraction=(0.20, 0.80),
    # count: range of the number of side branches that the main branches of a system
    # have on the disc at one pole
    side_branches=(0, 1),
    # degrees: range of the angle, to either side, between the place where a side branch
    # reaches the rim and that of its main branch
    side_branch_turn=(16.0, 48.0),
    # count: range per system of the thin vessels that run to the temporal rim, towards
    # the macula
    papillomacular=(1, 3),
    # degrees: they reach the rim within this angle of the temporal horizontal
    papillomacular_sector=58.0,
    # count: range per system of the thin vessels that run straight to the nasal rim
    nasal_twigs=(2, 4),
    # degrees: they reach the rim within this angle of the nasal horizontal
    nasal_sector=40.0,
    # count: range per system of the fine twigs that leave the nearest vessel for any
    # part of the rim
    fine_twigs=(3, 6),
    # share of eyes with one wide arterial branch across the cup to the temporal rim,
    # where a cilioretinal artery enters the retina of about a third of all eyes
    cilioretinal=0.3,
    # relative: hydraulic resistance of a stem and of that wide temporal branch, that of
    # a plexus edge of the same length being 1, and the median of the same for a main
    # branch: these vessels are wide from the start
    papillary_resistance=0.1,
    # relative: standard deviation of the logarithm of the resistance of a main branch,
    # which makes the trunks of an eye unequal
    trunk_resistance_sd=0.5,
    # relative: range of the same for a side branch or a nasal thin vessel (uniform in
    # the logarithm)
    rim_twig_resistance=(0.3, 2.5),
    # relative: the same for a thin vessel towards the macula
    papillomacular_resistance=(0.15, 0.7),
    # relative: the same for a fine twig
    fine_twig_resistance=(0.3, 1.5),
    # --- the template that the vessels follow --------------------------------------------
    # logarithm of resistance: nasal of the disc the nerve fibres run radially from it.
    # The hydraulic resistance of a plexus edge along them is multiplied by exp(-gain),
    # that of an edge across them by exp(gain).
    fibre_gain=0.22,
    # degrees from the nasal horizontal: the whole effect within the first angle, none
    # beyond the second
    fibre_sector=(55.0, 95.0),
    # logarithm of resistance: the same law in a collar round the whole disc, which the
    # fibres and the peripapillary capillaries leave radially
    collar_gain=0.35,
    # mm outside the rim of the disc: the collar rises to its full effect over the first
    # distance, keeps it up to the second and is gone at the third
    collar_reach=(0.3, 0.5, 1.4),
    # logarithm of resistance: the same law about the fovea, on which the end branches
    # converge: an edge that runs round it conducts worse
    foveal_gain=0.45,
    # mm from the fovea: the whole effect within the first distance, none beyond the second
    foveal_reach=(1.5, 2.4),
    # --- competence of the tissue: how readily the plexus enters it (1 in open retina) ---
    # mm per day: advance of a fully supplied front in fully competent tissue, at the
    # upper end of the 0.1 to 0.2 that are reported for the human retina
    front_speed_mm_per_day=0.2,
    # relative: competence of the nerve head, which is not retina
    disc_competence=0.10,
    # relative: loss of competence beside the disc on its temporal side, where the nerve
    # fibre layer is thin; the plexus leaves the disc at its poles first
    polar_bias=0.6,
    # relative: the same on the nasal side
    polar_bias_nasal=0.65,
    # mm: distance from the rim of the disc over which that loss fades on the temporal side
    polar_reach=0.3,
    # mm: the same on the nasal side
    polar_reach_nasal=1.5,
    # exponent: sharpness of the sectors above and below the disc that are spared
    polar_power=2.0,
    # degrees: lean of those two sectors towards the temporal side
    pole_lean=14.0,
    # degrees: between-eye standard deviation of the lean of each of them
    pole_lean_sd=8.0,
    # mm: gap between the rim of the disc and the nasal edge of the late (macular) field
    zone_gap=0.35,
    # mm: position along x of the temporal edge of the late field
    zone_temporal=-4.25,
    # mm: vertical semi-axis of the late field
    slow_axis_y=3.0,
    # relative: between-eye standard deviation of that edge and of that semi-axis
    slow_sd=0.08,
    # relative: loss of competence at the centre of the late field
    slow_kappa=0.92,
    # exponent: the late field falls off as exp(-r ** slow_power) with the elliptical
    # radius r; the higher the power, the flatter its middle and the sharper its edge
    slow_power=4.0,
    # relative: irregularity of the edge of the late field, the standard deviation of the
    # smooth random field that is added to the level (one half) at which the field ends
    zone_roughness=0.10,
    # mm: semi-axes (horizontal, vertical) of the foveal core, the innermost part of the
    # late field, which is closed until the plexus has grown round it
    core_axes=(1.5, 1.15),
    # relative: between-eye standard deviation of each semi-axis of the core
    core_sd=0.16,
    # mm: between-eye standard deviation of the position (horizontal, vertical) of the
    # centre of the core
    core_offset=(0.20, 0.15),
    # relative: irregularity of the edge of the core, in units of its radius
    core_roughness=0.25,
    # relative: competence of the late field outside the core until the plexus has grown
    # round the field, its later value being 1 (0: closed until then, 1: open from the start)
    outer_early=0.35,
    # relative: least competence of the late field outside the core from then on
    field_speed=0.3,
    # relative: competence of the foveal core once it has opened
    macula_speed=0.3,
    # mm per mm of front advance: the core matures towards the fovea, and this is the pace
    # at which the wave of maturation comes in (0: the whole core at once)
    macula_wave=0.3,
    # mm: irregularity of that wave, the standard deviation of the smooth random field
    # that is added to the distance of a site from the fovea
    wave_roughness=0.35,
    # --- the watershed of each system temporal to the fovea -----------------------------
    # mm: displacement of the watershed lines from the horizontal meridian, the arteries'
    # to one side and the veins' to the other
    raphe_sep=0.70,
    # mm: amplitude of the undulations of each line, which are independent for the two
    raphe_sys_wave=0.25,
    # relative: resistance of a plexus edge across a system's own watershed at vanishing
    # flow, that of an ordinary edge being 1
    raphe_base=12.0,
    # mm^2 of tissue: flow at which that resistance has grown by 1; it grows by
    # (flow / raphe_q) ** raphe_power
    raphe_q=0.4,
    # exponent: steepness of that growth
    raphe_power=3.0,
    # --- the clock -----------------------------------------------------------------------
    # mm: advance of a fully supplied front per step; one step is
    # dt / front_speed_mm_per_day days
    dt=0.20,
    # mm of front advance: how long remodelling goes on after the last site was reached
    settle=3.5,
    # steps: development ends after so many, whatever its state
    max_steps=420,
    # --- supply: how the feeding of the front limits its advance -------------------------
    # count: the flow of the channel that feeds a site of the front is read this many
    # sites upstream
    supply_hops=8,
    # exponent: the front advances at the rate (that flow / reference flow) ** supply_beta,
    # at most 1
    supply_beta=0.5,
    # relative: least rate, of the worst supplied part of the front
    supply_floor=0.05,
    # relative: share of the front, the best supplied, that advances at the full rate
    supply_reference=0.5,
    # --- adaptation to flow ----------------------------------------------------------------
    # exponent: the pressure gradient along a channel that carries a flow is
    # (1 + flow / q0) ** -alpha of the gradient along an unadapted one
    alpha=1.0,
    # mm^2 of tissue: flow at which the adapted conductance of a channel takes over from
    # the conductance of the primitive plexus
    q0=6.93,
    # relative: hysteresis; a site selects another supply channel only if that lowers its
    # pressure by more than this fraction of the drop along its present channel
    eta=0.10,
    # probability that a site which may select again does so in one sweep
    p_switch=0.5,
    # count: sweeps of selection per system and step
    sweeps_per_step=3,
    # mm^2 of tissue: flow levels of the look-ahead sweeps, one level per step in turn; a
    # channel that carries as much may move over to a larger neighbour
    carry_levels=(0.5, 2.0, 8.0, 32.0, 1.0, 4.0, 16.0, 64.0),
    # mm of front advance: how long after the plexus entered it a site may select again
    # while its channel carries less than q_mature
    plastic_age=3.5,
    # mm of front advance: the same once its channel carries q_mature or more
    plastic_age_vessel=1.5,
    # mm^2 of tissue: flow from which a channel consolidates at the earlier age
    q_mature=5.2,
    # mm of front advance: least such age in the late field outside the core
    plastic_age_field=8.0,
    # mm of front advance: greatest such age in the foveal core, the median over its sites
    plastic_age_macula=1.3,
    # relative: standard deviation over the core of the logarithm of that age, a smooth
    # random field: the twigs of the macula settle here sooner and there later
    plastic_macula_sd=0.8,
    # mm of front advance: least such age next to the disc, where the first trunks settle
    # late
    plastic_age_proximal=10.0,
    # mm from the centre of the disc: that holds in full within the first distance and
    # not at all beyond the second
    proximal_radius=(2.0, 4.5),
    # --- artery and vein --------------------------------------------------------------------
    # mm^2 of tissue: flow from which a channel is a vessel that the other system avoids
    q_vessel=0.485,
    # relative: rise of the resistance of a plexus edge that touches a vessel of the other
    # system
    beta_touch=0.9,
    # relative: rise of the resistance of a plexus edge that runs along such a vessel
    beta_share=40.0,
    # relative: share of the touch penalty that an edge one mesh edge further away bears
    halo=0.0,
    # mm from the centre of the disc: no touch penalty within the first distance, where
    # the trunks are bundled, and all of it beyond the second
    disc_relief=(1.0, 2.5),
    # relative: largest lowering of the resistance of an edge in the lane beside a trunk
    # of the other system (both ends of the edge next to the trunk, neither on it)
    pair_gain=0.66,
    # mm^2 of tissue: flow from which a channel of the other system is a trunk in that sense
    q_pair=18.0,
    # mm from the centre of the disc: the whole lowering within the first distance, none
    # beyond the second, which is the mean over eyes
    pair_reach=(1.5, 4.0),
    # relative: between-eye standard deviation of that second distance
    pair_reach_sd=0.2,
    # mm^2 of tissue: own flow of a site from which the lowering is complete; below, it
    # is in proportion to that flow
    q_pair_own=0.01,
    # --- traits of the eye that the vessel geometry applies ------------------------------
    # relative: between-eye standard deviation of the logarithm of the factor on every
    # lumen diameter of an eye. Calibrated on drawings through the observation model,
    # against the expert masks of the 15 HRF eyes: the factor moves twigs across the
    # caliber at which a labeller stops, so the vessel area of a drawing goes as about
    # its power 1.5. With 0.055 the vessel area differs between drawings of 60 eyes by
    # the 15 labellers as it does between the masks (standard deviation 1.0 % of the
    # field in both); with 0.07 it differed 1.2 times as much. The trunks then differ
    # less than real ones: the central retinal arteriolar equivalent of the drawings
    # about two thirds as much as between the real labels (0.64 and 0.65 in two sets
    # of 60) and the venular one 0.80 and 0.85 times as much
    eye_caliber_sd=0.055,
    # relative: the same for the factor on the lumen diameters of its veins. With 0.06
    # the ratio of the two equivalents differs between drawings as much as between the
    # real labels (1.00 and 1.10 times in two sets of 60 drawings); without this trait
    # the networks have a third of the real spread
    eye_vein_to_artery_sd=0.06,
    # --- ENGINE STUDY (octa/macula/engine): the fine vessels round the fovea ---------------
    # With the defaults none of these acts and every eye is the eye of the package.
    # relative: rise of the pressure gradient of a channel at vanishing flow round the
    # fovea: the gradient is multiplied by
    # 1 + fine_gain * w / (1 + (flow / fine_q) ** fine_power), w being 1 within the first
    # distance of fine_reach and 0 beyond the second. The plexus of the macula is fine: a
    # channel that carries the blood of one patch conducts worse there, and one that has
    # collected the blood of a few patches conducts as anywhere. Flow then gathers into
    # few trunks with short side branches at the scale of fine_q
    fine_gain=0.0,
    # mm^2 of tissue: flow at which half of that rise is gone
    fine_q=0.25,
    # exponent: how sharply the rise goes with the flow
    fine_power=2.0,
    # mm from the fovea: the whole rise within the first distance, none beyond the second
    fine_reach=(1.5, 2.4),
    # 1: the law holds while the eye develops; 0: only in the closing stage below
    fine_during=0,
    # count: rounds of a closing stage of development in which the channels round the
    # fovea (where w > 0) that carry less than refine_below select again, whatever their
    # age, under the law above. Channels that carry refine_below or more keep their
    # course. 0: no such stage
    refine_rounds=0,
    # mm^2 of tissue: the flow below which a channel selects again in that stage (0.485
    # is the flow of the thinnest vessel that a fundus photograph shows)
    refine_below=0.485,
    # relative: share of the foveal template (foveal_gain) that the channels below
    # template_q feel in that stage, by their flow as template_thin says; 1: the whole
    # template for every channel, as in the package; 0: the thinnest channels have no
    # direction; -1: they prefer to run round the fovea
    refine_template=1.0,
    # mm^2 of tissue: flow levels of the look-ahead sweeps of that stage, one per round
    refine_carry=(0.1, 0.2, 0.4),
    # relative: share of the touch penalty (beta_touch) that holds in that stage. With 1
    # the thin channels that select again keep away from the vessels of the other system,
    # which were not yet vessels when the channels first settled, and the thin vessels
    # of the macula then cross the other system far less often than before; with 0 they
    # cross them as freely as a capillary does
    refine_touch=1.0,
    # 1: a channel that carries refine_below or more when that stage begins never selects
    # again in it, whatever becomes of its flow: every vessel that a photograph shows
    # keeps its course. 0: a channel is held only while it carries refine_below or more,
    # so a vessel that loses its blood to a neighbour may dissolve
    refine_hold=0,
    # BOUNDED STAGE (octa/macula/bounded): 0: the stage as studied. 1 or 2: the stage
    # changes no vessel that a photograph shows. A channel that carries refine_below or
    # more when development has ended (after the closing step that takes venous vessels
    # out of the edges of arterial ones) keeps its channel, and a thinner channel selects
    # only among the neighbours that hang on the same such channel as itself (its
    # territory: the sites whose way to the root meets that channel first). The sites
    # that hang on a held channel are then the sites that hung on it, so its flow, and
    # with it its lumen, is what it was. With 1 a thin channel may gather refine_below
    # or more inside its territory and become a vessel that a photograph shows; with 2
    # a move that would do that is taken back, so the channels of refine_below and
    # more are the same channels after the stage as before it
    refine_bound=0,
    # BOUNDED STAGE: relative: with refine_bound, how far the flow of a held channel may
    # leave what it was when the stage began. 0: not at all (the territories above).
    # Above 0 a thin channel may also select a neighbour that hangs on another held
    # channel, and a move is taken back after which a held channel would carry less
    # than 1 - refine_slack or more than 1 + refine_slack of that flow, or less than
    # refine_below: every vessel that a photograph shows stays one, on its channel, with
    # its lumen to within the power of 1 + refine_slack by which lumen goes with flow
    refine_slack=0.0,
    # relative: share of the foveal template that channels below template_q feel while
    # the eye develops (1: all channels alike, as in the package; 0: the thin channels
    # have no direction; -1: they prefer to run round the fovea). Channels from
    # template_q up always feel the whole template
    template_thin=1.0,
    # mm^2 of tissue: the flow from which a channel feels the whole foveal template
    template_q=0.485,
)


def parameters(params: dict[str, Any] | None = None) -> dict[str, Any]:
    """``PARAMS`` with the entries of ``params`` in place of the defaults.

    A name that the engine does not have is an error: it would otherwise grow the eye
    of the defaults without a word. So is a list of another length than its default
    has, unless it is one of ``ANY_LENGTH``.
    """
    unknown = sorted(set(params or {}) - set(PARAMS))
    if unknown:
        raise ValueError(
            f"Unknown parameters of the growth engine: {unknown}. "
            f"plexus.PARAMS has: {sorted(PARAMS)}."
        )
    check_lengths(params or {}, PARAMS, ANY_LENGTH, "the growth engine")
    return {**PARAMS, **(params or {})}


# ----------------------------------------------------------------------------
# the eye
# ----------------------------------------------------------------------------
def _variates(rng: np.random.Generator, count: int) -> np.ndarray:
    """Standard normal variates, cut off so that no eye is a freak."""
    return np.clip(rng.normal(0, 1, count), -VARIATION_LIMIT, VARIATION_LIMIT)


def _variate(rng: np.random.Generator) -> float:
    """One such variate."""
    return float(np.clip(rng.normal(0, 1), -VARIATION_LIMIT, VARIATION_LIMIT))


def anatomy(rng: np.random.Generator, p: dict[str, Any]) -> dict[str, Any]:
    """The eye of a seed: its landmarks, its traits and the plan of its nerve head.

    ``disc`` and ``disc_radius`` place the optic disc and ``fovea`` is the origin.
    ``cup_radius`` and ``cup_center`` are the cup of the nerve head, ``hub`` the place
    beside it where the central vessels surface, ``roots`` the point of each of them,
    ``rays`` the vessels of each system on the disc and ``cup_keep_out`` the share of
    the cup that the larger of them go round (:func:`_nerve_head_plan`). ``faz`` is the
    outline of the foveal avascular zone (:func:`_faz_outline`). ``slow_center`` and
    ``slow_axes`` are the ellipse of the late field, which lies between the disc and the
    temporal retina, ``core`` the ellipse of the foveal core and ``raphe_lines`` the
    watershed of each system. ``pole_lean`` is the lean of the sector above and of the
    sector below the disc in which the plexus spreads fastest.

    ``eye`` holds the traits of the individual as plain numbers. Two of them are for the
    vessel geometry: ``caliber``, a factor on every lumen diameter, and
    ``vein_to_artery``, a further factor on those of the veins. The others say what this
    module made of the eye: ``faz_radius`` (mm) and ``faz_oval`` (the size and the
    elongation of the avascular zone), ``h_macula`` (mm, the spacing of the tissue sites
    at the centre of the macula, which is its demand), ``couple_reach`` (mm from the
    centre of the disc, where trunks stop running as couples), ``cup_rel`` (the radius
    of the cup in disc radii), ``vessel_origin_nasal_rel`` (how far nasal of the centre
    of the disc the central vessels surface, in disc radii) and ``rim_vessels_planned``
    (the number of vessels in the plan of the nerve head).
    """
    disc = np.array(p["disc"]) + _variates(rng, 2) * np.array(p["disc_sd"])
    disc_radius = float(p["disc_radius"] * (1 + p["disc_radius_sd"] * _variates(rng, 1)[0]))
    edge_radius = np.log(2.0) ** (1.0 / p["slow_power"])  # where the late field is one half
    wobble = _variates(rng, 4)
    x_nasal = disc[0] - disc_radius - p["zone_gap"] * (1 + 0.25 * wobble[0])
    x_temporal = p["zone_temporal"] * (1 + p["slow_sd"] * wobble[1])
    slow_axes = np.array(
        [
            0.5 * (x_nasal - x_temporal) / edge_radius,
            p["slow_axis_y"] * (1 + p["slow_sd"] * wobble[2]),
        ]
    )
    slow_center = np.array([0.5 * (x_nasal + x_temporal), 0.15 * wobble[3]])
    pole_lean = np.deg2rad(p["pole_lean"] + p["pole_lean_sd"] * _variates(rng, 2))
    trait = _variates(rng, 4)
    faz = _avascular_zone(rng, p, trait[0])
    eye = dict(
        caliber=float(np.exp(p["eye_caliber_sd"] * trait[1])),
        vein_to_artery=float(np.exp(p["eye_vein_to_artery_sd"] * trait[2])),
        faz_radius=faz["radius"],
        faz_oval=faz["oval"],
        h_macula=float(p["h_macula"] + p["h_macula_sd"] * trait[3]),
        couple_reach=float(
            p["pair_reach"][1] * (1 + p["pair_reach_sd"] * _variates(rng, 1)[0])
        ),
    )
    head = _nerve_head_plan(rng, p, disc, disc_radius)
    eye["cup_rel"] = head["cup_radius"] / disc_radius
    eye["vessel_origin_nasal_rel"] = float((head["hub"][0] - disc[0]) / disc_radius)
    eye["rim_vessels_planned"] = float(sum(len(plan) for plan in head["rays"].values()))
    # Seven variates that no rule reads are drawn all the same: an eye is its seed, and
    # leaving them out would make every seed another eye.
    rng.normal(0, 1, 1)
    rng.random(6)
    return dict(
        disc=disc,
        disc_radius=disc_radius,
        fovea=np.zeros(2),
        cup_radius=head["cup_radius"],
        cup_center=head["cup_center"],
        cup_keep_out=head["cup_keep_out"],
        eye=eye,
        faz=faz,
        slow_axes=slow_axes,
        slow_center=slow_center,
        roots=head["roots"],
        hub=head["hub"],
        rays=head["rays"],
        pole_lean=pole_lean,
        raphe_lines=_watersheds(rng, p),
        core=_foveal_core(rng, p),
    )


def _avascular_zone(
    rng: np.random.Generator, p: dict[str, Any], size: float
) -> dict[str, Any]:
    """The outline of the foveal avascular zone of one eye (:func:`_faz_outline`).

    ``radius`` (mm) follows from ``size``, a standard normal variate. ``oval`` is the
    elongation of the zone and ``axis`` (radians) the direction of its long axis, which
    lies near the horizontal meridian in most eyes and anywhere in the others. ``lobes``
    are the amplitude and the phase of each further harmonic of the outline.
    """
    return dict(
        radius=float(p["faz_radius"] * np.exp(p["faz_radius_sd"] * size)),
        oval=float(rng.uniform(*p["faz_oval"])),
        axis=(
            float(rng.uniform(0, np.pi)) if rng.random() < 0.4 else float(rng.normal(0, 0.3))
        ),
        lobes=[
            (p["faz_lobes"] * rng.uniform(0.3, 1.0), rng.uniform(0, 2 * np.pi))
            for _ in FAZ_LOBE_ORDERS
        ],
    )


def _nerve_head_plan(
    rng: np.random.Generator, p: dict[str, Any], disc: np.ndarray, disc_radius: float
) -> dict[str, Any]:
    """The cup of the nerve head, where the central vessels surface beside it, and the
    vessels that are to run from there to the rim of the disc.

    Returned are ``cup_radius`` (mm) and ``cup_center``; ``hub``, the place on the nasal
    side of the cup where the central vessels surface, and ``roots``, the point of each
    of the two; ``cup_keep_out``, per system the share of the cup radius that its larger
    vessels stay out of; and ``rays``, per system the list of its planned vessels.

    A planned vessel is a dict. ``angle`` (degrees about the centre of the disc: 0
    nasal, 90 superior, 180 temporal) and ``reach`` (disc radii) say where it ends,
    ``start`` where it leaves the vessels laid before it: ``("hub",)`` where the central
    vessel surfaces, ``("end", k)`` the end of vessel k of the list, ``("along", k, s)``
    the share s of the way along vessel k, or ``("near",)`` the nearest vessel of its
    system. ``resistance`` is the hydraulic resistance of its channels relative to a
    plexus edge and ``kind`` one of ``trunk`` (a main branch), ``stem`` (the common
    start of two main branches, which ends at the share ``fraction`` of its way to the
    rim), ``side``, ``papillomacular``, ``nasal``, ``fine`` and ``cilioretinal``.
    """
    cup_radius, cup_center, hub, roots = _cup_and_roots(rng, p, disc, disc_radius)
    rays: dict[int, list[dict[str, Any]]] = {ARTERY: [], VEIN: []}
    # the temporal side is that of the fovea: counter-clockwise from the superior pole,
    # clockwise from the inferior one
    for pole, sense in ((90.0, 1.0), (270.0, -1.0)):
        divisions = {vessel_type: _division(rng, p) for vessel_type in (ARTERY, VEIN)}
        exits = _exits(rng, p, pole, sense, divisions, roots, disc, disc_radius)
        for vessel_type in (ARTERY, VEIN):
            _plan_main_branches(
                rng, p, rays[vessel_type], divisions[vessel_type], *exits[vessel_type]
            )
    for vessel_type in (ARTERY, VEIN):
        _plan_thin_vessels(rng, p, rays[vessel_type])
    if rng.random() < p["cilioretinal"]:
        rays[ARTERY].append(
            dict(
                angle=180.0 + rng.uniform(-1, 1) * 40.0,
                start=("hub",),
                resistance=p["papillary_resistance"],
                kind="cilioretinal",
            )
        )
    for plan in rays.values():
        for ray in plan:
            ray["reach"] = RIM
            ray["angle"] = float(ray["angle"]) % 360.0
    cup_keep_out = {
        vessel_type: float(rng.uniform(*p["cup_keep_out"])) for vessel_type in (ARTERY, VEIN)
    }
    return dict(
        cup_radius=cup_radius,
        cup_center=cup_center,
        hub=hub,
        roots=roots,
        rays=rays,
        cup_keep_out=cup_keep_out,
    )


def _cup_and_roots(
    rng: np.random.Generator, p: dict[str, Any], disc: np.ndarray, disc_radius: float
) -> tuple[float, np.ndarray, np.ndarray, dict[int, np.ndarray]]:
    """The radius and the centre of the cup, the place just outside its nasal edge where
    the central vessels surface, and the point of each of the two, side by side."""
    cup_radius = disc_radius * float(
        np.clip(p["cup_rel"] + p["cup_rel_sd"] * _variate(rng), *p["cup_rel_range"])
    )
    temporal_shift = -(p["cup_offset"][0] + p["cup_offset"][1] * _variate(rng))
    cup_center = disc + disc_radius * np.array([temporal_shift, 0.05 * _variate(rng)])
    margin = disc_radius * max(p["hub_margin"][0] + p["hub_margin"][1] * _variate(rng), 0.02)
    direction = np.deg2rad(p["hub_angle_sd"] * _variate(rng))
    hub = cup_center + (cup_radius + margin) * np.array(
        [np.cos(direction), np.sin(direction)]
    )
    apart = rng.uniform(0, 2 * np.pi)
    half = 0.5 * p["root_sep"] * np.array([np.cos(apart), np.sin(apart)])
    roots = {
        ARTERY: hub + half + p["root_sd"] * np.array([_variate(rng), _variate(rng)]),
        VEIN: hub - half + p["root_sd"] * np.array([_variate(rng), _variate(rng)]),
    }
    return float(cup_radius), cup_center, hub, roots


def _division(rng: np.random.Generator, p: dict[str, Any]) -> dict[str, Any]:
    """How a system reaches the temporal and the nasal exit of one pole.

    ``kind`` is ``apart`` for two main branches that are separate from the start;
    ``fork`` for a stem that divides at the share ``fraction`` of its way, which leans
    ``lean`` degrees from the middle between the exits; and ``single`` for one vessel
    that reaches the rim between them, at the share ``temporal_share`` of the way from
    the nasal to the temporal exit.
    """
    drawn = rng.random()
    if drawn < p["division_apart"]:
        return dict(kind="apart")
    if drawn < p["division_apart"] + p["division_fork"]:
        return dict(
            kind="fork",
            fraction=float(rng.uniform(*p["fork_fraction"])),
            lean=8.0 * _variate(rng),
        )
    return dict(kind="single", temporal_share=float(rng.uniform(0.35, 1.0)))


def _exits(
    rng: np.random.Generator,
    p: dict[str, Any],
    pole: float,
    sense: float,
    divisions: dict[int, dict[str, Any]],
    roots: dict[int, np.ndarray],
    disc: np.ndarray,
    disc_radius: float,
) -> dict[int, tuple[float, float]]:
    """Where the main branches of each system cross the rim at one pole: the angles
    (degrees) of its temporal and of its nasal exit.

    The two systems share the exits of a pole, the artery a little to one side of the
    vein. At either exit it may be the one or the other side: of the four orders the
    one in which the straight ways of the two systems cross least is taken with the
    probability ``exit_order``, and any of them otherwise.
    """

    def rim_point(angle: float) -> np.ndarray:
        radians = np.deg2rad(angle)
        return disc + disc_radius * np.array([np.cos(radians), np.sin(radians)])

    def straight_ways(
        vessel_type: int, temporal: float, nasal: float
    ) -> list[tuple[np.ndarray, np.ndarray]]:
        """The main branches of one system as straight lines."""
        root, division = roots[vessel_type], divisions[vessel_type]
        if division["kind"] == "apart":
            return [(root, rim_point(temporal)), (root, rim_point(nasal))]
        if division["kind"] == "single":
            share = division["temporal_share"]
            return [(root, rim_point(share * temporal + (1 - share) * nasal))]
        towards = rim_point(0.5 * (temporal + nasal) + division["lean"])
        fork = root + division["fraction"] * (towards - root)
        return [(root, fork), (fork, rim_point(temporal)), (fork, rim_point(nasal))]

    middle = {
        "temporal": pole
        + sense * (p["exit_temporal"][0] + p["exit_temporal"][1] * _variate(rng)),
        "nasal": pole - sense * (p["exit_nasal"][0] + p["exit_nasal"][1] * _variate(rng)),
    }
    gap = {side: rng.uniform(*p["exit_gap"]) for side in middle}
    orders = []
    for at_temporal in (1.0, -1.0):
        for at_nasal in (1.0, -1.0):
            angles = {
                ARTERY: (
                    middle["temporal"] + 0.5 * at_temporal * gap["temporal"],
                    middle["nasal"] + 0.5 * at_nasal * gap["nasal"],
                ),
                VEIN: (
                    middle["temporal"] - 0.5 * at_temporal * gap["temporal"],
                    middle["nasal"] - 0.5 * at_nasal * gap["nasal"],
                ),
            }
            crossings = _proper_crossings(
                straight_ways(ARTERY, *angles[ARTERY]), straight_ways(VEIN, *angles[VEIN])
            )
            orders.append((crossings, angles))
    choice = int(rng.integers(len(orders)))
    if rng.random() < p["exit_order"]:
        fewest = min(crossings for crossings, _ in orders)
        tidy = [k for k, (crossings, _) in enumerate(orders) if crossings == fewest]
        choice = tidy[int(rng.integers(len(tidy)))]
    return orders[choice][1]


def _plan_main_branches(
    rng: np.random.Generator,
    p: dict[str, Any],
    plan: list[dict[str, Any]],
    division: dict[str, Any],
    temporal: float,
    nasal: float,
) -> None:
    """Add to the ``plan`` of a system its main branches at one pole, which reach the
    rim at the angles ``temporal`` and ``nasal`` or between them, and the side branches
    that leave them on the disc."""

    def trunk(angle: float, start: tuple) -> dict[str, Any]:
        resistance = p["papillary_resistance"] * np.exp(
            p["trunk_resistance_sd"] * _variate(rng)
        )
        return dict(angle=angle, start=start, resistance=float(resistance), kind="trunk")

    first = len(plan)
    if division["kind"] == "apart":
        plan += [trunk(temporal, ("hub",)), trunk(nasal, ("hub",))]
    elif division["kind"] == "fork":
        plan.append(
            dict(
                angle=0.5 * (temporal + nasal) + division["lean"],
                start=("hub",),
                resistance=p["papillary_resistance"],
                kind="stem",
                fraction=division["fraction"],
            )
        )
        first += 1
        plan += [trunk(temporal, ("end", first - 1)), trunk(nasal, ("end", first - 1))]
    else:
        share = division["temporal_share"]
        plan.append(trunk(share * temporal + (1 - share) * nasal, ("hub",)))
    mains = range(first, len(plan))
    for _ in range(_count(rng, p["side_branches"])):
        parent = int(mains[int(rng.integers(len(mains)))])
        aside = rng.uniform(*p["side_branch_turn"]) * (1.0 if rng.random() < 0.5 else -1.0)
        plan.append(
            dict(
                angle=plan[parent]["angle"] + aside,
                start=("along", parent, float(rng.uniform(0.3, 0.85))),
                resistance=_twig_resistance(rng, p["rim_twig_resistance"]),
                kind="side",
            )
        )


def _plan_thin_vessels(
    rng: np.random.Generator, p: dict[str, Any], plan: list[dict[str, Any]]
) -> None:
    """Add to the ``plan`` of a system its thin vessels towards the macula and towards
    the nasal retina and its fine twigs."""
    for _ in range(_count(rng, p["papillomacular"])):
        plan.append(
            dict(
                angle=180.0 + rng.uniform(-1, 1) * p["papillomacular_sector"],
                start=("hub",) if rng.random() < 0.5 else ("near",),
                resistance=_twig_resistance(rng, p["papillomacular_resistance"]),
                kind="papillomacular",
            )
        )
    for _ in range(_count(rng, p["nasal_twigs"])):
        plan.append(
            dict(
                angle=rng.uniform(-1, 1) * p["nasal_sector"],
                start=("hub",),
                resistance=_twig_resistance(rng, p["rim_twig_resistance"]),
                kind="nasal",
            )
        )
    for _ in range(_count(rng, p["fine_twigs"])):
        plan.append(
            dict(
                angle=rng.uniform(0.0, 360.0),
                start=("near",),
                resistance=_twig_resistance(rng, p["fine_twig_resistance"]),
                kind="fine",
            )
        )


def _count(rng: np.random.Generator, limits: tuple[int, int]) -> int:
    """A whole number from ``limits[0]`` to ``limits[1]``, each as likely as the other."""
    return int(rng.integers(limits[0], limits[1] + 1))


def _twig_resistance(rng: np.random.Generator, limits: tuple[float, float]) -> float:
    """A resistance between ``limits``, uniform in its logarithm."""
    return float(np.exp(rng.uniform(*np.log(limits))))


def _proper_crossings(
    first: list[tuple[np.ndarray, np.ndarray]], second: list[tuple[np.ndarray, np.ndarray]]
) -> int:
    """How many straight lines of ``first`` cross one of ``second`` between their ends."""

    def side(origin: np.ndarray, end: np.ndarray, point: np.ndarray) -> float:
        return float(
            (end[0] - origin[0]) * (point[1] - origin[1])
            - (end[1] - origin[1]) * (point[0] - origin[0])
        )

    return sum(
        side(a0, a1, b0) * side(a0, a1, b1) < 0 and side(b0, b1, a0) * side(b0, b1, a1) < 0
        for a0, a1 in first
        for b0, b1 in second
    )


def _watersheds(rng: np.random.Generator, p: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """The watershed line of each system temporal to the fovea.

    A line is ``y = sep + sum of three sinusoids of x``. Which system has its line above
    the meridian is the toss of a coin; the undulations are drawn for each on its own,
    so that an arteriole from above can be drained by a venule from below.
    """
    above = 1.0 if rng.random() < 0.5 else -1.0
    lines = {}
    for vessel_type, side in ((ARTERY, above), (VEIN, -above)):
        lines[vessel_type] = dict(
            sep=side * p["raphe_sep"] * rng.uniform(0.8, 1.2),
            waves=[
                (
                    p["raphe_sys_wave"] * rng.uniform(0.5, 1.0),
                    wavelength,
                    rng.uniform(0, 2 * np.pi),
                )
                for wavelength in WATERSHED_WAVELENGTHS
            ],
        )
    return lines


def _foveal_core(rng: np.random.Generator, p: dict[str, Any]) -> dict[str, np.ndarray]:
    """Semi-axes and centre (mm) of the ellipse of the foveal core."""
    wobble = _variates(rng, 4)
    return dict(
        axes=np.array(p["core_axes"]) * (1 + p["core_sd"] * wobble[:2]),
        center=np.array([p["core_offset"][0] * wobble[2], p["core_offset"][1] * wobble[3]]),
    )


# ----------------------------------------------------------------------------
# the tissue
# ----------------------------------------------------------------------------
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
    gx, gy = np.meshgrid(np.linspace(lo[0], hi[0], 240), np.linspace(lo[1], hi[1], 240))
    h_min = float(spacing(np.column_stack([gx.ravel(), gy.ravel()])).min())
    n = int(np.prod(hi - lo) / (LATTICE_CELL * h_min * h_min))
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


def _faz_outline(q: np.ndarray, faz: dict[str, Any]) -> np.ndarray:
    """Radius (mm) of the foveal avascular zone of an eye in the direction of each of
    the points ``q``: a circle with an elongation and two finer lobes."""
    theta = np.arctan2(q[:, 1], q[:, 0])
    shape = 1.0 + faz["oval"] * np.cos(2 * (theta - faz["axis"]))
    for order, (amplitude, phase) in zip(FAZ_LOBE_ORDERS, faz["lobes"]):
        shape = shape + amplitude * np.cos(order * theta + phase)
    return faz["radius"] * shape


def _direction_field(
    a: np.ndarray, b: np.ndarray, length: np.ndarray, anat: dict[str, Any], p: dict[str, Any]
) -> np.ndarray:
    """Factor on the hydraulic resistance of every plexus edge (from ``a`` to ``b``,
    ``length`` long) that the template of the tissue gives it.

    The vessels of the retina follow the nerve fibres and the astrocytes laid along
    them. The fibres leave the nerve head radially: in a collar round the whole disc
    and, nasal of it, far into the retina. Round the fovea everything converges on it.
    With the angle phi between an edge and the radius from the disc or from the fovea,
    the logarithm of the factor is ``gain * (1 - 2 cos(phi) ** 2)`` times how far the
    field holds at the middle of the edge: an edge along the template conducts better,
    an edge across it worse. The field is there before any vessel.
    """
    middle = 0.5 * (a + b)
    along_edge = (b - a) / np.maximum(length, 1e-12)[:, None]

    def about(origin: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """1 for an edge across the radius from ``origin`` and -1 for one along it, the
        distance of the edge from ``origin`` and its direction from there in degrees."""
        offset = middle - origin
        distance = np.hypot(offset[:, 0], offset[:, 1])
        radial = (along_edge * offset).sum(axis=1) / np.maximum(distance, 1e-9)
        bearing = np.degrees(np.arctan2(offset[:, 1], offset[:, 0]))
        return 1.0 - 2.0 * radial**2, distance, bearing

    def fade(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
        """1 up to ``lo``, 0 from ``hi``, smooth in between."""
        t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
        return 1.0 - t * t * (3 - 2 * t)

    across_disc, from_disc, bearing = about(np.asarray(anat["disc"]))
    disc_radius = anat["disc_radius"]
    fibres = fade(np.abs(bearing), *p["fibre_sector"]) * (
        1.0 - fade(from_disc, disc_radius, disc_radius + FIBRE_ONSET)
    )
    outside = from_disc - disc_radius
    rise, full, gone = p["collar_reach"]
    collar = (1.0 - fade(outside, 0.0, rise)) * fade(outside, full, gone)
    log_factor = np.maximum(p["fibre_gain"] * fibres, p["collar_gain"] * collar) * across_disc
    across_fovea, from_fovea, _ = about(np.zeros(2))
    log_factor = (
        log_factor + p["foveal_gain"] * fade(from_fovea, *p["foveal_reach"]) * across_fovea
    )
    return np.exp(log_factor)


def _foveal_log(a: np.ndarray, b: np.ndarray, length: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """ENGINE STUDY: the logarithm of the foveal part of :func:`_direction_field` alone, for
    every edge: negative for an edge towards the fovea, positive for one round it."""
    middle = 0.5 * (a + b)
    along_edge = (b - a) / np.maximum(length, 1e-12)[:, None]
    distance = np.hypot(middle[:, 0], middle[:, 1])
    radial = (along_edge * middle).sum(axis=1) / np.maximum(distance, 1e-9)
    lo, hi = p["foveal_reach"]
    t = np.clip((distance - lo) / (hi - lo), 0.0, 1.0)
    return p["foveal_gain"] * (1.0 - t * t * (3 - 2 * t)) * (1.0 - 2.0 * radial**2)


def _late_field(pts: np.ndarray, anat: dict[str, Any], p: dict[str, Any]) -> np.ndarray:
    """How late the tissue at ``pts`` is vascularised: 1 at the centre of the late
    field, one half at its edge and 0 far from it."""
    radius_squared = ((pts[:, 0] - anat["slow_center"][0]) / anat["slow_axes"][0]) ** 2 + (
        (pts[:, 1] - anat["slow_center"][1]) / anat["slow_axes"][1]
    ) ** 2
    return np.exp(-(radius_squared ** (p["slow_power"] / 2)))


def build_plexus(
    rng: np.random.Generator, p: dict[str, Any], anat: dict[str, Any]
) -> dict[str, Any]:
    """The tissue sites and the mesh of channels between them.

    The mesh is the Delaunay triangulation of the sites without its overlong edges and
    without the edges that pass through the foveal avascular zone. It is planar, and a
    vascular system uses an edge at most once: that is why vessels of one system never
    cross. Returned are, with n sites of at most k neighbours each:

    ``pts``
        (n, 2) positions of the sites, mm.
    ``nbr``
        (n, k) the neighbours of every site, padded with -1.
    ``nlen``
        (n, k) hydraulic length of the edge to each neighbour: its length times a random
        factor, the irregularity of the primitive plexus, and times the factor of the
        template that the vessels follow (:func:`_direction_field`). Infinite where
        there is none.
    ``glen``
        (n, k) length of that edge, which the front of the plexus has to cover.
    ``raphe_sys``
        Per vascular system, (n, k) whether the edge crosses the watershed of the system.
    ``weight``
        (n,) demand of every site, mm^2 of mid-peripheral retina: an imaged-region site
        stands for one cell of the mesh there, a macular site for the same demand on a
        smaller area, a far-peripheral site for a larger and sparser area. Within the
        imaged region the demand falls with the distance from the fovea and nasal of
        the disc. A site of the nerve head stands for the demand of its own cell there.
    ``src``, ``dst``
        Both directions of every edge as pairs of sites, sorted by ``src``.
    ``is_disc``
        (n,) whether a site lies on the nerve head.
    """
    h, h_coarse = p["h"], p["h_coarse"]
    axis_x, axis_y = p["fine_axes"]
    center_x, center_y = p["retina_center"]
    radius = p["retina_radius"]
    disc, disc_radius = anat["disc"], anat["disc_radius"]

    def on_disc(q: np.ndarray) -> np.ndarray:
        return np.hypot(q[:, 0] - disc[0], q[:, 1] - disc[1]) < disc_radius

    def demand_spacing(q: np.ndarray) -> np.ndarray:
        # denser in the macula, where the inner retina is thick and asks for more
        rho = np.sqrt(
            (
                (q[:, 0] - anat["slow_center"][0] + p["macula_dense_shift"])
                / anat["slow_axes"][0]
            )
            ** 2
            + ((q[:, 1] - anat["slow_center"][1]) / anat["slow_axes"][1]) ** 2
        )
        lo, hi = p["macula_dense_rho"]
        t = np.clip((rho - lo) / (hi - lo), 0, 1)
        h_macula = anat["eye"]["h_macula"]
        spacing = h_macula + (h - h_macula) * t * t * (3 - 2 * t)
        # and along the temporal raphe: u is 0 in the strip and 1 away from it
        u = np.clip((np.abs(q[:, 1]) - 0.5 * p["raphe_band"]) / p["raphe_band"], 0, 1)
        u = np.maximum(u, np.clip(q[:, 0] + 1.0, 0, 1))
        return np.minimum(spacing, p["h_raphe"] + (h - p["h_raphe"]) * u * u * (3 - 2 * u))

    def fine_spacing(q: np.ndarray) -> np.ndarray:
        return np.where(on_disc(q), p["h_disc"], demand_spacing(q))

    fine = _relaxed_points(
        (-axis_x - 1, axis_x + 1),
        (-axis_y - 1, axis_y + 1),
        fine_spacing,
        p["relax_iters"],
        rng,
    )
    inside = (fine[:, 0] / axis_x) ** 2 + (fine[:, 1] / axis_y) ** 2 <= 1.0
    inside &= np.hypot(fine[:, 0], fine[:, 1]) >= _faz_outline(fine, anat["faz"])
    fine = fine[inside]
    coarse = _relaxed_points(
        (center_x - radius - 1, center_x + radius + 1),
        (center_y - radius - 1, center_y + radius + 1),
        lambda q: np.full(len(q), h_coarse),
        p["relax_iters"],
        rng,
    )
    outside = (coarse[:, 0] / (axis_x + 0.6 * h_coarse)) ** 2 + (
        coarse[:, 1] / (axis_y + 0.6 * h_coarse)
    ) ** 2 > 1.0
    in_retina = np.hypot(coarse[:, 0] - center_x, coarse[:, 1] - center_y) <= radius
    coarse = coarse[outside & in_retina]

    pts = np.vstack([fine, coarse])
    n_nodes = len(pts)
    is_coarse = np.zeros(n_nodes, bool)
    is_coarse[len(fine) :] = True
    is_disc = on_disc(pts)

    simplices = Delaunay(pts).simplices
    edges = np.vstack([simplices[:, [0, 1]], simplices[:, [1, 2]], simplices[:, [0, 2]]])
    edges.sort(axis=1)
    edges = np.unique(edges, axis=0)
    a, b = pts[edges[:, 0]], pts[edges[:, 1]]
    length = np.hypot(*(a - b).T)
    scale = np.where(is_coarse[edges[:, 0]] | is_coarse[edges[:, 1]], h_coarse, h)
    keep = length < 1.9 * scale
    along = np.clip((-a * (b - a)).sum(1) / np.maximum(length**2, 1e-12), 0, 1)
    nearest = a + along[:, None] * (b - a)  # the point of each edge nearest the fovea
    keep &= np.hypot(*nearest.T) > 0.9 * _faz_outline(nearest, anat["faz"])
    edges, length = edges[keep], length[keep]
    a, b = pts[edges[:, 0]], pts[edges[:, 1]]

    def above(q: np.ndarray, line: dict[str, Any]) -> np.ndarray:
        """Signed distance of points above the watershed line of one system."""
        along = -q[:, 0]
        wave = sum(
            amplitude * np.sin(2 * np.pi * along / wavelength + phase)
            for amplitude, wavelength, phase in line["waves"]
        )
        return q[:, 1] - (line["sep"] + wave)

    temporal = a[:, 0] + b[:, 0] < 0  # the middle of the edge is temporal to the fovea
    crosses = {
        vessel_type: (above(a, line) * above(b, line) < 0) & temporal
        for vessel_type, line in anat["raphe_lines"].items()
    }
    hydraulic = length * np.exp(p["edge_noise"] * rng.normal(0, 1, len(length)))
    hydraulic = hydraulic * _direction_field(a, b, length, anat, p)
    foveal = _foveal_log(a, b, length, p)

    # every edge in both directions, as rows of neighbours
    src = np.r_[edges[:, 0], edges[:, 1]]
    dst = np.r_[edges[:, 1], edges[:, 0]]
    order = np.argsort(src, kind="stable")
    src, dst = src[order], dst[order]
    degree = np.bincount(src, minlength=n_nodes)
    column = np.arange(len(src)) - np.r_[0, np.cumsum(degree)[:-1]][src]
    shape = (n_nodes, int(degree.max()))
    nbr = np.full(shape, -1, dtype=np.int64)
    nlen = np.full(shape, np.inf)
    glen = np.full(shape, np.inf)
    nbr[src, column] = dst
    nlen[src, column] = np.r_[hydraulic, hydraulic][order]
    glen[src, column] = np.r_[length, length][order]
    foveal_log = np.zeros(shape)
    foveal_log[src, column] = np.r_[foveal, foveal][order]
    raphe_sys = {}
    for vessel_type, across in crosses.items():
        raphe_sys[vessel_type] = np.zeros(shape, bool)
        raphe_sys[vessel_type][src, column] = np.r_[across, across][order]

    site_area = LATTICE_CELL * h * h
    lo, hi = p["demand_fall"]
    t = np.clip((np.hypot(pts[:, 0], pts[:, 1]) - lo) / (hi - lo), 0.0, 1.0)
    grade = 1.0 - (1.0 - p["periphery_demand"]) * t * t * (3 - 2 * t)
    lo, hi, drop = p["nasal_fall"]
    t = np.clip((pts[:, 0] - disc[0] - lo) / (hi - lo), 0.0, 1.0)
    grade = grade * (1.0 - drop * t * t * (3 - 2 * t))
    weight = site_area * np.where(
        is_coarse, p["periphery_demand"] * (h_coarse / h) ** 2, grade
    )
    weight[is_disc] = p["disc_demand"] * LATTICE_CELL * p["h_disc"] ** 2
    return dict(
        pts=pts,
        nbr=nbr,
        nlen=nlen,
        glen=glen,
        foveal_log=foveal_log,
        raphe_sys=raphe_sys,
        weight=weight,
        src=src,
        dst=dst,
        is_disc=is_disc,
    )


def _mesh_path(
    start: int,
    target: np.ndarray,
    mesh: dict[str, Any],
    taken: np.ndarray,
    other: np.ndarray | None = None,
) -> list[int]:
    """Walk along mesh edges of the nerve head from ``start`` towards ``target`` over
    sites not yet taken, for as long as every step comes closer.

    With ``other`` (sites of the other system's nerve-head vessels) the walk may cross
    that system but never runs along it: no step from one of its sites to the next.
    """
    pts, nbr = mesh["pts"], mesh["nbr"]
    path, here = [start], start
    while True:
        candidates = nbr[here][nbr[here] >= 0]
        candidates = candidates[~taken[candidates] & mesh["is_disc"][candidates]]
        if other is not None and other[here]:
            candidates = candidates[~other[candidates]]
        if len(candidates) == 0:
            return path
        distance = np.hypot(*(pts[candidates] - target).T)
        best = int(candidates[distance.argmin()])
        if distance.min() >= np.hypot(*(pts[here] - target)) - 1e-9:
            return path
        path.append(best)
        here = best


# ----------------------------------------------------------------------------
# flow and pressure on a forest of parent pointers
# ----------------------------------------------------------------------------
class Tree:
    """One of the two vascular systems living on the plexus.

    ``par[i]`` is the site through which site ``i`` is perfused (-1 for the root and
    for sites the system has not reached) and ``pk[i]`` the column of that site among
    the neighbours of ``i``. ``attached[i]`` says whether the system has reached the
    site, ``flow[i]`` is the demand downstream of the channel (par[i], i) in mm^2 of
    tissue and ``pressure[i]`` the pressure drop from the root, infinite where the
    system has not arrived. ``fixed`` marks the sites of the prescribed vessels of the
    nerve head, which never select another channel, and ``raphe[i, k]`` the mesh edges
    that cross the watershed of the system.
    """

    def __init__(self, n_nodes: int, root: int, raphe: np.ndarray) -> None:
        self.par = np.full(n_nodes, -1, dtype=np.int64)
        self.pk = np.zeros(n_nodes, dtype=np.int64)
        self.attached = np.zeros(n_nodes, bool)
        self.attached[root] = True
        self.root = root
        self.flow = np.zeros(n_nodes)
        self.pressure = np.full(n_nodes, np.inf)
        self.pressure[root] = 0.0
        self.fixed = np.zeros(n_nodes, bool)
        self.fixed[root] = True
        self.raphe = raphe


def _gradient(flow: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """Pressure drop per unit hydraulic length of a channel that carries ``flow``: the
    conductance of a channel has adapted to the flow through it."""
    return (1.0 + flow / p["q0"]) ** (-p["alpha"])


def _edge_gradient(
    flow: np.ndarray,
    raphe: np.ndarray,
    p: dict[str, Any],
    gain: np.ndarray | None = None,
    foveal_log: np.ndarray | None = None,
) -> np.ndarray:
    """Pressure drop per unit hydraulic length of particular edges carrying ``flow``.

    An edge across the watershed of the system (``raphe``) is a capillary link between
    its superior and its inferior half. Its resistance rises steeply with the flow
    asked of it, so the capillary bed at the end of a twig may reach across and a
    vessel may not.

    ENGINE STUDY: ``gain`` (per site, ``fine_gain`` times how far the rule holds there)
    raises the gradient of channels of little flow round the fovea, and ``foveal_log``
    (per edge) takes a share of the foveal template from the channels below
    ``template_q``. With both None this is the function of the package.
    """
    across = p["raphe_base"] + (flow / p["raphe_q"]) ** p["raphe_power"]
    gradient = _gradient(flow, p) * np.where(raphe, across, 1.0)
    if gain is not None:
        gradient = gradient * (1.0 + gain / (1.0 + (flow / p["fine_q"]) ** p["fine_power"]))
    if foveal_log is not None:
        thin = 1.0 - np.clip(flow / p["template_q"], 0.0, 1.0)
        gradient = gradient * np.exp(-(1.0 - p["template_thin"]) * thin * foveal_log)
    return gradient


def _study_of(study: dict[str, Any] | None, rows: Any, column: Any = None, wide: bool = False):
    """ENGINE STUDY: the two arguments of :func:`_edge_gradient` for the sites ``rows``:
    for the supply channel of each (``column`` is its column among the neighbours) or,
    with ``wide``, for all the edges of each."""
    if study is None:
        return None, None
    gain, foveal_log = study["gain"], study["foveal_log"]
    if gain is not None:
        gain = gain[rows][:, None] if wide else gain[rows]
    if foveal_log is not None:
        foveal_log = foveal_log[rows] if wide else foveal_log[rows, column]
    return gain, foveal_log


def _path_sum(par: np.ndarray, cost: np.ndarray) -> np.ndarray:
    """Sum of ``cost`` over every site and its ancestors, by pointer doubling."""
    has_parent = par >= 0
    ancestor = np.where(has_parent, par, np.arange(len(par)))
    total = cost.copy()
    while has_parent[ancestor].any():
        total = total + total[ancestor]
        ancestor = ancestor[ancestor]
    return total


def _flows_and_pressures(
    par: np.ndarray,
    weight: np.ndarray,
    attached: np.ndarray,
    edge_unit: np.ndarray,
    raphe: np.ndarray,
    p: dict[str, Any],
    gain: np.ndarray | None = None,
    foveal_log: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Flow through the supply channel of every site and the pressure drop from the root.

    ``edge_unit`` is the hydraulic length of the supply channel of each site times its
    penalty and ``raphe`` says whether that channel crosses the watershed.
    """
    n_nodes = len(par)
    has_parent = par >= 0
    # Subtree sums by doubling: after k rounds ``flow`` holds the demand of the
    # descendants fewer than 2**k edges below and ``jump`` the ancestor 2**k edges above.
    flow = np.where(attached, weight, 0.0)
    jump = par.copy()
    for _ in range(40):
        below = np.flatnonzero(jump >= 0)
        if len(below) == 0:
            break
        flow = flow + np.bincount(jump[below], weights=flow[below], minlength=n_nodes)
        jump = np.r_[jump, -1][jump]
    else:
        raise RuntimeError("cycle in a vessel tree")
    cost = np.zeros(n_nodes)
    cost[has_parent] = edge_unit[has_parent] * _edge_gradient(
        flow[has_parent],
        raphe[has_parent],
        p,
        None if gain is None else gain[has_parent],
        None if foveal_log is None else foveal_log[has_parent],
    )
    pressure = _path_sum(par, cost)
    pressure[~attached] = np.inf
    return flow, pressure


def _update(
    tree: Tree,
    mesh: dict[str, Any],
    pen: np.ndarray,
    p: dict[str, Any],
    study: dict[str, Any] | None = None,
) -> None:
    """Bring the flows and pressures of a system up to date with its channels."""
    rows = np.arange(len(tree.par))
    unit = mesh["nlen"][rows, tree.pk] * pen[rows, tree.pk]
    gain, foveal_log = _study_of(study, rows, tree.pk)
    tree.flow, tree.pressure = _flows_and_pressures(
        tree.par,
        mesh["weight"],
        tree.attached,
        unit,
        tree.raphe[rows, tree.pk],
        p,
        gain,
        foveal_log,
    )


# ----------------------------------------------------------------------------
# artery and vein
# ----------------------------------------------------------------------------
def _avoidance(
    other_flow: np.ndarray,
    nbr: np.ndarray,
    p: dict[str, Any],
    beta_share: float,
    relief: np.ndarray,
) -> np.ndarray:
    """Resistance factor of every plexus edge due to the vessels of the other system.

    ``other_flow`` is the flow of the other system at every site. An edge that touches
    one of its vessels is penalised with ``beta_touch`` and one that runs along it
    with ``beta_share``. ``relief`` (0 next to the disc, 1 away from it) scales the
    first: around the nerve head the trunks of the two systems are bundled and cannot
    keep out of each other's way.
    """
    on = other_flow >= p["q_vessel"]
    on_pad = np.r_[on, False]
    halo = np.where(on, 1.0, p["halo"] * on_pad[nbr].any(axis=1))
    halo_pad = np.r_[halo, 0.0]
    pen = 1.0 + p["beta_touch"] * relief[:, None] * np.maximum(halo[:, None], halo_pad[nbr])
    pen += beta_share * (on[:, None] & on_pad[nbr])
    return pen


def _couple_lanes(
    other_flow: np.ndarray,
    own_flow: np.ndarray,
    nbr: np.ndarray,
    p: dict[str, Any],
    couple: np.ndarray,
) -> np.ndarray:
    """Resistance factor of every plexus edge that lets trunks run as couples.

    The lane beside a trunk of the other system is made of the edges whose two ends
    are next to the trunk without being on a vessel of that system. Its resistance is
    lowered where ``couple`` says that couples form (1 next to the disc, 0 away from
    it), for a site that carries flow of its own.
    """
    on = other_flow >= p["q_vessel"]
    trunk = other_flow >= p["q_pair"]
    beside = np.r_[trunk, False][nbr].any(axis=1) & ~on
    lane = beside[:, None] & np.r_[beside, False][nbr]
    gain = p["pair_gain"] * np.clip(own_flow / p["q_pair_own"], 0.0, 1.0)
    gain = gain * couple
    return np.where(lane, 1.0 - gain[:, None], 1.0)


def shared_sites(trees: dict[int, Tree], p: dict[str, Any]) -> np.ndarray:
    """Plexus sites whose venous vessel edge is also an arterial vessel edge.

    A vessel is here, as in :func:`_avoidance`, a channel that carries at least
    ``q_vessel``. The node table draws channels from the smaller ``q_min`` of the
    geometry on, so a thinner vessel of the table may lie in the same plexus edge as a
    vessel of the other system.
    """
    artery, vein = trees[ARTERY], trees[VEIN]
    n = len(artery.par)
    rows = np.arange(n)
    vessel_a = artery.attached & (artery.flow >= p["q_vessel"]) & (artery.par >= 0)
    vessel_v = vein.attached & (vein.flow >= p["q_vessel"]) & (vein.par >= 0)
    key_a = (
        np.minimum(rows, artery.par)[vessel_a] * n + np.maximum(rows, artery.par)[vessel_a]
    )
    idx = np.flatnonzero(vessel_v)
    key_v = np.minimum(idx, vein.par[idx]) * n + np.maximum(idx, vein.par[idx])
    return idx[np.isin(key_v, key_a)]


# ----------------------------------------------------------------------------
# supply and drainage
# ----------------------------------------------------------------------------
def _attach(
    tree: Tree,
    vascular: np.ndarray,
    mesh: dict[str, Any],
    pen: np.ndarray,
    p: dict[str, Any],
    study: dict[str, Any] | None = None,
) -> int:
    """Sites that the plexus has entered take their first supply channel: the one with
    the least pressure drop from the root. Returns how many did."""
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    new = np.flatnonzero(vascular & ~tree.attached)
    if len(new) == 0:
        return 0
    press_pad = np.r_[tree.pressure, np.inf]
    gradient = _edge_gradient(
        mesh["weight"][new][:, None], tree.raphe[new], p, *_study_of(study, new, wide=True)
    )
    candidate = press_pad[nbr[new]] + nlen[new] * pen[new] * gradient
    k = candidate.argmin(axis=1)
    reachable = np.isfinite(candidate[np.arange(len(new)), k])
    new, k = new[reachable], k[reachable]
    tree.par[new] = nbr[new, k]
    tree.pk[new] = k
    tree.attached[new] = True
    return len(new)


def _remodel(
    tree: Tree,
    mesh: dict[str, Any],
    pen: np.ndarray,
    p: dict[str, Any],
    rng: np.random.Generator,
    plastic: np.ndarray,
    carry: float = 0.0,
    study: dict[str, Any] | None = None,
    territory: np.ndarray | None = None,
) -> None:
    """Plastic sites select their supply channel again from the pressures that their
    neighbours feel.

    A site moves to the neighbour through which its pressure would be lowest, if that
    is lower than its present pressure by more than the hysteresis. Only neighbours at
    a lower pressure than its own are considered, which keeps the tree a tree.

    With ``carry`` > 0 the sweep is for channels that carry at least that flow, and it
    looks ahead: a neighbour is judged by the pressure it would feel if its own supply
    path carried that flow too (every channel of the path taken at no less than
    ``carry``), which is what happens once the channel has moved over. A small trunk
    next to a large one can then join it across a few capillary-level sites.

    BOUNDED STAGE: with ``territory`` (a label per site) a site considers only the
    neighbours that carry its own label. With None this is the function of the package.
    """
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    n_nodes = len(tree.par)
    every = np.arange(n_nodes)
    movable = tree.attached & (tree.par >= 0) & plastic
    if carry > 0:
        unit = nlen[every, tree.pk] * pen[every, tree.pk]
        gradient = _edge_gradient(
            np.maximum(tree.flow, carry),
            tree.raphe[every, tree.pk],
            p,
            *_study_of(study, every, tree.pk),
        )
        cost = np.where(tree.par >= 0, unit * gradient, 0.0)
        press = np.where(tree.attached, _path_sum(tree.par, cost), np.inf)
        movable &= tree.flow >= carry
    else:
        press = tree.pressure
    rows = np.flatnonzero(movable & (rng.random(n_nodes) < p["p_switch"]))
    if len(rows) == 0:
        return
    press_pad = np.r_[press, np.inf]
    neighbour = press_pad[nbr[rows]]
    candidate = neighbour + nlen[rows] * pen[rows] * _edge_gradient(
        tree.flow[rows][:, None], tree.raphe[rows], p, *_study_of(study, rows, wide=True)
    )
    candidate[~(neighbour < press[rows][:, None] - 1e-12)] = np.inf
    if territory is not None:
        candidate[np.r_[territory, -1][nbr[rows]] != territory[rows][:, None]] = np.inf
    k = candidate.argmin(axis=1)
    best = candidate[np.arange(len(rows)), k]
    own_drop = press[rows] - press[tree.par[rows]]
    switch = (
        (k != tree.pk[rows]) & np.isfinite(best) & (best < press[rows] - p["eta"] * own_drop)
    )
    moved, k = rows[switch], k[switch]
    tree.par[moved] = nbr[moved, k]
    tree.pk[moved] = k


def _plastic(state: dict[str, Any], tree: Tree, age: np.ndarray) -> np.ndarray:
    """Which sites of a system may still select another supply channel.

    ``age`` is the front advance, mm, since the plexus entered each site. A channel
    consolidates the earlier the more flow it carries; later in the late field, whose
    feeders are to merge; latest next to the disc, where the first trunks sort
    themselves into couples; and early in the foveal core, whose twigs stay fine, at
    an age that differs from place to place. The prescribed vessels of the nerve head
    never move.
    """
    p = state["params"]
    mature = tree.flow >= p["q_mature"]
    limit = np.where(mature, p["plastic_age_vessel"], p["plastic_age"])
    limit = np.where(state["core"], np.minimum(limit, state["core_plastic_age"]), limit)
    limit = np.where(state["field"], np.maximum(limit, p["plastic_age_field"]), limit)
    plastic = age < np.maximum(limit, p["plastic_age_proximal"] * state["proximal"])
    plastic &= ~state["core"] | (age < state["core_plastic_age"])
    plastic &= ~tree.fixed
    return plastic


# ----------------------------------------------------------------------------
# the eye before its retinal vessels
# ----------------------------------------------------------------------------
def _enclosed(blocked: np.ndarray, mesh: dict[str, Any]) -> np.ndarray:
    """Sites that the plexus cannot reach from the nerve head without entering
    ``blocked`` sites: those sites themselves and the pockets that they enclose."""
    src, dst = mesh["src"], mesh["dst"]
    n_nodes = len(blocked)
    link = ~blocked[src] & ~blocked[dst]
    graph = csr_matrix(
        (np.ones(int(link.sum())), (src[link], dst[link])), shape=(n_nodes, n_nodes)
    )
    label = connected_components(graph, directed=False)[1]
    return label != label[np.flatnonzero(mesh["is_disc"])[0]]


def _smooth_field(rng: np.random.Generator, nbr: np.ndarray, rounds: int) -> np.ndarray:
    """A random field of unit variance over the sites that neighbours share: white
    noise, averaged with that of the neighbours ``rounds`` times."""
    field = rng.normal(0, 1, len(nbr))
    for _ in range(rounds):
        field = 0.5 * field + 0.5 * np.where(nbr >= 0, np.r_[field, 0.0][nbr], 0.0).sum(
            axis=1
        ) / np.maximum((nbr >= 0).sum(axis=1), 1)
    return field / field.std()


def _competence(
    p: dict[str, Any], anat: dict[str, Any], mesh: dict[str, Any], rough: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """How readily the plexus enters each site, and the sites of the two late regions.

    Returns the competence of every site (the speed of a fully supplied front there,
    relative to open retina), the sites of the foveal core and those of the whole late
    field, of which the core is the innermost part. Both regions have a ragged edge,
    which the smooth random field ``rough`` gives them.
    """
    pts = mesh["pts"]
    late = _late_field(pts, anat, p)
    competence = 1.0 - p["slow_kappa"] * late
    ellipse = anat["core"]
    core_radius = np.hypot(
        (pts[:, 0] - ellipse["center"][0]) / ellipse["axes"][0],
        (pts[:, 1] - ellipse["center"][1]) / ellipse["axes"][1],
    )
    core = (core_radius < 1.0 + p["core_roughness"] * rough) & ~mesh["is_disc"]
    core |= _enclosed(core, mesh)
    field = ((late > 0.5 + p["zone_roughness"] * rough) & ~mesh["is_disc"]) | core
    field |= _enclosed(field, mesh)

    # beside the disc the plexus spreads fast in a sector above and a sector below the
    # nerve head, each leaning to the temporal side, and slowly nasal and temporal of it
    offset = pts - anat["disc"]
    distance = np.hypot(offset[:, 0], offset[:, 1])
    lean = np.where(offset[:, 1] >= 0, anat["pole_lean"][0], anat["pole_lean"][1])
    along_pole = (
        -np.sin(lean) * offset[:, 0] + np.cos(lean) * np.abs(offset[:, 1])
    ) / np.maximum(distance, 1e-9)
    beside = np.clip(1.0 - along_pole**2, 0.0, 1.0) ** (p["polar_power"] / 2.0)
    nasal = offset[:, 0] > 0
    extent = np.where(nasal, p["polar_reach_nasal"], p["polar_reach"])
    near = np.exp(-((np.maximum(distance - anat["disc_radius"], 0.0) / extent) ** 2))
    loss = np.where(nasal, p["polar_bias_nasal"], p["polar_bias"])
    competence *= 1.0 - loss * beside * near
    competence[mesh["is_disc"]] = p["disc_competence"]
    return competence, core, field


def _lay_vessel(tree: Tree, path: list[int], mesh: dict[str, Any], resistance: float) -> None:
    """Make the sites along ``path`` a prescribed vessel of ``tree``: the hydraulic
    length of its channels is multiplied by ``resistance``."""
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    for parent, child in zip(path[:-1], path[1:]):
        to_parent = int(np.flatnonzero(nbr[child] == parent)[0])
        to_child = int(np.flatnonzero(nbr[parent] == child)[0])
        tree.par[child] = parent
        tree.pk[child] = to_parent
        tree.attached[child] = True
        tree.fixed[child] = True
        nlen[child, to_parent] *= resistance
        nlen[parent, to_child] *= resistance


def _nerve_head_vessels(anat: dict[str, Any], mesh: dict[str, Any]) -> dict[int, Tree]:
    """The two vascular systems with the vessels that they have before the retina is
    vascularised: the plan of the nerve head, laid along mesh edges on the disc.

    Every planned vessel is a walk over sites of the disc from a site of its system
    towards the place on the rim where it is to end (:func:`_mesh_path`). The main
    branches of both systems are laid first, then the side branches and thin vessels,
    then the fine twigs. A vessel never steps on a site of its own system; it may cross
    the other system but not run along it. All but the vessels that may run through the
    cup first try a way round the part of it that their system stays out of, and take
    one through the cup only if that way does not arrive.
    """
    pts = mesh["pts"]
    n_nodes = len(pts)
    disc, disc_radius = anat["disc"], anat["disc_radius"]
    disc_sites = np.flatnonzero(mesh["is_disc"])
    nearest = cKDTree(pts[disc_sites])
    taken = np.zeros(n_nodes, bool)
    trees = {}
    for vessel_type in (ARTERY, VEIN):
        order = nearest.query(anat["roots"][vessel_type], k=min(8, len(disc_sites)))[1]
        root = int(next(disc_sites[j] for j in order if not taken[disc_sites[j]]))
        taken[root] = True
        trees[vessel_type] = Tree(n_nodes, root, mesh["raphe_sys"][vessel_type])
    inner = np.hypot(*(pts - disc).T) < INNER_DISC * disc_radius
    from_cup = np.hypot(*(pts - anat["cup_center"]).T)
    laid: dict[int, dict[int, list[int]]] = {ARTERY: {}, VEIN: {}}
    for kinds in LAYING_ORDER:
        for vessel_type in (ARTERY, VEIN):
            tree, other = trees[vessel_type], trees[OTHER[vessel_type]].fixed
            in_cup = from_cup < anat["cup_keep_out"][vessel_type] * anat["cup_radius"]
            paths = laid[vessel_type]
            for number, ray in enumerate(anat["rays"][vessel_type]):
                if ray["kind"] not in kinds:
                    continue
                angle = np.deg2rad(ray["angle"])
                target = disc + ray["reach"] * disc_radius * np.array(
                    [np.cos(angle), np.sin(angle)]
                )
                candidates = _starting_sites(ray["start"], tree, paths, target, pts, inner)
                if ray["kind"] == "stem":
                    target = pts[tree.root] + ray["fraction"] * (target - pts[tree.root])
                if ray["kind"] in THROUGH_THE_CUP:
                    barriers = [tree.fixed]
                else:
                    barriers = [tree.fixed | in_cup, tree.fixed]
                paths[number] = _walk_towards(
                    target, candidates, mesh, barriers, other, ARRIVED * disc_radius
                )
                _lay_vessel(tree, paths[number], mesh, ray["resistance"])
    return trees


def _starting_sites(
    start: tuple,
    tree: Tree,
    paths: dict[int, list[int]],
    target: np.ndarray,
    pts: np.ndarray,
    inner: np.ndarray,
) -> list[int]:
    """Sites of ``tree`` from which a planned vessel may set out for ``target``, in the
    order in which they are to be tried.

    ``start`` is where the plan has the vessel leave (:func:`_nerve_head_plan`),
    ``paths`` are the vessels of its system that have been laid and ``inner`` marks the
    sites of the inner disc. A vessel that is to leave one too short to be left sets out
    from where the central vessel surfaces.
    """
    parent = paths.get(start[1], []) if len(start) > 1 else []
    if start[0] == "end" and len(parent) > 1:
        return [parent[-1]]
    if start[0] == "along" and len(parent) > 2:
        return [parent[max(1, int(round(start[2] * (len(parent) - 1))))]]
    own = np.flatnonzero(tree.fixed)
    if start[0] == "near":
        pool = own[inner[own]]
    else:
        pool = own[np.hypot(*(pts[own] - pts[tree.root]).T) < ROOT_REACH]
    closest_first = np.argsort(np.hypot(*(pts[pool] - target).T))
    return list(pool[closest_first][:STARTING_SITES])


def _walk_towards(
    target: np.ndarray,
    candidates: list[int],
    mesh: dict[str, Any],
    barriers: list[np.ndarray],
    other: np.ndarray,
    near_enough: float,
) -> list[int]:
    """The walk over the nerve head that ends nearest to ``target``.

    The ``candidates`` are tried as starting sites in their order, until one of them
    gives a walk of more than one step. Each of ``barriers`` marks sites that a walk may
    not enter: the second is tried only if no walk with the first ends within
    ``near_enough`` of the target. Without a walk of at least one step the result is
    empty.
    """
    best: list[int] = []
    short = np.inf
    for blocked in barriers:
        for site in candidates:
            path = _mesh_path(int(site), target, mesh, blocked, other)
            remaining = float(np.hypot(*(mesh["pts"][path[-1]] - target)))
            if len(path) > 1 and remaining < short:
                best, short = path, remaining
            if len(path) > 2:
                break
        if short < near_enough:
            break
    return best


def _ramp(distance: np.ndarray, bounds: tuple[float, float]) -> np.ndarray:
    """0 up to the first bound, 1 from the second, linear in between."""
    lo, hi = bounds
    return np.clip((distance - lo) / (hi - lo), 0.0, 1.0)


def _rim(region: np.ndarray, mesh: dict[str, Any]) -> np.ndarray:
    """Sites outside ``region`` that have a neighbour inside it."""
    src, dst = mesh["src"], mesh["dst"]
    rim = np.zeros(len(region), bool)
    rim[src[region[dst] & ~region[src]]] = True
    return rim


def init_state(seed: int, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """The eye of ``seed`` before its retina is vascularised.

    ``seed`` is a whole number that is not negative. ``params`` overrides entries of
    ``PARAMS``; a name that ``PARAMS`` does not have is an error. The state holds the
    anatomy, the tissue and the two vascular systems, which so far consist of the
    vessels on the nerve head. The package docstring lists the entries that code
    outside the engine may rely on; the others belong to this module:

    ``mesh``, ``rng``
        The plexus (:func:`build_plexus`) and the random numbers of this eye.
    ``competence``
        How readily the plexus enters each site.
    ``core``, ``core_rim``, ``core_open``, ``core_reach``, ``wave_distance``
        The sites of the foveal core, the sites that border it from outside, whether
        the plexus has grown round it, and what the wave of maturation needs: the
        greatest distance of a core site from the fovea, and for every site the
        distance at which the wave finds it, which is its distance from the fovea and
        an irregularity.
    ``core_plastic_age``
        Per site, the front advance (mm) after which a channel of the foveal core no
        longer selects again.
    ``field``, ``field_rim``, ``field_open``
        The same as the first three of the core for the late field outside the core.
    ``relief``, ``proximal``, ``couple``
        Per site, from 0 to 1: how far the two systems avoid each other there, how far
        the site is next to the disc, where trunks settle late, and how far trunks run
        as couples there.
    ``vascular``, ``vascular_time``, ``progress``, ``last_arrival``
        Whether the plexus has entered each site and at which front advance (mm), how
        much of the way into each site the front has covered, and the front advance at
        which the last site was entered.

    Development adds ``core_open_time``, the front advance at which the core opened,
    and at its end ``shared_edges_left`` (:func:`_finish`), which the package docstring
    describes.
    """
    if seed < 0:
        raise ValueError(f"The seed of an eye is a whole number from 0 up, got {seed}.")
    with np.errstate(all="ignore"):
        return _init_state(seed, parameters(params))


def _init_state(seed: int, p: dict[str, Any]) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    anat = anatomy(rng, p)
    mesh = build_plexus(rng, p, anat)
    pts = mesh["pts"]
    rough = _smooth_field(rng, mesh["nbr"], 2)
    settling = _smooth_field(rng, mesh["nbr"], 4)
    competence, core, field = _competence(p, anat, mesh, rough)
    trees = _nerve_head_vessels(anat, mesh)

    # the plexus exists at the start on the vessels of the nerve head, on the sites of
    # the disc next to them and round the place where the central vessels surface, so
    # that both systems can attach to it
    prescribed = trees[ARTERY].fixed | trees[VEIN].fixed
    beside = np.r_[prescribed, False][mesh["nbr"]].any(axis=1) & mesh["is_disc"]
    at_the_roots = np.hypot(*(pts - anat["hub"]).T) < ROOT_PLEXUS
    vascular = prescribed | beside | (at_the_roots & mesh["is_disc"])

    from_disc = np.hypot(pts[:, 0] - anat["disc"][0], pts[:, 1] - anat["disc"][1])
    from_fovea = np.hypot(pts[:, 0], pts[:, 1])
    relief = _ramp(from_disc, p["disc_relief"])
    couples_from = p["pair_reach"][0]
    couples_to = max(anat["eye"]["couple_reach"], couples_from + 0.5)
    state = dict(
        seed=seed,
        params=p,
        rng=rng,
        anat=anat,
        mesh=mesh,
        pts=pts,
        trees=trees,
        competence=competence,
        core=core,
        core_rim=_rim(core, mesh),
        core_open=False,
        field=field & ~core,
        field_rim=_rim(field, mesh),
        field_open=False,
        relief=relief,
        proximal=1.0 - _ramp(from_disc, p["proximal_radius"]),
        couple=1.0 - _ramp(from_disc, (couples_from, couples_to)),
        vascular=vascular,
        vascular_time=np.where(vascular, 0.0, np.inf),
        progress=np.zeros(len(pts)),
        wave_distance=from_fovea + p["wave_roughness"] * rough,
        core_plastic_age=p["plastic_age_macula"]
        * np.exp(
            p["plastic_macula_sd"] * np.clip(settling, -VARIATION_LIMIT, VARIATION_LIMIT)
        ),
        core_reach=float(from_fovea[core].max()) if core.any() else 0.0,
        step=0,
        time_days=0.0,
        done=False,
        last_arrival=0.0,
    )
    # ENGINE STUDY: where the law of the fine vessels holds, and what of it holds while
    # the eye develops. With the defaults both entries are None and nothing below acts.
    lo, hi = p["fine_reach"]
    t = np.clip((from_fovea - lo) / (hi - lo), 0.0, 1.0)
    fine_gain = p["fine_gain"] * (1.0 - t * t * (3 - 2 * t)) if p["fine_gain"] > 0 else None
    state["study_closing"] = (
        dict(gain=fine_gain, foveal_log=None, region=from_fovea < hi)
        if p["refine_rounds"] > 0
        else None
    )
    during = dict(
        gain=fine_gain if p["fine_during"] else None,
        foveal_log=mesh["foveal_log"] if p["template_thin"] != 1.0 else None,
    )
    state["study"] = during if any(v is not None for v in during.values()) else None
    for vessel_type in (ARTERY, VEIN):
        pen = _avoidance(
            trees[OTHER[vessel_type]].flow, mesh["nbr"], p, p["beta_share"], relief
        )
        _update(trees[vessel_type], mesh, pen, p, state["study"])
    return state


# ----------------------------------------------------------------------------
# development
# ----------------------------------------------------------------------------
def _competence_now(state: dict[str, Any], now: float) -> np.ndarray:
    """The competence of every site at this moment, and the opening of the late field
    and of the foveal core once the plexus has grown round them."""
    p = state["params"]
    vascular = state["vascular"]
    if not state["core_open"] and vascular[state["core_rim"]].all():
        state["core_open"] = True
        state["core_open_time"] = now
    competence = state["competence"]
    if not state["field_open"]:
        if vascular[state["field_rim"]].all() or p["outer_early"] >= 1.0:
            state["field_open"] = True
        else:
            competence = np.where(state["field"], competence * p["outer_early"], competence)
    if state["field_open"]:
        competence = np.where(
            state["field"], np.maximum(competence, p["field_speed"]), competence
        )
    if state["core_open"]:
        # the core matures towards the fovea: a site becomes competent when the wave,
        # which starts at the far end of the core, has come in to where it finds the site
        wave = state["core_reach"] - p["macula_wave"] * (now - state["core_open_time"])
        ripe = (state["wave_distance"] >= wave) if p["macula_wave"] > 0 else True
        return np.where(state["core"], np.where(ripe, p["macula_speed"], 0.0), competence)
    return np.where(state["core"], 0.0, competence)


def _colonise(state: dict[str, Any], now: float) -> bool:
    """Supply-limited spread of the plexus by one step.

    An unvascularised site gains progress from the best supplied of its perfused
    neighbours and joins the plexus when it has covered the edge between them. Returns
    whether there was tissue for the plexus to enter.
    """
    p, mesh, trees = state["params"], state["mesh"], state["trees"]
    nbr = mesh["nbr"]
    vascular = state["vascular"]
    competence = _competence_now(state, now)
    perfused = vascular & trees[ARTERY].attached & trees[VEIN].attached
    front = np.flatnonzero(
        ~vascular & (competence > 0) & np.r_[perfused, False][nbr].any(axis=1)
    )
    if len(front) == 0:
        if state["step"] <= PATIENCE_STEPS or (state["field_open"] and state["core_open"]):
            return False
        # nothing else is left to grow: a region that is still waiting opens, the late
        # field before the core
        if not state["field_open"]:
            state["field_open"] = True
        else:
            state["core_open"] = True
            state["core_open_time"] = now
        state["last_arrival"] = now
        return True
    in_core = state["core"][front]
    # perfusion of a site: the flow of the channel that feeds it, read a fixed number
    # of sites upstream (the smaller of the artery and the vein side)
    sites = np.arange(len(vascular))
    upstream = np.full(len(vascular), np.inf)
    for tree in trees.values():
        parent = np.where(tree.par >= 0, tree.par, sites)
        ancestor = parent.copy()
        for _ in range(p["supply_hops"] - 1):
            ancestor = parent[ancestor]
        upstream = np.minimum(upstream, tree.flow[ancestor])
    feeder = np.r_[np.where(perfused, upstream, -1.0), -1.0][nbr[front]]
    best = feeder.max(axis=1)
    # the best supplied part of the front of the open retina sets the pace
    reference = (
        np.quantile(best[~in_core], 1.0 - p["supply_reference"]) if (~in_core).any() else 1.0
    )
    if reference > 0:
        relative = (np.maximum(feeder, 0.0) / reference) ** p["supply_beta"]
        supply = np.clip(relative, p["supply_floor"], 1.0)
    else:  # nothing carries flow yet: no site is better supplied than another
        supply = np.ones_like(feeder)
    supply[feeder < 0] = 0.0
    supply[in_core] = np.where(supply[in_core] > 0, 1.0, 0.0)  # the core fills at its pace
    rate = (supply / mesh["glen"][front]).max(axis=1)
    state["progress"][front] += p["dt"] * competence[front] * rate
    new = front[state["progress"][front] >= 1.0]
    vascular[new] = True
    state["vascular_time"][new] = now
    if len(new):
        state["last_arrival"] = now
    return True


def step(state: dict[str, Any]) -> bool:
    """Advance development by one time step. Returns False once development is complete.

    The plexus spreads; then each vascular system in turn (the artery first in odd
    steps, the vein in even ones) senses the vessels of the other, attaches the sites
    that the plexus has entered and lets its plastic sites select their supply channels
    again, in ``sweeps_per_step`` sweeps and one look-ahead sweep.
    """
    if state["done"]:
        return False
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    nbr = mesh["nbr"]
    state["step"] += 1
    state["time_days"] = state["step"] * (p["dt"] / p["front_speed_mm_per_day"])
    now = state["step"] * p["dt"]
    with np.errstate(all="ignore"):
        growing = _colonise(state, now)
        age = now - state["vascular_time"]
        for vessel_type in (ARTERY, VEIN) if state["step"] % 2 else (VEIN, ARTERY):
            tree, other = trees[vessel_type], trees[OTHER[vessel_type]]
            plastic = _plastic(state, tree, age)
            pen = _avoidance(other.flow, nbr, p, p["beta_share"], state["relief"])
            pen = pen * _couple_lanes(other.flow, tree.flow, nbr, p, state["couple"])
            study = state["study"]
            for _ in range(ATTACH_ROUNDS):
                if _attach(tree, state["vascular"], mesh, pen, p, study) == 0:
                    break
                _update(tree, mesh, pen, p, study)
            for _ in range(p["sweeps_per_step"]):
                _remodel(tree, mesh, pen, p, rng, plastic, study=study)
                _update(tree, mesh, pen, p, study)
            levels = p["carry_levels"]
            if len(levels):
                _remodel(
                    tree,
                    mesh,
                    pen,
                    p,
                    rng,
                    plastic,
                    levels[state["step"] % len(levels)],
                    study=study,
                )
                _update(tree, mesh, pen, p, study)
        settled = not growing and now - state["last_arrival"] >= p["settle"]
        if settled or state["step"] >= p["max_steps"]:
            _finish(state)
            state["done"] = True
    return not state["done"]


def _finish(state: dict[str, Any]) -> None:
    """Closing development: venous vessels leave the plexus edges of arterial vessels.

    A vessel is a channel that carries at least ``q_vessel`` (:func:`shared_sites`).
    The venous sites whose channel lies in the edge of an arterial vessel select again,
    whatever their age, under a resistance that drives them out of it, for a few
    rounds. One that cannot leave stays where it is, with everything it drains: a
    prescribed vessel of the nerve head never moves, and a site may have no other
    neighbour at a lower pressure. ``state["shared_edges_left"]`` is the number of
    edges that are left so.
    """
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    artery, vein = trees[ARTERY], trees[VEIN]
    nbr = mesh["nbr"]
    study = state["study"]
    # BOUNDED STAGE: the bounded stage follows the closing step, so that what it holds
    # is the eye as development leaves it; the stage as studied comes before the step
    bounded = bool(p["refine_bound"]) and state.get("study_closing") is not None
    refined = False if bounded else _refine(state)
    unshared = False
    for _ in range(UNSHARING_ROUNDS):
        shared = shared_sites(trees, p)
        if len(shared) == 0:
            break
        pen = _avoidance(artery.flow, nbr, p, UNSHARING_PENALTY, state["relief"])
        _update(vein, mesh, pen, p, study)
        only = np.zeros(len(vein.par), bool)
        only[shared] = True
        only &= ~vein.fixed
        _remodel(vein, mesh, pen, dict(p, p_switch=1.0), rng, only, study=study)
        _update(vein, mesh, pen, p, study)
        unshared = True
    state["shared_edges_left"] = int(len(shared_sites(trees, p)))
    if bounded:
        refined = _refine(state)
        state["shared_edges_left"] = int(len(shared_sites(trees, p)))
    if unshared or refined:
        # the venous pressures are those under the resistance of the rounds: back to
        # the pressures that the rules of development give
        pen = _avoidance(artery.flow, nbr, p, p["beta_share"], state["relief"])
        pen = pen * _couple_lanes(artery.flow, vein.flow, nbr, p, state["couple"])
        _update(vein, mesh, pen, p, study)
    if refined:
        pen = _avoidance(vein.flow, nbr, p, p["beta_share"], state["relief"])
        pen = pen * _couple_lanes(vein.flow, artery.flow, nbr, p, state["couple"])
        _update(artery, mesh, pen, p, study)


def _refine(state: dict[str, Any]) -> bool:
    """ENGINE STUDY: a closing stage in which the thin channels round the fovea select again.

    For ``refine_rounds`` rounds, each system in turn: the sites within the reach of the
    law of the fine vessels whose channel carries less than ``refine_below`` select
    their channel again, whatever their age, under that law (``fine_gain``) and with
    the share ``refine_template`` of the foveal template for the channels below
    ``template_q`` (by their flow, as ``template_thin`` does while the eye develops);
    then one look-ahead sweep at a level of ``refine_carry``. A channel that carries ``refine_below`` or more at
    that moment keeps its course; its flow is the demand that hangs on it, as always.
    The prescribed vessels of the nerve head never move. Returns whether the stage ran.

    BOUNDED STAGE (``refine_bound`` 1 or 2; the stage then follows the closing step of
    :func:`_finish`): a channel that carries ``refine_below`` or more when the stage
    begins is held, on its channel and in its flow. Without a slack every other site
    selects only among the neighbours that hang on the same held channel as itself
    (:func:`_territories`), so the sites that hang on a held channel stay the same sites.
    With ``refine_slack`` a site may select any neighbour, and the moves of a sweep that
    take the flow of a held channel out of its limits are taken back
    (:func:`_limits`, :func:`_take_back`). With ``refine_bound`` 2 the moves of a sweep
    that bring a channel to ``refine_below`` which is not held are taken back as well.
    Flows are sums of the demand that hangs on a channel in every case; nothing is set.
    """
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    closing = state.get("study_closing")
    if closing is None:
        return False
    nbr = mesh["nbr"]
    stage = dict(
        gain=closing["gain"],
        foveal_log=mesh["foveal_log"] if p["refine_template"] != 1.0 else None,
    )
    if stage["gain"] is None and stage["foveal_log"] is None:
        stage = None
    p = dict(
        p, template_thin=p["refine_template"], beta_touch=p["beta_touch"] * p["refine_touch"]
    )
    moved = {ARTERY: [], VEIN: []}
    # BOUNDED STAGE: the channels that are held (refine_below or more now), the held
    # channel on which every site hangs, and what the bound took back
    bound = int(p["refine_bound"])
    slack = float(p["refine_slack"]) if bound else 0.0
    held = {
        kind: tree.attached & (tree.par >= 0) & (tree.flow >= p["refine_below"])
        for kind, tree in trees.items()
    }
    territory = {
        kind: _territories(tree, held[kind]) if bound and slack <= 0 else None
        for kind, tree in trees.items()
    }
    # with a slack: the least and the most that every held channel may carry, and the
    # tree of the held channels as numbers of a walk (which held site hangs on which)
    limits = {
        kind: _limits(tree, held[kind], slack, p["refine_below"]) if slack > 0 else None
        for kind, tree in trees.items()
    }
    taken_back = {ARTERY: [], VEIN: []}
    free = {
        kind: closing["region"]
        & ~tree.fixed
        & ((tree.flow < p["refine_below"]) if p["refine_hold"] or bound else True)
        for kind, tree in trees.items()
    }

    def sweep(
        kind: int, pen: np.ndarray, rules: dict[str, Any], movable: np.ndarray, carry: float
    ) -> int:
        """One sweep of the stage for the system ``kind``. Returns how many moves the
        bound took back (always 0 without the bound of the second kind)."""
        tree = trees[kind]
        guarded = bound >= 2 or limits[kind] is not None
        before = (tree.par.copy(), tree.pk.copy()) if guarded else None
        _remodel(
            tree, mesh, pen, rules, rng, movable, carry, study=stage, territory=territory[kind]
        )
        _update(tree, mesh, pen, p, stage)
        if before is None:
            return 0
        return _take_back(
            tree, mesh, pen, p, stage, before, held[kind], bound >= 2, limits[kind]
        )

    for round_ in range(p["refine_rounds"]):
        for vessel_type in (ARTERY, VEIN) if round_ % 2 else (VEIN, ARTERY):
            tree, other = trees[vessel_type], trees[OTHER[vessel_type]]
            pen = _avoidance(other.flow, nbr, p, p["beta_share"], state["relief"])
            pen = pen * _couple_lanes(other.flow, tree.flow, nbr, p, state["couple"])
            _update(tree, mesh, pen, p, stage)
            before = tree.par.copy()
            back = 0
            for _ in range(p["sweeps_per_step"]):
                movable = free[vessel_type] & (tree.flow < p["refine_below"])
                back += sweep(vessel_type, pen, p, movable, 0.0)
            levels = p["refine_carry"]
            if len(levels):
                movable = free[vessel_type] & (tree.flow < p["refine_below"])
                back += sweep(vessel_type, pen, p, movable, levels[round_ % len(levels)])
            moved[vessel_type].append(int((tree.par != before).sum()))
            taken_back[vessel_type].append(back)
    state["refine_moved"] = moved
    if bound:
        # A channel that the stage has made a vessel (q_vessel or more) and that lies in
        # the plexus edge of a vessel of the other system selects again inside its
        # territory under the resistance that drives it out, as venous vessels do in
        # the closing step of development; a held channel stays where it is.
        left = {ARTERY: 0, VEIN: 0}
        for _ in range(UNSHARING_ROUNDS):
            found = False
            for vessel_type in (VEIN, ARTERY):
                tree, other = trees[vessel_type], trees[OTHER[vessel_type]]
                only = np.zeros(len(tree.par), bool)
                only[_in_vessel_edges(tree, other, p)] = True
                only &= free[vessel_type]
                left[vessel_type] = int(only.sum())
                if not only.any():
                    continue
                found = True
                pen = _avoidance(other.flow, nbr, p, UNSHARING_PENALTY, state["relief"])
                _update(tree, mesh, pen, p, stage)
                sweep(vessel_type, pen, dict(p, p_switch=1.0), only, 0.0)
            if not found:
                break
        state["refine_taken_back"] = taken_back
        state["refine_new_vessels_in_shared_edges"] = left
    return True


def _territories(tree: Tree, held: np.ndarray) -> np.ndarray:
    """BOUNDED STAGE: for every site the held site on which it hangs: the first site on
    its way to the root, itself included, whose channel is held. The root stands for
    what hangs on no held channel, and a site that the system has not reached for itself."""
    stop = held | (tree.par < 0)
    up = np.where(stop, np.arange(len(tree.par)), tree.par)
    while True:
        further = up[up]
        if np.array_equal(further, up):
            return up
        up = further


def _limits(
    tree: Tree, held: np.ndarray, slack: float, refine_below: float
) -> dict[str, np.ndarray]:
    """BOUNDED STAGE: what the flow of every held channel may be with a slack (``low``,
    ``high``), the held site on which every site hangs now (``anchor``), and the tree of
    the held channels as the numbers of a walk from the root: a held site ``b`` hangs on
    the held site ``a``, or is it, where ``tin[a] <= tin[b] < tout[a]``."""
    children: dict[int, list[int]] = {}
    sites = np.flatnonzero(held)
    for site, parent in zip(sites.tolist(), tree.par[sites].tolist()):
        children.setdefault(parent, []).append(site)
    tin = np.full(len(tree.par), -1, dtype=np.int64)
    tout = np.full(len(tree.par), -1, dtype=np.int64)
    clock = 0
    stack = [(int(tree.root), False)]
    while stack:
        site, left = stack.pop()
        if left:
            tout[site] = clock
            continue
        tin[site] = clock
        clock += 1
        stack.append((site, True))
        stack.extend((child, False) for child in children.get(site, ()))
    # a flow is a sum whose last digits depend on the order of its terms, and the demand
    # of the sites of the macula is one number: the limits are met to nine digits
    return dict(
        low=np.maximum((1.0 - slack) * tree.flow, refine_below) * (1.0 - 1e-9),
        high=(1.0 + slack) * tree.flow * (1.0 + 1e-9),
        anchor=_territories(tree, held),
        tin=tin,
        tout=tout,
    )


def _take_back(
    tree: Tree,
    mesh: dict[str, Any],
    pen: np.ndarray,
    p: dict[str, Any],
    stage: dict[str, Any] | None,
    before: tuple[np.ndarray, np.ndarray],
    held: np.ndarray,
    cap: bool,
    limits: dict[str, np.ndarray] | None,
) -> int:
    """BOUNDED STAGE: undo the moves of a sweep that break the bound. ``before`` are the
    channels as they were when the sweep began (``par`` and ``pk``), when the bound held.

    With ``cap``: no channel that is not held carries ``refine_below``. Every site that
    moved and now hangs on such a channel, or is one, goes back. With ``limits`` (a
    slack): no held channel carries less than its ``low`` or more than its ``high``.
    Every site that moved and thereby came to hang on a held channel that now carries
    too much, or left one that now carries too little, goes back. That is repeated until
    the bound holds; each round takes back at least one move, and with none left the
    channels are those of ``before``. Every parent of before and after the sweep lies at
    a lower pressure of the field in which the sweep chose, so any mixture of the two is
    a tree. Returns how many moves were taken back."""
    par_before, pk_before = before
    count = 0
    while True:
        moved = tree.par != par_before
        back = np.zeros(len(tree.par), bool)
        broken = False
        if cap:
            grown = tree.attached & ~held & (tree.par >= 0) & (tree.flow >= p["refine_below"])
            if grown.any():
                broken = True
                back |= (_path_sum(tree.par, grown.astype(float)) > 0) & moved
        if limits is not None:
            over = np.flatnonzero(held & (tree.flow > limits["high"]))
            under = np.flatnonzero(held & (tree.flow < limits["low"]))
            if len(over) or len(under):
                broken = True
                tin, tout = limits["tin"], limits["tout"]
                movers = np.flatnonzero(moved)
                now = tin[_territories(tree, held)[movers]]
                was = tin[limits["anchor"][movers]]
                came = (tin[over][:, None] <= now) & (now < tout[over][:, None])
                came &= ~((tin[over][:, None] <= was) & (was < tout[over][:, None]))
                left = (tin[under][:, None] <= was) & (was < tout[under][:, None])
                left &= ~((tin[under][:, None] <= now) & (now < tout[under][:, None]))
                back[movers[came.any(axis=0) | left.any(axis=0)]] = True
        if not broken:
            break
        if not back.any():
            raise RuntimeError("the bound of the closing stage is broken without a move")
        tree.par[back] = par_before[back]
        tree.pk[back] = pk_before[back]
        count += int(back.sum())
        _update(tree, mesh, pen, p, stage)
    if limits is not None:
        limits["anchor"] = _territories(tree, held)
    return count


def _in_vessel_edges(tree: Tree, other: Tree, p: dict[str, Any]) -> np.ndarray:
    """BOUNDED STAGE: the sites of ``tree`` whose channel is a vessel (``q_vessel`` or
    more) in a plexus edge that also holds a vessel of ``other``. For the veins against
    the arteries these are the sites of :func:`shared_sites`."""
    n = len(tree.par)
    rows = np.arange(n)
    theirs = other.attached & (other.flow >= p["q_vessel"]) & (other.par >= 0)
    key_theirs = np.minimum(rows, other.par)[theirs] * n + np.maximum(rows, other.par)[theirs]
    idx = np.flatnonzero(tree.attached & (tree.flow >= p["q_vessel"]) & (tree.par >= 0))
    key = np.minimum(idx, tree.par[idx]) * n + np.maximum(idx, tree.par[idx])
    return idx[np.isin(key, key_theirs)]


def run(
    seed: int, params: dict[str, Any] | None = None, verbose: bool = False
) -> dict[str, Any]:
    """Grow one eye to completion and return its state."""
    state = init_state(seed, params)
    while step(state):
        if verbose and state["step"] % 20 == 0:
            entered = int(state["vascular"].sum())
            print(f"step {state['step']}: {entered} of {len(state['pts'])} sites", flush=True)
    return state
