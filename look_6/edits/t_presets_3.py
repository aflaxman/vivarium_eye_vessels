E = [
(
'''    "noise.1.clusters",
    "noise.1.strokes_px",
    "noise.1.skew",
    "speckle_rule",
    "uneven",
    "veil",
    "display.background_most",
    "display.background_wide",
)
# Of those of plex_3mm_matched the one number that is still of the search over bed and camera on pictures of the
# deep slab; those of a search over the camera of the deep slab alone, what the removal of
''',
'''    "noise.1.clusters",
    "noise.1.strokes_px",
    "noise.1.skew",
    "speckle_rule",
    *(place for place in MATCHED if place.startswith(("uneven.", "veil."))),
    "display.background_most",
    "display.background_wide",
)
# Of those of plex_3mm_matched the one number that is still of the search over bed and camera
# on pictures of the
# deep slab; those of a search over the camera of the deep slab alone, what the removal of
'''),
(
'''    off = {place: OFF[place.split(".")[-1]] for place in OFF_ON_EXPORTS}
    exported = {**matched, "name": THE_EXPORT, **off, **EXPORTED}
    for place in (*OF_THE_SHARES, *OF_THE_VEIL):
        del exported[place]
    return {**table, THE_MATCHED: matched, THE_EXPORT: exported}
''',
'''    records = {"uneven": None, "veil": None}
    exported = {**matched, "name": THE_EXPORT, **EXPORTED, **records}
    for place in OFF_ON_EXPORTS:
        if place.split(".")[0] in records:
            del exported[place]
        else:
            exported[place] = OFF[place.split(".")[-1]]
    return {**table, THE_MATCHED: matched, THE_EXPORT: exported}
'''),
(
'''    if place.startswith(("gaps.", "uneven.", "veil.")):
        return True
''',
'''    if place.startswith(("gaps.", "uneven.", "veil.")):
        return place in numbers
'''),
(
'''        off = tuple(f"{place}." if place in ("uneven", "veil") else place for place in OFF_ON_EXPORTS)
        stays = [place for place in of_matched if not place.startswith(off)]
''',
'''        stays = [place for place in of_matched if place not in OFF_ON_EXPORTS]
'''),
(
'''    of a number of the seventh is that of ``plex_3mm``, or E where it was set anew by one
    of the searches or by readers, or is the place at which its two single slabs meet, or D for
    the two bounds of the noise zones that follow from its
    slabs, or F for the step of the drift, which was read on the rows of the pictures, whose
    two other numbers are assumed, and for the spread of the gain of two scans, which was read
    on the pairs of pictures one by one."""
''',
'''    of a number of the seventh is that of ``plex_3mm``, or E where it was set anew by one
    of the searches or by readers, or is the place at which its two single slabs meet, or D for
    the two bounds of the noise zones that follow from its
    slabs, or F for the step of the drift, which was read on the rows of the pictures, whose
    two other numbers are assumed, and for the spread of the gain of two scans, which was read
    on the pairs of pictures one by one. Of its grey ground in patches the share of the slab
    that is lumen at most places was counted, and how far the ground looks about itself and
    the size of its grain are assumed."""
'''),
(
'''    of_the_rows |= dict.fromkeys(OF_THE_LOOKS, "F")
''',
'''    of_the_rows |= dict.fromkeys(OF_THE_LOOKS, "F")
    of_the_ground = {"veil.reach_um": "A", "veil.lumen": "D", "veil.grain": "A"}
'''),
(
'''        **dict.fromkeys(OF_THE_ZONES, "D"),
        **of_the_rows,
    }

    assert kinds["flow_alpha_per_ms"] == "PPPPPP"
''',
'''        **dict.fromkeys(OF_THE_ZONES, "D"),
        **of_the_rows,
        **of_the_ground,
    }

    assert kinds["flow_alpha_per_ms"] == "PPPPPP"
'''),
(
'''    [("plex_3mm", [14, 8, 18, 11, 33]), ("plex_3mm_matched", [12, 8, 7, 50, 32])],
''',
'''    [("plex_3mm", [14, 8, 18, 11, 33]), ("plex_3mm_matched", [12, 9, 7, 57, 34])],
'''),
(
'''    of such values or of noise zones, one of the five records, a preset, or the dict of
''',
'''    of such values or of noise zones, one of the seven records, a preset, or the dict of
'''),
(
'''def test_a_preset_holds_names_numbers_pairs_and_the_five_records_and_nothing_else(
''',
'''def test_a_preset_holds_names_numbers_pairs_and_the_seven_records_and_nothing_else(
'''),
(
'''        bound = re.fullmatch(r"(?:([\\d.]+) um (above|below) )?`([A-Z_]+)`", text)
        if bound:
            offset = float(bound.group(1) or 0.0)
            return (bound.group(3), -offset if bound.group(2) == "above" else offset)
        numbers = tuple(float(number) for number in text.split(", "))
        return numbers if len(numbers) > 1 else numbers[0]

    assert {place: said(of_matched) for place, _, of_matched in rows} == MATCHED
''',
'''        bound = re.fullmatch(r"(?:([\\d.]+) um (above|below) )?`([A-Z_]+)`", text)
        if bound:
            offset = float(bound.group(1) or 0.0)
            return (bound.group(3), -offset if bound.group(2) == "above" else offset)
        return number_or_word(text)

    assert {place: said(of_matched) for place, _, of_matched in rows} == MATCHED
'''),
(
'''            assert place.startswith("gaps.") or not is_on(place, of_plex), place
        else:
            assert said(before) == of_plex[place], place
    assert PRESETS["plex_3mm"].gaps is None
''',
'''            assert not is_on(place, of_plex), place
        else:
            assert said(before) == of_plex[place], place
'''),
(
'''    The text before the table says how many numbers were fitted together and how many forms of
    the eighteen are off."""
''',
'''    The text before the table says how many numbers were fitted together and how many forms of
    the twenty-one are off."""
'''),
(
'''    rows = re.findall(r"^\\| `([\\w.]+)` \\| ([^|]+) \\| ([^|]+) \\|$", section, re.M)

    def said(text: str) -> Any:
        numbers = tuple(float(number) for number in text.split(", "))
        return numbers if len(numbers) > 1 else numbers[0]

    assert [place for place, _, _ in rows] == [*EXPORTED, *OFF_ON_EXPORTS]
''',
'''    rows = re.findall(r"^\\| `([\\w.]+)` \\| ([^|]+) \\| ([^|]+) \\|$", section, re.M)

    assert [place for place, _, _ in rows] == [*EXPORTED, *OFF_ON_EXPORTS]
'''),
(
'''    for place, before, now in rows:
        assert said(before) == of_matched[place], place
        if place in OFF_ON_EXPORTS:
            assert now == "off" and not is_on(place, of_export), place
        else:
            assert said(now) == EXPORTED[place] == of_export[place], place
    for place in {*of_matched, *of_export} - {"name", *EXPORTED, *OFF_ON_EXPORTS}:
        assert of_matched[place] == of_export[place], place
    words = " ".join(section.split())
    assert "with twelve of the eighteen forms off" in words
''',
'''    for place, before, now in rows:
        if place == ITS_COPY:
            assert before == "off" and not is_on(place, of_matched)
        else:
            assert number_or_word(before) == of_matched[place], place
        if place in OFF_ON_EXPORTS:
            assert now == "off" and not is_on(place, of_export), place
        else:
            assert number_or_word(now) == EXPORTED[place] == of_export[place], place
    records = {"uneven", "veil"}
    assert records <= set(of_export) and not records & set(of_matched)
    for place in {*of_matched, *of_export} - {"name", *EXPORTED, *OFF_ON_EXPORTS, *records}:
        assert of_matched[place] == of_export[place], place
    words = " ".join(section.split())
    assert "with fifteen of the twenty-one forms off that the other has on" in words
'''),
(
'''def is_on(place: str, numbers: Dict[str, Any]) -> bool:
''',
'''def number_or_word(text: str) -> Any:
    """What a cell of a table of ``docs/model.md`` says of a number of a preset: a number, a
    pair of numbers, or a word between backticks."""
    word = re.fullmatch(r"`([a-z]+)`", text)
    if word:
        return word.group(1)
    numbers = tuple(float(number) for number in text.split(", "))
    return numbers if len(numbers) > 1 else numbers[0]


def is_on(place: str, numbers: Dict[str, Any]) -> bool:
'''),
]
