E = [
('''# What plex_3mm_matched has in the place of a number of plex_3mm, and the eighteen forms that
''', '''# What plex_3mm_matched has in the place of a number of plex_3mm, and the twenty forms that
'''),
('''    and no preset holds another form, but for the two last: there the weight of a tail rises
    with the calibre. Eighteen more forms are off in every preset but these: the first of the two
    has them all on, and the last one six."""
''', '''    and no preset holds another form, but for the two last: there the weight of a tail rises
    with the calibre. Twenty-one more forms are off in every preset but these: the first of the
    two has twenty of them on, and the last one six, one of which the other has off."""
'''),
('''        of_matched = [place for place in MATCHED if is_on(place, MATCHED)]
        assert len(of_matched) == 25
        of_export = [place for place in of_matched if place not in OFF_ON_EXPORTS]
        assert len(of_export) == 12 and set(OFF_ON_EXPORTS) <= set(of_matched)
        of_the_two = {THE_MATCHED: of_matched, THE_EXPORT: of_export}
        assert sorted(on) == sorted(of_the_two.get(name, [])), name
    # a preset has 42 fields, as the document says, and the ten that are of such forms have
    # a default; of the records the growth of a noise scale and the other forms need not be
    # given, and are then off
    assert len(dataclasses.fields(Preset)) == 42
    model = " ".join((REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8").split())
    of_the_chain = (
        "Each is a frozen record of 42 fields: 32 in the order of the chain, and last"
    )
    assert f"{of_the_chain} ten forms that are off unless a preset has them" in model
''', '''        of_matched = [place for place in MATCHED if is_on(place, MATCHED)]
        assert len(of_matched) == 35 and ITS_COPY not in of_matched
        off = tuple(f"{place}." if place in ("uneven", "veil") else place for place in OFF_ON_EXPORTS)
        stays = [place for place in of_matched if not place.startswith(off)]
        assert len(stays) == 11
        of_the_two = {THE_MATCHED: of_matched, THE_EXPORT: [*stays, ITS_COPY]}
        assert sorted(on) == sorted(of_the_two.get(name, [])), name
    # a preset has 45 fields, as the document says, and the thirteen that are of such forms have
    # a default; of the records the growth of a noise scale and the other forms need not be
    # given, and are then off
    assert len(dataclasses.fields(Preset)) == 45
    model = " ".join((REPOSITORY / "docs" / "model.md").read_text(encoding="utf-8").split())
    of_the_chain = (
        "Each is a frozen record of 45 fields: 32 in the order of the chain, and last"
    )
    assert f"{of_the_chain} thirteen forms that are off unless a preset has them" in model
'''),
('''        "Preset.gaps",
        *(f"Preset.{place}" for place in (*OF_THE_REMOVAL, *MORE_OF_THE_REMOVAL)),
        *(f"Preset.{place}" for place in (ITS_BACKGROUND, AT_THE_FEET, BESIDE_FLOW)),
        *(f"Preset.{place}" for place in (ITS_SPECKLE, ITS_HAZE)),
''', '''        "Preset.gaps",
        *(f"Preset.{place}" for place in (*OF_THE_REMOVAL, ITS_COPY, *MORE_OF_THE_REMOVAL)),
        *(f"Preset.{place}" for place in (ITS_BACKGROUND, AT_THE_FEET, BESIDE_FLOW)),
        *(f"Preset.{place}" for place in (ITS_SPECKLE, ITS_HAZE)),
        *(f"Preset.{place}" for place in ("uneven", "veil", "speckle_rule")),
'''),
('''    the calibre by which the weight of a tail rises, a number of a search, and has
    twenty-five more for the eighteen forms that it has on. The eighth carries all of these
    from the seventh, and has twelve more for the six forms that it has on."""
    counts = [len(entries) for entries in EVIDENCE.values()]
    assert counts == [80, 80, 80, 80, 84, 84, 109, 96] and sum(counts) == 693
''', '''    the calibre by which the weight of a tail rises, a number of a search, and has
    thirty-five more for the twenty forms that it has on. The eighth carries all of these
    from the seventh, and has twelve more for the six forms that it has on."""
    counts = [len(entries) for entries in EVIDENCE.values()]
    assert counts == [80, 80, 80, 80, 84, 84, 119, 96] and sum(counts) == 703
'''),
('''THE_NINE_EYES_OF_NOW = (
    " The nine eyes are those that their seeds give since 27 December 2026, with the deep bed "
    "that was set on that day."
)
''', '''THE_NINE_EYES_OF_THAT_DAY = (
    " The nine eyes are those that their seeds give since 27 December 2026, with the deep bed "
    "that was set on that day, which is not the one of now, and with one brightness for all "
    "vessels."
)
'''),
('''    speckle is of readers, AI vision models, who put versions of the model in order, and its
    entries say what they put before what. Where the two slabs meet, what the removal
    of projections does to the deep one, the drift of the eye and how far two scans lie apart,
    tests below hold. Every other entry is that of ``plex_3mm`` and says that the
''', '''    speckle is of readers, AI vision models, who put versions of the model in order, and its
    entries say what they put before what. Where the two slabs meet, what the removal
    of projections does to the deep one, what more readers chose on pictures of the deep one, the
    drift of the eye and how far two scans lie apart,
    tests below hold. Every other entry is that of ``plex_3mm`` and says that the
'''),
('''    differing = {place for place, value in held.items() if before.get(place) != value}
    assert differing <= {"name", *MATCHED} and set(before) - set(held) == {"gaps"}
    assert held == {
        **{p: v for p, v in before.items() if p != "gaps"},
        **MATCHED,
        "name": matched.name,
    }
''', '''    differing = {place for place, value in held.items() if before.get(place) != value}
    records = {"gaps", "uneven", "veil"}
    assert differing <= {"name", *MATCHED} and set(before) - set(held) == records
    assert held == {
        **{p: v for p, v in before.items() if p not in records},
        **MATCHED,
        "name": matched.name,
    }
'''),
('''        said = THE_NINE_EYES_OF_NOW if of_now else THE_NINE_EYES
''', '''        said = THE_NINE_EYES_OF_THAT_DAY if of_now else THE_NINE_EYES
'''),
('''        place: entry.removesuffix(THE_NINE_EYES).removesuffix(THE_NINE_EYES_OF_NOW)
''', '''        place: entry.removesuffix(THE_NINE_EYES).removesuffix(THE_NINE_EYES_OF_THAT_DAY)
'''),
('''        (
            "deep, the camera alone",
            OF_THE_DEEP_CAMERA,
            {*OF_THE_DEEP_CAMERA} - {"noise.1.corr_fast_px", "noise.1.corr_slow_px"},
        ),
    ):
''', '''        ("deep, the camera alone", OF_THE_DEEP_CAMERA, {*OF_THE_DEEP_CAMERA}),
    ):
'''),
('''        # what is said beside a search: what a number is, what asks for it, what the search
        # held or did not look for
        plainly = min(of_the_search.values(), key=len)
        assert {
            place for place, entry in of_the_search.items() if entry != plainly
        } == with_more, search
''', '''        # what is said beside a search: what a number is, what asks for it, what the search
        # held or did not look for
        assert {
            place
            for place, entry in of_the_search.items()
            if not entry.startswith("E: start value. Experiment: ")
        } == with_more, search
'''),
('''    Every
    entry says what asks for the number, and what the four pairs and nine eyes of the model
    have of it: the 97th percentile of the deep picture at seven steps of the brightness of the
    superficial one falls from step to step in both kinds, and the 40th rises in the pairs;
    under a bright vessel above, the dark centre of the model has the black of the pairs more
    nearly than it had without the rule by which the copy fades. None of them says anything of
''', '''    Every
    entry says what asks for the number, and what the four pairs and nine eyes of the model
    have of it: the 97th percentile of the deep picture at seven steps of the brightness of the
    superficial one falls from step to step in both kinds;
    under a bright vessel above, the dark centre of the model has the black of the pairs more
    nearly than it had without the rule by which the haze fades. None of them says anything of
''') if False else ('''    have of it: the 97th percentile of the deep picture at seven steps of the brightness of the
    superficial one falls from step to step in both kinds, and the 40th rises in the pairs;
    under a bright vessel above, the dark centre of the model has the black of the pairs more
    nearly than it had without the rule by which the copy fades. None of them says anything of
''', '''    have of it: the 97th percentile of the deep picture at seven steps of the brightness of the
    superficial one falls from step to step in both kinds;
    under a bright vessel above, the dark centre of the model has the black of the pairs more
    nearly than it had without the rule by which the haze fades. None of them says anything of
'''),
('''    for place, percentile in (("removal_loss", "97th"), ("removal_grey", "40th")):
        text = entries[place]
        assert f"the {percentile} percentile of the deep picture over its mean" in text, place
        read = re.search(
            rf"{seven} in the mean of the four pairs, and {seven} in that of the nine eyes\\.",
            text,
        )
        assert read, place
        of_the_pairs, of_the_model = (
            [float(number) for number in re.findall(r"\\d\\.\\d\\d", read.group(part))]
            for part in (1, 2)
        )
        falls = place == "removal_loss"
        assert of_the_pairs == sorted(of_the_pairs, reverse=falls), place
        if falls:
            assert of_the_model == sorted(of_the_model, reverse=True)
        for real, made in zip(of_the_pairs, of_the_model):
            assert abs(real - made) < (0.8 if falls else 0.12), place
    assert "at the seven steps of the entry of the loss" in entries["removal_grey"]
''', '''    text = entries["removal_loss"]
    assert "the 97th percentile of the deep picture over its mean" in text
    read = re.search(
        rf"{seven} in the mean of the four pairs, and {seven} in that of the nine eyes\\.", text
    )
    assert read
    of_the_pairs, of_the_model = (
        [float(number) for number in re.findall(r"\\d\\.\\d\\d", read.group(part))]
        for part in (1, 2)
    )
    for of_it in (of_the_pairs, of_the_model):
        assert of_it == sorted(of_it, reverse=True)
    for real, made in zip(of_the_pairs, of_the_model):
        assert abs(real - made) < 0.8
'''),
('''        assert cause in entries["removal_loss"]
    assert "What in the device leaves a copy there has not been measured." in (
        entries["removal_grey"]
    )

    # where the copy fades, by the black under a bright vessel above in the dark centre
    read = re.search(
        r"where the superficial one has vessels already: ([\\d.]+) in the mean of the four "
        r"pairs, ([\\d.]+) in the nine eyes if the copy and the haze \\(removal_haze\\) do not "
        r"fade, and ([\\d.]+) as they do\\.",
        entries["removal_near"],
    )
''', '''        assert cause in entries["removal_loss"]

    # where the haze fades, by the black under a bright vessel above in the dark centre
    read = re.search(
        r"where the superficial one has vessels already: ([\\d.]+) in the mean of the four "
        r"pairs, ([\\d.]+) in the nine eyes if the haze, and a grey copy of these vessels that "
        r"the preset had then \\(removal_grey\\), do not fade, and ([\\d.]+) as they do\\.",
        entries["removal_near"],
    )
'''),
('''    # what the two rules of the grain are worth, by the numbers of the search
    for place, words in (
        ("noise.1.strokes_px", r"is ([\\d.]+) without the rule\\."),
        ("noise.1.skew", r"is ([\\d.]+) with a noise that does not lean\\."),
    ):
        read = re.search(words, entries[place])
        assert read and float(read.group(1)) > without_the_removal, place
    # this noise is nowhere cut off: its offset is above the most that its skew takes below
    # the mean
    k = MATCHED["noise.1.skew"]
    lowest = -math.exp(0.5 * k**2) / math.sqrt(math.exp(2 * k**2) - math.exp(k**2))
    assert MATCHED["noise.1.offset"] + lowest * MATCHED["noise.1.scale"] > 0
    said = re.search(
        r"It is ([\\d.]+) times the scale, .* no farther than ([\\d.]+) of the scale below it: so "
        r"this noise is nowhere cut off at 0",
        entries["noise.1.offset"],
    )
    assert said and float(said.group(2)) == round(-lowest, 1)
    share = MATCHED["noise.1.offset"] / MATCHED["noise.1.scale"]
    assert float(said.group(1)) == round(share, 1)
''', '''    # what the rule of the strokes is worth, by the numbers of the search
    read = re.search(r"is ([\\d.]+) without the rule\\.", entries["noise.1.strokes_px"])
    assert read and float(read.group(1)) > without_the_removal
    # next to nothing of this noise is cut off: its offset lies near the most that its skew
    # takes below the mean, and fewer than one place in 10,000 lies below it
    k = MATCHED["noise.1.skew"]
    spread = math.sqrt(math.exp(2 * k**2) - math.exp(k**2))
    lowest = -math.exp(0.5 * k**2) / spread
    share = MATCHED["noise.1.offset"] / MATCHED["noise.1.scale"]
    said = re.search(
        r"It is ([\\d.]+) times the scale, .* no farther than ([\\d.]+) of the scale below it: "
        r"so next to nothing of this noise is cut off at 0",
        entries["noise.1.offset"],
    )
    assert said and float(said.group(2)) == round(-lowest, 1)
    assert float(said.group(1)) == round(share, 1)
    below = math.log(math.exp(0.5 * k**2) - share * spread) / k
    assert 0.5 * math.erfc(-below / math.sqrt(2)) < 1e-4
'''),
('''    # the copy is of the wide vessels: in the dark centre, where capillaries alone lie above,
    # it is hardly there
''', '''    # a tail is of the wide vessels: in the dark centre, where capillaries alone lie above, it
    # is hardly there
'''),
]
