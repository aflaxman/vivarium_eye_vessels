"""The presets of the OCTA instrument: devices as numbers, each number with the place it
comes from.

The numbers of the eight presets are written down a second time. Those of six stand one
row per number and one column per preset, in the order in which the instrument uses them
(pattern, lumen and flow, beam and law, speckle and looks, tails, slabs, noise, motion,
display): those of three presets here, as the table ``SPECIFIED``, and those of the
three presets that carry a notice of their own in a table beside the tests of that
notice (``octa_presets_noncommercial``), with the same rows. The seventh,
``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with twenty forms
that the first six have off: ``MATCHED`` holds what it has in the place of ``plex_3mm``. The
eighth, ``plex_3mm_export``, is the seventh with the numbers of its look fitted on scans as the
device exports them, with nine of those forms off and with five on that the seventh has off:
``EXPORTED`` holds its numbers.
A change of a preset is then a change of two places, and a slip in one of them fails a
test. How large a number of ``MATCHED`` is, no test asks: a number that is set anew there
and in the module leaves the others as they are, and the rules that such a number acts
by are held on presets that the tests make. Numbers that follow from those of a preset
and that the description of the instrument quotes (pitches, borders, the flow response,
the plateau gain) are computed from the presets and held against the quoted values. Where
a test holds one of the three presets under the notice to a number, the number is that of
the table beside the tests of the notice.

No preset is fitted but the eighth. The tests hold the start values, and that the evidence of
every number says what kind of number it is, on which pictures or in which experiment it was
found, and that it is a start value where a fit is to set it.

A preset also says which of two rules it holds where the evidence has not decided
between them: its forms. Every preset holds the form with which its numbers were set,
and the tests hold that, what the other forms compute (the law of a look that is the
mean of Weibull variates), and what a preset must not be taken to claim. What the
thirty-six forms compute that are off in six of the presets is held by files of their own
(``tests/test_octa_forms.py``, ``tests/test_octa_forms_exports.py`` and
``tests/test_octa_sharpness.py``).
"""

import ast
import copy
import dataclasses
import hashlib
import json
import math
import os
import pickle
import re
import subprocess
import sys
import typing
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import octa_presets_noncommercial as under_notice
import pytest
from octa_helpers import A_SHARPNESS, REPOSITORY, SOURCE
from octa_presets_noncommercial import (
    RECORD_OF_THE_TRITON_SET,
    SET_OF_THE_TRITONS,
    TERMS_OF_THE_TRITON_SET,
)
from scipy.optimize import brentq
from scipy.special import gamma, ndtri

from vivarium_eye_vessels.octa import presets, surfaces
from vivarium_eye_vessels.octa.presets import (
    EVIDENCE,
    FORMS,
    LOOK_LAWS,
    LOOKS_RULES,
    NONCOMMERCIAL,
    NOT_CLAIMED,
    OFF_BY_DEFAULT,
    PRESETS,
    Display,
    Gaps,
    Motion,
    Noise,
    Preset,
    Sharpness,
    SlabRule,
    Uneven,
    Veil,
    digest,
    looks_gain,
    overlap_b,
    plateau_gain,
    preset,
    rests_on_all_scans,
    speckle_of_slab,
)
from vivarium_eye_vessels.vnv import octa_measures

NAMES = [
    "angiovue_3mm",
    "angiovue_6mm_hd",
    "triton_3mm",
    "triton_6mm",
    "plex_3mm",
    "plex_6mm",
    "plex_3mm_matched",
    "plex_3mm_export",
]
# The six presets of the tables, and the two that were made for the vessels with side trees.
OF_THE_TABLES = NAMES[:6]
THE_MATCHED, THE_EXPORT = OF_SIDE_TREES = NAMES[6:]
DEVICES = {
    "angiovue_3mm": "optovue_rtvue_xr",
    "angiovue_6mm_hd": "optovue_rtvue_xr",
    "triton_3mm": "topcon_triton",
    "triton_6mm": "topcon_triton",
    "plex_3mm": "zeiss_plex_elite",
    "plex_6mm": "zeiss_plex_elite",
    "plex_3mm_matched": "zeiss_plex_elite",
    "plex_3mm_export": "zeiss_plex_elite",
}
RECORDS = (SlabRule, Noise, Motion, Display, Gaps, Uneven, Veil, Sharpness)
# Those of them that a preset may have or not have: each is a form.
RECORDS_OF_A_FORM = ("gaps", "uneven", "veil", "sharpness")
SURFACE_NAMES = (
    "ILM",
    "NFL_GCL",
    "GCL_IPL",
    "IPL_INL",
    "INL_OPL",
    "OPL_ONL",
    "HFL_ONL",
    "ELM",
    "EZ",
    "RPE",
    "BM",
    "ZEISS_OPL",
    "ZEISS_IPL",
)
ROSE_DOI = "doi:10.5281/zenodo.12775880"

# The numbers of three of the presets, in the columns angiovue_6mm_hd, plex_3mm and
# plex_6mm; those of the three others stand beside the tests of their notice. A pair is
# written a,b and the bound of a slab as a surface with its offset in um. "-" stands
# where a preset has no such number: a slab that it does not have, or a number that it
# does not read.
COLUMNS = ("angiovue_6mm_hd", "plex_3mm", "plex_6mm")
SPECIFIED = """
field_mm                    6          3          6
a_scans                     400        300        500
b_scans                     400        300        500
export_pixels               400        300        500
volumes                     2          1          1
repeats                     2          4          2
interscan_ms                5.0        3.5        3.5
scatter_inset_um            0          0          0
flow_alpha_per_ms           2.0        2.0        2.0
flow_v_ref                  1.3        1.3        1.3
flow_coupling               0          1          1
beam_fwhm_um                8.6        8.6        8.6
scan_duty                   0.85       0.85       0.85
overlap_b                   0.41       0.55       0.33
speckle_cv                  0.45       0.30       0.30
speckle_corr                0.15       0.5        0.1
speckle_depth_um            0          0          0
look_law                    lognormal  lognormal  lognormal
speckle_pairs               1          3          1
looks_max                   12         8          8
looks_rule                  plus_one   plus_one   plus_one
tail_weight                 0.61       0.61       0.61
tail_by_calibre_um          0          0          0
removal_residue             0.55       0.26       0.26
smooth_px                   0.5        0.58       0.42
slabs.superficial.top       ILM        ILM        ILM
slabs.superficial.bottom    IPL_INL-9  ZEISS_IPL  ZEISS_IPL
slabs.superficial.removal   no         no         no
slabs.superficial.gain      1.0        1.0        1.0
slabs.deep.top              IPL_INL-9  ZEISS_IPL  ZEISS_IPL
slabs.deep.bottom           OPL_ONL+9  ZEISS_OPL  ZEISS_OPL
slabs.deep.removal          no         yes        yes
slabs.deep.gain             1.25       1.0        1.0
slabs.all.top               ILM        ILM        ILM
slabs.all.bottom            OPL_ONL+9  ZEISS_OPL  ZEISS_OPL
slabs.all.removal           no         no         no
slabs.all.gain              1.05       1.0        1.0
slabs.retina.top            -          ILM        ILM
slabs.retina.bottom         -          RPE        RPE
slabs.retina.removal        -          no         no
slabs.retina.gain           -          1.0        1.0
noise.0.top                 ILM        ILM        ILM
noise.0.bottom              IPL_INL-9  ZEISS_IPL  ZEISS_IPL
noise.0.family              laplace    normal     normal
noise.0.scale               0.0422     0.0549     0.124
noise.0.offset              0          0.1333     0.2878
noise.0.cells_min           1.19       1          1
noise.0.cells_per_um        0.053      0          0
noise.0.corr_fast_px        0.75       0.85       0.4
noise.0.corr_slow_px        0.75       0.6        0.3
noise.0.scale_per_um        0          0          0
noise.1.top                 IPL_INL-9  ZEISS_IPL  ZEISS_IPL
noise.1.bottom              OPL_ONL+9  ZEISS_OPL  ZEISS_OPL
noise.1.family              laplace    normal     normal
noise.1.scale               0.0571     0.0413     0.0902
noise.1.offset              0          0.0776     0.2016
noise.1.cells_min           4.32       1          1
noise.1.cells_per_um        0.038      0          0
noise.1.corr_fast_px        0.7        0.7        0.4
noise.1.corr_slow_px        0.7        0.5        0.3
noise.1.scale_per_um        0          0          0
motion.event_rate           0.45       0.95       0.9
motion.strip_rate           0.11,0.20  0,0        0,0
motion.bright_share         0.5        0          0
motion.dark_share           0.05       0          0
motion.bright_strength      0.3,0.9    -          -
motion.dark_gain            0.6,0.9    -          -
motion.offset_um            30         30         30
motion.hold_lines           2,11       2,11       2,11
motion.raise_share          0          0          0
motion.raise_mean           0          0          0
motion.blink_lines          3,12       3,12       3,12
display.black               0          0          0.045
display.white               1.36       1.08       1.55
display.white_percentile    none       none       none
display.white_grey          -          -          -
display.gamma               1          1          1
display.levels              84         256        256
display.jpeg_quality        none       none       none
display.local_background    0,0        0.35,60    0,0
display.row_offset_removal  0          0.65       0.9
display_gain_sd             0.034      0.063      0.063
"""
NOT_GIVEN = object()
# What plex_3mm_matched has in the place of a number of plex_3mm, and the twenty forms that
# it has on: every other number of it is that of plex_3mm.
MATCHED: Dict[str, Any] = {
    "beam_fwhm_um": 12.3,
    "overlap_b": 0.7,
    "speckle_cv": 0.395,
    "speckle_corr": 0.7,
    "looks_max": 12.0,
    "tail_by_calibre_um": 92.3,
    "removal_residue": 0.0,
    "removal_loss": 0.683,
    "removal_near": (0.0952, 94.8),
    "removal_noise": (0.1, 3.16),
    "removal_background": (0.831, 11.7),
    "foot_grey": (0.0095, 90.0),
    "noise_beside_flow": (3.17, 37.4),
    "speckle_rule": "beam",
    "speckle_below": 1.38,
    "removal_haze": (0.0272, 40.1),
    "uneven.capillaries": (0.1, 2.3),
    "uneven.venules": (0.3, 1.5),
    "uneven.along_um": 130.0,
    "uneven.patches": (0.55, 300.0),
    "veil.level": 0.035,
    "veil.patches_um": 350.0,
    "veil.begins": 0.35,
    "veil.reach_um": 200.0,
    "veil.lumen": 0.28,
    "veil.grain": 0.6,
    "smooth_px": 0.571,
    "slabs.superficial.bottom": ("ZEISS_IPL", -16.0),
    "slabs.deep.top": ("ZEISS_IPL", -16.0),
    "slabs.deep.gain": 2.6,
    "noise.0.bottom": ("ZEISS_IPL", -16.0),
    "noise.0.scale": 0.0153,
    "noise.0.offset": 0.0239,
    "noise.0.corr_fast_px": 0.757,
    "noise.0.corr_slow_px": 0.596,
    "noise.0.clusters": (0.03, 54.0),
    "noise.0.rows": 0.09,
    "noise.0.thin_power": 0.192,
    "noise.1.top": ("ZEISS_IPL", -16.0),
    "noise.1.scale": 0.0123,
    "noise.1.offset": 0.0174,
    "noise.1.corr_fast_px": 0.6,
    "noise.1.corr_slow_px": 0.42,
    "noise.1.clusters": (0.0272, 82.9),
    "noise.1.strokes_px": (0.764, 0.066),
    "noise.1.skew": 0.6,
    "motion.drift_um": 1.7,
    "motion.drift_even": 0.0,
    "motion.drift_back": 0.02,
    "display.black": 0.0034,
    "display.white": 0.292,
    "display.gamma": 0.644,
    "display.local_background": (0.711, 12.1),
    "display.row_offset_removal": 0.0,
    "display.background_most": 0.8,
    "display.background_wide": (0.095, 143.0),
    "gaps.looks": 0.4,
    "gaps.power": 1.63,
    "gaps.left": 0.0293,
    "gaps.soft": 0.6,
    "gaps.width_px": 0.965,
    "display_gain_sd": 0.377,
}
# What plex_3mm_export has in the place of a number of plex_3mm_matched, and the forms of that
# one that are off in it: every other number of it is that of plex_3mm_matched.
EXPORTED: Dict[str, Any] = {
    "beam_fwhm_um": 19.5,
    "overlap_b": 0.558,
    "look_law": "weibull",
    "speckle_cv": 0.285,
    "speckle_corr": 0.732,
    "speckle_rule": "beam",
    "speckle_below": 1.5,
    "speckle_even": (0.93, 0.0),
    "speckle_across": 0.35,
    "removal_loss": 0.62,
    "removal_power": 1.25,
    "removal_reach_um": 8.0,
    "removal_even": (0.54, 100.0),
    "removal_wide": (0.116, 65.6),
    "removal_grey": 0.0227,
    "removal_noise": (0.229, 2.42),
    "removal_noise_near": (0.0436, 87.4),
    "removal_background": (0.72, 20.2),
    "uneven.capillaries": (0.3, 1.0),
    "uneven.venules": (0.3, 1.0),
    "uneven.along_um": 100.0,
    "uneven.patches": (0.754, 600.0),
    "sharpness.share": 0.16,
    "sharpness.slow_rows": (0.062, 550.0),
    "sharpness.quick_rows": (0.04, 30.0),
    "sharpness.places": (0.045, 640.0),
    "sharpness.blur_um": (18.0, 28.0),
    "smooth_px": 0.59,
    "smooth_across": 0.8,
    "slabs.superficial.bottom": ("ZEISS_IPL", -23.0),
    "slabs.deep.top": ("ZEISS_IPL", -23.0),
    "slabs.deep.gain": 1.34,
    "noise.0.bottom": ("ZEISS_IPL", -23.0),
    "noise.0.scale": 0.023,
    "noise.0.offset": 0.117,
    "noise.0.corr_fast_px": 0.745,
    "noise.0.corr_slow_px": 0.597,
    "noise.0.skew": 0.223,
    "noise.1.top": ("ZEISS_IPL", -23.0),
    "noise.1.scale": 0.0171,
    "noise.1.offset": 0.0805,
    "noise.1.corr_fast_px": 0.74,
    "noise.1.corr_slow_px": 0.578,
    "noise.1.thin_power": 0.336,
    "noise.1.skew": 0.259,
    "motion.seam_rate": 12.0,
    "motion.seam_um": (3.0, 9.0),
    "motion.seam_again": 0.5,
    "display.black": 0.0676,
    "display.white": 0.668,
    "display.gamma": 1.0,
    "display.shoulder": 0.246,
    "display.local_background": (0.697, 21.3),
    "display.background_most": 0.829,
    "display.background_from": 0.111,
    "display.row_offset_removal": 0.825,
    "display.row_offset_over_um": 540.0,
    "display.row_offset_rule": "factor",
    "display.gain_rule": "white",
    "gaps.looks": 0.488,
    "gaps.power": 1.84,
    "gaps.left": 0.213,
    "gaps.soft": 0.642,
    "gaps.width_px": 0.81,
    "display_gain_sd": 0.12,
}
OFF_ON_EXPORTS = (
    "foot_grey",
    "noise_beside_flow",
    "removal_haze",
    "noise.0.clusters",
    "noise.0.rows",
    "noise.0.thin_power",
    "noise.1.clusters",
    "noise.1.strokes_px",
    *(place for place in MATCHED if place.startswith("veil.")),
    "display.background_wide",
)
# Of its numbers those that stand as the first of its two fits left them, those that stand as
# the first step of the second one left them, those that were read or chosen on single looks at
# the saved scans, or follow from such a number, and the forms that are off in plex_3mm_matched.
OF_THE_FIRST_FIT = ("gaps.power", "gaps.left", "gaps.soft", "gaps.width_px")
OF_THE_FIRST_STEP = ("overlap_b",)
CHOSEN_ON_EXPORTS = (
    "look_law",
    "speckle_rule",
    "speckle_even",
    "uneven.patches",
    "slabs.superficial.bottom",
    "slabs.deep.top",
    "noise.0.bottom",
    "noise.1.top",
    "display.row_offset_over_um",
    "display.gain_rule",
    "display_gain_sd",
)
OFF_IN_MATCHED = (
    "removal_grey",
    "speckle_even",
    "noise.0.skew",
    "noise.1.thin_power",
    "display.background_from",
    "display.row_offset_over_um",
    "display.gain_rule",
)
# The eleven forms that this preset alone has, by the places of their numbers, and the
# numbers of its last setting, which stand as start values.
OF_THIS_PRESET_ALONE = (
    "speckle_across",
    "removal_power",
    "removal_reach_um",
    "removal_even",
    "removal_wide",
    "removal_noise_near",
    *(place for place in EXPORTED if place.startswith("sharpness.")),
    "smooth_across",
    *(place for place in EXPORTED if place.startswith("motion.seam_")),
    "display.shoulder",
    "display.row_offset_rule",
)
OF_THE_LAST_SETTING = (
    *OF_THIS_PRESET_ALONE,
    "speckle_cv",
    "speckle_below",
    "removal_loss",
    "removal_grey",
    "removal_noise",
    "removal_background",
    "uneven.capillaries",
    "uneven.venules",
    "uneven.along_um",
    "smooth_px",
    "slabs.deep.gain",
    *(f"noise.{zone}.{number}" for zone in (0, 1) for number in ("scale", "offset")),
    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    "noise.1.thin_power",
    "noise.1.skew",
    "display.black",
    "display.white",
    "display.gamma",
)
# Of those of plex_3mm_matched the one number that is still of the search over bed and camera
# on pictures of the
# deep slab; those of a search over the camera of the deep slab alone, what the removal of
# projections takes from it and leaves there, its background, its noise and the soft grey about
# the feet of the venules; those that readers chose on deep pictures, or that go with them: the
# share of its signal that a small vessel gives, the grey ground in patches, and what of the
# camera was set with them; those of a search over the noise and the display of the superficial
# slab alone, but for two that a count set; the likeness of the speckle, which readers chose;
# the place at which the two slabs meet, and the bounds of the noise zones, which follow from
# it; and the three numbers of the drift. Every other one is a number of the search over bed
# and camera on pictures of the superficial slab.
OF_THE_REMOVAL = ("removal_loss",)
ITS_COPY = "removal_grey"
MORE_OF_THE_REMOVAL = ("removal_near", "removal_noise")
ITS_BACKGROUND = "removal_background"
AT_THE_FEET = "foot_grey"
BESIDE_FLOW = "noise_beside_flow"
ITS_SPECKLE = "speckle_below"
EVEN_OVER_WIDE = "speckle_even"
ITS_HAZE = "removal_haze"
OF_THE_GRAIN = ("noise.1.strokes_px",)
OF_THE_SHARES = tuple(place for place in MATCHED if place.startswith("uneven."))
OF_THE_VEIL = tuple(place for place in MATCHED if place.startswith("veil."))
OF_THE_DEEP_READERS = (
    *OF_THE_SHARES,
    *OF_THE_VEIL,
    "speckle_rule",
    "gaps.looks",
    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    "noise.1.skew",
    "slabs.deep.gain",
)
OF_THE_DEEP_CAMERA = (
    *OF_THE_REMOVAL,
    *MORE_OF_THE_REMOVAL,
    ITS_BACKGROUND,
    "tail_by_calibre_um",
    "removal_residue",
    "noise.1.scale",
    "noise.1.offset",
    "noise.1.clusters",
    *OF_THE_GRAIN,
    AT_THE_FEET,
    BESIDE_FLOW,
    ITS_SPECKLE,
    ITS_HAZE,
)
OF_A_COUNT = ("noise.0.clusters", "noise.0.rows")
OF_THE_UPPER_CAMERA = (
    "noise.0.scale",
    "noise.0.offset",
    "noise.0.corr_fast_px",
    "noise.0.corr_slow_px",
    "noise.0.thin_power",
    "display.black",
    "display.white",
    "display.gamma",
    "display.local_background",
    "display.background_most",
    "display.background_wide",
)
OF_THE_SPECKLE = ("overlap_b", "speckle_corr")
OF_THE_DEEP_SEARCH = ("looks_max",)
THE_CUT = "slabs.superficial.bottom"
THE_TOP = "slabs.deep.top"
OF_THE_ZONES = ("noise.0.bottom", "noise.1.top")
OF_THE_DRIFT = ("motion.drift_um", "motion.drift_even", "motion.drift_back")
OF_THE_LOOKS = ("display_gain_sd",)
OF_THE_SUPERFICIAL_SEARCH = tuple(
    place
    for place in MATCHED
    if place not in (*OF_THE_DEEP_SEARCH, THE_CUT, THE_TOP, *OF_THE_ZONES, *OF_THE_DRIFT)
    and place not in (*OF_THE_DEEP_CAMERA, *OF_THE_UPPER_CAMERA, *OF_THE_SPECKLE)
    and place not in (*OF_A_COUNT, *OF_THE_LOOKS, *OF_THE_DEEP_READERS)
)
# The numbers of the thirty-six forms with which each of them is off, by the last word of
# their place: forty, as the drift and the seams of the motion have three each. A form that is
# off has no evidence.
OFF: Dict[str, Any] = {
    "clusters": (0.0, 0.0),
    "rows": 0.0,
    "thin_power": 0.0,
    "strokes_px": (0.0, 0.0),
    "skew": 0.0,
    "removal_loss": 0.0,
    "removal_grey": 0.0,
    "removal_near": (0.0, 0.0),
    "removal_noise": (0.0, 0.0),
    "removal_background": (0.0, 0.0),
    "foot_grey": (0.0, 0.0),
    "noise_beside_flow": (0.0, 0.0),
    "speckle_below": 1.0,
    "speckle_even": (0.0, 0.0),
    "removal_haze": (0.0, 0.0),
    "drift_um": 0.0,
    "drift_even": 0.0,
    "drift_back": 0.0,
    "background_most": 0.0,
    "background_from": 0.0,
    "background_wide": (0.0, 0.0),
    "row_offset_over_um": 0.0,
    "gain_rule": "picture",
    "gaps": None,
    "uneven": None,
    "veil": None,
    "speckle_rule": "chain",
    "seam_rate": 0.0,
    "seam_um": (0.0, 0.0),
    "seam_again": 0.0,
    "row_offset_rule": "amount",
    "shoulder": 0.0,
    "removal_power": 1.0,
    "removal_reach_um": 0.0,
    "removal_noise_near": (0.0, 0.0),
    "removal_even": (0.0, 0.0),
    "removal_wide": (0.0, 0.0),
    "smooth_across": 1.0,
    "speckle_across": 0.0,
    "sharpness": None,
}
# Those of them that are numbers of the motion and of the display of a preset, and those that
# say how the removal of projections takes from a slab and what it gives back.
OF_THE_MOTION = tuple(form for form in OFF if form.startswith(("drift_", "seam_")))
OF_THE_DISPLAY = (
    "background_most",
    "background_from",
    "background_wide",
    "row_offset_over_um",
    "row_offset_rule",
    "gain_rule",
    "shoulder",
)
HOW_THE_REMOVAL_ACTS = (
    "removal_power",
    "removal_reach_um",
    "removal_noise_near",
    "removal_even",
    "removal_wide",
)
# Those that are on with any value but the one with which they are off: the words, the
# numbers that are 1 where they do nothing, and a pair of which either number acts.
ON_BY_ANOTHER_VALUE = (
    "removal_noise",
    "removal_power",
    "smooth_across",
    "speckle_below",
    "speckle_rule",
    "gain_rule",
    "row_offset_rule",
)
# The overlap constant of three presets is a function of their pitch, which the table
# has to two decimals.
TO_TWO_DECIMALS = ("overlap_b",)

# The numbers that a fit of the instrument is to set, and the presets in which a number
# is not one of them: a strip of a device with one volume would be an event without a
# line, a preset whose white is set for every picture has no white of its own, and the
# overlap constant is fitted only where no published number gives it.
TO_BE_FITTED = [
    "smooth_px",
    "speckle_cv",
    "looks_max",
    "speckle_corr",
    "overlap_b",
    "tail_weight",
    "removal_residue",
    "slabs.deep.gain",
    "slabs.all.gain",
    "noise.0.family",
    "noise.0.scale",
    "noise.0.offset",
    "noise.0.cells_min",
    "noise.0.cells_per_um",
    "noise.0.corr_fast_px",
    "noise.0.corr_slow_px",
    "noise.1.family",
    "noise.1.scale",
    "noise.1.offset",
    "noise.1.cells_min",
    "noise.1.cells_per_um",
    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    "motion.event_rate",
    "motion.strip_rate",
    "motion.bright_share",
    "motion.dark_share",
    "motion.raise_share",
    "motion.raise_mean",
    "display.white",
    "display.black",
    "display.local_background",
    "display.row_offset_removal",
]
NOT_FITTED = {
    "motion.strip_rate": (
        "triton_3mm",
        "triton_6mm",
        "plex_3mm",
        "plex_6mm",
        *OF_SIDE_TREES,
    ),
    "display.white": ("triton_3mm", "triton_6mm"),
    "overlap_b": ("angiovue_3mm", "angiovue_6mm_hd", "triton_6mm", "plex_6mm"),
}


@pytest.fixture(autouse=True)
def numpy_raises() -> Iterator[None]:
    """Every test runs with numpy set as Vivarium sets it for the whole process: to raise
    where it would otherwise warn. In a run of all tests that is so anyway, because the
    tests of the simulation are collected with these; this file run alone is no other."""
    with np.errstate(all="raise"):
        yield


def cell(text: str) -> Any:
    """What a cell of the table says: nothing, None, a truth value, a pair of numbers,
    the bound of a slab, a number, or a name."""
    if text == "-":
        return NOT_GIVEN
    if text == "none":
        return None
    if text in ("yes", "no"):
        return text == "yes"
    if "," in text:
        return tuple(float(part) for part in text.split(","))
    bound = re.fullmatch(r"([A-Z_]+)([+-]\d+)?", text)
    if bound and bound.group(1) in SURFACE_NAMES:
        return (bound.group(1), float(bound.group(2) or 0))
    try:
        return float(text)
    except ValueError:
        return text


def specified() -> Dict[str, Dict[str, Any]]:
    """The tables by preset: every place of a preset with what its table says of it. The
    two tables of six presets have the same rows in the same order, and none for the
    thirty-six forms, which are off in these six. The seventh has the column of
    ``plex_3mm`` with the numbers of ``MATCHED`` in the place of its own, and the eighth
    that of the seventh with those of ``EXPORTED``, and without the forms of
    ``OFF_ON_EXPORTS``."""
    of_tables = OF_THE_TABLES
    table: Dict[str, Dict[str, Any]] = {
        name: {"name": name, "device": DEVICES[name]} for name in of_tables
    }
    tables = ((COLUMNS, SPECIFIED), (under_notice.NAMES, under_notice.SPECIFIED))
    assert sorted(name for columns, _ in tables for name in columns) == sorted(of_tables)
    for columns, rows in tables:
        for line in rows.strip().splitlines():
            place, *cells = line.split()
            assert len(cells) == len(columns), line
            for name, text in zip(columns, cells):
                table[name][place] = cell(text)
    assert len({tuple(of_preset) for of_preset in table.values()}) == 1
    for of_preset in table.values():
        for form in ("clusters", "rows", "thin_power", "strokes_px", "skew"):
            of_preset.update({f"noise.{zone}.{form}": OFF[form] for zone in (0, 1)})
        for form in OF_THE_MOTION:
            of_preset[f"motion.{form}"] = OFF[form]
        for form in OF_THE_DISPLAY:
            of_preset[f"display.{form}"] = OFF[form]
        for form in (
            *(*RECORDS_OF_A_FORM, "speckle_rule", "smooth_across", "speckle_across"),
            *(*OF_THE_REMOVAL, ITS_COPY, *MORE_OF_THE_REMOVAL, *HOW_THE_REMOVAL_ACTS),
            *(ITS_BACKGROUND, AT_THE_FEET, BESIDE_FLOW, ITS_SPECKLE, ITS_HAZE),
            EVEN_OVER_WIDE,
        ):
            of_preset[form] = OFF[form]
    matched = {**table["plex_3mm"], "name": THE_MATCHED, **MATCHED}
    exported = {**matched, "name": THE_EXPORT, **EXPORTED, "veil": None}
    for place in OFF_ON_EXPORTS:
        if place.startswith("veil."):
            del exported[place]
        else:
            exported[place] = OFF[place.split(".")[-1]]
    # a preset that has the record of a form has its numbers in the place of its name
    for of_preset in (matched, exported):
        for record in RECORDS_OF_A_FORM:
            if any(place.startswith(f"{record}.") for place in of_preset):
                of_preset.pop(record, None)
    return {**table, THE_MATCHED: matched, THE_EXPORT: exported}


def numbers_of(record: Any, prefix: str = "") -> Dict[str, Any]:
    """Every number and name of a preset by its place: the field, or the way to it
    through the records (display.white, noise.0.scale, slabs.deep.gain)."""
    numbers: Dict[str, Any] = {}
    for field in dataclasses.fields(record):
        value = getattr(record, field.name)
        if field.name == "slabs":
            for slab, rule in value.items():
                numbers.update(numbers_of(rule, f"slabs.{slab}."))
        elif field.name == "noise":
            for zone, noise in enumerate(value):
                numbers.update(numbers_of(noise, f"noise.{zone}."))
        elif dataclasses.is_dataclass(value):
            numbers.update(numbers_of(value, f"{prefix}{field.name}."))
        else:
            numbers[f"{prefix}{field.name}"] = value
    return numbers


def records_of_forms(record: Preset) -> List[Any]:
    """The records of those forms that a preset has on and that are a record of their own."""
    held = [getattr(record, name) for name in RECORDS_OF_A_FORM]
    return [one for one in held if one is not None]


def pitch_um(name: str) -> float:
    return 1000.0 * PRESETS[name].field_mm / PRESETS[name].a_scans


def an_intermediate_slab() -> SlabRule:
    return SlabRule(top=("IPL_INL", -9.0), bottom=("INL_OPL", 6.0), removal=True, gain=1.25)


def holds_only_plain_values(value: Any) -> bool:
    """Whether a value is text, a whole number, a number, a truth value, None, a pair
    of such values or of noise zones, one of the nine records, a preset, or the dict of
    the slab rules of a preset, and holds nothing else."""
    if type(value) in (str, int, float, bool, type(None)):
        return True
    if type(value) is tuple:
        return len(value) == 2 and all(holds_only_plain_values(entry) for entry in value)
    if isinstance(value, dict):
        return all(
            type(slab) is str and type(rule) is SlabRule and holds_only_plain_values(rule)
            for slab, rule in value.items()
        )
    if type(value) in (*RECORDS, Preset):
        return all(
            holds_only_plain_values(getattr(value, field.name))
            for field in dataclasses.fields(value)
        )
    return False


def number_or_word(text: str) -> Any:
    """What a cell of a table of ``docs/model.md`` says of a number of a preset: a number, a
    pair of numbers, or a word between backticks."""
    word = re.fullmatch(r"`([a-z]+)`", text)
    if word:
        return word.group(1)
    numbers = tuple(float(number) for number in text.split(", "))
    return numbers if len(numbers) > 1 else numbers[0]


def number_word_or_bound(text: str) -> Any:
    """The same, or the bound of a slab: a surface between backticks, alone or with how many um
    above or below it the bound lies."""
    bound = re.fullmatch(r"(?:([\d.]+) um (above|below) )?`([A-Z_]+)`", text)
    if bound:
        offset = float(bound.group(1) or 0.0)
        return (bound.group(3), -offset if bound.group(2) == "above" else offset)
    return number_or_word(text)


def is_on(place: str, numbers: Dict[str, Any]) -> bool:
    """Whether a place of a preset with these numbers belongs to one of the thirty-six forms,
    and the form is on: by its record, by a level, a share or a reach above 0, by a value that
    is another than the one with which it is off (``ON_BY_ANOTHER_VALUE``), or, for the three
    numbers of the drift and of the seams, by its step and by their rate."""
    if place.startswith(tuple(f"{record}." for record in RECORDS_OF_A_FORM)):
        return place in numbers
    for of_three, says in (("motion.drift_", "drift_um"), ("motion.seam_", "seam_rate")):
        if place.startswith(of_three):
            return bool(numbers[f"motion.{says}"] > 0)
    if place.split(".")[-1] not in OFF:
        return False
    if place.split(".")[-1] in ON_BY_ANOTHER_VALUE:
        return bool(numbers[place] != OFF[place.split(".")[-1]])
    first = numbers[place][0] if isinstance(numbers[place], tuple) else numbers[place]
    return first is not None and bool(first > 0)


def has_evidence(place: str, numbers: Dict[str, Any]) -> bool:
    """Whether a number of a preset is to have an entry of evidence: every number is,
    but for one of the thirty-six forms where the form is off."""
    return is_on(place, numbers) or place.split(".")[-1] not in OFF


# ----------------------------------------------------------------------------
# the eight presets
# ----------------------------------------------------------------------------
def test_there_are_eight_presets_in_a_fixed_order_under_their_names() -> None:
    # the place of a preset in PRESETS is its number wherever presets are counted
    assert list(PRESETS) == NAMES
    for name, record in PRESETS.items():
        assert isinstance(record, Preset)
        assert record.name == name
        assert record.device == DEVICES[name]


@pytest.mark.parametrize("name", NAMES)
def test_a_preset_holds_the_numbers_of_the_table(name: str) -> None:
    held = numbers_of(PRESETS[name])
    table = specified()[name]
    given = {place: value for place, value in table.items() if value is not NOT_GIVEN}

    assert sorted(set(held) - set(table)) == [], f"numbers of {name} that the table lacks"
    assert sorted(set(given) - set(held)) == [], f"numbers that {name} lacks"
    for place, value in given.items():
        if place in TO_TWO_DECIMALS:
            assert held[place] == pytest.approx(value, abs=0.005), place
        else:
            assert held[place] == value, place


def test_where_the_table_gives_no_number_a_preset_has_none_or_does_not_read_it() -> None:
    reference = PRESETS["angiovue_3mm"]
    parts = ("top", "bottom", "removal", "gain")
    no_retina = [f"slabs.retina.{part}" for part in parts]
    left_open = {
        name: sorted(
            place for place, value in specified()[name].items() if value is NOT_GIVEN
        )
        for name in NAMES
    }

    for name in NAMES:
        record = PRESETS[name]
        if name.startswith("plex"):
            # no bright and no dark lines: their ranges are not read, and are AngioVue's
            assert left_open[name] == sorted(
                ["motion.bright_strength", "motion.dark_gain", "display.white_grey"]
            )
            assert record.motion.bright_share == record.motion.dark_share == 0
            assert record.motion.bright_strength == reference.motion.bright_strength
            assert record.motion.dark_gain == reference.motion.dark_gain
        else:
            assert "retina" not in record.slabs
        if name.startswith("triton"):
            # a white for every picture: the white of the preset is not read
            assert left_open[name] == sorted([*no_retina, "display.white"])
            percentile = under_notice.NUMBERS[name]["display.white_percentile"]
            assert record.display.white_percentile == percentile is not None
            assert record.display.white == reference.display.white
        else:
            # one white for every picture, which is shown at grey 255
            assert record.display.white_percentile is None
            assert record.display.white_grey == 255
        if name.startswith("angiovue"):
            assert left_open[name] == sorted([*no_retina, "display.white_grey"])


def test_every_pattern_is_square_and_exported_on_its_own_grid() -> None:
    for record in PRESETS.values():
        assert record.b_scans == record.a_scans == record.export_pixels

    assert {name: pitch_um(name) for name in NAMES} == pytest.approx(
        {
            "angiovue_3mm": 9.87,
            "angiovue_6mm_hd": 15.0,
            "triton_3mm": 9.375,
            "triton_6mm": 18.75,
            "plex_3mm": 10.0,
            "plex_6mm": 12.0,
            "plex_3mm_matched": 10.0,
            "plex_3mm_export": 10.0,
        },
        abs=0.005,
    )


def test_pitch_and_beam_give_the_border_that_a_field_needs() -> None:
    # eight pitches and three sigmas of the beam, in um, of the six presets of the tables
    borders = {
        name: 8 * pitch_um(name) + 3 * PRESETS[name].beam_fwhm_um / 2.3548
        for name in OF_THE_TABLES
    }

    assert {name: round(border) for name, border in borders.items()} == {
        "angiovue_3mm": 90,
        "angiovue_6mm_hd": 131,
        "triton_3mm": 86,
        "triton_6mm": 161,
        "plex_3mm": 91,
        "plex_6mm": 107,
    }


def test_the_flow_numbers_give_the_response_to_slow_blood() -> None:
    def response(name: str, speed_of_red_cells: float) -> float:
        record = PRESETS[name]
        decay = record.flow_alpha_per_ms * record.interscan_ms
        return 1.0 - math.exp(-decay * speed_of_red_cells / record.flow_v_ref)

    speeds = (0.0, 0.1, 0.3, 1.0)
    of_6_mm = [response("angiovue_6mm_hd", speed) for speed in speeds]
    assert of_6_mm == pytest.approx([0.0, 0.54, 0.90, 1.00], abs=0.005)
    # an AngioVue has one response at 3 and at 6 mm
    assert [response("angiovue_3mm", speed) for speed in speeds] == of_6_mm
    assert response("plex_3mm", 0.1) == pytest.approx(0.42, abs=0.005)


def test_the_overlap_constant_of_a_6_mm_preset_is_the_function_at_its_pitch() -> None:
    for name in ("angiovue_6mm_hd", "triton_6mm", "plex_6mm"):
        assert PRESETS[name].overlap_b == pytest.approx(overlap_b(pitch_um(name)), abs=1e-12)
    # at 3 mm every pitch lies under the first step of the published table
    for name in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        assert overlap_b(pitch_um(name)) == 0.32
    held = under_notice.NUMBERS["angiovue_3mm"]["overlap_b"]
    assert PRESETS["angiovue_3mm"].overlap_b == held == overlap_b(pitch_um("angiovue_3mm"))


@pytest.mark.parametrize("name", NAMES)
def test_the_noise_zones_are_the_superficial_and_the_deep_slab(name: str) -> None:
    """The inner zone is the superficial slab and the outer zone the deep slab, in every
    preset, and the outer zone begins where the inner one ends."""
    slabs = PRESETS[name].slabs

    for zone, slab in zip(PRESETS[name].noise, ("superficial", "deep"), strict=True):
        assert (zone.top, zone.bottom) == (slabs[slab].top, slabs[slab].bottom)
    inner, outer = PRESETS[name].noise
    assert inner.bottom == outer.top


@pytest.mark.parametrize("name", NAMES)
def test_the_slabs_of_a_preset(name: str) -> None:
    slabs = PRESETS[name].slabs
    with_retina = ["retina"] if name.startswith("plex") else []

    assert list(slabs) == ["superficial", "deep", "all", *with_retina]
    # the slab of both complexes begins as the one single slab and ends as the other
    assert slabs["all"].top == slabs["superficial"].top == ("ILM", 0.0)
    assert slabs["all"].bottom == slabs["deep"].bottom
    # and is the two together: they have one border. That of the two last presets lies above the
    # place of the rule of the device; their two other slabs are those of the preset that they
    # were made from
    end, beginning = slabs["superficial"].bottom, slabs["deep"].top
    assert end == beginning
    if name in OF_SIDE_TREES:
        of_plex = PRESETS["plex_3mm"].slabs
        assert of_plex["deep"].top == ("ZEISS_IPL", 0.0)
        assert end[0] == "ZEISS_IPL" and end[1] < 0
        assert (slabs["all"], slabs["retina"]) == (of_plex["all"], of_plex["retina"])
    # only a slab that lies under another has projections to remove
    removed = [slab for slab, rule in slabs.items() if rule.removal]
    assert removed == ([] if name == "angiovue_6mm_hd" else ["deep"])
    for rule in slabs.values():
        assert rule.top[0] in SURFACE_NAMES and rule.bottom[0] in SURFACE_NAMES


# ----------------------------------------------------------------------------
# frozen, and what preset() refuses
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_a_preset_and_its_records_are_frozen(name: str) -> None:
    record = PRESETS[name]
    before = copy.deepcopy(record)
    parts = [record, *record.slabs.values(), *record.noise, record.motion, record.display]
    parts += records_of_forms(record)

    for part in parts:
        for field in dataclasses.fields(part):
            with pytest.raises(dataclasses.FrozenInstanceError):
                setattr(part, field.name, getattr(part, field.name))
            with pytest.raises(dataclasses.FrozenInstanceError):
                delattr(part, field.name)
        with pytest.raises(dataclasses.FrozenInstanceError):
            part.another = 1

    assert record == before


@pytest.mark.parametrize("name", NAMES)
def test_the_slabs_of_a_preset_cannot_be_changed_in_place(name: str) -> None:
    slabs = PRESETS[name].slabs
    before = dict(slabs)
    rule = an_intermediate_slab()

    with pytest.raises(TypeError, match="slabs of a preset cannot be changed"):
        slabs["intermediate"] = rule
    with pytest.raises(TypeError, match=r"preset\(name, slabs="):
        del slabs["deep"]
    for change in (
        lambda: slabs.update(intermediate=rule),
        lambda: slabs.pop("deep"),
        lambda: slabs.popitem(),
        lambda: slabs.clear(),
        lambda: slabs.setdefault("intermediate", rule),
        lambda: slabs.__ior__({"intermediate": rule}),
    ):
        with pytest.raises(TypeError, match="cannot be changed"):
            change()

    assert dict(slabs) == before and list(slabs) == list(before)
    # what is made of them is a dict of its own
    assert type({**slabs, "intermediate": rule}) is dict
    assert type(slabs | {"intermediate": rule}) is dict
    assert type(dict(slabs)) is dict


def test_preset_returns_the_named_preset_with_fields_replaced() -> None:
    zeiss = preset("plex_3mm", export_pixels=1024)

    assert zeiss.export_pixels == 1024
    assert dataclasses.replace(zeiss, export_pixels=300) == PRESETS["plex_3mm"]
    assert PRESETS["plex_3mm"].export_pixels == 300

    for name in NAMES:
        assert preset(name) == PRESETS[name]

    several = preset("triton_3mm", speckle_cv=0.4, overlap_b=0.6, looks_max=16)
    assert (several.speckle_cv, several.overlap_b, several.looks_max) == (0.4, 0.6, 16.0)
    assert several.name == "triton_3mm"
    assert preset(name="triton_3mm", speckle_cv=0.4, overlap_b=0.6, looks_max=16) == several

    # a device of one's own gets its name in a second step
    mine = dataclasses.replace(preset("angiovue_3mm", device="mine"), name="my_device")
    assert (mine.name, mine.device, mine.a_scans) == ("my_device", "mine", 304)


def test_a_preset_keeps_the_name_of_the_one_it_was_made_from() -> None:
    """A second name among the fields to replace is refused. Taken, it would give the
    preset of the second name without a word, under whatever the first was meant to
    say."""
    with pytest.raises(
        ValueError, match="made of 'angiovue_3mm' keeps that name; got name = 'triton_3mm'"
    ) as refusal:
        preset("angiovue_3mm", name="triton_3mm")
    assert "dataclasses.replace(made, name=...)" in str(refusal.value)
    # also where the second name is the first, is no preset, or is nothing
    for second in ("angiovue_3mm", "my_device", None):
        with pytest.raises(ValueError, match="keeps that name"):
            preset("angiovue_3mm", name=second, speckle_cv=0.4)
    # the one name may be given by its word, and is then the preset that is changed
    by_word = preset(name="triton_3mm", speckle_cv=0.4)
    assert by_word == preset("triton_3mm", speckle_cv=0.4) and by_word.name == "triton_3mm"
    percentile = under_notice.NUMBERS["triton_3mm"]["display.white_percentile"]
    assert by_word.display.white_percentile == percentile and by_word.speckle_cv == 0.4
    assert preset(name="plex_6mm") == PRESETS["plex_6mm"]
    with pytest.raises(ValueError, match="Unknown preset 'triton'"):
        preset(name="triton")
    assert PRESETS["angiovue_3mm"].name == "angiovue_3mm"


def test_a_slab_rule_is_replaced_through_preset() -> None:
    hd = PRESETS["angiovue_6mm_hd"]
    with_removal = preset(
        "angiovue_6mm_hd",
        slabs={**hd.slabs, "deep": dataclasses.replace(hd.slabs["deep"], removal=True)},
    )

    assert with_removal.slabs["deep"].removal is True
    assert hd.slabs["deep"].removal is False
    assert with_removal.slabs["deep"] == PRESETS["angiovue_3mm"].slabs["deep"]
    assert with_removal.slabs["superficial"] is hd.slabs["superficial"]

    # the custom split of the deep complex of AngioVue, as two slabs more
    split = preset(
        "angiovue_3mm",
        slabs={
            **PRESETS["angiovue_3mm"].slabs,
            "intermediate": an_intermediate_slab(),
            "deep_plexus": SlabRule(("INL_OPL", 6.0), ("OPL_ONL", 9.0), True, 1.25),
        },
    )
    assert list(split.slabs) == ["superficial", "deep", "all", "intermediate", "deep_plexus"]
    assert list(PRESETS["angiovue_3mm"].slabs) == ["superficial", "deep", "all"]
    with pytest.raises(TypeError, match="cannot be changed"):
        split.slabs["another"] = an_intermediate_slab()


def test_preset_takes_a_number_in_any_form_and_keeps_it_in_the_form_of_the_field() -> None:
    plex = PRESETS["plex_3mm"]
    changed = preset(
        "plex_3mm",
        a_scans=np.int64(256),
        b_scans=256.0,
        speckle_cv=np.float32(0.25),
        looks_max=12,
        display=dataclasses.replace(
            plex.display, local_background=[np.float64(0.2), 72], white_percentile=98
        ),
        motion=dataclasses.replace(
            plex.motion, strip_rate=np.array([0.1, 0.2]), hold_lines=[np.int32(2), 5.0]
        ),
    )

    assert (changed.a_scans, changed.b_scans) == (256, 256)
    assert type(changed.a_scans) is int and type(changed.b_scans) is int
    assert changed.speckle_cv == pytest.approx(0.25) and type(changed.speckle_cv) is float
    assert changed.looks_max == 12.0 and type(changed.looks_max) is float
    assert changed.display.local_background == (0.2, 72.0)
    assert [type(value) for value in changed.display.local_background] == [float, float]
    assert changed.display.white_percentile == 98.0
    assert type(changed.display.white_percentile) is float
    assert changed.motion.strip_rate == (0.1, 0.2)
    assert type(changed.motion.strip_rate) is tuple
    assert changed.motion.hold_lines == (2, 5)
    assert [type(value) for value in changed.motion.hold_lines] == [int, int]
    assert holds_only_plain_values(changed)


def test_an_a_scan_may_see_every_look() -> None:
    without_limit = preset("angiovue_3mm", looks_max=math.inf)

    assert without_limit.looks_max == math.inf
    assert plateau_gain(without_limit) == math.inf


@pytest.mark.parametrize(
    "name", ["angiovue", "ANGIOVUE_3MM", "angiovue_6mm", "", None, 0, PRESETS["plex_3mm"]]
)
def test_preset_refuses_a_name_that_is_no_preset(name: Any) -> None:
    """A text that is no name is quoted; what is no text is named by its kind and not
    written out, so that a record given in the place of its name is answered in one
    sentence and not with the 1,700 characters of the record."""
    with pytest.raises(ValueError) as refusal:
        preset(name)

    said = str(refusal.value)
    if isinstance(name, str):
        assert said.startswith(f"Unknown preset {name!r}.")
    else:
        assert said.startswith("A preset is named by a text, one of the names of")
        assert f"got a value of the type {type(name).__name__}." in said
        assert "Unknown preset" not in said and "Preset(" not in said
    assert said.endswith(f"presets.PRESETS has: {list(NAMES)}.")
    assert len(said) < 260


def test_preset_refuses_a_field_that_a_preset_does_not_have() -> None:
    with pytest.raises(ValueError, match=r"Unknown fields of a preset: \['speckle'\]"):
        preset("angiovue_3mm", speckle=0.4)
    with pytest.raises(ValueError, match=r"\['beam_fwhm', 'white'\]") as refusal:
        preset("angiovue_3mm", white=1.2, beam_fwhm=9.0, speckle_cv=0.4)

    # the message says what a preset does have
    for field in dataclasses.fields(Preset):
        assert repr(field.name) in str(refusal.value)
    held = under_notice.NUMBERS["angiovue_3mm"]["speckle_cv"]
    assert PRESETS["angiovue_3mm"].speckle_cv == held


ANOTHER_KIND = [
    # text, a truth value, nothing or a list where a number stands
    ({"speckle_cv": "0.4"}, "'speckle_cv' of a Preset takes a finite number; got '0.4'"),
    ({"speckle_cv": True}, "'speckle_cv' of a Preset takes a finite number; got True"),
    ({"speckle_cv": None}, "'speckle_cv' of a Preset takes a finite number; got None"),
    ({"smooth_px": [0.5]}, "'smooth_px' of a Preset takes a finite number"),
    ({"field_mm": np.array([3.0])}, "'field_mm' of a Preset takes a finite number"),
    # a number that is none, or not finite
    ({"tail_weight": math.nan}, "'tail_weight' of a Preset takes a finite number; got nan"),
    ({"smooth_px": math.inf}, "'smooth_px' of a Preset takes a finite number; got inf"),
    ({"looks_max": math.nan}, "'looks_max' of a Preset takes a number; got nan"),
    ({"looks_max": "8"}, "'looks_max' of a Preset takes a number; got '8'"),
    # a fraction, text or a truth value where the instrument counts
    ({"a_scans": 304.5}, "'a_scans' of a Preset takes a whole number; got 304.5"),
    ({"volumes": "2"}, "'volumes' of a Preset takes a whole number; got '2'"),
    ({"repeats": False}, "'repeats' of a Preset takes a whole number; got False"),
    ({"export_pixels": math.inf}, "'export_pixels' of a Preset takes a whole number"),
    # a number or nothing where a name stands
    ({"device": 3}, "'device' of a Preset takes text; got 3"),
    ({"device": None}, "'device' of a Preset takes text; got None"),
    # something else where a record stands
    ({"display": {"white": 1.2}}, "'display' of a Preset takes a Display; got"),
    ({"display": 1.2}, "'display' of a Preset takes a Display; got 1.2"),
    ({"speckle_across": "0.4"}, "'speckle_across' of a Preset takes a finite number"),
    ({"veil": A_SHARPNESS}, "'veil' of a Preset takes a Veil; got Sharpness"),
    ({"sharpness": 0.3}, "'sharpness' of a Preset takes a Sharpness; got 0.3"),
    ({"motion": PRESETS["plex_3mm"].display}, "'motion' of a Preset takes a Motion"),
    ({"slabs": None}, "'slabs' of a Preset takes a dict with the SlabRule of every slab"),
    ({"slabs": {}}, "'slabs' of a Preset takes a dict .* one slab or more"),
    ({"slabs": [an_intermediate_slab()]}, "'slabs' of a Preset takes a dict"),
    ({"slabs": {"deep": ("ILM", "RPE")}}, "slab 'deep' of field 'slabs' .* takes a SlabRule"),
    ({"slabs": {"deep": {"removal": True}}}, "slab 'deep' of field 'slabs'"),
    (
        {"slabs": {"a slab": an_intermediate_slab()}},
        "name of a slab is a word .* got 'a slab'",
    ),
    ({"slabs": {"../deep": an_intermediate_slab()}}, "name of a slab is a word"),
    ({"slabs": {7: an_intermediate_slab()}}, "name of a slab is a word .* got 7"),
    (
        {"noise": (PRESETS["plex_3mm"].noise[0], "normal")},
        "'noise' of a Preset takes a Noise",
    ),
]


@pytest.mark.parametrize("changes, message", ANOTHER_KIND)
def test_preset_refuses_a_value_of_another_kind(
    changes: Dict[str, Any], message: str
) -> None:
    before = copy.deepcopy(PRESETS["plex_3mm"])

    with pytest.raises(ValueError, match=message):
        preset("plex_3mm", **changes)

    assert PRESETS["plex_3mm"] == before


ANOTHER_LENGTH = [
    (
        {"noise": PRESETS["plex_3mm"].noise[:1]},
        "'noise' of a Preset takes 2 values, the Noise",
    ),
    ({"noise": PRESETS["plex_3mm"].noise * 2}, "'noise' of a Preset takes 2 values"),
    ({"noise": PRESETS["plex_3mm"].noise[0]}, "'noise' of a Preset takes 2 values"),
]


@pytest.mark.parametrize("changes, message", ANOTHER_LENGTH)
def test_preset_refuses_a_pair_of_another_length(
    changes: Dict[str, Any], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        preset("plex_3mm", **changes)


RECORDS_OF_ANOTHER_KIND = [
    (SlabRule, {"top": "ILM"}, "'top' of a SlabRule takes 2 values, the name of a surface"),
    (SlabRule, {"top": ("ILM",)}, "'top' of a SlabRule takes 2 values"),
    (SlabRule, {"top": ("ILM", 0.0, 0.0)}, "'top' of a SlabRule takes 2 values"),
    (SlabRule, {"bottom": (9.0, "OPL_ONL")}, "'bottom' of a SlabRule takes text; got 9.0"),
    (SlabRule, {"bottom": ("OPL_ONL", "9")}, "'bottom' of a SlabRule takes a finite number"),
    (SlabRule, {"bottom": ("OPL", 9.0)}, "'bottom' of a SlabRule begins with the name of a"),
    (SlabRule, {"top": ("ipl_inl", -9.0)}, "name of a surface; got 'ipl_inl'"),
    (SlabRule, {"removal": 1}, "'removal' of a SlabRule takes True or False; got 1"),
    (SlabRule, {"removal": "yes"}, "'removal' of a SlabRule takes True or False"),
    (SlabRule, {"gain": "1.25"}, "'gain' of a SlabRule takes a finite number"),
    (Noise, {"family": "gamma"}, "'family' of a Noise takes one of .* got 'gamma'"),
    (Noise, {"family": 2}, "'family' of a Noise takes text; got 2"),
    (Noise, {"scale": None}, "'scale' of a Noise takes a finite number; got None"),
    (Noise, {"top": ("PIT", 0.0)}, "'top' of a Noise begins with the name of a surface"),
    (Motion, {"strip_rate": 0.2}, "'strip_rate' of a Motion takes 2 values, two numbers"),
    (Motion, {"strip_rate": (0.2,)}, "'strip_rate' of a Motion takes 2 values"),
    (Motion, {"strip_rate": (0.2, "0.3")}, "'strip_rate' of a Motion takes a finite number"),
    (Motion, {"strip_rate": np.array(0.2)}, "'strip_rate' of a Motion takes 2 values"),
    (
        Motion,
        {"hold_lines": (2, 11, 3)},
        "'hold_lines' of a Motion takes 2 values, two whole",
    ),
    (Motion, {"hold_lines": (2.5, 11)}, "'hold_lines' of a Motion takes a whole number"),
    (Motion, {"blink_lines": "3 to 12"}, "'blink_lines' of a Motion takes 2 values"),
    (Motion, {"bright_strength": {0.3, 0.9}}, "'bright_strength' of a Motion takes 2 values"),
    (Motion, {"dark_gain": {0.6: 0.9}}, "'dark_gain' of a Motion takes 2 values"),
    (Display, {"white_percentile": "98"}, "'white_percentile' of a Display takes a finite"),
    (Display, {"white_grey": None}, "'white_grey' of a Display takes a whole number"),
    (Display, {"jpeg_quality": 75.5}, "'jpeg_quality' of a Display takes a whole number"),
    (Display, {"levels": 84.2}, "'levels' of a Display takes a whole number; got 84.2"),
    (Display, {"local_background": (0.35, 60, 1)}, "'local_background' of a Display takes 2"),
    (Display, {"local_background": 0.35}, "'local_background' of a Display takes 2 values"),
    (Sharpness, {"share": "0.2"}, "'share' of a Sharpness takes a finite number"),
    (Sharpness, {"slow_rows": 0.1}, "'slow_rows' of a Sharpness takes 2 values, two numbers"),
    (Sharpness, {"quick_rows": (0.1,)}, "'quick_rows' of a Sharpness takes 2 values"),
    (Sharpness, {"places": (0.1, "150")}, "'places' of a Sharpness takes a finite number"),
    (Sharpness, {"places": (math.nan, 150.0)}, "'places' of a Sharpness takes a finite"),
    (Sharpness, {"blur_um": (14.0, 22.0, 3.0)}, "'blur_um' of a Sharpness takes 2 values"),
    (Sharpness, {"blur_um": (14.0, None)}, "'blur_um' of a Sharpness takes a finite number"),
]


@pytest.mark.parametrize("record_type, changes, message", RECORDS_OF_ANOTHER_KIND)
def test_no_record_is_made_with_a_value_of_another_kind_or_a_pair_of_another_length(
    record_type: type, changes: Dict[str, Any], message: str
) -> None:
    reference = PRESETS["triton_3mm"]
    whole = {
        SlabRule: reference.slabs["deep"],
        Noise: reference.noise[0],
        Motion: reference.motion,
        Display: reference.display,
        Sharpness: A_SHARPNESS,
    }[record_type]

    with pytest.raises(ValueError, match=message):
        dataclasses.replace(whole, **changes)
    with pytest.raises(ValueError, match=message):
        record_type(**{**dataclasses.asdict(whole), **changes})


# The smallest number above 0, and the largest number.
ABOVE_0, WITHOUT_END = math.ulp(0.0), sys.float_info.max
# What every number of a Sharpness may be: the field, which of its two numbers where it holds
# a pair, and the least and the greatest value that is taken.
ENDS = [
    ("share", None, 0.0, 1.0),
    ("slow_rows", 0, 0.0, 1.0),
    ("slow_rows", 1, 1.0, 100_000.0),
    ("quick_rows", 0, 0.0, 1.0),
    ("quick_rows", 1, 1.0, 100_000.0),
    ("places", 0, 0.0, 1.0),
    ("places", 1, 1.0, 100_000.0),
    ("blur_um", 0, 0.0, WITHOUT_END),
    ("blur_um", 1, 0.0, WITHOUT_END),
]
# The same in the words of the record.
SAID_TO_BE_REFUSED = (
    "Refused are a ``share`` and a standard deviation outside 0 to 1, a length outside 1 to "
    "100,000 um and a sigma below 0."
)


@pytest.mark.parametrize(
    "field, number, least, most",
    ENDS,
    ids=[one[0] if one[1] is None else f"{one[0]}-{one[1]}" for one in ENDS],
)
def test_a_sharpness_takes_a_number_up_to_its_two_ends_and_none_beyond(
    field: str, number: Optional[int], least: float, most: float
) -> None:
    """Either end of what a number may be is taken, and is held as it was given. The next
    number beyond it is refused, by the name of the field and of its record. Every number of
    the record stands in the table, and its text says the same of each."""

    def with_the_number(value: float) -> Any:
        held = getattr(A_SHARPNESS, field)
        if number is None:
            return dataclasses.replace(A_SHARPNESS, **{field: value})
        pair = [value if place == number else other for place, other in enumerate(held)]
        return dataclasses.replace(A_SHARPNESS, **{field: tuple(pair)})

    for end in (least, most):
        held = getattr(with_the_number(end), field)
        assert (held if number is None else held[number]) == end
    for beyond in (math.nextafter(least, -math.inf), math.nextafter(most, math.inf)):
        with pytest.raises(ValueError, match=f"Field '{field}' of a Sharpness takes "):
            with_the_number(beyond)

    assert {name for name, *_ in ENDS} == {one.name for one in dataclasses.fields(Sharpness)}
    assert SAID_TO_BE_REFUSED in " ".join((Sharpness.__doc__ or "").split())


def test_a_sharpness_holds_plain_numbers_and_cannot_be_changed() -> None:
    """Whatever kind of number is given, a record holds a plain one, and for a list or an
    array of two a pair of them. So a preset with the record is a value as every preset is:
    it can be written, copied and compared. No field of the record can be set or taken away,
    and it takes no other one."""
    sharpness = Sharpness(
        share=np.float32(0.25),
        slow_rows=[0, 200],  # type: ignore[arg-type]
        quick_rows=np.array([0.5, 25.0], dtype=np.float32),  # type: ignore[arg-type]
        places=(np.float64(0.125), np.int32(150)),
        blur_um=np.array([14, 22]),  # type: ignore[arg-type]
    )

    held = {
        "share": 0.25,
        "slow_rows": (0.0, 200.0),
        "quick_rows": (0.5, 25.0),
        "places": (0.125, 150.0),
        "blur_um": (14.0, 22.0),
    }
    assert vars(sharpness) == held
    for value in vars(sharpness).values():
        numbers = value if type(value) is tuple else (value,)
        assert [type(one) for one in numbers] == [float] * len(numbers)
    for name in held:
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(sharpness, name, held[name])
        with pytest.raises(dataclasses.FrozenInstanceError):
            delattr(sharpness, name)
    with pytest.raises(dataclasses.FrozenInstanceError):
        sharpness.another = 1  # type: ignore[attr-defined]
    assert vars(sharpness) == held

    device = preset("plex_3mm", sharpness=sharpness)
    assert records_of_forms(device) == [sharpness] and holds_only_plain_values(device)
    as_written = json.loads(json.dumps(dataclasses.asdict(device)["sharpness"]))
    assert as_written == json.loads(json.dumps(held))
    again = pickle.loads(pickle.dumps(device))
    assert again == device != PRESETS["plex_3mm"] and hash(again) == hash(device)


# ----------------------------------------------------------------------------
# the forms of a preset
# ----------------------------------------------------------------------------
def test_every_preset_holds_the_forms_with_which_its_numbers_were_set() -> None:
    """Where two rules of the instrument are open, a preset says which it holds. Every
    number of every preset but the last was set with the log-normal law of a look, with one look
    more than the height of a lumen gives, with speckle that is independent from cell
    to cell, with one weight of the tail and with one scale of the noise at every thickness,
    and no preset holds another form, but for the two last: there the weight of a tail rises
    with the calibre. Thirty-six more forms are off in every preset but these: the first of
    the two has twenty of them on, and the last one twenty-eight, sixteen of which the other has
    off, and the Weibull law."""
    assert LOOK_LAWS == ("lognormal", "weibull")
    assert LOOKS_RULES == ("plus_one", "at_least_one")
    for name in NAMES:
        record = PRESETS[name]
        assert record.look_law == LOOK_LAWS[name == THE_EXPORT]
        assert record.looks_rule == LOOKS_RULES[0]
        assert record.speckle_depth_um == 0.0
        assert (record.tail_by_calibre_um > 0) == (name in OF_SIDE_TREES)
        assert [zone.scale_per_um for zone in record.noise] == [0.0, 0.0]
        # one pair of two repeats; all six pairs of four repeats, taken as three
        assert record.speckle_pairs == {2: 1, 4: 3}[record.repeats]
        held = numbers_of(record)
        on = [place for place in held if is_on(place, held)]
        of_matched = [place for place in MATCHED if is_on(place, MATCHED)]
        assert len(of_matched) == 35 and not set(OFF_IN_MATCHED) & set(of_matched)
        stays = [place for place in of_matched if place not in OFF_ON_EXPORTS]
        assert len(stays) == 20
        of_the_two = {
            THE_MATCHED: of_matched,
            THE_EXPORT: [*stays, *OFF_IN_MATCHED, *OF_THIS_PRESET_ALONE],
        }
        assert sorted(on) == sorted(of_the_two.get(name, [])), name
    # a preset has 54 fields, as the document says, and the twenty-two that are of such forms
    # have a default; of the records the growth of a noise scale and the other forms need not
    # be given, and are then off
    assert len(dataclasses.fields(Preset)) == 54
    model = " ".join((REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8").split())
    of_the_chain = (
        "Each is a frozen record of 54 fields: 32 in the order of the chain, and last"
    )
    assert f"{of_the_chain} twenty-two forms that are off unless a preset has them" in model
    with_default = [
        f"{record_type.__name__}.{field.name}"
        for record_type in (Preset, *RECORDS)
        for field in dataclasses.fields(record_type)
        if field.default is not dataclasses.MISSING
    ]
    assert with_default == [
        "Preset.gaps",
        *(f"Preset.{place}" for place in (*OF_THE_REMOVAL, ITS_COPY, *MORE_OF_THE_REMOVAL)),
        *(f"Preset.{place}" for place in (ITS_BACKGROUND, AT_THE_FEET, BESIDE_FLOW)),
        *(f"Preset.{place}" for place in (ITS_SPECKLE, ITS_HAZE)),
        *(f"Preset.{place}" for place in ("uneven", "veil", "speckle_rule", EVEN_OVER_WIDE)),
        *(f"Preset.{place}" for place in HOW_THE_REMOVAL_ACTS),
        *(f"Preset.{place}" for place in ("smooth_across", "speckle_across", "sharpness")),
        "Noise.scale_per_um",
        "Noise.clusters",
        "Noise.rows",
        "Noise.thin_power",
        "Noise.strokes_px",
        "Noise.skew",
        "Motion.drift_um",
        "Motion.drift_even",
        "Motion.drift_back",
        "Motion.seam_rate",
        "Motion.seam_um",
        "Motion.seam_again",
        "Display.background_most",
        "Display.background_from",
        "Display.background_wide",
        "Display.row_offset_over_um",
        "Display.gain_rule",
        "Display.row_offset_rule",
        "Display.shoulder",
    ]
    of_triton = PRESETS["triton_3mm"]
    for one in (of_triton.noise[0], of_triton.motion, of_triton.display):
        whole = dataclasses.asdict(one)
        for place in ("scale_per_um", *OFF):
            whole.pop(place, None)
        assert type(one)(**whole) == one


def test_the_table_of_the_forms_has_the_place_of_every_form_and_the_forty_off() -> None:
    """``FORMS`` has every form by the last word of its place, and the place is one of every
    preset, of either zone where a form is one of the noise. Seven of them every preset holds,
    and the table has no value with which they would be off. The others are the forty of
    ``OFF_BY_DEFAULT``, each with the value with which it is off, which is what a preset has
    that has none of them on. With the three numbers of the drift taken as one form, and the
    three of the seams, they are the thirty-six of the documents."""
    held_by_all = (
        "look_law",
        "speckle_pairs",
        "looks_rule",
        "speckle_depth_um",
        "looks_max",
        "tail_by_calibre_um",
        "scale_per_um",
    )
    assert sorted(FORMS) == sorted((*held_by_all, *OFF)) and len(FORMS) == 7 + 40
    assert OFF_BY_DEFAULT == tuple(name for name in FORMS if name in OFF)
    assert len({name.split("_")[0] if name in OF_THE_MOTION else name for name in OFF}) == 36
    without_any = numbers_of(PRESETS["plex_3mm"])
    for name, form in FORMS.items():
        zones = ("0", "1") if "*" in form.place else ("",)
        for place in (form.place.replace("*", zone) for zone in zones):
            assert place.split(".")[-1] == name and place in without_any, (name, place)
            if name in held_by_all:
                assert form.default is dataclasses.MISSING, name
            else:
                assert form.default == OFF[name] == without_any[place], name
                assert type(form.default) is type(OFF[name]), name


def test_a_preset_may_be_given_another_form() -> None:
    """``preset`` takes a form as it takes any field, without a word: the numbers of the
    preset stay those that were set with the form it had."""
    triton = PRESETS["triton_3mm"]
    grows = dataclasses.replace(triton.noise[0], scale_per_um=0.008)
    other = preset(
        "triton_3mm",
        look_law="weibull",
        speckle_pairs=np.int64(2),
        looks_rule="at_least_one",
        tail_by_calibre_um=37.5,
        scatter_inset_um=0,
        noise=(grows, triton.noise[1]),
    )

    assert (other.look_law, other.speckle_pairs, other.looks_rule) == (
        "weibull",
        2,
        "at_least_one",
    )
    assert type(other.speckle_pairs) is int and other.tail_by_calibre_um == 37.5
    assert other.noise[0].scale_per_um == 0.008 and other.noise[1].scale_per_um == 0.0
    held = under_notice.NUMBERS["triton_3mm"]
    assert (other.speckle_cv, other.overlap_b, other.looks_max) == (
        held["speckle_cv"],
        held["overlap_b"],
        held["looks_max"],
    )
    assert holds_only_plain_values(other) and other != triton
    for pairs in (1, 2, 3):
        assert preset("plex_6mm", speckle_pairs=pairs).speckle_pairs == pairs


NOT_A_FORM = [
    # a word that is none of the list, and what is no word
    (
        {"look_law": "gamma"},
        r"'look_law' of a Preset takes one of \['lognormal', 'weibull'\]; got 'gamma'",
    ),
    ({"look_law": "Weibull"}, "'look_law' of a Preset takes one of .* got 'Weibull'"),
    ({"look_law": 2}, "'look_law' of a Preset takes text; got 2"),
    (
        {"looks_rule": "at_least_two"},
        r"'looks_rule' of a Preset takes one of \['plus_one', 'at_least_one'\]; got",
    ),
    ({"looks_rule": None}, "'looks_rule' of a Preset takes text; got None"),
    # pairs of a look other than 1, 2 or 3
    ({"speckle_pairs": 0}, "'speckle_pairs' of a Preset takes 1, 2 or 3.* got 0"),
    ({"speckle_pairs": 4}, "'speckle_pairs' of a Preset takes 1, 2 or 3.* got 4"),
    ({"speckle_pairs": -1}, "'speckle_pairs' of a Preset takes 1, 2 or 3"),
    ({"speckle_pairs": 1.5}, "'speckle_pairs' of a Preset takes a whole number; got 1.5"),
    ({"speckle_pairs": True}, "'speckle_pairs' of a Preset takes a whole number"),
    # a number below 0 where 0 says that a rule is off, or that nothing is taken away
    (
        {"tail_by_calibre_um": -37.5},
        "'tail_by_calibre_um' of a Preset takes a number of 0 or more; got -37.5",
    ),
    ({"tail_by_calibre_um": math.inf}, "'tail_by_calibre_um' of a Preset takes a finite"),
    (
        {"scatter_inset_um": -1.0},
        "'scatter_inset_um' of a Preset takes a number of 0 or more; got -1.0",
    ),
    ({"scatter_inset_um": -1e6}, "'scatter_inset_um' of a Preset takes a number of 0 or"),
    ({"scatter_inset_um": -1e-12}, "'scatter_inset_um' of a Preset takes a number of 0 or"),
]


@pytest.mark.parametrize("changes, message", NOT_A_FORM)
def test_preset_refuses_a_form_that_is_not_one_of_its_words_and_a_number_below_0(
    changes: Dict[str, Any], message: str
) -> None:
    before = copy.deepcopy(PRESETS["triton_6mm"])

    with pytest.raises(ValueError, match=message):
        preset("triton_6mm", **changes)
    with pytest.raises(ValueError, match=message):
        dataclasses.replace(PRESETS["triton_6mm"], **changes)

    assert PRESETS["triton_6mm"] == before


def test_the_scale_of_a_noise_zone_does_not_shrink_with_the_tissue() -> None:
    zone = PRESETS["angiovue_3mm"].noise[1]

    for growth in (-0.016, -1e-9):
        with pytest.raises(
            ValueError, match="'scale_per_um' of a Noise takes a number of 0 or more"
        ):
            dataclasses.replace(zone, scale_per_um=growth)
    with pytest.raises(ValueError, match="'scale_per_um' of a Noise takes a finite number"):
        dataclasses.replace(zone, scale_per_um="0.016")
    assert dataclasses.replace(zone, scale_per_um=0.016).scale_per_um == 0.016


def test_a_preset_made_without_preset_is_held_to_the_same() -> None:
    reference = PRESETS["angiovue_3mm"]

    with pytest.raises(ValueError, match="'speckle_cv' of a Preset takes a finite number"):
        dataclasses.replace(reference, speckle_cv="0.4")
    with pytest.raises(ValueError, match="'name' of a Preset takes text; got 3"):
        dataclasses.replace(reference, name=3)
    made = dataclasses.replace(reference, slabs={"only": an_intermediate_slab()}, a_scans=8.0)

    assert type(made.a_scans) is int
    with pytest.raises(TypeError, match="cannot be changed"):
        made.slabs["another"] = an_intermediate_slab()


# ----------------------------------------------------------------------------
# the evidence
# ----------------------------------------------------------------------------
def test_every_number_of_every_preset_has_its_evidence_and_no_other_has() -> None:
    """Every number of a preset but those of a form that is off in it: a rule that does
    not act has nothing to give evidence for."""
    assert list(EVIDENCE) == NAMES
    for name in NAMES:
        held = numbers_of(PRESETS[name])
        with_evidence = [place for place in held if has_evidence(place, held)]
        assert sorted(EVIDENCE[name]) == sorted(with_evidence), name
        # every field of the preset, by itself or through its records
        for field in dataclasses.fields(Preset):
            places = [place for place in EVIDENCE[name] if place.split(".")[0] == field.name]
            off = getattr(PRESETS[name], field.name) == OFF.get(field.name, NOT_GIVEN)
            assert bool(places) != off, (name, field.name)


@pytest.mark.parametrize("name", NAMES)
def test_an_entry_begins_with_the_kind_of_its_number(name: str) -> None:
    for place, entry in EVIDENCE[name].items():
        assert isinstance(entry, str)
        assert re.match(r"[PDFEA]: \S", entry), (place, entry)
        assert entry == entry.strip() and "  " not in entry and "{" not in entry, place
        assert entry.endswith("."), (place, entry)


@pytest.mark.parametrize("name", NAMES)
def test_a_fitted_number_and_a_start_value_name_their_data_and_their_statistic(
    name: str,
) -> None:
    for place, entry in EVIDENCE[name].items():
        if entry[0] not in "FE":
            continue
        assert "Data: " in entry or "Experiment: " in entry, (place, entry)
        assert "Statistic: " in entry, (place, entry)
        if "Data: " in entry:
            data = entry.split("Data: ")[1].split("Statistic: ")[0]
            sets = f"ROSE-1|Edmond|AROMA|{SET_OF_THE_TRITONS}|Sacconi et al. 2020"
            assert re.search(sets, data), (place, data)
        # the statistic is said, not only announced
        assert len(entry.split("Statistic: ")[1]) > 20, (place, entry)


@pytest.mark.parametrize("name", NAMES)
def test_an_entry_that_names_rose_holds_its_citation_and_the_part_of_the_set(
    name: str,
) -> None:
    for place, entry in EVIDENCE[name].items():
        if "ROSE" not in entry:
            continue
        assert f"ROSE-1 (Ma et al. 2021, {ROSE_DOI})" in entry, (place, entry)
        assert entry.count("ROSE") == entry.count(ROSE_DOI), (place, entry)
        for mention in entry.split(f"{ROSE_DOI})")[1:]:
            assert mention.startswith(
                (", all 39 scans", ", training folder, 30 scans")
            ), place
        # what was measured on all scans, nine of which are a test part, is not final
        if "all 39 scans" in entry:
            assert "of which 9 are its test folder" in entry, (place, entry)
            assert "start value until it is measured again on the 30 scans" in entry, place


def test_the_numbers_that_rest_on_all_scans_of_rose_are_known() -> None:
    """``rests_on_all_scans`` gives them, for whoever hands pictures of a preset on: by
    the words of the evidence, in the order of the preset."""
    on_all_scans = {name: sorted(rests_on_all_scans(name)) for name in NAMES}
    for name in NAMES:
        by_the_words = [
            place for place, entry in EVIDENCE[name].items() if "all 39 scans" in entry
        ]
        assert rests_on_all_scans(name) == tuple(by_the_words), name
    assert [len(places) for places in on_all_scans.values()] == [23, 4, 1, 1, 0, 0, 0, 0]
    for no_preset in ("angiovue", "optovue_rtvue_xr", "", None, PRESETS["plex_3mm"]):
        with pytest.raises(ValueError, match="PRESETS has") as refusal:
            rests_on_all_scans(no_preset)  # type: ignore[arg-type]
        with pytest.raises(ValueError) as of_preset:
            preset(no_preset)  # type: ignore[arg-type]
        assert str(refusal.value) == str(of_preset.value)
        assert all(known in str(refusal.value) for known in NAMES)
    # the seven numbers of each zone; the bounds of a zone are those of a slab
    of_the_zones = [
        f"noise.{zone}.{number}"
        for zone in (0, 1)
        for number in (
            "family",
            "scale",
            "offset",
            "cells_min",
            "cells_per_um",
            "corr_fast_px",
            "corr_slow_px",
        )
    ]

    assert on_all_scans["angiovue_3mm"] == sorted(
        [
            "smooth_px",
            "speckle_cv",
            "speckle_corr",
            "removal_residue",
            "slabs.deep.gain",
            "slabs.all.gain",
            "display.white",
            "display.levels",
            "display_gain_sd",
            *of_the_zones,
        ]
    )
    # what another preset carries from it
    assert on_all_scans["angiovue_6mm_hd"] == sorted(
        ["removal_residue", "slabs.deep.gain", "slabs.all.gain", "display_gain_sd"]
    )
    assert on_all_scans["triton_3mm"] == on_all_scans["triton_6mm"] == ["slabs.all.gain"]
    assert on_all_scans["plex_3mm"] == on_all_scans["plex_6mm"] == []
    for name in NAMES[1:]:
        for place in on_all_scans[name]:
            assert "carried from angiovue_3mm" in EVIDENCE[name][place], (name, place)


def test_the_reference_speed_of_the_flow_response_is_assumed_on_every_preset() -> None:
    for name in NAMES:
        assert EVIDENCE[name]["flow_v_ref"].startswith("A: "), name


def test_the_kinds_of_the_numbers() -> None:
    """Of the six presets of the tables, a letter for each in their order; and the kind
    of a number of the seventh is that of ``plex_3mm``, or E where it was set anew by one
    of the searches or by readers, or is the place at which its two single slabs meet, or D for
    the two bounds of the noise zones that follow from its
    slabs, or F for the step of the drift, which was read on the rows of the pictures, whose
    two other numbers are assumed, and for the spread of the gain of two scans, which was read
    on the pairs of pictures one by one. Of its grey ground in patches the share of the slab
    that is lumen at most places was counted, and how far the ground looks about itself and
    the size of its grain are assumed."""
    kinds = {
        place: "".join(EVIDENCE[name][place][0] for name in OF_THE_TABLES)
        for place in EVIDENCE["angiovue_3mm"]
    }
    of_plex, of_matched = (
        {place: entry[0] for place, entry in EVIDENCE[name].items()}
        for name in ("plex_3mm", "plex_3mm_matched")
    )
    of_the_rows = {"motion.drift_um": "F", "motion.drift_even": "A", "motion.drift_back": "A"}
    of_the_rows |= dict.fromkeys(OF_THE_LOOKS, "F")
    of_the_ground = {"veil.reach_um": "A", "veil.lumen": "D", "veil.grain": "A"}
    # and of the eighth that of the seventh, or F where it was fitted or read on the exports, but
    # for the spread of the gain, which was tried, for the bounds of the noise zones, and for the
    # numbers of its last setting, which are start values
    assert {place: entry[0] for place, entry in EVIDENCE[THE_EXPORT].items()} == {
        **{place: kind for place, kind in of_matched.items() if place not in OFF_ON_EXPORTS},
        **dict.fromkeys(EXPORTED, "F"),
        **dict.fromkeys(OF_THE_ZONES, "D"),
        **dict.fromkeys(OF_THE_LAST_SETTING, "E"),
        "display_gain_sd": "E",
    }
    assert of_matched == {
        **of_plex,
        **dict.fromkeys(MATCHED, "E"),
        **dict.fromkeys(OF_THE_ZONES, "D"),
        **of_the_rows,
        **of_the_ground,
    }

    assert kinds["flow_alpha_per_ms"] == "PPPPPP"
    assert kinds["interscan_ms"] == "PPDDDD"
    assert kinds["repeats"] == "PPPPPA"
    assert kinds["beam_fwhm_um"] == "PPAAAA"
    assert kinds["overlap_b"] == "PDEDED"
    assert kinds["scan_duty"] == kinds["scatter_inset_um"] == "AAAAAA"
    assert kinds["speckle_cv"] == kinds["looks_max"] == kinds["speckle_depth_um"] == "EEEEEE"
    assert kinds["speckle_corr"] == kinds["smooth_px"] == "FFFFFF"
    assert kinds["tail_weight"] == kinds["removal_residue"] == "FFFFFF"
    # the forms: assumed, but for the pairs of a look, which follow from two repeats
    assert kinds["look_law"] == kinds["looks_rule"] == kinds["tail_by_calibre_um"] == "AAAAAA"
    assert kinds["speckle_pairs"] == "DDAAAD"
    assert kinds["noise.0.scale_per_um"] == kinds["noise.1.scale_per_um"] == "AAAAAA"
    assert kinds["slabs.deep.gain"] == "EEEEEE"
    assert kinds["slabs.all.gain"] == "EEEEAA"
    for number in ("family", "scale", "offset", "cells_min", "corr_fast_px", "corr_slow_px"):
        assert kinds[f"noise.0.{number}"] == kinds[f"noise.1.{number}"] == "FFFFFF"
    assert kinds["noise.0.cells_per_um"] == kinds["noise.1.cells_per_um"] == "DDDDDD"
    assert kinds["motion.event_rate"] == "EEEEEE"
    assert kinds["motion.strip_rate"] == "EEAAAA"
    assert kinds["motion.bright_share"] == kinds["motion.dark_share"] == "EEEEEE"
    assert kinds["motion.bright_strength"] == "AAFFAA"
    assert kinds["motion.hold_lines"] == kinds["motion.blink_lines"] == "AAAAAA"
    assert kinds["motion.raise_share"] == kinds["motion.raise_mean"] == "AAFFAA"
    assert kinds["display.white"] == "EFAAEF"
    assert kinds["display.white_percentile"] == "AAEEAA"
    assert kinds["display.white_grey"] == "AAFFAA"
    assert kinds["display.gamma"] == "AAAAAA"
    assert kinds["display.levels"] == "FFAAAA"
    assert kinds["display.jpeg_quality"] == "AAFFAA"
    assert kinds["display.local_background"] == "AAAAEE"
    assert kinds["display.row_offset_removal"] == "AAAAFF"
    assert kinds["display_gain_sd"] == "FFDDFF"


@pytest.mark.parametrize("name", NAMES)
def test_a_number_that_a_fit_is_to_set_is_marked_as_a_start_value(name: str) -> None:
    for place, entry in EVIDENCE[name].items():
        # a start value from an experiment says so in its first words
        assert entry.startswith("E: start value") == (entry[0] == "E"), (place, entry)
    for place in TO_BE_FITTED:
        if name in NOT_FITTED.get(place, ()):
            assert "start value" not in EVIDENCE[name][place], (place, EVIDENCE[name][place])
        elif (
            name == THE_EXPORT
            and place in EXPORTED
            and place not in (*OF_THE_LAST_SETTING, "display_gain_sd")
        ):
            assert EVIDENCE[name][place].startswith(
                "F: fitted, with 30 other numbers of the camera together"
            ), place
        else:
            assert "start value" in EVIDENCE[name][place], (place, EVIDENCE[name][place])


def test_a_number_that_is_carried_from_another_preset_is_the_number_of_that_preset() -> None:
    carried = 0
    for name in NAMES:
        held = numbers_of(PRESETS[name])
        for place, entry in EVIDENCE[name].items():
            source = re.search(r"[Cc]arried from (\w+)", entry) or re.search(
                r"[Hh]olds the values? of (\w+)", entry
            )
            if source and source.group(1) in NAMES:
                assert source.group(1) != name, (name, place)
                assert held[place] == numbers_of(PRESETS[source.group(1)])[place], (
                    name,
                    place,
                )
                carried += 1

    assert carried >= 20


# ----------------------------------------------------------------------------
# the evidence of the forms, and what a preset must not be taken to claim
# ----------------------------------------------------------------------------
THE_FORMS = (
    "look_law",
    "speckle_pairs",
    "looks_rule",
    "tail_by_calibre_um",
    "noise.0.scale_per_um",
    "noise.1.scale_per_um",
)
RAW_VOLUME_DOI = "doi:10.6084/m9.figshare.30334420.v1"
# The numbers that the description of the instrument names as start values of
# experiments, by preset.
NAMED_AS_START_VALUES = {
    "angiovue_3mm": ("speckle_cv", "looks_max"),
    "triton_3mm": (
        "speckle_cv",
        "overlap_b",
        "motion.event_rate",
        "motion.bright_share",
        "motion.dark_share",
    ),
    "plex_3mm": ("speckle_cv", "overlap_b", "display.local_background"),
}
# What an entry may say with the word "fitted" without naming a fit of numbers that was
# made: a fit that is yet to be made, and the surface that a device fits to a layer.
NO_FIT_THAT_WAS_MADE = ("to be fitted", "not fitted", "surface fitted to")


def names_a_fit(entry: str, of_a_number: bool = False) -> bool:
    """Whether an entry names a fit of numbers on pictures, made or expected; with
    ``of_a_number``, whether it says that a number was fitted."""
    text = entry.lower()
    for phrase in NO_FIT_THAT_WAS_MADE:
        text = text.replace(phrase, "")
    return bool(re.search(r"\bfitted\b" if of_a_number else r"\bfit(s|ted)?\b", text))


def test_every_form_of_every_preset_has_its_evidence() -> None:
    """Six places more for every preset, each of the kind that its number is: none of
    them fitted and none read on the raw volume, since every preset holds the form with
    which its numbers were set. The seventh preset carries them from ``plex_3mm``, but for
    the calibre by which the weight of a tail rises, a number of a search, and has
    thirty-five more for the twenty forms that it has on. The eighth has the other law of a
    look, chosen on scans as the device saves them, and forty-four more for the twenty-eight forms
    that it has on."""
    counts = [len(entries) for entries in EVIDENCE.values()]
    assert counts == [80, 80, 80, 80, 84, 84, 119, 128] and sum(counts) == 735
    for name in NAMES:
        entries = {
            place: entry.removesuffix(" Carried from plex_3mm.")
            for place, entry in EVIDENCE[name].items()
        }
        assert set(THE_FORMS) <= set(entries)
        # the kind of a number that is read on a raw volume stands before no entry
        assert not [place for place, entry in entries.items() if entry.startswith("R")]

        law = entries["look_law"]
        # the raw volume with its citation, and no number of it: beside the citation the entry
        # holds no digit, but for the counts on the saved scans on which the last one was chosen
        assert RAW_VOLUME_DOI in law and "Jie et al." in law
        without_citation = re.sub(r"\(Jie et al\.[^)]*\)", "", law)
        assert without_citation != law
        if name == THE_EXPORT:
            assert law.startswith("F: weibull, ") and AROMA in law
            assert re.findall(r"\d+\.\d", without_citation.split(" Data: ")[0]) == [
                "12.4",
                "2.1",
                "21.7",
                "9.4",
            ]
        else:
            assert law.startswith("A: lognormal") and "Weibull" in law
            assert not re.search(r"\d", without_citation)
        # no other entry names that volume
        assert [
            place
            for place, entry in entries.items()
            if "figshare" in entry or "raw OCT volume" in entry
        ] == ["look_law"]

        pairs = entries["speckle_pairs"]
        if name == THE_EXPORT:
            assert pairs.endswith("reads them, and its speckle was fitted with them.")
        else:
            assert pairs.endswith("Not read under the law lognormal.")
        assert pairs.startswith("D: 1: " if PRESETS[name].repeats == 2 else "A: 3: ")
        assert entries["looks_rule"].startswith("A: plus_one: ")
        assert "is open" in entries["looks_rule"]
        for place in THE_FORMS[3:]:
            if place not in MATCHED or name not in OF_SIDE_TREES:
                assert entries[place].startswith("A: 0: off. "), (name, place)
        for zone in (0, 1):
            assert "no law of the instrument" in entries[f"noise.{zone}.scale_per_um"]
        assert entries["noise.1.scale_per_um"] == entries["noise.0.scale_per_um"]


def test_no_start_value_of_an_experiment_is_said_to_be_fitted() -> None:
    """A start value from an experiment may say that it is to be fitted, which is what
    it is for, and never that it was."""
    start_values = 0
    for name in NAMES:
        for place, entry in EVIDENCE[name].items():
            if entry.startswith("E: "):
                assert not names_a_fit(entry, of_a_number=True), (name, place, entry)
                start_values += 1
    assert start_values > 50
    for name, places in NAMED_AS_START_VALUES.items():
        for place in places:
            assert EVIDENCE[name][place].startswith("E: start value"), (name, place)
    # the reading finds the claim where there is one
    assert names_a_fit("F: Data: a set. Fitted in an earlier form.", of_a_number=True)
    assert names_a_fit("F: with the fitted mean of 0.03.", of_a_number=True)
    assert not names_a_fit("E: start value. To be fitted on ridges.", of_a_number=True)
    assert not names_a_fit("A: 1; not fitted and not rendered.")
    assert not names_a_fit("P: above the surface fitted to the pigment epithelium.")
    assert names_a_fit("E: start value: none. A fit is expected to end above 0.")


@pytest.mark.parametrize("name", ["plex_3mm", "plex_6mm"])
def test_no_number_of_a_plex_elite_preset_is_given_as_supported_by_a_fit(name: str) -> None:
    """The two presets hold numbers that were fitted on real pictures in an earlier
    form of the chain. None of them is given as a number that a fit supports: wherever
    an entry names a fit, the number is a start value, and a fit that was made is the
    one of that earlier form."""
    with_a_fit = {
        place: entry for place, entry in EVIDENCE[name].items() if names_a_fit(entry)
    }

    assert len(with_a_fit) >= 15
    for place, entry in with_a_fit.items():
        assert "start value" in entry, (place, entry)
        if names_a_fit(entry, of_a_number=True):
            assert "earlier form of the chain" in entry, (place, entry)
    # and a number that is of the kind F without being a start value was read off the
    # pictures, not fitted
    read = [
        place
        for place, entry in EVIDENCE[name].items()
        if entry.startswith("F: ") and "start value" not in entry
    ]
    assert read == ["display_gain_sd"] and "display_gain_sd" not in with_a_fit


# ----------------------------------------------------------------------------
# the evidence of the slabs and of the grid of the PLEX Elite presets
# ----------------------------------------------------------------------------
# What the entries of the slab rule name: the manual in which the maker prints the rule,
# for the sister device; the two articles that give it in print for the PLEX Elite 9000;
# and the two that say of the algorithm behind the real pictures the one thing and the
# other. The entries stand at the six bounds that are cut by the rule.
AROMA = "AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"
CIRRUS_MANUAL = "CIRRUS HD-OCT User Manual, Models 500, 5000, 2660021159751 Rev. A 2015-08"
THE_RULE_IN_PRINT = (
    "under its Review Software v1.6.0.21130, Hong et al. 2020, doi:10.1111/aos.14327,",
    "under 'v1.7 (Native seg)', Kleerekooper et al. 2020, doi:10.3389/fneur.2020.604049:",
)
THE_ALGORITHM_IN_PRINT = (
    "that it uses this rule, Garg et al. 2022, doi:10.1016/j.xops.2022.100144,",
    "that it has a multilayer segmentation, Aweidah et al. 2024, doi:10.3390/jcm13226879;",
)
NOT_ESTABLISHED = (
    "the manual of the PLEX Elite 9000 was not seen;",
    f"the pictures of {AROMA} are slabs of the cloud algorithm Macular Density v0.7.3 of "
    "the maker, of which print says both,",
    "the record of the set gives its slabs by names of layers ('superficial, from the top "
    "of internal limiting membrane to the bottom of the inner plexiform layer'; 'deep, "
    "from the top of inner plexiform layer to the bottom of outer plexiform layer') and "
    "prints neither number of the rule, nor how those layers are found;",
    "how far the surface fitted to the pigment epithelium lies above Bruch's membrane is "
    "the share that the layer model assumes.",
)
CUT_BY_THE_RULE = (
    "slabs.superficial.top",
    "slabs.superficial.bottom",
    "slabs.deep.top",
    "slabs.deep.bottom",
    "slabs.all.top",
    "slabs.all.bottom",
)
# The citation of a data set as the README of an OCTA data set finds it in an entry: in
# brackets, after the name of the set.
IN_BRACKETS = r"\(([^()]*doi:[^()]*)\)"


@pytest.mark.parametrize("name", ["plex_3mm", "plex_6mm"])
def test_the_evidence_of_the_zeiss_slab_rule_names_what_was_seen_and_what_was_not(
    name: str,
) -> None:
    """The slabs of a PLEX Elite preset are cut by the older rule of the Zeiss software.
    Its entry names the sources that were held, the manual of the sister device with
    its number, its revision and its pages and two articles with their DOIs, gives the
    two numbers of the rule as the surfaces have them, and says what is not established,
    the use of the rule on the real pictures behind the preset among it."""
    entries = EVIDENCE[name]
    rule = entries["slabs.superficial.bottom"]
    assert [place for place, entry in entries.items() if entry == rule] == list(
        CUT_BY_THE_RULE
    )
    assert rule.startswith("P: the older rule of the Zeiss software, which its maker prints")
    assert f"for the sister device ({CIRRUS_MANUAL}, pages 7-25 to 7-28)" in rule
    for said in (*THE_RULE_IN_PRINT, *THE_ALGORITHM_IN_PRINT):
        assert said in rule, said
    # the letter of the entry is that of the two numbers and of nothing more
    assert (
        "The letter holds for these two numbers, not for their use on the real pictures "
        "behind this preset. Not established: " in rule
    )
    not_established = rule.split("Not established: ")[1]
    for said in NOT_ESTABLISHED:
        assert said in not_established, said
    assert not_established.endswith(NOT_ESTABLISHED[-1])
    # the two numbers of the entry are those of the surfaces: 110 um above the surface
    # fitted to the pigment epithelium, and 70 % of the thickness from the inner surface
    (above_um,) = re.findall(
        r"(\d+) um above the surface fitted to the pigment epithelium \(ZEISS_OPL\)", rule
    )
    (share,) = re.findall(
        r"below the inner surface by (\d+) % of the thickness from the inner surface to "
        r"there \(ZEISS_IPL\)",
        rule,
    )
    assert (above_um, share) == ("110", "70")
    made = surfaces.flat({"ILM": -30.0, "RPE": 290.0})
    outer = float(made.boundary("ZEISS_OPL", 0.0, 0.0))
    assert outer == 290.0 - float(above_um)
    cut = float(made.boundary("ZEISS_IPL", 0.0, 0.0))
    assert cut - -30.0 == pytest.approx(float(share) / 100.0 * (outer - -30.0), abs=1e-9)
    # no entry of the preset names the record of the set for a rule that it does not print
    assert not [
        place for place, entry in entries.items() if "as the record of" in entry
    ], name
    # an article is cited without brackets: in brackets stands the citation of a data
    # set, by which the README of a data set lists the real sets behind its numbers
    assert re.findall(IN_BRACKETS, rule) == [AROMA.split("(")[1].rstrip(")")]


@pytest.mark.parametrize("name", ["plex_3mm", "plex_6mm"])
def test_the_bottom_of_the_retina_slab_of_a_plex_elite_preset_is_assumed(name: str) -> None:
    """The slab of the whole retina begins at the inner surface, as the record of the
    real pictures has it, and ends at the surface fitted to the pigment epithelium,
    where no page that was seen ends it: the entry of its bottom is of the kind A, and
    says what the record and the manual of the sister device do say."""
    entries = EVIDENCE[name]
    rule = PRESETS[name].slabs["retina"]
    assert (rule.top, rule.bottom) == (("ILM", 0.0), ("RPE", 0.0))
    top, bottom = entries["slabs.retina.top"], entries["slabs.retina.bottom"]

    assert top == (
        "P: the slab of the whole retina begins at the inner surface: the record of "
        f"{AROMA} has its slab of the retina from the top of the internal limiting membrane."
    )
    assert bottom.startswith("A: assumed: the surface fitted to the pigment epithelium. No ")
    assert (
        f"the record of {AROMA} has its slab of the retina reach to the bottom of Bruch's "
        "membrane minus 41 microns" in bottom
    )
    assert bottom.endswith(
        "the older preset of the maker ends its slab of the whole retina 70 um above the "
        f"surface fitted to the pigment epithelium ({CIRRUS_MANUAL}, page 7-27)."
    )
    kinds = "".join(
        entries[f"slabs.retina.{number}"][0]
        for number in ("top", "bottom", "removal", "gain")
    )
    assert kinds == "PAAA"
    for entry in (top, bottom):
        assert re.findall(IN_BRACKETS, entry) == [AROMA.split("(")[1].rstrip(")")]


def test_the_evidence_of_the_grid_of_plex_3mm_says_what_was_read_and_what_is_printed() -> (
    None
):
    """The pattern of ``plex_3mm`` has 300 A-scans a side, and its pictures as many
    pixels. That is what the files of the real pictures of the pattern have; the record
    of their set and the paper on it print two other numbers, and the entries say all
    three."""
    record = PRESETS["plex_3mm"]
    assert (record.a_scans, record.b_scans, record.export_pixels) == (300, 300, 300)
    read = (
        f"Read on the files of {AROMA}: the pictures of 79 scans of 3 mm graded Good are "
        "300 x 300 pixels. The record of the set prints 216 x 216 pixels for a scan of 3 "
        "mm, and the title of Table 4 of its data paper, Szwarcberg et al. 2026, "
        "doi:10.1159/000551126, 256 x 256."
    )
    for place, kind in (("a_scans", "P"), ("export_pixels", "D")):
        entry = EVIDENCE["plex_3mm"][place]
        assert entry.startswith(f"{kind}: ") and read in entry, place
        (on_the_files,) = re.findall(r"are (\d+) x (\d+) pixels", entry)
        assert on_the_files == (str(record.export_pixels),) * 2
        assert re.findall(IN_BRACKETS, entry.split("Read on the files")[1]) == [
            AROMA.split("(")[1].rstrip(")")
        ]
        # the two other presets of that module say what they said, and the entry of
        # plex_3mm says it as well
        for other in ("angiovue_6mm_hd", "plex_6mm"):
            without = EVIDENCE[other][place]
            assert "AROMA" not in without and "Read on the files" not in without
            assert entry.replace(f" {read}", "") == without, (place, other)


@pytest.mark.parametrize(
    "name, by_kind",
    [("plex_3mm", [14, 8, 18, 11, 33]), ("plex_3mm_matched", [12, 9, 7, 57, 34])],
)
def test_the_kinds_of_the_numbers_of_plex_3mm_are_those_that_the_document_counts(
    name: str, by_kind: List[int]
) -> None:
    """``docs/model.md`` counts the entries of ``plex_3mm`` by their kinds, in the order
    published, derived, fitted or read, start values of experiments and assumed, and
    those of the preset that is made of it. The bottom of its slab of the whole retina
    is among the assumed."""
    kinds = [entry[0] for entry in EVIDENCE[name].values()]
    counted = [kinds.count(letter) for letter in "PDFEA"]
    assert counted == by_kind and sum(counted) == len(kinds)
    model = " ".join((REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8").split())
    (stated,) = re.findall(
        rf"of the {len(kinds)} of `{name}`, (\d+), (\d+), (\d+), (\d+) and (\d+)\.", model
    )
    assert [int(count) for count in stated] == counted


# The five papers with the published pictures behind plex_3mm_matched, each by the first
# name of its authors, its year and its DOI.
PUBLISHED_PICTURES = {
    "Sacconi et al. 2020": "doi:10.1038/s41598-019-57034-1",
    "Singer et al. 2020": "doi:10.1371/journal.pone.0233871",
    "Terheyden et al. 2020": "doi:10.1371/journal.pone.0230260",
    "Kawai et al. 2021": "doi:10.1167/tvst.10.13.16",
    "Zheng et al. 2026": "doi:10.1167/iovs.67.10.16",
}


# What the entry of a number of each search says of its statistic, after the slab on whose
# pictures the search was made.
STATISTICS = {
    "superficial": (
        "the greys, the correlation of the greys, the grain of the dark centre, the "
        "brightness along single capillaries and the lines beside the dark centre of five "
        "published pictures of PLEX Elite 9000 at 3 x 3 mm."
    ),
    "deep": (
        "some 250 numbers of the greys, of the texture between 0.026 and 0.16 mm, of the "
        "grain of the dark centre and its directions, of the brightness and the lines by "
        "their distance from the rim of that centre and of the ground between the vessels, "
        "also against the superficial picture, of four published pairs of pictures of PLEX "
        "Elite 9000 at 3 x 3 mm, the superficial and the deep one of one scan each, from "
        "these articles but that of Kawai et al."
    ),
    "superficial, the camera alone": (
        "the brightness and the grain of the dark centre of the superficial picture by the "
        "distance from its rim, how alike neighbouring pixels are there, the ground beside "
        "wide vessels, the spectrum of the tissue along and across the rows, the level and "
        "the percentiles of the greys, the lines by their brightness, the share of the "
        "variance by wavelength, how the bright branches fill the field, the waves of the "
        "ground between them and the clusters of the grain, 133 numbers, each as the "
        "difference of the means over the spread of the four pictures."
    ),
    "deep, the camera alone": (
        "some 500 numbers, each as the difference of the means over the spread of the four "
        "pairs: the greys of the deep picture by the distance from the rim of its dark centre "
        "and by the brightness of the superficial picture at the same place, how the fine "
        "structure of the one goes with that of the other, the share of black and the "
        "brightest greys within the dark centre, its grain, how long and how wide that is and "
        "how it hangs together, the share of the variance by wavelength, the lines by their "
        "brightness and one by one, the shapes of what is brighter than a rank of the greys, "
        "and the greys far from the fovea; and in the search also how the ground between the "
        "vessels goes with the superficial picture and how evenly a line goes on. On all nine "
        "eyes the distance by the 500 numbers is 0.87 of those spreads, where the numbers that "
        "this preset had before give 1.13 on the same scans. Those numbers and the deep bed of "
        "before gave 0.81 together, and readers, AI vision models, called none of 24 of their "
        "pictures real and 7 of 24 of those of this camera with the deep bed of 27 December, "
        "where both lay beside published ones (docs/validation.md, 7.9): the distance chooses "
        "the camera of a bed and does not say how real a picture looks."
    ),
}
# What stands behind every entry that speaks of the nine eyes of those experiments, and behind
# no other: they are not the eyes that their seeds give now, but for those with which the
# camera of the deep slab was set and the two slabs were cut.
THE_NINE_EYES = (
    " The nine eyes are those that their seeds gave before 27 December 2026, when the template "
    "of the growth engine began to lean round the fovea."
)
THE_NINE_EYES_OF_THAT_DAY = (
    " The nine eyes are those that their seeds give since 27 December 2026, with the deep bed "
    "that was set on that day, which is not the one of now, and with one brightness for all "
    "vessels."
)
EXPERIMENTS = {
    "superficial": (
        "a search over the settings of bed and camera together, on pictures of the "
        "superficial slab"
    ),
    "deep": (
        "a search over the settings of bed and camera together, on pictures of the deep slab"
    ),
    "superficial, the camera alone": (
        "a search over the noise of the inner zone and the display alone, on scans of the "
        "superficial slab of nine eyes of the model with side trees"
    ),
    "deep, the camera alone": (
        "a search over what the removal of projections does to the deep slab, over the noise "
        "of the outer zone and over the background and the speckle of that slab, on scans of "
        "four of nine eyes of the model with side trees. It began from the numbers that this "
        "preset had before, which had been looked for in the same way on eyes with another "
        "deep bed, and went on by steps along the linear answer of the pictures to the "
        "numbers together"
    ),
}


def test_the_matched_preset_is_plex_3mm_with_the_numbers_of_four_searches() -> None:
    """``plex_3mm_matched`` is ``plex_3mm`` but for its name and for the numbers of one
    table of the module, which are those of the table of this file. Each of these has an
    entry of its own. Most are start values of an experiment, with its statistic, with the
    five papers whose published pictures it was held against, their DOIs and their terms,
    and with what is no number of it: two searches over bed and camera together, on pictures
    of the superficial slab and, for the looks that an A-scan sees, on pictures of the deep
    one, and two over the camera alone, on finished scans of nine eyes and of four of nine.
    Two numbers of the inner noise are of a count and of no search. The likeness of the
    speckle is of readers, AI vision models, who put versions of the model in order, and its
    entries say what they put before what. Where the two slabs meet, what the removal
    of projections does to the deep one, what more readers chose on pictures of the deep one, the
    drift of the eye and how far two scans lie apart,
    tests below hold. Every other entry is that of ``plex_3mm`` and says that the
    number is carried from it; the entries of the slab rule of the device say
    beside it what of that rule the preset has, and that of the rate of the events what the
    drift makes of them. To the randomiser the preset brings the spread of its black, which
    follows from that black, that of its speckle, the least gain of its display and the shape
    of its motion (``tests/test_octa_randomise.py``)."""
    matched, plex = PRESETS["plex_3mm_matched"], PRESETS["plex_3mm"]
    assert presets._SET_ANEW == MATCHED
    held, before = numbers_of(matched), numbers_of(plex)
    differing = {place for place, value in held.items() if before.get(place) != value}
    records = {"gaps", "uneven", "veil"}
    assert differing <= {"name", *MATCHED} and set(before) - set(held) == records
    assert held == {
        **{p: v for p, v in before.items() if p not in records},
        **MATCHED,
        "name": matched.name,
    }
    assert presets.terms("plex_3mm_matched") is None
    assert "plex_3mm_matched" not in NONCOMMERCIAL
    assert list(presets.RANDOMISER["plex_3mm_matched"]) == [
        "black_shift_sd",
        "speckle_sd",
        "display_gain_least",
        "motion_shape",
    ]
    assert presets.RANDOMISER["plex_3mm"] == presets.RANDOMISER["plex_6mm"] == {}

    entries = EVIDENCE["plex_3mm_matched"]
    for place, entry in entries.items():
        of_now = place in (*OF_THE_DEEP_CAMERA, THE_CUT, THE_TOP)
        said = THE_NINE_EYES_OF_THAT_DAY if of_now else THE_NINE_EYES
        alone = entry.removesuffix(said)
        assert (alone != entry) == ("nine eyes" in alone), place
    entries = {
        place: entry.removesuffix(THE_NINE_EYES).removesuffix(THE_NINE_EYES_OF_THAT_DAY)
        for place, entry in entries.items()
    }
    more_is_said = []
    for place, entry in entries.items():
        if place == "name":
            assert entry.startswith("A: ") and "plex_3mm" in entry
        elif place not in MATCHED:
            carried = f"{EVIDENCE['plex_3mm'][place]} Carried from plex_3mm."
            assert entry.startswith(carried), place
            more_is_said += [place] * (entry != carried)
    # of the rule of the device the preset has the bottom of the deep slab and of the slab
    # of both complexes, and its entries at the bounds that it keeps say so
    of_the_rule = [place for place in CUT_BY_THE_RULE if place not in MATCHED]
    assert more_is_said == [*of_the_rule, "motion.event_rate"] and len(of_the_rule) == 4
    for place in of_the_rule:
        assert entries[place].endswith(
            " Of this rule the preset has the end of the deep slab and of the slab of both "
            "complexes (ZEISS_OPL) as it is. Where its superficial slab ends and where its "
            "deep one begins have entries of their own."
        )
    assert held["slabs.deep.bottom"] == held["slabs.all.bottom"] == ("ZEISS_OPL", 0.0)
    # the drift hides three quarters of the breaks that the events leave without it, and the entry
    # has what the line detector finds with it and without it
    of_the_events = entries["motion.event_rate"]
    assert "breaks per picture along rows: 0.365 found against 0.58" in of_the_events
    found = re.search(
        r"Under the drift of this preset the line detector finds a quarter of these breaks: "
        r".* side trees .* with 48 events in all\) ([\d.]+) breaks per picture along rows, "
        r"where the same events without the drift give ([\d.]+) and the drift without them "
        r"none\.",
        of_the_events,
    )
    assert found
    under_the_drift, without_it = (float(number) for number in found.groups())
    assert 0.21 < under_the_drift / without_it < 0.29 and under_the_drift < 0.58
    model = " ".join((REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8").split())
    of_the_document = re.search(
        r"with 48 events in all: \d+ breaks, ([\d.]+) a picture, with the drift; \d+, "
        r"([\d.]+) a picture, for the same events without it",
        model,
    )
    assert of_the_document and of_the_document.groups() == found.groups()
    offsets = "display.row_offset_removal"
    for search, places, with_more in (
        ("superficial", OF_THE_SUPERFICIAL_SEARCH, {"gaps.soft", offsets}),
        ("deep", OF_THE_DEEP_SEARCH, set()),
        (
            "superficial, the camera alone",
            OF_THE_UPPER_CAMERA,
            {
                "noise.0.scale",
                "noise.0.offset",
                "noise.0.thin_power",
                "display.background_wide",
                "display.black",
                "display.white",
                "display.gamma",
                "display.local_background",
            },
        ),
        ("deep, the camera alone", OF_THE_DEEP_CAMERA, {*OF_THE_DEEP_CAMERA}),
    ):
        of_the_search = {place: entries[place] for place in places}
        for place, entry in of_the_search.items():
            assert entry.startswith("E: start value. "), place
            experiment, data = entry.split("Experiment: ")[1].split(". Data: ")
            assert experiment == EXPERIMENTS[search], place
            data, statistic = data.split(". Statistic: ")
            assert statistic == STATISTICS[search], place
            if "alone" in search:
                assert_the_pairs_are_named(data)
            else:
                assert_the_published_pictures_are_cited(data)
        # what is said beside a search: what a number is, what asks for it, what the search
        # held or did not look for
        assert {
            place
            for place, entry in of_the_search.items()
            if not entry.startswith("E: start value. Experiment: ")
        } == with_more, search
    for place in OF_A_COUNT:
        found, by_what = entries[place].split("Experiment: ")
        assert found.startswith("E: start value. ") and " count" in found, place
        experiment, data = by_what.split(". Data: ")
        assert experiment == (
            "one count on pictures of nine eyes of the model with side trees, with this rule "
            "and without it, and no search"
        )
        data, statistic = data.split(". Statistic: ")
        assert_the_pairs_are_named(data)
        assert statistic == "that number of the grain within the dark centre."
    held = [
        name for name, entry in entries.items() if "held this number where it is" in entry
    ]
    assert held == ["gaps.soft"]
    assert "The search held this number at 0 and did not look for" in entries[offsets]
    assert MATCHED[offsets] == 0.0 < before[offsets]
    # what readers chose: which pictures they put in order, what those differed in, beside
    # which real ones, and what they put before what, in so many of their twelve orders
    of_readers = {
        **dict.fromkeys(
            OF_THE_SPECKLE,
            (
                "superficial",
                "how alike the speckle of neighbouring A-scans is",
                ["ten", "nine"],
            ),
        ),
    }
    for place, (slab, what, orders) in of_readers.items():
        assert entries[place].startswith("E: start value. "), place
        experiment, data = entries[place].split("Experiment: ")[1].split(" Data: ")
        assert experiment.startswith(
            f"four AI vision models put versions of the {slab} picture of each of three eyes "
            f"of the model, which differ in {what}"
        )
        data, statistic = data.split(". Statistic: ")
        assert_the_published_pictures_are_cited(data)
        assert re.findall(r"in (\w+)(?: of twelve|\.)", statistic)[: len(orders)] == orders
    # the two numbers have one reading, and each says what it is
    (reading,) = {entries[place].split("Experiment: ")[1] for place in OF_THE_SPECKLE}
    assert len({entries[place] for place in OF_THE_SPECKLE}) == len(OF_THE_SPECKLE), reading


def assert_the_pairs_are_named(data: str) -> None:
    """That what an entry says of its data names the five papers, as the test below has it,
    and of them the four that have both pictures of one scan."""
    cited, pairs = data.split(", of which ")
    said, more = pairs.split(": ")
    assert said.startswith(
        "the pairs of pictures, the superficial and the deep one of one scan each, of "
    )
    assert re.findall(r"\w+ et al\. \d{4}", said) == [
        name for name in PUBLISHED_PICTURES if not name.startswith("Kawai")
    ]
    assert_the_published_pictures_are_cited(f"{cited}: {more}")


def assert_the_published_pictures_are_cited(data: str) -> None:
    """That what an entry says of its data names the five papers with the published
    pictures and has one citation for them, in one pair of brackets, with their DOIs and
    their terms, and says that no picture is in the package."""
    (cited,) = re.findall(IN_BRACKETS, data)
    assert re.findall(r"doi:[^;]+", cited) == list(PUBLISHED_PICTURES.values())
    names = data.split(" (")[0]
    assert re.findall(r"\w+ et al\. \d{4}", names) == list(PUBLISHED_PICTURES)
    assert cited.endswith("each published under CC BY 4.0")
    assert data.endswith(
        "numbers of those pictures alone, and no picture of them, are in the package"
    )


# A number of a text with the least and the greatest behind it in brackets.
WITH_ITS_RANGE = r"(-?[\d.]+) \((-?[\d.]+) to (-?[\d.]+)\)"


def test_the_cut_of_the_matched_preset_is_no_finding_on_its_device() -> None:
    """The two single slabs of ``plex_3mm_matched`` meet above the place of the published rule
    of its device, and the two noise zones with them. The entry of either bound is a start
    value. It has how the deep picture goes with the superficial one at the rim of the dark
    centre: in the published pairs, in the nine eyes of now with this cut, whose mean lies
    within the range of the pairs or nearer to it than to the last, and in nine eyes of the day
    on which the cut was chosen, with it and as they were cut before, whose mean has the other
    sign. It has the size of that dark centre
    in both kinds, and says that whether the model or the rule is at fault is not known."""
    entries = EVIDENCE["plex_3mm_matched"]
    surface, offset = MATCHED[THE_CUT]
    assert surface == "ZEISS_IPL" and offset == -16.0
    assert {MATCHED[place] for place in (THE_TOP, *OF_THE_ZONES)} == {MATCHED[THE_CUT]}

    (entry,) = {entries[THE_CUT], entries[THE_TOP]}
    assert entry.startswith(
        "E: start value. The superficial slab ends, and the deep one begins, 16 um above the "
        "place that the published rule of the device gives (ZEISS_IPL), by which plex_3mm cuts."
    )
    read = re.search(
        rf"is {WITH_ITS_RANGE} in the four published pairs and {WITH_ITS_RANGE} in the nine "
        rf"eyes with this cut\. When the cut was chosen, on nine eyes with the vessels of that "
        rf"day, it was {WITH_ITS_RANGE} with it, and {WITH_ITS_RANGE} with a deep slab that "
        r"began 45 um above the rule",
        entry,
    )
    assert read
    pairs, eyes, that_day, before = (
        [float(number) for number in read.groups()[k : k + 3]] for k in (0, 3, 6, 9)
    )
    for mean, least, most in (pairs, eyes, that_day, before):
        assert least < mean < most
    assert before[0] < 0 < pairs[1] and before[2] < pairs[1]
    for of_the_cut in (eyes, that_day):
        assert abs(of_the_cut[0] - pairs[0]) < 0.4 * abs(before[0] - pairs[0])
    read = re.search(
        rf"has {WITH_ITS_RANGE} mm\^2 in the four pairs and {WITH_ITS_RANGE} in the nine eyes\.",
        entry,
    )
    assert read
    numbers = [float(number) for number in read.groups()]
    assert abs(numbers[0] - numbers[3]) < 0.15
    assert (
        "Whether the layers of the model are too thin, or the device cuts otherwise than by "
        "the published rule, is not known." in entry
    )
    data = entry.split(" Data: ")[1].split(". Statistic: ")[0]
    assert_the_pairs_are_named(data)
    ends, begins = (entries[place] for place in OF_THE_ZONES)
    assert ends.startswith("D: the end of the superficial slab of this preset: ")
    assert begins.startswith("D: the top of the deep slab of this preset, so that this slab ")


def test_what_the_deep_slab_shows_was_compared_on_pairs_of_pictures_of_one_scan() -> None:
    """What the removal of projections does to the deep slab, the noise of that slab and the
    grey about the feet of its venules were looked for by a search against four of the
    published papers, those that have the superficial and the deep picture of one scan. Every
    entry says what asks for the number, and what the four pairs and nine eyes of the model
    have of it: the 97th percentile of the deep picture at seven steps of the brightness of the
    superficial one falls from step to step in both kinds;
    under a bright vessel above, the dark centre of the model has the black of the pairs more
    nearly than it had without the rule by which the haze fades. None of them says anything of
    what the device does, and the line on the removal among those that the preset does not
    claim says the same."""
    entries = {
        place: EVIDENCE["plex_3mm_matched"][place].split(" Experiment: ")[0]
        for place in OF_THE_DEEP_CAMERA
    }

    seven = r"(\d\.\d\d(?:, \d\.\d\d){5} and \d\.\d\d)"
    text = entries["removal_loss"]
    assert "the 97th percentile of the deep picture over its mean" in text
    read = re.search(
        rf"{seven} in the mean of the four pairs, and {seven} in that of the nine eyes\.",
        text,
    )
    assert read
    of_the_pairs, of_the_model = (
        [float(number) for number in re.findall(r"\d\.\d\d", read.group(part))]
        for part in (1, 2)
    )
    for of_it in (of_the_pairs, of_the_model):
        assert of_it == sorted(of_it, reverse=True)
    for real, made in zip(of_the_pairs, of_the_model):
        assert abs(real - made) < 0.8
    for cause in (
        "no finding on what the device does: that it subtracts a share of the slab above",
        "that a vessel shades what lies under it",
        "which of them it is has not been measured.",
    ):
        assert cause in entries["removal_loss"]

    # where the haze fades, by the black under a bright vessel above in the dark centre
    read = re.search(
        r"where the superficial one has vessels already: ([\d.]+) in the mean of the four "
        r"pairs, ([\d.]+) in the nine eyes if the haze, and a grey copy of these vessels that "
        r"the preset had then \(removal_grey\), do not fade, and ([\d.]+) as they do\.",
        entries["removal_near"],
    )
    assert read
    pairs, whole, now = (float(number) for number in read.groups())
    assert whole < now <= pairs and pairs - now < 0.6 * (pairs - whole)
    # what the noise under a wide vessel is worth, by the numbers of the search
    read = re.search(
        r"in units of the spread between the pairs, is ([\d.]+) with this rule, ([\d.]+) "
        r"without it and ([\d.]+) with the level alone\.",
        entries["removal_noise"],
    )
    assert read
    whole, without, level_alone = (float(number) for number in read.groups())
    assert whole < without < level_alone
    without_the_removal, with_every_rule = without, whole
    # the background of its own stands in the place of the narrow one of the display, by the
    # brightest greys beside the dark centre
    read = re.search(
        r"the 97th percentile of the greys within 0\.3 mm outside the dark centre is ([\d.]+) "
        r"times the mean of the tissue with the narrow background of the superficial slab, "
        r"([\d.]+) times with this one and ([\d.]+) times in the published pictures\.",
        entries[ITS_BACKGROUND],
    )
    assert read
    with_that, now, pairs = (float(number) for number in read.groups())
    assert with_that < min(now, pairs) and abs(pairs - now) < 0.5 * (pairs - with_that)
    assert "treats its slabs differently is assumed" in entries[ITS_BACKGROUND]

    # the ground between the vessels is grey again where the noise goes with their flow
    read = re.search(
        rf"its median over the mean of the picture is {WITH_ITS_RANGE} in the four deep "
        rf"pictures, ([\d.]+) in the nine eyes without the rule and {WITH_ITS_RANGE} with it\.",
        entries[BESIDE_FLOW],
    )
    assert read
    real, least, most, without, now, *_ = (float(number) for number in read.groups())
    assert least <= without < now < real < most
    assert "noisier where blood flows beside it is assumed" in entries[BESIDE_FLOW]
    # but the haze does the same, and beside it the rule is worth little
    read = re.search(r"any more \(([\d.]+) without it for ([\d.]+)\)", entries[BESIDE_FLOW])
    assert read and float(read.group(2)) == with_every_rule
    assert 0.0 < float(read.group(1)) - with_every_rule < 0.02
    # the haze: how the ground goes with the superficial picture, the ground itself and the
    # greys on the wide vessels above, each in the pairs, without the rule and with it
    haze = entries[ITS_HAZE]
    read = re.search(
        r"by a correlation of ([\d.]+), ([\d.]+), ([\d.]+) and ([\d.]+) in the four pairs, "
        r"([\d.]+) in the mean of the nine eyes without the rule and ([\d.]+) with it",
        haze,
    )
    assert read
    *of_pairs, bare, hazy = (float(number) for number in read.groups())
    mean = sum(of_pairs) / 4
    assert abs(hazy - mean) < 0.3 * abs(bare - mean) and min(of_pairs) < bare < hazy
    read = re.search(
        rf"over the mean of the picture is {WITH_ITS_RANGE}, ([\d.]+) and ([\d.]+); and that "
        rf"of the greys on the wide vessels above, over the mean of the tissue, "
        rf"{WITH_ITS_RANGE}, ([\d.]+) and ([\d.]+)\.",
        haze,
    )
    assert read
    ground, _, _, bare, hazy, wide, _, _, bare_on, hazy_on = (
        float(number) for number in read.groups()
    )
    assert (ground, hazy) == (real, now) and abs(hazy - ground) < 0.3 * (ground - bare)
    assert bare_on < wide < hazy_on and hazy_on - wide < 0.6 * (wide - bare_on)
    assert "which it is has not been measured." in haze
    # the stronger speckle of the deep slab breaks its lines
    read = re.search(
        rf"the mean of the tissue {WITH_ITS_RANGE} of the length lies in connected pieces of "
        rf"more than 0\.6 mm in the four pictures, {WITH_ITS_RANGE} in the nine eyes with one "
        rf"speckle for both slabs and {WITH_ITS_RANGE} with this one\.",
        entries[ITS_SPECKLE],
    )
    assert read
    of_four, _, longest, one, _, _, two, *_ = (float(number) for number in read.groups())
    assert abs(two - of_four) < 0.4 * (one - of_four) and one > longest
    assert "is the stronger, is assumed" in entries[ITS_SPECKLE]
    # the grain is as long for its width as that of the published pictures, and was rounder
    three_times = r"([\d.]+), ([\d.]+) and ([\d.]+) times"
    read = re.search(
        rf"the pieces are {three_times} as long as they are wide in the mean of the four "
        rf"pictures, {three_times} in the nine eyes and {three_times} in the same "
        r"eyes with round grains",
        entries["noise.1.strokes_px"],
    )
    assert read
    numbers = np.array([float(number) for number in read.groups()]).reshape(3, 3)
    assert (np.abs(numbers[1] - numbers[0]) <= 0.07).all()
    assert (numbers[0] - numbers[2] > 2 * (numbers[0] - numbers[1])).all()
    assert "What in the device draws its grain out has not been measured." in (
        entries["noise.1.strokes_px"]
    )
    # what the rule of the strokes is worth, by the numbers of the search
    read = re.search(r"is ([\d.]+) without the rule\.", entries["noise.1.strokes_px"])
    assert read and float(read.group(1)) > without_the_removal
    # next to nothing of this noise is cut off: its offset lies near the most that its skew
    # takes below the mean, and fewer than one place in 10,000 lies below it
    k = MATCHED["noise.1.skew"]
    spread = math.sqrt(math.exp(2 * k**2) - math.exp(k**2))
    lowest = -math.exp(0.5 * k**2) / spread
    share = MATCHED["noise.1.offset"] / MATCHED["noise.1.scale"]
    said = re.search(
        r"It is ([\d.]+) times the scale, .* no farther than ([\d.]+) of the scale below it: "
        r"so next to nothing of this noise is cut off at 0",
        entries["noise.1.offset"],
    )
    assert said and float(said.group(2)) == round(-lowest, 1)
    assert float(said.group(1)) == round(share, 1)
    below = math.log(math.exp(0.5 * k**2) - share * spread) / k
    assert 0.5 * math.erfc(-below / math.sqrt(2)) < 1e-4

    # a tail is of the wide vessels: in the dark centre, where capillaries alone lie above, it
    # is hardly there
    read = re.search(
        rf"{WITH_ITS_RANGE} in the four pairs and {WITH_ITS_RANGE} in the nine eyes\.",
        entries["tail_by_calibre_um"],
    )
    assert read
    pairs_have, eyes_have = (
        [float(number) for number in read.groups()[k : k + 3]] for k in (0, 3)
    )
    assert pairs_have[1] < eyes_have[0] < pairs_have[0] < 0.1
    assert "with which length, these pictures do not tell" in entries["tail_by_calibre_um"]
    assert "they hardly ask for the rule any more" in entries["tail_by_calibre_um"]
    assert "A search had returned 0.112." in entries["removal_residue"]
    assert "held this number at 0." in entries["removal_residue"]
    assert MATCHED["removal_residue"] == 0.0
    for place, what in (
        ("noise.1.scale", "the grain of the dark centre of the deep picture"),
        ("noise.1.offset", "the grey of the dark centre of the deep picture"),
    ):
        read = re.search(
            rf"{what} over the mean of the tissue: {WITH_ITS_RANGE} in the four pairs and "
            rf"{WITH_ITS_RANGE} in the mean of the nine eyes\.",
            entries[place],
        )
        assert read, place
        numbers = [float(number) for number in read.groups()]
        (mean, least, most), (made, *_) = numbers[:3], numbers[3:]
        assert least < mean < most and least < made < most
    three = r"([\d.]+), ([\d.]+) and ([\d.]+)"
    read = re.search(
        rf"{three} within 40 um, at 40 to 80 and at 80 to 120 um in the mean of the four pairs, "
        rf"{three} in that of the nine eyes without it and {three} with it\.",
        entries[AT_THE_FEET],
    )
    assert read
    numbers = [float(number) for number in read.groups()]
    of_the_four, bare_ones, greyed = numbers[:3], numbers[3:6], numbers[6:]
    for each in (of_the_four, bare_ones, greyed):
        assert each == sorted(each, reverse=True)
    for real, bare, made in zip(of_the_four, bare_ones, greyed):
        assert bare < real and abs(real - made) < 0.7 * (real - bare)

    # the clusters of the grain, by how the share of black goes from window to window
    for zone, pictures, eyes, with_it in (
        (0, "four superficial pictures", "nine eyes of the model", "in the nine eyes"),
        (1, "four pairs", "the nine eyes", "with it"),
    ):
        entry = EVIDENCE["plex_3mm_matched"][f"noise.{zone}.clusters"]
        read = re.search(
            rf"{WITH_ITS_RANGE} in the {pictures}, ([\d.]+) in {eyes} without "
            rf"it and ([\d.]+) {with_it}\.",
            entry,
        )
        assert read
        mean, least, most, without, now = (float(number) for number in read.groups())
        assert without < least < mean < most and without < now < mean

    # and what the preset does not claim says the same of the removal, and names the grey
    (line,) = [line for line, _ in NOT_CLAIMED if "what its removal of projections" in line]
    assert "and grey between its own vessels there" in line
    assert "and what leaves the grey, has not been measured" in line
    for cause in (
        "subtracts a share of the slab above",
        "vessel shades what lies under it",
        "removal rejects what it cannot tell from a tail",
    ):
        assert cause in entries["removal_loss"] and cause in line, cause


def test_the_noise_of_the_superficial_slab_is_set_by_the_course_of_its_dark_centre() -> None:
    """The entries of the noise of the inner zone and of the wide background say how the grain
    of the dark centre goes from its rim inwards, at five distances: in the published pictures
    it grows, in nine eyes of the model as they were before it fell, and in the nine eyes with
    these numbers it grows and lies nearer to the published ones in the mean of the five. Those
    of the white and of the narrow background say what the greys of the tissue are: their median
    over their mean and the length of the lines of middle brightness, which in the pictures as
    they were before lay outside the range of the published ones and lie near their mean now.
    """
    entries = EVIDENCE["plex_3mm_matched"]
    five = r"(\d\.\d\d(?:, \d\.\d\d){3} and \d\.\d\d)"
    for place in ("noise.0.scale", "noise.0.offset", "display.background_wide"):
        read = re.search(
            rf"its mean over that of the tissue is {five} within 40 um of the rim, .*"
            rf"nine eyes of the model went the other way, {five}; the nine eyes have {five}\.",
            entries[place],
        )
        assert read, place
        real, before, now = (
            [float(number) for number in re.findall(r"\d\.\d\d", part)]
            for part in read.groups()
        )
        assert real == sorted(real) and now == sorted(now) and before[0] > before[-1]
        apart = [
            sum(abs(made - published) for made, published in zip(of, real)) / len(real)
            for of in (before, now)
        ]
        assert apart[1] < 0.5 * apart[0]
    for place in ("display.white", "display.local_background"):
        read = re.search(
            rf"their median is {WITH_ITS_RANGE} of their mean in the four pictures, "
            rf"{WITH_ITS_RANGE} in nine eyes of the model .* before and {WITH_ITS_RANGE} in the "
            rf"nine eyes, .* have {WITH_ITS_RANGE}, {WITH_ITS_RANGE} and {WITH_ITS_RANGE} mm per",
            entries[place],
        )
        assert read, place
        numbers = [float(number) for number in read.groups()]
        for first in (0, 9):
            real, before, now = (numbers[first + k : first + k + 3] for k in (0, 3, 6))
            assert before[2] < real[1] and real[1] < now[0] < real[2], place
    assert PRESETS["plex_3mm_matched"].noise[0].scale_per_um == 0.0


def test_two_spreads_of_the_matched_preset_are_those_of_the_published_pairs() -> None:
    """The gain of a scan of ``plex_3mm_matched`` and its speckle are drawn with a spread that
    was read on the four published pairs of pictures, each pair by itself. (That of the gains
    is smaller after the least gain; tests/test_octa_randomise.py holds it.) Either entry
    has the four factors, whose logarithms have the number as their standard deviation,
    names the pairs and their terms, and says that the pictures were exported in four
    articles. Under ``plex_3mm``, whose gain was read on scans of one clinic, two scans
    lie far closer together."""
    of_the_gain = EVIDENCE["plex_3mm_matched"]["display_gain_sd"]
    of_the_speckle = presets.RANDOMISER_EVIDENCE["plex_3mm_matched"]["speckle_sd"]
    brought = presets.RANDOMISER["plex_3mm_matched"]["speckle_sd"]
    held = {name: PRESETS[name].display_gain_sd for name in ("plex_3mm", "plex_3mm_matched")}
    for entry, number in ((of_the_gain, held["plex_3mm_matched"]), (of_the_speckle, brought)):
        assert entry.startswith("F: start value. How far the ")
        data, statistic = entry.split(" Data: ")[1].split(". Statistic: ")
        assert_the_pairs_are_named(data)
        assert "lie nearest to those of one pair" in statistic
        said = re.search(
            r"of the four pairs are ([\d.]+), ([\d.]+), ([\d.]+) and ([\d.]+) times the "
            r"nominal one\. These are pictures of four articles, and how each was exported is "
            r"not known: the number is the spread of what is published\. Scans that one clinic "
            r"exports in one way lie closer together\.$",
            statistic,
        )
        assert said
        factors = np.array([float(factor) for factor in said.groups()])
        assert np.log(factors).std(ddof=1) == pytest.approx(number, abs=0.003)
    assert held["plex_3mm"] < 0.2 * held["plex_3mm_matched"]


def test_what_the_matched_preset_says_of_readers_and_of_dark_scans_is_in_the_documents() -> (
    None
):
    """What the preset must not be taken to claim names how often readers called its scans and
    published pictures real, in either slab: the numbers of the last test of each in the table
    of docs/validation.md, 7.9, on eyes of its own, and that the vessels have changed
    since. And the greys of two scans that were too dark, beside those of the published
    pictures, which the entry of its least gain has, stand in docs/model.md, 13.6."""
    documents = {
        name: " ".join((REPOSITORY / "docs" / name).read_text(encoding="utf-8").split())
        for name in ("model.md", "validation.md")
    }
    (line,) = [
        text
        for text, holds_for in presets.NOT_CLAIMED
        if holds_for == ("plex_3mm_matched",) and "Readers, AI vision models, called" in text
    ]
    said = re.search(
        r"called (\d+) of 32 superficial and (\d+) of 32 deep scans of other such eyes real, and "
        r"(\d+) and (\d+) of 32 published pictures of the two slabs, and told the deep ones "
        r"apart\. The vessels of the package have changed since that test \(section 7\.12 there\)",
        line,
    )
    of_the_table = re.findall(
        r"\| (superficial|deep) \| scans as the package draws them([^|]*)\| ([^|]+) "
        r"\| (\d+) of 32 \| (\d+) of 32 \|",
        documents["validation.md"],
    )
    last = of_the_table[-2:]
    assert said and [slab for slab, *_ in last] == ["superficial", "deep"]
    assert all(
        "of 29 December" in what and "(432 to 458)" in eyes for _, what, eyes, *_ in last
    )
    of_the_model, published = zip(*(row[-2:] for row in last))
    assert said.groups() == (*of_the_model, *published)

    entry = presets.RANDOMISER_EVIDENCE["plex_3mm_matched"]["display_gain_least"]
    greys = re.search(
        r"with gains of 0\.48 and 0\.60 the axes of the superficial vessels 30 to 45 um wide had "
        r"a mean grey of (\d+) and (\d+); in the four published superficial pictures it is "
        r"(\d+) to (\d+)\.",
        entry,
    )
    assert greys
    one, other, least, most = greys.groups()
    assert (
        f"with a mean of {one} and {other} on the axes of those of 30 to 45 um in two such "
        f"scans, for {least} to {most} in the four published superficial pictures"
        in documents["model.md"]
    )


def test_the_drift_of_the_matched_preset_was_read_on_the_rows_of_the_pictures() -> None:
    """The step of the drift was read on the published pictures that the search read, by the
    measure of the package for the lines of a picture, and its entry has what that measure
    gave: along the rows for two distances and across them for five, and nothing in common
    for the columns. It says of which four pictures the numbers are and what the fifth
    gives, at which size the pictures were read, and what pictures of the preset give at
    that size and as they are exported: nearer to the published numbers at that size but for
    the second distance along the rows, and across the rows about them at that size and above
    them as they are exported, by how much. The two other numbers are assumed. The B-scans
    over which the steps are evened are 0, where a search had returned a number that evens
    nothing. Of the share that is taken back the entry says that those
    distances hardly tell it from none: over five rows a walk of which a few hundredths
    are taken back at every row lies as far aside of the mean of its neighbours as one
    that is left alone, to a hundredth or two."""
    entries = EVIDENCE["plex_3mm_matched"]
    step, even, back = (entries[f"motion.drift_{part}"] for part in ("um", "even", "back"))
    assert step.startswith("F: start value. Data: the pictures of ")
    (cited,) = re.findall(IN_BRACKETS, step.split(" Statistic: ")[0])
    assert re.findall(r"doi:[^;]+", cited) == list(PUBLISHED_PICTURES.values())
    statistic = step.split(" Statistic: ")[1]
    measure = re.search(r"\((\w+) of (vnv/\w+\.py)\)", statistic)
    assert measure and measure.group(2) == "vnv/octa_measures.py"
    assert callable(getattr(octa_measures, measure.group(1)))
    numbers = [float(number) for number in re.findall(r"0\.\d{3}", statistic)]
    published, at_that_size, as_exported = numbers[:7], numbers[7:14], numbers[14:]
    assert published == [0.068, 0.085, 0.080, 0.129, 0.127, 0.110, 0.102]
    as_exported = as_exported[:7]
    assert len(as_exported) == len(published) == len(at_that_size)
    nearer = [
        abs(printed - real) < abs(exported - real)
        for real, printed, exported in zip(published, at_that_size, as_exported)
    ]
    assert nearer == [True, False, True, True, True, True, True]
    assert "come nearer to those numbers, but for the second, when" in statistic
    farther = re.search(
        r"across the rows they lie within (0\.\d{3}) pixels of the published ones in the one "
        r"way, and farther aside by (0\.\d{3}) to (0\.\d{3}) in the other",
        statistic,
    )
    assert farther
    within, *by = [float(number) for number in farther.groups()]
    of_either = [
        [one - real for one, real in zip(made[2:], published[2:])]
        for made in (at_that_size, as_exported)
    ]
    assert max(abs(aside) for aside in of_either[0]) == pytest.approx(within, abs=1e-9)
    assert [min(of_either[1]), max(of_either[1])] == pytest.approx(by, abs=1e-9)
    # and docs/validation.md has a table of them, each row under its name
    validation = (REPOSITORY / "docs" / "validation.md").read_text(encoding="utf-8")
    table = re.findall(
        r"^\| (four published pictures|the preset[^|]*) \| ([\d. |]+) \|$", validation, re.M
    )
    of_the_table = {
        name: [float(cell) for cell in cells.split(" | ")] for name, cells in table
    }
    of_the_figure, exports, at_rest = list(of_the_table)[1:]
    assert of_the_table["four published pictures"] == published
    assert "sent through the size of a printed figure (1,024, then 333, then" in of_the_figure
    assert of_the_table[of_the_figure] == at_that_size
    assert exports == "the preset, as it is exported"
    assert of_the_table[exports] == as_exported
    assert "at rest" in at_rest and "without the drift such scans give 0.03 to 0.05" in step
    least, most = min(of_the_table[at_rest]), max(of_the_table[at_rest])
    assert (round(least, 2), round(most, 2)) == (0.03, 0.05)
    assert "0.068 and 0.085 along the rows for k = 1 and 2, and 0.080," in statistic
    assert "across them for k = 1 to 5. The columns of the same pictures have" in statistic
    assert "size, resized to 1,024, then to 333 and then to 300 pixels: 0.0" in statistic
    # the four pictures, and the fifth: its pixels are those of its size
    assert "over four of the five pictures, those of 2020 and 2026, in pixels of" in statistic
    of_the_four = [name for name in PUBLISHED_PICTURES if not name.endswith("2021")]
    assert len(of_the_four) == 4 and all(
        name[-4:] in ("2020", "2026") for name in of_the_four
    )
    fifth = re.search(
        r"The fifth picture, that of (Kawai et al\. 2021), stands in its article at (\d+) x "
        r"\2 pixels of ([\d.]+) um, and its rows lie about three times as far aside in um: "
        r"(.*) across them\. So scans differ in their drift, and the numbers of the four "
        r"are no average of scans\.$",
        statistic,
    )
    assert fifth and fifth.group(1) in PUBLISHED_PICTURES
    pixel_um = float(fifth.group(3))
    assert pixel_um == pytest.approx(3000.0 / int(fifth.group(2)), abs=0.05)
    of_the_fifth = [float(number) for number in re.findall(r"0\.\d{2}\b", fifth.group(4))]
    farther = [
        pixel_um * aside / (10.0 * of_four) for aside, of_four in zip(of_the_fifth, published)
    ]
    assert len(farther) == 7 and 2.5 < min(farther) < max(farther) < 4.0
    # the step by the reading alone, and by the search, whose number the preset has
    held = PRESETS["plex_3mm_matched"].motion
    assert (
        "This reading alone gave a step of 2.0 um; the number here is that of the last "
        "search over the settings of the camera. The pictures were read as they stand"
        in statistic
    )

    # an evening over 0.28 B-scans is none: a Gaussian of that sigma, cut and scaled as the
    # drift evens its steps
    assert held.drift_even == 0.0 and even.startswith("A: assumed, 0: ")
    told = re.search(
        r"evening over ([\d.]+) B-scans, which evens nothing: the weights of that Gaussian "
        r"are ([\d.]+) for a step and ([\d.]+) for the one before it and for the one after",
        even,
    )
    assert told
    sigma, centre, beside = (float(number) for number in told.groups())
    weights = np.exp(-0.5 * (np.arange(-4, 5) / sigma) ** 2)
    weights /= weights.sum()
    assert [round(float(weight), 4) for weight in weights[4:6]] == [centre, beside]
    # the README of a data set finds by these words the numbers that a measure of the
    # package read on pictures: the step alone
    words = "line_wander of vnv/octa_measures.py"
    assert words in step and words not in even + back
    assert back.startswith("A: assumed") and "hardly tell this share from 0" in back

    def aside(share: float, k: int) -> float:
        """How far a row lies aside of the mean of the rows k above and below it, root
        mean square, in steps of the walk: of a walk that is left alone sqrt(k / 2), and of
        one of which a share is taken back from what its rows have in common."""
        if share == 0:
            return math.sqrt(k / 2.0)
        kept = 1.0 - share
        return math.sqrt((1.5 + 0.5 * kept ** (2 * k) - 2.0 * kept**k) / (1.0 - kept**2))

    for k in range(1, 6):
        for share in (0.01, 0.02, 0.05):
            assert aside(share, k) == pytest.approx(aside(0.0, k), rel=0.03)


def test_the_document_has_the_numbers_of_the_matched_preset_beside_those_of_plex_3mm() -> (
    None
):
    """``docs/model.md`` has a table of the places at which ``plex_3mm_matched`` differs
    from ``plex_3mm``, with what either has there. Read from the document, its rows are
    the places of ``MATCHED``, each once, with the number of the one preset and with that
    of the other, or with the word that the form of the place is off."""
    model = (REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8")
    from_here = model.index("**A preset that was matched to published pictures.**")
    as_far_as = model.index(
        "**A preset that was fitted on scans as the device exports them.**"
    )
    rows = re.findall(
        r"^\| `([\w.]+)` \| ([^|]+) \| ([^|]+) \|$", model[from_here:as_far_as], re.M
    )

    assert {place: number_word_or_bound(now) for place, _, now in rows} == MATCHED
    assert len(rows) == len(MATCHED)
    of_plex = numbers_of(PRESETS["plex_3mm"])
    for place, before, _ in rows:
        if is_on(place, MATCHED):
            assert before == "off", place
            assert not is_on(place, of_plex), place
        else:
            assert number_word_or_bound(before) == of_plex[place], place


def test_the_document_has_the_numbers_of_the_preset_of_the_exports_beside_the_matched() -> (
    None
):
    """The same for ``plex_3mm_export`` beside ``plex_3mm_matched``, of which it was made. The
    rows are the places of ``EXPORTED`` with the number of either preset, and after them those
    of ``OFF_ON_EXPORTS`` with the number of the matched one and the word that the form is off.
    The text before the table says how many numbers were fitted together, and how many of the
    thirty-six forms are off that the other has on, and how many on that it has off."""
    model = (REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8")
    from_here = model.index(
        "**A preset that was fitted on scans as the device exports them.**"
    )
    as_far_as = model.index("**Three presets carry a notice of their own.**")
    section = model[from_here:as_far_as]
    rows = re.findall(r"^\| `([\w.]+)` \| ([^|]+) \| ([^|]+) \|$", section, re.M)

    assert [place for place, _, _ in rows] == [*EXPORTED, *OFF_ON_EXPORTS]
    of_matched, of_export = numbers_of(PRESETS[THE_MATCHED]), numbers_of(PRESETS[THE_EXPORT])
    for place, before, now in rows:
        if place in (*OFF_IN_MATCHED, *OF_THIS_PRESET_ALONE):
            assert before == "off"
            assert place not in of_matched or not is_on(place, of_matched)
        else:
            assert number_word_or_bound(before) == of_matched[place], place
        if place in OFF_ON_EXPORTS:
            assert now == "off" and not is_on(place, of_export), place
        else:
            assert number_word_or_bound(now) == EXPORTED[place] == of_export[place], place
    assert "veil" in of_export and "veil" not in of_matched
    of_records = {"name", "veil", "sharpness"}
    for place in {*of_matched, *of_export} - {*of_records, *EXPORTED, *OFF_ON_EXPORTS}:
        assert of_matched[place] == of_export[place], place
    words = " ".join(section.split())
    # a form is one word of FORMS, whatever number of places of a preset it has
    of_a_form = {
        place.split(".")[-1] for place in OFF_ON_EXPORTS if not place.startswith("veil.")
    }
    # the power of the thin noise is on in the outer zone of the one and in the inner of the other
    assert len(of_a_form - {"thin_power"}) + 1 == 8
    on_in_this_one_alone = {place.split(".")[-1] for place in OFF_IN_MATCHED}
    assert len(on_in_this_one_alone - {"thin_power", "skew"}) == 5
    assert (
        "with eight of the thirty-six forms off that the other has on, with sixteen on that "
        "the other has off" in words
    )
    assert "over thirty numbers together" in words and "asked for 82 of the 90 rows" in words
    of_the_second = set(EXPORTED) - {
        *OF_THE_FIRST_FIT,
        *OF_THE_FIRST_STEP,
        *CHOSEN_ON_EXPORTS,
        *OF_THE_LAST_SETTING,
    }
    assert len(of_the_second) == 10 and "Ten of its numbers stand." in words
    assert len(OF_THE_LAST_SETTING) == 39 and len(OF_THIS_PRESET_ALONE) == 17
    assert (
        "gave 39 numbers anew, 17 of them of the eleven rules that the preset did not have"
        in words
    )
    assert "so that they are over 31 numbers" in words
    assert "by 231 measures of the two slabs" in words


def test_the_breaks_that_the_exports_keep_are_those_of_the_document() -> None:
    """The drift of ``plex_3mm_export`` hides some of the breaks that its events leave. The entry
    of the rate of the events has how many the line detector finds under that drift, under a
    weaker one and without one, and how many the real scans have; the paragraph on the breaks in
    ``docs/model.md``, 13.10, has the same counts."""
    found = re.search(
        r"finds seven in ten of these breaks: .* (\d+) nominal scans of each with (\d+) events in "
        r"all\) (\d+) breaks along the rows of (\d+) superficial pictures, ([\d.]+) a picture, "
        r"(\d+) with a drift of 1\.0 um and (\d+), ([\d.]+) a picture, without one, where the 79 "
        r"scans have ([\d.]+) a picture\.$",
        EVIDENCE[THE_EXPORT]["motion.event_rate"],
    )
    assert found
    (
        of_an_eye,
        events,
        breaks,
        pictures,
        a_picture,
        weaker,
        without,
        without_a_picture,
        real,
    ) = found.groups()
    assert int(pictures) == 11 * int(of_an_eye)
    assert float(a_picture) == round(int(breaks) / int(pictures), 2)
    assert float(without_a_picture) == round(int(without) / int(pictures), 2)
    assert int(breaks) < int(weaker) < int(without)
    assert round(10 * int(breaks) / int(without)) == 7
    model = " ".join((REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8").split())
    assert (
        f"on {pictures} nominal scans of eleven eyes, with {events} events in all, {breaks} "
        f"breaks, {a_picture} a picture, {weaker} with a drift of 1.0 um and {without}, "
        f"{without_a_picture} a picture, without one. The 79 scans beside which its first fit "
        f"was made have {real} a picture."
    ) in model


# What eight readers at a time said of versions of a picture, as the entries of the evidence
# quote it: the place of an entry, the count of 48 orders that it names, whether the version of
# the row came first or behind, and the first words of the two versions in a row of the tables of
# docs/validation.md, 7.9.
READ_BY_EIGHT = (
    ("slabs.deep.gain", 48, "first", "the signal of the deep slab raised", "its display"),
    ("slabs.deep.gain", 38, "first", "the display of the deep slab brighter", "as it was"),
    ("noise.1.corr_fast_px", 32, "first", "the grain of the dark middle as fine", "that of"),
    ("noise.1.corr_slow_px", 32, "first", "the grain of the dark middle as fine", "that of"),
    ("noise.1.skew", 32, "first", "the grain of the dark middle as fine", "that of"),
    ("speckle_rule", 28, "first", "a speckle that is alike along a row", "as a chain"),
    ("uneven.capillaries", 39, "first", "a brightness of its own for every small", "one for"),
    ("uneven.capillaries", 47, "first", "a wider spread of the brightness", "0.3 with"),
    ("uneven.capillaries", 44, "first", "a still wider spread, 0.1", "0.2 with"),
    ("uneven.capillaries", 45, "behind", "a still wider spread, 0.05", "0.1 with"),
    ("uneven.capillaries", 48, "first", "shares for the part of the intermediate", "for the"),
    ("uneven.capillaries", 42, "first", "the same", "with shares for all"),
    ("uneven.capillaries", 36, "first", "the same", "with weaker shares"),
    ("uneven.venules", 39, "first", "a brightness of its own for every small", "one for"),
    ("uneven.venules", 47, "first", "a wider spread of the brightness", "0.3 with"),
    ("uneven.venules", 44, "first", "a still wider spread, 0.1", "0.2 with"),
    ("uneven.venules", 45, "behind", "a still wider spread, 0.05", "0.1 with"),
    ("uneven.venules", 45, "behind", "the small venules of 0.7 to 1", "of 0.3 to 1"),
    ("uneven.along_um", 47, "first", "a brightness that fades along a line", "one between"),
    ("uneven.along_um", 37, "first", "a brightness that fades within 130 um", "within 250"),
    ("uneven.patches", 47, "first", "the small vessels of one patch of the tissue", "no "),
    ("uneven.patches", 30, "behind", "stronger patches", "0.55 for both"),
    ("veil.level", 44, "first", "a grey ground in patches, 0.035 V", "none"),
    ("veil.level", 48, "behind", "a grey ground of 0.055 V", "of 0.035 V"),
    ("veil.level", 40, "behind", "a grey ground of 0.02 V", "of 0.035 V"),
    ("veil.patches_um", 22, "first", "a grey in patches of 0.2 mm", "of 0.35 mm"),
    ("veil.begins", 22, "first", "a grey in patches of 0.2 mm", "of 0.35 mm"),
    ("gaps.looks", 38, "first", "`gaps.looks` 0.4", "0.578"),
)


def test_the_counts_of_the_readers_in_the_evidence_are_those_of_the_document() -> None:
    """Every "N of 48" in an entry of the evidence stands in ``READ_BY_EIGHT``, in the order of
    the entry, and is the count of its row in a table of ``docs/validation.md``, 7.9: the first
    number of the row where the entry says that the version came before the other, the second
    where it says that it came behind it. No entry of another preset has such a count."""
    validation = (REPOSITORY / "docs" / "validation.md").read_text(encoding="utf-8")
    from_here = validation.index(
        "**From that bed to the bed and the camera of 29 December.**"
    )
    section = validation[from_here : validation.index("*A fault of the drawing.*", from_here)]
    rows = [
        (one, other, (int(first), int(behind)))
        for one, other, first, behind in re.findall(
            r"^\| ([^|]+) \| ([^|]+) \| (\d+) to (\d+) \|$", section, re.M
        )
    ]
    assert len(rows) > 40 and all(first + behind in (47, 48) for *_, (first, behind) in rows)

    quoted = re.compile(r"\b(?:(\d+)|all) of 48\b|\ball (48)\b")
    for name in NAMES:
        for place, entry in EVIDENCE[name].items():
            of_the_table = [row[1:] for row in READ_BY_EIGHT if row[0] == place]
            if name != THE_MATCHED:
                assert not quoted.search(entry), (name, place)
                continue
            found = list(quoted.finditer(entry))
            assert len(found) == len(of_the_table), place
            for match, (count, side, one, other) in zip(found, of_the_table):
                assert int(match[1] or 48) == count, (place, match[0])
                # which of the two words stands the nearest before the count
                words = re.findall(r"\b(before|behind)\b", entry[: match.start()])
                assert words[-1] == {"first": "before"}.get(side, side), (place, match[0])
                (counts,) = (
                    pair for a, b, pair in rows if a.startswith(one) and b.startswith(other)
                )
                assert counts[side == "behind"] == count, (place, one)
    assert {row[0] for row in READ_BY_EIGHT} <= set(EVIDENCE[THE_MATCHED])


def test_what_a_preset_must_not_be_taken_to_claim() -> None:
    """Thirty lines, each with the presets that it holds for: what the trials of the
    forms on real pictures allow to be said of a preset, and seventeen things that follow
    from how the presets were made, eight of them of the one that was matched to
    published pictures, four of which hold for the one that was fitted on exports as well, and
    five of that one alone. Two of what the trials allow stand in two wordings, which between
    them hold for every preset: with the statistics of the real pictures for the presets
    that carry a notice, as the module of those presets has them, and without a number
    for the others. A third does, because the matched preset has its looks of a search.
    Whatever hands pictures of a preset on prints the lines of that preset."""
    assert len(NOT_CLAIMED) == 30
    for line, holds_for in NOT_CLAIMED:
        assert isinstance(line, str) and line.startswith(("that ", "any "))
        assert line.endswith(".") and line == line.strip() and "  " not in line
        assert type(holds_for) is tuple and holds_for
        assert set(holds_for) <= set(NAMES) and len(set(holds_for)) == len(holds_for)
        # a number of a real data set stands with the citation of the set
        if "ROSE" in line:
            assert f"ROSE-1 (Ma et al. 2021, {ROSE_DOI})" in line
            assert "training folder, 30 scans" in line or "all 39 scans" in line
        if SET_OF_THE_TRITONS in line:
            assert RECORD_OF_THE_TRITON_SET in line and TERMS_OF_THE_TRITON_SET in line
        if "raw OCT volume" in line:
            assert RAW_VOLUME_DOI in line
    lines = [line for line, _ in NOT_CLAIMED]
    assert len(set(lines)) == 30

    def of(words: str) -> tuple[str, ...]:
        (found,) = [holds_for for line, holds_for in NOT_CLAIMED if words in line]
        return found

    everyone, angiovue, triton, plex = (
        tuple(NAMES),
        tuple(NAMES[:2]),
        tuple(NAMES[2:4]),
        tuple(NAMES[4:7]),
    )
    assert [holds_for for _, holds_for in NOT_CLAIMED].count(everyone) == 6
    under_the_notice = tuple(NONCOMMERCIAL)
    the_others = tuple(name for name in NAMES if name not in NONCOMMERCIAL)
    assert under_the_notice == ("angiovue_3mm", "triton_3mm", "triton_6mm")
    for words in ("the continuity of a real capillary bed", "'as beaded as real' is one"):
        (without, first), (with_statistics, second) = [
            (line, holds_for) for line, holds_for in NOT_CLAIMED if words in line
        ]
        assert (first, second) == (the_others, under_the_notice)
        # the one names the set of the real pictures and gives their statistics, the
        # other names no set and holds no number
        assert SET_OF_THE_TRITONS in with_statistics and re.search(r"\d", with_statistics)
        assert SET_OF_THE_TRITONS not in without and not re.search(r"\d", without)
        assert "real" in without and "Triton" in without
    assert [line for line in lines if SET_OF_THE_TRITONS in line] == [
        line for line, holds_for in NOT_CLAIMED if holds_for == under_the_notice
    ]
    assert of("pictures chose its count of looks") == everyone
    assert of("its law of a look is what its device does") == everyone
    assert of("that it is fitted") == everyone[:-1]
    assert of("scale_per_um is physics") == everyone
    assert of("grain of wide vessels is known to 0.02") == angiovue
    assert of("any number as supported by a fit on real pictures") == plex
    # the preset that was matched to published pictures: together with the vessels that
    # the package builds with side trees, on pictures of its two single slabs, which meet
    # above the place of the published rule, each at a place of its own, and of which neither
    # shows one bed, with a deep
    # slab that loses a share of its flow to the removal of projections and is left grey
    # there, with a
    # drift that hides its events, and with forms that the trials before did not have. The
    # document that has its pictures beside the published ones is named, and the one that has
    # what each of its slabs holds, what the removal does to the deep one and what the drift
    # does to the events
    matched, export, of_both = (THE_MATCHED,), (THE_EXPORT,), OF_SIDE_TREES
    of_both = tuple(of_both)
    the_six = tuple(OF_THE_TABLES)
    assert of("that looks_max, speckle_depth_um or the weight of the tail were") == the_six
    assert of("that the pictures behind it fix looks_max, speckle_depth_um or") == of_both
    assert of("slabs are the published ones of its device: they are cut as those") == triton
    for um, only in ((16, matched), (23, export)):
        assert of(f"begins, {um} um above the place that the published rule gives") == only
        (preset_name,) = only
        assert PRESETS[preset_name].slabs["deep"].top == ("ZEISS_IPL", -float(um))
    assert (
        of("pictures, five of the superficial and four of the deep slab, from five")
        == matched
    )
    assert of("whoever fits a preset fits it anew") == matched
    assert of("that its likeness to those pictures says anything of others") == matched
    assert of("docs/validation.md, section 7.9") == matched
    assert not any("offsets of rows" in line for line in lines)
    assert of("that either of its two single slabs shows one bed") == of_both
    assert of("(all, retina) were looked at") == matched
    assert of("that its device does what its removal of projections does to the") == of_both
    assert of("that the breaks of its events of motion can all be told in its") == of_both
    assert [holds for line, holds in NOT_CLAIMED if "docs/model.md, section" in line] == [
        of_both,
        of_both,
        of_both,
    ]
    assert of("was found with the forms that this preset has on") == of_both
    # the preset that was fitted on exports: on which scans and beside which vessels, what of
    # them it does not meet, and which slabs were not in the fit; the section that has the rows
    # is named
    assert of("that its fits say anything of scans that were not in them") == export
    assert of("fitted together with the vessels that this package builds with side") == export
    assert (
        of("that the deep picture of an eye with side trees is as open as a real one")
        == export
    )
    assert of("(all, retina) were in the fit") == export
    for sections in ("section 7.11", "sections 7.11 and 7.12"):
        assert of(f"docs/validation.md, {sections}") == export
    # the test folder of ROSE-1 is not unseen for the presets that hold a number of all
    # its scans, and for no other
    assert of("test folder of ROSE-1") == (*angiovue, *triton)
    assert set(of("test folder of ROSE-1")) == {
        name for name in NAMES if rests_on_all_scans(name)
    }
    by_preset = {
        name: sum(name in holds_for for _, holds_for in NOT_CLAIMED) for name in NAMES
    }
    assert by_preset == {
        "angiovue_3mm": 12,
        "angiovue_6mm_hd": 12,
        "triton_3mm": 12,
        "triton_6mm": 12,
        "plex_3mm": 11,
        "plex_6mm": 11,
        "plex_3mm_matched": 19,
        "plex_3mm_export": 18,
    }
    # the line on the law says what the presets hold, and the line on the fits what the
    # evidence says
    assert {name: preset.look_law for name, preset in PRESETS.items()} == {
        name: "weibull" if name == THE_EXPORT else "lognormal" for name in NAMES
    }
    (of_the_law,) = [line for line in lines if "its law of a look" in line]
    assert f"every preset but {THE_EXPORT} holds the log-normal law" in of_the_law
    assert f"Weibull law, which {THE_EXPORT} has" in of_the_law


def the_rows_of_the_exports() -> List[Tuple[str, str, List[float]]]:
    """The table of ``docs/validation.md``, section 7.11: of every row the name of its measure
    (or its words, where it has none), the slab, and its five numbers: the median on the eyes
    2001 to 2008, on twelve others and over the real scans, and the spread between drawn scans
    and between real ones, the last NaN where the document has a dash."""
    validation = (REPOSITORY / "docs" / "validation.md").read_text(encoding="utf-8")
    here = validation.index("### 7.11 A preset fitted on scans as the device exports them")
    table = validation[here : validation.index("**What is not near.**", here)]
    rows, name = [], ""
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not line.startswith("|") or cells[1] in ("Slab", "---"):
            continue
        if cells[0]:
            of_code = re.search(r"`([\w.]+)`\)$", cells[0])
            name = of_code.group(1) if of_code else cells[0]
        numbers = [math.nan if cell == "-" else float(cell) for cell in cells[2:]]
        rows.append((name, cells[1], numbers))
    return rows


def test_what_is_said_of_the_preset_of_the_exports_follows_from_its_table() -> None:
    """``docs/validation.md``, section 7.11, has a table of what pictures of
    ``plex_3mm_export`` measure beside 79 real scans of one device. What is said of it there and
    elsewhere is worked out here from its rows: over how many of the rows of the two single
    slabs both spreads are known, what the one is over the other in the median, and the
    greatest and the least of these quotients that the text names; how much of the dark ground
    closed cells hold, which the preset does not claim to be like a real picture in the deep
    slab; which rows are not near by the rule of 7.1, two robust standard deviations or a tenth
    of the real median, on the eyes 2001 to 2008 and on the twelve others; which are near by
    little; and which are a tenth off where no spread is known. The rows are those that 7.8
    has."""
    rows = the_rows_of_the_exports()
    assert len(rows) == 141 and all(len(numbers) == 5 for _, _, numbers in rows)
    validation = " ".join((REPOSITORY / "docs" / "validation.md").read_text("utf-8").split())
    here = validation.index("### 7.11 A preset fitted")
    said = validation[here : validation.index("### 7.12 Both capillary layers", here)]
    table = {(name, slab): of for name, slab, of in rows}
    (over_the_ridges,) = {name for name, _ in table if name.startswith("brightness of the")}
    single = [row for row in rows if row[1] != "whole retina" and row[2][4] > 0]
    quotients = {(name, slab): of[3] / of[4] for name, slab, of in single}
    assert len(single) == len(quotients) == 81
    in_the_median = sorted(quotients.values())[40]
    assert (
        f"the spread is {in_the_median:.2f} of that between the real ones in the median over the "
        f"{len(single)} rows of the two single slabs for which the table has both" in said
    )
    largest = sorted(quotients, key=quotients.__getitem__)[::-1]
    assert largest[:4] == [
        ("pair_correlation", "deep"),
        ("grey_p25", "deep"),
        ("grey_p25_rel", "deep"),
        ("V", "superficial"),
    ]
    assert (
        "How the deep picture goes with the superficial one varies {:.1f} times as much as in "
        "the real scans, the 25th percentile of its grey {:.1f} times and the plateau V {:.1f} "
        "times;".format(*(quotients[largest[k]] for k in (0, 1, 3))) in said
    )
    dark_places = [quotients[f"gap_distance_{of}_um", "deep"] for of in ("mean", "p90")]
    assert min(quotients.values()) == min(dark_places)
    widths = [quotients["ridge_fwhm_um", slab] for slab in ("deep", "superficial")]
    for of_the_two, words in (
        (dark_places, "lie from the nearest vessel varies {} times as much"),
        (widths, "and the width of its ridges and of the superficial ones {} times."),
    ):
        (alike,) = {f"{quotient:.1f}" for quotient in of_the_two}
        assert words.format(alike) in said

    # the share of the dark ground that closed cells hold, in both columns of the model
    percent = {
        slab: [round(100 * share) for share in table["closed_share", slab][:3]]
        for slab in ("superficial", "deep")
    }
    fewer, more, real = percent["deep"]
    (line,) = [line for line, _ in NOT_CLAIMED if "closed cells hold" in line]
    assert (
        f"closed cells hold {fewer} to {more} % of its dark ground, where the 79 scans have "
        f"{real} %" in line
    )
    assert (
        f"{fewer} to {more} % of its dark ground lies in closed cells, for {real} %" in said
    )
    (of_the_superficial,) = set(percent["superficial"])
    assert (
        f"as open as the real ones, {of_the_superficial} % for {of_the_superficial} %."
        in said
    )
    assert "The five published superficial pictures have 1, 2, 3, 4 and 8 %" in said

    # the two columns of the model: the eyes 2001 to 2008, and the twelve others
    def distances(column: int) -> Dict[Tuple[str, str], Tuple[float, float]]:
        """Of every row with a known spread how far the model is off, in spreads between the
        real scans and as a share of their median; a median of 0 has no such share."""
        return {
            (name, slab): (
                abs(of[column] - of[2]) / of[4],
                abs(of[column] - of[2]) / abs(of[2]) if of[2] else math.inf,
            )
            for name, slab, of in rows
            if not math.isnan(of[4]) and of[column] != of[2]
        }

    of_both = [distances(column) for column in (0, 1)]
    far = [
        {row for row, (spreads, share) in of.items() if spreads > 2.0 and share > 0.1}
        for of in of_both
    ]
    by_little = [
        {row for row, (spreads, share) in of.items() if 1.75 < spreads <= 2.0 and share > 0.1}
        for of in of_both
    ]
    of_the_rows = {
        ("rows_variance_share", slab) for slab in ("superficial", "whole retina", "deep")
    }
    of_the_black = {("grey_black_share", "superficial"), ("grey_p25_rel", "superficial")}
    in_both = {
        ("ring_black_share", "whole retina"),
        ("ridge_beading_cv", "whole retina"),
        ("strand_beading_cv", "whole retina"),
        ("largest_piece_share", "deep"),
        ("spectrum_band_10_12.5", "deep"),
        ("pair_correlation", "deep"),
    }
    assert far[0] == of_the_rows | of_the_black | in_both
    nearer = of_the_black | {("rows_variance_share", "deep")}
    assert "near, but for the black of the superficial picture and the whole rows" in said
    assert nearer <= by_little[1]
    assert far[1] == (far[0] - nearer) | {
        ("closed_share", "deep"),
        ("spectrum_band_0_2", "deep"),
        ("zone_area_mm2", "superficial"),
    }
    of_the_full_picture = [
        ("density", "deep"),
        ("skeleton_mm_per_mm2", "deep"),
        ("closed_share", "deep"),
        ("pair_deep_beside_wide", "deep"),
        (over_the_ridges, "deep"),
    ]
    beading = ("ridge_beading_r1", "superficial")
    assert by_little[0] == {*of_the_full_picture, beading}
    off = [of_both[0][row][0] for row in by_little[0]]
    assert (
        f"Six rows are near by little, {min(off):.1f} to {max(off):.1f} standard deviations off."
        in said
    )
    by_the_tenth_alone = {
        row for row, (spreads, share) in of_both[0].items() if spreads > 2.0 and share <= 0.1
    }
    assert by_the_tenth_alone == {("ridge_beading_cv", "superficial")}
    without_a_spread = [
        (name, slab)
        for name, slab, of in rows
        if math.isnan(of[4]) and of[2] and abs(of[0] - of[2]) > 0.1 * abs(of[2])
    ]
    assert without_a_spread == [
        ("zone_mean", "deep"),
        ("zone_sd", "deep"),
        ("grey_mean_rel", "deep"),
        ("grey_sd", "deep"),
    ]

    # and the numbers of the text are those of the table: of a row the model and the real scans
    def numbers(column: int, *of: Tuple[str, str]) -> List[float]:
        return [table[row][k] for row in of for k in (column, 2)]

    for words, of_the_table in (
        (
            "{:.5f} for {:.5f} in the superficial slab, {:.5f} for {:.5f} in that of the whole "
            "retina and {:.5f} for {:.5f} in the deep one.",
            numbers(
                0,
                ("rows_variance_share", "superficial"),
                ("rows_variance_share", "whole retina"),
                ("rows_variance_share", "deep"),
            ),
        ),
        (
            "Of the superficial picture {:.3f} is at grey 0, for {:.3f}, and the 25th percentile "
            "of its grey is {:.3f} of V, for {:.3f}.",
            numbers(0, ("grey_black_share", "superficial"), ("grey_p25_rel", "superficial")),
        ),
        (
            "In the slab of the whole retina {:.3f} of the ring about the dark middle is black, "
            "for {:.3f}.",
            numbers(0, ("ring_black_share", "whole retina")),
        ),
        (
            "along a capillary ridge, {:.3f} of its mean for {:.3f}, and along a strand, {:.3f} "
            "for {:.3f}.",
            numbers(
                0, ("ridge_beading_cv", "whole retina"), ("strand_beading_cv", "whole retina")
            ),
        ),
        (
            "Its largest connected piece has {:.3f} of the length of the lines, for {:.3f}, and "
            "the band from 10 cycles per mm {:.3f} of its power, for {:.3f}.",
            numbers(0, ("largest_piece_share", "deep"), ("spectrum_band_10_12.5", "deep")),
        ),
        (
            "with a correlation of {:.3f}, for {:.3f}.",
            numbers(0, ("pair_correlation", "deep")),
        ),
        (
            "its share of vessel pixels by the fixed rule ({:.3f} for {:.3f}), the length of "
            "their skeleton ({:.1f} mm per mm2 for {:.1f}), its share of closed cells ({:.3f} for "
            "{:.3f}), its grey beside the wide superficial vessels ({:.1f} for {:.1f}) and the "
            "brightness of its ridges over that of the superficial ones ({:.2f} for {:.2f}).",
            numbers(0, *of_the_full_picture),
        ),
        (
            "neighbouring points along a superficial ridge ({:.3f} for {:.3f}).",
            numbers(0, beading),
        ),
        (
            "the grey of its dark middle ({0:.1f} and {2:.2f} grey levels for {1:.1f} and "
            "{3:.2f}) and those of the whole picture ({4:.3f} for {5:.3f} of V, and {6:.1f} for "
            "{7:.1f}).",
            numbers(0, *without_a_spread),
        ),
        (
            "is the beading of the superficial ridges ({:.3f} for {:.3f}).",
            numbers(0, ("ridge_beading_cv", "superficial")),
        ),
        (
            "Closed cells hold {:.3f} of the dark ground of the deep slab, for {:.3f}; {:.3f} of "
            "its power lies below 2 cycles per mm, for {:.3f}; and the dark middle of the "
            "superficial slab has {:.2f} mm2, for {:.2f},",
            numbers(
                1,
                ("closed_share", "deep"),
                ("spectrum_band_0_2", "deep"),
                ("zone_area_mm2", "superficial"),
            ),
        ),
    ):
        assert words.format(*of_the_table) in said, words


def test_what_two_slabs_show_is_the_same_in_the_module_and_in_the_document() -> None:
    """How much of two beds the single slabs of the two presets for vessels with side trees
    show was counted once, on fields of such eyes. It stands in two places: in the line on them
    of what the presets do not claim, and in a table of ``docs/model.md``, 13.10. The two have
    the same numbers. The slabs of a preset have one border, so that a place of a vessel is in
    the one, in the other or, where its lumen lies on the border, in both: the least of what one
    slab has and what the other has, less what both have, adds up to no more than all of the bed,
    and the greatest to no less. The one that is cut higher has less of either bed in its
    superficial slab."""
    model = (REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8")
    here = model.index(
        "**What the two single slabs of the presets for side trees show of the vessels"
    )
    rows = re.findall(
        r"^\|([^|]*)\| (intermediate|deep|vessels between beds) \| ([^|]+) \| ([^|]+) "
        r"\| ([^|]+) \|$",
        model[here:],
        re.M,
    )
    beds = ["intermediate", "deep", "vessels between beds"]
    assert [bed for _, bed, *_ in rows] == beds * 2
    assert [name.strip(" `") for name, *_ in rows[::3]] == ["plex_3mm_matched", THE_EXPORT]
    assert not any(name.strip() for k, (name, *_) in enumerate(rows) if k % 3)
    table = {
        (("plex_3mm_matched", THE_EXPORT)[k // 3], bed): tuple(shares)
        for k, (_, bed, *shares) in enumerate(rows)
    }
    for bed, shares in table.items():
        spans = [[float(number) for number in share.split(" to ")] for share in shares]
        assert all(span == sorted(span) for span in spans), bed
        superficial, deep, both = spans
        least = superficial[0] + deep[0] - both[-1]
        greatest = superficial[-1] + deep[-1] - both[0]
        assert least <= 100.0 <= greatest, bed

    (line,) = [line for line, _ in NOT_CLAIMED if "either of its two single slabs" in line]
    said = re.search(
        r"In fields of 3 mm at the fovea of (\w+) eyes with side trees (.+) % of the length "
        r"of the intermediate bed is in the superficial slab of plex_3mm_matched, (.+) % in its "
        r"deep one and (.+) % in both, where a lumen lies on the border; for plex_3mm_export it "
        r"is (.+) %, (.+) % and (.+) %. Of the deep bed (.+) % is in the superficial slab of the "
        r"one, all of it about the fovea, and (.+) % in its deep one, and for the other it is "
        r"(.+) % and (.+) % ",
        line,
    )
    assert said
    eyes, *numbers = said.groups()
    matched, export = "plex_3mm_matched", THE_EXPORT
    assert tuple(numbers[:3]) == table[matched, "intermediate"]
    assert tuple(numbers[3:6]) == table[export, "intermediate"]
    assert tuple(numbers[6:8]) == table[matched, "deep"][:2]
    assert tuple(numbers[8:]) == table[export, "deep"][:2]
    higher, lower = (PRESETS[name].slabs["deep"].top[1] for name in (export, matched))
    assert higher < lower
    for bed in beds:
        of_the_higher, of_the_lower = (
            [float(number) for number in table[name, bed][0].split(" to ")]
            for name in (export, matched)
        )
        assert of_the_higher[0] < of_the_lower[0] and of_the_higher[1] < of_the_lower[1], bed
    in_a_line = " ".join(model[here:].split())
    counted_on = re.search(r"Counted once by a script .*? of (\w+) eyes with side", in_a_line)
    assert counted_on and counted_on.group(1) == eyes


def test_the_digest_of_a_preset_is_one_text_for_all_its_fields() -> None:
    digests = {name: digest(PRESETS[name]) for name in NAMES}

    assert all(re.fullmatch(r"[0-9a-f]{64}", text) for text in digests.values())
    assert len(set(digests.values())) == len(NAMES)
    # the rule a second time: SHA-256 of the fields as JSON with sorted keys, without
    # the number of a form where it is what it is when the form is off
    for name in NAMES:
        of_preset = dataclasses.asdict(PRESETS[name])
        records = (of_preset, of_preset["display"], of_preset["motion"], *of_preset["noise"])
        for record in records:
            for form, off in OFF.items():
                if form in record and record[form] == off:
                    del record[form]
        fields = json.dumps(of_preset, sort_keys=True)
        assert digests[name] == hashlib.sha256(fields.encode("utf-8")).hexdigest()
    # the same fields give the same text: of a preset that is made again, of a copy, of
    # a number given in another form, and in a fresh process
    reference = PRESETS["triton_3mm"]
    for same in (
        preset("triton_3mm"),
        copy.deepcopy(reference),
        preset(
            "triton_3mm",
            looks_max=int(reference.looks_max),
            speckle_pairs=np.int64(reference.speckle_pairs),
            a_scans=float(reference.a_scans),
        ),
    ):
        assert digest(same) == digests["triton_3mm"]
    script = "\n".join(
        [
            "import json",
            f"from {INSTRUMENT}.presets import PRESETS, digest",
            "print(json.dumps({name: digest(record) for name, record in PRESETS.items()}))",
        ]
    )
    printed = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout
    assert json.loads(printed) == digests

    # another text when one field is another: a number, each of the forms, a number of
    # a record, a slab, the name
    slabs = {
        **reference.slabs,
        "deep": dataclasses.replace(reference.slabs["deep"], gain=1.3),
    }
    grows = dataclasses.replace(reference.noise[1], scale_per_um=0.008)
    others = [
        preset("triton_3mm", speckle_cv=0.31),
        preset("triton_3mm", look_law="weibull"),
        preset("triton_3mm", speckle_pairs=2),
        preset("triton_3mm", looks_rule="at_least_one"),
        preset("triton_3mm", looks_max=math.inf),
        preset("triton_3mm", speckle_depth_um=11.0),
        preset("triton_3mm", tail_by_calibre_um=37.5),
        preset("triton_3mm", removal_loss=0.2),
        preset("triton_3mm", removal_grey=0.2),
        preset("triton_3mm", removal_near=(0.2, 80.0)),
        preset("triton_3mm", removal_noise=(0.02, 0.5)),
        preset("triton_3mm", removal_background=(0.2, 14.0)),
        preset("triton_3mm", foot_grey=(0.02, 90.0)),
        preset("triton_3mm", removal_power=1.5),
        preset("triton_3mm", removal_reach_um=14.0),
        preset("triton_3mm", removal_noise_near=(0.2, 80.0)),
        preset("triton_3mm", removal_even=(0.2, 80.0)),
        preset("triton_3mm", removal_wide=(0.2, 80.0)),
        preset("triton_3mm", smooth_across=0.5),
        preset("triton_3mm", speckle_across=0.5),
        preset("triton_3mm", sharpness=A_SHARPNESS),
        preset("triton_3mm", sharpness=dataclasses.replace(A_SHARPNESS, share=0.3)),
        preset("triton_3mm", noise=(reference.noise[0], grows)),
        preset("triton_3mm", display=dataclasses.replace(reference.display, white_grey=200)),
        preset("triton_3mm", slabs=slabs),
        dataclasses.replace(reference, name="triton"),
    ]
    texts = [digest(other) for other in others]
    assert digests["triton_3mm"] not in texts and len(set(texts)) == len(others)
    for no_preset in ("triton_3mm", dataclasses.asdict(reference), reference.display, None):
        with pytest.raises(ValueError, match="digest is that of a Preset"):
            digest(no_preset)  # type: ignore[arg-type]


# ----------------------------------------------------------------------------
# what a preset holds, and that it is code
# ----------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_a_preset_holds_names_numbers_pairs_and_the_nine_records_and_nothing_else(
    name: str,
) -> None:
    record = PRESETS[name]

    assert holds_only_plain_values(record)
    for other in (np.float64(0.45), np.int64(8), (0.3, 0.6, 0.9), [0.3, 0.9], {"deep": 1.25}):
        assert not holds_only_plain_values(other)
        assert not holds_only_plain_values((0.3, other))

    # every number is of the kind that its field says
    for part in (
        record,
        *record.slabs.values(),
        *record.noise,
        record.motion,
        record.display,
        *records_of_forms(record),
    ):
        for field, kind in typing.get_type_hints(type(part)).items():
            value = getattr(part, field)
            if kind in (int, float, str, bool):
                assert type(value) is kind, (field, value)
            elif typing.get_origin(kind) is tuple and field != "noise":
                kinds = typing.get_args(kind)
                assert tuple(type(entry) for entry in value) == kinds, (field, value)
    assert type(record.noise) is tuple and all(type(zone) is Noise for zone in record.noise)
    assert type(record.motion) is Motion and type(record.display) is Display
    assert type(record.gaps) is (Gaps if name in OF_SIDE_TREES else type(None))


@pytest.mark.parametrize("name", NAMES)
def test_a_preset_is_a_value_that_can_be_written_copied_and_compared(name: str) -> None:
    record = PRESETS[name]

    as_text = json.dumps(dataclasses.asdict(record), allow_nan=False)
    assert json.loads(as_text)["slabs"]["deep"]["top"] == list(record.slabs["deep"].top)
    assert json.loads(as_text)["noise"][1]["scale"] == record.noise[1].scale
    for copied in (
        copy.copy(record),
        copy.deepcopy(record),
        pickle.loads(pickle.dumps(record)),
    ):
        assert copied == record and hash(copied) == hash(record)
        assert type(copied.slabs) is type(record.slabs)
        with pytest.raises(TypeError, match="cannot be changed"):
            copied.slabs.clear()
    assert record != preset(name, speckle_cv=record.speckle_cv + 0.01)
    assert len({PRESETS[other] for other in NAMES} | {preset(name)}) == len(NAMES)


INSTRUMENT = "vivarium_eye_vessels.octa"


def modules_of_the_instrument() -> List[str]:
    """The modules of the package of the instrument, by the files of its directory."""
    directory = Path(presets.__file__).parent
    return sorted(path.stem for path in directory.glob("*.py") if path.stem != "__init__")


def imported_from_outside(module: str) -> Set[str]:
    """What a module of the instrument imports that is not part of its package: every
    name that an import statement gives, at any depth of the module. Of ``from a import
    b`` both ``a`` and ``a.b`` are among them, because ``b`` may be a module."""
    source = Path(presets.__file__).with_name(f"{module}.py").read_text(encoding="utf-8")
    names: Set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return {name for name in names if not f"{name}.".startswith(f"{INSTRUMENT}.")}


def test_importing_the_package_opens_no_file_but_its_own_code() -> None:
    # every module that the package has, whichever they are
    modules = modules_of_the_instrument()
    assert {"presets", "surfaces"} <= set(modules)
    outside = sorted(
        set().union(*(imported_from_outside(module) for module in ["__init__", *modules]))
    )
    assert "numpy" in outside
    script = "\n".join(
        [
            "import importlib, os, sys",
            "# what the modules import from outside the package may open what it needs",
            f"for name in {outside!r}:",
            "    try:",
            "        importlib.import_module(name)",
            "    except ImportError:  # the name of a function or a class",
            "        pass",
            "opened = []",
            "def note(event, arguments):",
            "    if event == 'open':",
            "        opened.append(str(arguments[0]))",
            "# a module that is compiled here is not kept: the interpreter would open the",
            "# file that it writes for it, by a number and not by a name",
            "sys.dont_write_bytecode = True",
            "sys.addaudithook(note)",
            f"import {INSTRUMENT}",
            f"for module in {modules!r}:",
            f"    importlib.import_module('{INSTRUMENT}.' + module)",
            f"{INSTRUMENT}.presets.preset('plex_6mm', speckle_cv=0.4)",
            "open(os.devnull).close()  # shows that the list would have held a file",
            "print('\\n'.join(opened))",
        ]
    )

    listing = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=os.environ,
    ).stdout.splitlines()

    assert listing[-1] == os.devnull
    other_than_code = [name for name in listing[:-1] if ".py" not in os.path.basename(name)]
    assert other_than_code == []
    # each module was loaded while the files were watched: from its source, or compiled
    for module in modules:
        own = [name for name in listing if os.path.basename(name).startswith(f"{module}.")]
        assert own and all(".py" in os.path.basename(name) for name in own), module


def test_the_module_of_the_presets_holds_no_array() -> None:
    arrays = [
        name for name, value in vars(presets).items() if isinstance(value, (np.ndarray, list))
    ]

    assert arrays == []


# ----------------------------------------------------------------------------
# looks and the plateau gain
# ----------------------------------------------------------------------------
def test_the_expected_largest_of_eight_looks() -> None:
    gains = [looks_gain(speckle, 8) for speckle in (0, 0.27, 0.30, 0.45, 0.60)]

    assert gains == pytest.approx([1.000, 1.427, 1.479, 1.741, 2.005], abs=0.002)
    assert gains[0] == 1.0


def test_the_expected_largest_of_some_looks_at_a_speckle_of_0_45() -> None:
    gains = {looks: looks_gain(0.45, looks) for looks in (1, 2, 2.3, 3, 4, 8, 12, 16)}

    assert gains == pytest.approx(
        {1: 1.000, 2: 1.239, 2.3: 1.288, 3: 1.383, 4: 1.487, 8: 1.741, 12: 1.893, 16: 2.003},
        abs=0.002,
    )


def test_looks_gain_is_the_mean_of_the_largest_of_so_many_looks() -> None:
    # by drawing the looks, which the function does not do
    rng = np.random.default_rng(20261203)
    speckle = 0.45
    sd = math.sqrt(math.log(1.0 + speckle**2))
    looks = np.exp(sd * rng.standard_normal((400_000, 12)) - sd**2 / 2)

    assert looks.mean() == pytest.approx(1.0, abs=0.002)
    for count in (1, 2, 4, 8, 12):
        drawn = looks[:, :count].max(axis=1).mean()
        assert looks_gain(speckle, count) == pytest.approx(drawn, abs=0.004), count

    # more looks give more, a fraction of a look lies between its neighbours, and so
    # does more speckle
    by_looks = [looks_gain(speckle, n) for n in (0.5, 1, 1.5, 2, 2.3, 2.5, 3, 8, 8.5, 40)]
    by_speckle = [looks_gain(cv, 8) for cv in (0.1, 0.3, 0.45, 1.0)]
    assert by_looks == sorted(set(by_looks))
    assert by_speckle == sorted(set(by_speckle))


def test_looks_gain_at_the_ends() -> None:
    assert looks_gain(0.45, 0) == 0.0
    assert looks_gain(0, 0) == 0.0
    assert looks_gain(0, 2.3) == 1.0
    assert looks_gain(0.45, 1) == pytest.approx(1.0, abs=1e-4)
    assert looks_gain(0.45, math.inf) == math.inf
    assert 0.0 < looks_gain(0.45, 1e-3) < 0.01
    assert looks_gain(np.float64(0.45), np.int64(8)) == looks_gain(0.45, 8.0)
    assert type(looks_gain(np.float64(0.45), 8)) is float
    # the same whatever numpy is set to do with a number that is too small to hold
    with np.errstate(all="raise"):
        assert 0.0 < looks_gain(0.6, 0.004) < 0.05
        assert 2.2 < looks_gain(0.45, 30) < 2.3

    for speckle, looks in ((-0.1, 8), (0.45, -1), (math.nan, 8), (0.45, math.nan)):
        with pytest.raises(ValueError, match="numbers of 0 or more"):
            looks_gain(speckle, looks)
    for speckle, looks in (("0.45", 8), (0.45, "8"), (None, 8), (0.45, True)):
        with pytest.raises(ValueError, match="numbers of 0 or more"):
            looks_gain(speckle, looks)


# The log-normal gain of some speckles and numbers of looks, as it was before the law of
# a look was a word of a preset.
LOG_NORMAL_GAINS = {
    (0.45, 8.0): 1.7414123462057174,
    (0.30, 8.0): 1.4788519932764852,
    (0.45, 12.0): 1.8934065803161193,
    (0.45, 2.3): 1.2879421477844182,
    (0.36, 1.3): 1.0737084732727498,
    (0.5625, 16.0): 2.295555472628428,
    (0.135, 0.5): 0.9141790685718746,
}


def test_looks_gain_with_two_arguments_is_the_log_normal_gain_that_it_was() -> None:
    """The rule of the log-normal gain a second time, with its operations in their
    order: the mean over 200,001 points of exp(sd q - sd^2 / 2), q the normal quantile
    of u^(1 / n). The function gives that number to the last bit, with two arguments,
    with the law named, and whatever the pairs, which that law does not read."""
    u = (np.arange(200_001) + 0.5) / 200_001
    for (speckle, looks), held in LOG_NORMAL_GAINS.items():
        sd = math.sqrt(math.log(1.0 + speckle * speckle))
        with np.errstate(all="ignore"):
            by_hand = float(np.mean(np.exp(sd * ndtri(u ** (1.0 / looks)) - 0.5 * sd * sd)))
        assert looks_gain(speckle, looks) == by_hand
        assert looks_gain(speckle, looks, "lognormal") == by_hand
        assert looks_gain(speckle, looks, law="lognormal", pairs=3) == by_hand
        # and the number that it was, to what another numerical library leaves of it
        assert by_hand == pytest.approx(held, rel=1e-12), (speckle, looks)


# The expected largest of some looks of the Weibull law, by its speckle and its pairs.
WEIBULL_GAINS = {
    (0.60, 1): {1: 1.000, 1.3: 1.125, 2.3: 1.399, 8: 1.961, 12: 2.129},
    (0.35, 3): {1: 1.000, 1.3: 1.076, 2.3: 1.234, 8: 1.536, 12: 1.624},
}


def test_the_expected_largest_of_some_looks_of_the_weibull_law() -> None:
    for (speckle, pairs), gains in WEIBULL_GAINS.items():
        found = {looks: looks_gain(speckle, looks, "weibull", pairs) for looks in gains}
        assert found == pytest.approx(gains, abs=0.003), (speckle, pairs)
    # the law is another law: the same speckle gives another largest look
    assert looks_gain(0.45, 8, "weibull", 1) < looks_gain(0.45, 8) - 0.02
    # one Weibull variate of this speckle has a shorter upper tail than the mean of two
    # or three, which comes nearer to a normal number
    by_pairs = [looks_gain(0.35, 8, "weibull", pairs) for pairs in (1, 2, 3)]
    assert by_pairs == sorted(by_pairs) and 0.02 < by_pairs[2] - by_pairs[0] < 0.04


def weibull_shape(speckle: float) -> float:
    """The shape k of the Weibull variate with a coefficient of variation, by the gamma
    function itself: Gamma(1 + 2 / k) / Gamma(1 + 1 / k)^2 - 1 = speckle^2."""

    def excess(shape: float) -> float:
        return float(gamma(1 + 2 / shape) / gamma(1 + 1 / shape) ** 2 - 1 - speckle**2)

    return float(brentq(excess, 0.2, 200.0, xtol=1e-13))


@pytest.mark.parametrize("pairs", [1, 2, 3])
def test_one_look_of_the_weibull_law_has_mean_1_and_the_speckle_asked_for(pairs: int) -> None:
    """The quantile function of the mean of one, two or three Weibull variates, read at
    200,001 points of the unit interval."""
    u = (np.arange(200_001) + 0.5) / 200_001
    for speckle in (0.30, 0.35, 0.60):
        one = presets._weibull_quantile(u, speckle, pairs)
        assert one.shape == u.shape and (np.diff(one) >= 0).all() and one.min() > 0
        assert one.mean() == pytest.approx(1.0, abs=0.002), (speckle, pairs)
        assert one.std() / one.mean() == pytest.approx(speckle, abs=0.002), (speckle, pairs)
        assert looks_gain(speckle, 1, "weibull", pairs) == float(one.mean())
    # each of the variates has the speckle of the look times the root of their number
    shape = presets._weibull_law(0.35, pairs)[0]
    assert shape == pytest.approx(weibull_shape(0.35 * math.sqrt(pairs)), rel=1e-9)
    if pairs == 1:
        closed = (-np.log1p(-u)) ** (1.0 / shape) / gamma(1.0 + 1.0 / shape)
        assert presets._weibull_quantile(u, 0.35, 1) == pytest.approx(closed, rel=1e-12)


def test_looks_gain_of_the_weibull_law_is_the_mean_of_the_largest_of_so_many_looks() -> None:
    # by drawing the looks, which the function does not do
    rng = np.random.default_rng(20261204)
    for speckle, pairs in ((0.60, 1), (0.45, 2), (0.35, 3)):
        shape = weibull_shape(speckle * math.sqrt(pairs))
        variates = rng.weibull(shape, (200_000, 12, pairs)) / gamma(1.0 + 1.0 / shape)
        looks = variates.mean(axis=2)
        assert looks.mean() == pytest.approx(1.0, abs=0.003)
        assert looks.std() == pytest.approx(speckle, abs=0.004)
        for count in (1, 2, 4, 8, 12):
            drawn = looks[:, :count].max(axis=1).mean()
            gain = looks_gain(speckle, count, "weibull", pairs)
            assert gain == pytest.approx(drawn, abs=0.006), (speckle, pairs, count)
        by_looks = [
            looks_gain(speckle, n, "weibull", pairs) for n in (0.5, 1, 1.3, 2.3, 8, 12, 40)
        ]
        assert by_looks == sorted(set(by_looks))


def test_looks_gain_refuses_a_law_that_is_not_known_and_pairs_other_than_1_to_3() -> None:
    for law in ("gamma", "Lognormal", "", None, 1):
        with pytest.raises(
            ValueError, match=r"law of a look is one of \['lognormal', 'weibull'\]; got"
        ):
            looks_gain(0.45, 8, law)  # type: ignore[arg-type]
    for pairs in (0, 4, -1, 1.5, "2", None, True):
        for law in LOOK_LAWS:
            with pytest.raises(ValueError, match="mean of 1, 2 or 3 pairs of repeats"):
                looks_gain(0.45, 8, law, pairs)  # type: ignore[arg-type]
    for speckle, looks in ((-0.1, 8), (0.45, -1), ("0.6", 8), (0.6, None)):
        with pytest.raises(ValueError, match="numbers of 0 or more"):
            looks_gain(speckle, looks, "weibull", 2)  # type: ignore[arg-type]
    # the ends, as under the other law
    assert looks_gain(0.0, 8, "weibull", 2) == 1.0
    assert looks_gain(0.6, 0, "weibull", 3) == 0.0
    assert looks_gain(0.6, math.inf, "weibull", 1) == math.inf
    assert looks_gain(np.float64(0.6), np.int64(8), "weibull", np.int64(1)) == looks_gain(
        0.6, 8.0, "weibull", 1
    )
    with np.errstate(all="raise"):
        assert 0.0 < looks_gain(0.6, 0.004, "weibull", 1) < 0.05
        assert 2.5 < looks_gain(0.6, 40, "weibull", 1) < 2.7
    # a speckle so near 0, or so large, that no Weibull variate has it
    for speckle in (1e-5, 1e6):
        with pytest.raises(ValueError, match="No Weibull variate has the coefficient"):
            looks_gain(speckle, 8, "weibull", 1)


def test_the_weibull_laws_of_the_last_two_speckles_are_kept() -> None:
    """A table of the mean of three variates has two million values, and the speckle of
    a scan is another number in every scan: the laws of the two pairs of speckle and
    number of variates that were asked for last are kept, and no more."""
    kept = presets._weibull_law
    assert kept.cache_info().maxsize == 2
    for speckle in (0.31, 0.32, 0.33, 0.34):
        looks_gain(speckle, 8, "weibull", 2)
        assert kept.cache_info().currsize <= 2
    _, below, values = kept(0.34, 2)
    assert below is not None and values is not None
    # the mean of two variates at 1,024 nodes each, in rising order, with the share of
    # all looks that lies below each value; neither can be written to
    assert len(values) == len(below) == 1024**2
    assert (np.diff(values) >= 0).all() and (np.diff(below) > 0).all()
    assert 0.0 < below[0] < below[-1] < 1.0
    assert not values.flags.writeable and not below.flags.writeable
    of_three = kept(0.35, 3)[2]
    assert of_three is not None and len(of_three) == 128**3 == 2_097_152
    assert kept(0.35, 1)[1:] == (None, None)
    assert kept.cache_info().currsize == 2


def calls_of_a_look(source: str) -> list[tuple[int, str, bool]]:
    """The calls of ``looks_gain`` and ``largest_look`` in a source: the line of each,
    its name, and whether it says the law of a look and its pairs, by their place or by
    their names."""
    place_of_the_law = {"looks_gain": 2, "largest_look": 3}
    found = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        called = node.func
        name = called.attr if isinstance(called, ast.Attribute) else getattr(called, "id", "")
        if name not in place_of_the_law:
            continue
        named = {keyword.arg for keyword in node.keywords}
        unpacked = None in named or any(isinstance(arg, ast.Starred) for arg in node.args)
        law = len(node.args) > place_of_the_law[name] or "law" in named
        pairs = len(node.args) > place_of_the_law[name] + 1 or "pairs" in named
        found.append((node.lineno, name, law and pairs and not unpacked))
    return found


def test_no_source_of_the_package_leaves_the_law_of_a_look_to_a_default() -> None:
    """A preset of another law must not be rendered with the unit of the log-normal one,
    nor its unit computed for one pair where it holds three: wherever a source of the
    package calls ``looks_gain`` or ``largest_look``, it says the law and the pairs."""
    sources = sorted(SOURCE.rglob("*.py"))
    assert len(sources) > 25 and SOURCE / "octa" / "presets.py" in sources
    calls = []
    for source in sources:
        of_source = calls_of_a_look(source.read_text(encoding="utf-8"))
        left_open = [(line, name) for line, name, said in of_source if not said]
        assert not left_open, f"{source.relative_to(SOURCE)}: {left_open}"
        calls += [name for _, name, _ in of_source]
    # the unit of a picture and the speckle of a projection, and the unit again where
    # the speckle is correlated in depth
    assert calls.count("looks_gain") >= 1 and calls.count("largest_look") >= 2

    # The reading finds a call that leaves them open. A test may make one: this file
    # asks for the log-normal gain with two arguments, as the tests of the gain do.
    assert looks_gain(0.45, 8) == looks_gain(0.45, 8, "lognormal", 1)
    here = calls_of_a_look(Path(__file__).read_text(encoding="utf-8"))
    assert sum(not said for _, _, said in here) > 20 and sum(said for _, _, said in here) > 10
    planted = "\n".join(
        [
            "a = looks_gain(cv, n)",
            "b = presets.looks_gain(cv, n, 'weibull')",
            "c = looks_gain(cv, n, pairs=2)",
            "d = largest_look(z, n, cv)",
            "e = chain.largest_look(z, n, cv, law)",
            "f = looks_gain(*numbers)",
            "g = looks_gain(cv, n, law, pairs)",
            "h = looks_gain(cv, n, pairs=pairs, law=law)",
            "i = acquire.largest_look(z, n, cv, law, pairs)",
            "j = largest_look(z, n, cv, pairs=3, law='weibull')",
        ]
    )
    assert [said for _, _, said in calls_of_a_look(planted)] == [False] * 6 + [True] * 4


@pytest.mark.parametrize("name", NAMES)
def test_a_slab_below_the_first_can_have_a_speckle_of_its_own(name: str) -> None:
    """The speckle of a look in a slab is that of the preset times the setting of the scan, and
    in a slab that does not begin at the inner surface times ``speckle_below`` as well. The
    flow of such a slab is multiplied by the largest look that a wide vessel shows with the one
    speckle over the one with the other, so that both show one V. A preset whose slabs have one
    speckle, which every one has but the two last, multiplies nothing."""
    record = PRESETS[name]
    assert (record.speckle_below == 1.0) == (name not in OF_SIDE_TREES)
    for times in (0.0, 0.5, 1.0, 1.4):
        device = preset(name, speckle_below=times)
        for setting in (0.7, 1.0):
            cv = record.speckle_cv * setting
            unit = plateau_gain(record, setting)
            for slab, rule in device.slabs.items():
                found = speckle_of_slab(device, slab, setting)
                if rule.top[0] == "ILM" or times == 1.0:
                    assert found == (cv, 1.0), slab
                    continue
                own = plateau_gain(
                    preset(name, speckle_cv=times * record.speckle_cv), setting
                )
                assert found == pytest.approx((times * cv, unit / own), rel=1e-12), slab
                assert (found[1] < 1.0) == (times > 1.0)
    assert speckle_of_slab(record, "deep", 0.0) == (0.0, 1.0)


@pytest.mark.parametrize("name", NAMES)
def test_the_plateau_gain_is_the_gain_of_the_looks_that_an_a_scan_sees(name: str) -> None:
    record = PRESETS[name]
    law = ("weibull", 3) if name == THE_EXPORT else ("lognormal", 1)

    assert plateau_gain(record) == looks_gain(record.speckle_cv, record.looks_max, *law)
    for setting in (0.0, 0.8, 1.0, 1.25):
        expected = looks_gain(record.speckle_cv * setting, record.looks_max, *law)
        assert plateau_gain(record, setting) == expected
        assert plateau_gain(record, speckle=setting) == expected
    assert plateau_gain(record, 0.0) == 1.0
    with pytest.raises(ValueError, match="numbers of 0 or more"):
        plateau_gain(record, -1.0)
    # under the other law the unit is the gain of that law, with the pairs of the preset
    other = preset(name, look_law="weibull", speckle_cv=0.6)
    assert plateau_gain(other, 0.9) == looks_gain(
        0.6 * 0.9, record.looks_max, "weibull", record.speckle_pairs
    )
    assert plateau_gain(other) != plateau_gain(
        preset(name, look_law="lognormal", speckle_cv=0.6)
    )


def test_the_plateau_gains_of_the_start_values() -> None:
    gains = {name: plateau_gain(PRESETS[name]) for name in OF_THE_TABLES}

    assert gains == pytest.approx(
        {
            "angiovue_6mm_hd": 1.893,
            "plex_3mm": 1.479,
            "plex_6mm": 1.479,
            **under_notice.UNIT_V,
        },
        abs=0.002,
    )
    # the unit follows the speckle setting of an acquisition
    angiovue = PRESETS["angiovue_3mm"]
    by_setting = under_notice.UNIT_V_BY_SPECKLE
    assert [plateau_gain(angiovue, setting) for setting in by_setting] == pytest.approx(
        list(by_setting.values()), abs=0.005
    )


# ----------------------------------------------------------------------------
# the overlap constant against the sampling step
# ----------------------------------------------------------------------------
def test_the_overlap_constant_against_the_sampling_step() -> None:
    for step in (0.5, 5.0, 9.375, 9.87, 10.0, 11.5):
        assert overlap_b(step) == 0.32
    assert overlap_b(17.4) == pytest.approx(0.47, abs=0.01)
    for step in (23.0, 23.5, 30.0, 1000.0):
        assert overlap_b(step) == 0.63

    # between the two, a straight line that rises
    steps = np.linspace(11.5, 22.9, 58)
    values = [overlap_b(float(step)) for step in steps]
    assert values == sorted(values) and np.allclose(np.diff(values, 2), 0.0, atol=1e-12)
    assert np.diff(values).mean() / np.diff(steps).mean() == pytest.approx(0.027)
    assert type(overlap_b(np.float64(15.0))) is float and overlap_b(15) == overlap_b(15.0)


@pytest.mark.parametrize("step", [0, 0.0, -9.87, math.nan, "9.87", None, True, [9.87]])
def test_a_sampling_step_is_a_length_above_nothing(step: Any) -> None:
    with pytest.raises(ValueError, match="sampling step is a length in um above 0"):
        overlap_b(step)
