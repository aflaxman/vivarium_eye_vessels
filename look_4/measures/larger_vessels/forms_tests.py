def change(f,pairs):
    t=open(f).read()
    for old,new in pairs:
        assert t.count(old)==1,(f,t.count(old),old[:100]); t=t.replace(old,new)
    open(f,"w").write(t)
change("tests/octa_helpers.py",[
('A preset with the six forms that are off by default all on is made here too, with a scan','A preset with the eight forms that are off by default all on is made here too, with a scan'),
('''    """A preset with the six forms that are off by default all on, each strong enough
    to be seen: a slab that loses a share of itself to the removal of projections and one
    that this removal leaves grey, a local background and a wide one of the picture held at
    a level, the gaps of thin vessels and a drift of the eye."""
''','''    """A preset with the eight forms that are off by default all on, each strong enough
    to be seen: a slab that loses a share of itself to the removal of projections, one that
    this removal leaves grey, one on which it leaves a veil and one that loses a background
    of its own, a local background and a wide one of the picture held at a level, the gaps
    of thin vessels and a drift of the eye."""
'''),
('''        removal_grey_power=6.0,
    )
    return with_drift(''','''        removal_grey_power=6.0,
        removal_veil=0.15,
        removal_veil_power=4.0,
        removal_veil_um=30.0,
        removal_background=(0.6, 25.0),
    )
    return with_drift('''),
('''    """The six forms as the record of a shot and a data set name them, of a preset that
    has none of them on: the drift by its three numbers, what the removal takes and the
    grey that it leaves each with its power."""
''','''    """The eight forms as the record of a shot and a data set name them, of a preset that
    has none of them on: the drift by its three numbers, what the removal takes, the grey
    that it leaves and the veil each with its power, and the veil with its length."""
'''),
('''        "removal_grey_power": 1.0,
        "background_most": 0.0,
''','''        "removal_grey_power": 1.0,
        "removal_veil": 0.0,
        "removal_veil_power": 1.0,
        "removal_veil_um": 0.0,
        "removal_background": (0.0, 0.0),
        "background_most": 0.0,
'''),
])
F="tests/test_octa_forms.py"
change(F,[
('''"""The six forms of the OCTA instrument that are off unless a preset has them: a slab
loses a share of itself to the removal of projections where a vessel lies above it
(``removal_loss``, by a power of its own), the removal leaves a grey there
(``removal_grey``, by another), the picture is held at a level where its local background is taken
''','''"""The eight forms of the OCTA instrument that are off unless a preset has them: a slab
loses a share of itself to the removal of projections where a vessel lies above it
(``removal_loss``, by a power of its own), the removal leaves a grey there
(``removal_grey``, by another) and a soft veil about the widest vessels (``removal_veil``,
by a third), such a slab loses a background of its own (``removal_background``), the picture
is held at a level where its local background is taken
'''),
('''(``tests/test_octa_motion.py``), the composition of a slab that loses a share of itself, and the
two powers, number by number with the composition (``tests/test_octa_compose.py``), and the preset
that has the six forms on with the others (``tests/test_octa_presets.py``). Nothing is
''','''(``tests/test_octa_motion.py``), the composition of a slab that loses a share of itself, and the
two powers, number by number with the composition (``tests/test_octa_compose.py``), and the preset
that has the eight forms on with the others (``tests/test_octa_presets.py``). Nothing is
'''),
('''    """A scan and its labels with all six forms on are a function of the arguments: the
''','''    """A scan and its labels with all eight forms on are a function of the arguments: the
'''),
('''    assert len(off) == 10 and {name''','''    assert len(off) == 14 and {name'''),
('''        "removal_grey_power": 6.0,
        "background_most": 0.3,
''','''        "removal_grey_power": 6.0,
        "removal_veil": 0.15,
        "removal_veil_power": 4.0,
        "removal_veil_um": 30.0,
        "removal_background": (0.6, 25.0),
        "background_most": 0.3,
'''),
('''        "removal_grey",
        "removal_grey_power",
    }


@pytest.mark.parametrize(
    ("record", "field", "value", "said"),
''','''        "removal_grey",
        "removal_grey_power",
        "removal_veil",
        "removal_veil_power",
        "removal_veil_um",
        "removal_background",
    }


@pytest.mark.parametrize(
    ("record", "field", "value", "said"),
'''),
('''        ("preset", "removal_grey_power", True, "takes"),
    ],
''','''        ("preset", "removal_grey_power", True, "takes"),
        ("preset", "removal_veil", -0.01, "takes a number from 0 to 1"),
        ("preset", "removal_veil", 1.01, "takes a number from 0 to 1"),
        ("preset", "removal_veil", (0.1, 2.0, 30.0), "takes"),
        ("preset", "removal_veil_power", 0.0, "takes a number above 0"),
        ("preset", "removal_veil_power", math.inf, "finite"),
        ("preset", "removal_veil_um", -1.0, "takes a number of 0 or more"),
        ("preset", "removal_veil_um", math.nan, "finite"),
        ("preset", "removal_background", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "removal_background", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "removal_background", 0.1, "takes 2 values, two numbers"),
        ("preset", "removal_background", (0.1, 60.0, 2.0), "takes 2 values, two numbers"),
    ],
'''),
('''        dataclasses.replace(device, removal_grey_power=2.0),
        *(
            dataclasses.replace(device, display=''','''        dataclasses.replace(device, removal_grey_power=2.0),
        dataclasses.replace(device, removal_veil=0.3),
        dataclasses.replace(device, removal_veil=0.3, removal_veil_power=2.0),
        dataclasses.replace(device, removal_veil=0.3, removal_veil_um=20.0),
        dataclasses.replace(device, removal_veil_um=20.0),
        dataclasses.replace(device, removal_background=(0.1, 60.0)),
        dataclasses.replace(device, removal_background=(0.0, 60.0)),
        *(
            dataclasses.replace(device, display='''),
('''        removal_grey=0,
        removal_grey_power=1,
        display=dataclasses.replace(
''','''        removal_grey=0,
        removal_grey_power=1,
        removal_veil=0,
        removal_veil_power=1,
        removal_veil_um=0,
        removal_background=(0, 0),
        display=dataclasses.replace(
'''),
('''    assert not any(field.startswith(("removal_loss", "removal_grey")) for field in fields)
''','''    of_the_removal = ("removal_loss", "removal_grey", "removal_veil", "removal_background")
    assert not any(field.startswith(of_the_removal) for field in fields)
'''),
('''    assert len(table) == len(presets.FORMS) == 17 and set(table) <= set(fields)
''','''    assert len(table) == len(presets.FORMS) == 21 and set(table) <= set(fields)
'''),
('''    for name in ("removal_loss", "removal_grey"):
        assert read[name] == getattr(device, name) > 0
        assert read[f"{name}_power"] == getattr(device, f"{name}_power") != 1.0
''','''    for name in ("removal_loss", "removal_grey", "removal_veil"):
        assert read[name] == getattr(device, name) > 0
        assert read[f"{name}_power"] == getattr(device, f"{name}_power") != 1.0
    for name in ("removal_veil_um", "removal_background"):
        assert read[name] == getattr(device, name) != presets.FORMS[name].default
'''),
# off by its amount, whatever stands beside it
('''    bit; and so do the powers of a loss and of a grey of 0, on a device that removes the
    projections of its deep slab. Where nothing is removed, a loss takes nothing and no grey
    is left."""
''','''    bit; and so do the powers of a loss, of a grey and of a veil of 0, the length of such a
    veil and the reach of a background of which a slab loses nothing, on a device that
    removes the projections of its deep slab. Where nothing is removed, a loss takes
    nothing, no grey and no veil is left, and a slab loses the backgrounds of the
    display."""
'''),
('''            removal_grey=amount,
            removal_grey_power=5.0,
        )
        found = []
''','''            removal_grey=amount,
            removal_grey_power=5.0,
            removal_veil=amount,
            removal_veil_power=3.0,
            removal_veil_um=20.0,
            removal_background=(amount, 30.0),
        )
        found = []
'''),
])
t=open(F).read()
i=t.index('''@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_loss_and_the_grey_go_by_one_projection_of_the_vessels_above(''')
new='''def veiled(device: Preset, veil: float, power: float = 1.0, um: float = 0.0) -> Preset:
    """A preset whose deep slab has its projections removed and a veil about them."""
    removing = with_slab(device, "deep", removal=True)
    return dataclasses.replace(
        removing, removal_veil=veil, removal_veil_power=power, removal_veil_um=um
    )


def test_a_veil_is_laid_on_a_picture_that_has_lost_its_backgrounds() -> None:
    """What the software makes of a picture with a veil is the picture less its share of the
    means about it, as it is, and the veil on that, held at 0 after both: worked out from the
    weights of the Gaussian. So a veil raises what the background had taken below 0, and it
    takes part in no background itself. A veil of nothing leaves every number."""
    numbers = np.random.default_rng(5)
    picture, veil = 0.7 * numbers.random((30, 42)), np.zeros((30, 42))
    veil[10:20] = 0.25
    display = dataclasses.replace(
        PRESETS["plex_3mm"].display, local_background=(0.9, 30.0), row_offset_removal=0.0
    )
    across, along = (weights_of(3.0, count, around=False) for count in picture.shape)
    left = picture - 0.9 * (across @ picture @ along.T)
    with_it, without = (processed(picture, display, 1.0, 10.0, one) for one in (veil, None))
    np.testing.assert_allclose(with_it, np.maximum(left + veil, 0.0), atol=1e-12)
    np.testing.assert_allclose(without, np.maximum(left, 0.0), atol=1e-12)
    raised = (left < 0.0) & (veil > 0.0)
    assert raised.sum() > 50 and (with_it - without)[raised].max() < 0.25
    assert np.array_equal(processed(picture, display, 1.0, 10.0, 0.0 * veil), without)


@pytest.mark.parametrize("um", [0.0, 40.0])
def test_the_removal_leaves_a_veil_about_the_widest_vessels_above(um: float) -> None:
    """In a scan without speckle, noise and smoothing, by a device that leaves nothing of a
    tail and whose display takes nothing away, a wide vessel lies along a row and a thin one
    along another above a deep slab. The picture of that slab has 0.3 a^12 V more than
    without a veil, under a Gaussian of the length of the veil, a being what the scan shows
    of the vessels above: a soft band about the wide vessel and next to nothing about the
    thin one. Nothing else of the scan is another, the slab before its display and its
    picture before the removal among it."""
    plain = with_slab(on_a_plain_display(), "deep", removal=True)
    tables = network(
        [
            vessel((0.0, 0.205), 0.0, 60.0, 45.0),
            vessel((0.0, -0.205), 0.0, 6.0, 45.0),
            vessel((-0.245, 0.0), 90.0, 20.0, 170.0, bed=3),
        ]
    )
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    without, shot = (
        acquire(build_scene(*tables, FLAT, device), 3, still)
        for device in (plain, veiled(plain, 0.3, 12.0, um))
    )
    above = without.clean["superficial"].astype(np.float64)
    across, along = (weights_of(um / 10.0, 100, around=False) for _ in range(2))
    veil = across @ (0.3 * above**12.0) @ along.T
    expected = grey_of(without.linear["deep"] + veil, shot, plain).astype(int)
    assert np.abs(shot.images["deep"].astype(int) - expected).max() <= 1
    wide, thin, gap = 29, 70, slice(40, 90)
    assert veil[wide, gap].max() > 0.1 and veil[thin, gap].max() < 0.01
    assert (veil[wide + 6, gap] > 0.05).all() == (um > 0.0)
    apart = {name for name, one in digests(shot).items() if one != digests(without)[name]}
    assert apart == {"images.deep"} and shot.record["grey_of_removal"] == {}


def test_a_slab_without_its_projections_loses_a_background_of_its_own() -> None:
    """Under a preset with ``removal_background`` the slab from which the device removes
    projections is displayed as by a device whose display has that local background and no
    wide one; the slab from the inner surface, and the picture of the deep slab before the
    removal, are displayed as by the device without it. The level at which the pictures are
    held stays that of the display, and a slab from which nothing is removed keeps its
    backgrounds."""
    display = dataclasses.replace(
        small().display,
        local_background=(0.3, 60.0),
        background_wide=(0.1, 90.0),
        background_most=0.4,
    )
    device = with_slab(small(display=display), "deep", removal=True)
    of_its_own = dataclasses.replace(device, removal_background=(0.7, 20.0))
    narrow = dataclasses.replace(
        display, local_background=(0.7, 20.0), background_wide=(0.0, 0.0)
    )
    before, shot, as_shown = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, Acquisition())
        for one in (device, of_its_own, dataclasses.replace(device, display=narrow))
    )
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}
    assert np.array_equal(shot.images["deep"], as_shown.images["deep"])
    assert not np.array_equal(shot.images["superficial"], as_shown.images["superficial"])
    nothing_removed = with_slab(of_its_own, "deep", removal=False)
    made, plain = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, Acquisition(), ["deep"])
        for one in (nothing_removed, with_slab(device, "deep", removal=False))
    )
    assert digests(made) == digests(plain)


'''
t=t[:i]+new+t[i:]
# the labels expect the veil as they expect the grey
old='''@pytest.mark.parametrize("flow", [1.0, 0.6])
def test_what_a_policy_reads_of_the_display_has_the_grey_under_a_vessel(flow: float) -> None:
'''
assert t.count(old)==1
t=t.replace(old,'''def test_what_a_policy_reads_of_the_display_has_the_veil_about_a_vessel() -> None:
    """The labels expect a veil as they expect a grey, spread by its length: a policy that
    marks from a grey level on marks the crossing of a deep vessel and a wide one up to the
    level that the picture has there, with a grey, with a veil and with the two together."""
    plain = losing(on_a_plain_display(), 0.6)
    still = Acquisition(speckle=0.0, background=0.0, motion=0.0)
    levels = []
    for of_it in (
        greying(plain, 0.2, 4.0),
        veiled(plain, 0.2, 4.0, 30.0),
        veiled(greying(plain, 0.2, 4.0), 0.2, 4.0, 30.0),
    ):
        made = build_scene(*a_crossing(of_it), FLAT, of_it)
        shot = acquire(made, 1, still)
        shown = float(shot.images["deep"][AT_THE_CROSSING])
        levels.append(shown)
        for share, is_marked in ((0.96, True), (1.04, False)):
            found = from_a_grey(made, shot, share * shown, "deep")
            assert found[AT_THE_CROSSING] == is_marked, (share, shown)
    without = acquire(build_scene(*a_crossing(plain), FLAT, plain), 1, still)
    alone = float(without.images["deep"][AT_THE_CROSSING])
    grey, veil, both = (level - alone for level in levels)
    assert grey > veil > 5.0 and both == pytest.approx(grey + veil, abs=2.0)


'''+old)
open(F,"w").write(t)
