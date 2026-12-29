E = [
('''``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with eighteen forms
that the first six have off: ``MATCHED`` holds what it has in the place of ``plex_3mm``. The
eighth, ``plex_3mm_export``, is the seventh with the numbers of its look fitted on scans as the
device exports them and with twelve of those forms off: ``EXPORTED`` holds its numbers.
''', '''``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with twenty forms
that the first six have off: ``MATCHED`` holds what it has in the place of ``plex_3mm``. The
eighth, ``plex_3mm_export``, is the seventh with the numbers of its look fitted on scans as the
device exports them, with fifteen of those forms off and with one that the seventh has off:
``EXPORTED`` holds its numbers.
'''),
('''and the tests hold that, what the other forms compute (the law of a look that is the
mean of Weibull variates), and what a preset must not be taken to claim. What the eight
forms compute that are off in six of the presets is held by a file of their own
(``tests/test_octa_forms.py``).
''', '''and the tests hold that, what the other forms compute (the law of a look that is the
mean of Weibull variates), and what a preset must not be taken to claim. What the
twenty-one forms compute that are off in six of the presets is held by a file of their own
(``tests/test_octa_forms.py``).
'''),
('''    "removal_residue": 0.0,
    "removal_loss": 0.683,
    "removal_grey": 0.0759,
    "removal_near": (0.0952, 94.8),
    "removal_noise": (0.1, 3.16),
    "removal_background": (0.831, 11.7),
    "foot_grey": (0.0095, 90.0),
    "noise_beside_flow": (3.17, 37.4),
    "speckle_below": 1.38,
    "removal_haze": (0.0272, 40.1),
    "smooth_px": 0.571,
    "slabs.superficial.bottom": ("ZEISS_IPL", -16.0),
    "slabs.deep.top": ("ZEISS_IPL", -16.0),
''', '''    "removal_residue": 0.0,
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
'''),
('''    "noise.1.corr_fast_px": 0.517,
    "noise.1.corr_slow_px": 0.167,
    "noise.1.clusters": (0.0272, 82.9),
    "noise.1.strokes_px": (0.764, 0.066),
    "noise.1.skew": 0.695,
''', '''    "noise.1.corr_fast_px": 0.6,
    "noise.1.corr_slow_px": 0.42,
    "noise.1.clusters": (0.0272, 82.9),
    "noise.1.strokes_px": (0.764, 0.066),
    "noise.1.skew": 0.6,
'''),
('''    "gaps.looks": 0.578,
    "gaps.power": 1.63,
''', '''    "gaps.looks": 0.4,
    "gaps.power": 1.63,
'''),
('''    "noise.1.clusters",
    "noise.1.strokes_px",
    "noise.1.skew",
    "display.background_most",
    "display.background_wide",
)
# Of those of plex_3mm_matched the one number''', '''    "noise.1.clusters",
    "noise.1.strokes_px",
    "noise.1.skew",
    "speckle_rule",
    "uneven",
    "veil",
    "display.background_most",
    "display.background_wide",
)
# Of those of plex_3mm_matched the one number'''),
('''# the feet of the venules; those of a search over the noise and the display of the superficial
# slab alone, but for two that a count set; the likeness of the speckle, which readers chose;
''', '''# the feet of the venules; those that readers chose on deep pictures, or that go with them: the
# share of its signal that a small vessel gives, the grey ground in patches, and what of the
# camera was set with them; those of a search over the noise and the display of the superficial
# slab alone, but for two that a count set; the likeness of the speckle, which readers chose;
'''),
('''OF_THE_REMOVAL = ("removal_loss", "removal_grey")
MORE_OF_THE_REMOVAL = ("removal_near", "removal_noise")
''', '''OF_THE_REMOVAL = ("removal_loss",)
ITS_COPY = "removal_grey"
MORE_OF_THE_REMOVAL = ("removal_near", "removal_noise")
'''),
('''OF_THE_GRAIN = ("noise.1.strokes_px", "noise.1.skew")
OF_THE_DEEP_CAMERA = (
''', '''OF_THE_GRAIN = ("noise.1.strokes_px",)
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
'''),
('''    "noise.1.scale",
    "noise.1.offset",
    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    "noise.1.clusters",
    *OF_THE_GRAIN,
''', '''    "noise.1.scale",
    "noise.1.offset",
    "noise.1.clusters",
    *OF_THE_GRAIN,
'''),
('''    and place not in (*OF_THE_DEEP_CAMERA, *OF_THE_UPPER_CAMERA, *OF_THE_SPECKLE)
    and place not in (*OF_A_COUNT, *OF_THE_LOOKS)
)
# The numbers of the eighteen forms with which each of them is off, by the last word of their
# place. A form that is off has no evidence.
''', '''    and place not in (*OF_THE_DEEP_CAMERA, *OF_THE_UPPER_CAMERA, *OF_THE_SPECKLE)
    and place not in (*OF_A_COUNT, *OF_THE_LOOKS, *OF_THE_DEEP_READERS)
)
# The numbers of the twenty-one forms with which each of them is off, by the last word of
# their place. A form that is off has no evidence.
'''),
('''    "background_most": 0.0,
    "background_wide": (0.0, 0.0),
    "gaps": None,
}
''', '''    "background_most": 0.0,
    "background_wide": (0.0, 0.0),
    "gaps": None,
    "uneven": None,
    "veil": None,
    "speckle_rule": "chain",
}
'''),
('''    two tables of six presets have the same rows in the same order, and none for the
    eighteen forms, which are off in these six. The seventh has the column of ``plex_3mm`` with
''', '''    two tables of six presets have the same rows in the same order, and none for the
    twenty-one forms, which are off in these six. The seventh has the column of ``plex_3mm`` with
'''),
('''        for form in (
            *("gaps", *OF_THE_REMOVAL, *MORE_OF_THE_REMOVAL),
            *(ITS_BACKGROUND, AT_THE_FEET, BESIDE_FLOW, ITS_SPECKLE, ITS_HAZE),
        ):
            of_preset[form] = OFF[form]
    matched = {**table["plex_3mm"], "name": THE_MATCHED, **MATCHED}
    del matched["gaps"]
    off = {place: OFF[place.split(".")[-1]] for place in OFF_ON_EXPORTS}
    return {
        **table,
        THE_MATCHED: matched,
        THE_EXPORT: {**matched, "name": THE_EXPORT, **off, **EXPORTED},
    }
''', '''        for form in (
            *("gaps", "uneven", "veil", "speckle_rule"),
            *(*OF_THE_REMOVAL, ITS_COPY, *MORE_OF_THE_REMOVAL),
            *(ITS_BACKGROUND, AT_THE_FEET, BESIDE_FLOW, ITS_SPECKLE, ITS_HAZE),
        ):
            of_preset[form] = OFF[form]
    matched = {**table["plex_3mm"], "name": THE_MATCHED, **MATCHED}
    for record in ("gaps", "uneven", "veil"):
        del matched[record]
    off = {place: OFF[place.split(".")[-1]] for place in OFF_ON_EXPORTS}
    exported = {**matched, "name": THE_EXPORT, **off, **EXPORTED}
    for place in (*OF_THE_SHARES, *OF_THE_VEIL):
        del exported[place]
    return {**table, THE_MATCHED: matched, THE_EXPORT: exported}
'''),
('''    """Whether a place of a preset with these numbers belongs to one of the eighteen forms,
    and the form is on: by its record, by its level, by its share, by either of the two, by a
    speckle that is another than that of the first slab, or,
    for the three numbers of the drift, by its step."""
    if place.startswith("gaps."):
        return True
''', '''    """Whether a place of a preset with these numbers belongs to one of the twenty-one forms,
    and the form is on: by its record, by its level, by its share, by either of the two, by a
    speckle that is another than that of the first slab, by its word, or,
    for the three numbers of the drift, by its step."""
    if place.startswith(("gaps.", "uneven.", "veil.")):
        return True
'''),
('''    if place in ("removal_noise", ITS_SPECKLE):
        return bool(numbers[place] != OFF[place])
''', '''    if place in ("removal_noise", ITS_SPECKLE, "speckle_rule"):
        return bool(numbers[place] != OFF[place])
'''),
('''    """Whether a number of a preset is to have an entry of evidence: every number is,
    but for one of the eighteen forms where the form is off."""
''', '''    """Whether a number of a preset is to have an entry of evidence: every number is,
    but for one of the twenty-one forms where the form is off."""
'''),
]
