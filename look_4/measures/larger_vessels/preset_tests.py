F="tests/test_octa_presets.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
ch("``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with six forms","``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with eight forms")
ch('''# What plex_3mm_matched has in the place of a number of plex_3mm, and the six forms that
''','''# What plex_3mm_matched has in the place of a number of plex_3mm, and the eight forms that
''')
for a,b in (('"overlap_b": 0.511','"overlap_b": 0.7'),('"speckle_corr": 0.857','"speckle_corr": 0.7'),('"removal_residue": 0.064','"removal_residue": 0.112'),('"removal_loss": 0.701','"removal_loss": 0.893'),('"removal_loss_power": 2.06','"removal_loss_power": 2.2'),('"removal_grey": 0.141','"removal_grey": 0.1'),
 ('    "removal_grey_power": 8.7,\n','    "removal_grey_power": 5.77,\n    "removal_veil": 0.25,\n    "removal_veil_power": 10.0,\n    "removal_veil_um": 35.0,\n    "removal_background": (0.831, 14.0),\n'),
 ('"slabs.superficial.bottom": ("IPL_INL", -18.0)','"slabs.superficial.bottom": ("IPL_INL", 2.0)'),('"slabs.deep.top": ("ZEISS_IPL", -24.0)','"slabs.deep.top": ("ZEISS_IPL", -45.0)'),('"slabs.deep.gain": 0.923','"slabs.deep.gain": 0.968'),('"noise.0.bottom": ("IPL_INL", -18.0)','"noise.0.bottom": ("IPL_INL", 2.0)'),('"noise.1.top": ("ZEISS_IPL", -24.0)','"noise.1.top": ("ZEISS_IPL", -45.0)'),
 ('"noise.1.scale": 0.0212','"noise.1.scale": 0.015'),('"noise.1.offset": -0.0018','"noise.1.offset": 0.00492'),('"noise.1.corr_fast_px": 0.711','"noise.1.corr_fast_px": 0.798'),('"noise.1.corr_slow_px": 0.532','"noise.1.corr_slow_px": 0.603'),('"noise.1.scale_per_um": 0.0157','"noise.1.scale_per_um": 0.02')): ch(a,b)
ch('''# Of these the numbers of the search on pictures of the deep slab, four of which say what the
# removal of projections takes from it and leaves there; the cut at which the superficial slab
# ends; the bounds of the noise zones, which follow from the two slabs; and the three numbers
# of the drift. Every other one is a number of the search on pictures of the superficial slab.
OF_THE_REMOVAL = (
    "removal_loss",
    "removal_loss_power",
    "removal_grey",
    "removal_grey_power",
)
OF_THE_DEEP_SEARCH = (
    "looks_max",
    "removal_residue",
    *OF_THE_REMOVAL,
''','''# Of these the numbers of the search on pictures of the deep slab, four of which say what the
# removal of projections takes from it and leaves there and one what that slab loses then; the
# numbers that readers chose, the veil, the likeness of the speckle, the cut at which the
# superficial slab ends and that at which the deep one begins; the bounds of the noise zones,
# which follow from the two slabs; and the three numbers of the drift. Every other one is a
# number of the search on pictures of the superficial slab.
OF_THE_REMOVAL = (
    "removal_loss",
    "removal_loss_power",
    "removal_grey",
    "removal_grey_power",
)
OF_THE_VEIL = ("removal_veil", "removal_veil_power", "removal_veil_um")
ITS_BACKGROUND = "removal_background"
OF_THE_SPECKLE = ("overlap_b", "speckle_corr")
OF_THE_DEEP_SEARCH = (
    "looks_max",
    "removal_residue",
    *OF_THE_REMOVAL,
    ITS_BACKGROUND,
''')
ch('''    if place not in (*OF_THE_DEEP_SEARCH, THE_CUT, THE_TOP, *OF_THE_ZONES, *OF_THE_DRIFT)
''','''    if place not in (*OF_THE_DEEP_SEARCH, THE_CUT, THE_TOP, *OF_THE_ZONES, *OF_THE_DRIFT)
    and place not in (*OF_THE_VEIL, *OF_THE_SPECKLE)
''')
ch('''# The numbers of the six forms with which each of them is off, by the last word of their
''','''# The numbers of the eight forms with which each of them is off, by the last word of their
''')
ch('''    "removal_grey_power": 1.0,
    "drift_um": 0.0,
''','''    "removal_grey_power": 1.0,
    "removal_veil": 0.0,
    "removal_veil_power": 1.0,
    "removal_veil_um": 0.0,
    "removal_background": (0.0, 0.0),
    "drift_um": 0.0,
''')
ch('''    two tables of six presets have the same rows in the same order, and none for the six
    forms, which are off in these six.''','''    two tables of six presets have the same rows in the same order, and none for the eight
    forms, which are off in these six.''')
ch('''        for form in ("gaps", *OF_THE_REMOVAL):
''','''        for form in ("gaps", *OF_THE_REMOVAL, *OF_THE_VEIL, ITS_BACKGROUND):
''')
ch('''    """Whether a place of a preset with these numbers belongs to one of the six forms,
    and the form is on: by its record, by its level, by its share, or, for the three
    numbers of the drift, by its step, and for a power by what it is the power of."""
''','''    """Whether a place of a preset with these numbers belongs to one of the eight forms,
    and the form is on: by its record, by its level, by its share, or, for the three
    numbers of the drift, by its step, for a power by what it is the power of, and for the
    length of the veil by the veil."""
''')
ch('''        return bool(numbers[place.removesuffix("_power")] > 0)
''','''        return bool(numbers[place.removesuffix("_power")] > 0)
    if place == "removal_veil_um":
        return bool(numbers["removal_veil"] > 0)
''')
ch('''    but for one of the six forms where the form is off."""''','''    but for one of the eight forms where the form is off."""''')
ch('''and, as its number has it, in the inner one. Six more forms are off in every preset but
''','''and, as its number has it, in the inner one. Eight more forms are off in every preset but
''')
ch('''        assert len(of_the_last) == 14
''','''        assert len(of_the_last) == 18
''')
ch('''    # a preset has 37 fields, and the five that are of such forms have a default; of the
''','''    # a preset has 41 fields, and the nine that are of such forms have a default; of the
''')
ch('''    assert len(dataclasses.fields(Preset)) == 37
''','''    assert len(dataclasses.fields(Preset)) == 41
''')
ch('''        *(f"Preset.{place}" for place in OF_THE_REMOVAL),
        "Noise.scale_per_um",
''','''        *(f"Preset.{place}" for place in (*OF_THE_REMOVAL, *OF_THE_VEIL, ITS_BACKGROUND)),
        "Noise.scale_per_um",
''')
ch('''    slab. What the removal takes from the deep slab and leaves there has before that what
    was read on pairs of pictures, which a test below holds. The top of the deep slab is
    of readers, AI vision models, who put versions of the model in order, and its entry says
    what they put before what and what a search had returned. The cut of the superficial slab
    and the drift of the eye are numbers of neither search, and the tests below hold their
    entries.''','''    slab. What the removal takes from the deep slab and leaves there has before that what
    was read on pairs of pictures, which a test below holds. The top of the deep slab, the
    cut of the superficial one, the likeness of the speckle and the veil are of readers, AI
    vision models, who put versions of the model in order, and their entries say what they put
    before what. The drift of the eye is of neither, and a test below holds its entries.''')
ch('''            {"noise.1.scale_per_um", *OF_THE_REMOVAL},
''','''            {"noise.1.scale_per_um", *OF_THE_REMOVAL, ITS_BACKGROUND},
''')
a=t.index("    # the top of the deep slab was chosen by readers after a search, and lies between two\n"); b=t.index("def assert_the_published_pictures_are_cited(data: str) -> None:",a)
t=t[:a]+'''    # what readers chose: which pictures they put in order, what those differed in, beside
    # which real ones, and what they put before what, in so many of their twelve orders
    of_readers = {
        THE_TOP: ("deep", "where the slab begins", ["eight"]),
        THE_CUT: ("superficial", "where the slab ends", ["eleven", "eleven", "seven"]),
        **dict.fromkeys(
            OF_THE_SPECKLE,
            ("superficial", "how alike the speckle of neighbouring A-scans is", ["ten", "nine"]),
        ),
        **dict.fromkeys(
            OF_THE_VEIL,
            ("deep", "the greys that the removal of projections leaves", ["eight", "ten"]),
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
        assert re.findall(r"in (\\w+)(?: of twelve|\\.)", statistic)[: len(orders)] == orders
    # the two numbers of a kind have one reading, and say so each
    for of_a_kind in (OF_THE_SPECKLE, OF_THE_VEIL):
        (reading,) = {entries[place].split("Experiment: ")[1] for place in of_a_kind}
        assert len({entries[place] for place in of_a_kind}) == len(of_a_kind), reading
    top = entries[THE_TOP]
    assert "A search had returned 29.9 um. " in top and MATCHED[THE_TOP] == ("ZEISS_IPL", -45.0)
    real, before, now = (
        tuple(float(number) for number in found)
        for found in re.search(
            r"is ([\\d.]+) to ([\\d.]+) in the four published pictures of the deep slab, "
            r"([\\d.]+) to ([\\d.]+) in three eyes of the model cut 29\\.9 um above that rule and "
            r"([\\d.]+) to ([\\d.]+) with 45 um\\.",
            top,
        ).groups()
        and (lambda n: (n[:2], n[2:4], n[4:]))(
            re.search(
                r"is ([\\d.]+) to ([\\d.]+) in the four published pictures of the deep slab, "
                r"([\\d.]+) to ([\\d.]+) in three eyes of the model cut 29\\.9 um above that rule "
                r"and ([\\d.]+) to ([\\d.]+) with 45 um\\.",
                top,
            ).groups()
        )
    )
    assert real[1] - 0.01 < now[1] < before[1] and now[0] < before[0]


'''+t[b:]
# the cut
a=t.index('''    of_the_slab = entries[THE_CUT]
    assert of_the_slab.startswith("E: start value. The superficial slab ends above the bor")
'''); b=t.index('''    ends, begins = (entries[place] for place in OF_THE_ZONES)
''',a)
t=t[:a]+'''    of_the_slab = entries[THE_CUT]
    assert of_the_slab.startswith("E: start value. The superficial slab ends a little below ")
    assert "all of the superficial bed of an eye with side trees and the upper" in of_the_slab
    three = r"([\\d.]+), ([\\d.]+) and ([\\d.]+)"
    counted = re.search(
        r"Closed dark cells beside the edge of the dark centre, a mm of that edge, in the "
        rf"three strips of 0\\.1 mm outside it: {three} in four of the published pictures of "
        rf"the superficial slab, {three} in nine eyes with side trees cut by that rule, and "
        rf"{three} in two such eyes with the superficial bed alone\\.",
        of_the_slab,
    )
    assert counted
    numbers = [float(number) for number in counted.groups()]
    for real, by_the_rule, alone in zip(numbers[:3], numbers[3:6], numbers[6:]):
        assert abs(alone - real) < 0.5 * (by_the_rule - real)
    assert "is what the published pictures ask for under the layer model of this" in of_the_slab
    assert "and no finding on the software of the device. Whether the model has" in of_the_slab
    assert "otherwise than by the published rule is not known." in of_the_slab
'''+t[b:]
ch('''assert of("was found with the six forms") == matched''','''assert of("was found with the eight forms") == matched''')
open(F,"w").write(t)
