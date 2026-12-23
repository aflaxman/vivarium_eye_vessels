NOTICE = (
    "Presets for non-commercial scientific research only. This file is not under the BSD "
    "3-Clause licence of the package. The presets angiovue_3mm, triton_3mm and triton_6mm "
    "and the notes of this file hold numbers that were fitted or measured on pictures of "
    "public data sets whose terms do not allow commercial use: OCTAGON (Diaz et al. 2019, "
    "doi:10.1371/journal.pone.0212364; doi:10.5281/zenodo.24341401; Creative Commons "
    "Attribution-NonCommercial 4.0), on which triton_3mm and triton_6mm rest; and "
    "UT-FSOCTA (doi:10.5281/zenodo.6476639; its user agreement: free to use for "
    "non-commercial scientific research only), on which the noise of angiovue_3mm rests. "
    "angiovue_3mm also rests on ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880), "
    "which its authors release on request for academic research use only. These presets, "
    "and pictures and labels rendered with them, may be used, copied and passed on for "
    "non-commercial scientific research only, with this notice and the citations of the "
    "data sets. For any other use, ask the authors of the data sets. No picture and no "
    "label of these data sets is part of the package."
)
# The notice stands first, and once: the text of the module begins with the constant,
# and the file that is shipped beside the module holds the same words.
__doc__ = f"""{NOTICE}

The module holds three presets of the OCTA instrument, ``angiovue_3mm``, ``triton_3mm``
and ``triton_6mm``, number by number, each number with its evidence, and the notes
that go with them.

``VALUES[name][place]`` is a number of the preset ``name``, and
``EVIDENCE[name][place]`` says where it comes from. A place is a field of a preset, or
the way to a number inside one of its records: ``display.white``,
``motion.event_rate``, ``noise.0.scale``, ``slabs.deep.gain``.
:mod:`~vivarium_eye_vessels.octa.presets` makes the three presets of them and holds
them among its ``PRESETS``, in their places among the seven, and gives the notice for
them (``presets.NOTICE``, ``presets.terms``). That module says what a preset is, what
the kinds of evidence are and what a form is.

The notes are what else rests on the pictures behind these presets. ``NOT_CLAIMED``
holds two lines of what a preset must not be taken to claim, with the statistics that
they quote. ``RANDOMISER`` holds the number of the randomiser with which the scans of
these presets are drawn in the place of the randomiser's own, and
``RANDOMISER_EVIDENCE`` where that number comes from and against what two more numbers
of the randomiser were set.

The package follows names: it knows these presets by theirs. What is made of one of
them under another name is no preset that the package knows, and is its maker's own to
mark.

The module holds numbers and text. It reads no file and imports nothing of the package.
"""

from typing import Any

# The presets of this module, in their order among the presets of the instrument.
NAMES: tuple[str, ...] = ("angiovue_3mm", "triton_3mm", "triton_6mm")
VALUES: dict[str, dict[str, Any]] = {name: {} for name in NAMES}
EVIDENCE: dict[str, dict[str, str]] = {name: {} for name in NAMES}


def _row(place: str, values: tuple[Any, ...], evidence: str | tuple[str, ...]) -> None:
    """Enter one number of the presets: its place in a preset, its value in each of the
    three in the order of ``NAMES``, and where the values come from, in one text for
    all three or in one for each."""
    sources = (evidence,) * len(NAMES) if isinstance(evidence, str) else evidence
    for name, value, source in zip(NAMES, values, sources, strict=True):
        if place in VALUES[name]:
            raise ValueError(f"{place!r} of the preset {name!r} is entered twice.")
        VALUES[name][place] = value
        EVIDENCE[name][place] = source


def _all(value: Any) -> tuple[Any, ...]:
    """One value for the three presets."""
    return (value,) * len(NAMES)


def _by_device(angiovue: Any, triton: Any) -> tuple[Any, ...]:
    """One value for the pattern of the AngioVue and one for both of the Triton."""
    return (angiovue, triton, triton)


# The real pictures, with what is needed to cite them. A number measured on ROSE-1 names
# the part of the set.
_ROSE = "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)"
_ROSE_ALL = (
    f"{_ROSE}, all 39 scans, of which 9 are its test folder: the number stands as a "
    "start value until it is measured again on the 30 scans of the training folder"
)
_ROSE_TRAINING = f"{_ROSE}, training folder, 30 scans"
_UT_FSOCTA = "UT-FSOCTA (doi:10.5281/zenodo.6476639, for non-commercial research)"
_EDMOND = "the Edmond controls (doi:10.17617/3.06MNJD, CC0 1.0)"
_OCTAGON = (
    "OCTAGON (Diaz et al. 2019, doi:10.1371/journal.pone.0212364; "
    "doi:10.5281/zenodo.24341401, CC BY-NC 4.0)"
)
# A raw volume, on which the law of one look can be read as no exported picture shows
# it: forms are named after it, and no number of it is a number of a preset.
_RAW_VOLUME = (
    "a raw OCT volume of one research system (Jie et al., figshare 2026, "
    "doi:10.6084/m9.figshare.30334420.v1; preprint bioRxiv 2026, "
    "doi:10.64898/2026.09.30.755749)"
)
# The pictures of each preset on which numbers were fitted before this chain existed:
# the superficial pictures, and the pictures of both slabs.
_SUPERFICIAL = (_ROSE_ALL, f"{_OCTAGON}, 36 eyes", f"{_OCTAGON}, 36 eyes")
_BOTH_SLABS = (
    f"{_ROSE_ALL}; and {_UT_FSOCTA}",
    f"{_OCTAGON}, 36 eyes",
    f"{_OCTAGON}, 36 eyes",
)
_EARLIER = "Fitted in an earlier form of the chain and carried over."
_PATTERNS = "Li 2018, Table 1; Munk 2017; Lim 2018; Kraker 2020; Kamalipour 2021"
# Renderings of the chain at the start values, which are set against the medians of the
# real pictures.
_TWO_EYES = (
    "the whole chain at these start values on two test eyes with their own layer "
    "surfaces, saturated flow, three noise seeds"
)
_ONE_EYE = (
    "the whole chain at these start values on one test eye of 6 mm with its own layer "
    "surfaces, saturated flow, three noise seeds"
)
_FOUR_PAIRS = (
    "the whole chain on one test eye with its own layer surfaces, saturated flow, two "
    "to three noise seeds, at four pairs of speckle and overlap constant"
)
_RIDGES = (
    "capillary ridges over V, their beading (CV along a ridge) and the grain of wide "
    "vessels (CV)"
)
_SU_LINE = (
    "the line through Su 2016, Table 2 (0.32, 0.47 and 0.63 at steps of 11.5, 17.4 and "
    "23.0 um)"
)


def _fitted(statistic: str) -> tuple[str, ...]:
    """The entries of a number that was fitted on the superficial pictures of each
    preset, before this chain existed."""
    return tuple(
        f"F: start value. Data: {data}. Statistic: {statistic}. {_EARLIER}"
        for data in _SUPERFICIAL
    )


# --- the scan pattern --------------------------------------------------------
_DEVICE = "A: the name of the device, {device}, in the description of a data set."
_row("name", NAMES, "A: the name of the preset in this package: device and field.")
_row(
    "device",
    _by_device("optovue_rtvue_xr", "topcon_triton"),
    _by_device(
        _DEVICE.format(device="an Optovue RTVue XR Avanti with AngioVue"),
        _DEVICE.format(device="a Topcon DRI OCT Triton"),
    ),
)
_row(
    "field_mm",
    (3.0, 3.0, 6.0),
    f"P: the side of the square field of the scan pattern ({_PATTERNS}).",
)
_row(
    "a_scans",
    _by_device(304, 320),
    f"P: the A-scans of a B-scan of the scan pattern ({_PATTERNS}); the real pictures "
    "of the pattern have this grid.",
)
_row(
    "b_scans",
    _by_device(304, 320),
    "P: the B-scans of a volume: the pattern is square, as a_scans has it.",
)
_row(
    "export_pixels",
    _by_device(304, 320),
    "D: the real pictures of the pattern have the grid of the acquisition. A device "
    "that exports another grid is preset(name, export_pixels=...).",
)
_row(
    "volumes",
    _by_device(2, 1),
    _by_device(
        f"P: two volumes with crossed fast axes are merged ({_PATTERNS}).",
        f"P: one volume ({_PATTERNS}).",
    ),
)
_row(
    "repeats",
    _by_device(2, 4),
    f"P: the repeats of a B-scan ({_PATTERNS}). Recorded and not read.",
)
_row(
    "interscan_ms",
    _by_device(5.0, 3.7),
    _by_device(
        "P: about 5 ms between two repeats of a B-scan on AngioVue (Su 2016).",
        "D: from the A-scan rate of 100 kHz and the 320 A-scans of a B-scan.",
    ),
)
# --- lumen and flow ----------------------------------------------------------
_row(
    "scatter_inset_um",
    _all(0.0),
    "A: 0 draws the lumen as the network gives it. Whether the lumen scatters or the "
    "column of red cells, 0.9 um less in radius, is not decided by the pictures; the "
    "lumen is the simpler reading.",
)
_row(
    "flow_alpha_per_ms",
    _all(2.0),
    "P: Hwang 2023: the decay rate of the signal of the superficial and intermediate "
    "capillaries, about 2 per ms.",
)
_row(
    "flow_v_ref",
    _all(1.3),
    "A: the speed of red cells in mm/s at which a capillary is taken to have the decay "
    "rate flow_alpha_per_ms: an adaptive-optics speed of red cells from another study "
    "than the decay rate. No published link from decay rate to speed was found.",
)
_row(
    "flow_coupling",
    _all(0.0),
    _by_device(
        "A: 0 for the ratio algorithm of Optovue: the flow signal does not follow the "
        "reflectance.",
        "A: 0 for the ratio algorithm of Topcon: the flow signal does not follow the "
        "reflectance.",
    ),
)
# --- beam and overlap law ----------------------------------------------------
_row(
    "beam_fwhm_um",
    _all(8.6),
    _by_device(
        "P: Su 2016: the beam of an AngioVue on a bench, full width at half maximum.",
        "A: carried from AngioVue (Su 2016: 8.6 um on a bench); the beam of this device "
        "is not published.",
    ),
)
_row(
    "scan_duty",
    _all(0.85),
    "A: the beam travels 0.85 of a pitch during one A-scan; no measurement settles it.",
)
_row(
    "overlap_b",
    (0.32, 0.50, 0.51575),
    (
        "P: Su 2016, Table 2, at the sampling step of 11.5 um of an AngioVue.",
        f"E: start value. Experiment: {_FOUR_PAIRS}. Statistic: capillary ridges over V "
        "and the grain of wide vessels (CV): 0.525 and 0.079 with 0.50 and a speckle of "
        "0.30, 0.589 and 0.087 with the 0.32 of Su 2016 and the same speckle; real "
        f"0.513 and 0.062, {_OCTAGON}, 36 eyes at 3 mm.",
        f"D: overlap_b(pitch) at the pitch of 18.75 um: {_SU_LINE}.",
    ),
)
# --- speckle and looks -------------------------------------------------------
_row(
    "speckle_cv",
    _by_device(0.45, 0.30),
    (
        "E: start value. Experiment: the core of the chain on three test networks "
        f"without static noise, 16 seeds; and {_TWO_EYES}. Statistic: {_RIDGES}: 0.543 "
        "to 0.548, 0.154 to 0.161 and 0.113 to 0.117 on the networks, 0.549 and 0.611, "
        "0.156 and 0.152, 0.112 and 0.115 on the eyes, against 0.563, 0.176 and 0.099 "
        f"in {_ROSE_TRAINING}. The value was first chosen against the same statistics "
        f"of {_ROSE_ALL}.",
        f"E: start value. Experiment: {_FOUR_PAIRS}. Statistic: {_RIDGES}: 0.525, 0.141 "
        "and 0.079 at 0.30 with an overlap constant of 0.50; 0.578, 0.164 and 0.118 at "
        f"0.45 with 0.32; real 0.513, 0.159 and 0.062, {_OCTAGON}, 36 eyes at 3 mm. No "
        "pair that was run has the real beading and the real grain together.",
        f"E: start value, carried from triton_3mm. Experiment: {_ONE_EYE}. Statistic: "
        f"{_RIDGES}: 0.556, 0.137 and 0.079 against 0.512, 0.151 and 0.053 in "
        f"{_OCTAGON}, 36 eyes at 6 mm.",
    ),
)
_EIGHT_LOOKS = (
    "E: start value. Experiment: straight vessels of 30 to 100 um in a flat retina, "
    "8 seeds. Statistic: the brightness along the axis of a vessel over the plateau "
    "gain: 0.95 at 30 um and 1.00 from 40 um on with the first 8 looks seen, rising "
    "from 0.94 to 1.21 without a limit; and the brightness over these vessels in a "
    "slab that begins 50 um under the inner surface: 0, against 0.84 to 1.08 without a "
    "limit."
)
_row(
    "looks_max",
    _all(8.0),
    _by_device(_EIGHT_LOOKS, f"{_EIGHT_LOOKS} Carried from angiovue_3mm."),
)
_row(
    "speckle_corr",
    _all(0.15),
    _fitted(
        "the autocorrelation at 1 px of the grain along rows on the wide vessels of the "
        "superficial picture"
    ),
)
_row(
    "speckle_depth_um",
    _all(0.0),
    "E: start value: 0 leaves the speckle of the depth cells independent. Experiment: "
    "an earlier form of the chain on three test networks at 3 mm with a speckle that "
    "is correlated over 18 um of depth. Statistic: capillary ridges over V and their "
    "beading came nearer to the real pictures of AngioVue (0.557 to 0.561; 0.177 to "
    "0.182) and the grain of wide vessels moved away from them (0.134 to 0.146). "
    "Independent cells are the simpler choice.",
)
# --- the forms of the look ---------------------------------------------------
_row(
    "look_law",
    _all("lognormal"),
    "A: lognormal, the law with which every number of this preset was set. It is not the "
    f"law that {_RAW_VOLUME} shows: there one look has the law of a Weibull variate, or "
    "of the mean of a few. A preset moves to that law only together with its speckle, "
    "the looks that it sees and its overlap constant, which are to be fitted together.",
)
_row(
    "speckle_pairs",
    _by_device(1, 3),
    _by_device(
        "D: 1: the one pair that the two repeats of a B-scan give. Not read under the "
        "law lognormal.",
        "A: 3: all six pairs of the four repeats of a B-scan, taken as three independent "
        "ones; which of its pairs the device uses is not known. Not read under the law "
        "lognormal.",
    ),
)
_row(
    "looks_rule",
    _all("plus_one"),
    "A: plus_one: a lumen has one look and one more for every 5 um of its height, the "
    "rule with which every number of this preset was set. Which of the two rules is "
    "right is open.",
)
# --- tails, removal, blur ----------------------------------------------------
_row(
    "tail_weight",
    _all(0.61),
    f"F: start value, carried from angiovue_6mm_hd. Data: {_EDMOND}, 80 pairs of a "
    "superficial and a deep picture that were exported without removal of projections. "
    "Statistic: the brightness of the copy of a wide superficial vessel in the deep "
    "picture over that of the vessel itself: median 0.61, quartiles 0.52 to 0.66. "
    f"{_EARLIER}",
)
_row(
    "tail_by_calibre_um",
    _all(0.0),
    "A: 0: off. The tail of every vessel has one weight, tail_weight, whatever the "
    "calibre of the vessel; that weight and the residue of the removal were set so.",
)
_RESIDUE = "the grey level on wide superficial vessels in the deep picture"
_row(
    "removal_residue",
    _by_device(0.55, 0.48),
    _by_device(
        f"F: start value. Data: {_ROSE_ALL}. Statistic: {_RESIDUE}. {_EARLIER}",
        f"F: start value. Data: {_OCTAGON}, 36 eyes. Statistic: {_RESIDUE}. {_EARLIER}",
    ),
)
_row(
    "smooth_px",
    _by_device(0.5, 0.55),
    _fitted(
        "the width at half height of capillary ridges and the edge of wide vessels in "
        "the superficial picture"
    ),
)
# --- slabs -------------------------------------------------------------------
_ILM = ("ILM", 0.0)
_ANGIOVUE_CUT, _ANGIOVUE_END = ("IPL_INL", -9.0), ("OPL_ONL", 9.0)
_CUT = _by_device(
    "P: Lavia 2019: the default of the AngioVue software. The superficial slab ends, "
    "and the deep one begins, 9 um above the border of inner plexiform and inner "
    "nuclear layer; the deep slab ends 9 um below the border of outer plexiform and "
    "outer nuclear layer.",
    "A: the cut of AngioVue, not the published one of Topcon (2.6 um below the inner "
    "limiting membrane; 15.6 and 70.2 um below the border of inner plexiform and inner "
    "nuclear layer). With the published offsets the deep picture of a test network has "
    "a density of 0.20 and a skeleton of 12.4 mm/mm2 where the real ones have 0.40 and "
    f"20.7 ({_OCTAGON}, 36 eyes at 3 mm); with the cut of AngioVue three test networks "
    "have 0.39 to 0.45 and 20.7 to 22.9. A decision against a published number, and "
    "open.",
)
_FROM_THE_TOP = "A: not read: no vessel lies above a slab that begins at the inner surface."
_row("slabs.superficial.top", _all(_ILM), _CUT)
_row("slabs.superficial.bottom", _all(_ANGIOVUE_CUT), _CUT)
_row("slabs.superficial.removal", _all(False), _FROM_THE_TOP)
_row(
    "slabs.superficial.gain",
    _all(1.0),
    "A: 1 by definition: V is the plateau of wide vessels of the superficial picture.",
)
_row("slabs.deep.top", _all(_ANGIOVUE_CUT), _CUT)
_row("slabs.deep.bottom", _all(_ANGIOVUE_END), _CUT)
_row(
    "slabs.deep.removal",
    _all(True),
    "A: on: the real deep pictures of this pattern have their projections removed.",
)
_GAIN_DATA = (
    f"Data: {_ROSE_ALL}. Statistic: the grey level of the same structures in two "
    "pictures of one scan. "
)
_GAIN_FIT = (
    " To be fitted on the brightness of the capillary ridges of the slab over that of "
    "the superficial slab of the same scan."
)
_COMBINED_GAIN = (
    f"{_GAIN_DATA}Where the superficial slab is the brighter, the picture of both "
    "complexes is 1.02 to 1.08 times the superficial picture, more at higher grey "
    f"levels, which one gain cannot be.{_GAIN_FIT}"
)
_row(
    "slabs.deep.gain",
    _all(1.25),
    _by_device(
        f"E: start value. {_GAIN_DATA}Where the deep slab is the brighter, the deep "
        "picture is 1.20 to 1.28 times the picture of both complexes; the two gains give "
        f"1.25 / 1.05 = 1.19.{_GAIN_FIT}",
        "E: start value, as that of AngioVue. Experiment: an earlier form of the chain "
        "with this gain on three test networks at 3 mm. Statistic: the capillary ridges "
        "of the deep picture over V: 0.632, 0.667 and 0.651 against 0.624 in "
        f"{_OCTAGON}, 36 eyes at 3 mm.",
    ),
)
_row("slabs.all.top", _all(_ILM), _CUT)
_row("slabs.all.bottom", _all(_ANGIOVUE_END), _CUT)
_row("slabs.all.removal", _all(False), _FROM_THE_TOP)
_row(
    "slabs.all.gain",
    _all(1.05),
    _by_device(
        f"E: start value. {_COMBINED_GAIN}",
        "E: start value, carried from angiovue_3mm: no real picture of this slab of a "
        f"Triton was measured. {_COMBINED_GAIN}",
    ),
)
# --- static noise of the inner and of the outer zone -------------------------
_ZONE_BOUND = (
    "D: the bound of the {slab} slab of this preset: static noise is drawn once for the "
    "depth zone of the superficial slab and once for that of the deep slab, and every "
    "slab takes of each zone the share that it holds."
)
_ZONE_STATISTIC = (
    "the avascular zone of the {slab} picture: its mean, SD and skewness, its share of "
    "black pixels and the fall of that share towards the edge of the zone, and its "
    "autocorrelation at 1 px along rows and along columns"
)
_ZONE_NOTE = (
    "Fitted for each slab of an earlier form of the chain, behind another display, and "
    "carried over to the zone of that slab."
)


def _zone(slab: str) -> tuple[str, ...]:
    """The entries of a number of the noise of one zone, for the three presets."""
    statistic = _ZONE_STATISTIC.format(slab=slab)
    return tuple(
        f"F: start value. Data: {data}. Statistic: {statistic}. {_ZONE_NOTE}"
        for data in _BOTH_SLABS
    )


def _zone_growth(nominal_um: int, grows: tuple[bool, ...]) -> tuple[str, ...]:
    """The entries of the growth of K with the thickness of a zone, for the three
    presets: it follows from the fit of the other numbers of the zone."""
    growing = (
        "From the fit of the other numbers of this zone on these pictures: its cells "
        "where the slab has its full thickness, less its cells in the pit (cells_min), "
        f"over the nominal thickness of the zone outside the pit, {nominal_um} um."
    )
    level = (
        "The fit of the other numbers of this zone on these pictures has as many cells "
        "in the pit as where the slab has its full thickness."
    )
    return tuple(
        f"D: start value{'' if grown else ': 0'}. Data: {data}. {growing if grown else level}"
        for grown, data in zip(grows, _BOTH_SLABS, strict=True)
    )


_row("noise.0.top", _all(_ILM), _ZONE_BOUND.format(slab="superficial"))
_row("noise.0.bottom", _all(_ANGIOVUE_CUT), _ZONE_BOUND.format(slab="superficial"))
_row("noise.0.family", _all("laplace"), _zone("superficial"))
_row("noise.0.scale", (0.0381, 0.062, 0.0602), _zone("superficial"))
_row("noise.0.offset", _all(0.0), _zone("superficial"))
_row("noise.0.cells_min", (1.91, 0.68, 1.14), _zone("superficial"))
_row("noise.0.cells_per_um", (0.046, 0.058, 0.054), _zone_growth(102, (True, True, True)))
_row("noise.0.corr_fast_px", _by_device(0.6, 0.55), _zone("superficial"))
_row("noise.0.corr_slow_px", _by_device(0.6, 0.55), _zone("superficial"))
_ONE_SCALE = (
    "A: 0: off. The scale of the noise of this zone is one number at every thickness of "
    "the zone. A scale that grows with the tissue is an option of the record, and no law "
    "of the instrument."
)
_row("noise.0.scale_per_um", _all(0.0), _ONE_SCALE)
_row("noise.1.top", _all(_ANGIOVUE_CUT), _ZONE_BOUND.format(slab="deep"))
_row("noise.1.bottom", _all(_ANGIOVUE_END), _ZONE_BOUND.format(slab="deep"))
_row("noise.1.family", _all("laplace"), _zone("deep"))
_row("noise.1.scale", (0.0586, 0.0366, 0.0376), _zone("deep"))
_row("noise.1.offset", _all(0.0), _zone("deep"))
_row("noise.1.cells_min", _by_device(5.94, 14.0), _zone("deep"))
_row("noise.1.cells_per_um", _by_device(0.036, 0.0), _zone_growth(88, (True, False, False)))
_row("noise.1.corr_fast_px", _all(0.55), _zone("deep"))
_row("noise.1.corr_slow_px", _all(0.55), _zone("deep"))
_row("noise.1.scale_per_um", _all(0.0), _ONE_SCALE)
# --- residual motion ---------------------------------------------------------
_DETECTOR = "counted with the line detector of the measures"
_LINES = "the line events per picture along rows"
# The line events per picture in the real pictures of each preset, along rows and along
# columns, and how many of them are bright lines, dark lines and breaks.
_REAL_LINES = (
    f"{_ROSE_TRAINING}: 0.30 along rows (bright 0.10, dark 0.00, breaks 0.20) and 0.30 "
    "along columns (0.07, 0.00, 0.23)",
    f"{_OCTAGON}, 36 eyes at 3 mm: 0.97 along rows (bright 0.78, dark 0.17, breaks "
    "0.17) and 0.06 along columns",
    f"{_OCTAGON}, 36 eyes at 6 mm: 1.31 along rows (bright 1.19, dark 0.42, breaks "
    "0.06) and 0.03 along columns",
)
_TOO_MANY = (
    "Known to give too many bright lines: an earlier form of the chain with the start "
    "values of triton_3mm had 1.40 of them per picture where the real pictures have "
    "0.78, 0.66 from events and 0.74 from the small raises of single rows, which the "
    "detector counts as lines as well. The raises are to be fitted before the events."
)
_row(
    "motion.event_rate",
    (0.35, 1.0, 1.4),
    (
        "E: start value. Experiment: nominal acquisitions of one test network at this "
        f"rate, {_DETECTOR}. Statistic: bright lines per picture along rows and along "
        f"columns: 0.085 and 0.095 against 0.10 and 0.07 in {_ROSE_TRAINING}.",
        "E: start value of an earlier form of the chain. Data: "
        f"{_REAL_LINES[1]}. Statistic: {_LINES}. {_TOO_MANY}",
        "E: start value of an earlier form of the chain, not run in this one. Data: "
        f"{_REAL_LINES[2]}. Statistic: {_LINES}. {_TOO_MANY}",
    ),
)
_row(
    "motion.strip_rate",
    _by_device((0.18, 0.22), (0.0, 0.0)),
    _by_device(
        "E: start value. Experiment: nominal acquisitions of one test network with "
        f"strips at rates of 0.4 along rows and 0.3 along columns, {_DETECTOR}. "
        "Statistic: breaks per picture: 0.44 and 0.315 found against 0.20 and 0.23 in "
        f"{_ROSE_TRAINING}; the rates are those that were run times real over found.",
        "A: no strips: with one volume a strip would be an event without a line.",
    ),
)
_RUN_BEFORE = " Run at this value in an earlier form of the chain."
_SHARES = tuple(
    f"E: start value. Data: {real}. Statistic: {_LINES}, by their kind.{note}"
    for real, note in zip(_REAL_LINES, (_RUN_BEFORE, _RUN_BEFORE, ""))
)
_row("motion.bright_share", (0.3, 0.7, 0.8), _SHARES)
_row("motion.dark_share", (0.0, 0.15, 0.25), _SHARES)
_row(
    "motion.bright_strength",
    ((0.3, 0.9), (0.15, 1.0), (0.15, 0.85)),
    _by_device(
        "A: the share of the way to free flow by which a bright line raises a row.",
        f"F: Data: {_OCTAGON}, 36 eyes. Statistic: the bright rows of a picture and the "
        f"rows that step up by more than a number of grey levels. {_EARLIER}",
    ),
)
_row(
    "motion.dark_gain",
    _all((0.6, 0.9)),
    _by_device(
        "A: the gain of a dark line. Not read while dark_share is 0.",
        "A: the gain of a dark line.",
    ),
)
_row(
    "motion.offset_um",
    _by_device(30.0, 12.0),
    "A: the largest offset of the eye in an event, along each axis. The line detector "
    "finds a break from 2 pixels on.",
)
_row("motion.hold_lines", _all((2, 11)), "A: the B-scans for which an offset is held.")
_NO_RAISES = "A: start value: 0, no small raises of single rows on this device."
_RAISES = (
    f"F: start value, known not to be met. Data: {_OCTAGON}, 36 eyes. Statistic: the "
    "rows that step up by more than 10, 15 and 20 grey levels, and the share of the "
    "variance in whole rows: with the fitted mean of 0.03 the rows vary twice too much "
    f"(0.021 against 0.010 of the variance), hence 0.02. {_EARLIER} The line detector "
    "counts these rows as bright lines."
)
_row("motion.raise_share", (0.0, 0.3, 0.8), _by_device(_NO_RAISES, _RAISES))
_row("motion.raise_mean", _by_device(0.0, 0.02), _by_device(_NO_RAISES, _RAISES))
_row("motion.blink_lines", _all((3, 12)), "A: the B-scans that a blink covers.")
# --- display -----------------------------------------------------------------
_row("display.black", _all(0.0), "A: start value: 0, the zero of the signal.")
_row(
    "display.white",
    _all(1.30),
    _by_device(
        "E: start value. Experiment: an earlier form of the chain on three test networks "
        "at 3 mm. Statistic: the white that puts the 99th percentile of the superficial "
        f"picture at its real grey level; real: {_ROSE_ALL}.",
        "A: not read: the white of this preset is set for every picture "
        "(white_percentile). Holds the value of angiovue_3mm.",
    ),
)
_row(
    "display.white_percentile",
    _by_device(None, 99.0),
    _by_device(
        "A: none: the white of this preset is one level for every picture (white).",
        "E: start value. Experiment: the chain with the signal and the noise of "
        "triton_3mm behind three displays. Statistic: the share of pixels at grey 238 "
        "to 241 and above 241: 0.18 % and 0.88 % with the 99th percentile of a picture "
        "at grey 240, 0.91 % and 1.81 % with a ceiling at 240; real 0.26 % and 0.89 %, "
        f"{_OCTAGON}, the 36 superficial pictures of 3 mm.",
    ),
)
_row(
    "display.white_grey",
    _by_device(255, 240),
    _by_device(
        "A: not read while white_percentile is None; 255 is the grey level at which "
        "white is shown.",
        f"F: Data: {_OCTAGON}, the 36 pictures of each field. Statistic: the grey level "
        "of the plateau of wide vessels and of the 99th percentile of a picture: 239, "
        "and 238 to 241 in every picture.",
    ),
)
_row(
    "display.gamma",
    _all(1.0),
    "A: a straight display; nothing in the real pictures settles a bend.",
)
_row(
    "display.levels",
    _by_device(84, 256),
    _by_device(
        f"F: Data: {_ROSE_ALL}. Statistic: the number of grey levels that the pictures "
        "use.",
        "A: every grey level of an 8-bit picture.",
    ),
)
_row(
    "display.jpeg_quality",
    _by_device(None, 75),
    _by_device(
        "A: none: no JPEG step.",
        f"F: Data: {_OCTAGON}. Statistic: the quantisation tables of its picture files.",
    ),
)
_row("display.local_background", _all((0.0, 0.0)), "A: start value: none on this device.")
_row("display.row_offset_removal", _all(0.0), "A: start value: none on this device.")
_row(
    "display_gain_sd",
    _by_device(0.034, 0.0),
    _by_device(
        f"F: Data: {_ROSE_ALL}. Statistic: the plateau of wide vessels between the "
        "pictures of the device, as the standard deviation of its logarithm: 0.034.",
        "D: 0: the white of this preset is set for every picture, so a gain before the "
        f"display changes no picture. Between the pictures of {_OCTAGON} the plateau "
        "varies by 0.013.",
    ),
)

# ----------------------------------------------------------------------------
# the notes
# ----------------------------------------------------------------------------
# Two lines of what a preset must not be taken to claim, each completing the sentence
# "A preset does not claim ..." and standing with the presets that it holds for: what
# trials of the forms of the instrument on layouts of real pictures allow to be said.
NOT_CLAIMED: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "that it gives the continuity of a real capillary bed: on layouts traced from "
        f"pictures of {_OCTAGON} every form of the chain is too open (3 to 6 free ends "
        "per mm too many; a closed share of 0.03 to 0.05 for a real 0.064), an excess "
        "that goes with the lumen that is given to a traced line, and on networks every "
        "form is too closed.",
        NAMES,
    ),
    (
        "that 'as beaded as real' is one thing: on the same eyes of a Triton three "
        "measures of beading give three answers. The beading along a ridge is met (from "
        "0.7 standard deviations of the real pictures below them to 0.1 above), the "
        "beading along whole strands is 3.3 to 3.6 standard deviations too high and a "
        f"third measure 0.4 to 0.8 ({_OCTAGON}).",
        NAMES,
    ),
)
# What the randomiser takes for a scan of a preset of this module in the place of its
# own number: the shape of the gamma number by which the motion of a scan differs from
# that of the nominal scan.
RANDOMISER: dict[str, float] = {"motion_shape": 1.5}
# Where that number comes from, and what the spread of the background and of the black
# level between scans, two numbers that the randomiser assumes, were set against: the
# entries that hold for a scan of a preset of this module in the place of those of the
# randomiser, by the names of its numbers.
_SPREAD_ASSUMED = (
    "A: assumed, and not tested. Renderings of Triton by an earlier form of the "
    "instrument varied too little between scans in the grey level of the core of the "
    "avascular zone and in the share of black pixels there: 0.55 and 0.60 of the standard "
    f"deviation between the 36 pictures of 3 mm of {_OCTAGON}."
)
RANDOMISER_EVIDENCE: dict[str, str] = {
    "motion_shape": (
        f"F: Data: {_OCTAGON}, 36 eyes of 6 mm. Statistic: the count of bright lines "
        "per picture, which varies more between pictures than a Poisson number does: "
        "mean 0.56, variance 0.91. The 1.5 is a start value: the number that an "
        "earlier form of the chain held for that spread, carried over as it was. It is "
        "not what these two numbers give by themselves, a shape of 0.90 as the square "
        "of the mean over the variance less the mean. To be fitted again."
    ),
    "background_sd": _SPREAD_ASSUMED,
    "black_shift_sd": _SPREAD_ASSUMED,
}
