"""tests/test_octa_presets.py for seven forms, half the loss in proportion and no veil."""
exec(open("/dev/shm/look2/no_veil_tests.py").read().split('edit("tests/octa_helpers.py"')[0])
F = "tests/test_octa_presets.py"
edit(F, [
    ("``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with eight forms", "``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with seven forms", 1),
    ("# What plex_3mm_matched has in the place of a number of plex_3mm, and the eight forms that", "# What plex_3mm_matched has in the place of a number of plex_3mm, and the seven forms that", 1),
    ('''    "removal_loss": 0.893,
    "removal_loss_power": 2.2,
''', '''    "removal_loss": 0.5,
    "removal_loss_power": 1.0,
''', 1),
    ('''    "removal_veil": 0.25,
    "removal_veil_power": 10.0,
    "removal_veil_um": 35.0,
''', "", 1),
    ('''# Of these the numbers of the search on pictures of the deep slab, four of which say what the
# removal of projections takes from it and leaves there and one what that slab loses then; the
# numbers that readers chose, the veil, the likeness of the speckle, the noise of the inner
# zone, the cut at which the superficial slab ends and that at which the deep one begins; the
# bounds of the noise zones, which follow from the two slabs; and the three numbers of the
# drift. Every other one is a number of the search on pictures of the superficial slab.
''', '''# Of these the numbers of the search on pictures of the deep slab, one of which is the power
# of the grey that the removal of projections leaves there and one what that slab loses then;
# the numbers that readers chose, how much the removal takes from the slab and leaves of a
# grey, the likeness of the speckle, the noise of the inner zone, the cut at which the
# superficial slab ends and that at which the deep one begins; the bounds of the noise zones,
# which follow from the two slabs; and the three numbers of the drift. Every other one is a
# number of the search on pictures of the superficial slab.
''', 1),
    ('''OF_THE_VEIL = ("removal_veil", "removal_veil_power", "removal_veil_um")
''', '''CHOSEN_OF_THE_REMOVAL = OF_THE_REMOVAL[:3]
''', 1),
    ('''    "looks_max",
    "removal_residue",
    *OF_THE_REMOVAL,
    ITS_BACKGROUND,
''', '''    "looks_max",
    "removal_residue",
    "removal_grey_power",
    ITS_BACKGROUND,
''', 1),
    ("    and place not in (*OF_THE_VEIL, *OF_THE_SPECKLE, *OF_THE_GRAIN)\n", "    and place not in (*CHOSEN_OF_THE_REMOVAL, *OF_THE_SPECKLE, *OF_THE_GRAIN)\n", 1),
    ("# The numbers of the eight forms with which each of them is off", "# The numbers of the seven forms with which each of them is off", 1),
    ('''    "removal_veil": 0.0,
    "removal_veil_power": 1.0,
    "removal_veil_um": 0.0,
''', "", 1),
    ("    two tables of six presets have the same rows in the same order, and none for the eight\n", "    two tables of six presets have the same rows in the same order, and none for the seven\n", 1),
    ('for form in ("gaps", *OF_THE_REMOVAL, *OF_THE_VEIL, ITS_BACKGROUND):', 'for form in ("gaps", *OF_THE_REMOVAL, ITS_BACKGROUND):', 1),
    ('''    """Whether a place of a preset with these numbers belongs to one of the eight forms,
    and the form is on: by its record, by its level, by its share, or, for the three
    numbers of the drift, by its step, for a power by what it is the power of, and for the
    length of the veil by the veil."""
''', '''    """Whether a place of a preset with these numbers belongs to one of the seven forms,
    and the form is on: by its record, by its level, by its share, or, for the three
    numbers of the drift, by its step, and for a power by what it is the power of."""
''', 1),
    ('''    if place == "removal_veil_um":
        return bool(numbers["removal_veil"] > 0)
''', "", 1),
    ("    but for one of the eight forms where the form is off.", "    but for one of the seven forms where the form is off.", 1),
    ("    and, as its number has it, in the inner one. Eight more forms are off in every preset but\n", "    and, as its number has it, in the inner one. Seven more forms are off in every preset but\n", 1),
    ("        assert len(of_the_last) == 18\n", "        assert len(of_the_last) == 15\n", 1),
    ("    # a preset has 41 fields, and the nine that are of such forms have a default; of the\n", "    # a preset has 38 fields, and the six that are of such forms have a default; of the\n", 1),
    ("    assert len(dataclasses.fields(Preset)) == 41\n", "    assert len(dataclasses.fields(Preset)) == 38\n", 1),
    ('(f"Preset.{place}" for place in (*OF_THE_REMOVAL, *OF_THE_VEIL, ITS_BACKGROUND)),', '(f"Preset.{place}" for place in (*OF_THE_REMOVAL, ITS_BACKGROUND)),', 1),
    ("    eighteen more for the eight forms that it has on.", "    fifteen more for the seven forms that it has on.", 1),
    ("    assert counts == [80, 80, 80, 80, 84, 84, 102] and sum(counts) == 590\n", "    assert counts == [80, 80, 80, 80, 84, 84, 99] and sum(counts) == 587\n", 1),
    ('("plex_3mm_matched", [12, 8, 7, 43, 32])', '("plex_3mm_matched", [12, 8, 7, 40, 32])', 1),
    ('''    ones, and for the numbers of the deep slab, of the outer noise zone, of the removal of
    projections and for the looks that an A-scan sees a search on pictures of the deep
    slab. What the removal takes from the deep slab and leaves there has before that what
    was read on pairs of pictures, which a test below holds. The top of the deep slab, the
    cut of the superficial one, the likeness of the speckle, the noise of the inner zone and
    the veil are of readers, AI vision models, who put versions of the model in order, and
    their entries say what they put before what. The drift of the eye is of neither, and a test below holds its entries. Every other entry is that of ``plex_3mm`` and
    says that the number is carried from it; the entries of the slab rule of the device say
''', '''    ones, and for the numbers of the deep slab, of the outer noise zone and for the looks
    that an A-scan sees a search on pictures of the deep slab. The top of the deep slab, the
    cut of the superficial one, the likeness of the speckle, the noise of the inner zone and
    how much the removal of projections takes from the deep slab and leaves of a grey are of
    readers, AI vision models, who put versions of the model in order, and their entries say
    what they put before what; what the removal does has before that what was read on pairs
    of pictures, which a test below holds. The drift of the eye is of neither, and a test
    below holds its entries. Every other entry is that of ``plex_3mm`` and says that the
    number is carried from it; the entries of the slab rule of the device say
''', 1),
    ('''            {"noise.1.scale_per_um", *OF_THE_REMOVAL, ITS_BACKGROUND},
''', '''            {"noise.1.scale_per_um", "removal_grey_power", ITS_BACKGROUND},
''', 1),
    ('''        **dict.fromkeys(
            OF_THE_VEIL,
            ("deep", "the greys that the removal of projections leaves", ["eight", "ten"]),
        ),
''', '''        **dict.fromkeys(
            CHOSEN_OF_THE_REMOVAL,
            (
                "deep",
                "what the removal of projections takes from the slab and what it leaves there",
                ["twelve", "twelve", "nine"],
            ),
        ),
''', 1),
    ("    for of_a_kind in (OF_THE_SPECKLE, OF_THE_VEIL, OF_THE_GRAIN):\n", "    for of_a_kind in (OF_THE_SPECKLE, CHOSEN_OF_THE_REMOVAL, OF_THE_GRAIN):\n", 1),
    ("    # the two numbers of a kind have one reading, and say so each\n", "    # the numbers of a kind have one reading, and each says what it is\n", 1),
    ('''    real, before, now = (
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
''', '''    outwards = re.search(
        r"is ([\\d.]+) to ([\\d.]+) in the four published pictures of the deep slab, "
        r"([\\d.]+) to ([\\d.]+) in three eyes of the model cut 29\\.9 um above that rule and "
        r"([\\d.]+) to ([\\d.]+) with 45 um\\.",
        top,
    )
    assert outwards
    of_pictures = [float(number) for number in outwards.groups()]
    real, before, now = of_pictures[:2], of_pictures[2:4], of_pictures[4:]
    assert real[1] < now[1] < before[1] and now[0] < before[0]
    # the loss and the grey of the readers are no longer those of the search
    of_the_search = {
        "removal_loss_power": r"The search had returned ([\\d.]+), beside a loss of [\\d.]+:",
        "removal_grey": r"The search had returned ([\\d.]+) V\\.",
    }
    for place, words in of_the_search.items():
        returned = re.search(words, entries[place])
        assert returned and MATCHED[place] < float(returned.group(1)), place
''', 1),
    ('''    assert "all of the superficial bed of an eye with side trees and the upper" in of_the_slab
''', '''    assert (
        "all of the superficial bed of an eye with side trees and more than half of the "
        "intermediate one"
    ) in of_the_slab
''', 1),
    ('''    """What the deep slab of ``plex_3mm_matched`` loses to the removal of projections, and
    the grey that is left there, are four numbers of the search on deep pictures, and before
    the words on that search their entries say what was read on published pairs of a
    superficial and a deep picture. For the loss, how bright the deep one is at seven steps
''', '''    """What the deep slab of ``plex_3mm_matched`` loses to the removal of projections, and
    the grey that is left there, are four numbers, three that readers chose and one of the
    search on deep pictures, and before the words on readers or search their entries say what
    was read on published pairs of a superficial and a deep picture. For the loss, how bright the deep one is at seven steps
''', 1),
    ('''    assert "What in the device leaves a grey there has not been measured. " in grey
    by_readers = re.search(
        r"The last search returned ([\\d.]+) V with no veil beside it\\. Readers, AI vision "
        r"models, put pictures with ([\\d.]+) V before those with ([\\d.]+) V in eight of "
        r"twelve orders, and those with a veil as well before both \\(removal_veil\\)\\.$",
        grey,
    )
    assert by_readers and by_readers.group(1) == by_readers.group(3)
    assert MATCHED["removal_grey"] < float(by_readers.group(1))
''', '''    assert "What in the device leaves a grey there has not been measured. " in grey
''', 1),
    ('''    # a loss without a power and one without a grey were tried, and said to be so
    in_proportion = "With a loss in proportion the search came less near to the published"
    assert in_proportion in entries["removal_loss_power"]
    assert "Without a grey the search came less near to the published numbers." in grey
''', '''    # a loss without a grey was tried, and is said to be so; and with the numbers that readers
    # chose the inside of a wide vessel has the percentiles of the published pictures
    assert "Without a grey a search came less near to the published numbers." in grey
    four = r"(\\d\\.\\d\\d(?:, \\d\\.\\d\\d){2} and \\d\\.\\d\\d)"
    for place in CHOSEN_OF_THE_REMOVAL:
        under = re.search(
            rf"the deep one has {four} times its mean at the 20th, 50th, 80th and 95th "
            rf"percentile in the mean of four published pairs, {four} in that of nine eyes of "
            r"the model with these numbers, and ([\\d.]+) and ([\\d.]+) of the fine structure",
            entries[place],
        )
        assert under
        published, of_the_model = (
            [float(number) for number in re.findall(r"\\d\\.\\d\\d", under.group(part))]
            for part in (1, 2)
        )
        for real, made in zip(published, of_the_model):
            assert made == pytest.approx(real, rel=0.05, abs=0.05)
        assert abs(float(under.group(3)) - float(under.group(4))) < 0.05
''', 1),
    ('''    # the package builds with side trees, on pictures of its two single slabs, which are
    # cut by a border of the layers and leave tissue between them, with a deep slab that
''', '''    # the package builds with side trees, on pictures of its two single slabs, which are
    # cut by borders of the layers and overlap over most of a field, with a deep slab that
''', 1),
    ('''    # document that has its pictures beside the published ones is named, and the one that has
    # what lies between its slabs, what the removal does to the deep one and what the drift
''', '''    # document that has its pictures beside the published ones is named, and the one that has
    # what each of its slabs holds, what the removal does to the deep one and what the drift
''', 1),
    ('''    assert of("that its two single slabs together show every vessel, or that a ve") == matched
    assert (
        of("At the fovea tissue lies between them that neither shows, with about") == matched
    )
    assert of("On and about the nerve head the two overlap, by up to ") == matched
''', '''    assert of("that its two single slabs show different vessels, or together every") == matched
''', 1),
    ('    assert of("was found with the eight forms") == matched\n', '    assert of("was found with the seven forms") == matched\n', 1),
])
text = (WT / F).read_text(encoding="utf-8")
a = text.index("def test_what_two_slabs_do_not_show_is_the_same_in_the_module_and_in_the_document() -> None:")
b = text.index("def test_the_digest_of_a_preset_is_one_text_for_all_its_fields() -> None:")
new = '''def test_what_two_slabs_show_is_the_same_in_the_module_and_in_the_document() -> None:
    """How much of two beds the single slabs of ``plex_3mm_matched`` show was counted once,
    on fields of eyes with side trees, and so was how far the two overlap at the fovea and
    about the nerve head, by the layers of the same eyes. Both stand in two places: in the
    line on them of what the preset does not claim, and in tables of ``docs/model.md``,
    13.10. The two have the same numbers. The rows of the table of the beds are whole: a
    place of a vessel is in the one slab, in the other, in both or in neither, so that the
    least of what one slab has and what the other has, less what both have, and of what
    neither has add up to no more than all of the bed, and the greatest to no less."""
    model = (REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8")
    here = model.index("**The two single slabs of `plex_3mm_matched` have no border in")
    rows = re.findall(
        r"^\\| (intermediate|deep|vessels between beds) \\| ([^|]+) \\| ([^|]+) \\| ([^|]+) \\| "
        r"([^|]+) \\|$",
        model[here:],
        re.M,
    )
    assert [bed for bed, *_ in rows] == ["intermediate", "deep", "vessels between beds"]
    table = {bed: tuple(shares) for bed, *shares in rows}
    for bed, shares in table.items():
        spans = [[float(number) for number in share.split(" to ")] for share in shares]
        assert all(span == sorted(span) for span in spans), bed
        (superficial, deep, both, neither) = spans
        least = superficial[0] + deep[0] - both[-1] + neither[0]
        greatest = superficial[-1] + deep[-1] - both[0] + neither[-1]
        assert least <= 100.0 <= greatest, bed

    (line,) = [line for line, _ in NOT_CLAIMED if "that its two single slabs" in line]
    said = re.search(
        r"In fields of 3 mm at the fovea of (\\w+) eyes with side trees (.+) % of the length "
        r"of the intermediate bed is in both slabs, (.+) % in the superficial one and (.+) % "
        r"in the deep one, and (.+) % in neither; the deep bed is in the deep one alone\\.",
        line,
    )
    assert said
    eyes, both, superficial, deep, neither = said.groups()
    assert (superficial, deep, both, neither) == table["intermediate"]
    assert table["deep"] == ("0", "100", "0", "0")
    of_regions = dict(
        (where, (share, most))
        for where, share, most in re.findall(
            r"^\\| (within 3 mm of the fovea|on the disc|a field of 3 mm about the disc) \\| "
            r"([^|]+) \\| ([^|]+) \\|$",
            model[here:],
            re.M,
        )
    )
    about = re.search(
        r"The two overlap over (.+) % of the area within 3 mm of the fovea, by up to (\\d+) "
        r"um, and over (.+) % of a field of 3 mm about the nerve head, by up to (\\d+) um, "
        r"and both show what lies in both",
        line,
    )
    assert about
    for where, share, most in (
        ("within 3 mm of the fovea", about.group(1), about.group(2)),
        ("a field of 3 mm about the disc", about.group(3), about.group(4)),
    ):
        assert (share, most) == (of_regions[where][0], of_regions[where][1].split(" to ")[-1])
    assert of_regions["on the disc"][0] == "100"
    in_a_line = " ".join(model[here:].split())
    counted_on = re.search(r"Counted once by a script .*? of (\\w+) eyes with side", in_a_line)
    assert counted_on and counted_on.group(1) == eyes


'''
text = text[:a] + new + text[b:]
(WT / F).write_text(text, encoding="utf-8")
print("ok")
