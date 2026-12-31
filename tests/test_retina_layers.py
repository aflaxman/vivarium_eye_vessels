"""The layer model: thicknesses and boundaries, the avascular zone, the place of the beds.

Most of what is asserted here holds for the layers of any eye: boundaries in their order,
the critical thickness on the contour of the zone, beds that end where the model says
and nowhere else, depths between the borders that are named for them. Six tests hold
numbers. One compares the mean eye with the thicknesses measured in young eyes, sector by
sector, as the model was fitted. Four read the retina near the fovea in the eyes of the
seeds 0 to 999: no eye is thinner beside the centre of its pit than at it; the whole
retina of the mean eye lies within 6 um of two measured groups of white adults, of which
the numbers of one are computed from a published table of single subjects with a scale
that is assumed and those of the other are printed means of a group (the comments at the
numbers say which); and the mean deep bed enters the deep slab of a PLEX Elite preset
where it did, which pins the layer model and that slab rule together. None of them holds
the inner or the outer retina alone against a group: near the fovea their split in the
model is that of no measured group. The sixth,
``test_the_layers_of_a_seed_are_the_layers_they_were``, holds the eye of one seed as this
version of the model computes it, so that a change which was not meant to alter the
layers is seen to have altered them. Of its numbers the lengths of the superficial, the
intermediate and the deep bed and one depth of the intermediate bed were measured again
when the plateaus, the fill-in and the blend of the intermediate bed took the values of
the grown beds; every thickness, every boundary and every line about the fovea is the
number that it was before.

Eyes are made from ``plexus.eye_anatomy``, which takes milliseconds; one eye is grown on a
coarse plexus where the growth state itself is the subject.
"""

import ast
import copy
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.surfaces import from_layer_grid, slab_bounds
from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    VESSEL_TYPES,
    geometry,
    interchange,
    layers,
    plexus,
    tissue,
    whatever_numpy_reports,
)

UM = 1e-3
SEED = 11
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
# twenty eyes; the last two seeds do not fit a signed number of 64 bits
EYES = (*range(18), 2**63, 10**30)
# an eye whose four layers of cells and synapses are as thin as the model makes them: its
# trait layer_scale is exp(-0.1), two standard deviations below the median
THIN_EYE = 23
# the eye of this seed would have a zone larger than the engine planned, in every direction
THE_CAPPED_EYE = 2
# the forty eyes over which the mean eye was compared with the measured one
MEAN_EYE_SEEDS = range(5001, 5041)

# Mean thickness (um) of the five inner layers in the nine sectors of the ETDRS grid, eyes
# under 30 years: Najeeb S, Ganne P, Damagatla M, Chaitanya G, Krishnappa NC. Mapping the
# thickness of retinal layers using Spectralis spectral domain optical coherence tomography
# in Indian eyes. Indian J Ophthalmol 2022;70(8):2990-2997, Table 2,
# doi:10.4103/ijo.IJO_81_22. Per layer: centre (within 0.5 mm of the fovea), then superior,
# nasal, inferior, temporal of the inner ring (0.5 to 1.5 mm) and of the outer ring (1.5
# to 3 mm). The centre is not compared: the segmentation of the source never returns a
# layer of no thickness there.
MEASURED_IN_YOUNG_EYES = {
    "nfl": (9.9, 22.6, 20.1, 24.4, 16.3, 35.9, 46.8, 39.5, 17.5),
    "gcl": (11.2, 53.2, 50.8, 52.4, 47.1, 36.4, 41.0, 34.9, 38.1),
    "ipl": (17.1, 41.9, 41.9, 41.7, 40.5, 29.2, 31.5, 28.1, 32.8),
    "inl": (13.8, 39.6, 39.4, 40.7, 36.8, 32.5, 35.4, 32.4, 33.9),
    "opl": (20.8, 32.2, 29.5, 34.7, 32.0, 25.6, 27.9, 27.3, 27.5),
}
SECTORS = ("centre", *(f"{ring} {side}" for ring in ("inner", "outer") for side in "SNIT"))
# The same source, its total thickness less the sum of its layers down to the external
# limiting membrane: from that membrane to Bruch's membrane, um, in the centre, the inner
# and the outer ring (the means of its sectors).
ELM_TO_BRUCH = {"centre": 89.2, "inner": 81.6, "outer": 77.4}

# The thousand eyes in which the retina near the fovea is read; none of them is grown.
NEAR_THE_FOVEA_SEEDS = range(1000)
# Thickness of the whole retina (um), from the inner limiting membrane to Bruch's membrane,
# of the 76 white adults of 18 to 39 years of Ctori I, Huntjens B. The association between
# foveal morphology and macular pigment spatial distribution: an ethnicity study. PLoS One
# 2017;12(1):e0169520, doi:10.1371/journal.pone.0169520, by the degrees from the centre of
# the fovea at which the article measured. The article prints one of the five, the mean at
# the centre, as 229 +- 20 um (its Table 2). The five numbers here are not printed: they
# are means COMPUTED from the table of single subjects that the article publishes as its
# supporting file S1 (75 of the 76 subjects at 2.8 degrees). Two things are ASSUMED that
# neither the article nor the file says: that a degree is 0.288 mm on these retinas, and
# that the places lie on the nasal side. The group is volunteers who were examined at one
# division of optometry, 52 women and 24 men as the article has it and 51 and 25 in its
# file: with women and men weighted alike the five means, computed likewise, are 0.9 to
# 3.5 um higher.
WHOLE_RETINA_OF_A_WHITE_GROUP = {0.0: 229.5, 0.8: 254.9, 1.8: 312.3, 2.8: 345.3, 3.8: 358.2}
MM_IN_A_DEGREE = 0.288
# Mean thickness of the whole retina (um) in the central sector of the ETDRS grid, the
# circle of 1 mm about the fovea, of white Spanish adults: PRINTED means of a group, by
# the map of the software of the device. Of all 297 subjects of 18 to 87 years, as
# 278.2 +- 21.12 um in Nieves-Moreno M, Martinez-de-la-Casa JM, Cifuentes-Canorea P, et
# al. Normative database for separate inner retinal layers thickness using spectral domain
# optical coherence tomography in Caucasian population. PLoS One 2017;12(7):e0180450,
# doi:10.1371/journal.pone.0180450, and as 278.20 +- 21.13 um in Table 2 of Nieves-Moreno
# M, Martinez-de-la-Casa JM, Morales-Fernandez L, et al. Impacts of age and sex on retinal
# layer thicknesses measured by spectral domain optical coherence tomography with
# Spectralis. PLoS One 2018;13(3):e0194169, doi:10.1371/journal.pone.0194169, whose 297
# subjects are those of the first article by every count that the two give. And of the 56
# subjects of 18 to 33 years, as 277 um in Table 2 of the first article.
CENTRAL_SECTOR_OF_WHITE_ADULTS = {
    "all 297, of 18 to 87 years": 278.2,
    "18 to 33 years": 277.0,
}
# Where the mean deep bed of the thousand eyes enters the deep slab of the preset plex_3mm
# of the OCTA instrument: mm from the fovea on the nasal and on the temporal meridian, as
# this version of the layer model and of the slab rule give it.
WHERE_THE_DEEP_BED_ENTERS_THE_DEEP_SLAB = {"nasal": 0.8583, "temporal": 0.9235}

TRAIT_NAMES = """
    pit_width t_crit pit_floor outer_centre layer_scale nfl_scale hump_shift_superior
    hump_shift_inferior density density_bed_0 density_bed_1 density_bed_2 density_bed_3
    lumen free_zone blood_flow ring_phase
""".split()
# What six entries of the parameters were before the beds were grown: the plateaus of an
# earlier design, its fill-in with a square root for every bed, and an intermediate bed
# that began 20 um beyond the critical thickness.
THE_BEDS_OF_AN_EARLIER_DESIGN = {
    "length_svp": 28.0,
    "length_icp": 26.0,
    "length_dcp": 22.5,
    "rise_svp": (0.15, 45.0, 0.0),
    "rise_icp": (0.4, 40.0, 20.0),
    "rise_dcp": (0.4, 40.0, 32.0),
    "rise_power": (0.5, 0.5, 0.5),
    "icp_blend": (20.0, 30.0),
}

# The eye of SEED with the defaults of the engine and of the layer model, as this version
# computes it. Places (mm): the fovea, the slope of the pit, 1 mm temporal, 2 mm nasal,
# 6 mm temporal and superior, just outside the edge of the disc, and in the cup.
PLACES = (
    (0.0, 0.0),
    (0.3, 0.1),
    (-1.0, 0.0),
    (2.0, 0.0),
    (-4.24, 4.24),
    (4.0, 1.5),
    (5.2, 0.9),
)
DIRECTIONS = (0.0, np.pi / 4, np.pi / 2, 2.0, 4.0)
OUTLINE_POINTS = (0, 720, 1440, 2160, 2879)
THE_LAYERS_OF_THE_SEED: dict[str, Any] = dict(
    traits=dict(
        pit_width=1.1853048513203654,
        t_crit=71.40764680862208,
        pit_floor=17.649199111365135,
        outer_centre=234.17968421379743,
        layer_scale=1.0749801257982927,
        nfl_scale=1.0438603990661492,
        hump_shift_superior=-9.959462883242756,
        hump_shift_inferior=-10.437039862267584,
        density=0.8472499480635766,
        density_bed_0=0.9881780687946341,
        density_bed_1=0.9593831784988542,
        density_bed_2=0.9670637368962199,
        density_bed_3=1.0593600388417321,
        lumen=6.083753793940628,
        free_zone=26.280618748876883,
        blood_flow=54.8679214876402,
        ring_phase=0.9897709936808269,
    ),
    # um
    thickness=dict(
        nfl=(
            0.0,
            6.065832735,
            16.918787997,
            43.070643615,
            9.394743564,
            229.698841598,
            259.304423081,
        ),
        gcl=(
            5.294759733,
            23.03595077,
            57.426539981,
            45.401593639,
            18.150278356,
            28.321407969,
            22.837804352,
        ),
        ipl=(
            4.412299778,
            19.404276221,
            48.26259448,
            38.099614056,
            19.812542782,
            23.542639245,
            22.145675698,
        ),
        inl=(
            4.412299778,
            24.415781757,
            43.675041404,
            37.629670676,
            32.209560989,
            36.787702357,
            36.080586469,
        ),
        opl=(
            3.529839822,
            21.926355982,
            36.346106967,
            28.08373868,
            24.954728023,
            26.322124841,
            24.776682358,
        ),
        outer=(
            234.179684214,
            206.740028418,
            156.946308115,
            142.227344711,
            128.404954822,
            130.895809478,
            128.996603789,
        ),
    ),
    # um below the inner limiting membrane
    boundaries=dict(
        z_opl_onl=(
            17.649199111,
            94.848197466,
            202.629070829,
            192.285260666,
            104.521853715,
            344.672716009,
            365.145171958,
        ),
        z_hfl_onl=(
            69.193885428,
            136.994227109,
            229.555629367,
            215.674793942,
            123.027637451,
            364.075207361,
            383.863949322,
        ),
        z_elm=(
            160.828883325,
            211.920502031,
            277.425066768,
            257.256186432,
            155.926808537,
            398.568525321,
            417.141775747,
        ),
        z_ez=(
            189.038883325,
            239.717496425,
            302.891663543,
            281.205676305,
            179.796808537,
            422.438525372,
            441.011775747,
        ),
        z_rpe=(
            229.078883325,
            279.17129492,
            339.0378009,
            315.198500641,
            213.676808537,
            456.318525445,
            474.891775747,
        ),
        z_bm=(
            251.828883325,
            301.588225884,
            359.575378944,
            334.512605377,
            232.926808537,
            475.568525487,
            494.141775747,
        ),
    ),
    # mm: the lines on which the inner retina is 0, 2, 20 and 32 um thicker than at the
    # edge of the zone, in DIRECTIONS: the smooth contour of the zone, the line at which
    # the intermediate bed begins, one between, and the line at which the deep bed begins
    zone_radius={
        0.0: (0.228520978487, 0.268149453413, 0.238717334729, 0.256422618579, 0.247901337629),
        2.0: (0.234511030919, 0.275060158514, 0.244997388788, 0.263130565442, 0.254426774697),
        20.0: (0.287591465365, 0.335901618528, 0.30072289902, 0.322516666388, 0.312335223716),
        32.0: (
            0.322870228754,
            0.375915532967,
            0.337856978935,
            0.361946826323,
            0.350939972175,
        ),
    },
    # mm: the points OUTLINE_POINTS of the outline of 2880 points
    outline=(
        (0.232176663133, 0.0),
        (0.0, 0.220893890073),
        (-0.258332125645, 0.0),
        (0.0, -0.241534408915),
        (0.231905618072, -0.000505940376),
    ),
    # mm per mm^2, beds 0 to 3
    bed_length=(
        (0.0, 0.0, 0.0, 16.316865388, 0.0, 25.113321857, 25.115939027),
        (
            8.863329022,
            13.717034761,
            21.865324665,
            21.865324665,
            13.88999294,
            16.434849868,
            14.951106255,
        ),
        (
            9.66826747,
            13.224556911,
            18.871162633,
            18.089913294,
            6.063535792,
            13.324820242,
            10.932136136,
        ),
        (
            9.738338706,
            9.738338706,
            19.476677412,
            19.476677412,
            16.390103194,
            17.405914881,
            16.750176891,
        ),
    ),
    # um: the three sheets of bed 0, then beds 1 to 3
    sheet_depth=(
        (
            0.0,
            2.065832735,
            10.489648558,
            26.703799042,
            5.394743564,
            62.018687231,
            70.012194232,
        ),
        (
            0.0,
            2.065832735,
            12.918787997,
            33.59510202,
            5.394743564,
            126.334362879,
            142.617432694,
        ),
        (
            0.0,
            2.065832735,
            12.918787997,
            35.748634201,
            5.394743564,
            190.650038526,
            215.222671157,
        ),
    ),
    bed_depth=(
        (
            11.9132094,
            36.065146674,
            66.746358735,
            90.742316937,
            11.2097714,
            256.076042564,
            265.591261022,
        ),
        (
            9.9132094,
            59.33906322,
            120.790327379,
            133.242907688,
            50.266489352,
            279.322892844,
            300.77003467,
        ),
        (
            14.12231526,
            75.250180254,
            165.317883256,
            161.058172445,
            78.909132847,
            318.29927517,
            339.017688464,
        ),
    ),
    bed_present=(
        (False, False, False, True, False, True, False),
        (False, True, True, True, True, True, False),
        (False, True, True, True, True, True, False),
        (False, False, True, True, True, True, False),
    ),
    sheets_present=(0, 0, 0, 1, 0, 3, 0),
    # um, of a vessel with this radius (mm) and type
    vessel_depth={
        (0.006, ARTERY): (
            12.0,
            12.0,
            13.918787997,
            40.070643615,
            12.0,
            75.624060026,
            84.391326924,
        ),
        (0.006, VEIN): (
            12.0,
            14.065832735,
            24.918787997,
            51.070643615,
            17.394743564,
            75.632383921,
            84.391326924,
        ),
        (0.018, ARTERY): (24.0, 24.0, 24.0, 34.526837029, 24.0, 80.420427781, 89.191326924),
        (0.045, VEIN): (51.0, 51.0, 51.0, 51.0, 51.0, 91.109652479, 99.991326924),
    },
    # radians, from 0 to below pi
    fibre_axis=(
        0.112231720842,
        0.202263567392,
        0.108932002977,
        0.21875095846,
        0.470557592391,
        2.453112311981,
        0.09395986592,
    ),
)


# What the eye of SEED had at PLACES with the entries of that earlier design: the length
# of the superficial, the intermediate and the deep bed (mm per mm^2) and the depth of
# the intermediate bed (um), as they were written down then.
AS_AN_EARLIER_DESIGN_HAD_THEM: dict[str, Any] = dict(
    bed_length=(
        (
            8.814695435,
            17.65337129,
            22.759445748,
            22.759445748,
            14.457985216,
            17.106906925,
            15.562489782,
        ),
        (
            13.473176306,
            13.666540061,
            20.790263918,
            19.929565493,
            6.680166551,
            14.679886707,
            12.043878794,
        ),
        (
            12.772257071,
            12.772257071,
            20.194711603,
            20.194711603,
            16.99434663,
            18.047607596,
            17.367694933,
        ),
    ),
    bed_depth_2=(
        9.9132094,
        58.742345938,
        120.790327379,
        133.242907688,
        50.266489352,
        279.322892844,
        300.77003467,
    ),
)


def layers_of(
    seed: int, params: dict[str, Any] | None = None, engine: dict[str, Any] | None = None
) -> layers.Layers:
    """The layers of the eye of a seed that is not grown, made of the three things that
    belong to it."""
    return layers.Layers(
        seed, plexus.eye_anatomy(seed, engine), plexus.parameters(engine), params
    )


def places_of(
    model: layers.Layers, count: int, seed: int = 0
) -> tuple[np.ndarray, np.ndarray]:
    """Random places of an eye: half of them anywhere on the retina, a quarter on and
    about the foveal pit and a quarter on and about the nerve head."""
    rng = np.random.default_rng([seed, model.seed % 2**32, count])
    disc, disc_radius = np.asarray(model.anat["disc"]), model.anat["disc_radius"]
    anywhere = np.column_stack(
        [rng.uniform(-13.0, 15.0, count // 2), rng.uniform(-11.0, 11.0, count // 2)]
    )
    pit = rng.normal(0.0, 0.6, (count // 4, 2))
    head = disc + rng.normal(0.0, 1.2 * disc_radius, (count - count // 2 - count // 4, 2))
    xy = np.vstack([anywhere, pit, head])
    return xy[:, 0], xy[:, 1]


def smoothstep(t: np.ndarray | float) -> np.ndarray:
    """0 up to t = 0, 1 from t = 1 and 3 t^2 - 2 t^3 between, as the model is written."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def beyond_the_slope(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """0 on the foveal slope, 1 from 1.5 mm from the fovea, where its rules have ended."""
    return smoothstep((np.hypot(x, y) - 0.9) / 0.6)


def with_traits(model: layers.Layers, **traits: float) -> layers.Layers:
    """The model with some traits of the eye set by hand."""
    model.traits = {**model.traits, **traits}
    return model


def out_of_order(surfaces: dict[str, np.ndarray]) -> list[str]:
    """The surfaces that do not lie below the surface before them at every place, the
    inner limiting membrane at depth 0 being the first."""
    above = np.zeros(())
    found = []
    for name in layers.BOUNDARIES:
        if not (surfaces[name] > above).all():
            found.append(name)
        above = surfaces[name]
    return found


def angle_between_axes(one: np.ndarray, other: np.ndarray) -> np.ndarray:
    """The angle between two axes, radians: an axis is the same with pi added."""
    return np.abs((one - other + np.pi / 2) % np.pi - np.pi / 2)


def sector_of(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The sector of the ETDRS grid in which places lie, by its name in ``SECTORS``;
    nothing beyond 3 mm from the fovea. Nasal is the side of the disc, +x."""
    r = np.hypot(x, y)
    degrees = np.degrees(np.arctan2(y, x)) % 360.0
    side = np.select(
        [(degrees < 45) | (degrees >= 315), degrees < 135, degrees < 225],
        ["N", "S", "T"],
        "I",
    )
    ring = np.select([r < 0.5, r < 1.5, r < 3.0], ["centre", "inner ", "outer "], "")
    return np.where(
        ring == "centre", "centre", np.char.add(ring, np.where(ring == "", "", side))
    )


def whole_retina(
    model: layers.Layers, x: np.ndarray | float, y: np.ndarray | float
) -> np.ndarray:
    """Thickness of the whole retina of an eye at places, um: from the inner limiting
    membrane to Bruch's membrane."""
    return model.boundaries(x, y)["z_bm"] / UM


def rays_about_the_fovea(radii: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Places in sixteen directions about the fovea at some distances from it, mm: one
    row for every direction."""
    angles = 2.0 * np.pi * np.arange(16) / 16
    return np.outer(np.cos(angles), radii), np.outer(np.sin(angles), radii)


def least_rise_beside_the_centre(model: layers.Layers) -> float:
    """By how much the whole retina of an eye is thicker than at the centre of its pit
    at the thinnest place beside it, um: in sixteen directions at places 5 um apart, out
    to 0.5 mm from the fovea. Below 0 for an eye that is thinner beside its centre than
    at it."""
    x, y = rays_about_the_fovea(0.005 * np.arange(1, 101))
    return float((whole_retina(model, x, y) - whole_retina(model, 0.0, 0.0)).min())


def as_grown(steps: int, asked: bool) -> dict:
    """An eye of the coarse plexus after some steps; with ``asked`` its layers are made
    and every question the layer model answers is put to them at every step."""
    state = plexus.init_state(SEED, COARSE_PLEXUS)
    for _ in range(steps):
        if asked:
            model = layers.Layers(state["seed"], state["anat"], state["params"])
            assert layers.Layers.of_state(state).describe() == model.describe()
            x, y = state["pts"][:, 0], state["pts"][:, 1]
            model.thickness(x, y), model.boundaries(x, y), model.inner(x, y)
            model.fibre_axis(x, y), model.zone_radius(np.arange(6.0), 20.0)
            model.zone_outline(90), model.describe()
            model.inner_edge(), model.inner_edge(32.0, 0.042)
            model.ring_noise(x, y), model.single_sheet(x, y)
            for bed in range(4):
                model.bed_present(bed, x, y), model.bed_length(bed, x, y)
                model.bed_depth(bed, x, y)
            for bed in (1, 2, 3):
                model.fall(bed, x, y), model.filled(bed, x, y)
                model.blend(bed, x, y), model.depth_noise(bed, x, y)
            model.vessel_depth(x, y, 0.01, ARTERY)
        plexus.step(state)
    return state


@pytest.fixture(scope="module")
def grown() -> dict:
    """The eye of SEED, grown to the end on the coarse plexus."""
    return plexus.run(SEED, COARSE_PLEXUS)


@pytest.fixture(scope="module")
def the_eye() -> layers.Layers:
    """The layers of the eye of SEED with every default."""
    return layers_of(SEED)


def test_the_checks_notice_what_they_look_for() -> None:
    level = {
        name: np.full(3, 0.01 * (1 + number)) for number, name in enumerate(layers.BOUNDARIES)
    }
    assert out_of_order(level) == []
    touching = {**level, "z_elm": level["z_hfl_onl"].copy()}
    assert out_of_order(touching) == ["z_elm"]
    at_the_surface = {**level, "z_nfl_gcl": np.array([0.01, 0.0, 0.01])}
    assert out_of_order(at_the_surface) == ["z_nfl_gcl"]

    assert angle_between_axes(np.array([0.1, 3.1]), np.array([0.1 + np.pi, -0.04])) == (
        pytest.approx([0.0, np.pi - 3.14], abs=1e-12)
    )

    x = np.array([0.0, 1.0, 0.0, -1.0, 0.0, 2.0, 0.0, -2.0, 0.0, 3.5])
    y = np.array([0.1, 0.0, 1.0, 0.0, -1.0, 0.0, 2.0, 0.0, -2.0, 0.0])
    assert list(sector_of(x, y)) == [
        *SECTORS[:1],
        "inner N",
        "inner S",
        "inner T",
        "inner I",
    ] + [
        "outer N",
        "outer S",
        "outer T",
        "outer I",
        "",
    ]


# ------------------------------------------------------------------------- the layers
def test_the_boundaries_lie_in_their_order_and_no_layer_is_missing() -> None:
    """At ten thousand places of twenty eyes every layer has a thickness and every
    surface lies below the one before it, those inside the outer retina included."""
    for seed in EYES:
        model = layers_of(seed)
        x, y = places_of(model, 10_000)
        thickness, surfaces = model.thickness(x, y), model.boundaries(x, y)
        assert list(thickness) == list(layers.LAYER_NAMES)
        assert list(surfaces) == list(layers.BOUNDARIES)
        for name, layer in thickness.items():
            assert np.isfinite(layer).all() and (layer > 0).all(), f"{name}, seed {seed}"
        assert out_of_order(surfaces) == [], f"seed {seed}"
        # the surfaces are the running sums of the layers, and the inner retina ends at
        # the outer border of the outer plexiform layer
        inner = sum(thickness[name] for name in ("nfl", "gcl", "ipl", "inl", "opl"))
        np.testing.assert_allclose(surfaces["z_opl_onl"], inner, rtol=1e-14)
        np.testing.assert_array_equal(model.inner(x, y), surfaces["z_opl_onl"])
        np.testing.assert_allclose(surfaces["z_bm"], inner + thickness["outer"], rtol=1e-14)
        # a retina, not a freak: a fifth of a millimetre thick or more, and less than one
        # where the nerve fibres gather on the nerve head
        assert 0.15 < surfaces["z_bm"].min() and surfaces["z_bm"].max() < 0.9, f"seed {seed}"


def test_at_the_fovea_itself_the_layers_have_what_the_pit_keeps() -> None:
    """At the centre of the pit there is no nerve fibre layer, and of the four layers
    of cells and synapses there is what the trait of the eye leaves, in fixed shares;
    nothing is negative and nothing out of order."""
    floors = []
    for seed in EYES:
        model = layers_of(seed)
        thickness, surfaces = model.thickness(0.0, 0.0), model.boundaries(0.0, 0.0)
        floor = model.traits["pit_floor"]
        floors.append(floor)
        assert thickness["nfl"] == 0.0
        for name, share in zip(("gcl", "ipl", "inl", "opl"), (0.30, 0.25, 0.25, 0.20)):
            assert thickness[name] == pytest.approx(UM * share * floor, abs=1e-15)
        assert surfaces["z_opl_onl"] == pytest.approx(UM * floor, abs=1e-15)
        assert thickness["outer"] == pytest.approx(UM * model.traits["outer_centre"])
        depths = [float(surfaces[name]) for name in layers.BOUNDARIES]
        assert depths[0] == 0.0 and depths == sorted(depths)
    assert min(floors) == 0.0 and max(floors) > 15.0


def test_the_surfaces_of_the_outer_retina_divide_it_as_the_model_says(
    the_eye: layers.Layers,
) -> None:
    """From the external limiting membrane to Bruch's membrane it is 91 um at the fovea
    and 77 um far from it; Henle's fibres, the ellipsoid zone and the surface that a
    device fits lie at their shares."""
    x, y = places_of(the_eye, 4000)
    surfaces = the_eye.boundaries(x, y)
    r = np.hypot(x, y)
    # far from the fovea the exponential is too small for a number and means zero, also
    # where numpy raises for that, as it does once Vivarium has been imported
    with np.errstate(under="ignore"):
        elm_to_bruch = UM * (77.0 + 14.0 * np.exp(-((r / 1.0) ** 2)))
    np.testing.assert_allclose(surfaces["z_bm"] - surfaces["z_elm"], elm_to_bruch, atol=1e-12)
    nuclear = surfaces["z_elm"] - surfaces["z_opl_onl"]
    np.testing.assert_allclose(
        surfaces["z_hfl_onl"] - surfaces["z_opl_onl"], 0.36 * nuclear, atol=1e-12
    )
    np.testing.assert_allclose(
        surfaces["z_ez"] - surfaces["z_elm"], 0.31 * elm_to_bruch, atol=1e-12
    )
    np.testing.assert_allclose(
        surfaces["z_bm"] - surfaces["z_rpe"], 0.25 * elm_to_bruch, atol=1e-12
    )
    at_the_fovea = the_eye.boundaries(0.0, 0.0)
    assert at_the_fovea["z_bm"] - at_the_fovea["z_elm"] == pytest.approx(0.091, abs=1e-12)
    # the three numbers are parameters: with those of another fit the distance is another
    other = layers_of(SEED, {"elm_to_bm": (80.0, 9.0, 0.5)}).boundaries(0.0, 0.0)
    assert other["z_bm"] - other["z_elm"] == pytest.approx(0.089, abs=1e-12)
    assert other["z_bm"] == at_the_fovea["z_bm"]


def test_the_surfaces_are_those_of_the_layer_file_of_a_network() -> None:
    assert ("z_ilm", *layers.BOUNDARIES) == interchange.SURFACES


def test_the_mean_eye_has_the_layers_measured_in_young_eyes() -> None:
    """The sector means of forty eyes lie within 4 um of the measured table in every
    sector of the two rings and for every layer, and the distance from the external
    limiting membrane to Bruch's membrane within 3 um of what the same table gives in
    the central sector and in the two rings."""
    step = 0.05
    line = np.arange(-3.0 + step / 2, 3.0, step)
    x, y = (grid.ravel() for grid in np.meshgrid(line, line))
    sector = sector_of(x, y)
    r = np.hypot(x, y)
    ring = {
        "centre": r < 0.5,
        "inner": (r >= 0.5) & (r < 1.5),
        "outer": (r >= 1.5) & (r < 3.0),
    }
    means = {name: np.zeros(len(SECTORS)) for name in MEASURED_IN_YOUNG_EYES}
    elm_to_bruch = dict.fromkeys(ring, 0.0)
    for seed in MEAN_EYE_SEEDS:
        model = layers_of(seed)
        thickness, surfaces = model.thickness(x, y), model.boundaries(x, y)
        for name in means:
            means[name] += [thickness[name][sector == part].mean() / UM for part in SECTORS]
        for part, within in ring.items():
            elm_to_bruch[part] += (surfaces["z_bm"] - surfaces["z_elm"])[within].mean() / UM
    eyes = len(MEAN_EYE_SEEDS)
    assert eyes == 40
    largest = 0.0
    for name, measured in MEASURED_IN_YOUNG_EYES.items():
        difference = np.abs(means[name] / eyes - measured)[1:]
        largest = max(largest, difference.max())
        assert (difference < 4.0).all(), (name, dict(zip(SECTORS[1:], difference.round(2))))
    # the fit is as close as it was made, not merely inside the bound: 3.7 um
    assert 3.0 < largest < 4.0

    # averaged over a sector as the source averages: the three numbers of the model were
    # fitted to these three means, and each is met to a quarter of a um
    for part, measured in ELM_TO_BRUCH.items():
        assert elm_to_bruch[part] / eyes == pytest.approx(measured, abs=3.0), part
        assert elm_to_bruch[part] / eyes == pytest.approx(measured, abs=0.25), part


def test_no_eye_is_thinner_beside_the_centre_of_its_pit_than_at_it() -> None:
    """Beside the centre of its pit the whole retina of an eye is nowhere thinner than at
    it. In none of the eyes of the seeds 0 to 999 is it thinner at a place within 0.5 mm
    of the fovea than at the fovea itself, in sixteen directions at places 5 um apart:
    out of the pit the inner retina gains at least what the outer retina loses.

    That is no property of the form. With an excess of the outer retina that reaches
    0.29 mm in the place of 0.62, more than four hundred of the same eyes are thinner
    beside their centre than at it by more than half a um, and one of them by 15 um: the
    check sees what it looks for."""
    rises = [least_rise_beside_the_centre(layers_of(seed)) for seed in NEAR_THE_FOVEA_SEEDS]
    assert len(rises) == 1000 and min(rises) >= 0.0

    short = {"outer_reach": (0.29, 3.0)}
    with_a_short_reach = (layers_of(seed, short) for seed in NEAR_THE_FOVEA_SEEDS)
    dips = -np.array([least_rise_beside_the_centre(model) for model in with_a_short_reach])
    assert 400 < (dips > 0.5).sum() < 500
    assert dips.max() == pytest.approx(15.0, abs=0.5)


def test_near_the_fovea_the_mean_eye_has_the_whole_retina_of_a_white_group() -> None:
    """On the nasal meridian the mean of the eyes of the seeds 0 to 999 has 230.0, 258.4,
    314.0, 348.6 and 354.0 um of retina at the centre of the fovea and at four places out
    to 1.09 mm from it: at each within 6 um of the 76 white adults of a published study,
    and in fact within 4.2 um.

    The numbers of that group are COMPUTED and not printed: they are means over a
    published table of single subjects, with a scale that is assumed (0.288 mm for a
    degree) and on a side that is assumed (nasal); the comment at
    ``WHOLE_RETINA_OF_A_WHITE_GROUP`` says what the article prints. The model was not
    fitted to them. The bound is no closer than they can bear: twice the standard error
    of the means of the group is 3.4 to 5.4 um, with its women and its men weighted
    alike (two thirds of the group are women) its means are 0.9 to 3.5 um higher, with
    0.30 mm for a degree the model differs by up to 5.3 um, and on its temporal meridian
    it is 15.7 um thinner than the group at the last place.

    Nothing is held here of the inner or of the outer retina alone, at any place: near
    the fovea their split in the model is that of no measured group, and the whole
    agrees because two differences of opposite sign cancel."""
    degrees = np.array(list(WHOLE_RETINA_OF_A_WHITE_GROUP))
    of_the_group = np.array(list(WHOLE_RETINA_OF_A_WHITE_GROUP.values()))
    x = MM_IN_A_DEGREE * degrees
    assert x == pytest.approx([0.0, 0.2304, 0.5184, 0.8064, 1.0944], abs=1e-12)
    read = {"as assumed": x, "0.30 mm for a degree": 0.30 * degrees, "temporal": -x}
    of_eyes: dict[str, list[np.ndarray]] = {how: [] for how in read}
    for seed in NEAR_THE_FOVEA_SEEDS:
        model = layers_of(seed)
        for how, places in read.items():
            of_eyes[how].append(whole_retina(model, places, 0.0))
    mean_eye = {how: np.mean(of_eyes[how], axis=0) for how in read}
    assert mean_eye["as assumed"] == pytest.approx(
        [230.0, 258.4, 314.0, 348.6, 354.0], abs=0.05
    )

    apart = mean_eye["as assumed"] - of_the_group
    assert (np.abs(apart) < 6.0).all(), dict(zip(degrees, apart.round(2)))
    assert np.abs(apart).max() == pytest.approx(4.2, abs=0.05)
    # what is assumed bears on that: another scale, and the other side
    other_scale = mean_eye["0.30 mm for a degree"] - of_the_group
    assert np.abs(other_scale).max() == pytest.approx(5.3, abs=0.1)
    assert (mean_eye["temporal"] - of_the_group)[-1] == pytest.approx(-15.7, abs=0.1)
    # at the centre the eyes of the model differ about as much as those of the group,
    # of which the article prints a standard deviation of 20 um
    assert np.std(of_eyes["as assumed"], axis=0, ddof=1)[0] == pytest.approx(17.4, abs=0.05)


def test_the_central_sector_of_the_mean_eye_is_that_of_white_adults() -> None:
    """Within 0.5 mm of the fovea, the central sector of the ETDRS grid, the mean of the
    eyes of the seeds 0 to 999 has 280.3 um of retina: within 6 um of the two means that
    are printed for a cohort of white Spanish adults, 278.2 um for its 297 subjects of
    18 to 87 years and 277 um for the 56 of them of 18 to 33 years.

    Both are PRINTED means of a group, by the map of the software of the device (the
    comment at ``CENTRAL_SECTOR_OF_WHITE_ADULTS``); nothing of them is computed from
    single subjects. The mean of the model is one over the area, in rings 10 um wide
    and sixteen directions, which more directions do not change by a hundredth of a
    um. As in the test before, nothing is held of the inner or of the outer retina
    alone: by the same map that cohort has more inner and less outer retina in this
    sector than the model has."""
    rings = 0.01 * (np.arange(50) + 0.5)
    x, y = rays_about_the_fovea(rings)
    share = np.broadcast_to(rings, x.shape) / (len(x) * rings.sum())
    assert share.sum() == pytest.approx(1.0, abs=1e-12)
    of_eyes = (whole_retina(layers_of(seed), x, y) for seed in NEAR_THE_FOVEA_SEEDS)
    sector = float(np.mean([(whole * share).sum() for whole in of_eyes]))
    assert sector == pytest.approx(280.3, abs=0.05)
    for group, printed in CENTRAL_SECTOR_OF_WHITE_ADULTS.items():
        assert sector == pytest.approx(printed, abs=6.0), group


def test_the_mean_deep_bed_enters_the_deep_slab_of_a_plex_elite_preset_where_it_did() -> None:
    """A pin of the layer model and of a slab rule of the OCTA instrument together. The
    deep slab of ``plex_3mm`` begins at the surface ``ZEISS_IPL``, which follows from
    the surface that the layer model gives a device for the pigment epithelium. Near
    the fovea the deep bed lies above that surface, and so in the superficial slab of
    the preset. In the mean of the eyes of the seeds 0 to 999 it enters the deep slab
    0.8583 mm from the fovea on the nasal and 0.9235 mm on the temporal meridian, and
    stays in it, below its top and above its bottom, to the edge of the field of 3 mm.

    How the two distances are computed: the boundaries of the layer model on the grid of
    a layer file, as a build of the package makes it (20 um, 32-bit numbers, the inner
    surface at 0), here the three rows of such a grid about the horizontal meridian;
    the top of the slab by ``octa.surfaces.slab_bounds``; the bed by ``bed_depth``,
    with its noise of depth. The top less the bed is averaged over the eyes at places
    0.01 mm apart, and a distance is where that mean passes 0, on a straight line
    between two places. With places 0.005 mm apart the two come out less than
    0.0001 mm nearer. They are held to 0.002 mm, which a fifth of a um more or less of
    outer retina at these places would exceed."""
    rule = PRESETS["plex_3mm"].slabs["deep"]
    assert rule.top == ("ZEISS_IPL", 0.0)
    grid_x = interchange.GRID_STEP * np.arange(-76, 77, dtype=float)
    grid_y = interchange.GRID_STEP * np.arange(-1, 2, dtype=float)
    xx, yy = np.meshgrid(grid_x, grid_y)
    step = 0.01
    distance = step * np.arange(151)
    on_the_meridian = np.zeros(distance.size)
    above = {"nasal": np.zeros(distance.size), "temporal": np.zeros(distance.size)}
    room = {"nasal": np.zeros(distance.size), "temporal": np.zeros(distance.size)}
    for seed in NEAR_THE_FOVEA_SEEDS:
        model = layers_of(seed)
        grid = {"x": grid_x, "y": grid_y, "z_ilm": np.zeros(xx.shape, np.float32)}
        for name, depth in model.boundaries(xx, yy).items():
            grid[name] = depth.astype(np.float32)
        assert list(grid) == list(interchange.GRID_ARRAYS)
        made = from_layer_grid(grid)
        for side, towards in (("nasal", 1.0), ("temporal", -1.0)):
            x = towards * distance
            top, bottom = slab_bounds(made, rule, x, on_the_meridian)
            bed = model.bed_depth(3, x, on_the_meridian) / UM
            above[side] += top - bed
            room[side] += bottom - bed

    assert distance[-1] == pytest.approx(1.5) and grid_x[-1] > distance[-1]
    for side, pinned in WHERE_THE_DEEP_BED_ENTERS_THE_DEEP_SLAB.items():
        gap = above[side] / len(NEAR_THE_FOVEA_SEEDS)
        outside = gap > 0.0
        first = int(np.argmin(outside))
        # above the top from the fovea to that place; from there on below it, and above
        # the bottom of the slab
        assert 0 < first and outside[:first].all() and not outside[first:].any(), side
        assert (room[side][first:] > 0.0).all(), side
        entered = distance[first - 1] + step * gap[first - 1] / (gap[first - 1] - gap[first])
        assert entered == pytest.approx(pinned, abs=0.002), (side, entered)


def test_the_nerve_fibre_layer_is_thickest_in_its_two_bundles(the_eye: layers.Layers) -> None:
    """On the circle of 1.7 mm about the disc the layer has a hump above and one below
    the disc and is thinnest on the side of the fovea; along a bundle it thins."""
    disc = np.asarray(the_eye.anat["disc"])
    to_fovea = math.atan2(-disc[1], -disc[0])
    around = np.deg2rad(np.arange(0.0, 360.0, 1.0))

    def on_circle(radius: float) -> np.ndarray:
        x = disc[0] + radius * np.cos(to_fovea - around)
        y = disc[1] + radius * np.sin(to_fovea - around)
        return the_eye.thickness(x, y)["nfl"] / UM

    ring = on_circle(1.7)
    # counted from the temporal direction over superior: the humps lie near 90 and 270
    superior, inferior = int(np.argmax(ring[:180])), 180 + int(np.argmax(ring[180:]))
    assert 60 <= superior <= 110 and 250 <= inferior <= 300
    assert ring[superior] > 150 and ring[inferior] > 150
    assert ring[0] < 0.6 * min(ring[superior], ring[inferior])
    assert ring[180] > ring[0]
    assert on_circle(3.0)[[superior, inferior]].max() < 0.7 * ring[[superior, inferior]].min()
    # nearer to the centre of the disc than 0.85 disc radii the layer no longer thickens
    # along a ray
    radius = the_eye.anat["disc_radius"]
    assert (on_circle(0.85 * radius) > 1.5 * on_circle(1.7)).all()
    np.testing.assert_allclose(on_circle(0.5 * radius), on_circle(0.85 * radius), rtol=1e-3)


def test_the_nerve_fibres_leave_the_disc_and_pass_round_the_fovea(
    the_eye: layers.Layers,
) -> None:
    """The axis of the fibres is that of the field of a source at the disc, a sink far
    along the raphe and a pull towards the fovea. Nasal of the disc the fibres leave it
    radially."""
    disc = np.asarray(the_eye.anat["disc"])
    rng = np.random.default_rng(3)
    x, y = rng.uniform(-9.0, 12.0, 400), rng.uniform(-8.0, 8.0, 400)
    axis = the_eye.fibre_axis(x, y)
    assert axis.shape == x.shape and np.isfinite(axis).all()
    # an axis, given modulo pi: fibres to both sides of the horizontal have angles near
    # 0 and near pi
    assert (axis >= 0.0).all() and (axis < np.pi).all()
    assert axis.min() < 0.05 and axis.max() > np.pi - 0.05
    for k in range(0, 400, 7):
        px, py = x[k] - disc[0], y[k] - disc[1]
        qx, qy = x[k] + 8.0, y[k]
        t = min(max((x[k] - (disc[0] - 2.0)) / 3.0, 0.0), 1.0)
        sink = 1.0 - (3.0 * t * t - 2.0 * t**3)
        ex = (
            px / (px**2 + py**2)
            - sink * qx / (qx**2 + qy**2)
            - 0.08 * x[k] / (x[k] ** 2 + y[k] ** 2)
        )
        ey = (
            py / (px**2 + py**2)
            - sink * qy / (qx**2 + qy**2)
            - 0.08 * y[k] / (x[k] ** 2 + y[k] ** 2)
        )
        assert angle_between_axes(axis[k], math.atan2(ey, ex)) < 1e-6

    nasal = (x > disc[0] + 1.0) & (np.hypot(x - disc[0], y - disc[1]) > 1.0)
    assert nasal.sum() > 50
    from_the_disc = np.arctan2(y - disc[1], x - disc[0])
    assert np.degrees(angle_between_axes(axis[nasal], from_the_disc[nasal])).max() < 5.0
    # far temporal the fibres run along the raphe
    assert np.degrees(angle_between_axes(the_eye.fibre_axis(-6.0, 0.0), 0.0)) < 3.0
    # at the centre of the disc and at the fovea, where fibres begin and end, the axis is
    # a number all the same
    assert np.isfinite(the_eye.fibre_axis(disc[0], disc[1]))
    assert np.isfinite(the_eye.fibre_axis(0.0, 0.0))


# ------------------------------------------------------------------------- the zone
def test_the_inner_retina_has_the_critical_thickness_on_the_contour_of_the_zone() -> None:
    """On the smooth contour the inner retina has the critical thickness of the eye
    wherever the cap does not hold the contour back; where it does, the retina is
    thinner than that. The contour never passes the cap, and it is a closed line."""
    theta = 2.0 * np.pi * np.arange(720) / 720
    held_back, free = 0, 0
    for seed in EYES:
        model = layers_of(seed)
        radius = model.zone_radius(theta)
        planned = plexus.avascular_zone_radius(model.anat, theta)
        assert radius.shape == theta.shape and (radius > 0.05).all(), f"seed {seed}"
        assert (radius <= 0.93 * planned).all(), f"seed {seed}"
        np.testing.assert_allclose(model.zone_radius(theta + 2.0 * np.pi), radius, atol=1e-9)
        assert np.abs(np.diff(np.r_[radius, radius[0]])).max() < 0.01

        on_the_contour = model.inner(radius * np.cos(theta), radius * np.sin(theta))
        at_the_cap = radius == 0.93 * planned
        critical = UM * model.traits["t_crit"]
        np.testing.assert_allclose(on_the_contour[~at_the_cap], critical, atol=1e-6)
        assert (on_the_contour[at_the_cap] <= critical + 1e-9).all()
        held_back += bool(at_the_cap.any())
        free += bool((~at_the_cap).any())
    # eyes of both kinds were looked at
    assert held_back >= 1 and free >= 15


def test_the_inner_edges_of_the_deeper_beds_are_closed_lines_outside_the_zone() -> None:
    """The smooth lines on which the inner retina is 2 and 32 um thicker than at the
    edge of the zone, at which the intermediate and the deep bed begin, lie outside the
    zone, the second outside the first, in 720 directions of twenty eyes, and are not
    held back by the cap."""
    theta = 2.0 * np.pi * np.arange(720) / 720
    for seed in EYES:
        model = layers_of(seed)
        assert model.params["rise_icp"][2] == 2.0 and model.params["rise_dcp"][2] == 32.0
        zone, intermediate, deep = (model.zone_radius(theta, extra) for extra in (0, 2, 32))
        assert np.isfinite(deep).all(), f"seed {seed}"
        assert (zone < intermediate).all() and (intermediate < deep).all(), f"seed {seed}"
        assert deep.max() < 1.2
        for radius, extra in ((intermediate, 2.0), (deep, 32.0)):
            on_the_line = model.inner(radius * np.cos(theta), radius * np.sin(theta))
            np.testing.assert_allclose(
                on_the_line, UM * (model.traits["t_crit"] + extra), atol=1e-6
            )
            np.testing.assert_allclose(
                model.zone_radius(theta + 2.0 * np.pi, extra), radius, atol=1e-9
            )
    # a line inside the zone is held within the cap as the zone is
    capped = layers_of(2)
    planned = plexus.avascular_zone_radius(capped.anat, theta)
    assert (capped.zone_radius(theta) == 0.93 * planned).all()
    assert (capped.zone_radius(theta, -5.0) <= 0.93 * planned).all()
    assert (capped.zone_radius(theta, 2.0) > 0.93 * planned).any()


def test_the_outline_of_the_zone_wobbles_about_its_smooth_contour(
    the_eye: layers.Layers,
) -> None:
    """At each point of the smooth contour the critical thickness is that of the eye
    times 1 + 0.09 of a noise fixed in the tissue; the outline lies where the inner
    retina has that thickness, in the same direction."""
    count = 2880
    outline = the_eye.zone_outline()
    assert outline.shape == (count, 2)
    theta = 2.0 * np.pi * np.arange(count) / count
    radius = np.hypot(outline[:, 0], outline[:, 1])
    np.testing.assert_allclose(outline[:, 0], radius * np.cos(theta), atol=1e-15)
    np.testing.assert_allclose(outline[:, 1], radius * np.sin(theta), atol=1e-15)

    smooth = the_eye.zone_radius(theta)
    key = tissue.seed_key(SEED)
    field = tissue.waves(key, tissue.STREAMS["ring_noise"], (0.10, 0.40))
    on_the_contour = np.column_stack([smooth * np.cos(theta), smooth * np.sin(theta)])
    local = the_eye.traits["t_crit"] * (1.0 + 0.09 * tissue.noise(on_the_contour, field))
    planned = plexus.avascular_zone_radius(the_eye.anat, theta)
    assert (radius <= 0.93 * planned).all()
    free = radius < 0.93 * planned
    assert free.mean() > 0.9
    np.testing.assert_allclose(
        the_eye.inner(outline[free, 0], outline[free, 1]), UM * local[free], atol=1e-6
    )
    # the wobble is some micrometres, to both sides
    moved = (radius - smooth)[free] / UM
    assert moved.min() < -3.0 and moved.max() > 3.0 and np.abs(moved).max() < 60.0

    # in an eye whose zone would be larger than the engine planned, the outline is held
    # back with the contour; with the cap out of the way it lies farther out
    directions = theta[::4]
    held_back = layers_of(THE_CAPPED_EYE)
    planned = plexus.avascular_zone_radius(held_back.anat, directions)
    radius = np.hypot(*held_back.zone_outline(720).T)
    assert (radius <= 0.93 * planned + 1e-12).all()
    assert (radius >= 0.93 * planned - 1e-9).mean() > 0.5
    let_go = layers_of(THE_CAPPED_EYE, {"zone_cap": 3.0})
    assert (np.hypot(*let_go.zone_outline(720).T) > 0.93 * planned).mean() > 0.5

    # a point of the outline does not depend on how many are asked for
    np.testing.assert_allclose(the_eye.zone_outline(720), outline[::4], atol=1e-12)
    # and without the wobble the outline is the smooth contour
    still = layers_of(SEED, {"ring_wobble": (0.0, 0.10, 0.40)})
    np.testing.assert_allclose(
        np.hypot(*still.zone_outline(720).T), still.zone_radius(theta[::4]), atol=1e-12
    )


def test_the_zones_of_many_eyes_are_closed_lines_of_a_sensible_size() -> None:
    """Every eye has a zone, larger in one and smaller in another: a tenth to a full
    square millimetre, never a line that turns back on itself."""
    areas = []
    for seed in range(100, 160):
        outline = layers_of(seed).zone_outline(360)
        x, y = outline[:, 0], outline[:, 1]
        areas.append(0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)))
        turning = np.unwrap(np.arctan2(y, x))
        assert (np.diff(turning) > 0).all()
    areas = np.array(areas)
    assert areas.min() > 0.05 and areas.max() < 1.0
    assert 0.2 < areas.mean() < 0.35 and areas.std() > 0.05


def test_an_edge_that_growth_reads_is_a_line_about_the_fovea_in_a_few_points() -> None:
    """The three edges of an eye, each a closed polygon: as many points as its spacing
    has room for on the circle of the mean radius of the smooth line, in equal steps of
    direction from the share of a step that the trait ring_phase gives; and at every
    point the inner retina has the thickness that the wobble asks for at the smooth
    line, wherever the cap of the zone does not hold the point back."""
    around = np.linspace(0.0, 2.0 * np.pi, 73)[:-1]
    counts: list[int] = []
    moved: list[float] = []
    for seed in EYES[:8]:
        model = layers_of(seed)
        phase, critical = model.traits["ring_phase"], model.traits["t_crit"]
        for extra, spacing in ((0.0, 0.032), (2.0, 0.040), (32.0, 0.042)):
            edge = model.inner_edge(extra, spacing)
            smooth = model.zone_radius(around, extra)
            assert np.isfinite(smooth).all()
            count = max(12, round(2.0 * math.pi * float(smooth.mean()) / spacing))
            assert edge.shape == (count, 2) and edge.dtype == np.float64, (seed, extra)
            counts.append(count)
            theta = 2.0 * np.pi * (np.arange(count) + phase) / count
            radius = np.hypot(edge[:, 0], edge[:, 1])
            np.testing.assert_allclose(edge[:, 0], radius * np.cos(theta), atol=1e-15)
            np.testing.assert_allclose(edge[:, 1], radius * np.sin(theta), atol=1e-15)

            on_the_line = model.zone_radius(theta, extra)
            noise = model.ring_noise(on_the_line * np.cos(theta), on_the_line * np.sin(theta))
            local = (critical + extra) * (1.0 + 0.09 * noise)
            planned = plexus.avascular_zone_radius(model.anat, theta)
            free = np.ones(count, dtype=bool)
            if extra <= 0.0:
                free = radius < 0.93 * planned - 1e-9
                assert (radius <= 0.93 * planned + 1e-12).all()
            np.testing.assert_allclose(
                model.inner(edge[free, 0], edge[free, 1]), UM * local[free], atol=1e-6
            )
            moved.extend(((radius - on_the_line)[free] / UM).tolist())
        # with no arguments it is the outline on which the terminal ring is laid
        np.testing.assert_array_equal(model.inner_edge(), model.inner_edge(0.0, 0.032))
    assert min(counts) >= 12 and 30 < np.mean(counts) < 90
    # the wobble is some micrometres, to both sides of the smooth line
    assert len(moved) > 1000 and min(moved) < -3.0 and max(moved) > 3.0
    assert np.abs(moved).max() < 300.0
    # the outline of an eye whose zone would be larger than the engine planned is held
    # back in most of its points; its edge of the intermediate bed, 2 um farther up the
    # slope, is not held and passes the cap
    held_back = layers_of(THE_CAPPED_EYE)
    edge = held_back.inner_edge()
    theta = np.arctan2(edge[:, 1], edge[:, 0])
    planned = plexus.avascular_zone_radius(held_back.anat, theta)
    radius = np.hypot(edge[:, 0], edge[:, 1])
    assert (radius <= 0.93 * planned + 1e-12).all()
    assert (radius >= 0.93 * planned - 1e-9).mean() > 0.5
    beyond = held_back.inner_edge(2.0, 0.040)
    theta = np.arctan2(beyond[:, 1], beyond[:, 0])
    planned = plexus.avascular_zone_radius(held_back.anat, theta)
    assert (np.hypot(beyond[:, 0], beyond[:, 1]) > 0.93 * planned).mean() > 0.5


def test_the_points_of_an_edge_are_counted_by_its_spacing() -> None:
    """Half a point more goes to the even number, as Python rounds, and no edge has
    fewer than twelve points."""
    model = layers_of(SEED)
    around = np.linspace(0.0, 2.0 * np.pi, 73)[:-1]
    for extra in (0.0, 32.0):
        circle = 2.0 * math.pi * float(model.zone_radius(around, extra).mean())
        up, down = 0, 0
        for half in np.arange(14.5, 60.0, 1.0):
            spacing = circle / half
            if circle / spacing != half:
                continue
            expected = int(half - 0.5) if int(half - 0.5) % 2 == 0 else int(half + 0.5)
            assert len(model.inner_edge(extra, spacing)) == expected == round(half)
            up, down = up + (expected > half), down + (expected < half)
        assert up >= 5 and down >= 5
        assert len(model.inner_edge(extra, circle / 20.4)) == 20
        assert len(model.inner_edge(extra, circle / 20.6)) == 21
        for spacing in (circle / 11.0, circle / 3.0, 10.0):
            assert len(model.inner_edge(extra, spacing)) == 12
    # a line that the retina does not have counts with the end of the search for it
    nowhere = model.inner_edge(400.0, 0.042)
    np.testing.assert_allclose(np.hypot(nowhere[:, 0], nowhere[:, 1]), 1.2, atol=1e-9)
    assert len(nowhere) == round(2.0 * math.pi * 1.2 / 0.042)
    inside_the_pit = model.inner_edge(-500.0, 0.042)
    assert len(inside_the_pit) == 12 and np.abs(inside_the_pit).max() < 1e-9
    for spacing in (0.0, -0.032, float("nan"), float("inf"), "0.032", None):
        with pytest.raises(ValueError, match="spacing, a length above 0 mm"):
            model.inner_edge(0.0, spacing)  # type: ignore[arg-type]
    for extra in (float("nan"), float("inf"), "2", None):
        with pytest.raises(ValueError, match="so many um thicker.*a finite number"):
            model.inner_edge(extra)  # type: ignore[arg-type]
    assert model.inner_edge(np.float64(2.0), np.float32(0.04)).shape[1] == 2
    assert len(model.inner_edge(2, 1)) == 12


def test_the_phase_of_the_ring_turns_the_points_of_an_edge_along_its_line() -> None:
    """Without a turn the points of the outline are points of zone_outline, to the last
    bit; with half a step they are the points between; and the trait of an eye turns
    them by its share of a step, on the same line."""
    model = layers_of(SEED)
    count = len(model.inner_edge())
    assert 0.0 <= model.traits["ring_phase"] < 1.0
    still = with_traits(layers_of(SEED), ring_phase=0.0)
    np.testing.assert_array_equal(still.inner_edge(), still.zone_outline(count))
    half_a_step = with_traits(layers_of(SEED), ring_phase=0.5)
    np.testing.assert_array_equal(
        half_a_step.inner_edge(), still.zone_outline(2 * count)[1::2]
    )
    # the edge of the eye itself lies on the outline in its own directions
    edge = model.inner_edge()
    turned = np.unwrap(np.arctan2(edge[:, 1], edge[:, 0]))
    np.testing.assert_allclose(np.diff(turned), 2.0 * np.pi / count, atol=1e-12)
    np.testing.assert_allclose(
        turned[0], 2.0 * np.pi * model.traits["ring_phase"] / count, atol=1e-12
    )
    fine = model.zone_outline(7200)
    along = np.interp(
        np.mod(turned, 2.0 * np.pi),
        2.0 * np.pi * np.arange(7201) / 7200,
        np.hypot(*np.vstack([fine, fine[:1]]).T),
    )
    np.testing.assert_allclose(np.hypot(edge[:, 0], edge[:, 1]), along, atol=2e-5)


def test_the_noises_of_the_model_are_read_through_its_methods() -> None:
    """A model with another noise of the ring has other outlines, and one with another
    noise of the depth other beds: both noises are methods so that they can be given.
    Without a noise of the ring the outline is the smooth contour and an edge lies on
    its smooth line; without a noise of its depth the deep bed lies 1 um above its
    border."""

    class Still(layers.Layers):
        def ring_noise(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
            return np.zeros(np.broadcast(x, y).shape)

        def depth_noise(
            self, bed: int, x: np.ndarray | float, y: np.ndarray | float
        ) -> np.ndarray:
            return np.full(np.broadcast(x, y).shape, 0.0 if bed == 3 else 1.0)

    still = Still.of_seed(SEED)
    model = layers_of(SEED)
    theta = 2.0 * np.pi * np.arange(720) / 720
    radius = still.zone_radius(theta)
    np.testing.assert_array_equal(
        still.zone_outline(720),
        np.column_stack([radius * np.cos(theta), radius * np.sin(theta)]),
    )
    assert np.abs(np.hypot(*model.zone_outline(720).T) - radius).max() > 3 * UM
    for extra, spacing in ((0.0, 0.032), (2.0, 0.040), (32.0, 0.042)):
        edge = still.inner_edge(extra, spacing)
        assert len(edge) == len(model.inner_edge(extra, spacing))
        directions = np.arctan2(edge[:, 1], edge[:, 0])
        np.testing.assert_allclose(
            np.hypot(edge[:, 0], edge[:, 1]), still.zone_radius(directions, extra), atol=1e-9
        )
    # where the superficial bed ends follows the outline, and so the noise
    x, y = 1.02 * radius * np.cos(theta), 1.02 * radius * np.sin(theta)
    assert still.bed_present(1, x, y).all() and not model.bed_present(1, x, y).all()

    x, y = places_of(model, 3000)
    surfaces, thickness = model.boundaries(x, y), model.thickness(x, y)
    np.testing.assert_allclose(
        still.bed_depth(3, x, y), surfaces["z_inl_opl"] - 1 * UM, rtol=0, atol=1e-15
    )
    assert np.abs(model.bed_depth(3, x, y) - surfaces["z_inl_opl"] + 1 * UM).max() > 3 * UM
    # one standard deviation of the noise everywhere: the superficial bed 0.18 of the
    # ganglion cell layer deeper than without, the intermediate bed 5 um
    away = np.hypot(x, y) > 1.5
    level = np.clip(
        0.15 + 0.75 * smoothstep((thickness["gcl"] / UM - 15.0) / 25.0) + 0.18, 0.1, 1.05
    )
    np.testing.assert_allclose(
        still.bed_depth(1, x, y)[away],
        (surfaces["z_nfl_gcl"] + level * thickness["gcl"])[away],
        rtol=0,
        atol=1e-15,
    )
    intermediate = np.clip(
        surfaces["z_ipl_inl"] + 6.5 * UM,
        surfaces["z_gcl_ipl"] + 0.6 * thickness["ipl"],
        surfaces["z_ipl_inl"] + 0.45 * thickness["inl"],
    )
    np.testing.assert_allclose(
        still.bed_depth(2, x, y)[away], intermediate[away], rtol=0, atol=1e-15
    )
    # the noises themselves: of unit variance, one for each bed and one for the ring
    wide_x, wide_y = np.random.default_rng(5).uniform(-9.0, 9.0, (2, 60_000))
    noises = [model.ring_noise(wide_x, wide_y)]
    noises += [model.depth_noise(bed, wide_x, wide_y) for bed in (1, 2, 3)]
    for noise in noises:
        assert noise.shape == (60_000,)
        assert noise.mean() == pytest.approx(0.0, abs=0.05)
        assert noise.var() == pytest.approx(1.0, abs=0.1)
    for first in range(4):
        for second in range(first):
            assert abs(np.corrcoef(noises[first], noises[second])[0, 1]) < 0.05
    key = tissue.seed_key(SEED)
    ring = tissue.waves(key, tissue.STREAMS["ring_noise"], (0.10, 0.40))
    places = np.column_stack([wide_x, wide_y])
    np.testing.assert_array_equal(noises[0], tissue.noise(places, ring))
    for bed in (1, 2, 3):
        field = tissue.waves(key, tissue.STREAMS[f"depth_noise_{bed}"], (0.06, 0.25))
        np.testing.assert_array_equal(noises[bed], tissue.noise(places, field))


# ------------------------------------------------------------------------- the traits
def test_the_traits_are_those_of_the_model_in_their_order() -> None:
    """The number of a trait is its place in this list: a trait that is read keeps it.
    There are seventeen, and the number 17 is free."""
    assert list(layers.TRAITS) == TRAIT_NAMES
    assert len(layers.TRAITS) == 17 and "lattice_angle" not in layers.TRAITS
    model = layers_of(SEED)
    assert list(model.traits) == TRAIT_NAMES
    assert all(type(value) is float for value in model.traits.values())


def test_an_eye_is_made_of_the_first_seventeen_numbers_of_its_traits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Making the layers of an eye and asking them everything reads the numbers 0 to 16
    of the stream of traits, each of them, and no other: nothing is read at 17."""
    read: list[int] = []
    hashed = tissue.hash_u64

    def recorded(key: Any, stream: int, *keys: Any, any_stream: bool = False) -> np.ndarray:
        if stream == tissue.STREAMS["traits"]:
            read.extend(np.ravel(keys[0]).tolist())
        return hashed(key, stream, *keys, any_stream=any_stream)

    monkeypatch.setattr(tissue, "hash_u64", recorded)
    model = layers.Layers.of_seed(SEED)
    assert sorted(read) == list(range(17))
    x, y = places_of(model, 200)
    model.thickness(x, y), model.boundaries(x, y), model.zone_outline(90)
    model.inner_edge(), model.inner_edge(32.0, 0.042), model.describe()
    for bed in range(4):
        model.bed_present(bed, x, y), model.bed_length(bed, x, y), model.bed_depth(bed, x, y)
    model.vessel_depth(x, y, 0.01, VEIN), model.fibre_axis(x, y)
    assert sorted(read) == list(range(17))


def test_a_trait_is_made_of_the_normal_number_of_its_own_index() -> None:
    """Each trait follows from one normal number of the eye, cut off at two standard
    deviations, by the rule of the model; the floor of the pit and the outer retina at
    its centre also follow the size of the pit."""
    engine = plexus.parameters()
    for seed in (*EYES[:6], 2**63):
        anatomy = plexus.eye_anatomy(seed)
        traits = layers.Layers(seed, anatomy, engine).traits
        key = tissue.seed_key(seed)
        z = [tissue.trait(key, index) for index in range(16)]
        assert all(-2.0 <= value <= 2.0 for value in z)
        size = (math.log(anatomy["eye"]["faz_radius"] / 0.42) + 0.085 * z[0]) / math.hypot(
            engine["faz_radius_sd"], 0.085
        )
        expected = dict(
            pit_width=math.exp(0.085 * z[0]),
            t_crit=67.0 + 9.0 * z[1],
            pit_floor=min(max(8.0 - 8.0 * size + 4.0 * z[2], 0.0), 40.0),
            outer_centre=222.0 - 9.0 * size + 8.0 * z[3],
            layer_scale=math.exp(0.05 * z[4]),
            nfl_scale=math.exp(0.07 * z[5]),
            hump_shift_superior=9.0 * z[6],
            hump_shift_inferior=9.0 * z[7],
            density=math.exp(0.10 * z[8]),
            density_bed_0=math.exp(0.05 * z[9]),
            density_bed_1=math.exp(0.05 * z[10]),
            density_bed_2=math.exp(0.05 * z[11]),
            density_bed_3=math.exp(0.05 * z[12]),
            lumen=6.5 * math.exp(0.06 * z[13]),
            free_zone=30.0 * math.exp(0.20 * z[14]),
            blood_flow=46.0 * math.exp(0.18 * z[15]) * anatomy["eye"]["caliber"] ** 2.8,
            ring_phase=float(tissue.hash01(key, tissue.STREAMS["traits"], 16)),
        )
        assert traits == pytest.approx(expected, rel=1e-12), f"seed {seed}"
        assert 0.0 <= traits["ring_phase"] < 1.0


def test_eyes_differ_in_their_traits_as_much_as_the_model_says() -> None:
    """Over a thousand eyes the traits have the medians and the spreads of their rules;
    a normal number cut off at two standard deviations has a spread of 0.96."""
    engine = plexus.parameters()
    anatomies = [plexus.eye_anatomy(seed) for seed in range(1000)]
    traits = pd.DataFrame(
        [
            layers.Layers(seed, anatomy, engine).traits
            for seed, anatomy in enumerate(anatomies)
        ]
    )
    cut = 0.96
    assert traits["t_crit"].mean() == pytest.approx(67.0, abs=1.0)
    assert traits["t_crit"].std() == pytest.approx(9.0 * cut, rel=0.08)
    assert traits["t_crit"].min() >= 67.0 - 18.0 and traits["t_crit"].max() <= 67.0 + 18.0
    for name, median, spread in (
        ("pit_width", 1.0, 0.085),
        ("layer_scale", 1.0, 0.05),
        ("nfl_scale", 1.0, 0.07),
        ("density", 1.0, 0.10),
        ("density_bed_2", 1.0, 0.05),
        ("lumen", 6.5, 0.06),
        ("free_zone", 30.0, 0.20),
    ):
        logarithm = np.log(traits[name] / median)
        assert logarithm.mean() == pytest.approx(0.0, abs=0.12 * spread), name
        assert logarithm.std() == pytest.approx(spread * cut, rel=0.08), name
    assert traits["hump_shift_superior"].std() == pytest.approx(9.0 * cut, rel=0.08)
    assert (
        abs(np.corrcoef(traits["hump_shift_superior"], traits["hump_shift_inferior"])[0, 1])
        < 0.1
    )
    assert traits["ring_phase"].mean() == pytest.approx(0.5, abs=0.03)
    assert traits["ring_phase"].min() >= 0.0 and traits["ring_phase"].max() < 1.0
    # an eye with wide vessels has more blood, and an eye with a large zone a deep pit
    calibre = [anatomy["eye"]["caliber"] for anatomy in anatomies]
    zone = [anatomy["eye"]["faz_radius"] for anatomy in anatomies]
    assert np.corrcoef(np.log(calibre), np.log(traits["blood_flow"]))[0, 1] > 0.5
    assert np.corrcoef(zone, traits["pit_floor"])[0, 1] < -0.6
    assert np.corrcoef(zone, traits["outer_centre"])[0, 1] < -0.4
    assert 33.0 < traits["blood_flow"].median() < 60.0


def test_without_spread_every_eye_has_the_median_traits() -> None:
    no_spread = {
        "t_crit": (67.0, 0.0),
        "pit_width_sd": 0.0,
        "pit_floor": (8.0, 8.0, 0.0, 0.0, 40.0),
        "outer_centre": (222.0, 9.0, 0.0),
        "layer_scale_sd": 0.0,
        "nfl_scale_sd": 0.0,
        "hump_shift_sd": 0.0,
        "density_sd": 0.0,
        "density_bed_sd": 0.0,
        "lumen": (6.5, 0.0),
        "free_zone": (30.0, 0.0),
        "blood_flow": (46.0, 0.0, 2.8),
    }
    for seed in EYES[:5]:
        model = layers_of(seed, no_spread)
        traits, eye = model.traits, model.anat["eye"]
        # what is left is the size of the zone that the engine planned, in its own
        # standard deviations
        size = math.log(eye["faz_radius"] / 0.42) / 0.12
        assert traits == pytest.approx(
            dict(
                pit_width=1.0,
                t_crit=67.0,
                pit_floor=min(max(8.0 - 8.0 * size, 0.0), 40.0),
                outer_centre=222.0 - 9.0 * size,
                layer_scale=1.0,
                nfl_scale=1.0,
                hump_shift_superior=0.0,
                hump_shift_inferior=0.0,
                density=1.0,
                density_bed_0=1.0,
                density_bed_1=1.0,
                density_bed_2=1.0,
                density_bed_3=1.0,
                lumen=6.5,
                free_zone=30.0,
                blood_flow=46.0 * eye["caliber"] ** 2.8,
                ring_phase=traits["ring_phase"],
            ),
            rel=1e-12,
        )
    # an engine without spread of the zone and a model without spread of the pit: every
    # pit is the average pit, and nothing is divided by nothing
    engine = {"faz_radius_sd": 0.0}
    same = layers_of(3, {**no_spread}, engine)
    assert same.traits["pit_floor"] == 8.0 and same.traits["outer_centre"] == 222.0


def test_the_traits_of_an_eye_do_not_depend_on_whether_it_is_grown(grown: dict) -> None:
    """The layers made from a grown state are the layers made from the seed alone:
    the same traits, the same description, the same numbers."""
    assert grown["done"]
    of_the_state = layers.Layers(grown["seed"], grown["anat"], grown["params"])
    of_the_seed = layers.Layers(
        SEED, plexus.eye_anatomy(SEED, COARSE_PLEXUS), plexus.parameters(COARSE_PLEXUS)
    )
    assert of_the_state.traits == of_the_seed.traits
    assert of_the_state.describe() == of_the_seed.describe()
    x, y = places_of(of_the_seed, 2000)
    for name, depth in of_the_seed.boundaries(x, y).items():
        np.testing.assert_array_equal(of_the_state.boundaries(x, y)[name], depth)
    np.testing.assert_array_equal(
        of_the_state.zone_outline(360), of_the_seed.zone_outline(360)
    )
    # the plexus is coarse, the anatomy is not: the eye has the traits of the defaults
    assert of_the_seed.traits == layers_of(SEED).traits
    # a seed of numpy's is the seed
    of_numpy = layers.Layers(np.int64(SEED), grown["anat"], grown["params"])
    assert of_numpy.seed == SEED and type(of_numpy.seed) is int
    assert json.dumps(of_numpy.describe()) == json.dumps(of_the_seed.describe())


def test_the_pit_follows_the_zone_of_the_engine_that_made_the_eye() -> None:
    """An eye grown with a median zone of 0.5 mm has the pit of that engine: at the
    fovea the scale of its pit is its trait times the radius of its zone over 0.5 mm,
    not over the 0.42 mm of the defaults. The scale is read from the outer retina,
    whose excess at the centre falls off by it."""
    wide_zone = {**COARSE_PLEXUS, "faz_radius": 0.5}
    state = plexus.run(SEED, wide_zone)
    assert state["done"] and state["params"]["faz_radius"] == 0.5
    model = layers.Layers(state["seed"], state["anat"], state["params"])
    theta = np.deg2rad(np.arange(0.0, 360.0, 30.0))
    r = 0.25
    outer = model.thickness(r * np.cos(theta), r * np.sin(theta))["outer"] / UM
    level = 150.0 - 22.0 * (1.0 - math.exp(-((r / 3.0) ** 2)))
    excess = (outer - level) / (model.traits["outer_centre"] - 150.0)
    scale_here = r / (0.62 * (-np.log(excess)) ** (1.0 / 1.6))
    scale_at_the_fovea = 1.0 + (scale_here - 1.0) * math.exp(r**2)
    zone = plexus.avascular_zone_radius(state["anat"], theta)
    np.testing.assert_allclose(
        scale_at_the_fovea, model.traits["pit_width"] * zone / 0.5, rtol=1e-9
    )
    # the zone of this eye is the zone of the default engine times 0.5 / 0.42, so its
    # pit has the scale of the default eye, and the same floor
    default = layers_of(SEED)
    np.testing.assert_allclose(
        zone, plexus.avascular_zone_radius(default.anat, theta) * 0.5 / 0.42, rtol=1e-12
    )
    assert model.traits["pit_floor"] == pytest.approx(default.traits["pit_floor"], rel=1e-9)
    np.testing.assert_allclose(
        outer,
        default.thickness(r * np.cos(theta), r * np.sin(theta))["outer"] / UM,
        rtol=1e-9,
    )
    # with the median of the defaults in the place of the engine's, the pit is another
    copied = layers.Layers(
        SEED, state["anat"], plexus.parameters(COARSE_PLEXUS), any_anatomy=True
    )
    assert copied.traits["pit_floor"] < model.traits["pit_floor"] - 5.0


def test_the_size_of_a_pit_is_counted_in_the_spread_of_the_engine_that_made_the_eye() -> None:
    """The floor of the pit and the outer retina at its centre follow the size of the
    pit in standard deviations of eyes, and the standard deviation of the planned zone
    is that of the engine which drew it: with a spread of 0.2 in the place of the 0.12
    of the defaults, the same zone is a smaller departure from the average eye."""
    engine = {"faz_radius_sd": 0.2}
    largest = 0.0
    for seed in (*EYES[:12], 2**63):
        anatomy = plexus.eye_anatomy(seed, engine)
        model = layers.Layers(seed, anatomy, plexus.parameters(engine))
        key = tissue.seed_key(seed)
        z = [tissue.trait(key, index) for index in range(4)]
        planned = math.log(anatomy["eye"]["faz_radius"] / 0.42)
        size = (planned + 0.085 * z[0]) / math.hypot(0.2, 0.085)
        floor = min(max(8.0 - 8.0 * size + 4.0 * z[2], 0.0), 40.0)
        assert model.traits["pit_floor"] == pytest.approx(floor, rel=1e-12, abs=1e-12)
        assert model.traits["outer_centre"] == pytest.approx(
            222.0 - 9.0 * size + 8.0 * z[3], rel=1e-12
        )
        # counted in the spread of the defaults, the pit would have another floor
        copied = (planned + 0.085 * z[0]) / math.hypot(0.12, 0.085)
        largest = max(
            largest, abs(floor - min(max(8.0 - 8.0 * copied + 4.0 * z[2], 0.0), 40.0))
        )
        assert model.describe()["engine"] == {"faz_radius": 0.42, "faz_radius_sd": 0.2}
    assert largest > 2.0


def test_making_and_asking_the_layers_leaves_the_eye_as_it_is() -> None:
    """An eye whose layers are made and asked at every step develops as one that is
    left alone, to the last bit and into the same node table: nothing is drawn from the
    random numbers of the eye, nor from those that numpy keeps for the process, and the
    anatomy is read and not changed."""
    name, key, *rest = np.random.get_state()
    of_the_process = (name, key.tobytes(), *rest)
    alone = as_grown(20, asked=False)
    anatomy_before = copy.deepcopy(alone["anat"])
    asked = as_grown(20, asked=True)
    name, key, *rest = np.random.get_state()
    assert (name, key.tobytes(), *rest) == of_the_process
    for vessel_type in VESSEL_TYPES:
        for entry in ("par", "flow", "attached"):
            np.testing.assert_array_equal(
                getattr(asked["trees"][vessel_type], entry),
                getattr(alone["trees"][vessel_type], entry),
            )
    assert (asked["trees"][ARTERY].attached.sum(), asked["step"]) > (50, 19)
    drawn, left_alone = geometry.vessel_nodes(asked), geometry.vessel_nodes(alone)
    pd.testing.assert_frame_equal(drawn, left_alone, check_exact=True)
    for column in drawn.columns:
        assert (
            drawn[column].to_numpy().tobytes() == left_alone[column].to_numpy().tobytes()
        ), column
    assert len(drawn) > 100
    np.testing.assert_array_equal(asked["pts"], alone["pts"])
    assert repr(asked["anat"]) == repr(anatomy_before)


# ------------------------------------------------------------------------- parameters
def test_parameters_that_the_layer_model_does_not_have_are_refused() -> None:
    with pytest.raises(ValueError, match="Unknown parameters of the layer model.*t_critical"):
        layers.parameters({"t_critical": (67.0, 9.0)})
    with pytest.raises(ValueError, match="Unknown parameters of the layer model.*faz_radius"):
        layers_of(SEED, {"faz_radius": 0.5})
    # what is no dictionary is refused by its kind, as the parameters of the beds are
    for no_dictionary in (3, "t_crit", [("t_crit", (67.0, 9.0))], 67.0):
        with pytest.raises(ValueError, match="given as a dictionary of overrides of layers"):
            layers.parameters(no_dictionary)  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="given as a dictionary of overrides of layers"):
            layers_of(SEED, no_dictionary)
    with pytest.raises(
        ValueError, match="Unknown parameters of the layer model: .7, 'eight'."
    ):
        layers.parameters({7: 1.0, "eight": 2.0})  # type: ignore[dict-item]
    # the appendix of names is the dictionary itself
    assert set(layers.parameters()) == set(layers.LAYER_PARAMS)
    assert layers.parameters() == layers.parameters({}) == layers.parameters(None)
    assert layers.parameters() is not layers.LAYER_PARAMS


@pytest.mark.parametrize(
    "name, value",
    [
        ("zone_cap", "0.93"),
        ("zone_cap", True),
        ("zone_cap", None),
        ("zone_cap", (0.93,)),
        ("zone_cap", {"cap": 0.93}),
        ("zone_cap", float("nan")),
        ("zone_cap", float("inf")),
        ("zone_cap", 0.93 + 0j),
        ("t_crit", ("67", 9.0)),
        ("t_crit", (67.0, False)),
        ("t_crit", (67.0, None)),
        ("t_crit", ((67.0,), 9.0)),
        ("t_crit", (67.0, float("nan"))),
    ],
)
def test_a_value_of_another_kind_than_its_default_is_refused(name: str, value: Any) -> None:
    """Text, true or false, nothing, a list for a number and a number that is none: each
    is refused with the name of the parameter, by the function and by the model."""
    with pytest.raises(ValueError, match=f"Parameter '{name}' of the layer model takes"):
        layers.parameters({name: value})
    with pytest.raises(ValueError, match=f"Parameter '{name}' of the layer model takes"):
        layers_of(SEED, {name: value})


@pytest.mark.parametrize(
    "name, value",
    [
        ("t_crit", 67.0),
        ("t_crit", (67.0,)),
        ("t_crit", (67.0, 9.0, 1.0)),
        ("t_crit", "67"),
        ("t_crit", ()),
        ("svp_fall", (0.0, 2.5, 4.0, 1.0, 1.0, 0.77)),
        ("macula_gcl", layers.LAYER_PARAMS["macula_gcl"][:9]),
        ("rpc_levels", [0.62]),
        ("outer", (222.0, 150.0, 128.0)),
    ],
)
def test_a_list_of_another_length_than_its_default_is_refused(name: str, value: Any) -> None:
    count = len(layers.LAYER_PARAMS[name])
    with pytest.raises(
        ValueError, match=f"Parameter '{name}' of the layer model takes {count}"
    ):
        layers.parameters({name: value})


def test_a_value_that_means_nothing_is_refused() -> None:
    """The distances of a table of the fall of a bed ascend, or the table is read as
    another; the zone of the capillaries is a share above nothing of the planned one; and
    the level of the single sheet is a share from 0 to 1, both ends among them."""
    ascending = layers.LAYER_PARAMS["svp_fall"]
    for name in ("svp_fall", "dcp_fall"):
        for distances in (
            (0.0, 2.5, 4.0, 10.0, 8.0, 13.0),
            (13.0, 10.0, 8.0, 4.0, 2.5, 0.0),
            (0.0, 2.5, 2.5, 8.0, 10.0, 13.0),
        ):
            with pytest.raises(
                ValueError,
                match=f"Parameter '{name}' of the layer model takes its distances from "
                "the fovea first and in ascending order",
            ):
                layers.parameters({name: (*distances, *ascending[6:])})
        # the shares themselves may do what they like
        layers.parameters({name: (*ascending[:6], 1.0, 0.2, 0.9, 0.1, 0.5, 0.5)})
    for cap in (0.0, -3.0):
        with pytest.raises(
            ValueError, match="Parameter 'zone_cap' of the layer model takes a share above 0"
        ):
            layers.parameters({"zone_cap": cap})
        with pytest.raises(ValueError, match="Parameter 'zone_cap' of the layer model takes"):
            layers_of(SEED, {"zone_cap": cap})
    assert layers.parameters({"zone_cap": 1e-3})["zone_cap"] == 1e-3
    for share in (-0.01, 1.01):
        for refuses in (layers.parameters, lambda given: layers_of(SEED, given)):
            with pytest.raises(
                ValueError,
                match="Parameter 'sheet_level' of the layer model is a share from 0 to 1, like 0",
            ):
                refuses({"sheet_level": share})
    for share in (0.0, 1.0):
        assert layers.parameters({"sheet_level": share})["sheet_level"] == share


def test_parameters_come_back_as_numbers_and_tuples_of_numbers() -> None:
    """Whatever kind of whole number, list or array a value was given as, the model
    holds a float or a tuple of floats, so that equal settings are equal."""
    given = {
        "zone_cap": np.float32(0.5),
        "nfl_floor": 9,
        "t_crit": [70, np.int64(8)],
        "icp_axes": np.array([7.9, 10.0, 8.5, 7.0]),
        "rise_svp": (0.15, 45, 0),
    }
    merged = layers.parameters(given)
    assert merged["zone_cap"] == 0.5 and type(merged["zone_cap"]) is float
    assert merged["nfl_floor"] == 9.0 and type(merged["nfl_floor"]) is float
    assert merged["t_crit"] == (70.0, 8.0) and merged["icp_axes"] == (7.9, 10.0, 8.5, 7.0)
    for name, value in merged.items():
        if isinstance(value, tuple):
            assert all(type(entry) is float for entry in value), name
        else:
            assert type(value) is float, name
    assert given["t_crit"] == [70, np.int64(8)]
    assert layers.parameters(merged) == merged
    model = layers_of(SEED, given)
    assert model.params == merged
    assert model.traits["t_crit"] == pytest.approx(
        70.0 + 8.0 * tissue.trait(tissue.seed_key(SEED), 1)
    )
    # every default is a number or a flat tuple of numbers already
    assert layers.parameters() == layers.LAYER_PARAMS
    for name, value in layers.LAYER_PARAMS.items():
        entries = value if isinstance(value, tuple) else (value,)
        assert all(type(entry) is float for entry in entries), name


def test_what_is_not_the_anatomy_of_an_eye_is_refused() -> None:
    anatomy, engine = plexus.eye_anatomy(SEED), plexus.parameters()
    with pytest.raises(ValueError, match="made of its anatomy.*'faz'"):
        layers.Layers(SEED, geometry.landmarks(anatomy), engine)
    with pytest.raises(ValueError, match="parameters of its engine.*'faz_radius_sd'"):
        layers.Layers(SEED, anatomy, {"faz_radius": 0.42})
    with pytest.raises(ValueError, match="made of its anatomy.*'faz_radius'"):
        layers.Layers(SEED, {**anatomy, "eye": {"caliber": 1.0}}, engine)
    with pytest.raises(ValueError, match="whole number from 0 up"):
        layers.Layers(-1, anatomy, engine)
    with pytest.raises(TypeError):
        layers.Layers(11.0, anatomy, engine)  # type: ignore[arg-type]
    # what is no anatomy and no set of parameters at all
    for nothing in (None, 4.7, [4.7, 0.5]):
        with pytest.raises(
            ValueError, match="made of its anatomy.*what was given is neither"
        ):
            layers.Layers(SEED, nothing, engine)  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="parameters of its engine.*is neither"):
            layers.Layers(SEED, anatomy, nothing)  # type: ignore[arg-type]


def test_seed_anatomy_and_engine_belong_to_one_eye(grown: dict) -> None:
    """The traits follow from the seed and the landmarks from the anatomy: an anatomy
    of another seed, or of the same seed under another engine, would make the layers of
    an eye that is none. It is refused unless it is asked for."""
    anatomy, engine = plexus.eye_anatomy(SEED), plexus.parameters()
    refusal = (
        "This anatomy is not that of seed {} with these parameters of the engine: its {}"
    )
    with pytest.raises(ValueError, match=refusal.format(SEED + 1, "disc, disc_radius, ")):
        layers.Layers(SEED + 1, anatomy, engine)
    with pytest.raises(ValueError, match="Layers.of_seed.*Layers.of_state.*any_anatomy=True"):
        layers.Layers(SEED + 1, anatomy, engine)
    wide_zone = plexus.parameters({"faz_radius": 0.5})
    with pytest.raises(
        ValueError, match=refusal.format(SEED, "planned zone, trait faz_radius differ")
    ):
        layers.Layers(SEED, anatomy, wide_zone)
    moved = {**anatomy, "disc": anatomy["disc"] + 0.01}
    with pytest.raises(ValueError, match=refusal.format(SEED, "disc differ")):
        layers.Layers(SEED, moved, engine)
    by_hand = {**anatomy, "eye": {**anatomy["eye"], "caliber": 1.2}}
    with pytest.raises(ValueError, match=refusal.format(SEED, "trait caliber differ")):
        layers.Layers(SEED, by_hand, engine)
    # asked for, an anatomy is taken as it is given
    taken = layers.Layers(SEED, by_hand, engine, any_anatomy=True)
    own = layers.Layers(SEED, anatomy, engine)
    assert taken.traits["blood_flow"] == pytest.approx(
        own.traits["blood_flow"] * (1.2 / anatomy["eye"]["caliber"]) ** 2.8
    )
    another = layers.Layers(SEED + 1, anatomy, engine, any_anatomy=True)
    assert another.traits != own.traits and another.anat is anatomy

    # the two ways of putting an eye together
    of_seed = layers.Layers.of_seed(SEED)
    assert of_seed.describe() == own.describe() and type(of_seed) is layers.Layers
    with_overrides = layers.Layers.of_seed(SEED, {"faz_radius": 0.5}, {"t_crit": (70.0, 0.0)})
    assert with_overrides.describe()["engine"]["faz_radius"] == 0.5
    assert with_overrides.traits["t_crit"] == 70.0
    assert (
        with_overrides.describe()
        == layers_of(SEED, {"t_crit": (70.0, 0.0)}, {"faz_radius": 0.5}).describe()
    )
    of_state = layers.Layers.of_state(grown)
    assert of_state.describe() == layers_of(SEED, engine=COARSE_PLEXUS).describe()
    assert of_state.anat is grown["anat"]
    assert layers.Layers.of_state(grown, {"zone_cap": 0.9}).params["zone_cap"] == 0.9
    for no_state in ({}, grown["anat"], None, SEED):
        with pytest.raises(ValueError, match="Layers.of_state takes a growth state"):
            layers.Layers.of_state(no_state)  # type: ignore[arg-type]
    # a state is held to its own seed as the three arguments are
    with pytest.raises(ValueError, match=refusal.format(SEED + 1, "disc, disc_radius, ")):
        layers.Layers.of_state({**grown, "seed": SEED + 1})
    with pytest.raises(ValueError, match="Unknown parameters of the growth engine"):
        layers.Layers.of_seed(SEED, {"t_crit": (70.0, 0.0)})

    class Changed(layers.Layers):
        pass

    assert type(Changed.of_seed(SEED)) is Changed and type(Changed.of_state(grown)) is Changed


def test_a_bed_or_a_sheet_that_the_retina_does_not_have_is_refused(
    the_eye: layers.Layers,
) -> None:
    for ask in (the_eye.bed_present, the_eye.bed_length, the_eye.bed_depth):
        for bed in (4, -1, 1.5, 1.0, np.float64(2.0), "1", None, True, [1]):
            with pytest.raises(ValueError, match="The beds are numbered 0"):
                ask(bed, 1.0, 0.0)
        assert ask(np.int64(1), 1.0, 0.0).shape == ()
    for ask in (the_eye.bed_present, the_eye.bed_depth):
        with pytest.raises(ValueError, match="sheets 0, 1 and 2.*sheet 3 of bed 0"):
            ask(0, 1.0, 0.0, 3)
        with pytest.raises(ValueError, match="got sheet 1 of bed 2"):
            ask(2, 1.0, 0.0, 1)
        for sheet in (1.0, True, "0", None):
            with pytest.raises(ValueError, match=f"got sheet {sheet!r} of bed 0"):
                ask(0, 1.0, 0.0, sheet)
        assert ask(0, 1.0, 0.0, np.int64(2)).shape == ()
    with pytest.raises(ValueError, match=r"an artery \(1\) or a vein \(2\).*\[1, 3\]"):
        the_eye.vessel_depth(np.zeros(2), 0.0, 0.01, np.array([1, 3]))
    # what is said of the three beds that lie in a plane is not said of the bed of the
    # nerve fibre layer
    for ask, what in (
        (the_eye.fall, "fall towards the periphery"),
        (the_eye.filled, "fill-in from an inner edge"),
        (the_eye.blend, "single sheet to leave"),
        (the_eye.depth_noise, "noise of its depth"),
    ):
        with pytest.raises(
            ValueError,
            match=rf"The bed of the nerve fibre layer \(0\) has no {what}: that is said "
            rf"of the superficial \(1\), the intermediate \(2\) and the deep bed \(3\)",
        ):
            ask(0, 1.0, 0.0)
        with pytest.raises(ValueError, match=r"nerve fibre layer \(0\) has no"):
            ask(np.int64(0), np.zeros(3), 0.0)
        for bed in (4, -1, 1.5, 1.0, "1", None, True, [1]):
            with pytest.raises(ValueError, match="The beds are numbered 0"):
                ask(bed, 1.0, 0.0)
        for bed in (1, 2, np.int64(3)):
            assert ask(bed, 1.0, 0.0).shape == ()
            assert ask(bed, np.zeros((2, 3)), 0.0).shape == (2, 3)


def test_a_drawn_vessel_can_lie_with_the_superficial_bed_where_the_layer_is_thin(
    the_eye: layers.Layers,
) -> None:
    """With ``with_bed`` a vessel of any lumen lies at the depth of the superficial bed where
    the nerve fibre layer is no thicker than the first number, an artery 3 um above it and a
    vein 8 um below, and where it is as thick as the second nothing changes. By default, and
    with (0, 0), nothing changes anywhere. Two numbers that descend are refused."""
    x, y = np.linspace(-1.2, 3.8, 400), np.zeros(400)
    moved = layers_of(SEED, {"with_bed": (20.0, 45.0)})
    same = layers_of(SEED, {"with_bed": (0.0, 0.0)})
    fibres = 1000.0 * the_eye._thickness(x, y)["nfl"]
    thin, thick = fibres <= 20.0, fibres >= 45.0
    assert thin.sum() > 40 and thick.sum() > 40
    for radius in (0.004, 0.02):
        for kind, off in ((ARTERY, -3.0), (VEIN, 8.0)):
            before = the_eye.vessel_depth(x, y, radius, kind)
            after = moved.vessel_depth(x, y, radius, kind)
            assert np.array_equal(before, same.vessel_depth(x, y, radius, kind))
            np.testing.assert_allclose(after[thick], before[thick], rtol=0, atol=1e-12)
            level = moved.bed_depth(1, x, y) + off * UM
            expected = np.maximum(level, radius + 6 * UM)
            np.testing.assert_allclose(after[thin], expected[thin], rtol=0, atol=1e-12)
    for wrong in ((80.0, 40.0), (-1.0, 40.0)):
        with pytest.raises(ValueError, match="'with_bed'"):
            layers.parameters({"with_bed": wrong})


def test_a_radius_that_is_no_radius_of_a_vessel_is_refused(the_eye: layers.Layers) -> None:
    """A lumen given in um would come back as a depth of millimetres. The widest radius
    is the one that the files of a network take."""
    assert layers._WIDEST_RADIUS == interchange.WIDEST_RADIUS == 0.2
    refusal = "radius of a drawn vessel is a length in mm, from 0 to 0.2; got {}"
    for radius in (10.0, 0.21, -0.01, float("nan"), float("inf")):
        with pytest.raises(ValueError, match=refusal.format(radius)):
            the_eye.vessel_depth(2.0, 0.0, radius, ARTERY)
    with pytest.raises(ValueError, match=refusal.format(6.0)):
        the_eye.vessel_depth(np.zeros(3), 0.0, np.array([0.006, 6.0, 12.0]), VEIN)
    for radius in (0.0, 0.2):
        assert the_eye.vessel_depth(2.0, 0.0, radius, VEIN) >= radius + 6 * UM


def test_a_line_that_the_retina_does_not_have_has_no_radius(the_eye: layers.Layers) -> None:
    """A line is looked for within 1.2 mm of the fovea. Where the inner retina never has
    the thickness that is asked for, the radius is not the end of the search but NaN."""
    theta = np.deg2rad(np.arange(0.0, 360.0, 30.0))
    assert np.isfinite(the_eye.zone_radius(theta)).all()
    assert np.isfinite(the_eye.zone_radius(theta, 32.0)).all()
    # thicker than the retina is anywhere near the fovea
    assert the_eye.inner(1.2 * np.cos(theta), 1.2 * np.sin(theta)).max() / UM < 400.0
    assert np.isnan(the_eye.zone_radius(theta, 400.0)).all()
    assert (
        np.isnan(the_eye.zone_radius(0.0, 1e6)) and the_eye.zone_radius(0.0, 1e6).shape == ()
    )
    # thinner than the floor of its pit
    floor = the_eye.traits["pit_floor"]
    assert 15.0 < floor < the_eye.traits["t_crit"]
    assert np.isnan(the_eye.zone_radius(theta, floor - the_eye.traits["t_crit"] - 1.0)).all()
    assert np.isnan(the_eye.zone_radius(theta, -500.0)).all()
    just_above = the_eye.zone_radius(theta, floor - the_eye.traits["t_crit"] + 0.5)
    assert np.isfinite(just_above).all() and (just_above < 0.1).all()
    # in some directions and not in others: a thickness between the least and the
    # greatest that the retina has 1.2 mm from the fovea
    at_the_end = the_eye.inner(1.2 * np.cos(theta), 1.2 * np.sin(theta)) / UM
    between = 0.5 * (at_the_end.min() + at_the_end.max()) - the_eye.traits["t_crit"]
    radius = the_eye.zone_radius(theta, between)
    np.testing.assert_array_equal(
        np.isnan(radius), at_the_end < between + the_eye.traits["t_crit"]
    )
    assert np.isnan(radius).any() and np.isfinite(radius).any()
    # where a bed is does not change with it: beyond 1.2 mm a bed is there, and within
    # 1.2 mm it is not where its line is not
    thick = layers_of(SEED, {"rise_dcp": (0.4, 40.0, 400.0)})
    assert np.isnan(thick.zone_radius(theta, 400.0)).all()
    assert thick.bed_present(3, 1.3 * np.cos(theta), 1.3 * np.sin(theta)).all()
    assert not thick.bed_present(3, 1.1 * np.cos(theta), 1.1 * np.sin(theta)).any()

    # an outline is a closed line
    for count in (0, 1, 2, -5):
        with pytest.raises(ValueError, match=f"three points or more, got {count}"):
            the_eye.zone_outline(count)
    assert the_eye.zone_outline(3).shape == (3, 2)


def test_the_layers_do_not_know_where_the_retina_ends(the_eye: layers.Layers) -> None:
    """The model answers at every place: far outside the retina of the eye it still has
    layers and beds. Whoever asks for a field has to hold it against the retina that
    the engine made."""
    engine = plexus.parameters()
    assert engine["retina_radius"] < 30.0
    for x in (30.0, -30.0, 500.0):
        assert [bool(the_eye.bed_present(bed, x, 0.0)) for bed in range(4)] == [
            False,
            True,
            True,
            True,
        ]
        assert 0.05 < the_eye.inner(x, 0.0) < 0.12
        assert the_eye.bed_length(3, x, 0.0) > 5.0


# ------------------------------------------------------------------------- the beds
def test_the_deeper_beds_are_present_where_the_retina_is_thin() -> None:
    """Whether a bed is there is never a matter of how thick the retina is at the
    place: in an eye with a critical thickness of 85 um and thin layers the inner
    retina far temporal is thinner than the 87 and 117 um at which the intermediate
    and the deep bed begin on the foveal slope, and both are there."""
    model = layers_of(THIN_EYE, {"t_crit": (85.0, 0.0)})
    assert model.traits["t_crit"] == 85.0
    assert model.traits["layer_scale"] == pytest.approx(math.exp(-0.1), rel=1e-12)
    for x in (-7.0, -8.0):
        assert model.inner(x, 0.0) / UM < 85.0 + 2.0
        for bed in (2, 3):
            assert model.bed_present(bed, x, 0.0), (x, bed)
    x, y = places_of(model, 20_000)
    far = np.hypot(x, y) > 1.2
    off_the_disc = np.hypot(x - model.anat["disc"][0], y - model.anat["disc"][1]) > (
        model.anat["disc_radius"]
    )
    thin = model.inner(x, y) / UM < 85.0 + 32.0
    assert (thin & far & off_the_disc).sum() > 3000
    for bed in (1, 2, 3):
        present = model.bed_present(bed, x, y)
        np.testing.assert_array_equal(present[far], off_the_disc[far])


def test_a_bed_ends_at_its_line_about_the_fovea_and_at_the_nerve_head() -> None:
    """The superficial bed ends at the outline of the zone, the intermediate and the
    deep bed at their own lines, and all three at the edge of the disc."""
    for seed in EYES[:6]:
        model = layers_of(seed)
        theta = 2.0 * np.pi * np.arange(360) / 360
        outline = model.zone_outline(360)
        lines = {
            1: np.hypot(outline[:, 0], outline[:, 1]),
            2: model.zone_radius(theta, 2.0),
            3: model.zone_radius(theta, 32.0),
        }
        for bed, radius in lines.items():
            inside, outside = 0.999 * radius, 1.001 * radius
            assert not model.bed_present(
                bed, inside * np.cos(theta), inside * np.sin(theta)
            ).any()
            assert model.bed_present(
                bed, outside * np.cos(theta), outside * np.sin(theta)
            ).all()
            assert not model.bed_present(bed, 0.0, 0.0)
        disc, disc_radius = np.asarray(model.anat["disc"]), model.anat["disc_radius"]
        for bed in (1, 2, 3):
            on = disc[:, None] + 0.999 * disc_radius * np.array(
                [np.cos(theta), np.sin(theta)]
            )
            off = disc[:, None] + 1.001 * disc_radius * np.array(
                [np.cos(theta), np.sin(theta)]
            )
            assert not model.bed_present(bed, on[0], on[1]).any()
            assert model.bed_present(bed, off[0], off[1]).all()
            assert not model.bed_present(bed, disc[0], disc[1])
    # the edge of the disc is a parameter
    wider = layers_of(SEED, {"disc_edge": 1.5})
    disc, disc_radius = np.asarray(wider.anat["disc"]), wider.anat["disc_radius"]
    assert not wider.bed_present(1, disc[0] - 1.4 * disc_radius, disc[1])
    assert wider.bed_present(1, disc[0] - 1.6 * disc_radius, disc[1])


def test_the_bed_of_the_nerve_fibre_layer_is_where_that_layer_has_room_for_it() -> None:
    """A sheet is there where the layer is thick enough for it (17.9, 62 and 125 um),
    outside the zone and outside the cup of the nerve head, onto which this bed alone
    reaches."""
    for seed in EYES[:6]:
        model = layers_of(seed)
        x, y = places_of(model, 6000)
        nfl = model.thickness(x, y)["nfl"] / UM
        disc_radii = np.hypot(x - model.anat["disc"][0], y - model.anat["disc"][1]) / (
            model.anat["disc_radius"]
        )
        zone = model.zone_radius(np.arctan2(y, x))
        elsewhere = (disc_radii > 0.55) & (np.hypot(x, y) > zone)
        sheets = [model.bed_present(0, x, y, sheet) for sheet in range(3)]
        for sheet, from_um in zip(sheets, (17.9, 62.0, 125.0)):
            np.testing.assert_array_equal(sheet, elsewhere & (nfl >= from_um))
            assert sheet.any() and not sheet.all()
        np.testing.assert_array_equal(model.bed_present(0, x, y), sheets[0])
        assert not (sheets[1] & ~sheets[0]).any() and not (sheets[2] & ~sheets[1]).any()
        on_the_head = (disc_radii > 0.55) & (disc_radii < 1.0)
        assert sheets[0][on_the_head].all() and on_the_head.sum() > 100
        assert not sheets[0][disc_radii <= 0.55].any()
        assert not any(model.bed_present(bed, x, y)[on_the_head].any() for bed in (1, 2, 3))

    # a bed that has room in a layer of any thickness still keeps the zone free
    anywhere = layers_of(SEED, {"rpc_from": 0.0})
    rng = np.random.default_rng(5)
    r, theta = 0.8 * np.sqrt(rng.random(4000)), 2.0 * np.pi * rng.random(4000)
    present = anywhere.bed_present(0, r * np.cos(theta), r * np.sin(theta))
    np.testing.assert_array_equal(present, r > anywhere.zone_radius(theta))
    assert present.mean() > 0.3 and (~present).mean() > 0.05


def test_the_length_of_a_bed_is_its_plateau_times_its_fall_and_the_traits_of_the_eye() -> (
    None
):
    """Away from the foveal slope a bed has its plateau times the traits of the eye,
    times a fall towards the periphery that is a table for the superficial and the
    deep bed and an ellipse for the intermediate bed."""
    for seed in EYES[:5]:
        model = layers_of(seed)
        traits = model.traits
        of_eye = {bed: traits["density"] * traits[f"density_bed_{bed}"] for bed in range(4)}
        radius = np.array([1.5, 2.0, 2.5, 3.25, 4.0, 6.0, 8.0, 9.0, 10.0, 11.5, 13.0, 14.0])
        superficial = (1.0, 1.0, 1.0, 0.885, 0.77, 0.635, 0.50, 0.43, 0.36, 0.33, 0.30, 0.30)
        deep = (1.0, 1.0, 1.0, 0.955, 0.91, 0.841428571, 0.79, 0.725, 0.66, 0.63, 0.60, 0.60)
        for angle in (0.5 * np.pi, 1.2 * np.pi, 1.5 * np.pi):
            x, y = radius * np.cos(angle), radius * np.sin(angle)
            np.testing.assert_allclose(
                model.bed_length(1, x, y), 26.9 * of_eye[1] * np.array(superficial), rtol=1e-9
            )
            np.testing.assert_allclose(
                model.bed_length(3, x, y), 21.7 * of_eye[3] * np.array(deep), rtol=1e-9
            )
        # the ellipse: 7.9 mm temporal, 10 mm nasal, 8.5 mm superior, 7 mm inferior
        for x, y, e in (
            (-3.95, 0.0, 0.5),
            (5.0, 0.0, 0.5),
            (0.0, 4.25, 0.5),
            (0.0, -3.5, 0.5),
            (-3.95, 4.25, math.sqrt(0.5)),
            (5.0, -3.5, math.sqrt(0.5)),
        ):
            expected = 23.6 * of_eye[2] * math.exp(-((e / 0.685) ** 2.2))
            assert model.bed_length(2, x, y) == pytest.approx(expected, rel=1e-9)
        # beds 1 and 2 go on across the nerve head: the value is given where no bed is
        disc = model.anat["disc"]
        assert model.bed_length(1, disc[0], disc[1]) > 10.0
        assert not model.bed_present(1, disc[0], disc[1])


def test_a_bed_fills_in_from_its_inner_edge(the_eye: layers.Layers) -> None:
    """Near its inner edge a bed has filled in to a share, and it is asked for a power
    of that share: 0.30 to the power 0.75 for the superficial bed and the root of 0.25
    for the two others at the edge and inside it, all of it where the inner retina is
    60 um thicker, and all of it from 1.5 mm from the fovea whatever the thickness."""
    traits = the_eye.traits
    plateau = {
        bed: length * traits["density"] * traits[f"density_bed_{bed}"]
        for bed, length in ((1, 26.9), (2, 23.6), (3, 21.7))
    }
    theta = np.deg2rad(np.arange(0.0, 360.0, 10.0))
    ellipse_at = {}
    for bed, (least, span, start, power) in (
        (1, (0.30, 60.0, 0.0, 0.75)),
        (2, (0.25, 60.0, 2.0, 0.5)),
        (3, (0.25, 60.0, 32.0, 0.5)),
    ):
        edge = the_eye.zone_radius(theta, start)
        full = the_eye.zone_radius(theta, start + span)
        assert (full < 0.9).all()
        for share, radius in (
            (least, 0.5 * edge),
            (least, edge),
            (1.0, full),
            (1.0, 1.1 * full),
        ):
            x, y = radius * np.cos(theta), radius * np.sin(theta)
            fall = 1.0
            if bed == 2:
                across = x / np.where(x < 0, 7.9, 10.0)
                along = y / np.where(y > 0, 8.5, 7.0)
                fall = np.exp(-((np.hypot(across, along) / 0.685) ** 2.2))
                ellipse_at[bed] = fall
            np.testing.assert_allclose(
                the_eye.bed_length(bed, x, y),
                plateau[bed] * fall * share**power,
                rtol=1e-6,
            )
            np.testing.assert_allclose(the_eye.filled(bed, x, y), share, rtol=1e-6)
        between = 0.5 * (edge + full)
        part = the_eye.bed_length(bed, between * np.cos(theta), between * np.sin(theta))
        assert (part > plateau[bed] * 0.9 * least**power).all() and (
            part < plateau[bed]
        ).all()
    assert ellipse_at[2].min() > 0.98
    # the length rises steadily outwards along a ray, and is given inside the zone too
    r = np.linspace(0.0, 1.6, 400)
    for bed in (1, 3):
        along_a_ray = the_eye.bed_length(bed, r * math.cos(0.7), r * math.sin(0.7))
        assert (np.diff(along_a_ray) >= -1e-12).all() and along_a_ray[0] > 5.0
    # an eye with a critical thickness that its retina nowhere has is complete from 1.5 mm
    # all the same: the rules of the foveal slope end there
    thick_rim = layers_of(SEED, {"t_crit": (220.0, 0.0)})
    assert thick_rim.inner(np.linspace(-1.6, 1.6, 50), 0.0).max() / UM < 220.0
    lengths = [float(thick_rim.bed_length(1, -r, 0.0)) for r in (0.5, 0.9, 1.2, 1.5, 2.0)]
    shares = (0.30, 0.30, 0.30 + 0.70 * 0.5, 1.0, 1.0)
    assert lengths == pytest.approx([plateau[1] * s**0.75 for s in shares], rel=1e-9)


def test_the_bed_of_the_nerve_fibre_layer_is_as_long_as_its_layer_is_thick() -> None:
    for seed in EYES[:5]:
        model = layers_of(seed)
        x, y = places_of(model, 5000)
        nfl = model.thickness(x, y)["nfl"] / UM
        of_eye = model.traits["density"] * model.traits["density_bed_0"]
        expected = 30.0 * of_eye * np.clip(1.0 - np.exp(-(nfl - 17.9) / 24.0), 0.0, None)
        length = model.bed_length(0, x, y)
        np.testing.assert_allclose(length, expected, rtol=1e-12, atol=1e-12)
        assert (length[nfl < 17.9] == 0.0).all() and (nfl < 17.9).sum() > 500
        assert length.max() > 0.95 * 30.0 * of_eye and length.max() <= 30.0 * of_eye


def test_the_plateaus_and_the_density_traits_scale_the_lengths(
    the_eye: layers.Layers,
) -> None:
    x, y = places_of(the_eye, 500)
    doubled = layers_of(
        SEED, {"length_nfl": 60.0, "length_svp": 53.8, "length_icp": 47.2, "length_dcp": 43.4}
    )
    for bed in range(4):
        np.testing.assert_allclose(
            doubled.bed_length(bed, x, y), 2.0 * the_eye.bed_length(bed, x, y), rtol=1e-12
        )
    even = layers_of(SEED, {"density_sd": 0.0, "density_bed_sd": 0.0})
    for bed in range(4):
        factor = the_eye.traits["density"] * the_eye.traits[f"density_bed_{bed}"]
        np.testing.assert_allclose(
            the_eye.bed_length(bed, x, y), factor * even.bed_length(bed, x, y), rtol=1e-12
        )


def test_the_length_of_a_bed_goes_as_a_power_of_the_share_to_which_it_has_filled_in() -> None:
    """On the line of the foveal slope on which a bed has filled in to a half, its
    length is its plateau times a half to the power of the bed, whatever powers are
    given; and beyond the slope it is the plateau whatever the power."""
    theta = np.deg2rad(np.arange(0.0, 360.0, 10.0))
    for powers in ((0.75, 0.5, 0.5), (1.0, 0.25, 2.0), (0.0, 1.5, 0.75)):
        model = layers_of(SEED, {"rise_power": powers})
        assert model.params["rise_power"] == powers
        traits = model.traits
        for bed, plateau, (least, span, start) in (
            (1, 26.9, (0.30, 60.0, 0.0)),
            (2, 23.6, (0.25, 60.0, 2.0)),
            (3, 21.7, (0.25, 60.0, 32.0)),
        ):
            of_eye = plateau * traits["density"] * traits[f"density_bed_{bed}"]
            # the share is a half where the ramp of the fill-in has risen by this much:
            # the root of 3 t^2 - 2 t^3 = ramp between 0 and 1, by halving
            ramp = (0.5 - least) / (1.0 - least)
            low, high = 0.0, 1.0
            for _ in range(60):
                middle = 0.5 * (low + high)
                low, high = (
                    (middle, high) if float(smoothstep(middle)) < ramp else (low, middle)
                )
            radius = model.zone_radius(theta, start + span * 0.5 * (low + high))
            assert (radius < 0.9).all()
            x, y = radius * np.cos(theta), radius * np.sin(theta)
            np.testing.assert_allclose(model.filled(bed, x, y), 0.5, rtol=1e-6)
            np.testing.assert_allclose(
                model.bed_length(bed, x, y),
                of_eye * model.fall(bed, x, y) * 0.5 ** powers[bed - 1],
                rtol=1e-6,
            )
            assert (model.fall(bed, x, y) > 0.97).all()
            # beyond the slope the bed is complete
            x, y = 1.5 * np.cos(theta), 1.5 * np.sin(theta)
            assert (model.filled(bed, x, y) == 1.0).all()
            np.testing.assert_allclose(
                model.bed_length(bed, x, y), of_eye * model.fall(bed, x, y), rtol=1e-14
            )
    # a list of three powers, as every list of the model
    with pytest.raises(ValueError, match="Parameter 'rise_power' of the layer model takes 3"):
        layers.parameters({"rise_power": 0.5})
    with pytest.raises(ValueError, match="Parameter 'rise_power' of the layer model takes 3"):
        layers.parameters({"rise_power": (0.75, 0.5)})
    with pytest.raises(ValueError, match="Parameter 'rise_power' of the layer model takes"):
        layers.parameters({"rise_power": (0.75, "0.5", 0.5)})


def test_the_fall_and_the_fill_in_of_a_bed_are_given_apart() -> None:
    """At a thousand places of three eyes: the fall of a bed towards the periphery and
    the share to which it has filled in are what the model says of each, and the length
    of the bed is their product with its plateau, the two density traits of the eye
    and the power of the bed."""
    tables = {
        1: ((0.0, 2.5, 4.0, 8.0, 10.0, 13.0), (1.0, 1.0, 0.77, 0.50, 0.36, 0.30)),
        3: ((0.0, 2.5, 4.5, 8.0, 10.0, 13.0), (1.0, 1.0, 0.88, 0.79, 0.66, 0.60)),
    }
    rises = {1: (0.30, 60.0, 0.0), 2: (0.25, 60.0, 2.0), 3: (0.25, 60.0, 32.0)}
    plateaus, powers = {1: 26.9, 2: 23.6, 3: 21.7}, {1: 0.75, 2: 0.5, 3: 0.5}
    for seed in (SEED, 3, 2**63):
        model = layers_of(seed)
        traits = model.traits
        x, y = places_of(model, 1000)
        r = np.hypot(x, y)
        inner_um = model.inner(x, y) / UM
        on_the_slope = 0
        for bed in (1, 2, 3):
            if bed == 2:
                across = x / np.where(x < 0.0, 7.9, 10.0)
                along = y / np.where(y > 0.0, 8.5, 7.0)
                fall = np.exp(-((np.hypot(across, along) / 0.685) ** 2.2))
            else:
                fall = np.interp(r, *tables[bed])
            least, span, start = rises[bed]
            share = least + (1.0 - least) * smoothstep(
                (inner_um - traits["t_crit"] - start) / span
            )
            share = share + (1.0 - share) * beyond_the_slope(x, y)
            np.testing.assert_allclose(model.fall(bed, x, y), fall, rtol=1e-12)
            np.testing.assert_allclose(model.filled(bed, x, y), share, rtol=1e-12)
            assert (model.fall(bed, x, y) <= 1.0).all() and (
                model.fall(bed, x, y) > 0.0
            ).all()
            assert (model.filled(bed, x, y) >= least).all()
            assert (model.filled(bed, x, y) <= 1.0).all()
            on_the_slope += int((model.filled(bed, x, y) < 1.0).sum())
            of_eye = traits["density"] * traits[f"density_bed_{bed}"]
            np.testing.assert_allclose(
                model.bed_length(bed, x, y),
                plateaus[bed]
                * of_eye
                * model.fall(bed, x, y)
                * model.filled(bed, x, y) ** powers[bed],
                rtol=1e-12,
            )
        assert on_the_slope > 100


def test_a_bed_leaves_the_single_sheet_as_its_blend_says() -> None:
    """The single sheet is the middle of the inner nuclear layer. The superficial bed
    has left it by the share that rises over 45 um of inner retina beyond the critical
    thickness, the intermediate bed by the share that rises from 2 um over 30, both
    wholly beyond the foveal slope, and the deep bed is never on it. The depth of the
    superficial bed is the sheet and its own depth in the shares of its blend."""
    for seed in (SEED, 3, 2**63):
        model = layers_of(seed)
        critical = model.traits["t_crit"]
        x, y = places_of(model, 4000)
        surfaces, thickness = model.boundaries(x, y), model.thickness(x, y)
        one_sheet = model.single_sheet(x, y)
        np.testing.assert_array_equal(
            one_sheet, 0.5 * (surfaces["z_ipl_inl"] + surfaces["z_inl_opl"])
        )
        beyond_um = surfaces["z_opl_onl"] / UM - critical
        far = beyond_the_slope(x, y)
        blends = {bed: model.blend(bed, x, y) for bed in (1, 2, 3)}
        np.testing.assert_allclose(
            blends[1], np.maximum(smoothstep(beyond_um / 45.0), far), rtol=0, atol=1e-12
        )
        np.testing.assert_allclose(
            blends[2],
            np.maximum(smoothstep((beyond_um - 2.0) / 30.0), far),
            rtol=0,
            atol=1e-12,
        )
        assert (blends[3] == 1.0).all() and blends[3].shape == x.shape
        for bed in (1, 2):
            assert blends[bed].min() == 0.0 and blends[bed].max() == 1.0
            assert ((blends[bed] > 0.0) & (blends[bed] < 1.0)).sum() > 30
        # the intermediate bed leaves the sheet where it begins, 2 um farther up the
        # slope than the superficial bed
        assert model.params["icp_blend"][0] == model.params["rise_icp"][2] == 2.0
        assert (blends[2][blends[1] == 0.0] == 0.0).all()
        assert (blends[1][blends[2] > 0.0] > 0.0).all()

        level = np.clip(
            0.15
            + 0.75 * smoothstep((thickness["gcl"] / UM - 15.0) / 25.0)
            + 0.18 * model.depth_noise(1, x, y),
            0.1,
            1.05,
        )
        own = surfaces["z_nfl_gcl"] + level * thickness["gcl"]
        np.testing.assert_allclose(
            model.bed_depth(1, x, y),
            (1.0 - blends[1]) * one_sheet + blends[1] * own,
            rtol=0,
            atol=1e-15,
        )
        own = np.clip(
            surfaces["z_ipl_inl"] + UM * (1.5 + 5.0 * model.depth_noise(2, x, y)),
            surfaces["z_gcl_ipl"] + 0.6 * thickness["ipl"],
            surfaces["z_ipl_inl"] + 0.45 * thickness["inl"],
        )
        np.testing.assert_allclose(
            model.bed_depth(2, x, y),
            (1.0 - blends[2]) * (one_sheet - 2 * UM) + blends[2] * own,
            rtol=0,
            atol=1e-15,
        )
        np.testing.assert_allclose(
            model.bed_depth(3, x, y),
            surfaces["z_inl_opl"] + UM * (-1.0 + 2.0 * model.depth_noise(3, x, y)),
            rtol=0,
            atol=1e-15,
        )
    # the two blends are parameters
    later = layers_of(SEED, {"svp_blend": 90.0, "icp_blend": (10.0, 60.0)})
    model = layers_of(SEED)
    x, y = places_of(model, 2000)
    for bed in (1, 2):
        assert (later.blend(bed, x, y) <= model.blend(bed, x, y)).all()
        assert (later.blend(bed, x, y) < model.blend(bed, x, y)).sum() > 100
    np.testing.assert_array_equal(later.single_sheet(x, y), model.single_sheet(x, y))


def test_every_bed_lies_between_the_borders_that_are_named_for_it() -> None:
    """Away from the foveal slope the superficial bed lies in the ganglion cell layer
    (a twentieth of it deeper at most), the intermediate bed between six tenths of the
    inner plexiform and 0.45 of the inner nuclear layer, and the deep bed at the border
    of the inner nuclear and the outer plexiform layer, 1 um above it in the mean with
    a spread of 2 um."""
    for seed in EYES[:6]:
        model = layers_of(seed)
        x, y = places_of(model, 20_000)
        away = np.hypot(x, y) > 1.5
        x, y = x[away], y[away]
        thickness, surfaces = model.thickness(x, y), model.boundaries(x, y)
        superficial, intermediate, deep = (model.bed_depth(bed, x, y) for bed in (1, 2, 3))
        level = (superficial - surfaces["z_nfl_gcl"]) / thickness["gcl"]
        assert level.min() >= 0.1 - 1e-9 and level.max() <= 1.05 + 1e-9
        assert (intermediate >= surfaces["z_gcl_ipl"] + 0.6 * thickness["ipl"] - 1e-12).all()
        assert (intermediate <= surfaces["z_ipl_inl"] + 0.45 * thickness["inl"] + 1e-12).all()
        about_its_border = (deep - surfaces["z_inl_opl"]) / UM
        assert about_its_border.mean() == pytest.approx(-1.0, abs=0.3)
        assert about_its_border.std() == pytest.approx(2.0, rel=0.2)
        assert np.abs(about_its_border + 1.0).max() < 2.0 * math.sqrt(48.0)
        assert (superficial < intermediate).all()
        assert (intermediate < deep).mean() > 0.999
        # where the ganglion cell layer is thick the bed lies low in it, where it is
        # thin at its top
        thick, thin = thickness["gcl"] > 0.045, thickness["gcl"] < 0.015
        assert level[thick].mean() > 0.8 and level[thin].mean() < 0.25


def test_on_the_foveal_slope_two_beds_meet_on_one_sheet() -> None:
    """At the edge of the zone the superficial bed lies in the middle of the inner
    nuclear layer and the intermediate bed 2 um above it; outwards they part, and the
    intermediate bed only where the inner retina is 2 um thicker, which is where it
    begins."""
    theta = np.deg2rad(np.arange(0.0, 360.0, 5.0))
    for seed in EYES[:6]:
        model = layers_of(seed)
        for extra, apart in ((0.0, False), (2.0, True), (45.0, True)):
            radius = (
                model.zone_radius(theta, extra) if extra else 0.9 * model.zone_radius(theta)
            )
            x, y = radius * np.cos(theta), radius * np.sin(theta)
            surfaces = model.boundaries(x, y)
            one_sheet = 0.5 * (surfaces["z_ipl_inl"] + surfaces["z_inl_opl"])
            superficial, intermediate = model.bed_depth(1, x, y), model.bed_depth(2, x, y)
            if not apart:
                np.testing.assert_allclose(superficial, one_sheet, atol=1e-12)
                np.testing.assert_allclose(intermediate, one_sheet - 2 * UM, atol=1e-12)
            elif extra == 2.0:
                # the intermediate bed is still on the sheet, the superficial is leaving it
                np.testing.assert_allclose(intermediate, one_sheet - 2 * UM, atol=1e-9)
                assert (superficial < one_sheet).all()
                assert (superficial > one_sheet - 2 * UM).all()
            else:
                assert (superficial < intermediate - 5 * UM).all()
                assert (intermediate < one_sheet).all()


def test_the_single_sheet_lies_as_far_from_its_layer_as_sheet_level_says() -> None:
    """``sheet_level`` says where the single sheet lies between the middle of the inner
    nuclear layer (0, the default) and the own depth of the superficial bed in the ganglion
    cell layer (1). The two beds leave the sheet by their blends as before. So with 1 the
    superficial bed has its own depth everywhere, on the foveal slope and up to the edge of
    the avascular zone as elsewhere, and never lies more than a twentieth of the ganglion cell
    layer below that layer, where by default it runs into the inner nuclear layer; and the
    intermediate bed begins 2 um above it.

    Nothing else of the layers is another: no thickness and no surface, no line about the
    fovea, no blend, no length of a bed and no depth of the deep bed or of a drawn vessel."""
    theta = np.deg2rad(np.arange(0.0, 360.0, 0.5))
    for seed in (SEED, 3, 2**63):
        model = layers_of(seed)
        x, y = places_of(model, 4000)
        surfaces, thickness = model.boundaries(x, y), model.thickness(x, y)
        level = 0.15 + 0.75 * smoothstep((thickness["gcl"] / UM - 15.0) / 25.0)
        level = np.clip(level + 0.18 * model.depth_noise(1, x, y), 0.1, 1.05)
        own = surfaces["z_nfl_gcl"] + level * thickness["gcl"]
        of_the_intermediate = np.clip(
            surfaces["z_ipl_inl"] + UM * (1.5 + 5.0 * model.depth_noise(2, x, y)),
            surfaces["z_gcl_ipl"] + 0.6 * thickness["ipl"],
            surfaces["z_ipl_inl"] + 0.45 * thickness["inl"],
        )
        middle = model.single_sheet(x, y)
        left = {bed: model.blend(bed, x, y) for bed in (1, 2)}
        on_the_slope = left[1] < 0.5
        assert on_the_slope.sum() > 100
        in_the_ganglion_cells = surfaces["z_nfl_gcl"] + 1.05 * thickness["gcl"] + 1e-12
        by_default = model.bed_depth(1, x, y)
        assert (by_default > in_the_ganglion_cells)[on_the_slope].mean() > 0.9
        for share in (0.25, 1.0):
            moved = layers_of(seed, {"sheet_level": share})
            sheet = (1.0 - share) * middle + share * own
            for asked, stated in (
                (moved.single_sheet(x, y), sheet),
                (moved.bed_depth(1, x, y), (1.0 - left[1]) * sheet + left[1] * own),
                (
                    moved.bed_depth(2, x, y),
                    (1.0 - left[2]) * (sheet - 2 * UM) + left[2] * of_the_intermediate,
                ),
            ):
                np.testing.assert_allclose(asked, stated, rtol=0, atol=1e-15)
            unchanged = {
                "thickness": lambda one: np.stack(list(one.thickness(x, y).values())),
                "surfaces": lambda one: np.stack(list(one.boundaries(x, y).values())),
                "zone": lambda one: one.zone_radius(theta),
                "edges": lambda one: np.vstack(
                    [one.inner_edge(to) for to in (0.0, 2.0, 32.0)]
                ),
                "blends": lambda one: np.stack([one.blend(bed, x, y) for bed in (1, 2, 3)]),
                "lengths": lambda one: np.stack(
                    [one.bed_length(bed, x, y) for bed in (0, 1, 2, 3)]
                ),
                "the deep bed": lambda one: one.bed_depth(3, x, y),
                "the nerve fibre bed": lambda one: one.bed_depth(0, x, y, 1),
                "a drawn vessel": lambda one: one.vessel_depth(x, y, 0.012, ARTERY),
            }
            for name, ask in unchanged.items():
                assert ask(moved).tobytes() == ask(model).tobytes(), name
        superficial = moved.bed_depth(1, x, y)
        np.testing.assert_allclose(superficial, own, rtol=0, atol=1e-15)
        assert (superficial <= in_the_ganglion_cells).all()
        begins = left[2] == 0.0
        assert begins.sum() > 30
        np.testing.assert_allclose(
            moved.bed_depth(2, x, y)[begins], superficial[begins] - 2 * UM, atol=1e-12
        )
        assert moved.describe() != model.describe()


def test_the_layers_that_belong_to_side_trees_change_the_beds_on_the_foveal_slope() -> None:
    """``SIDE_TREE_LAYERS`` are eight parameters that belong to fields with side trees. The
    model never takes them by itself: an eye that is given nothing has the defaults. One of
    them makes the pit oval, and with it the surfaces of the retina, which else are those of
    the defaults; the smooth contour of the avascular zone is that of the defaults in any case,
    and its outline strays half as far from it. The superficial bed keeps its own depth in the
    ganglion cell
    layer up to the edge of the zone and is asked more on the foveal slope; the intermediate
    and the deep bed begin farther from the fovea, where they have filled in to next to
    nothing and by default have to a quarter, and are asked more nowhere. The intermediate bed
    lies some micrometres deeper, and the deep one where it lies by default. Beyond the foveal
    slope the length of every bed is that of the defaults with that pit, and the avascular
    zone and where the superficial bed is those of the defaults with that pit and that
    outline."""
    of_side_trees = layers.SIDE_TREE_LAYERS
    assert len(of_side_trees) == 8 and set(of_side_trees) < set(layers.LAYER_PARAMS)
    pit = {"pit_oval": of_side_trees["pit_oval"]}
    outline = {**pit, "ring_wobble": of_side_trees["ring_wobble"]}
    for seed in (SEED, 3, 2**63):
        default = layers_of(seed)
        assert default.params == layers.parameters()
        ragged = layers_of(seed, pit)
        assert ragged.inner_edge().tobytes() == default.inner_edge().tobytes()
        plain, model = layers_of(seed, outline), layers_of(seed, of_side_trees)
        assert model.params == {**ragged.params, **of_side_trees}
        smooth = model.zone_radius(np.linspace(-np.pi, np.pi, 500))
        assert (
            smooth.tobytes() == ragged.zone_radius(np.linspace(-np.pi, np.pi, 500)).tobytes()
        )
        strays = []
        for one in (ragged, model):
            edge_x, edge_y = one.inner_edge().T
            contour = one.zone_radius(np.arctan2(edge_y, edge_x))
            strays.append(np.std(np.hypot(edge_x, edge_y) - contour))
        assert 0.4 < strays[1] / strays[0] < 0.6
        x, y = places_of(plain, 4000)
        surfaces = [np.stack(list(one.boundaries(x, y).values())) for one in (plain, model)]
        assert surfaces[0].tobytes() == surfaces[1].tobytes()
        assert plain.inner_edge().tobytes() == model.inner_edge().tobytes()
        depth = model.bed_depth(1, x, y)
        np.testing.assert_allclose(depth, model.single_sheet(x, y), rtol=0, atol=1e-15)
        assert np.abs(plain.bed_depth(1, x, y) - depth).max() > 0.03

        beyond = np.hypot(x, y) >= plain.params["foveal_reach"][1]
        lower = [model.bed_depth(b, x, y) - plain.bed_depth(b, x, y) for b in (2, 3)]
        assert not lower[1].any()
        asked = of_side_trees["icp_depth"][0] - plain.params["icp_depth"][0]
        assert 0.8 * asked < 1e3 * np.median(lower[0][beyond]) < 1.1 * asked
        for bed in (1, 2, 3):
            was, now = (one.bed_length(bed, x, y) for one in (plain, model))
            assert was[beyond].tobytes() == now[beyond].tobytes()
            there, still = (one.bed_present(bed, x, y) for one in (plain, model))
            if bed == 1:
                assert (now >= was).all() and (now > was).sum() > 200
                assert np.array_equal(there, still)
                continue
            assert (now <= was).all() and (now < was).sum() > 500
            assert not (still & ~there).any() and (there & ~still).sum() > 10
            begins = {2: "rise_icp", 3: "rise_dcp"}[bed]
            for one, least, most in ((plain, 0.25, 0.45), (model, 0.0, 0.2)):
                edge = one.inner_edge(one.params[begins][2])
                filled = one.filled(bed, *edge.T)
                assert filled.min() == pytest.approx(least, abs=1e-6) and filled.max() < most


@pytest.mark.parametrize("oval", [0.03, 0.09, 0.3, 0.5, -0.5])
def test_no_oval_pit_brings_a_deeper_bed_into_the_avascular_zone(oval: float) -> None:
    """An oval pit draws the lines at which the two deeper beds begin inwards on two sides,
    and the avascular zone does not follow it. The lines are held at the smooth contour of
    the zone: with the layers of side trees, which begin these beds 32 and 40 um beyond the
    critical thickness, and with the defaults, which begin the intermediate one 2 um beyond
    it. Where they lie outside it they are where the oval retina has the thickness."""
    theta = np.linspace(-np.pi, np.pi, 361)
    held = 0
    for seed in (SEED, 11, 2003):
        for of_side_trees in (False, True):
            more = {**(layers.SIDE_TREE_LAYERS if of_side_trees else {}), "pit_oval": oval}
            model = layers_of(seed, more)
            zone = model.zone_radius(theta)
            for bed in ("rise_icp", "rise_dcp"):
                extra = float(model.params[bed][2])
                line = model.zone_radius(theta, extra)
                assert (line >= zone).all()
                outside = line > zone
                held += int((~outside).sum())
                inner = model.boundaries(line * np.cos(theta), line * np.sin(theta))
                thickness = 1e3 * inner["z_opl_onl"][outside]
                assert thickness == pytest.approx(model.traits["t_crit"] + extra, abs=1e-6)
    assert (held > 0) == (abs(oval) > 0.02)


def test_an_oval_pit_is_as_much_wider_than_high_as_its_number_says() -> None:
    """With ``pit_oval`` q every layer has in the direction t at the distance r (1 + q cos 2t)
    what it has at r without it, as far as the layer follows the pit alone: so has the bump of
    the inner nuclear layer on the rim, whose place this test looks for, and so have the lines
    outside the avascular zone at which the two deeper beds begin. The zone itself stays, its
    smooth contour and its outline to the last bit. Along the two diagonals nothing is moved.
    A number of more than 0.5 to either side is refused."""
    quarter = np.pi / 2
    for oval in (0.09, -0.2):
        round_, model = layers_of(SEED), layers_of(SEED, {"pit_oval": oval})
        assert round_.zone_outline().tobytes() == model.zone_outline().tobytes()
        for theta, factor in ((0.0, 1 + oval), (quarter, 1 - oval), (-np.pi, 1 + oval)):
            for more, stretched in ((0.0, 1.0), (-10.0, 1.0), (32.0, factor), (40.0, factor)):
                line = [
                    float(one.zone_radius(np.array(theta), more)) for one in (round_, model)
                ]
                assert line[1] / line[0] == pytest.approx(stretched, rel=0.02)
                assert stretched != 1.0 or line[1] == line[0]
            way = np.linspace(0.3, 1.8, 3001)
            bumps = []
            for one in (round_, model):
                surfaces = one.boundaries(way * np.cos(theta), way * np.sin(theta))
                bumps.append(way[np.argmax(surfaces["z_inl_opl"] - surfaces["z_ipl_inl"])])
            assert bumps[1] / bumps[0] == pytest.approx(factor, rel=0.03)
            # every layer on the slope of the pit, that of the nerve fibres too: what the rule
            # says of it is off by less than a quarter of what the oval changes there
            slope = np.linspace(0.15, 0.6, 46)
            at = slope * np.cos(theta), slope * np.sin(theta)
            before, was = round_.thickness(*at), round_.thickness(*(of / factor for of in at))
            for name, now in model.thickness(*at).items():
                changed = np.abs(now - before[name]).max()
                assert changed > 5e-4, name
                assert np.abs(now - was[name]).max() < 0.25 * changed, name
        way = np.linspace(0.0, 3.0, 301)
        for theta in (quarter / 2, -3 * quarter / 2):
            at = way * np.cos(theta), way * np.sin(theta)
            for name, depth in round_.boundaries(*at).items():
                np.testing.assert_allclose(model.boundaries(*at)[name], depth, atol=1e-12)
    for most in (0.5, -0.5):
        assert layers.parameters({"pit_oval": most})["pit_oval"] == most
        with pytest.raises(
            ValueError, match="'pit_oval' of the layer model is a number from"
        ):
            layers.parameters({"pit_oval": 1.01 * most})


def test_the_sheets_of_the_nerve_fibre_layer_keep_their_order_and_their_distances(
    the_eye: layers.Layers,
) -> None:
    """The sheets lie at their shares of the layer (0.62 alone; 0.38 and 0.78 as two;
    0.27, 0.55 and 0.83 as three), one below the other, never nearer than 10 um to the
    inner limiting membrane nor than 4 um to the outer border of the layer."""
    x, y = places_of(the_eye, 20_000)
    nfl = the_eye.thickness(x, y)["nfl"]
    depth = [the_eye.bed_depth(0, x, y, sheet) for sheet in range(3)]
    for sheet in range(3):
        present = the_eye.bed_present(0, x, y, sheet)
        assert present.sum() > 300
        assert (depth[sheet][present] >= 10 * UM - 1e-15).all()
        assert (depth[sheet][present] <= nfl[present] - 4 * UM + 1e-15).all()
    assert (depth[0] <= depth[1]).all() and (depth[1] <= depth[2]).all()
    two, three = the_eye.bed_present(0, x, y, 1), the_eye.bed_present(0, x, y, 2)
    assert (depth[1][two] - depth[0][two] > 10 * UM).all()
    assert (depth[2][three] - depth[1][three] > 15 * UM).all()

    share = [depth[sheet] / nfl for sheet in range(3)]
    for lo, hi, levels in (
        (30.0, 52.0, (0.62,)),
        (72.0, 115.0, (0.38, 0.78)),
        (135.0, 600.0, (0.27, 0.55, 0.83)),
    ):
        there = (nfl / UM > lo) & (nfl / UM < hi)
        assert there.sum() > 200
        for sheet, level in enumerate(levels):
            np.testing.assert_allclose(share[sheet][there], level, atol=1e-12)
    # where the layer is too thin for both distances the sheet keeps the one from the
    # outer border, and is nowhere above the surface
    assert all((sheet >= 0.0).all() for sheet in depth)
    assert the_eye.bed_depth(0, 0.0, 0.0) == 0.0

    # with the roof at 30 um a sheet that would lie above it is held there: the single
    # sheet at 0.62 of a layer of 34 to 48 um
    low_roof = layers_of(SEED, {"rpc_limits": (30.0, 4.0)})
    held = low_roof.bed_depth(0, x, y)
    assert (held[nfl > 34 * UM] >= 30 * UM - 1e-15).all()
    pushed = (nfl > 34 * UM) & (0.62 * nfl < 30 * UM)
    assert pushed.sum() > 100
    np.testing.assert_allclose(held[pushed], 30 * UM, atol=1e-15)
    assert (depth[0][pushed] < 30 * UM).all()


def test_the_sheets_of_the_nerve_fibre_layer_move_without_a_step(
    the_eye: layers.Layers,
) -> None:
    """Where the layer gains room for one sheet more, the sheets move to their new
    levels over 20 um of thickness: the depth of a sheet is continuous in the thickness
    of the layer and nowhere changes by more than 2 um per um of it (1.5 for the second
    sheet where the third is added). Over 10 um the second sheet would move by 3.7 um
    per um, and with a blend of nothing it would jump by 15 to 29 um."""
    thickness = UM * np.arange(0.0, 300.0, 0.01)

    def steepest(model: layers.Layers) -> list[float]:
        per_um = []
        for sheet in range(3):
            depth = model._sheet_depth(thickness, sheet)
            per_um.append(float(np.abs(np.diff(depth) / np.diff(thickness)).max()))
        return per_um

    assert the_eye.params["rpc_sheet_blend"] == 20.0
    first, second, third = steepest(the_eye)
    assert max(first, second, third) < 2.0
    assert first <= 1.0 + 1e-9 and 1.4 < second < 1.6 and third <= 1.0 + 1e-9
    quicker = steepest(layers_of(SEED, {"rpc_sheet_blend": 10.0}))
    assert 1.5 < quicker[0] < 2.0 and 3.5 < quicker[1] < 4.0
    jumping = steepest(layers_of(SEED, {"rpc_sheet_blend": 0.0}))
    assert min(jumping[:2]) > 1000.0

    # the same along a line in the retina, from the thin layer temporal of the disc into
    # its superior bundle: no step between places 12 um apart
    disc = np.asarray(the_eye.anat["disc"])
    share = np.arange(0.0, 1.0, 0.004)
    x = disc[0] - 2.8 + 2.4 * share
    y = disc[1] - 0.2 + 1.8 * share
    nfl = the_eye.thickness(x, y)["nfl"] / UM
    assert nfl.min() < 57.0 and nfl.max() > 130.0
    for sheet in range(3):
        steps = np.abs(np.diff(the_eye.bed_depth(0, x, y, sheet))) / UM
        assert steps.max() < 2.0 * np.abs(np.diff(nfl)).max()
        assert steps.max() < 4.0


def test_a_drawn_vessel_lies_where_one_of_its_calibre_runs(the_eye: layers.Layers) -> None:
    """Off the nerve head a thin artery lies 3 um above and a thin vein 8 um below the
    border of the nerve fibre and the ganglion cell layer; a vessel of 60 um or more
    rides in the nerve fibre layer under the inner limiting membrane; one between is
    between. No vessel has less than 6 um of tissue over its wall."""
    x, y = places_of(the_eye, 6000)
    disc, disc_radius = np.asarray(the_eye.anat["disc"]), the_eye.anat["disc_radius"]
    outside = np.hypot(x - disc[0], y - disc[1]) - disc_radius
    nfl = the_eye.thickness(x, y)["nfl"]
    away = outside > 0.3
    for radius in (0.004, 0.006, 0.010):
        artery = the_eye.vessel_depth(x, y, radius, ARTERY)
        vein = the_eye.vessel_depth(x, y, radius, VEIN)
        covered = radius + 6 * UM
        np.testing.assert_allclose(
            artery[away], np.maximum(covered, nfl[away] - 3 * UM), atol=1e-15
        )
        np.testing.assert_allclose(
            vein[away], np.maximum(covered, nfl[away] + 8 * UM), atol=1e-15
        )
        # an artery lies above a vein wherever the layer is thick enough to hold both
        assert (artery <= vein).all() and (artery < vein)[away & (nfl > radius)].all()
    for radius in (0.030, 0.045, 0.060):
        riding = radius + 6 * UM + 0.3 * np.maximum(nfl - 2 * radius - 6 * UM, 0.0)
        for vessel_type in VESSEL_TYPES:
            np.testing.assert_allclose(
                the_eye.vessel_depth(x, y, radius, vessel_type), riding, atol=1e-15
            )
    # a lumen of 30 um is a quarter of the way from 20 to 60 um: smoothstep(0.25) of
    # the way from the border to riding
    radius, share = 0.015, 0.25 * 0.25 * (3.0 - 2.0 * 0.25)
    riding = radius + 6 * UM + 0.3 * np.maximum(nfl - 2 * radius - 6 * UM, 0.0)
    between = (1.0 - share) * (nfl - 3 * UM) + share * riding
    np.testing.assert_allclose(
        the_eye.vessel_depth(x, y, radius, ARTERY)[away],
        np.maximum(radius + 6 * UM, between)[away],
        atol=1e-15,
    )
    # on the nerve head every vessel rides
    on_the_head = outside < 0.0
    assert on_the_head.sum() > 300
    thin = 0.005
    riding = thin + 6 * UM + 0.3 * np.maximum(nfl - 2 * thin - 6 * UM, 0.0)
    for vessel_type in VESSEL_TYPES:
        np.testing.assert_allclose(
            the_eye.vessel_depth(x, y, thin, vessel_type)[on_the_head],
            riding[on_the_head],
            atol=1e-15,
        )
    # radii and types of their own for every place
    radii = np.linspace(0.003, 0.08, len(x))
    types = np.where(np.arange(len(x)) % 2 == 0, ARTERY, VEIN)
    mixed = the_eye.vessel_depth(x, y, radii, types)
    assert (mixed >= radii + 6 * UM - 1e-15).all()
    for k in (0, 1, 500, 2001, 5999):
        assert mixed[k] == the_eye.vessel_depth(x[k], y[k], radii[k], int(types[k]))


def test_a_thin_vessel_keeps_its_depth_across_the_edge_of_the_disc() -> None:
    """A vessel of 12 um rides on the nerve head and sinks to its border over 0.3 mm
    outside the disc: along straight lines through the edge of the disc its depth
    changes by less than 20 um between places 12 um apart. Were it to ride up to the
    edge and lie at its border from there, it would step by 70 um and more. The centre
    of the disc, where the bundles of the model meet and the layer has no one
    thickness, is left out."""
    step = 0.012
    for seed in (SEED, 3, 5, 57, 2001):
        model = layers_of(seed)
        stepping = layers_of(seed, {"large_from_disc": 0.0})
        disc, disc_radius = np.asarray(model.anat["disc"]), model.anat["disc_radius"]
        rng = np.random.default_rng(seed)
        largest, largest_stepping = 0.0, 0.0
        for _ in range(200):
            through = disc + disc_radius * np.array(
                [np.cos(a := rng.uniform(0, 2 * np.pi)), np.sin(a)]
            )
            heading = rng.uniform(0, 2 * np.pi)
            along = np.arange(-0.6, 0.6, step)
            x = through[0] + along * math.cos(heading)
            y = through[1] + along * math.sin(heading)
            disc_radii = np.hypot(x - disc[0], y - disc[1]) / disc_radius
            off_the_centre = (disc_radii[:-1] > 0.3) & (disc_radii[1:] > 0.3)
            for vessel_type in VESSEL_TYPES:
                steps = np.abs(np.diff(model.vessel_depth(x, y, 0.006, vessel_type)))
                largest = max(largest, steps[off_the_centre].max() / UM)
                steps = np.abs(np.diff(stepping.vessel_depth(x, y, 0.006, vessel_type)))
                largest_stepping = max(largest_stepping, steps[off_the_centre].max() / UM)
        assert largest < 20.0, f"seed {seed}"
        assert largest_stepping > 60.0, f"seed {seed}"


# ------------------------------------------------------------------------- the last digit
@whatever_numpy_reports
def what_growth_reads(
    model: layers.Layers,
    x: np.ndarray,
    y: np.ndarray,
    radius: np.ndarray,
    vessel: np.ndarray,
    in_another_order: bool = False,
) -> dict[str, np.ndarray]:
    """What the model says that is saved in a network or enters the growth of its beds,
    computed here of its thicknesses, surfaces, traits and parameters alone, operation
    for operation as it was computed when the pattern of the beds was measured: the
    depth of a drawn vessel, the depth of the superficial sheet, how far the two upper
    beds have left the single sheet, and of the three beds the fall, the fill-in and
    the length that is asked.

    ``in_another_order`` gives the same rules as they can be written as well: a
    thickness in um as the thickness over 1e-3 mm, what a wide vessel sinks by as the
    layer less the radius less the vessel with its cover, the fall of the intermediate
    bed as one exponential, and the two densities of an eye multiplied first.
    """
    p, traits = model.params, model.traits
    thickness, surfaces = model.thickness(x, y), model.boundaries(x, y)
    inner, nfl, gcl = model.inner(x, y), thickness["nfl"], thickness["gcl"]
    if in_another_order:
        inner_um, gcl_um, lumen_um = inner / 1e-3, gcl / 1e-3, 2.0 * radius / 1e-3
    else:
        inner_um, gcl_um, lumen_um = 1e3 * inner, 1e3 * gcl, 2e3 * radius
    slope_ends, slope_ended = p["foveal_reach"]
    far = smoothstep((np.hypot(x, y) - slope_ends) / (slope_ended - slope_ends))
    said = {}

    cover = 1e-3 * p["cover"]
    above, below = p["boundary_offset"]
    at_border = surfaces["z_nfl_gcl"] + 1e-3 * np.where(vessel == ARTERY, above, below)
    room = nfl - radius - (radius + cover) if in_another_order else nfl - 2 * radius - cover
    riding = radius + cover + p["ride"] * np.clip(room, 0.0, None)
    wide_from, wide_over = p["large"]
    wide = smoothstep((lumen_um - wide_from) / wide_over)
    disc, disc_radius = np.asarray(model.anat["disc"]), model.anat["disc_radius"]
    from_rim = np.hypot(x - disc[0], y - disc[1]) - disc_radius
    if p["large_from_disc"] > 0.0:
        rides = np.maximum(wide, 1.0 - smoothstep(from_rim / p["large_from_disc"]))
    else:
        rides = np.where(from_rim < 0.0, 1.0, wide)
    said["vessel depth"] = np.maximum(
        radius + cover, (1 - rides) * at_border + rides * riding
    )

    thin, deeper, from_um, over_um, spread, least_level, most_level = p["svp_level"]
    usual = thin + deeper * smoothstep((gcl_um - from_um) / over_um)
    level = np.clip(usual + spread * model.depth_noise(1, x, y), least_level, most_level)
    own = surfaces["z_nfl_gcl"] + level * gcl
    one_sheet = 0.5 * (surfaces["z_ipl_inl"] + surfaces["z_inl_opl"])
    begins, over = p["icp_blend"]
    left = np.maximum(smoothstep((inner_um - traits["t_crit"]) / p["svp_blend"]), far)
    said["blend 1"] = left
    said["blend 2"] = np.maximum(
        smoothstep((inner_um - traits["t_crit"] - begins) / over), far
    )
    said["sheet depth"] = (1 - left) * one_sheet + left * own

    for bed, name in ((1, "svp"), (2, "icp"), (3, "dcp")):
        least, span, start = p[f"rise_{name}"]
        share = least + (1.0 - least) * smoothstep(
            (inner_um - traits["t_crit"] - start) / span
        )
        filled = share + (1.0 - share) * far
        if bed == 2:
            temporal, nasal, superior, inferior = p["icp_axes"]
            scale, steepness = p["icp_fade"]
            e = np.hypot(
                x / np.where(x < 0, temporal, nasal), y / np.where(y > 0, superior, inferior)
            )
            if in_another_order:
                fall = np.exp(-((e / scale) ** steepness))
            else:
                fall = np.sqrt(np.exp(-2.0 * (e / scale) ** steepness))
        else:
            table = p[f"{name}_fall"]
            fall = np.interp(np.hypot(x, y), table[:6], table[6:])
        plateau, power = p[f"length_{name}"], p["rise_power"][bed - 1]
        density, of_bed = traits["density"], traits[f"density_bed_{bed}"]
        if in_another_order:
            length = density * of_bed * plateau * fall * filled**power
        else:
            length = plateau * density * of_bed * fall * filled**power
        said[f"fall {bed}"], said[f"filled {bed}"], said[f"length {bed}"] = (
            fall,
            filled,
            length,
        )
    return said


def test_what_growth_reads_is_computed_in_the_order_in_which_the_beds_were_measured() -> None:
    """Growth turns a last digit of what it reads into another course of a few
    capillaries, and a depth is saved as it is computed. So the depth of a drawn
    vessel, the depth of the superficial sheet, the blends of the two upper beds and
    the fall, the fill-in and the length of the three beds are the numbers of one
    order of operations, to the last bit, at six thousand places of each of three
    eyes: the order in which they were computed when the pattern of the beds was
    measured. The same rules written in another order agree with them to twelve
    digits and are other numbers at some of the places, which is what this test would
    not let pass."""
    differ_by_the_order = {
        "vessel depth",
        "sheet depth",
        "blend 1",
        "blend 2",
        "fall 2",
        *(f"filled {bed}" for bed in (1, 2, 3)),
        *(f"length {bed}" for bed in (1, 2, 3)),
    }
    for seed in (SEED, 3, 2**63):
        model = layers_of(seed)
        x, y = places_of(model, 6000)
        rng = np.random.default_rng(seed % 2**32)
        radius = rng.uniform(0.003, 0.08, len(x))
        vessel = np.where(rng.random(len(x)) < 0.5, ARTERY, VEIN)

        asked = {
            "vessel depth": model.vessel_depth(x, y, radius, vessel),
            "sheet depth": model.bed_depth(1, x, y),
            "blend 1": model.blend(1, x, y),
            "blend 2": model.blend(2, x, y),
        }
        for bed in (1, 2, 3):
            asked[f"fall {bed}"] = model.fall(bed, x, y)
            asked[f"filled {bed}"] = model.filled(bed, x, y)
            asked[f"length {bed}"] = model.bed_length(bed, x, y)

        measured = what_growth_reads(model, x, y, radius, vessel)
        another = what_growth_reads(model, x, y, radius, vessel, in_another_order=True)
        assert set(asked) == set(measured)
        for name, ours in asked.items():
            assert np.array_equal(ours, measured[name]), f"{name}, seed {seed}"
            np.testing.assert_allclose(ours, another[name], rtol=1e-12, atol=1e-15)
            other_digits = int((ours != another[name]).sum())
            if name in differ_by_the_order:
                assert other_digits >= 5, f"{name}, seed {seed}"
            else:
                assert other_digits == 0, f"{name}, seed {seed}"
        # the places hold what the rules tell apart: the foveal slope, where a bed is
        # filling in and leaving the single sheet, vessels that ride and vessels that
        # do not, and the 0.3 mm outside the rim of the disc
        assert ((asked["filled 1"] > 0.3) & (asked["filled 1"] < 1.0)).sum() > 100
        assert ((asked["blend 2"] > 0.0) & (asked["blend 2"] < 1.0)).sum() > 50
        disc, disc_radius = np.asarray(model.anat["disc"]), model.anat["disc_radius"]
        from_rim = np.hypot(x - disc[0], y - disc[1]) - disc_radius
        assert ((from_rim > 0.0) & (from_rim < 0.3)).sum() > 100

        # with a step at the rim of the disc in the place of those 0.3 mm, the depth of
        # a vessel is that of the measured pattern at every place
        stepping = layers_of(seed, {"large_from_disc": 0.0})
        stepped = what_growth_reads(stepping, x, y, radius, vessel)["vessel depth"]
        assert np.array_equal(stepping.vessel_depth(x, y, radius, vessel), stepped)
        differs = stepped != asked["vessel depth"]
        assert differs.sum() > 20 and (from_rim[differs] > 0.0).all()
        assert (from_rim[differs] < 0.3).all()


# ------------------------------------------------------------------------- the whole model
def test_the_layers_of_a_seed_are_the_layers_they_were(the_eye: layers.Layers) -> None:
    """The one test whose numbers are a property of this version of the model: the
    traits of one eye and its layers, zone and beds at seven places. A change that is
    not meant to alter the layers of an eye has to leave them; where they are meant to
    change, the numbers are measured again.

    Traits are compared to nine digits and lengths to a millionth of a micrometre: a
    normal quantile, an exponential or a cosine may differ in its last digit from one
    numerical library to another.
    """
    expected = THE_LAYERS_OF_THE_SEED
    changed = "the layers of this seed are no longer the layers that the model made"
    assert the_eye.traits == pytest.approx(expected["traits"], rel=1e-9), changed
    x, y = (np.array(coordinate) for coordinate in zip(*PLACES))
    thickness, surfaces = the_eye.thickness(x, y), the_eye.boundaries(x, y)
    for name, um in expected["thickness"].items():
        np.testing.assert_allclose(
            thickness[name] / UM, um, rtol=0, atol=1e-6, err_msg=changed
        )
    for name, um in expected["boundaries"].items():
        np.testing.assert_allclose(
            surfaces[name] / UM, um, rtol=0, atol=1e-6, err_msg=changed
        )
    for extra, radius in expected["zone_radius"].items():
        np.testing.assert_allclose(
            the_eye.zone_radius(np.array(DIRECTIONS), extra), radius, rtol=0, atol=1e-9
        )
    np.testing.assert_allclose(
        the_eye.zone_outline()[list(OUTLINE_POINTS)], expected["outline"], rtol=0, atol=1e-9
    )
    for bed in range(4):
        np.testing.assert_allclose(
            the_eye.bed_length(bed, x, y), expected["bed_length"][bed], rtol=0, atol=1e-6
        )
        assert tuple(the_eye.bed_present(bed, x, y)) == expected["bed_present"][bed], changed
    for sheet in range(3):
        np.testing.assert_allclose(
            the_eye.bed_depth(0, x, y, sheet) / UM,
            expected["sheet_depth"][sheet],
            rtol=0,
            atol=1e-6,
        )
    sheets = sum(the_eye.bed_present(0, x, y, sheet).astype(int) for sheet in range(3))
    assert tuple(sheets) == expected["sheets_present"], changed
    for bed in (1, 2, 3):
        np.testing.assert_allclose(
            the_eye.bed_depth(bed, x, y) / UM,
            expected["bed_depth"][bed - 1],
            rtol=0,
            atol=1e-6,
        )
    for (radius, vessel_type), um in expected["vessel_depth"].items():
        np.testing.assert_allclose(
            the_eye.vessel_depth(x, y, radius, vessel_type) / UM, um, rtol=0, atol=1e-6
        )
    np.testing.assert_allclose(
        the_eye.fibre_axis(x, y), expected["fibre_axis"], rtol=0, atol=1e-9
    )


def test_the_beds_that_are_asked_for_change_no_layer(the_eye: layers.Layers) -> None:
    """The plateaus of the beds, their fill-in with its powers and the blend of the
    intermediate bed are what growth is asked for, and no layer reads them: with the
    values that these entries had for an earlier design of the beds, every thickness
    and every boundary at a thousand places, the lines about the fovea, the bed of the
    nerve fibre layer and the depth of a drawn vessel are the same to the last bit. What
    differs is the length of the three beds, where the intermediate bed begins and how
    deep it lies on the slope; and with those earlier values the model gives the
    lengths and the depths that it gave then, to the digits that were written down."""
    earlier = layers_of(SEED, THE_BEDS_OF_AN_EARLIER_DESIGN)
    assert set(THE_BEDS_OF_AN_EARLIER_DESIGN) < set(layers.LAYER_PARAMS)
    for name, value in THE_BEDS_OF_AN_EARLIER_DESIGN.items():
        assert the_eye.params[name] != value, name
    assert earlier.traits == the_eye.traits
    # a thousand places on a grid whose coordinates are whole sixteenths of a mm, the
    # fovea and the nerve head among them
    columns, rows = np.meshgrid(np.arange(40), np.arange(25))
    x, y = -8.75 + 0.4375 * columns.ravel(), -5.25 + 0.4375 * rows.ravel()
    assert len(x) == 1000 and (np.hypot(x, y) == 0.0).sum() == 1
    disc = np.asarray(the_eye.anat["disc"])
    assert (np.hypot(x - disc[0], y - disc[1]) < the_eye.anat["disc_radius"]).sum() >= 10
    for ask in (the_eye.thickness, the_eye.boundaries):
        now, before = ask(x, y), getattr(earlier, ask.__name__)(x, y)
        for name in now:
            assert now[name].tobytes() == before[name].tobytes(), name
    theta = 2.0 * np.pi * np.arange(720) / 720
    unchanged = {
        "inner": lambda model: model.inner(x, y),
        "fibre_axis": lambda model: model.fibre_axis(x, y),
        "zone_radius": lambda model: model.zone_radius(theta),
        "the line of 2 um": lambda model: model.zone_radius(theta, 2.0),
        "the line of 32 um": lambda model: model.zone_radius(theta, 32.0),
        "zone_outline": lambda model: model.zone_outline(720),
        "the outline as an edge": lambda model: model.inner_edge(),
        "the edge of the deep bed": lambda model: model.inner_edge(32.0, 0.042),
        "single_sheet": lambda model: model.single_sheet(x, y),
        "ring_noise": lambda model: model.ring_noise(x, y),
        "the nerve fibre bed": lambda model: model.bed_length(0, x, y),
        "its sheets": lambda model: model.bed_depth(0, x, y, 2),
        "where it is": lambda model: model.bed_present(0, x, y),
        "the superficial bed": lambda model: model.bed_present(1, x, y),
        "the deep bed": lambda model: model.bed_present(3, x, y),
        "depth of bed 1": lambda model: model.bed_depth(1, x, y),
        "depth of bed 3": lambda model: model.bed_depth(3, x, y),
        "blend of bed 1": lambda model: model.blend(1, x, y),
        "falls": lambda model: np.stack([model.fall(bed, x, y) for bed in (1, 2, 3)]),
        "vessel_depth": lambda model: model.vessel_depth(x, y, 0.012, ARTERY),
    }
    for name, ask in unchanged.items():
        assert ask(the_eye).tobytes() == ask(earlier).tobytes(), name
    # on the slope, where the inner retina is 10 um thicker than at the edge of the zone
    slope = the_eye.zone_radius(theta, 10.0)
    slope_x, slope_y = slope * np.cos(theta), slope * np.sin(theta)
    changed = {
        "length of bed 1": lambda model: model.bed_length(1, x, y),
        "length of bed 2": lambda model: model.bed_length(2, x, y),
        "length of bed 3": lambda model: model.bed_length(3, x, y),
        "fill-in": lambda model: model.filled(1, slope_x, slope_y),
        "depth of bed 2": lambda model: model.bed_depth(2, slope_x, slope_y),
        "blend of bed 2": lambda model: model.blend(2, slope_x, slope_y),
    }
    for name, ask in changed.items():
        assert ask(the_eye).tobytes() != ask(earlier).tobytes(), name
    assert the_eye.bed_present(2, slope_x, slope_y).all()
    assert not earlier.bed_present(2, slope_x, slope_y).any()

    x, y = (np.array(coordinate) for coordinate in zip(*PLACES))
    for bed in (1, 2, 3):
        np.testing.assert_allclose(
            earlier.bed_length(bed, x, y),
            AS_AN_EARLIER_DESIGN_HAD_THEM["bed_length"][bed - 1],
            rtol=0,
            atol=1e-6,
        )
    np.testing.assert_allclose(
        earlier.bed_depth(2, x, y) / UM,
        AS_AN_EARLIER_DESIGN_HAD_THEM["bed_depth_2"],
        rtol=0,
        atol=1e-6,
    )
    assert tuple(earlier.bed_present(2, x, y)) == THE_LAYERS_OF_THE_SEED["bed_present"][2]


def test_a_place_has_its_layers_whatever_array_it_is_asked_in(the_eye: layers.Layers) -> None:
    """Places may be single numbers or arrays of any shape that broadcast together; the
    answer has their shape, and a place gets the same numbers alone as among others."""
    x, y = places_of(the_eye, 240)
    grid_x, grid_y = x.reshape(12, 20), y.reshape(12, 20)
    questions = {
        "thickness": lambda a, b: the_eye.thickness(a, b)["gcl"],
        "boundaries": lambda a, b: the_eye.boundaries(a, b)["z_rpe"],
        "inner": the_eye.inner,
        "fibre_axis": the_eye.fibre_axis,
        "bed_present": lambda a, b: the_eye.bed_present(2, a, b),
        "sheet_present": lambda a, b: the_eye.bed_present(0, a, b, 1),
        "bed_length": lambda a, b: the_eye.bed_length(1, a, b),
        "bed_depth": lambda a, b: the_eye.bed_depth(1, a, b),
        "sheet_depth": lambda a, b: the_eye.bed_depth(0, a, b, 2),
        "vessel_depth": lambda a, b: the_eye.vessel_depth(a, b, 0.02, VEIN),
        "ring_noise": the_eye.ring_noise,
        "depth_noise": lambda a, b: the_eye.depth_noise(2, a, b),
        "single_sheet": the_eye.single_sheet,
        "blend": lambda a, b: the_eye.blend(1, a, b),
        "fall": lambda a, b: the_eye.fall(2, a, b),
        "filled": lambda a, b: the_eye.filled(3, a, b),
    }
    for name, ask in questions.items():
        flat = ask(x, y)
        assert flat.shape == (240,), name
        shaped = ask(grid_x, grid_y)
        assert shaped.shape == (12, 20), name
        np.testing.assert_allclose(shaped.ravel(), flat, rtol=0, atol=1e-12, err_msg=name)
        assert ask(x[:12, None], y[None, :20]).shape == (12, 20), name
        for k in (0, 7, 100, 239):
            single = ask(float(x[k]), float(y[k]))
            assert np.shape(single) == (), name
            assert single == pytest.approx(flat[k], rel=0, abs=1e-12), name
        assert ask(list(x[:5]), list(y[:5])).shape == (5,), name
    assert the_eye.zone_radius(0.3).shape == ()
    assert the_eye.zone_radius([0.3, 0.4], 20).shape == (2,)
    assert the_eye.zone_radius(np.zeros((2, 3))).shape == (2, 3)


def test_the_layers_do_not_depend_on_how_numpy_reports_errors(the_eye: layers.Layers) -> None:
    """Vivarium makes numpy raise where an exponential is too small for a number. The
    layers mean zero there, far from the fovea and from the disc as anywhere."""
    x, y = places_of(the_eye, 3000)
    x, y = (
        np.r_[x, 0.0, the_eye.anat["disc"][0], 40.0, -300.0],
        np.r_[y, 0.0, the_eye.anat["disc"][1], 40.0, 0.0],
    )

    def everything(model: layers.Layers) -> list[np.ndarray]:
        answers = [*model.thickness(x, y).values(), *model.boundaries(x, y).values()]
        answers += [model.inner(x, y), model.fibre_axis(x, y), model.zone_outline(180)]
        answers += [model.zone_radius(np.arange(7.0), extra) for extra in (0.0, 20.0)]
        answers += [model.inner_edge(), model.inner_edge(2.0, 0.040)]
        answers += [model.ring_noise(x, y), model.single_sheet(x, y)]
        for bed in range(4):
            answers += [model.bed_present(bed, x, y), model.bed_length(bed, x, y)]
            answers += [model.bed_depth(bed, x, y)]
        for bed in (1, 2, 3):
            answers += [model.fall(bed, x, y), model.filled(bed, x, y)]
            answers += [model.blend(bed, x, y), model.depth_noise(bed, x, y)]
        answers += [model.bed_depth(0, x, y, 2), model.vessel_depth(x, y, 0.03, VEIN)]
        return answers

    ordinary = everything(the_eye)
    with np.errstate(all="raise"):
        strict = everything(layers_of(SEED))
    for one, other in zip(ordinary, strict, strict=True):
        np.testing.assert_array_equal(one, other)
        assert np.isfinite(one).all()


def test_the_description_of_a_model_tells_it_from_every_other(the_eye: layers.Layers) -> None:
    """Two models with the same description are the same model; the description holds
    plain values only, which a description file gives back as they were."""
    described = the_eye.describe()
    assert described == layers_of(SEED).describe()
    assert json.loads(json.dumps(described, allow_nan=False)) == described
    assert described["model"] == "vivarium_eye_vessels.retina.layers.Layers"
    assert described["seed"] == SEED and described["traits"] == the_eye.traits
    assert described["engine"] == {"faz_radius": 0.42, "faz_radius_sd": 0.12}
    assert set(described["parameters"]) == set(layers.LAYER_PARAMS)
    assert described["parameters"]["t_crit"] == [67.0, 9.0]
    assert len(described["planned_zone_mm"]) == 24
    interchange_ready = {**described, "seed": 10**30}
    assert json.loads(json.dumps(interchange_ready)) == interchange_ready

    class Changed(layers.Layers):
        pass

    anatomy, engine = plexus.eye_anatomy(SEED), plexus.parameters()
    moved = {**anatomy, "disc": anatomy["disc"] + 0.01}
    others = (
        layers_of(SEED + 1),
        layers_of(SEED, {"zone_cap": 0.9}),
        layers_of(SEED, {"rise_dcp": (0.4, 40.0, 33.0)}),
        layers_of(SEED, engine={"faz_radius": 0.43}),
        layers_of(SEED, engine={"faz_lobes": 0.08}),
        layers.Layers(SEED, moved, engine, any_anatomy=True),
        Changed(SEED, anatomy, engine),
    )
    for other in others:
        assert other.describe() != described
    # what is described is what the model reads: a parameter of the engine that only
    # the tissue feels leaves the layers, and their description, as they are
    assert layers_of(SEED, engine=COARSE_PLEXUS).describe() == described
    # the description is the caller's
    described["traits"]["t_crit"] = 0.0
    described["parameters"]["t_crit"][0] = 0.0
    assert the_eye.describe() == layers_of(SEED).describe()


def test_a_region_without_a_bed_is_asked_for_with_a_subclass(the_eye: layers.Layers) -> None:
    """A model that takes the deep bed away from a disc of 0.3 mm has no deep bed
    there, the deep bed everywhere else, and every other bed and layer as before; and
    it says that it is another model."""

    class WithoutDeepBed(layers.Layers):
        centre, radius = (-2.0, 1.0), 0.3

        def bed_present(
            self, bed: int, x: np.ndarray | float, y: np.ndarray | float, sheet: int = 0
        ) -> np.ndarray:
            present = super().bed_present(bed, x, y, sheet)
            if bed != 3:
                return present
            return present & (np.hypot(x - self.centre[0], y - self.centre[1]) > self.radius)

    holed = WithoutDeepBed(SEED, plexus.eye_anatomy(SEED), plexus.parameters())
    rng = np.random.default_rng(8)
    x, y = -2.0 + rng.uniform(-1.0, 1.0, 4000), 1.0 + rng.uniform(-1.0, 1.0, 4000)
    in_the_hole = np.hypot(x + 2.0, y - 1.0) <= 0.3
    assert in_the_hole.sum() > 100
    np.testing.assert_array_equal(holed.bed_present(3, x, y), ~in_the_hole)
    assert the_eye.bed_present(3, x, y).all()
    for bed in (0, 1, 2):
        np.testing.assert_array_equal(
            holed.bed_present(bed, x, y), the_eye.bed_present(bed, x, y)
        )
    for bed in range(4):
        np.testing.assert_array_equal(
            holed.bed_length(bed, x, y), the_eye.bed_length(bed, x, y)
        )
        np.testing.assert_array_equal(
            holed.bed_depth(bed, x, y), the_eye.bed_depth(bed, x, y)
        )
    assert holed.describe() != the_eye.describe()
    assert holed.describe()["model"].endswith("WithoutDeepBed")
    assert {**holed.describe(), "model": ""} == {**the_eye.describe(), "model": ""}


def test_the_layer_model_stands_on_the_engine_and_the_tissue_alone() -> None:
    """Of the package the module reads the interface of the engine and the hashes of
    the tissue; it makes no random generator and needs no simulation framework."""
    source = Path(layers.__file__).read_text()
    tree = ast.parse(source)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("vivarium"):
            imported |= {(node.module, alias.name) for alias in node.names}
        elif isinstance(node, ast.Import):
            assert not any(alias.name.startswith("vivarium") for alias in node.names)
    package = "vivarium_eye_vessels.retina"
    assert imported == {
        (package, name)
        for name in (
            "ARTERY",
            "VEIN",
            "check_lengths",
            "plexus",
            "tissue",
            "whatever_numpy_reports",
        )
    }
    names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}
    # of the engine: its public functions and nothing that begins with an underscore
    of_the_engine = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "plexus"
    }
    assert of_the_engine == {"avascular_zone_radius", "eye_anatomy", "parameters"}

    script = (
        "import sys;"
        "from vivarium_eye_vessels.retina import layers;"
        "loaded = [name for name in sys.modules if name.startswith('vivarium')];"
        "assert 'vivarium' not in sys.modules, 'the layer model imported vivarium';"
        "assert not any(name.endswith(('interchange', 'hemo', 'geometry')) for name in loaded), loaded"
    )
    subprocess.run([sys.executable, "-c", script], check=True)
