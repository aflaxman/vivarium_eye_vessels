from typing import Any

from vivarium_eye_vessels.octa.presets import NOTICE

__doc__ = f"""{NOTICE}

What the tests of the OCTA instrument hold of the three presets that carry this notice,
and of the two data sets that it names.

The numbers of the three presets are written down here a second time, as the table
``SPECIFIED``: one row per number and one column per preset, with the rows of the table
that ``tests/test_octa_presets.py`` has of the three other presets. A change of a preset
is then a change of two places, and a slip in one of them fails a test. ``NUMBERS`` is
that table by preset and place, and ``FORMS`` what it holds of the forms of a preset. A
test of another file that holds one of the three presets to a number takes the number
from here, and one that computes with a number of a preset reads the preset, also where
a helper hands it the preset. What the other files write out of one of the three
presets is its scan pattern, which the papers on the devices give, with what follows
from it (a pitch, a border, a reach, the B-scan of a planted event), the cut of its
slabs, a nought where it has none of a thing, how many entries of evidence and lines of
what is not claimed it has of a kind, and what was measured on scenes, pictures and
plans that were made with it. What else stands beside its name there is no number of
the preset: one that a test puts in the place of its own, the settings and the seed of
a scan, a number of the randomiser. Below the table stand the numbers that follow from
it and that tests hold by hand: the shape of the motion that the three presets bring to
the randomiser, with what their evidence quotes for it, and the unit V of their
pictures.

Beside them stand the names of the two data sets, how a text of any spelling names each
(``MARKS``), and the words with which an entry of evidence and the README of a data set
cite them. No other file of the tests names the two data sets: the tests of the notice
read the sources of the tests for both rules. This is no test file. The test files
import it by its name.
"""

# The presets of the table, in its columns.
NAMES = ("angiovue_3mm", "triton_3mm", "triton_6mm")
# The numbers of the three presets. A pair is written a,b and the bound of a slab as a
# surface with its offset in um. "-" stands where a preset has no such number: a slab
# that it does not have, or a number that it does not read.
SPECIFIED = """
field_mm                    3          3          6
a_scans                     304        320        320
b_scans                     304        320        320
export_pixels               304        320        320
volumes                     2          1          1
repeats                     2          4          4
interscan_ms                5.0        3.7        3.7
scatter_inset_um            0          0          0
flow_alpha_per_ms           2.0        2.0        2.0
flow_v_ref                  1.3        1.3        1.3
flow_coupling               0          0          0
beam_fwhm_um                8.6        8.6        8.6
scan_duty                   0.85       0.85       0.85
overlap_b                   0.32       0.50       0.52
speckle_cv                  0.45       0.30       0.30
speckle_corr                0.15       0.15       0.15
speckle_depth_um            0          0          0
look_law                    lognormal  lognormal  lognormal
speckle_pairs               1          3          3
looks_max                   8          8          8
looks_rule                  plus_one   plus_one   plus_one
tail_weight                 0.61       0.61       0.61
tail_by_calibre_um          0          0          0
removal_residue             0.55       0.48       0.48
smooth_px                   0.5        0.55       0.55
slabs.superficial.top       ILM        ILM        ILM
slabs.superficial.bottom    IPL_INL-9  IPL_INL-9  IPL_INL-9
slabs.superficial.removal   no         no         no
slabs.superficial.gain      1.0        1.0        1.0
slabs.deep.top              IPL_INL-9  IPL_INL-9  IPL_INL-9
slabs.deep.bottom           OPL_ONL+9  OPL_ONL+9  OPL_ONL+9
slabs.deep.removal          yes        yes        yes
slabs.deep.gain             1.25       1.25       1.25
slabs.all.top               ILM        ILM        ILM
slabs.all.bottom            OPL_ONL+9  OPL_ONL+9  OPL_ONL+9
slabs.all.removal           no         no         no
slabs.all.gain              1.05       1.05       1.05
slabs.retina.top            -          -          -
slabs.retina.bottom         -          -          -
slabs.retina.removal        -          -          -
slabs.retina.gain           -          -          -
noise.0.top                 ILM        ILM        ILM
noise.0.bottom              IPL_INL-9  IPL_INL-9  IPL_INL-9
noise.0.family              laplace    laplace    laplace
noise.0.scale               0.0381     0.062      0.0602
noise.0.offset              0          0          0
noise.0.cells_min           1.91       0.68       1.14
noise.0.cells_per_um        0.046      0.058      0.054
noise.0.corr_fast_px        0.6        0.55       0.55
noise.0.corr_slow_px        0.6        0.55       0.55
noise.0.scale_per_um        0          0          0
noise.1.top                 IPL_INL-9  IPL_INL-9  IPL_INL-9
noise.1.bottom              OPL_ONL+9  OPL_ONL+9  OPL_ONL+9
noise.1.family              laplace    laplace    laplace
noise.1.scale               0.0586     0.0366     0.0376
noise.1.offset              0          0          0
noise.1.cells_min           5.94       14         14
noise.1.cells_per_um        0.036      0          0
noise.1.corr_fast_px        0.55       0.55       0.55
noise.1.corr_slow_px        0.55       0.55       0.55
noise.1.scale_per_um        0          0          0
motion.event_rate           0.35       1.0        1.4
motion.strip_rate           0.18,0.22  0,0        0,0
motion.bright_share         0.3        0.7        0.8
motion.dark_share           0          0.15       0.25
motion.bright_strength      0.3,0.9    0.15,1.0   0.15,0.85
motion.dark_gain            0.6,0.9    0.6,0.9    0.6,0.9
motion.offset_um            30         12         12
motion.hold_lines           2,11       2,11       2,11
motion.raise_share          0          0.3        0.8
motion.raise_mean           0          0.02       0.02
motion.blink_lines          3,12       3,12       3,12
display.black               0          0          0
display.white               1.30       -          -
display.white_percentile    none       99         99
display.white_grey          -          240        240
display.gamma               1          1          1
display.levels              84         256        256
display.jpeg_quality        none       75         75
display.local_background    0,0        0,0        0,0
display.row_offset_removal  0          0          0
display_gain_sd             0.034      0          0
"""


def cell(text: str) -> Any:
    """What a cell of the table says where it is a number, a pair of numbers or none;
    any other cell as its text."""
    if text == "none":
        return None
    if "," in text:
        return tuple(float(part) for part in text.split(","))
    try:
        return float(text)
    except ValueError:
        return text


# The table by preset and place: ``NUMBERS["triton_3mm"]["motion.event_rate"]``.
NUMBERS: dict[str, dict[str, Any]] = {name: {} for name in NAMES}
for _line in SPECIFIED.strip().splitlines():
    _place, *_cells = _line.split()
    for _name, _text in zip(NAMES, _cells, strict=True):
        NUMBERS[_name][_place] = cell(_text)

# The forms of each preset as the record of a shot and the settings of a data set hold
# them: the rules of the chain between which the evidence has not decided, a pair for
# the two noise zones.
FORMS: dict[str, dict[str, Any]] = {
    name: {
        "look_law": held["look_law"],
        "speckle_pairs": held["speckle_pairs"],
        "looks_rule": held["looks_rule"],
        "speckle_depth_um": held["speckle_depth_um"],
        "looks_max": held["looks_max"],
        "tail_by_calibre_um": held["tail_by_calibre_um"],
        "scale_per_um": (held["noise.0.scale_per_um"], held["noise.1.scale_per_um"]),
    }
    for name, held in NUMBERS.items()
}

# The shape of the gamma number of the motion with which the scans of the three presets
# are drawn in the place of the randomiser's own; the mean and the variance of a count
# of lines that the evidence of the shape quotes; and the median of a gamma number of
# mean 1 with that shape, by hand, with two numbers between which the greatest such
# number lies that a generator gives.
MOTION_SHAPE = 1.5
LINES_BEHIND_THE_SHAPE = (0.56, 0.91)
MEDIAN_AT_THE_SHAPE = 0.78866
GREATEST_AT_THE_SHAPE = (25.0, 26.0)
# The unit V of an acquisition with each preset, to three decimals: how many times the
# signal of free flow a wide vessel reads. And that of angiovue_3mm by the speckle
# setting of an acquisition, to two.
UNIT_V = {"angiovue_3mm": 1.741, "triton_3mm": 1.479, "triton_6mm": 1.479}
UNIT_V_BY_SPECKLE = {0.82: 1.60, 1: 1.74, 1.22: 1.92}

# The two data sets that the notice is about, by their names: the set on whose pictures
# the two presets of a Triton rest, and the set on which the noise of angiovue_3mm
# rests. A test of another file that is to find one in a text takes its name from here,
# under a name that does not spell it.
SET_OF_THE_TRITONS, SET_OF_THE_NOISE = "OCTAGON", "UT-FSOCTA"
# What a text names each of them by, read as its letters and digits alone, in lower case
# and without accents: its name however it is written, the first author of its paper,
# the record of the set and the number of the article. A number that stands alone is
# one of them where no digit stands before or after it.
MARKS = {
    SET_OF_THE_TRITONS: (
        r"octagon|diaz|pone0212364|zenodo24341401|"
        r"(?<![0-9])0212364(?![0-9])|(?<![0-9])24341401(?![0-9])"
    ),
    SET_OF_THE_NOISE: r"fsocta|zenodo6476639|(?<![0-9])6476639(?![0-9])",
}
# The record of the first set and its terms, as an entry of evidence cites them.
RECORD_OF_THE_TRITON_SET = "doi:10.5281/zenodo.24341401"
TERMS_OF_THE_TRITON_SET = "CC BY-NC 4.0"
# The words with which the README of a data set begins what it says of each set.
IN_A_README = {
    SET_OF_THE_TRITONS: (
        "- OCTAGON (Diaz et al. 2019, doi:10.1371/journal.pone.0212364; "
        "doi:10.5281/zenodo.24341401, CC BY-NC 4.0):"
    ),
    SET_OF_THE_NOISE: (
        "- UT-FSOCTA (doi:10.5281/zenodo.6476639, for non-commercial research):"
    ),
}
