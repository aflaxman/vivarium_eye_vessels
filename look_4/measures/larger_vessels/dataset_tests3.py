exec(open("/dev/shm/look2/no_veil_tests.py").read().split('edit("tests/octa_helpers.py"')[0])
F = "tests/test_octa_dataset.py"
edit(F, [
    ("The numbers of the eight forms that are off unless a preset has them, as far as a", "The numbers of the seven forms that are off unless a preset has them, as far as a", 1),
    ('''    of_veil = (
        f"`removal_veil` = {device.removal_veil:g} V with `removal_veil_power` "
        f"{device.removal_veil_power:g}, spread over {device.removal_veil_um:g} um"
    )
''', "", 1),
    ('''    said.append((device.removal_veil, of_veil))
''', "", 1),
    ("# What the README of a data set says of its labels where a preset has one of the eight\n", "# What the README of a data set says of its labels where a preset has one of the seven\n", 1),
    ('''        "The grey that the removal of projections leaves in a slab (`removal_grey` and "
        f"`removal_veil` of {joined(names)}) lies where the scan shows a wide vessel above "
        "it, and the veil about it as well, under the "
''', '''        "The grey that the removal of projections leaves in a slab (`removal_grey` of "
        f"{joined(names)}) lies where the scan shows a wide vessel above it, under the "
''', 1),
    ('"Where one of the last eight forms is off, its numbers have no entry."', '"Where one of the last seven forms is off, its numbers have no entry."', 1),
    ("    assert len(presets.FORMS) == 21\n", "    assert len(presets.FORMS) == 18\n", 1),
    ("len(presets.OFF_BY_DEFAULT) == 14\n", "len(presets.OFF_BY_DEFAULT) == 11\n", 1),
    ("    # the eight forms that are off unless a preset has them, with the numbers of the one\n", "    # the seven forms that are off unless a preset has them, with the numbers of the one\n", 1),
    ('''        "Eight more forms are rules that are off unless a preset has them. The first two of "
        "them, what the removal of projections takes from a slab and the grey that it leaves "
        "there, have two numbers each; the third, the veil about the widest vessels above, "
        "and the last, the drift of the eye, have three each. "
''', '''        "Seven more forms are rules that are off unless a preset has them, the first two of "
        "them, what the removal of projections takes from a slab and the grey that it leaves "
        "there, with two numbers each and the last, the drift of the eye, with three. "
''', 1),
    ("of_the_eight", "of_the_seven", 3),
    ("# The eight forms that are off unless a preset has them, as a params file turns them on\n", "# The seven forms that are off unless a preset has them, as a params file turns them on\n", 1),
    ("EIGHT_FORMS", "SEVEN_FORMS", 3),
    ('''    "removal_veil": 0.2,
    "removal_veil_power": 9,
    "removal_veil_um": 35,
''', "", 1),
    ("test_the_params_of_a_run_turn_the_eight_forms_of_a_preset_on_and_change_them", "test_the_params_of_a_run_turn_the_seven_forms_of_a_preset_on_and_change_them", 1),
    ("The params of a run turn all eight forms on in a preset that has none.", "The params of a run turn all seven forms on in a preset that has none.", 1),
    ("    slab, the grey in it and the veil off, and they add a slab to it.", "    slab and the grey in it off, and they add a slab to it.", 1),
    ('''        "removal_veil": 0,
''', "", 1),
    ('''            removal_veil=0.2,
            removal_veil_power=9.0,
            removal_veil_um=35.0,
''', "", 1),
    ('''            removal_veil=0.0,
''', "", 1),
    ('''            "removal_veil",
            "removal_veil_power",
            "removal_veil_um",
''', "", 1),
    ('''    of_the_removal = ["removal_loss", "removal_grey", "removal_veil"]
''', '''    of_the_removal = ["removal_loss", "removal_grey"]
''', 1),
    ('''    assert not any(word in on for word in ("loss", "grey", "veil"))
''', '''    assert "loss" not in on and "grey" not in on
''', 1),
    ('''        "`removal_loss_power`, `removal_grey`, `removal_grey_power`, `removal_veil`, "
        "`removal_veil_power`, `removal_veil_um`, `removal_background`, "
''', '''        "`removal_loss_power`, `removal_grey`, `removal_grey_power`, `removal_background`, "
''', 1),
    ('''        "`removal_loss`, `removal_grey`, `removal_veil`, `gaps` and `drift_um` than those "
''', '''        "`removal_loss`, `removal_grey`, `gaps` and `drift_um` than those "
''', 1),
    ("    # and a data set whose presets have none of the eight\n", "    # and a data set whose presets have none of the seven\n", 1),
    ('''    assert "Eight more forms are rules that are off unless a preset has them. The" in off
''', '''    assert "Seven more forms are rules that are off unless a preset has them, the first" in off
''', 1),
    ("        # code of before the eight forms that are off by default\n", "        # code of before the seven forms that are off by default\n", 1),
    ('''            "`forms.removal_grey`, `forms.removal_grey_power`, `forms.removal_veil`, "
            "`forms.removal_veil_power`, `forms.removal_veil_um`, "
            "`forms.removal_background`, `forms.background_most`, "
''', '''            "`forms.removal_grey`, `forms.removal_grey_power`, `forms.removal_background`, "
            "`forms.background_most`, "
''', 1),
])
print("ok")
