E = [
# 1. the helper texts
(
'''    """The numbers of the eighteen forms that are off unless a preset has them, as far as a
    preset has them on, as the README of a data set says them, and what is off not at
    all."""
''',
'''    """The numbers of the twenty-one forms that are off unless a preset has them, as far as
    a preset has them on, as the README of a data set says them, and what is off not at
    all."""
''',
),
(
'''            f"`left` {gaps.left:g}, `soft` {gaps.soft:g} and `width_px` {gaps.width_px:g}"
        )
        said.append((1.0, of_gaps))
''',
'''            f"`left` {gaps.left:g}, `soft` {gaps.soft:g} and `width_px` {gaps.width_px:g}"
        )
        said.append((1.0, of_gaps))
    shares, veil = device.uneven, device.veil
    if shares is not None:
        of_capillaries, of_venules, of_patches = (
            f"{first:g} and {second:g}"
            for first, second in (shares.capillaries, shares.venules, shares.patches)
        )
        of_shares = (
            f"`uneven` with `capillaries` {of_capillaries}, `venules` {of_venules}, "
            f"`along_um` {shares.along_um:g} and `patches` {of_patches}"
        )
        said.append((1.0, of_shares))
    if veil is not None:
        of_veil = (
            f"`veil` with `level` {veil.level:g}, `patches_um` {veil.patches_um:g}, "
            f"`begins` {veil.begins:g}, `reach_um` {veil.reach_um:g}, "
            f"`lumen` {veil.lumen:g} and `grain` {veil.grain:g}"
        )
        said.append((1.0, of_veil))
    rule = device.speckle_rule
    said.append((rule != "chain", f"`speckle_rule` = {rule}"))
''',
),
(
'''# What the README of a data set says of its labels where a preset has one of the eighteen
# forms on.
''',
'''# What the README of a data set says of its labels where a preset has one of the twenty-one
# forms on.
''',
),
(
'''def of_the_haze(*names: str) -> str:
    """What the README of a data set says of the soft grey about the vessels above a slab, of
    the presets of the run whose slabs have one."""
    return (
        "Such a slab has a soft grey as well about the places at which the scan shows vessels "
        f"above it (`removal_haze` of {joined(names)}), beside them as under them. It stands "
        "for the haze that published deep pictures show under a bright superficial picture, "
        "and says nothing of its cause. It is no vessel, and no label marks it. The picture "
        "before the removal (`raw/<slab>/`) has none."
    )


def of_the_grey(*names: str, near: tuple[str, ...] = ()) -> str:
    """What the README of a data set says of the grey that the removal of projections
    leaves in a slab, of the presets of the run whose slabs have one, and of those among
    them whose grey goes by what the slab shows of its own (``near``)."""
    by_its_own = (
        f"In a picture of {joined(near)} it is fainter where the slab shows little flow of "
        "its own, as in the dark middle of a deep slab (`removal_near`). "
        if near
        else ""
    )
    return (
''',
'''def by_its_own(near: tuple[str, ...]) -> str:
    """What the README of a data set says of a grey that goes by what the slab shows of its
    own, of the presets of the run that have such a grey."""
    if not near:
        return ""
    return (
        f"In a picture of {joined(near)} it is fainter where the slab shows little flow of "
        "its own, as in the dark middle of a deep slab (`removal_near`). "
    )


def of_the_haze(*names: str, near: tuple[str, ...] = ()) -> str:
    """What the README of a data set says of the soft grey about the vessels above a slab, of
    the presets of the run whose slabs have one, and of those among them whose grey goes by
    what the slab shows of its own (``near``)."""
    return (
        "Such a slab has a soft grey as well about the places at which the scan shows vessels "
        f"above it (`removal_haze` of {joined(names)}), beside them as under them. "
        f"{by_its_own(near)}It stands for the haze that published deep pictures show under a "
        "bright superficial picture, and says nothing of its cause. It is no vessel, and no "
        "label marks it. The picture before the removal (`raw/<slab>/`) has none."
    )


def of_the_veil(*names: str) -> str:
    """What the README of a data set says of the grey ground in patches, of the presets of
    the run whose slabs have one."""
    return (
        "Such a slab has a faint grey ground in patches too, where it holds vessels of its "
        f"own (`veil` of {joined(names)}), under its vessels and between them alike and with a "
        "fine grain. The patches are fixed in the tissue of an eye, and the grain is of the "
        "scan. It stands for the patches of haze that published deep pictures show, and says "
        "nothing of their cause. It is no vessel, and no label marks it. The picture before "
        "the removal (`raw/<slab>/`) has none."
    )


def of_the_shares(*names: str) -> str:
    """What the README of a data set says of the small vessels of which each gives a share of
    its signal, of the presets of the run that have such shares."""
    return (
        f"Not every small vessel gives the whole of its signal (`uneven` of {joined(names)}): "
        "every capillary of the two deeper beds, and every small venule of the deepest one, "
        "has a share of its own, which changes slowly along the vessel, so that some of them "
        "are bright and others beside them faint. The share is fixed in the tissue of an eye, "
        "so every scan of an eye has the same one, and it says nothing of the blood in a "
        "vessel: it stands for what makes the fine vessels of published pictures differ in "
        "brightness, and which cause that has is not known. The labels go by what is left of "
        "the signal: a vessel that is too faint to stand above the noise is not in "
        "`visible_<slab>`. No file of this data set has the shares, and the network and the "
        "truth in depth know nothing of them."
    )


def of_the_grey(*names: str, near: tuple[str, ...] = ()) -> str:
    """What the README of a data set says of the grey that the removal of projections
    leaves in a slab, of the presets of the run whose slabs have one, and of those among
    them whose grey goes by what the slab shows of its own (``near``)."""
    return (
''',
),
(
'''        f"beside it, on a grey as elsewhere. {by_its_own}Where the grey of one scan lies is in "
''',
'''        f"beside it, on a grey as elsewhere. {by_its_own(near)}Where the grey of one scan lies "
        "is in "
''',
),
# 2. the README of all presets
(
'''    of_what_is_off = "Where one of the last eighteen forms is off, its numbers have no entry."
''',
'''    of_what_is_off = (
        "Where one of the last twenty-one forms is off, its numbers have no entry."
    )
''',
),
(
'''    assert len(presets.FORMS) == 27
''',
'''    assert len(presets.FORMS) == 30
''',
),
(
'''    assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 20
''',
'''    assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 23
''',
),
(
'''    # the eighteen forms that are off unless a preset has them, with the numbers of the one
    # preset that has them on, and how many of its numbers are of the two searches that its
    # evidence names
    assert (
        "Eighteen more forms are rules that are off unless a preset has them, the last of "
''',
'''    # the twenty-one forms that are off unless a preset has them, with the numbers of the
    # presets that have some of them on, and how many of its numbers are of the searches and
    # of the readers that the evidence of the first of the two names
    assert (
        "Twenty-one more forms are rules that are off unless a preset has them, the last of "
''',
),
(
'''    of_the_eighteen = [line for line in forms.split("\\n- ") if " has `" in sentences(line)]
    assert len(of_the_eighteen) == len(FOR_SIDE_TREES) == 2
    for line, name in zip(of_the_eighteen, FOR_SIDE_TREES):
''',
'''    of_those_on = [line for line in forms.split("\\n- ") if " has `" in sentences(line)]
    assert len(of_those_on) == len(FOR_SIDE_TREES) == 2
    for line, name in zip(of_those_on, FOR_SIDE_TREES):
''',
),
(
'''    assert of_the_grey(*FOR_SIDE_TREES, near=FOR_SIDE_TREES) in sentences(forms)
    assert of_the_feet("plex_3mm_matched") in sentences(forms)
''',
'''    # one of the two has a grey that the removal leaves, the other a haze and a grey ground,
    # and either goes by what the slab shows of its own
    matched, export = FOR_SIDE_TREES
    assert of_the_grey(export, near=(export,)) in sentences(forms)
    assert of_the_haze(matched, near=(matched,)) in sentences(forms)
    assert of_the_veil(matched) in sentences(forms)
    assert of_the_shares(matched) in sentences(forms)
    assert of_the_feet("plex_3mm_matched") in sentences(forms)
''',
),
(
'''    assert len(searched) == 10 and not set(searched) & set(PATTERN)
''',
'''    assert len(searched) == 9 and not set(searched) & set(PATTERN)
''',
),
(
'''    assert len(of_the_deep_camera) == 18
    assert {"removal_loss", "removal_grey", "foot_grey"} < set(of_the_deep_camera)
''',
'''    assert len(of_the_deep_camera) == 14
    assert {"removal_loss", "removal_haze", "foot_grey"} < set(of_the_deep_camera)
''',
),
(
'''        if "Experiment: four AI vision models put versions of the" in entry
    ]
    assert sorted(of_readers) == ["overlap_b", "speckle_corr"]
''',
'''        if re.search("Experiment: (four|eight) AI vision models put versions of the", entry)
    ]
    assert sorted(of_readers) == [
        "gaps.looks",
        "noise.1.corr_fast_px",
        "noise.1.corr_slow_px",
        "noise.1.skew",
        "overlap_b",
        "slabs.deep.gain",
        "speckle_corr",
        "speckle_rule",
        "uneven.along_um",
        "uneven.capillaries",
        "uneven.patches",
        "uneven.venules",
        "veil.begins",
        "veil.level",
        "veil.patches_um",
    ]
''',
),
(
'''        "Of its start values 7 are of a search over the settings of bed and camera together, "
''',
'''        "Of its start values 6 are of a search over the settings of bed and camera together, "
''',
),
(
'''        "display of the superficial slab, and 18 are of a search over the camera alone, over "
        "the deep slab: what the removal of projections does to it, its noise and its "
        "background, and 2 were set by one count on pictures, and 2 are of readers, AI "
''',
'''        "display of the superficial slab, and 14 are of a search over the camera alone, over "
        "the deep slab: what the removal of projections does to it, its noise and its "
        "background, and 2 were set by one count on pictures, and 15 are of readers, AI "
''',
),
# 3. what a run cannot be made with
(
'''    (of_the_matched(gaps={"size": 1.0}), "Unknown fields \\\\['size'\\\\] of 'gaps'"),
    (of_the_matched(gaps=3.0), "'gaps' takes a dict of fields of a Gaps"),
''',
'''    (of_the_matched(gaps={"size": 1.0}), "Unknown fields \\\\['size'\\\\] of 'gaps'"),
    (of_the_matched(gaps=3.0), "'gaps' takes a dict of fields of a Gaps"),
    (of_preset(uneven={"along_um": 9.0}), "'uneven' of a preset that has none takes .* Un"),
    (of_preset(veil={"level": 0.1}), "'veil' of a preset that has none takes .* a Veil, "),
    (of_the_matched(uneven={"size": 1.0}), "Unknown fields \\\\['size'\\\\] of 'uneven'"),
    (of_the_matched(uneven={"venules": [2.0, 1.0]}), "Field 'venules' of an Uneven takes"),
    (of_the_matched(veil={"begins": 1.0}), "Field 'begins' of a Veil takes"),
    (of_the_matched(speckle_rule="ring"), "Field 'speckle_rule' of a Preset"),
''',
),
# 4. every form turned on by the params of a run
(
'''# The eighteen forms that are off unless a preset has them, as a params file turns them on
# in a preset that has none: of the gaps and of the drift every number.
EIGHTEEN_FORMS: dict[str, Any] = {
''',
'''# The twenty-one forms that are off unless a preset has them, as a params file turns them on
# in a preset that has none: of the gaps, the shares, the grey ground and the drift every
# number.
FORMS_TURNED_ON: dict[str, Any] = {
''',
),
(
'''    "gaps": {"looks": 1.2, "power": 2.0, "left": 0.25, "soft": 0.5, "width_px": 1.5},
    "motion": {"drift_um": 6.0, "drift_even": 0.7, "drift_back": 0.1},
''',
'''    "gaps": {"looks": 1.2, "power": 2.0, "left": 0.25, "soft": 0.5, "width_px": 1.5},
    "uneven": {
        "capillaries": [0.2, 1.5],
        "venules": [0.5, 1.0],
        "along_um": 60,
        "patches": [0.6, 150],
    },
    "veil": {
        "level": 0.1,
        "patches_um": 120,
        "begins": 0.2,
        "reach_um": 60,
        "lumen": 0.1,
        "grain": 0.5,
    },
    "speckle_rule": "beam",
    "motion": {"drift_um": 6.0, "drift_even": 0.7, "drift_back": 0.1},
''',
),
(
'''def test_the_params_of_a_run_turn_the_eighteen_forms_of_a_preset_on_and_change_them(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """The params of a run turn all eighteen forms on in a preset that has none. Of the preset
    that has them they change one number of the gaps and switch the drift, the loss of a
    slab and the grey in it off, and they add a slab to it. The run has the presets that
    are made by hand: by their digests, and by the pictures of their scans, which are
''',
'''def test_the_params_of_a_run_turn_the_forms_of_a_preset_on_and_change_them(
    two_eyes: Path, networks: Path, tmp_path: Path
) -> None:
    """The params of a run turn all twenty-one forms on in a preset that has none. Of the
    preset that has twenty of them they change one number of the gaps and one of the shares,
    switch the drift, the loss of a slab and its grey ground off, and add a slab to it. The
    run has the presets that
    are made by hand: by their digests, and by the pictures of their scans, which are
''',
),
(
'''        "removal_loss": 0,
        "removal_grey": 0,
        "slabs": {"mine": A_NEW_SLAB},
''',
'''        "removal_loss": 0,
        "uneven": {"along_um": 90},
        "veil": None,
        "slabs": {"mine": A_NEW_SLAB},
''',
),
(
'''            "plex_3mm": {**PATTERN, **EIGHTEEN_FORMS},
''',
'''            "plex_3mm": {**PATTERN, **FORMS_TURNED_ON},
''',
),
(
'''    assert held.gaps is not None and held.motion.drift_um > 0
    added = presets.SlabRule(("NFL_GCL", 0.0), ("IPL_INL", 0.0), False, 1.0)
''',
'''    assert held.gaps is not None and held.uneven is not None and held.veil is not None
    assert held.motion.drift_um > 0 and held.removal_loss > 0
    added = presets.SlabRule(("NFL_GCL", 0.0), ("IPL_INL", 0.0), False, 1.0)
''',
),
(
'''            gaps=presets.Gaps(looks=1.2, power=2.0, left=0.25, soft=0.5, width_px=1.5),
            display=dataclasses.replace(
''',
'''            gaps=presets.Gaps(looks=1.2, power=2.0, left=0.25, soft=0.5, width_px=1.5),
            uneven=presets.Uneven((0.2, 1.5), (0.5, 1.0), 60.0, (0.6, 150.0)),
            veil=presets.Veil(
                level=0.1, patches_um=120.0, begins=0.2, reach_um=60.0, lumen=0.1, grain=0.5
            ),
            speckle_rule="beam",
            display=dataclasses.replace(
''',
),
(
'''            gaps=dataclasses.replace(held.gaps, left=0.3),
            removal_loss=0.0,
            removal_grey=0.0,
            slabs={**held.slabs, "mine": added},
''',
'''            gaps=dataclasses.replace(held.gaps, left=0.3),
            uneven=dataclasses.replace(held.uneven, along_um=90.0),
            veil=None,
            removal_loss=0.0,
            slabs={**held.slabs, "mine": added},
''',
),
(
'''            *(f"gaps.{number}" for number in ("looks", "power", "left", "soft", "width_px")),
            *(f"motion.{number}" for number in ("drift_um", "drift_even", "drift_back")),
''',
'''            *(f"gaps.{number}" for number in ("looks", "power", "left", "soft", "width_px")),
            *(f"uneven.{it}" for it in ("capillaries", "venules", "along_um", "patches")),
            *(f"veil.{number}" for number in OF_A_VEIL),
            "speckle_rule",
            *(f"motion.{number}" for number in ("drift_um", "drift_even", "drift_back")),
''',
),
(
'''    of_the_removal = ["removal_loss", "removal_grey"]
    assert of_run["plex_3mm_matched"]["replaced"] == sorted(
        [*PATTERN, "gaps.left", "motion.drift_um", *of_the_removal, *of_new_slab]
    )
''',
'''    of_no_veil = [f"veil.{number}" for number in OF_A_VEIL]
    of_the_removal = ["removal_loss"]
    replaced = ["gaps.left", "uneven.along_um", "motion.drift_um", *of_no_veil]
    assert of_run["plex_3mm_matched"]["replaced"] == sorted(
        [*PATTERN, *replaced, *of_the_removal, *of_new_slab]
    )
''',
),
(
'''    assert "`left` 0.3," in on and "drift" not in on
    assert "removal_loss" not in on and "removal_grey" not in on
''',
'''    assert "`left` 0.3," in on and "`along_um` 90 " in on and "drift" not in on
    assert "removal_loss" not in on and "removal_grey" not in on and "veil" not in on
''',
),
(
'''    assert of_the_haze("plex_3mm", "plex_3mm_matched") in sentences(forms)
    near = ("plex_3mm", "plex_3mm_matched")
    assert of_the_grey("plex_3mm", near=near) in sentences(forms)
    assert of_the_feet("plex_3mm", "plex_3mm_matched") in sentences(forms)
''',
'''    both = ("plex_3mm", "plex_3mm_matched")
    assert of_the_haze(*both, near=both) in sentences(forms)
    assert of_the_grey("plex_3mm", near=("plex_3mm",)) in sentences(forms)
    assert of_the_feet(*both) in sentences(forms)
    assert of_the_shares(*both) in sentences(forms)
    assert of_the_veil("plex_3mm") in sentences(forms)
''',
),
(
'''        "`background_most`, `background_wide`, `gaps`, `drift_um`, `drift_even` and "
        f"`drift_back` than those {otherwise}" in sentences(forms)
''',
'''        "`background_most`, `background_wide`, `gaps`, `uneven`, `veil`, `speckle_rule`, "
        f"`drift_um`, `drift_even` and `drift_back` than those {otherwise}" in sentences(forms)
''',
),
(
'''        "`removal_loss`, `removal_grey`, `gaps` and `drift_um` than those "
        f"{otherwise}" in sentences(forms)
''',
'''        "`removal_loss`, `gaps`, `uneven`, `veil` and `drift_um` than those "
        f"{otherwise}" in sentences(forms)
''',
),
(
'''        if "four AI vision models put versions of the" in entry
    ]
    of_the_noise_above, of_the_deep_camera = (
''',
'''        if " AI vision models put versions of the" in entry
    ]
    of_the_noise_above, of_the_deep_camera = (
''',
),
(
'''    # one of those that the first search looked for is replaced, none of the second and the
    # third, two of the fourth and none that readers chose; the two that the first held are
    # as they were
    assert not {*of_the_deep, *of_readers, *of_the_noise_above} & set(of_the_removal)
    left_of_it = [place for place in of_the_deep_camera if place not in of_the_removal]
    assert len(left_of_it) == len(of_the_deep_camera) - 2 > 0
''',
'''    # one of those that the first search looked for is replaced, none of the second and the
    # third, one of the fourth and four that readers chose; the two that the first held are
    # as they were
    assert not {*of_the_deep, *of_the_noise_above} & {*replaced, *of_the_removal}
    left_of_it = [place for place in of_the_deep_camera if place not in of_the_removal]
    assert len(left_of_it) == len(of_the_deep_camera) - 1 > 0
    left_of_readers = [place for place in of_readers if place not in replaced]
    assert len(left_of_readers) == len(of_readers) - 4 > 0
''',
),
(
'''        f"{len(of_readers)} are of readers, AI vision models that put versions of its "
''',
'''        f"{len(left_of_readers)} are of readers, AI vision models that put versions of its "
''',
),
(
'''        "Eighteen more forms are rules that are off unless a preset has them, the last of "
        in off
''',
'''        "Twenty-one more forms are rules that are off unless a preset has them, the last of "
        in off
''',
),
(
'''    assert "The soft grey of a slab without its projections about the feet" not in off
''',
'''    assert "The soft grey of a slab without its projections about the feet" not in off
    assert "Such a slab has a faint grey ground in patches too" not in off
    assert "Not every small vessel gives the whole of its signal" not in off
''',
),
(
'''    """Eight of the eighteen forms act on a slab from which the device removes projections. Where
    the params turn them on in a preset that has no such slab, the pictures and the labels
    are those that it has without them. The README says so in one sentence, and says nothing
    of what a slab loses, of a grey in it or of a background that is taken away."""
''',
'''    """Nine of the twenty-one forms act on a slab from which the device removes projections.
    Where the params turn them on in a preset that has no such slab, the pictures and the
    labels are those that it has without them. The README says so in one sentence, and says
    nothing of what a slab loses, of a grey in it or of a background that is taken away."""
''',
),
(
'''        *("removal_background", "noise_beside_flow", "removal_haze", "foot_grey"),
    ]
    all_of_them = {form: EIGHTEEN_FORMS[form] for form in of_a_removal}
''',
'''        *("removal_background", "noise_beside_flow", "removal_haze", "foot_grey", "veil"),
    ]
    all_of_them = {form: FORMS_TURNED_ON[form] for form in of_a_removal}
''',
),
(
'''        "Such a slab has a soft grey as well",
        "The soft grey of a slab",
    ):
''',
'''        "Such a slab has a soft grey as well",
        "The soft grey of a slab",
        "Such a slab has a faint grey ground in patches",
    ):
''',
),
# 5. records of a form that are taken whole or in part
(
'''    whole = EIGHTEEN_FORMS["gaps"]
    assert dataset._device("plex_3mm", {"gaps": whole}) == (
        dataclasses.replace(none, gaps=presets.Gaps(**whole)),
        sorted(of_gaps),
    )
''',
'''    whole = FORMS_TURNED_ON["gaps"]
    assert dataset._device("plex_3mm", {"gaps": whole}) == (
        dataclasses.replace(none, gaps=presets.Gaps(**whole)),
        sorted(of_gaps),
    )
''',
),
(
'''        # code of before the eighteen forms that are off by default
''',
'''        # code of before the forms that are off by default
''',
),
(
'''            "`forms.background_wide`, `forms.gaps`, `forms.drift_um`, `forms.drift_even` and "
            "`forms.drift_back`",
''',
'''            "`forms.background_wide`, `forms.gaps`, `forms.uneven`, `forms.veil`, "
            "`forms.speckle_rule`, `forms.drift_um`, `forms.drift_even` and "
            "`forms.drift_back`",
''',
),
(
'''def test_a_data_set_is_closed_by_the_version_of_the_package_that_made_it(
''',
'''@pytest.mark.parametrize("form, kind", [("uneven", presets.Uneven), ("veil", presets.Veil)])
def test_the_shares_and_the_grey_ground_of_a_params_file_are_taken_whole_or_in_part(
    form: str, kind: type[Any]
) -> None:
    """What holds of the gaps holds of the shares of the small vessels and of the grey ground
    in patches: a preset that has them takes some of their numbers from a params file, a list
    as the pair that it stands for, and loses them by null; a preset without them takes every
    number of them, and null leaves it as it is."""
    none, has = PRESETS["plex_3mm"], PRESETS["plex_3mm_matched"]
    places = sorted(f"{form}.{field.name}" for field in dataclasses.fields(kind))
    of_none, of_one = getattr(none, form), getattr(has, form)
    assert of_none is None and of_one is not None

    some = {"uneven": {"venules": [0.4, 2.0]}, "veil": {"reach_um": 150}}[form]
    taken = {"uneven": {"venules": (0.4, 2.0)}, "veil": {"reach_um": 150.0}}[form]
    (changed,) = some
    assert dataset._device("plex_3mm_matched", {form: some}) == (
        dataclasses.replace(has, **{form: dataclasses.replace(of_one, **taken)}),
        [f"{form}.{changed}"],
    )
    assert dataset._device("plex_3mm_matched", {form: None}) == (
        dataclasses.replace(has, **{form: None}),
        places,
    )
    assert dataset._device("plex_3mm", {form: None}) == (none, [form])
    whole = FORMS_TURNED_ON[form]
    made, replaced = dataset._device("plex_3mm", {form: whole})
    assert (made, replaced) == (dataclasses.replace(none, **{form: kind(**whole)}), places)
    assert all(
        tuple(np.ravel(value)) == tuple(np.ravel(getattr(getattr(made, form), name)))
        for name, value in whole.items()
    )


def test_a_data_set_is_closed_by_the_version_of_the_package_that_made_it(
''',
),
]
