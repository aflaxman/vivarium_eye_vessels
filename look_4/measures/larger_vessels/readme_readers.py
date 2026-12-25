exec(open("/dev/shm/look2/no_veil_tests.py").read().split('edit("tests/octa_helpers.py"')[0])
D, F = "src/vivarium_eye_vessels/octa/dataset.py", "tests/test_octa_dataset.py"
edit(D, [
    ('''# The words by which an entry of evidence says that a number is one of a search that set
# the numbers of a preset together with those of the capillary beds, those by which it
# says on pictures of which slab, and those by which it says that the search held the
# number where it is.
_A_SEARCH = "a search over the settings of bed and camera together"
_SEARCHED = ("on pictures of the superficial slab", "on pictures of the deep slab")
_HELD_BY_IT = "did not look for another"
''', '''# The words by which an entry of evidence says that a number is one of a search that set
# the numbers of a preset together with those of the capillary beds, those by which it
# says on pictures of which slab, those by which it says that the search held the number
# where it is, and those by which it says that readers chose the number.
_A_SEARCH = "a search over the settings of bed and camera together"
_SEARCHED = ("on pictures of the superficial slab", "on pictures of the deep slab")
_HELD_BY_IT = "did not look for another"
_OF_READERS = "four AI vision models put versions of the "
''', 1),
    ('''        of_searches: list[str] = []
        for on_pictures in _SEARCHED:
''', '''        found: list[str] = []
        for on_pictures in _SEARCHED:
''', 1),
    ('''                a_search = "another such search" if of_searches else _A_SEARCH
                of_searches.append(
''', '''                a_search = "another such search" if found else _A_SEARCH
                found.append(
''', 1),
    ('''        if of_searches:
            text += (
                f" Of its start values {', and '.join(of_searches)}. "
                + ("Both were" if len(of_searches) > 1 else "It was")
                + " made outside the package, on numbers of published pictures and on "
                "vessels that the package builds with side trees "
                f"({_PICTURES_READ.rstrip(',')}). So the numbers belong to those vessels, "
                "and are no measurement of the device."
            )
''', '''        of_readers = [
            place
            for place, entry in PRESET_EVIDENCE[name].items()
            if place not in of_device["replaced"] and _OF_READERS in entry
        ]
        if of_readers:
            found.append(
                f"{len(of_readers)} are of readers, AI vision models that put versions of "
                "its pictures in the order of their likeness to published ones"
            )
        if found:
            text += (
                f" Of its start values {', and '.join(found)}. All of this was done outside "
                "the package, on vessels that the package builds with side trees "
                f"({_PICTURES_READ.rstrip(',')}). So the numbers belong to those vessels, "
                "and are no measurement of the device."
            )
''', 1),
])
edit(F, [
    ("    assert len(searched) == 32 and not set(searched) & set(PATTERN)\n", "    assert len(searched) == 25 and not set(searched) & set(PATTERN)\n", 1),
    ('''    assert len(of_the_deep) == 12 and {"looks_max", "slabs.deep.gain"} < set(of_the_deep)
    assert "slabs.deep.top" not in searched
''', '''    assert len(of_the_deep) == 10 and {"looks_max", "slabs.deep.gain"} < set(of_the_deep)
    of_readers = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if "Experiment: four AI vision models put versions of the" in entry
    ]
    assert len(of_readers) == 10 and not set(of_readers) & set(searched)
    assert {"slabs.deep.top", "slabs.superficial.bottom", "removal_loss"} < set(of_readers)
''', 1),
    ('''        "Of its start values 18 are of a search over the settings of bed and camera "
        "together, on pictures of the superficial slab, which held "
        "`display.row_offset_removal` and `gaps.soft` where they are, and 12 "
        "are of another such search, on pictures of the deep slab. Both were made outside "
        "the package, on numbers of published pictures and on vessels that the package "
        "builds with side trees (`docs/validation.md`, section 7.9). So the numbers belong "
        "to those vessels, and are no measurement of the device." in sentences(forms)
''', '''        "Of its start values 13 are of a search over the settings of bed and camera "
        "together, on pictures of the superficial slab, which held "
        "`display.row_offset_removal` and `gaps.soft` where they are, and 10 "
        "are of another such search, on pictures of the deep slab, and 10 are of readers, AI "
        "vision models that put versions of its pictures in the order of their likeness to "
        "published ones. All of this was done outside the package, on vessels that the "
        "package builds with side trees (`docs/validation.md`, section 7.9). So the numbers "
        "belong to those vessels, and are no measurement of the device." in sentences(forms)
''', 1),
    ('''    # one of those that the first search looked for is replaced, and two of the other; the
    # two that the first held are as they were
    left_of_the_deep = [place for place in of_the_deep if place not in of_the_removal]
    assert len(left_of_the_deep) == len(of_the_deep) - 2
''', '''    of_readers = [
        place
        for place, entry in presets.EVIDENCE["plex_3mm_matched"].items()
        if "four AI vision models put versions of the" in entry
    ]
    # one of those that the first search looked for is replaced, none of the other and two of
    # those that readers chose; the two that the first held are as they were
    assert not set(of_the_deep) & set(of_the_removal)
    left_of_readers = [place for place in of_readers if place not in of_the_removal]
    assert len(left_of_readers) == len(of_readers) - 2
''', 1),
    ('''        f"{len(left_of_the_deep)} are of another such search, on pictures of the deep slab. "
        "Both were made outside the package" in sentences(forms)
''', '''        f"{len(of_the_deep)} are of another such search, on pictures of the deep slab, and "
        f"{len(left_of_readers)} are of readers, AI vision models that put versions of its "
        "pictures in the order of their likeness to published ones. All of this was done "
        "outside the package" in sentences(forms)
''', 1),
])
print("ok")
