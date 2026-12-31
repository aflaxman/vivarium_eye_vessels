"""The layers of the retina of one eye, and where its capillary beds lie in them.

The growth engine works in a plane. This module gives the retina of an eye its depth: how
thick each layer is at any place, how deep its boundaries lie below the inner limiting
membrane (ILM), the foveal pit, the direction of the nerve fibres, the outline of the
avascular zone of the capillaries, and for each of the four capillary beds where it is,
how much of it there is and how deep it lies. A drawn arteriole or venule gets the depth
at which a vessel of its calibre runs.

    model = Layers.of_seed(seed)                         # or Layers.of_state(state)
    model.thickness(x, y)["gcl"]                         # mm, ganglion cell layer
    model.boundaries(x, y)["z_inl_opl"]                  # mm below the ILM
    model.zone_outline()                                 # the avascular zone, (2880, 2)
    model.bed_depth(3, x, y)                             # mm, the deep bed

Every answer is a function of the place and of the eye alone: nothing depends on a field
of view, nothing is kept on a grid, and two calls give the same number for the same
place. Thicknesses, depths and lengths are closed forms; the lines about the fovea at
which the zone and the beds end are found by halving an interval, which makes
:meth:`Layers.bed_present` slower near the fovea than anything else here. The eye is the
eye of the growth engine: its landmarks and the zone that its vessels keep free come
from its anatomy, which is read and never changed. What the layers add to it are
seventeen traits (``TRAITS``), each a hash of the seed
(:mod:`~vivarium_eye_vessels.retina.tissue`): no number is drawn from the generator of the
engine, so the vessels of a seed are what they were.

**No edge.** The model answers at every place, also far outside the retina of the eye:
30 mm from the fovea it still has layers and beds. Where the retina of an eye ends is
known to the growth engine alone (its parameters ``retina_radius`` and ``fine_axes``),
and whoever asks for the layers of a field has to hold the field against them.

**The layers.** From the inside: nerve fibre layer (``nfl``), ganglion cell layer
(``gcl``), inner plexiform (``ipl``), inner nuclear (``inl``) and outer plexiform layer
(``opl``), which together are the inner retina, and the outer retina (``outer``) from
there to Bruch's membrane. The four layers of cells and synapses rise out of the pit to a
bump on its rim and fall to a plateau that thins towards the periphery. The pit is as
wide and as oval as the zone that the vessels of the eye keep free, and beside that longer
along the horizontal through the fovea than along the vertical by ``pit_oval``, which the
avascular zone below does not follow. The nerve fibre layer
is thickest in two bundles above and below the disc, which lean to the temporal side with
distance, and thins along them. Inside the outer retina four more surfaces are given for
an instrument that cuts slabs between them (``BOUNDARIES``); the beds do not read them,
and their shares of the outer retina are assumed, not measured.

**The avascular zone.** Its smooth contour is the line about the fovea on which the inner
retina has the critical thickness of the eye (:meth:`Layers.zone_radius`), held inside
the zone that the vessels of the engine keep free. Along that line the critical thickness
varies a little from place to place, which gives the outline its wobble
(:meth:`Layers.zone_outline`).

**The beds** are numbered as in the files of a network: 0 the bed of the nerve fibre
layer (radial capillaries in up to three sheets), 1 the superficial, 2 the intermediate
and 3 the deep bed. Three things are said of a bed at a place and are kept apart. Whether
it is there (:meth:`Layers.bed_present`): the superficial, the intermediate and the deep
bed end at a closed line about the fovea and at the nerve head, and at no other line
that the thickness of the retina draws; the bed of the nerve fibre layer also ends where
that layer is too thin for it. How much of it there is (:meth:`Layers.bed_length`): a
length of vessel per area that has a value at every place, also where the bed is not, so
that whatever borders a bed knows how dense the bed beside it is. And how deep it lies
(:meth:`Layers.bed_depth`). On the slope of the pit the superficial and the intermediate
bed converge on one sheet in the middle of the inner nuclear layer, or as much nearer to
the own depth of the superficial bed as ``sheet_level`` says, and every bed fills in
from its inner edge outwards.

The lengths are what the growth of a bed is asked for. Their plateaus are the lengths
measured at 2 mm nasal of the fovea, and near its inner edge a bed is asked for a power
of the share to which it has filled in (``rise_power``), a power for each bed.

**What the beds read beside.** Whoever grows the beds asks more of the model than
whether a bed is there. The line about the fovea at which a bed begins is given as a
closed polygon with the wobble of the outline (:meth:`Layers.inner_edge`), because
growth needs the distance from an edge and not only the side of it. The fall of a bed
towards the periphery and its fill-in from the inner edge are given apart
(:meth:`Layers.fall`, :meth:`Layers.filled`), and so are the single sheet of the foveal
slope and how far a bed has left it (:meth:`Layers.single_sheet`,
:meth:`Layers.blend`). The two noises of the model, of the outlines and of the depth of
a bed (:meth:`Layers.ring_noise`, :meth:`Layers.depth_noise`), are methods that a
subclass can replace by others.

**The last digit.** Four answers of the model are saved in a network or enter the
growth of its beds: the depth of a drawn vessel (:meth:`Layers.vessel_depth`), the depth
of the superficial sheet (:meth:`Layers.bed_depth` of bed 1), how far a bed has left the
single sheet (:meth:`Layers.blend`) and the length that a bed is asked for
(:meth:`Layers.bed_length` of the beds 1 to 3, with :meth:`Layers.fall` and
:meth:`Layers.filled`). Growth turns a last digit of one of them into another course of
a few capillaries. So each is computed operation for operation as it was when the
pattern of the beds was measured: a thickness in um is 1e3 times the thickness in mm
and not the thickness over 1e-3; a wide vessel sinks by a share of the nerve fibre layer
less twice its radius less its cover, in this order; the fall of the intermediate bed is
the root of exp(-2 (e / first) ** second); and a length is the plateau times the density
of the eye, times that of the bed, times the fall, times the power of the fill-in, in
this order. Another order of the same operations is another bed, and a test holds each
of the four to its order bit for bit.

Places are in mm in the frame of the engine (fovea at the origin, disc at positive x, +y
superior). Thicknesses and depths are returned in mm; the parameters and the traits are
written in um where anatomy is. The constants of the mean eye were fitted to the sector
means of Najeeb 2022 for eyes under 30 years, to the nerve fibre layer on the circle of
1.7 mm about the disc (Gabriele 2007) and along the arcades (Jia 2017), to the
separations of the beds out to 8 mm (Lavia 2020) and to the inner retina at the edge of
the avascular zone (Chui 2014).

Not modelled: age, sex and axial length, the slope of the pit as a trait of its own (it
varies less between eyes of the model than between real ones), and any likeness of the
two eyes of a person.
"""

from __future__ import annotations

import math
import operator
from collections.abc import Mapping
from numbers import Integral, Real
from typing import Any, Self

import numpy as np

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    check_lengths,
    plexus,
    tissue,
    whatever_numpy_reports,
)

# The layers whose thickness the model gives, from the inside.
LAYER_NAMES = ("nfl", "gcl", "ipl", "inl", "opl", "outer")
# The surfaces whose depth below the inner limiting membrane the model gives, from the
# inside: the outer border of each layer of the inner retina, then, inside the outer
# retina, the border of Henle's fibres and the outer nuclear layer, the external limiting
# membrane, the ellipsoid zone, the surface that a device fits to the pigment epithelium,
# and Bruch's membrane. They are the arrays of the layer file of a network but for the
# inner surface itself, which whoever places the vessels has to give.
BOUNDARIES = (
    "z_nfl_gcl",
    "z_gcl_ipl",
    "z_ipl_inl",
    "z_inl_opl",
    "z_opl_onl",
    "z_hfl_onl",
    "z_elm",
    "z_ez",
    "z_rpe",
    "z_bm",
)
# The traits that the layer model gives an eye, in the order of their numbers in the
# stream of traits. A new trait takes a number that no trait has, and the number of a
# trait that is read does not change: the layers of every eye follow from the first
# thirteen, and the last, ring_phase, turns the points of the edges that the beds read
# (Layers.inner_edge). The number 17 is free: nothing is read under it.
TRAITS = (
    "pit_width",
    "t_crit",
    "pit_floor",
    "outer_centre",
    "layer_scale",
    "nfl_scale",
    "hump_shift_superior",
    "hump_shift_inferior",
    "density",
    "density_bed_0",
    "density_bed_1",
    "density_bed_2",
    "density_bed_3",
    "lumen",
    "free_zone",
    "blood_flow",
    "ring_phase",
)

_UM = 1e-3  # mm in one um
# um in one mm. Where a number of the model is saved in a network or enters the growth of
# its beds, a length in um is this times the length in mm, as the pattern of the beds was
# measured: the length over _UM is another number in its last digit.
_PER_MM = 1e3
_MACULAR_LAYERS = ("gcl", "ipl", "inl", "opl")
_BEDS = (0, 1, 2, 3)
_SHEETS = (0, 1, 2)
_RISE = {1: "rise_svp", 2: "rise_icp", 3: "rise_dcp"}
_PLANAR_BEDS = tuple(_RISE)
_LENGTH = {0: "length_nfl", 1: "length_svp", 2: "length_icp", 3: "length_dcp"}
_FALL = {1: "svp_fall", 3: "dcp_fall"}
# An oval pit is no wider than three times its height, and no higher than that times its
# width.
_MOST_OVAL = 0.5
# The line about the fovea on which the inner retina has a given thickness is looked for
# out to this distance, mm, by halving the interval this many times (to 1e-10 mm).
_ZONE_SEARCH = 1.2
_HALVINGS = 34
# An edge that growth reads is sampled as finely as its spacing asks, in no fewer points
# than the second number; how many that is follows from the mean radius of its smooth
# line in the directions of the first, the full circle with its end left out.
_EDGE_DIRECTIONS = 73
_FEWEST_EDGE_POINTS = 12
# The zone that the engine planned is described by its radius in directions this far
# apart, degrees.
_DESCRIBED_EVERY = 15.0
# mm: no vessel of a retina has a lumen of a wider radius; one beyond it is not in mm
_WIDEST_RADIUS = 0.2

LAYER_PARAMS: dict[str, Any] = dict(
    # --- ganglion cell, inner plexiform, inner nuclear and outer plexiform layer ----------
    # per layer: height of the bump on the rim of the pit (um), plateau outside it (um),
    # radial scale of the rise out of the pit (mm), its steepness, the share of the
    # plateau that is left far out, where the plateau has fallen half way to that share
    # (mm from the fovea) and how gradual that fall is (mm), first and second harmonic
    # of the plateau about the fovea (0 is nasal), and the share of the layer in what a
    # small pit keeps at its centre (Najeeb 2022; Lavia 2020 for the far retina)
    macula_gcl=(25.8, 44.4, 0.840, 1.79, 0.30, 3.6, 1.3, 0.055, 0.007, 0.30),
    macula_ipl=(28.5, 24.4, 0.999, 1.55, 0.62, 5.0, 1.6, -0.005, 0.073, 0.25),
    macula_inl=(17.6, 33.2, 0.659, 1.68, 0.45, 7.3, 0.7, 0.036, 0.006, 0.25),
    macula_opl=(14.9, 27.7, 0.604, 1.67, 0.65, 6.0, 1.5, -0.022, -0.019, 0.20),
    # mm: beyond this distance from the fovea the size of the pit no longer scales the
    # layers
    pit_scale_reach=1.0,
    # by how much the pit is longer along the horizontal through the fovea than along the
    # vertical, beyond the zone that the engine keeps free: its radial scale in the direction
    # t from the fovea, 0 being the horizontal, is multiplied by 1 + this times cos 2t; 0: by
    # nothing. The avascular zone is that of the pit without this
    pit_oval=0.0,
    # mm: how far the inner layers that a small pit keeps at its centre reach
    pit_floor_reach=0.33,
    # --- nerve fibre layer ----------------------------------------------------------------
    # mm from the centre of the disc: the circle on which the profile round the disc is
    # given (Gabriele 2007)
    nfl_ring=1.7,
    # um: thickness on that circle all round the disc
    nfl_base=70.5,
    # um: how much more it is on the nasal side
    nfl_nasal=9.2,
    # um: height of the superior and of the inferior bundle on that circle
    nfl_hump=(91.9, 109.0),
    # degrees from the temporal direction: where the two bundles lie on that circle
    nfl_hump_angle=(88.3, 88.3),
    # relative: how narrow a bundle is (the concentration of a von Mises bell)
    nfl_hump_kappa=8.0,
    # degrees per mm beyond that circle: the bundles lean to the temporal side with
    # distance, as the arcades do
    nfl_bend=15.0,
    # degrees: the angle of the bundles far from the disc
    nfl_bend_floor=43.8,
    # exponent of the fall with distance from the disc: on the bundles and temporally,
    # and nasally off the bundles
    nfl_fall=(1.106, 1.539),
    # (mm, exponent): the layer builds up from nothing at the fovea over this distance
    nfl_fovea=(0.932, 1.6),
    # um: the thinnest layer of fibres far from the disc
    nfl_floor=9.0,
    # (mm from the centre of the disc, mm): beyond the first distance the bundles thin
    # out faster, over the second (Jia 2017: 48 um on the arcades at 5 to 5.5 mm)
    nfl_taper=(5.5, 4.0),
    # disc radii: nearer to the centre of the disc than this the layer is as thick as
    # here
    nfl_disc_floor=0.85,
    # --- outer retina ---------------------------------------------------------------------
    # um: from the outer border of the outer plexiform layer to Bruch's membrane, on the
    # rim of the pit and far out. What it is at the centre of the pit is the first number
    # of outer_centre, the trait of an average eye, and stands there alone.
    outer=(150.0, 128.0),
    # mm: how far the excess of the centre reaches (in units of the size of the pit),
    # and the distance over which the outer retina falls to its far value
    outer_reach=(0.62, 3.0),
    # exponent of the fall of that excess with distance from the fovea
    outer_power=1.6,
    # (um, um, mm): from the external limiting membrane to Bruch's membrane far from the
    # fovea, how much more it is at the fovea, and over what distance. Fitted to Najeeb
    # 2022: the total of the source less the sum of its layers is 89.2 um in the mean of
    # the central sector, 81.6 in the inner and 77.4 in the outer ring, and these three
    # numbers give 89.4, 81.7 and 77.2.
    elm_to_bm=(77.0, 14.0, 1.0),
    # relative: the border of Henle's fibres and the outer nuclear layer lies this share
    # of the way from the outer plexiform layer to the external limiting membrane
    # (assumed)
    hfl_share=0.36,
    # relative: the ellipsoid zone lies this share of the way from the external limiting
    # membrane to Bruch's membrane (assumed)
    ez_share=0.31,
    # relative: the surface that a device fits to the pigment epithelium lies this share
    # of that distance above Bruch's membrane (assumed)
    rpe_share=0.25,
    # --- direction of the nerve fibres ----------------------------------------------------
    # mm: where the fibres are taken to meet temporally, far along the raphe
    fibre_raphe=(-8.0, 0.0),
    # relative: how strongly the fibres are pushed round the fovea
    fibre_fovea=0.08,
    # mm: the fibres leave the disc radially from this far temporal of its centre (not
    # at all) to this far nasal of it (wholly)
    fibre_nasal=(2.0, 1.0),
    # --- traits of an eye -----------------------------------------------------------------
    # um: inner retina at the edge of the avascular zone of the capillaries, the mean
    # over eyes and its standard deviation between them (Chui 2014)
    t_crit=(67.0, 9.0),
    # relative: between-eye standard deviation of the logarithm of the width of the pit
    # beside what the zone of the engine gives it (Dubis 2012)
    pit_width_sd=0.085,
    # um: inner layers that a pit keeps at its centre: in an eye of average pit size,
    # how much less per standard deviation of size, standard deviation, least and most.
    # The first number is assumed: no article is known to print it. That a small zone
    # goes with a thick centre is after Shiihara 2018, which gives the relation alone
    pit_floor=(8.0, 8.0, 4.0, 0.0, 40.0),
    # um: outer retina at the centre: in an eye of average pit size, how much less per
    # standard deviation of size (the same relation), standard deviation. The first number
    # is assumed as well. With the 8 um of pit_floor the centre has 230 um, where 76 white
    # adults have 229 +- 20 um (Ctori and Huntjens 2017, Table 2): found after both were set
    outer_centre=(222.0, 9.0, 8.0),
    # relative: between-eye standard deviation of the logarithm of the thickness of the
    # four layers of cells and synapses (Najeeb 2022)
    layer_scale_sd=0.05,
    # relative: the same for the nerve fibre layer (Gabriele 2007)
    nfl_scale_sd=0.07,
    # degrees: between-eye standard deviation of where each of the two bundles lies
    hump_shift_sd=9.0,
    # relative: between-eye standard deviation of the logarithm of capillary density
    # (Pinhas 2014)
    density_sd=0.10,
    # relative: the same for each bed beside the others (assumed)
    density_bed_sd=0.05,
    # (um, relative): lumen of a capillary, median over eyes and standard deviation of
    # its logarithm (An 2020 and adaptive optics)
    lumen=(6.5, 0.06),
    # (um, relative): width of the capillary-free zone beside an artery, likewise
    # (Balaratnasingam 2018, Arthur 2019)
    free_zone=(30.0, 0.20),
    # (uL per minute, relative, exponent): blood flow of an eye of average calibre,
    # standard deviation of its logarithm, and the power of the calibre trait with which
    # it rises (Riva 1985 for the power)
    blood_flow=(46.0, 0.18, 2.8),
    # --- the avascular zone of the capillaries --------------------------------------------
    # relative: the zone is never wider than this share of the zone that the vessels of
    # the engine keep free
    zone_cap=0.93,
    # (relative, mm, mm): the critical thickness varies along the outline by this much
    # of itself, with wavelengths between these two
    ring_wobble=(0.09, 0.10, 0.40),
    # --- how much of each bed -------------------------------------------------------------
    # mm of vessel per mm^2: the bed of the nerve fibre layer where that layer is thick,
    # and the plateau of the superficial, intermediate and deep bed. The three plateaus
    # are the lengths measured at 2 mm nasal of the fovea (Chan 2012, which has 21.0
    # there for the bed of the nerve fibre layer). They are what the growth of a bed is
    # asked for; how much of it growth leaves is set bed by bed where the beds are grown.
    length_nfl=30.0,
    length_svp=26.9,
    length_icp=23.6,
    length_dcp=21.7,
    # six distances from the fovea (mm), then the share of the plateau at each; linear
    # between them and level beyond (Lavia 2020, Torres-Villaros 2026)
    svp_fall=(0.0, 2.5, 4.0, 8.0, 10.0, 13.0, 1.0, 1.0, 0.77, 0.50, 0.36, 0.30),
    dcp_fall=(0.0, 2.5, 4.5, 8.0, 10.0, 13.0, 1.0, 1.0, 0.88, 0.79, 0.66, 0.60),
    # mm: semi-axes of the ellipse on which the intermediate bed fades: temporal, nasal,
    # superior, inferior (Lavia 2020)
    icp_axes=(7.9, 10.0, 8.5, 7.0),
    # its length per area is exp(-(e / first) ** second) of the elliptical radius e
    icp_fade=(0.685, 2.2),
    # per bed: the share to which it has filled in at its inner edge, the um of inner
    # retina over which it becomes complete, and the um of inner retina beyond the
    # critical thickness at which that begins; for the intermediate and the deep bed the
    # third number is also where the inner edge lies (Tam 2010, Rosen 2019; the largest
    # circle in the zone of the intermediate bed has 522 um, Bonnin 2024)
    rise_svp=(0.30, 60.0, 0.0),
    rise_icp=(0.25, 60.0, 2.0),
    rise_dcp=(0.25, 60.0, 32.0),
    # the length that a bed is asked for goes as this power of that share: superficial,
    # intermediate, deep
    rise_power=(0.75, 0.5, 0.5),
    # mm from the fovea: between these two distances the rules of the foveal slope fade
    # out
    foveal_reach=(0.9, 1.5),
    # disc radii: the superficial, intermediate and deep bed end at this distance from
    # the centre of the disc
    disc_edge=1.0,
    # disc radii: the bed of the nerve fibre layer reaches in to here; inside is the cup
    disc_inner=0.55,
    # um of nerve fibre layer: from this thickness the layer has capillaries (Jia 2017)
    rpc_from=17.9,
    # um: their length per area rises towards length_nfl over this much more
    rpc_rise=24.0,
    # um: thickness from which the layer holds a second and a third sheet of them
    rpc_sheets=(62.0, 125.0),
    # um of thickness over which the sheets move to their new levels where one is added:
    # wide enough for no sheet to move by more than 2 um per um of the layer
    rpc_sheet_blend=20.0,
    # share of the layer at which a sheet lies: one sheet alone; the two of two; the
    # three of three
    rpc_levels=(0.62, 0.38, 0.78, 0.27, 0.55, 0.83),
    # um: no sheet lies nearer to the inner limiting membrane than the first, nor nearer
    # to the outer border of the layer than the second
    rpc_limits=(10.0, 4.0),
    # --- how deep the beds lie ------------------------------------------------------------
    # the superficial bed in the ganglion cell layer (0 its inner, 1 its outer border):
    # its level where the layer is thin, how much deeper it lies where the layer is
    # thick, the um of the layer from which and over which the level changes, the spread
    # of the level from place to place, and its least and greatest value
    svp_level=(0.15, 0.75, 15.0, 25.0, 0.18, 0.1, 1.05),
    # um of inner retina beyond the critical thickness over which the superficial bed
    # leaves the single sheet of the foveal slope
    svp_blend=45.0,
    # um: the intermediate bed below the border of inner plexiform and inner nuclear
    # layer, and the spread of that from place to place
    icp_depth=(1.5, 5.0),
    # relative: it stays below this share of the inner plexiform layer and above this
    # share of the inner nuclear layer
    icp_limits=(0.6, 0.45),
    # um of inner retina beyond the critical thickness from which, and over which, the
    # intermediate bed leaves the single sheet. It leaves the sheet where it begins, since the
    # first number is the third of rise_icp; where that lies as far beyond the first number as
    # the second says, the bed is nowhere on the sheet and begins at its own depth
    icp_blend=(2.0, 30.0),
    # um: on the single sheet the intermediate bed lies this much above the superficial
    one_offset=2.0,
    # relative: where that sheet lies between the middle of the inner nuclear layer (0)
    # and the own depth of the superficial bed in the ganglion cell layer (1)
    sheet_level=0.0,
    # um: the deep bed below the border of inner nuclear and outer plexiform layer
    # (negative: above it), and the spread of that from place to place
    dcp_depth=(-1.0, 2.0),
    # mm: wavelengths of the variation of the depth of a bed from place to place
    depth_noise=(0.06, 0.25),
    # --- how deep a drawn vessel lies -----------------------------------------------------
    # um: centre of a thin artery and of a thin vein below the border of nerve fibre and
    # ganglion cell layer (negative: above it; Nesper 2018)
    boundary_offset=(-3.0, 8.0),
    # um of nerve fibre layer: where the layer is no thicker than the first, a drawn vessel lies
    # among the ganglion cells at the depth of the superficial bed, an artery a little above it
    # and a vein below; from the second on it lies as the other numbers say. (0, 0): it does so
    # everywhere
    with_bed=(0.0, 0.0),
    # um: tissue between the inner limiting membrane and the wall of a vessel
    cover=6.0,
    # relative: a wide vessel sinks into the nerve fibre layer by this share of what the
    # layer has beyond the vessel and its cover (An 2020)
    ride=0.3,
    # um of lumen: from the first diameter, over the second, a vessel rides under the
    # inner limiting membrane instead of lying on the ganglion cell layer
    large=(20.0, 40.0),
    # mm: on the nerve head every vessel rides, and a thin one sinks to its level over
    # this distance outside the edge of the disc
    large_from_disc=0.3,
)

# The overrides of LAYER_PARAMS that belong to the numbers of the side trees of drawn vessels
# and of the lines of the superficial bed between them, which were set with them. The model
# itself never takes them: ``wiring.eye_layers`` does, for fields that are built with side
# trees. With them the superficial bed stays in the ganglion cell layer to the edge of the
# avascular zone, and the two deeper beds begin farther out, the intermediate one at its own
# depth and not on the sheet of the superficial one; and the outline of the zone is half as
# ragged: along it the vessels of published pictures of the superficial slab run in long
# threads. And the pit is longer along the horizontal, but not the avascular zone: the dark
# middle of four published pictures of the deep slab is 1.31 times as wide as high (from its
# second moments) and that of the superficial slab 1.05 times; of nine pictures of the model, on
# the eyes of before the template of the growth engine leaned (docs/model.md, 4.2), that of the
# deep slab was so 1.25 times, and 1.09 times without this, and that of the superficial slab 1.13
# times. And the intermediate bed lies some micrometres deeper: with its ups and downs
# (``middle_level_um`` of the beds) a slab that begins at the deep bed holds it here and there,
# and shows a second, fainter net between the vessels of that bed. This was chosen by pictures and
# is no measurement of its depth.
SIDE_TREE_LAYERS: dict[str, Any] = {
    "pit_oval": 0.09,
    "ring_wobble": (0.045, 0.10, 0.40),
    "sheet_level": 1.0,
    "rise_svp": (0.69, 60.0, 0.0),
    "rise_icp": (0.0, 90.0, 32.0),
    "icp_blend": (0.0, 30.0),
    "icp_depth": (5.0, 6.0),
    "rise_dcp": (0.0, 90.0, 40.0),
}


def _number(value: Any, name: str, default: Any) -> float:
    """A value of a parameter as a number, or an error that names the parameter."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, Real):
        raise ValueError(
            f"Parameter {name!r} of the layer model takes numbers, like {default!r}; "
            f"got {value!r}."
        )
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            f"Parameter {name!r} of the layer model takes finite numbers, like "
            f"{default!r}; got {value!r}."
        )
    return number


def parameters(params: dict[str, Any] | None = None) -> dict[str, Any]:
    """``LAYER_PARAMS`` with the entries of ``params`` in place of the defaults.

    ``params`` is a dictionary of overrides, each under its name, or None for the
    defaults; anything else is an error. A name that the layer model does not have is
    an error: it would otherwise make the
    retina of the defaults without a word. So is a value of another kind than its
    default (text, true or false, a list for a number, a number that is not finite) and
    a list of another length than its default has. Four values are held to what they
    mean: the distances of ``svp_fall`` and ``dcp_fall`` ascend, ``zone_cap`` is above 0,
    ``sheet_level`` is a share from 0 to 1 and ``pit_oval`` makes the pit at the most three
    times as wide as high, or as high as wide; and so are the two of ``with_bed``, which are
    from 0 up and ascend. Every value comes back as a number or as
    a tuple of numbers, whatever kind of whole number, list or array it was given as.
    """
    if params is not None and not isinstance(params, Mapping):
        raise ValueError(
            "The parameters of the layer model are given as a dictionary of overrides of "
            "layers.LAYER_PARAMS, each under its name, or as None for the defaults; got "
            f"{type(params).__name__}."
        )
    given = dict(params or {})
    unknown = sorted(set(given) - set(LAYER_PARAMS), key=str)
    if unknown:
        raise ValueError(
            f"Unknown parameters of the layer model: {unknown}. "
            f"layers.LAYER_PARAMS has: {sorted(LAYER_PARAMS)}."
        )
    check_lengths(given, LAYER_PARAMS, (), "the layer model")
    merged = dict(LAYER_PARAMS)
    for name, value in given.items():
        default = LAYER_PARAMS[name]
        if isinstance(default, tuple):
            merged[name] = tuple(_number(entry, name, default) for entry in value)
        else:
            merged[name] = _number(value, name, default)
    for name in _FALL.values():
        distances = merged[name][: len(merged[name]) // 2]
        if any(later <= sooner for sooner, later in zip(distances, distances[1:])):
            raise ValueError(
                f"Parameter {name!r} of the layer model takes its distances from the "
                f"fovea first and in ascending order, like {LAYER_PARAMS[name]}; got "
                f"{merged[name]}."
            )
    if not merged["zone_cap"] > 0.0:
        raise ValueError(
            "Parameter 'zone_cap' of the layer model takes a share above 0 of the zone "
            f"that the engine planned, like {LAYER_PARAMS['zone_cap']}; got "
            f"{merged['zone_cap']}."
        )
    if not 0.0 <= merged["sheet_level"] <= 1.0:
        raise ValueError(
            "Parameter 'sheet_level' of the layer model is a share from 0 to 1, like "
            f"{LAYER_PARAMS['sheet_level']}; got {merged['sheet_level']}."
        )
    if not 0.0 <= merged["with_bed"][0] <= merged["with_bed"][1]:
        raise ValueError(
            "Parameter 'with_bed' of the layer model is two thicknesses from 0 up, the "
            f"second no less than the first; got {merged['with_bed']}."
        )
    if not abs(merged["pit_oval"]) <= _MOST_OVAL:
        raise ValueError(
            f"Parameter 'pit_oval' of the layer model is a number from -{_MOST_OVAL:g} to "
            f"{_MOST_OVAL:g}, like {SIDE_TREE_LAYERS['pit_oval']}; got {merged['pit_oval']}."
        )
    return merged


def _smoothstep(t: np.ndarray | float) -> np.ndarray:
    """0 up to t = 0, 1 from t = 1, and 3 t^2 - 2 t^3 between."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _ramp(value: np.ndarray | float, start: float, span: float) -> np.ndarray:
    """0 up to ``start``, 1 from ``start + span``, smooth between; a step at ``start``
    where the span is nothing."""
    if span > 0.0:
        return _smoothstep((value - start) / span)
    return (np.asarray(value) >= start).astype(float)


def _bed(bed: int) -> int:
    """The number of a bed, or an error that says which numbers there are."""
    whole = isinstance(bed, Integral) and not isinstance(bed, (bool, np.bool_))
    if not whole or bed not in _BEDS:
        raise ValueError(
            "The beds are numbered 0 (nerve fibre layer), 1 (superficial), 2 "
            f"(intermediate) and 3 (deep); got {bed!r}."
        )
    return operator.index(bed)


def _planar_bed(bed: int, what: str) -> int:
    """The number of the superficial, the intermediate or the deep bed, or an error
    that says that the bed of the nerve fibre layer has no ``what``."""
    bed = _bed(bed)
    if bed not in _PLANAR_BEDS:
        raise ValueError(
            f"The bed of the nerve fibre layer (0) has no {what}: that is said of the "
            "superficial (1), the intermediate (2) and the deep bed (3)."
        )
    return bed


def _sheet(bed: int, sheet: int) -> int:
    """The number of a sheet of a bed, or an error: only the bed of the nerve fibre
    layer has more than one."""
    sheets = _SHEETS if bed == 0 else _SHEETS[:1]
    whole = isinstance(sheet, Integral) and not isinstance(sheet, (bool, np.bool_))
    if not whole or sheet not in sheets:
        raise ValueError(
            "The bed of the nerve fibre layer has the sheets 0, 1 and 2 and every other "
            f"bed the sheet 0; got sheet {sheet!r} of bed {bed}."
        )
    return operator.index(sheet)


def _places(x: np.ndarray | float, y: np.ndarray | float) -> tuple[np.ndarray, np.ndarray]:
    """The coordinates of places as two arrays of one shape."""
    x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
    return x, y


def _eye_traits(
    key: np.uint64, anat: dict[str, Any], engine: dict[str, float], p: dict[str, Any]
) -> dict[str, float]:
    """The traits of the eye of ``key`` by their names (``TRAITS``).

    Each is made of the normal number of its own index, cut off at two standard
    deviations as the engine cuts its own; the last is uniform. The floor of the pit
    and the outer retina at its centre also follow the size of the pit, which is that
    of the zone the engine planned and the trait ``pit_width`` together, in standard
    deviations of the two.
    """
    z = [tissue.trait(key, index) for index in range(16)]
    ring_phase = float(tissue.hash01(key, tissue.STREAMS["traits"], 16))
    planned = math.log(float(anat["eye"]["faz_radius"]) / engine["faz_radius"])
    spread = math.hypot(engine["faz_radius_sd"], p["pit_width_sd"])
    size = (planned + p["pit_width_sd"] * z[0]) / spread if spread > 0.0 else 0.0
    t_crit, t_crit_sd = p["t_crit"]
    floor, floor_per_size, floor_sd, least_floor, most_floor = p["pit_floor"]
    centre, centre_per_size, centre_sd = p["outer_centre"]
    lumen, lumen_sd = p["lumen"]
    free_zone, free_zone_sd = p["free_zone"]
    blood_flow, blood_flow_sd, calibre_power = p["blood_flow"]
    calibre = float(anat["eye"]["caliber"])
    values = [
        math.exp(p["pit_width_sd"] * z[0]),
        t_crit + t_crit_sd * z[1],
        min(max(floor - floor_per_size * size + floor_sd * z[2], least_floor), most_floor),
        centre - centre_per_size * size + centre_sd * z[3],
        math.exp(p["layer_scale_sd"] * z[4]),
        math.exp(p["nfl_scale_sd"] * z[5]),
        p["hump_shift_sd"] * z[6],
        p["hump_shift_sd"] * z[7],
        math.exp(p["density_sd"] * z[8]),
        *(math.exp(p["density_bed_sd"] * z[9 + bed]) for bed in _BEDS),
        lumen * math.exp(lumen_sd * z[13]),
        free_zone * math.exp(free_zone_sd * z[14]),
        blood_flow * math.exp(blood_flow_sd * z[15]) * calibre**calibre_power,
        ring_phase,
    ]
    return dict(zip(TRAITS, values, strict=True))


class Layers:
    """The layers of the retina of one eye and the place of its capillary beds.

    ``seed`` is the seed of the eye and ``anat`` its anatomy: ``state["anat"]`` of a
    grown eye, or ``plexus.eye_anatomy(seed, engine_overrides)`` of one that is not
    grown, which is the same. ``engine_params`` are the parameters of the engine that
    made it (``state["params"]``, or ``plexus.parameters(engine_overrides)``); the
    model reads ``faz_radius`` and ``faz_radius_sd`` of them, the size of the zone of
    an average eye and its spread. ``params`` are overrides of ``LAYER_PARAMS``,
    refused as :func:`parameters` refuses them; the attribute ``params`` holds every
    parameter in force.

    The three belong to one eye, and :meth:`of_seed` and :meth:`of_state` put them
    together. An anatomy that is not the one of the seed with these parameters of the
    engine is refused: the traits would be those of one eye and the landmarks those of
    another. ``any_anatomy`` takes an anatomy as it is given, for an eye that was
    changed by hand.

    ``traits`` holds the traits of the eye by their names (``TRAITS``): ``pit_width``
    (a factor on the radial scale of the pit), ``t_crit`` (um, the inner retina at the
    edge of the avascular zone), ``pit_floor`` (um of inner layers at the centre of the
    pit), ``outer_centre`` (um, the outer retina there), ``layer_scale`` and
    ``nfl_scale`` (factors on the thickness of the layers), ``hump_shift_superior`` and
    ``hump_shift_inferior`` (degrees, where the bundles of the nerve fibre layer lie),
    ``density`` and ``density_bed_0`` to ``density_bed_3`` (factors on the length of
    the beds), ``lumen`` (um, of a capillary), ``free_zone`` (um, beside an artery),
    ``blood_flow`` (uL per minute) and ``ring_phase`` (0 to 1, a turn of the points
    of :meth:`inner_edge`). The layers read the first eight, the densities and the
    last; the others are kept here for whoever builds the beds and solves their flow.

    Places ``x`` and ``y`` are numbers or arrays that broadcast together, in mm; they
    are not held against the edge of the retina, which the model does not know. A
    change to the retina that no parameter expresses, such as a region without the
    capillaries of one bed, is made with a subclass that overrides
    :meth:`bed_present` or :meth:`bed_length`.
    """

    def __init__(
        self,
        seed: int,
        anat: dict[str, Any],
        engine_params: dict[str, Any],
        params: dict[str, Any] | None = None,
        *,
        any_anatomy: bool = False,
    ) -> None:
        self.seed = operator.index(seed)
        key = tissue.seed_key(self.seed)
        self.anat = anat
        self.params = parameters(params)
        try:
            self._engine = {
                name: float(engine_params[name]) for name in ("faz_radius", "faz_radius_sd")
            }
            self._disc = np.array(anat["disc"], dtype=float).ravel()[:2]
            self._disc_radius = float(anat["disc_radius"])
            plexus.avascular_zone_radius(anat, 0.0)
            self.traits = _eye_traits(key, anat, self._engine, self.params)
        except (KeyError, IndexError, TypeError) as missing:
            lacking = (
                f"the entry {missing} is not there"
                if isinstance(missing, KeyError)
                else f"what was given is neither ({missing})"
            )
            raise ValueError(
                "The layers of an eye are made of its anatomy (state['anat'] or "
                "plexus.eye_anatomy(seed, engine_overrides), not the landmarks that a "
                "node table carries) and of the parameters of its engine "
                f"(state['params'] or plexus.parameters(engine_overrides)); {lacking}."
            ) from None
        if not any_anatomy:
            self._refuse_another_eye(engine_params)
        self._depth_noise = {
            bed: tissue.waves(
                key, tissue.STREAMS[f"depth_noise_{bed}"], self.params["depth_noise"]
            )
            for bed in _BEDS[1:]
        }
        self._ring_noise = tissue.waves(
            key, tissue.STREAMS["ring_noise"], self.params["ring_wobble"][1:]
        )

    @classmethod
    def of_seed(
        cls,
        seed: int,
        engine_overrides: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Self:
        """The layers of the eye of a seed, which need not be grown: of its anatomy as
        the engine draws it with ``engine_overrides`` in place of its defaults, and
        with ``params`` in place of the defaults of the layer model."""
        engine = plexus.parameters(engine_overrides)
        return cls(seed, plexus.eye_anatomy(seed, engine), engine, params)

    @classmethod
    def of_state(cls, state: dict[str, Any], params: dict[str, Any] | None = None) -> Self:
        """The layers of the eye of a growth state, at any step of its development,
        with ``params`` in place of the defaults of the layer model."""
        try:
            seed, anat, engine = state["seed"], state["anat"], state["params"]
        except (KeyError, IndexError, TypeError):
            raise ValueError(
                "Layers.of_state takes a growth state, as plexus.init_state and "
                f"plexus.run give it; got {type(state).__name__} without the seed, the "
                "anatomy and the parameters of an eye."
            ) from None
        return cls(seed, anat, engine, params)

    def _refuse_another_eye(self, engine_params: dict[str, Any]) -> None:
        """Raise ``ValueError`` unless the anatomy is the one that the engine draws for
        the seed with these parameters, in everything that the layers read of it."""
        own = plexus.eye_anatomy(self.seed, engine_params)
        directions = np.deg2rad(np.arange(0.0, 360.0, _DESCRIBED_EVERY))
        read = {
            "disc": lambda anat: np.array(anat["disc"], dtype=float).ravel()[:2],
            "disc_radius": lambda anat: float(anat["disc_radius"]),
            "planned zone": lambda anat: plexus.avascular_zone_radius(anat, directions),
            "trait faz_radius": lambda anat: float(anat["eye"]["faz_radius"]),
            "trait caliber": lambda anat: float(anat["eye"]["caliber"]),
        }
        other = [
            name
            for name, entry in read.items()
            if not np.array_equal(entry(own), entry(self.anat))
        ]
        if other:
            raise ValueError(
                f"This anatomy is not that of seed {self.seed} with these parameters of "
                f"the engine: its {', '.join(other)} differ. The layers of an eye are "
                "made of the seed, the anatomy and the engine parameters of one eye; "
                "Layers.of_seed(seed, engine_overrides) and Layers.of_state(state) put "
                "them together, and any_anatomy=True takes an anatomy as it is given."
            )

    # ------------------------------------------------------------------ the layers
    def _pit_scale(self, theta: np.ndarray, r: np.ndarray, oval: bool) -> np.ndarray:
        """Factor on the radial scale of the pit in the direction ``theta`` at the
        distance ``r`` from the fovea: at the centre the pit is as wide and as oval as
        the zone that the vessels keep free, times the trait of the eye; beyond the
        rim that factor is 1. With ``oval`` the pit is longer along the horizontal by
        ``pit_oval`` at every distance."""
        zone = plexus.avascular_zone_radius(self.anat, theta)
        centre = self.traits["pit_width"] * zone / self._engine["faz_radius"]
        near = 1.0 + (centre - 1.0) * np.exp(-((r / self.params["pit_scale_reach"]) ** 2))
        return near * (1.0 + self.params["pit_oval"] * np.cos(2.0 * theta)) if oval else near

    def _nerve_fibre_layer(
        self, x: np.ndarray, y: np.ndarray, r: np.ndarray, pit: np.ndarray
    ) -> np.ndarray:
        """Thickness of the nerve fibre layer, mm."""
        p, traits = self.params, self.traits
        to_fovea = -self._disc / np.hypot(*self._disc)
        vx, vy = x - self._disc[0], y - self._disc[1]
        distance = np.maximum(np.hypot(vx, vy), 1e-6)
        along = (vx * to_fovea[0] + vy * to_fovea[1]) / distance
        across = -(to_fovea[0] * vy - to_fovea[1] * vx) / distance
        # round the disc: 0 is temporal and +90 degrees superior
        phi = np.arctan2(across, along)
        from_disc = np.maximum(distance, p["nfl_disc_floor"] * self._disc_radius)
        lean = p["nfl_bend"] * np.clip(from_disc - p["nfl_ring"], 0.0, None)
        nasal = 0.5 * (1.0 - np.cos(phi))
        profile = p["nfl_base"] + p["nfl_nasal"] * nasal
        bundles = np.zeros_like(distance)
        shifts = (traits["hump_shift_superior"], traits["hump_shift_inferior"])
        for side, height, angle, shift in zip(
            (1.0, -1.0), p["nfl_hump"], p["nfl_hump_angle"], shifts
        ):
            centre = np.deg2rad(np.maximum(angle + shift - lean, p["nfl_bend_floor"]))
            bell = np.exp(p["nfl_hump_kappa"] * (np.cos(phi - side * centre) - 1.0))
            profile = profile + height * bell
            bundles = bundles + bell
        on_bundles, off_bundles = p["nfl_fall"]
        off = nasal * (1.0 - np.clip(bundles, 0.0, 1.0))
        thickness = profile * (p["nfl_ring"] / from_disc) ** (
            on_bundles + (off_bundles - on_bundles) * off
        )
        taper_from, taper_over = p["nfl_taper"]
        beyond = np.clip(distance - taper_from, 0.0, None)
        thickness = thickness * np.exp(-((beyond / taper_over) ** 2))
        reach, steepness = p["nfl_fovea"]
        built = 1.0 - np.exp(-((r / (reach * pit)) ** steepness))
        thickness = np.maximum(thickness, p["nfl_floor"]) * built
        return _UM * traits["nfl_scale"] * thickness

    def _thickness(
        self, x: np.ndarray, y: np.ndarray, oval: bool = True
    ) -> dict[str, np.ndarray]:
        """Thickness of every layer at places, mm, by the names of ``LAYER_NAMES``; without
        ``oval`` that of the same retina with a ``pit_oval`` of 0."""
        p, traits = self.params, self.traits
        r = np.hypot(x, y)
        theta = np.arctan2(y, x)
        pit = self._pit_scale(theta, r, oval)
        layers = {"nfl": self._nerve_fibre_layer(x, y, r, pit)}
        kept = traits["pit_floor"] * np.exp(-((r / (p["pit_floor_reach"] * pit)) ** 2))
        for name in _MACULAR_LAYERS:
            bump, plateau, scale, steepness, far, mid, width, first, second, share = p[
                f"macula_{name}"
            ]
            u = (r / (scale * pit)) ** steepness
            round_fovea = 1.0 + first * np.cos(theta) + second * np.cos(2 * theta)
            decline = far + (1.0 - far) / (1.0 + np.exp((r - mid) / width))
            level = plateau * round_fovea * decline
            um = bump * u * np.exp(1.0 - u) + level * (1.0 - np.exp(-u))
            layers[name] = _UM * (traits["layer_scale"] * um + share * kept)
        ring, far_out = p["outer"]
        reach, far_reach = p["outer_reach"]
        near = np.exp(-((r / (reach * pit)) ** p["outer_power"]))
        away = 1.0 - np.exp(-((r / far_reach) ** 2))
        level = ring + (far_out - ring) * away
        layers["outer"] = _UM * (level + (traits["outer_centre"] - ring) * near)
        return layers

    def _boundaries(
        self, x: np.ndarray, y: np.ndarray, layers: dict[str, np.ndarray]
    ) -> dict[str, np.ndarray]:
        """Depth of every surface of ``BOUNDARIES`` below the inner limiting membrane,
        mm, from the thicknesses of the layers at the same places."""
        p = self.params
        depth = layers["nfl"]
        surfaces = {"z_nfl_gcl": depth}
        for name, layer in zip(BOUNDARIES[1:5], _MACULAR_LAYERS):
            depth = depth + layers[layer]
            surfaces[name] = depth
        far, more, reach = p["elm_to_bm"]
        elm_to_bm = _UM * (far + more * np.exp(-((np.hypot(x, y) / reach) ** 2)))
        nuclear = layers["outer"] - elm_to_bm
        surfaces["z_hfl_onl"] = depth + p["hfl_share"] * nuclear
        surfaces["z_elm"] = depth + nuclear
        surfaces["z_ez"] = surfaces["z_elm"] + p["ez_share"] * elm_to_bm
        surfaces["z_bm"] = depth + layers["outer"]
        surfaces["z_rpe"] = surfaces["z_bm"] - p["rpe_share"] * elm_to_bm
        return {name: surfaces[name] for name in BOUNDARIES}

    def _inner(self, x: np.ndarray, y: np.ndarray, oval: bool = True) -> np.ndarray:
        """Thickness of the inner retina at places, mm; without ``oval`` as
        :meth:`_thickness` has it."""
        layers = self._thickness(x, y, oval)
        return self._boundaries(x, y, layers)["z_opl_onl"]

    @whatever_numpy_reports
    def thickness(
        self, x: np.ndarray | float, y: np.ndarray | float
    ) -> dict[str, np.ndarray]:
        """Thickness of every layer at places, mm: ``nfl``, ``gcl``, ``ipl``, ``inl``,
        ``opl`` and ``outer`` (from the outer border of the outer plexiform layer to
        Bruch's membrane)."""
        layers = self._thickness(*_places(x, y))
        return {name: layers[name] for name in LAYER_NAMES}

    @whatever_numpy_reports
    def boundaries(
        self, x: np.ndarray | float, y: np.ndarray | float
    ) -> dict[str, np.ndarray]:
        """Depth of every surface of ``BOUNDARIES`` at places, mm below the inner
        limiting membrane, from the inside: the outer borders of the five inner layers
        (``z_nfl_gcl`` to ``z_opl_onl``), then ``z_hfl_onl``, ``z_elm``, ``z_ez``,
        ``z_rpe`` (the surface a device fits to the pigment epithelium) and ``z_bm``
        (Bruch's membrane)."""
        x, y = _places(x, y)
        return self._boundaries(x, y, self._thickness(x, y))

    @whatever_numpy_reports
    def inner(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Thickness of the inner retina at places, mm: from the inner limiting
        membrane to the outer border of the outer plexiform layer."""
        return self._inner(*_places(x, y))

    @whatever_numpy_reports
    def fibre_axis(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Direction of the nerve fibres at places, radians from +x towards +y, from 0
        to below pi.

        The fibres run along the field lines of a source at the disc and a sink far
        along the temporal raphe, pushed round the fovea; nasal of the disc they leave
        it radially. A fibre is followed both ways, so the direction is an axis, the
        same with pi added, and it is given modulo pi: a fibre along the horizontal
        has an angle near 0 or near pi.
        """
        p = self.params
        x, y = _places(x, y)
        px, py = x - self._disc[0], y - self._disc[1]
        qx, qy = x - p["fibre_raphe"][0], y - p["fibre_raphe"][1]
        from_disc = px * px + py * py + 1e-9
        from_raphe = qx * qx + qy * qy + 1e-9
        from_fovea = x * x + y * y + 1e-9
        temporal, nasal = p["fibre_nasal"]
        sink = 1.0 - _ramp(x, self._disc[0] - temporal, temporal + nasal)
        ex = px / from_disc - sink * qx / from_raphe - p["fibre_fovea"] * x / from_fovea
        ey = py / from_disc - sink * qy / from_raphe - p["fibre_fovea"] * y / from_fovea
        axis = np.mod(np.arctan2(ey, ex), np.pi)
        # a direction a hair below 0 comes out of the division as pi itself
        return np.where(axis >= np.pi, 0.0, axis)

    # ------------------------------------------------------------------ the avascular zone
    def _contour(
        self, theta: np.ndarray, thickness_um: np.ndarray | float, capped: bool
    ) -> np.ndarray:
        """Distance from the fovea, mm, at which the inner retina has the thickness
        ``thickness_um`` in the directions ``theta``; with ``capped`` never beyond the
        share ``zone_cap`` of the zone that the vessels of the engine keep free, and with a
        pit that ``pit_oval`` has not made oval. That draws a line that is not capped inwards
        on two sides, but never into the avascular zone."""
        target = _UM * np.asarray(thickness_um, dtype=float)
        cosine, sine = np.cos(theta), np.sin(theta)
        nearer, farther = np.zeros_like(theta), np.full_like(theta, _ZONE_SEARCH)
        for _ in range(_HALVINGS):
            middle = 0.5 * (nearer + farther)
            thinner = self._inner(middle * cosine, middle * sine, oval=not capped) < target
            nearer = np.where(thinner, middle, nearer)
            farther = np.where(thinner, farther, middle)
        radius = 0.5 * (nearer + farther)
        if not capped and not self.params["pit_oval"]:
            return radius
        if not capped:
            of_the_zone = np.minimum(thickness_um, self.traits["t_crit"])
            return np.maximum(radius, self._contour(theta, of_the_zone, capped=True))
        planned = plexus.avascular_zone_radius(self.anat, theta)
        return np.minimum(radius, self.params["zone_cap"] * planned)

    @whatever_numpy_reports
    def ring_noise(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """The noise with which the critical thickness varies along the lines about
        the fovea, at places: one number of zero mean and unit variance for each,
        fixed in the tissue of the eye, with the wavelengths of ``ring_wobble``.

        The outline of the zone and the edges that growth reads take their wobble
        from this method, so a subclass that gives another noise here moves them
        all.
        """
        x, y = _places(x, y)
        return tissue.noise(np.stack([x, y], axis=-1), self._ring_noise)

    def _outline_radius(self, theta: np.ndarray, extra_um: float = 0.0) -> np.ndarray:
        """Radius (mm) in the directions ``theta`` of a line about the fovea with its
        wobble: at the point of the smooth line on which the inner retina is
        ``extra_um`` thicker than the critical thickness of the eye, that thickness
        is a little more or less, and the line lies where the inner retina has it.
        With ``extra_um`` 0 it is the outline of the avascular zone. A line outside
        the zone is not held within the cap."""
        relative = self.params["ring_wobble"][0]
        thickness = self.traits["t_crit"] + extra_um
        capped = extra_um <= 0.0
        smooth = self._contour(theta, thickness, capped)
        wobble = self.ring_noise(smooth * np.cos(theta), smooth * np.sin(theta))
        local = thickness * (1.0 + relative * wobble)
        return self._contour(theta, local, capped)

    def _beyond(self, x: np.ndarray, y: np.ndarray, extra_um: float | None) -> np.ndarray:
        """Whether places lie outside a closed line about the fovea: the outline of
        the avascular zone with its wobble (``extra_um`` None), or the line on which
        the inner retina is ``extra_um`` thicker than at the edge of the zone."""
        r = np.asarray(np.hypot(x, y))
        beyond = np.ones(r.shape, dtype=bool)
        near = r < _ZONE_SEARCH
        if near.any():
            theta = np.arctan2(y[near], x[near])
            if extra_um is None:
                line = self._outline_radius(theta)
            else:
                line = self._line(theta, extra_um)
            beyond[near] = r[near] > line
        return beyond

    def _line(self, theta: np.ndarray, extra_um: float) -> np.ndarray:
        """Radius (mm) of the line on which the inner retina is ``extra_um`` thicker
        than the critical thickness of the eye, as far as it is looked for: the contour
        of the zone and any line inside it within the cap, a line outside it not."""
        target = self.traits["t_crit"] + float(extra_um)
        return self._contour(theta, target, capped=extra_um <= 0.0)

    @whatever_numpy_reports
    def zone_radius(self, theta: np.ndarray | float, extra_um: float = 0.0) -> np.ndarray:
        """Radius (mm) of a closed line about the fovea in the directions ``theta``
        (radians from +x towards +y): the line on which the inner retina is
        ``extra_um`` thicker than the critical thickness of the eye.

        With ``extra_um`` 0 it is the smooth contour of the avascular zone of the
        capillaries. That contour, and any line inside it, never leaves the share
        ``zone_cap`` of the zone that the vessels of the engine keep free, and lies where the
        inner retina of the same eye with a ``pit_oval`` of 0 has that thickness; the lines
        outside it, at which the intermediate and the deep bed begin, are not held within that
        share and take the retina as it is, but never lie within the contour of the zone.

        The line is looked for within 1.2 mm of the fovea. Where there is none the
        radius is NaN: in an eye whose inner retina is thicker than that at the fovea
        itself, and, for a line that is not held, in a direction in which the retina
        does not reach that thickness within 1.2 mm.
        """
        theta = np.asarray(theta, dtype=float)
        target = _UM * (self.traits["t_crit"] + float(extra_um))
        radius = self._line(theta, extra_um)
        at_the_fovea = self._inner(np.zeros(()), np.zeros(()))
        none = np.broadcast_to(at_the_fovea >= target, theta.shape)
        if extra_um > 0.0:
            end = _ZONE_SEARCH
            none = none | (self._inner(end * np.cos(theta), end * np.sin(theta)) < target)
        return np.where(none, np.nan, radius)

    @whatever_numpy_reports
    def zone_outline(self, count: int = 2880) -> np.ndarray:
        """The outline of the avascular zone of the capillaries: ``count`` points (count,
        2) of a closed line in mm, in equal steps of direction about the fovea from +x
        towards +y.

        At each point of the smooth contour the critical thickness is a little more or
        less than that of the eye, by a noise fixed in the tissue
        (:meth:`ring_noise`); the outline lies where the inner retina has that
        thickness, within the same cap. :meth:`inner_edge` gives the same line in the
        few points in which the beds read it. A closed line has three points or more.
        """
        count = operator.index(count)
        if count < 3:
            raise ValueError(
                "The outline of the zone is a closed line of three points or more, got "
                f"{count}."
            )
        theta = 2.0 * np.pi * np.arange(count) / count
        radius = self._outline_radius(theta)
        return np.column_stack([radius * np.cos(theta), radius * np.sin(theta)])

    @whatever_numpy_reports
    def inner_edge(self, extra_um: float = 0.0, spacing: float = 0.032) -> np.ndarray:
        """A line about the fovea as the growth of a bed reads it: the points (n, 2)
        of a closed polygon, mm, on the line on which the inner retina is ``extra_um``
        thicker than the critical thickness of the eye, with the wobble of the outline.

        With ``extra_um`` 0 it is the outline of the avascular zone, on which the
        terminal ring is laid, and with the third number of ``rise_icp`` and of
        ``rise_dcp`` the inner edge of the intermediate and of the deep bed.
        ``spacing`` (mm) says how finely the line is sampled: the points are as many
        as that spacing has room for on the circle of the mean radius of the smooth
        line, 12 or more, in equal steps of direction that the trait ``ring_phase``
        turns by a share of one step. Each point lies where :meth:`zone_outline` has
        the line in its direction: where the inner retina has the thickness that the
        wobble asks for at the smooth line. Only a line with ``extra_um`` of 0 or
        less is held within the cap of the zone, and a direction in which the retina
        nowhere has the thickness counts with the end of the search, 0 or 1.2 mm
        (:meth:`zone_radius` has NaN there).

        A polygon is read as a line by the radius of its points in their directions,
        linear in the direction between two neighbours. The three lines of an eye are
        sampled each in its own directions and wobble each at its own places, so
        their polygons are not nested point for point; the smooth lines are.
        """
        if not (isinstance(extra_um, Real) and math.isfinite(extra_um)):
            raise ValueError(
                "An edge lies where the inner retina is so many um thicker than the "
                f"critical thickness of the eye, a finite number; got {extra_um!r}."
            )
        if not (isinstance(spacing, Real) and 0.0 < spacing < math.inf):
            raise ValueError(
                "The points of an edge are asked for with their spacing, a length "
                f"above 0 mm; got {spacing!r}."
            )
        extra_um, spacing = float(extra_um), float(spacing)
        directions = np.linspace(0.0, 2.0 * np.pi, _EDGE_DIRECTIONS)[:-1]
        smooth = self._line(directions, extra_um)
        count = max(_FEWEST_EDGE_POINTS, round(float(2.0 * np.pi * smooth.mean() / spacing)))
        theta = 2.0 * np.pi * (np.arange(count) + self.traits["ring_phase"]) / count
        radius = self._outline_radius(theta, extra_um)
        return np.column_stack([radius * np.cos(theta), radius * np.sin(theta)])

    # ------------------------------------------------------------------ the beds
    def _far_from_fovea(self, r: np.ndarray) -> np.ndarray:
        """0 on the foveal slope, 1 where its rules no longer hold."""
        inner, outer = self.params["foveal_reach"]
        return _ramp(r, inner, outer - inner)

    def _filled(self, bed: int, inner: np.ndarray, r: np.ndarray) -> np.ndarray:
        """Share to which a bed has filled in, by the inner retina (mm) at a place and
        its distance from the fovea: a bed fills in outwards from its inner edge."""
        least, span, start = self.params[_RISE[bed]]
        beyond_um = _PER_MM * inner - self.traits["t_crit"] - start
        share = least + (1.0 - least) * _ramp(beyond_um, 0.0, span)
        return share + (1.0 - share) * self._far_from_fovea(r)

    def _fall(self, bed: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Share of its plateau that the superficial, the intermediate or the deep bed
        has at places, by where they lie towards the periphery. That of the
        intermediate bed is computed as the root of the share of its points per area,
        the square of the share of its length."""
        p = self.params
        if bed == 2:
            temporal, nasal, superior, inferior = p["icp_axes"]
            horizontal = x / np.where(x < 0.0, temporal, nasal)
            vertical = y / np.where(y > 0.0, superior, inferior)
            scale, steepness = p["icp_fade"]
            per_area = np.exp(-2.0 * (np.hypot(horizontal, vertical) / scale) ** steepness)
            return np.sqrt(per_area)
        table = p[_FALL[bed]]
        knots = len(table) // 2
        return np.interp(np.hypot(x, y), table[:knots], table[knots:])

    def _blend(self, bed: int, inner: np.ndarray, r: np.ndarray) -> np.ndarray:
        """How far a bed has left the single sheet of the foveal slope, 0 to 1, by the
        inner retina (mm) at a place and its distance from the fovea."""
        if bed == 3:
            return np.ones(np.shape(inner))
        beyond_um = _PER_MM * inner - self.traits["t_crit"]
        start, span = (
            (0.0, self.params["svp_blend"]) if bed == 1 else self.params["icp_blend"]
        )
        return np.maximum(_ramp(beyond_um, start, span), self._far_from_fovea(r))

    def _own_depth(
        self,
        surfaces: dict[str, np.ndarray],
        layers: dict[str, np.ndarray],
        wave: np.ndarray,
    ) -> np.ndarray:
        """Depth (mm) of the superficial bed where it has left the single sheet: in the
        ganglion cell layer, from the surfaces and thicknesses and the noise of its depth."""
        thin, deeper, from_um, over_um, spread, least, most = self.params["svp_level"]
        level = thin + deeper * _ramp(_PER_MM * layers["gcl"], from_um, over_um)
        level = np.clip(level + spread * wave, least, most)
        return surfaces["z_nfl_gcl"] + level * layers["gcl"]

    def _single_sheet(
        self,
        surfaces: dict[str, np.ndarray],
        layers: dict[str, np.ndarray],
        x: np.ndarray,
        y: np.ndarray,
    ) -> np.ndarray:
        """Depth (mm) of the single sheet at places, from the surfaces and thicknesses
        there: the middle of the inner nuclear layer, and with ``sheet_level`` above 0
        that share of the way from there to the own depth of the superficial bed."""
        middle = 0.5 * (surfaces["z_ipl_inl"] + surfaces["z_inl_opl"])
        share = self.params["sheet_level"]
        if share <= 0.0:
            return middle
        own = self._own_depth(surfaces, layers, self.depth_noise(1, x, y))
        return (1.0 - share) * middle + share * own

    @whatever_numpy_reports
    def fall(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Share of its plateau that a bed has at places, by where they lie towards
        the periphery: 1 about the fovea and less far out.

        For the superficial (1) and the deep bed (3) it is a table of the distance
        from the fovea (``svp_fall``, ``dcp_fall``), for the intermediate bed (2) a
        fall on an ellipse about the fovea (``icp_axes``, ``icp_fade``).
        :meth:`bed_length` is this share times the plateau of the bed, the traits of
        the eye and a power of :meth:`filled`. The bed of the nerve fibre layer (0)
        has no fall and is refused.
        """
        bed = _planar_bed(bed, "fall towards the periphery")
        return self._fall(bed, *_places(x, y))

    @whatever_numpy_reports
    def filled(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Share to which a bed has filled in at places, from its least at the inner
        edge of the bed and inside it to 1 where the bed is complete.

        It rises with the inner retina, from the thickness at which the bed begins
        over the span of its ``rise_svp``, ``rise_icp`` or ``rise_dcp``, and is 1
        beyond the foveal slope whatever the thickness. :meth:`bed_length` takes it to
        the power of the bed (``rise_power``); here it is the share itself. The bed
        of the nerve fibre layer (0) has no such share and is refused.
        """
        bed = _planar_bed(bed, "fill-in from an inner edge")
        x, y = _places(x, y)
        return self._filled(bed, self._inner(x, y), np.hypot(x, y))

    @whatever_numpy_reports
    def single_sheet(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """Depth (mm below the inner limiting membrane) of the one sheet on which the
        superficial and the intermediate bed meet at the edge of the avascular zone:
        the middle of the inner nuclear layer, at any place, or with ``sheet_level``
        above 0 that share of the way from there to the depth that the superficial bed
        has away from the fovea, in the ganglion cell layer."""
        x, y = _places(x, y)
        layers = self._thickness(x, y)
        return self._single_sheet(self._boundaries(x, y, layers), layers, x, y)

    @whatever_numpy_reports
    def blend(self, bed: int, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """How far a bed has left the single sheet of the foveal slope at places: 0
        where it lies on the sheet, 1 where it lies at its own depth, between where
        it is on its way.

        The superficial bed (1) leaves the sheet over ``svp_blend`` um of inner retina
        beyond the critical thickness of the eye, the intermediate bed (2) from and
        over the two numbers of ``icp_blend``; beyond the foveal slope both are 1
        whatever the thickness. The deep bed (3) is never on the sheet: 1 everywhere.
        :meth:`bed_depth` of the superficial bed is the sheet and its own depth in
        these shares. The bed of the nerve fibre layer (0) is refused.
        """
        bed = _planar_bed(bed, "single sheet to leave")
        x, y = _places(x, y)
        return self._blend(bed, self._inner(x, y), np.hypot(x, y))

    @whatever_numpy_reports
    def depth_noise(
        self, bed: int, x: np.ndarray | float, y: np.ndarray | float
    ) -> np.ndarray:
        """The noise with which the depth of a bed varies from place to place: one
        number of zero mean and unit variance for each place, fixed in the tissue of
        the eye, a noise of its own for the superficial (1), the intermediate (2) and
        the deep bed (3), with the wavelengths of the parameter ``depth_noise``.

        :meth:`bed_depth` takes it from this method, so a subclass that gives another
        noise here moves the beds with it. The bed of the nerve fibre layer (0) has
        none and is refused.
        """
        bed = _planar_bed(bed, "noise of its depth")
        x, y = _places(x, y)
        return tissue.noise(np.stack([x, y], axis=-1), self._depth_noise[bed])

    @whatever_numpy_reports
    def bed_present(
        self, bed: int, x: np.ndarray | float, y: np.ndarray | float, sheet: int = 0
    ) -> np.ndarray:
        """Whether a bed is there at places (bool).

        The superficial, the intermediate and the deep bed end at a closed line about
        the fovea and at the nerve head, and nowhere else; how thick the retina is at a
        place far from both is never asked, and neither is whether the place lies on
        the retina of the eye at all. The superficial bed (1) lies outside the
        outline of the avascular zone, the intermediate (2) and the deep bed (3) outside
        the lines on which the inner retina is thicker than at the edge of the zone by
        the third number of ``rise_icp`` and of ``rise_dcp``, and all three outside
        ``disc_edge`` disc radii from the centre of the disc. The bed of the nerve fibre
        layer (0) lies outside the smooth contour of the zone, reaches onto the nerve
        head as far as ``disc_inner`` disc radii, and has its sheet ``sheet`` (0, 1 or
        2) only where the layer is thick enough for it.
        """
        bed, p = _bed(bed), self.params
        sheet = _sheet(bed, sheet)
        x, y = _places(x, y)
        disc_radii = np.hypot(x - self._disc[0], y - self._disc[1]) / self._disc_radius
        if bed == 0:
            from_um = (p["rpc_from"], *p["rpc_sheets"])[sheet]
            room = self._thickness(x, y)["nfl"] >= _UM * from_um
            return (disc_radii > p["disc_inner"]) & self._beyond(x, y, 0.0) & room
        extra_um = None if bed == 1 else p[_RISE[bed]][2]
        return (disc_radii > p["disc_edge"]) & self._beyond(x, y, extra_um)

    @whatever_numpy_reports
    def bed_length(
        self, bed: int, x: np.ndarray | float, y: np.ndarray | float
    ) -> np.ndarray:
        """Length of vessel per area that a bed is to have at places, mm per mm^2.

        The value is given at every place, whether the bed is present there or not: it
        is what the bed would have, so that an empty place beside a bed knows how dense
        its neighbour is. For the superficial, intermediate and deep bed it is the
        plateau of the bed (``length_svp``, ``length_icp``, ``length_dcp``), times its
        fall towards the periphery (:meth:`fall`), times the share to which the bed
        has filled in near its inner edge (:meth:`filled`) to the power of the bed
        (``rise_power``). For the bed of the nerve fibre layer it is the length of all
        its sheets together, which follows the thickness of the layer. Each is
        multiplied by the traits ``density`` and ``density_bed_`` of the eye.
        """
        bed, p, traits = _bed(bed), self.params, self.traits
        x, y = _places(x, y)
        layers = self._thickness(x, y)
        density, of_bed = traits["density"], traits[f"density_bed_{bed}"]
        if bed == 0:
            beyond_um = layers["nfl"] / _UM - p["rpc_from"]
            share = np.clip(1.0 - np.exp(-beyond_um / p["rpc_rise"]), 0.0, None)
            return density * of_bed * p[_LENGTH[bed]] * share
        inner = self._boundaries(x, y, layers)["z_opl_onl"]
        filled = self._filled(bed, inner, np.hypot(x, y))
        asked = filled ** p["rise_power"][bed - 1]
        return p[_LENGTH[bed]] * density * of_bed * self._fall(bed, x, y) * asked

    def _sheet_depth(self, nfl: np.ndarray, sheet: int) -> np.ndarray:
        """Depth (mm) of a sheet of the bed of the nerve fibre layer where that layer
        has the thickness ``nfl`` (mm)."""
        p = self.params
        blend = p["rpc_sheet_blend"]
        two, three = (
            _ramp(nfl / _UM, start - 0.5 * blend, blend) for start in p["rpc_sheets"]
        )
        alone, upper_of_two, lower_of_two, upper, middle, lower = p["rpc_levels"]
        level = (
            alone + (upper_of_two - alone) * two + (upper - upper_of_two) * three,
            lower_of_two + (middle - lower_of_two) * three,
            lower,
        )[sheet]
        roof, floor = (_UM * limit for limit in p["rpc_limits"])
        held = np.minimum(np.maximum(level * nfl, roof), nfl - floor)
        return np.maximum(held, 0.0)

    @whatever_numpy_reports
    def bed_depth(
        self, bed: int, x: np.ndarray | float, y: np.ndarray | float, sheet: int = 0
    ) -> np.ndarray:
        """Depth of a bed at places, mm below the inner limiting membrane.

        The deep bed (3) lies at the border of the inner nuclear and the outer
        plexiform layer, the intermediate bed (2) just below the border of the inner
        plexiform and the inner nuclear layer, the superficial bed (1) in the ganglion
        cell layer, at its top where that layer is thin and near its bottom where it is
        thick; each a little higher or lower from place to place
        (:meth:`depth_noise`). Towards the edge of the avascular zone the superficial
        and the intermediate bed meet on one sheet, by default in the middle of the inner
        nuclear layer (:meth:`single_sheet`, :meth:`blend`). With ``sheet_level`` 1 that
        sheet is the depth that the superficial bed has elsewhere, and the bed stays in
        the ganglion cell layer. A sheet (0, 1 or 2) of the bed of the
        nerve fibre layer (0) lies at a share of that layer, which moves smoothly where
        the layer has room for one sheet more, and keeps its distances from the two
        borders of the layer. The depth is given also where the bed is not present.
        """
        bed, p = _bed(bed), self.params
        sheet = _sheet(bed, sheet)
        x, y = _places(x, y)
        layers = self._thickness(x, y)
        if bed == 0:
            return self._sheet_depth(layers["nfl"], sheet)
        surfaces = self._boundaries(x, y, layers)
        wave = self.depth_noise(bed, x, y)
        if bed == 3:
            below, spread = p["dcp_depth"]
            return surfaces["z_inl_opl"] + _UM * (below + spread * wave)
        one_sheet = self._single_sheet(surfaces, layers, x, y)
        apart = self._blend(bed, surfaces["z_opl_onl"], np.hypot(x, y))
        if bed == 1:
            own = self._own_depth(surfaces, layers, wave)
            return (1.0 - apart) * one_sheet + apart * own
        below, spread = p["icp_depth"]
        of_ipl, of_inl = p["icp_limits"]
        own = np.clip(
            surfaces["z_ipl_inl"] + _UM * (below + spread * wave),
            surfaces["z_gcl_ipl"] + of_ipl * layers["ipl"],
            surfaces["z_ipl_inl"] + of_inl * layers["inl"],
        )
        return (1.0 - apart) * (one_sheet - _UM * p["one_offset"]) + apart * own

    @whatever_numpy_reports
    def vessel_depth(
        self,
        x: np.ndarray | float,
        y: np.ndarray | float,
        radius: np.ndarray | float,
        vtype: np.ndarray | int,
    ) -> np.ndarray:
        """Depth (mm below the inner limiting membrane) of the centre of a drawn vessel
        at places, by the radius of its lumen (mm) and its type (1 artery, 2 vein),
        before any crossing with another vessel is looked at.

        A thin vessel lies at the border of the nerve fibre and the ganglion cell
        layer, an artery just above and a vein just below it. A wide one rides in the
        nerve fibre layer under the inner limiting membrane. On the nerve head every
        vessel rides, and a thin one sinks to its border over a short distance outside
        the edge of the disc. No vessel has less than ``cover`` of tissue over its
        wall. A radius that is no length from 0 to 0.2 mm is refused: a lumen in um
        would come back as a depth of millimetres.
        """
        p = self.params
        x, y, radius, vtype = np.broadcast_arrays(
            np.asarray(x, dtype=float),
            np.asarray(y, dtype=float),
            np.asarray(radius, dtype=float),
            np.asarray(vtype),
        )
        if not np.isin(vtype, (ARTERY, VEIN)).all():
            raise ValueError(
                f"A drawn vessel is an artery ({ARTERY}) or a vein ({VEIN}); got the "
                f"types {np.unique(vtype).tolist()}."
            )
        impossible = ~((radius >= 0.0) & (radius <= _WIDEST_RADIUS))
        if impossible.any():
            raise ValueError(
                "The radius of a drawn vessel is a length in mm, from 0 to "
                f"{_WIDEST_RADIUS}; got {float(radius[impossible].ravel()[0])}."
            )
        nfl = self._thickness(x, y)["nfl"]
        above, below = p["boundary_offset"]
        at_border = nfl + _UM * np.where(vtype == ARTERY, above, below)
        cover = _UM * p["cover"]
        covered = radius + cover
        riding = covered + p["ride"] * np.maximum(nfl - 2.0 * radius - cover, 0.0)
        outside_disc = np.hypot(x - self._disc[0], y - self._disc[1]) - self._disc_radius
        rides = np.maximum(
            _ramp(2.0 * _PER_MM * radius, *p["large"]),
            1.0 - _ramp(outside_disc, 0.0, p["large_from_disc"]),
        )
        depth = (1.0 - rides) * at_border + rides * riding
        thin, thick = p["with_bed"]
        if thick > 0.0:
            in_bed = 1.0 - _ramp(_PER_MM * nfl, thin, thick - thin)
            level = self.bed_depth(1, x, y) + (at_border - nfl)
            depth = depth + in_bed * (level - depth)
        return np.maximum(covered, depth)

    def describe(self) -> dict[str, Any]:
        """What tells this model from every other, in the plain values that a
        description file holds: its class, the seed, what it reads of the anatomy (the
        disc and the radius of the planned zone in directions 15 degrees apart) and of
        the parameters of the engine, the traits and the parameters in force.

        Two models with equal descriptions give the same layers and the same beds. A
        subclass that takes values of its own has to add them here.
        """
        directions = np.deg2rad(np.arange(0.0, 360.0, _DESCRIBED_EVERY))
        planned = plexus.avascular_zone_radius(self.anat, directions)
        return {
            "model": f"{type(self).__module__}.{type(self).__qualname__}",
            "seed": self.seed,
            "disc": [float(value) for value in self._disc],
            "disc_radius": self._disc_radius,
            "planned_zone_mm": [float(radius) for radius in planned],
            "engine": dict(self._engine),
            "traits": dict(self.traits),
            "parameters": {
                name: list(value) if isinstance(value, tuple) else value
                for name, value in self.params.items()
            },
        }
