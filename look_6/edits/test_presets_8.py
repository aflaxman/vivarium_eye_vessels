E = [
("""def test_what_a_preset_must_not_be_taken_to_claim() -> None:
""", '''# What eight readers at a time said of versions of a picture, as the entries of the evidence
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
    from_here = validation.index("**From that bed to the bed and the camera of now.**")
    section = validation[from_here : validation.index("*A fault of the drawing.*", from_here)]
    rows = [
        (one, other, (int(first), int(behind)))
        for one, other, first, behind in re.findall(
            r"^\\| ([^|]+) \\| ([^|]+) \\| (\\d+) to (\\d+) \\|$", section, re.M
        )
    ]
    assert len(rows) > 40 and all(first + behind in (47, 48) for *_, (first, behind) in rows)

    quoted = re.compile(r"\\b(?:(\\d+)|all) of 48\\b|\\ball (48)\\b")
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
                words = re.findall(r"\\b(before|behind)\\b", entry[: match.start()])
                assert words[-1] == {"first": "before"}.get(side, side), (place, match[0])
                (counts,) = (
                    pair for a, b, pair in rows if a.startswith(one) and b.startswith(other)
                )
                assert counts[side == "behind"] == count, (place, one)
    assert {row[0] for row in READ_BY_EIGHT} <= set(EVIDENCE[THE_MATCHED])


def test_what_a_preset_must_not_be_taken_to_claim() -> None:
'''),
]
