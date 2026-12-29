E = [
(
"""A preset with the eighteen forms that are off by default all on is made here too, with a scan
of it""",
"""A preset with the twenty-one forms that are off by default all on is made here too, with a scan
of it""",
),
(
"""    \"\"\"A preset with the eighteen forms that are off by default all on, each strong enough
    to be seen: a noise that comes in clusters, has a part that every row has in common, is
    stronger where the tissue is thin, is drawn out into strokes and, where it is of the normal
    family, leans to bright values; a slab that loses a share of its flow to the removal of
    projections, one that this removal leaves grey, by what the slab shows of its own, one
    whose noise it takes a level from, one whose noise goes with the flow about it, one with a
    stronger speckle, one that loses a background of its own, one with a haze about the vessels
    above it and one with a soft grey about the feet of rising venules; a
    local background and a wide one of the picture held
    at a level, the gaps of thin vessels and a drift of the eye.\"\"\"""",
"""    \"\"\"A preset with the twenty-one forms that are off by default all on, each strong enough
    to be seen: a noise that comes in clusters, has a part that every row has in common, is
    stronger where the tissue is thin, is drawn out into strokes and, where it is of the normal
    family, leans to bright values; a slab that loses a share of its flow to the removal of
    projections, one that this removal leaves grey, by what the slab shows of its own, one
    whose noise it takes a level from, one whose noise goes with the flow about it, one with a
    stronger speckle, one that loses a background of its own, one with a haze about the vessels
    above it, one with a soft grey about the feet of rising venules and one with a faint grey
    ground in patches; a local background and a wide one of the picture held at a level, the
    gaps of thin vessels, a brightness of its own for every small vessel of the deeper beds,
    a speckle that is alike along a row as the spots of a beam are, and a drift of the eye.\"\"\"""",
),
(
"""        speckle_below=1.4,
        removal_haze=(0.1, 35.0),
    )
    return with_drift(formed, 2.5, 0.8, 0.05)
""",
"""        speckle_below=1.4,
        removal_haze=(0.1, 35.0),
        uneven=MANY_SHARES,
        veil=GREY_PATCHES,
        speckle_rule="beam",
    )
    return with_drift(formed, 2.5, 0.8, 0.05)
""",
),
(
"""# Gaps that take much of a thin vessel, with an edge that is neither hard nor wide.
MANY_GAPS = Gaps(looks=1.6, power=1.5, left=0.2, soft=0.4, width_px=0.8)
""",
"""# Gaps that take much of a thin vessel, with an edge that is neither hard nor wide.
MANY_GAPS = Gaps(looks=1.6, power=1.5, left=0.2, soft=0.4, width_px=0.8)
# Shares of the small vessels of the deeper beds that lie far apart, and a grey ground that is
# whole where a tenth of the tissue lies over lumen and has a grain.
MANY_SHARES = Uneven(
    capillaries=(0.2, 1.5), venules=(0.5, 1.0), along_um=60.0, patches=(0.6, 150.0)
)
GREY_PATCHES = Veil(
    level=0.1, patches_um=120.0, begins=0.2, reach_um=60.0, lumen=0.1, grain=0.5
)
""",
),
(
"""    \"\"\"The eighteen forms as the record of a shot and a data set name them, of a preset that""",
"""    \"\"\"The twenty-one forms as the record of a shot and a data set name them, of a preset that""",
),
(
"""        "gaps": None,
        "drift_um": 0.0,
""",
"""        "gaps": None,
        "uneven": None,
        "veil": None,
        "speckle_rule": "chain",
        "drift_um": 0.0,
""",
),
]
E.append((
"from vivarium_eye_vessels.octa.presets import Gaps, Preset, preset\n",
"from vivarium_eye_vessels.octa.presets import Gaps, Preset, Uneven, Veil, preset\n",
))
