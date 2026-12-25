from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
F = WT / "tests/test_octa_forms.py"
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)
put('''["deep"].max() > 1.2 * grey
''', '''["deep"].max() > 1.1 * grey
''')
put('''def test_the_noise_that_a_label_expects_loses_the_share_that_a_vessel_loses() -> None:
    """The static noise of a slab is one level here, 0.7 V, between the ridge of a deep
    vessel of 30 um and that of one of 5 um, in scans without speckle. Under a wide vessel
    the slab loses more than half of itself, the two ridges and the noise alike: the wider
    deep vessel is in the label there as it is beside the wide one, though its ridge is far
    below 0.7 V, and the thin one is in it nowhere, though its ridge beside the wide one is
    above what is left of the noise under it. A policy that asks for a level in units of
    the noise chooses the pieces of the one under the wide vessel as it does without a loss,
    and nothing where it asks for more than they have. A level of the display is no noise
    and loses nothing: where one grey level above the black of a scan lies between the two
    values of the wider one, the label breaks under the wide vessel."""
''', '''def test_the_noise_that_a_label_expects_is_whole_where_a_vessel_has_lost_a_share() -> None:
    """The static noise of a slab is one level here, 0.7 V, between the ridge of a deep
    vessel of 30 um and that of one of 5 um, in scans without speckle. Under a wide vessel
    the slab loses more than half of its flow and nothing of its noise: the wider deep vessel
    is in the label beside the wide one, and under it, where its ridge lies below the noise,
    it is not, as it is there without a loss. The thin one is in the label nowhere. A policy
    that asks for a level in units of the noise chooses the pieces of the wider one that lie
    beside the wide vessel, without a loss those under it as well, and nothing where it asks
    for more than they have. Without the noise the wider one is in the label throughout,
    but where one grey level above the black of a scan lies between its two values: then the
    label breaks under the wide vessel."""
''')
put('''    left = 1.0 - float(shot.record["lost_to_removal"]["deep"][29, 50])
    assert left == pytest.approx(0.4, abs=0.01)
    assert ridge["wider"][0] < 0.7 < ridge["wider"][1] / 1.2 and ridge["wider"][1] < 1.4
    assert 0.7 * left < ridge["thin"][1] < 0.7
    for of_the_loss in (0.6, 0.0):
        one = build_scene(*tables, FLAT, losing(plain, of_the_loss))
        found = labels(one, acquire(one, 2, with_noise), ["deep"], policies=policies)
        thin = slice(columns["thin"] - 4, columns["thin"] + 5)
        assert found["visible_deep"][5:95, columns["wider"]].all(), of_the_loss
        assert not found["visible_deep"][:, thin].any(), of_the_loss
        assert found["clear"][5:95, columns["wider"]].all(), of_the_loss
        assert not found["clear"][:, thin].any(), of_the_loss
        assert not found["clearer"].any(), of_the_loss
''', '''    assert shot.record["lost_to_removal"]["deep"][29, 50] == pytest.approx(0.6, abs=0.01)
    assert ridge["wider"][0] < 0.7 < ridge["wider"][1] / 1.2 and ridge["wider"][1] < 1.4
    assert ridge["thin"][1] < 0.7
    for of_the_loss in (0.6, 0.0):
        one = build_scene(*tables, FLAT, losing(plain, of_the_loss))
        found = labels(one, acquire(one, 2, with_noise), ["deep"], policies=policies)
        thin = slice(columns["thin"] - 4, columns["thin"] + 5)
        for name in ("visible_deep", "clear"):
            of_the_wider = found[name][:, columns["wider"]]
            assert of_the_wider[50:95].all(), (name, of_the_loss)
            assert of_the_wider[under].all() == (of_the_loss == 0), (name, of_the_loss)
            assert of_the_wider[under].any() == (of_the_loss == 0), (name, of_the_loss)
            assert not found[name][:, thin].any(), (name, of_the_loss)
        assert not found["clearer"].any(), of_the_loss
    assert labels(made, shot, ["deep"], policies=False)["visible_deep"][
        5:95, columns["wider"]
    ].all()
''')
put('''    smoothing: where the two cross the slab has lost 0.6 a of itself and stands on a grey of
    0.3 a^4 V, a being what the wide vessel shows, all of its flow or some 0.6 of it, and in
    the gap beside the crossing there is the grey alone. What goes by the display has the
''', '''    smoothing: where the two cross the slab has lost 0.6 a of its flow and stands on a grey of
    0.3 a V, a being what the wide vessel shows, all of its flow or some 0.6 of it, and in
    the gap beside the crossing there is the grey alone. What goes by the display has the
''')
put('''    device = greying(losing(on_a_plain_display(), 0.6), 0.3, 4.0)
''', '''    device = greying(losing(on_a_plain_display(), 0.6), 0.3)
''')
put('''    assert gap == pytest.approx(0.3 * above**4, abs=1e-3)
''', '''    assert gap == pytest.approx(0.3 * above, abs=1e-3)
''')
put('''        for of_it, is_shown in ((greying(without, 0.3, 4.0), with_it), (without, without_it)):
''', '''        for of_it, is_shown in ((greying(without, 0.3), with_it), (without, without_it)):
''')
put('''    white = greying(losing(dataclasses.replace(plain, display=display), 0.6), 0.3, 4.0)
''', '''    white = greying(losing(dataclasses.replace(plain, display=display), 0.6), 0.3)
''')
put('''    drift of steps of 0 that are evened and taken back, and a level and a wide reach of
    backgrounds of which none is taken away leave every picture, map and label to the
    bit; and so do the powers of a loss and of a grey of 0 and the reach of a background of
    which a slab loses nothing, on a device that removes the projections of its deep slab.
''', '''    drift of steps of 0 that are evened and taken back, and a level and a wide reach of
    backgrounds of which none is taken away leave every picture, map and label to the
    bit; and so do the reach of a background of which a slab loses nothing and that of a soft
    grey of 0, on a device that removes the projections of its deep slab.
''')
put('''            removal_loss=amount,
            removal_loss_power=2.0,
            removal_grey=amount,
            removal_grey_power=5.0,
''', '''            removal_loss=amount,
            removal_grey=amount,
''')
put('''    assert len(off) == 12 and {name''', '''    assert len(off) == 10 and {name''')
put('''        "removal_loss": 0.4,
        "removal_loss_power": 1.5,
        "removal_grey": 0.2,
        "removal_grey_power": 6.0,
''', '''        "removal_loss": 0.4,
        "removal_grey": 0.2,
''')
put('''        "removal_loss",
        "removal_loss_power",
        "removal_grey",
        "removal_grey_power",
        "removal_background",
''', '''        "removal_loss",
        "removal_grey",
        "removal_background",
''')
put('''        ("preset", "removal_loss_power", 0.0, "takes a number above 0"),
        ("preset", "removal_loss_power", -1.0, "takes a number above 0"),
        ("preset", "removal_loss_power", math.inf, "finite"),
        ("preset", "removal_loss_power", "2", "takes"),
        ("preset", "removal_grey_power", 0.0, "takes a number above 0"),
        ("preset", "removal_grey_power", -2.0, "takes a number above 0"),
        ("preset", "removal_grey_power", math.inf, "finite"),
        ("preset", "removal_grey_power", True, "takes"),
''', '')
put('''    evened over 256 B-scans, and with steps whose sum is taken back whole, and a loss of
    all that a slab has of its own: where the vessels above show the plateau of a wide one
    nothing is left there but what the removal leaves of their tail. A grey of one V under
    such a plateau is there as well, with powers that are next to nothing, which make a loss
    and a grey of every trace of a vessel, and with some that leave none of either but where
    the plateau is reached."""
''', '''    evened over 256 B-scans, and with steps whose sum is taken back whole, and a loss of
    all the flow of a slab: where the vessels above show the plateau of a wide one nothing is
    left there but its noise and what the removal leaves of their tail. A grey of one V is
    those vessels as they stand in their own picture. And a soft grey about the feet of
    venules whose sigma is next to nothing stands at the feet alone, and one whose sigma is
    beyond every length is one grey for each foot, everywhere."""
''')
a = s.index("    # the least and the greatest powers, with a grey of one V\n")
b = s.index("def variations() -> list[Preset]:\n")
s = s[:a] + '''    # a grey of one V, which is held at nothing
    scene = build_scene(*little_eye(), FLAT, greying(device, 1.0))
    shot = acquire(scene, 3, Acquisition(motion=0.0))
    grey, lost = (shot.record[of]["deep"] for of in ("grey_of_removal", "lost_to_removal"))
    assert np.array_equal(np.minimum(grey, 1.0), lost) and grey.max() > 1.1
    assert np.isfinite(shot.linear["deep"]).all() and shot.linear["deep"].min() >= 0.0
    assert labels(scene, shot, policies=False)["lumen_deep"].any()
    # the least and the greatest sigma of a soft grey: a foot at the middle of an A-scan
    eye = with_risers(little_eye(), [((0.205, 0.105), (160.0, 60.0), VEIN)] * 2)
    for sigma_um, everywhere in ((1e-300, 0.0), (1e300, 2.0)):
        scene = build_scene(*eye, FLAT, with_feet(small("plex_3mm"), 1.0, sigma_um))
        about = grey_at_feet(scene, "deep")
        assert about[39, 70] == 2.0
        about[39, 70] = everywhere
        assert (about == everywhere).all()
        assert np.isfinite(acquire(scene, 3, CORE, ["deep"]).images["deep"]).all()


''' + s[b:]
put('''        dataclasses.replace(device, removal_loss=0.3, removal_loss_power=2.0),
        dataclasses.replace(device, removal_loss_power=2.0),
        dataclasses.replace(device, removal_grey=0.3),
        dataclasses.replace(device, removal_grey=0.3, removal_grey_power=2.0),
        dataclasses.replace(device, removal_grey_power=2.0),
''', '''        *(dataclasses.replace(device, removal_grey=grey) for grey in (0.3, 1.0)),
''')
put('''        removal_loss=0,
        removal_loss_power=1,
        removal_grey=0,
        removal_grey_power=1,
''', '''        removal_loss=0,
        removal_grey=0,
''')
put('''len(presets.FORMS) == 19 and''', '''len(presets.FORMS) == 17 and''')
F.write_text(s)

F = WT / "tests/octa_helpers.py"
s = F.read_text()
put('''        removal_loss=0.4,
        removal_loss_power=1.5,
        removal_grey=0.2,
        removal_grey_power=6.0,
''', '''        removal_loss=0.4,
        removal_grey=0.2,
''')
put('''    """A preset with the seven forms that are off by default all on, each strong enough
    to be seen: a slab that loses a share of itself to the removal of projections, one that
    this removal leaves grey and one that loses a background of its own, a local background
    and a wide one of the picture held at a level, the gaps of thin vessels and a drift of
    the eye."""
''', '''    """A preset with the eight forms that are off by default all on, each strong enough
    to be seen: a slab that loses a share of its flow to the removal of projections, one that
    this removal leaves grey, one that loses a background of its own and one with a soft grey
    about the feet of rising venules, a local background and a wide one of the picture held
    at a level, the gaps of thin vessels and a drift of the eye."""
''')
put('''    has none of them on: the drift by its three numbers, what the removal takes and the
    grey that it leaves each with its power."""
''', '''    has none of them on, the drift by its three numbers."""
''')
put('''        "removal_loss": 0.0,
        "removal_loss_power": 1.0,
        "removal_grey": 0.0,
        "removal_grey_power": 1.0,
''', '''        "removal_loss": 0.0,
        "removal_grey": 0.0,
''')
F.write_text(s)

F = WT / "src/vivarium_eye_vessels/octa/compose.py"
s = F.read_text()
put('''    twice = 2.0 * (sigma_um / grid.fine_um) ** 2
    with np.errstate(under="ignore"):
        for foot_column, foot_row in feet:
            grey += np.exp(-((column - foot_column) ** 2 + (row - foot_row) ** 2) / twice)
    return level * grey
''', '''    # in sigmas, so that no sigma is too small or too great for the squares
    per_sigma = grid.fine_um / sigma_um
    with np.errstate(under="ignore", over="ignore"):
        for foot_column, foot_row in feet:
            across, along = (column - foot_column) * per_sigma, (row - foot_row) * per_sigma
            grey += np.exp(-0.5 * (across**2 + along**2))
    return level * grey
''')
F.write_text(s)
print("second part done")
