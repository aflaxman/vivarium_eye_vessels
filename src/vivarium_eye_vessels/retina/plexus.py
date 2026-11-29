"""Growth engine: a capillary plexus that spreads over the retina and is remodelled by flow.

The retina of the model is a sheet of tissue sites, irregularly spaced and joined to
their neighbours by the edges of a Delaunay mesh. An edge is a channel that the
primitive capillary plexus can occupy. Development is the spread of that plexus from
the optic disc and, behind its front, the selection by flow of the channels that become
arterioles and venules. Its stages, in the order in which this module has them:

**The eye** (:func:`anatomy`). A seed stands for one eye: where its optic disc lies and
how large it is, the extent of the region around the macula that is vascularised late,
the foveal core at the centre of that region, the watershed of each vascular system
temporal to the fovea and the plan of the vessels on the nerve head.

**The tissue** (:func:`build_plexus`). The sites are closest where the inner retina
asks most of its vessels, in the macula, and along the temporal raphe, where the last
branches of the superior and the inferior vessels meet. They are far apart in the
periphery that no fundus photograph shows, and there is none in the foveal avascular
zone. Every site stands for the oxygen demand of a patch of retina; the sites on the
nerve head, which is not retina, ask for nothing.

**The nerve head** (:func:`init_state`). The central artery and the central vein
surface side by side in the cup of the disc. Each runs as a short stem towards the
superior and towards the inferior pole and divides there into a temporal and a nasal
branch that reach the rim, which gives the four arcades of each system their origins;
artery and vein share the plan of a pole, so they leave the disc as couples. A few thin
branches leave the central vessels towards the temporal and the nasal rim. These vessels
are there before the retinal plexus and they are wide from the start: their channels
have a low hydraulic resistance, without which the flow would pass them by. Everything
in the retina is grown.

**The spread of the plexus** (:func:`_colonise`). An unvascularised site next to
perfused ones is entered at a rate that is the product of two things. The competence of
the tissue says how readily it admits vessels: it is low on the nerve head and beside
the disc on its nasal and temporal side, so that the plexus leaves the disc at its poles
first, and low in the late field around the macula, which stays nearly closed until the
plexus has grown round it, as the arcades do. The innermost part of that field, the
foveal core, is closed until it is encircled and then matures towards the fovea. The
supply says how well the front is fed: a site is entered the faster the more flow the
channel that would feed it carries, so that the front runs ahead along the trunks and
lags where it is fed through capillaries.

**Supply and drainage** (:func:`_attach`, :func:`_remodel`). Arterial supply and
venous drainage are routed through the plexus as two trees. Every site keeps, for each
system, the one channel through which it is perfused, which is the limit of
conductances that adapt to flow until one of them has taken all of it. A new site takes
the channel with the least pressure drop from the root. While it is young it selects
again from the pressures that its neighbours feel. The conductance of a channel follows
the flow it carries, so the pressure gradient is shallow along channels with much flow,
which makes them the way of choice for still more: the flow sorts itself into trunks,
branches and twigs. Selection ends with age: some time after the plexus entered its
site a channel is consolidated, sooner if it carries much flow, and stays.

**Artery and vein** (:func:`_avoidance`, :func:`_couple_lanes`). The two systems shape
each other in three ways. At the small scale they avoid each other, so that arterioles
and venules alternate: a channel that touches a vessel of the other system has a higher
resistance and one that runs along it a prohibitive one. Next to the disc the opposite
holds for trunks: a channel in the lane beside a trunk of the other system has a lower
resistance, so that the first arterioles and venules run as couples. And each system
has a watershed of its own temporal to the fovea, displaced to one side of the
horizontal meridian (the arteries to one side, the veins to the other) and undulating:
a channel across it resists flow the more it is asked to carry, so that capillaries
cross and vessels do not. The end twigs of the two systems therefore overlap on the
meridian instead of leaving a vessel-free stripe along it.

**The end** (:func:`_finish`). Development is complete when no tissue is left to enter
and remodelling has gone on for a while after the last site was reached. A venous
channel that would then lie in the same plexus edge as an arteriole leaves it.

    state = init_state(seed)          # the eye, its tissue and the vessels of its nerve head
    while step(state):                # one developmental time step per call
        pass
    # state["trees"][ARTERY | VEIN] hold parent pointers and flows on the tissue sites

Lengths are in millimetres and flows in mm^2 of tissue supplied: the demand downstream
of a channel, one unit being the demand of 1 mm^2 of mid-peripheral retina. The clock of
development is the advance of a fully supplied front in fully competent tissue, ``dt``
mm per step, which ``front_speed_mm_per_day`` turns into days.
:mod:`~vivarium_eye_vessels.retina.geometry` turns a state into the node table of
drawable vessels.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay, cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN

OTHER = {ARTERY: VEIN, VEIN: ARTERY}

# Area of the cell of a triangular lattice of unit spacing.
LATTICE_CELL = 0.8660254
# Between-eye variation is a normal variate cut off at this many standard deviations.
VARIATION_LIMIT = 2.0
# The prescribed branches of the nerve head end this far from its centre, in disc radii.
RIM = 0.97
# Wavelengths in mm of the three undulations of a watershed line.
WATERSHED_WAVELENGTHS = (1.7, 2.9, 4.6)
# Rounds of attachment per system and step: sites that the plexus entered in this step
# and whose neighbours were perfused only in the round before.
ATTACH_ROUNDS = 4
# Steps after which a late field or a core whose rim the plexus cannot complete is
# opened all the same, once nothing else is left to grow.
PATIENCE_STEPS = 20
# Closing development: rounds in which venous channels leave the plexus edges they share
# with arterioles, and the resistance that drives them out.
UNSHARING_ROUNDS = 12
UNSHARING_PENALTY = 1e4

PARAMS: dict[str, Any] = dict(
    # --- the tissue sites ---------------------------------------------------------------
    # mm: spacing of the tissue sites in the imaged region. Every site there stands for
    # the demand of LATTICE_CELL * h * h mm^2 of mid-peripheral retina.
    h=0.20,
    # mm: spacing at the centre of the macula; a denser mesh is more demand per area
    h_macula=0.13,
    # semi-axes of the late field: the spacing rises from h_macula to h between these two
    # elliptical radii about the centre of that field
    macula_dense_rho=(0.25, 1.35),
    # mm: spacing in a strip along the horizontal meridian from 1 mm temporal of the fovea
    # outwards, the temporal raphe, where the end branches of both systems meet
    h_raphe=0.17,
    # mm: width of that strip; the spacing returns to h over as much again on either side
    raphe_band=0.5,
    # mm: spacing in the far periphery, which no fundus photograph shows
    h_coarse=0.60,
    # mm: spacing on the nerve head, whose sites carry no demand
    h_disc=0.13,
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
    # relative: demand per area of the far periphery, that of the mid-periphery being 1
    periphery_demand=0.45,
    # mm: radius of the foveal avascular zone; no tissue site lies inside
    faz_radius=0.42,
    # --- the optic disc and the vessels on the nerve head -------------------------------
    # mm: mean position of the centre of the disc; the fovea is the origin
    disc=(4.7, 0.5),
    # mm: between-eye standard deviation of that position
    disc_sd=(0.28, 0.26),
    # mm: mean radius of the disc
    disc_radius=0.90,
    # relative: between-eye standard deviation of the radius of the disc
    disc_radius_sd=0.05,
    # mm: horizontal offset from the centre of the disc of the points where the central
    # artery and the central vein surface (the artery nasal, the vein temporal)
    root_offset=(0.12, -0.10),
    # mm: between-eye standard deviation of each coordinate of those two points
    root_sd=0.07,
    # degrees: between-eye standard deviation of the tilt from the vertical of the line
    # along which the stems of both systems run towards the poles
    stem_tilt_sd=9.0,
    # disc radii: between-eye range of the length of a stem, from where the central vessel
    # surfaces to where it divides (one draw per pole, common to both systems)
    fork_stem=(0.20, 0.60),
    # degrees: between-eye range of the angle by which the temporal branch turns away
    # from the direction of its stem (one draw per pole, common to both systems)
    fork_temporal=(25.0, 50.0),
    # degrees: the same for the nasal branch
    fork_nasal=(20.0, 48.0),
    # degrees: standard deviation of the difference between the artery's and the vein's
    # direction of the same stem or branch
    fork_jitter=3.0,
    # count: between-eye range of the number of thin branches that each system sends from
    # its central vessels towards the temporal and the nasal rim of the disc
    rim_twigs=(4, 7),
    # degrees: the thin branches point within this angle of the horizontal
    rim_twig_sector=65.0,
    # disc radii: range of the distance from the centre of the disc at which they end
    rim_twig_reach=(0.72, 1.0),
    # relative: hydraulic resistance of the stems and their branches, that of a plexus
    # edge of the same length being 1; they are wide from the start
    papillary_resistance=0.1,
    # relative: range of the same for a thin branch (uniform in the logarithm). The first
    # thin branch of each system, which runs to the temporal rim, takes the lower end.
    rim_twig_resistance=(0.15, 0.7),
    # mm: the plexus exists from the start within this distance of the point midway
    # between the two central vessels
    cup_radius=0.30,
    # --- competence of the tissue: how readily the plexus enters it (1 in open retina) ---
    # mm per day: advance of a fully supplied front in fully competent tissue (a
    # measurement in the macaque)
    front_speed_mm_per_day=0.225,
    # relative: competence of the nerve head, which is not retina
    disc_competence=0.10,
    # relative: loss of competence beside the disc on its nasal and its temporal side,
    # where the nerve fibre layer is thin; the plexus leaves the disc at its poles first
    polar_bias=0.85,
    # mm: distance from the rim of the disc over which that loss fades on the temporal side
    polar_reach=0.3,
    # mm: the same on the nasal side, where no macula parts the two lobes of the plexus
    polar_reach_nasal=5.0,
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
    core_sd=0.10,
    # relative: irregularity of the edge of the core, in units of its radius
    core_roughness=0.12,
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
    # mm of front advance: greatest such age in the foveal core
    plastic_age_macula=1.0,
    # mm of front advance: least such age next to the disc, where the first trunks settle
    # late
    plastic_age_proximal=10.0,
    # mm from the centre of the disc: that holds in full within the first distance and
    # not at all beyond the second
    proximal_radius=(4.0, 6.5),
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
    q_pair=10.0,
    # mm from the centre of the disc: the whole lowering within the first distance, none
    # beyond the second
    pair_reach=(3.5, 7.0),
    # mm^2 of tissue: own flow of a site from which the lowering is complete; below, it
    # is in proportion to that flow
    q_pair_own=0.01,
)


# ----------------------------------------------------------------------------
# the eye
# ----------------------------------------------------------------------------
def _variates(rng: np.random.Generator, count: int) -> np.ndarray:
    """Standard normal variates, cut off so that no eye is a freak."""
    return np.clip(rng.normal(0, 1, count), -VARIATION_LIMIT, VARIATION_LIMIT)


def anatomy(rng: np.random.Generator, p: dict[str, Any]) -> dict[str, Any]:
    """The eye of a seed: its landmarks and the plan of its nerve head.

    ``disc`` and ``disc_radius`` place the optic disc and ``fovea`` is the origin.
    ``slow_center`` and ``slow_axes`` are the ellipse of the late field, which lies
    between the disc and the temporal retina, ``core`` the ellipse of the foveal core
    and ``raphe_lines`` the watershed of each system. ``pole_lean`` is the lean of the
    sector above and of the sector below the disc in which the plexus spreads fastest.
    ``roots``, ``papillary_forks`` and ``rim_twigs`` are the plan of the nerve head
    (:func:`_nerve_head_plan`).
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
    roots, forks, twigs = _nerve_head_plan(rng, p, disc, disc_radius)
    # Seven variates that no rule reads are drawn all the same: an eye is its seed, and
    # leaving them out would make every seed another eye.
    rng.normal(0, 1, 1)
    rng.random(6)
    return dict(
        disc=disc,
        disc_radius=disc_radius,
        fovea=np.zeros(2),
        slow_axes=slow_axes,
        slow_center=slow_center,
        pole_lean=pole_lean,
        roots=roots,
        papillary_forks=forks,
        rim_twigs=twigs,
        raphe_lines=_watersheds(rng, p),
        core=_foveal_core(rng, p),
    )


def _nerve_head_plan(
    rng: np.random.Generator, p: dict[str, Any], disc: np.ndarray, disc_radius: float
) -> tuple[dict[int, np.ndarray], dict[int, list], dict[int, list]]:
    """Where the central vessels surface and where their branches on the disc run.

    Returns, per vascular system, the point at which its central vessel surfaces; for
    the superior and for the inferior pole the point at which its stem divides and the
    ends of the temporal and of the nasal branch near the rim; and for every thin branch
    its end and the hydraulic resistance of its channel relative to a plexus edge.

    The stems of a system continue each other across the cup along one line, which is
    the same for both systems, as are the length of the stem and the turns of the two
    branches at each pole: an artery and a vein leave the disc together.
    """
    tilt = np.deg2rad(p["stem_tilt_sd"] * _variates(rng, 1)[0])
    pole_angle = np.array([np.pi / 2 + tilt, -np.pi / 2 + tilt])  # superior, inferior
    stem = rng.uniform(*p["fork_stem"], 2) * disc_radius
    turn_temporal = np.deg2rad(rng.uniform(*p["fork_temporal"], 2))
    turn_nasal = np.deg2rad(rng.uniform(*p["fork_nasal"], 2))

    def to_circle(start: np.ndarray, angle: float, reach: float) -> np.ndarray:
        """Where a ray from ``start`` meets the circle of radius ``reach`` about the disc."""
        direction = np.array([np.cos(angle), np.sin(angle)])
        offset = start - disc
        along = float(offset @ direction)
        inside = max(along * along - float(offset @ offset) + reach * reach, 0.0)
        return start + (-along + np.sqrt(inside)) * direction

    roots: dict[int, np.ndarray] = {}
    forks: dict[int, list] = {}
    twigs: dict[int, list] = {}
    for vessel_type, offset in zip((ARTERY, VEIN), p["root_offset"]):
        roots[vessel_type] = disc + [offset, 0.0] + p["root_sd"] * _variates(rng, 2)
        forks[vessel_type] = []
        # the temporal side is that of the fovea, at lower x: a turn to the left of the
        # stem that runs up, to the right of the one that runs down
        for pole, sense in ((0, 1.0), (1, -1.0)):
            jitter = np.deg2rad(p["fork_jitter"] * _variates(rng, 3))
            heading = pole_angle[pole] + jitter[0]
            division = roots[vessel_type] + stem[pole] * (
                1 + 0.12 * _variates(rng, 1)[0]
            ) * np.array([np.cos(heading), np.sin(heading)])
            ends = [
                to_circle(
                    division,
                    heading + sense * turn_temporal[pole] + jitter[1],
                    RIM * disc_radius,
                ),
                to_circle(
                    division,
                    heading - sense * turn_nasal[pole] + jitter[2],
                    RIM * disc_radius,
                ),
            ]
            forks[vessel_type].append((division, ends))
        twigs[vessel_type] = []
        for number in range(int(rng.integers(p["rim_twigs"][0], p["rim_twigs"][1] + 1))):
            # towards the temporal rim a little more often than towards the nasal one
            side = np.pi if rng.random() < 0.6 else 0.0
            angle = side + np.deg2rad(rng.uniform(-1, 1) * p["rim_twig_sector"])
            reach = rng.uniform(*p["rim_twig_reach"]) * disc_radius
            resistance = float(np.exp(rng.uniform(*np.log(p["rim_twig_resistance"]))))
            if number == 0:
                # one branch per system runs to the temporal rim, towards the macula, and
                # is the widest of them
                angle = np.pi + np.deg2rad(rng.uniform(-1, 1) * 0.5 * p["rim_twig_sector"])
                reach, resistance = RIM * disc_radius, p["rim_twig_resistance"][0]
            end = disc + reach * np.array([np.cos(angle), np.sin(angle)])
            twigs[vessel_type].append((end, resistance))
    return roots, forks, twigs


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
        center=np.array([0.12 * wobble[2], 0.10 * wobble[3]]),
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
        factor, the irregularity of the primitive plexus. Infinite where there is none.
    ``glen``
        (n, k) length of that edge, which the front of the plexus has to cover.
    ``raphe_sys``
        Per vascular system, (n, k) whether the edge crosses the watershed of the system.
    ``weight``
        (n,) demand of every site, mm^2 of mid-peripheral retina: an imaged-region site
        stands for one cell of the mesh there, a macular site for the same demand on a
        smaller area, a far-peripheral site for a larger and sparser area. The nerve
        head is not retina and asks nothing of the retinal vessels.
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
            ((q[:, 0] - anat["slow_center"][0]) / anat["slow_axes"][0]) ** 2
            + ((q[:, 1] - anat["slow_center"][1]) / anat["slow_axes"][1]) ** 2
        )
        lo, hi = p["macula_dense_rho"]
        t = np.clip((rho - lo) / (hi - lo), 0, 1)
        spacing = p["h_macula"] + (h - p["h_macula"]) * t * t * (3 - 2 * t)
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
    inside &= np.hypot(fine[:, 0], fine[:, 1]) >= p["faz_radius"]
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
    nearest = np.clip((-a * (b - a)).sum(1) / np.maximum(length**2, 1e-12), 0, 1)
    to_fovea = np.hypot(*(a + nearest[:, None] * (b - a)).T)
    keep &= to_fovea > 0.9 * p["faz_radius"]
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
    raphe_sys = {}
    for vessel_type, across in crosses.items():
        raphe_sys[vessel_type] = np.zeros(shape, bool)
        raphe_sys[vessel_type][src, column] = np.r_[across, across][order]

    site_area = LATTICE_CELL * h * h
    weight = site_area * np.where(is_coarse, p["periphery_demand"] * (h_coarse / h) ** 2, 1.0)
    weight[is_disc] = 0.0
    return dict(
        pts=pts,
        nbr=nbr,
        nlen=nlen,
        glen=glen,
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


def _edge_gradient(flow: np.ndarray, raphe: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    """Pressure drop per unit hydraulic length of particular edges carrying ``flow``.

    An edge across the watershed of the system (``raphe``) is a capillary link between
    its superior and its inferior half. Its resistance rises steeply with the flow
    asked of it, so the capillary bed at the end of a twig may reach across and a
    vessel may not.
    """
    across = p["raphe_base"] + (flow / p["raphe_q"]) ** p["raphe_power"]
    return _gradient(flow, p) * np.where(raphe, across, 1.0)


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
        flow[has_parent], raphe[has_parent], p
    )
    pressure = _path_sum(par, cost)
    pressure[~attached] = np.inf
    return flow, pressure


def _update(tree: Tree, mesh: dict[str, Any], pen: np.ndarray, p: dict[str, Any]) -> None:
    """Bring the flows and pressures of a system up to date with its channels."""
    rows = np.arange(len(tree.par))
    unit = mesh["nlen"][rows, tree.pk] * pen[rows, tree.pk]
    tree.flow, tree.pressure = _flows_and_pressures(
        tree.par, mesh["weight"], tree.attached, unit, tree.raphe[rows, tree.pk], p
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
    """Plexus sites whose venous vessel edge is also an arterial vessel edge."""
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
    tree: Tree, vascular: np.ndarray, mesh: dict[str, Any], pen: np.ndarray, p: dict[str, Any]
) -> int:
    """Sites that the plexus has entered take their first supply channel: the one with
    the least pressure drop from the root. Returns how many did."""
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    new = np.flatnonzero(vascular & ~tree.attached)
    if len(new) == 0:
        return 0
    press_pad = np.r_[tree.pressure, np.inf]
    gradient = _edge_gradient(mesh["weight"][new][:, None], tree.raphe[new], p)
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
    """
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    n_nodes = len(tree.par)
    every = np.arange(n_nodes)
    movable = tree.attached & (tree.par >= 0) & plastic
    if carry > 0:
        unit = nlen[every, tree.pk] * pen[every, tree.pk]
        gradient = _edge_gradient(np.maximum(tree.flow, carry), tree.raphe[every, tree.pk], p)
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
        tree.flow[rows][:, None], tree.raphe[rows], p
    )
    candidate[~(neighbour < press[rows][:, None] - 1e-12)] = np.inf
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
    themselves into couples; and early in the foveal core, whose twigs stay fine. The
    prescribed vessels of the nerve head never move.
    """
    p = state["params"]
    mature = tree.flow >= p["q_mature"]
    limit = np.where(mature, p["plastic_age_vessel"], p["plastic_age"])
    limit = np.where(state["core"], np.minimum(limit, p["plastic_age_macula"]), limit)
    limit = np.where(state["field"], np.maximum(limit, p["plastic_age_field"]), limit)
    plastic = age < np.maximum(limit, p["plastic_age_proximal"] * state["proximal"])
    plastic &= ~state["core"] | (age < p["plastic_age_macula"])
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


def _competence(
    rng: np.random.Generator, p: dict[str, Any], anat: dict[str, Any], mesh: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """How readily the plexus enters each site, and the sites of the two late regions.

    Returns the competence of every site (the speed of a fully supplied front there,
    relative to open retina), the sites of the foveal core and those of the whole late
    field, of which the core is the innermost part. Both regions have a ragged edge.
    """
    pts, nbr = mesh["pts"], mesh["nbr"]
    late = _late_field(pts, anat, p)
    competence = 1.0 - p["slow_kappa"] * late
    rough = rng.normal(0, 1, len(pts))
    for _ in range(2):  # a smooth random field: neighbours share their value
        rough = 0.5 * rough + 0.5 * np.where(nbr >= 0, np.r_[rough, 0.0][nbr], 0.0).sum(
            axis=1
        ) / np.maximum((nbr >= 0).sum(axis=1), 1)
    rough /= rough.std()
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
    extent = np.where(offset[:, 0] > 0, p["polar_reach_nasal"], p["polar_reach"])
    near = np.exp(-((np.maximum(distance - anat["disc_radius"], 0.0) / extent) ** 2))
    competence *= 1.0 - p["polar_bias"] * beside * near
    competence[mesh["is_disc"]] = p["disc_competence"]
    return competence, core, field


def _lay_vessel(
    tree: Tree,
    path: list[int],
    mesh: dict[str, Any],
    resistance: float,
    crossed: np.ndarray | None = None,
) -> None:
    """Make the sites along ``path`` a prescribed vessel of ``tree``.

    The hydraulic length of its channels is multiplied by ``resistance``, except where
    a channel touches a site of ``crossed``, the prescribed vessels of the other system.
    """
    nbr, nlen = mesh["nbr"], mesh["nlen"]
    for parent, child in zip(path[:-1], path[1:]):
        to_parent = int(np.flatnonzero(nbr[child] == parent)[0])
        to_child = int(np.flatnonzero(nbr[parent] == child)[0])
        tree.par[child] = parent
        tree.pk[child] = to_parent
        tree.attached[child] = True
        tree.fixed[child] = True
        plain = crossed is not None and (crossed[child] or crossed[parent])
        scale = 1.0 if plain else resistance
        nlen[child, to_parent] *= scale
        nlen[parent, to_child] *= scale


def _nerve_head_vessels(
    p: dict[str, Any], anat: dict[str, Any], mesh: dict[str, Any]
) -> dict[int, Tree]:
    """The two vascular systems with the vessels that they have before the retina is
    vascularised: the central vessels, their stems and first branches, and the thin
    branches of the nerve head, all laid along mesh edges on the disc."""
    pts = mesh["pts"]
    n_nodes = len(pts)
    disc_sites = np.flatnonzero(mesh["is_disc"])
    nearest = cKDTree(pts[disc_sites])
    taken = np.zeros(n_nodes, bool)
    trees = {}
    for vessel_type in (ARTERY, VEIN):
        order = nearest.query(anat["roots"][vessel_type], k=min(8, len(disc_sites)))[1]
        root = int(next(disc_sites[j] for j in order if not taken[disc_sites[j]]))
        taken[root] = True
        tree = Tree(n_nodes, root, mesh["raphe_sys"][vessel_type])
        for division, ends in anat["papillary_forks"][vessel_type]:
            stem = _mesh_path(root, division, mesh, taken)
            _lay_vessel(tree, stem, mesh, p["papillary_resistance"])
            taken[stem] = True
            for end in ends:
                branch = _mesh_path(stem[-1], end, mesh, taken)
                _lay_vessel(tree, branch, mesh, p["papillary_resistance"])
                taken[branch] = True
        trees[vessel_type] = tree
    # the thin branches, after both sets of trunks: one may cross the vessels of the
    # other system on the disc, not those of its own
    for vessel_type in (ARTERY, VEIN):
        tree, other = trees[vessel_type], trees[OTHER[vessel_type]].fixed.copy()
        for end, resistance in anat["rim_twigs"][vessel_type]:
            own = np.flatnonzero(tree.fixed)
            start = int(own[np.hypot(*(pts[own] - end).T).argmin()])
            twig = _mesh_path(start, end, mesh, tree.fixed, other)
            _lay_vessel(tree, twig, mesh, resistance, other)
    return trees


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

    ``params`` overrides entries of ``PARAMS``. The state holds the anatomy, the tissue
    and the two vascular systems, which so far consist of the vessels on the nerve
    head. The package docstring lists the entries that code outside the engine may
    rely on; the others belong to this module:

    ``mesh``, ``rng``
        The plexus (:func:`build_plexus`) and the random numbers of this eye.
    ``competence``
        How readily the plexus enters each site.
    ``core``, ``core_rim``, ``core_open``, ``core_reach``, ``fovea_distance``
        The sites of the foveal core, the sites that border it from outside, whether
        the plexus has grown round it, and what the wave of maturation needs: the
        greatest distance of a core site from the fovea and the distance of every site.
    ``field``, ``field_rim``, ``field_open``
        The same for the late field outside the core.
    ``relief``, ``proximal``, ``couple``
        Per site, from 0 to 1: how far the two systems avoid each other there, how far
        the site is next to the disc, where trunks settle late, and how far trunks run
        as couples there.
    ``vascular``, ``vascular_time``, ``progress``, ``last_arrival``
        Whether the plexus has entered each site and at which front advance (mm), how
        much of the way into each site the front has covered, and the front advance at
        which the last site was entered.

    Development adds ``core_open_time``, the front advance at which the core opened,
    and at its end ``shared_edges_cut``, the number of venous channels that could not
    leave the plexus edge of an arteriole.
    """
    with np.errstate(all="ignore"):
        return _init_state(seed, params)


def _init_state(seed: int, params: dict[str, Any] | None) -> dict[str, Any]:
    p = dict(PARAMS)
    if params:
        p.update(params)
    rng = np.random.default_rng(seed)
    anat = anatomy(rng, p)
    mesh = build_plexus(rng, p, anat)
    pts = mesh["pts"]
    competence, core, field = _competence(rng, p, anat, mesh)
    trees = _nerve_head_vessels(p, anat, mesh)

    # the plexus exists at the start on the vessels of the nerve head, on the sites of
    # the disc next to them and in the cup, so that both systems can attach to it
    prescribed = trees[ARTERY].fixed | trees[VEIN].fixed
    beside = np.r_[prescribed, False][mesh["nbr"]].any(axis=1) & mesh["is_disc"]
    cup_center = 0.5 * (anat["roots"][ARTERY] + anat["roots"][VEIN])
    in_cup = np.hypot(*(pts - cup_center).T) < p["cup_radius"]
    vascular = prescribed | beside | (in_cup & mesh["is_disc"])

    from_disc = np.hypot(pts[:, 0] - anat["disc"][0], pts[:, 1] - anat["disc"][1])
    relief = _ramp(from_disc, p["disc_relief"])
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
        couple=1.0 - _ramp(from_disc, p["pair_reach"]),
        vascular=vascular,
        vascular_time=np.where(vascular, 0.0, np.inf),
        progress=np.zeros(len(pts)),
        fovea_distance=np.hypot(pts[:, 0], pts[:, 1]),
        core_reach=float(np.hypot(pts[core, 0], pts[core, 1]).max()) if core.any() else 0.0,
        step=0,
        time_days=0.0,
        done=False,
        last_arrival=0.0,
    )
    for vessel_type in (ARTERY, VEIN):
        pen = _avoidance(
            trees[OTHER[vessel_type]].flow, mesh["nbr"], p, p["beta_share"], relief
        )
        _update(trees[vessel_type], mesh, pen, p)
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
        # which starts at the far end of the core, has come in to its distance
        wave = state["core_reach"] - p["macula_wave"] * (now - state["core_open_time"])
        ripe = (state["fovea_distance"] >= wave) if p["macula_wave"] > 0 else True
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
    state["time_days"] = state["step"] * p["dt"] / p["front_speed_mm_per_day"]
    now = state["step"] * p["dt"]
    with np.errstate(all="ignore"):
        growing = _colonise(state, now)
        age = now - state["vascular_time"]
        for vessel_type in (ARTERY, VEIN) if state["step"] % 2 else (VEIN, ARTERY):
            tree, other = trees[vessel_type], trees[OTHER[vessel_type]]
            plastic = _plastic(state, tree, age)
            pen = _avoidance(other.flow, nbr, p, p["beta_share"], state["relief"])
            pen = pen * _couple_lanes(other.flow, tree.flow, nbr, p, state["couple"])
            for _ in range(ATTACH_ROUNDS):
                if _attach(tree, state["vascular"], mesh, pen, p) == 0:
                    break
                _update(tree, mesh, pen, p)
            for _ in range(p["sweeps_per_step"]):
                _remodel(tree, mesh, pen, p, rng, plastic)
                _update(tree, mesh, pen, p)
            levels = p["carry_levels"]
            if levels:
                _remodel(
                    tree, mesh, pen, p, rng, plastic, levels[state["step"] % len(levels)]
                )
                _update(tree, mesh, pen, p)
        settled = not growing and now - state["last_arrival"] >= p["settle"]
        if settled or state["step"] >= p["max_steps"]:
            _finish(state)
            state["done"] = True
    return not state["done"]


def _finish(state: dict[str, Any]) -> None:
    """The two systems may not occupy the same plexus edge: sites whose venous edge
    runs along an arterial vessel leave it, whatever their age; where one survives,
    the venous flow below it stays capillary."""
    p, mesh, trees, rng = state["params"], state["mesh"], state["trees"], state["rng"]
    vein = trees[VEIN]
    for _ in range(UNSHARING_ROUNDS):
        shared = shared_sites(trees, p)
        if len(shared) == 0:
            break
        pen = _avoidance(
            trees[ARTERY].flow, mesh["nbr"], p, UNSHARING_PENALTY, state["relief"]
        )
        _update(vein, mesh, pen, p)
        only = np.zeros(len(vein.par), bool)
        only[shared] = True
        only &= ~vein.fixed
        _remodel(vein, mesh, pen, dict(p, p_switch=1.0), rng, only)
        _update(vein, mesh, pen, p)
    shared = shared_sites(trees, p)
    state["shared_edges_cut"] = int(len(shared))
    if len(shared):
        cut = np.zeros(len(vein.par), bool)
        cut[shared] = True
        for site in np.argsort(vein.pressure):  # parents come before children
            if vein.par[site] >= 0 and cut[vein.par[site]]:
                cut[site] = True
        vein.flow = np.where(cut, 0.0, vein.flow)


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
