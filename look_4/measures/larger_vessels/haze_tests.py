from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/tests")
F = WT / "test_octa_forms.py"; s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:90]); s = s.replace(old, new)
def between(begin, end, new):
    global s
    assert s.count(begin) == 1, (s.count(begin), begin[:80]); a = s.index(begin); b = s.index(end, a); s = s[:a] + new + s[b:]
put("# the soft grey about the feet of rising venules\n", "# the haze about the feet of rising venules\n")
between("def at_feet_by_hand(\n", "def places_of_the_a_scans() ->", '''def haze_by_hand(
    strength: float, sigma_um: float, x: np.ndarray, y: np.ndarray, feet: Sequence = FEET
) -> np.ndarray:
    """1 and a strength times a Gaussian of the distance of places (mm) from the nearest of
    the feet."""
    away_um = 1000.0 * np.min([np.hypot(x - a, y - b) for a, b in feet], axis=0)
    with np.errstate(under="ignore"):
        return 1.0 + strength * np.exp(-0.5 * (away_um / sigma_um) ** 2)


def with_feet(device: Preset, strength: float, sigma_um: float) -> Preset:
    """A preset whose deep slab has its projections removed and a stronger static noise where
    venules rise from it."""
    removing = with_slab(device, "deep", removal=True)
    return dataclasses.replace(removing, foot_noise=(strength, sigma_um))


''')
between("def test_the_grey_about_a_foot_is_a_gaussian_where_the_a_scans_read() -> None:\n", '@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])\ndef test_the_loss_and_the_grey_go_by_one', '''def test_the_haze_about_a_foot_is_a_gaussian_where_the_a_scans_read() -> None:
    """At every A-scan the factor is 1 and the strength times a Gaussian of its distance from
    the nearest foot, of a foot beside the field as well; two feet near each other do not add
    up. With shifts it is that of the places at which the A-scans read, in the mean of the
    volumes. It is 1 in a slab without a foot and in a preset without the form, and a slab
    that the preset does not have is refused."""
    tables = with_risers(network([vessel((0.0, 0.0), 0.0, 8.0, 160.0, bed=3)]), RISERS)
    made = build_scene(*tables, FLAT, with_feet(small(), 4.0, 50.0))
    x, y = places_of_the_a_scans()
    still = haze_at_feet(made, "deep")
    np.testing.assert_allclose(still, haze_by_hand(4.0, 50.0, x, y), atol=1e-9)
    assert still[29, 60] == pytest.approx(5.0, rel=1e-3) and still[50, 99] > 2.0
    draw = np.random.default_rng(3)
    shifts = [draw.integers(-9, 10, (100, 100, 2)) for _ in range(2)]
    of_volumes = [
        haze_by_hand(4.0, 50.0, x + 0.0025 * one[..., 0], y + 0.0025 * one[..., 1])
        for one in shifts
    ]
    moved = haze_at_feet(made, "deep", shifts)
    np.testing.assert_allclose(moved, np.mean(of_volumes, axis=0), atol=1e-9)
    without = build_scene(*tables, FLAT, small())
    no_foot = build_scene(*little_eye(), FLAT, with_feet(small(), 4.0, 50.0))
    for one in (without, no_foot):
        assert np.array_equal(haze_at_feet(one, "deep"), np.ones((100, 100)))
    with pytest.raises(ValueError, match="no slab"):
        haze_at_feet(made, "choroid")


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_static_noise_is_stronger_about_a_foot_and_nothing_else_is(name: str) -> None:
    """A scan of an eye whose only deep vessels are the venules that rise, with a static noise
    in the outer zone alone, on a device of one volume and on one of two whose volumes are
    displaced each its own way: beside the venules the deep slab is, with the form, what it
    is without it times the haze by hand where the A-scans of the volumes read. No other slab
    is another one, though the slab of all has the noise of the same zone, and before the
    removal the deep slab has the stronger noise too."""
    plain = with_slab(small(name, smooth_px=0.0), "deep", removal=True)
    inner = dataclasses.replace(plain.noise[0], scale=0.0, offset=0.0)
    outer = dataclasses.replace(plain.noise[1], scale=0.05, offset=0.02)
    plain = dataclasses.replace(plain, noise=(inner, outer))
    eye = with_risers(network([vessel((0.0, 0.0), 0.0, 8.0, 50.0)]), RISERS)
    scan = Acquisition(tails=0.0)
    plans = [
        planted(events=[event(line=20, step_um=(15.0, -10.0), hold=30, strength=0.0)]),
        planted(events=[event(line=40, step_um=(-10.0, 20.0), hold=40, strength=0.0)]),
    ][: plain.volumes]
    without, shot = (
        scan_with(build_scene(*eye, FLAT, one), 5, scan, plans)
        for one in (plain, with_feet(plain, 3.0, 40.0))
    )
    apart = {of for of, one in digests(shot).items() if one != digests(without)[of]}
    assert apart == {"images.deep", "linear.deep", "raw.deep"}
    x, y = places_of_the_a_scans()
    shifts = [one["shift_px"] for one in shot.record["volumes"]]
    assert all(np.ptp(one) >= 4 for one in shifts)
    haze = np.mean(
        [
            haze_by_hand(3.0, 40.0, x + 0.0025 * one[..., 0], y + 0.0025 * one[..., 1])
            for one in shifts
        ],
        axis=0,
    )
    noise = without.linear["deep"].astype(np.float64)
    beside = acquire(
        build_scene(*eye, FLAT, plain), 5, dataclasses.replace(scan, background=0.0, motion=0.0)
    ).linear["deep"]
    beside = ndimage.maximum_filter(beside, 9) == 0.0
    assert beside.mean() > 0.8 and noise[beside].mean() > 0.02
    np.testing.assert_allclose(
        shot.linear["deep"][beside], (haze * noise)[beside], rtol=1e-5, atol=1e-7
    )
    assert (haze[beside] > 2.0).sum() > 50


def test_a_vessel_that_the_haze_about_a_foot_hides_is_not_in_the_label() -> None:
    """A deep vessel whose flow is a third of a wide one's runs over a foot, in a slab with a
    static noise of one level that lies below it: what the scan can show has it where the
    level times the haze lies below its value, and not where it lies above."""
    plain = on_a_plain_display()
    outer = dataclasses.replace(plain.noise[1], scale=0.0, offset=0.1)
    plain = dataclasses.replace(plain, noise=(plain.noise[0], outer))
    by_speed = plain.flow_alpha_per_ms * plain.interscan_ms / plain.flow_v_ref
    slow = -math.log(1.0 - 0.33) / by_speed
    tables = network([vessel((0.0, 0.205), 0.0, 30.0, 170.0, speed=slow, bed=3)])
    device = with_feet(plain, 5.0, 60.0)
    made = build_scene(*with_risers(tables, RISERS[:1]), FLAT, device)
    bare = acquire(made, 1, Acquisition(speckle=0.0, background=0.0, motion=0.0))
    of_the_vessel = float(bare.linear["deep"][29, 5])
    assert 0.25 < of_the_vessel < 0.4
    shot = acquire(made, 1, Acquisition(speckle=0.0, motion=0.0))
    along = -0.495 + 0.01 * np.arange(100)
    level = 0.1 * haze_by_hand(5.0, 60.0, along, np.full(100, 0.205), RISERS[0][:1])
    margin = of_the_vessel - level
    sure = np.abs(margin) > 0.01
    # the foot is the end of a venule, whose own flow is stronger than that of the vessel
    sure[57:64] = False
    visible = labels(made, shot, ["deep"], policies=False)["visible_deep"][29].astype(bool)
    assert (margin[sure] > 0).any() and (margin[sure] < 0).any()
    assert np.array_equal(visible[sure], (margin > 0)[sure])


''')
put('''    backgrounds of which none is taken away leave every picture, map and label to the
    bit; and so do the reach of a background of which a slab loses nothing and that of a soft
    grey of 0, on a device that removes the projections of its deep slab.
''', '''    backgrounds of which none is taken away leave every picture, map and label to the
    bit; and so do the reach of a background of which a slab loses nothing and that of a haze
    of no strength, on a device that removes the projections of its deep slab.
''')
put('''            foot_grey=(amount, 30.0),
''', '''            foot_noise=(amount, 30.0),
''')
put('''        "foot_grey": (0.15, 45.0),
''', '''        "foot_noise": (2.5, 45.0),
''')
put('''        "foot_grey",
    }
''', '''        "foot_noise",
    }
''')
for old, new in (('("preset", "foot_grey", (-0.1, 60.0), "takes a number of 0 or more")', '("preset", "foot_noise", (-0.1, 60.0), "takes a number of 0 or more")'),
                 ('("preset", "foot_grey", (0.1, -60.0), "takes a number of 0 or more")', '("preset", "foot_noise", (0.1, -60.0), "takes a number of 0 or more")'),
                 ('("preset", "foot_grey", (0.1, 0.0), "takes a sigma above 0")', '("preset", "foot_noise", (0.1, 0.0), "takes a sigma above 0")'),
                 ('("preset", "foot_grey", (0.1, math.inf), "finite")', '("preset", "foot_noise", (0.1, math.inf), "finite")'),
                 ('("preset", "foot_grey", 0.1, "takes 2 values, two numbers")', '("preset", "foot_noise", 0.1, "takes 2 values, two numbers")')):
    put(old, new)
put('''    those vessels as they stand in their own picture. And a soft grey about the feet of
    venules whose sigma is next to nothing stands at the feet alone, and one whose sigma is
    beyond every length is one grey for each foot, everywhere."""
''', '''    those vessels as they stand in their own picture. And a haze about the feet of venules
    whose sigma is next to nothing stands at the feet alone, and one whose sigma is beyond
    every length is as strong everywhere."""
''')
between("    # the least and the greatest sigma of a soft grey: a foot at the middle of an A-scan\n", "def variations() -> list[Preset]:\n", '''    # the least and the greatest sigma of a haze: a foot at the middle of an A-scan
    eye = with_risers(little_eye(), [((0.205, 0.105), (160.0, 60.0), VEIN)])
    for sigma_um, everywhere in ((1e-300, 1.0), (1e300, 3.0)):
        scene = build_scene(*eye, FLAT, with_feet(small("plex_3mm"), 2.0, sigma_um))
        haze = haze_at_feet(scene, "deep")
        assert haze[39, 70] == 3.0
        haze[39, 70] = everywhere
        assert (haze == everywhere).all()
        assert np.isfinite(acquire(scene, 3, Acquisition(), ["deep"]).images["deep"]).all()


''')
put('''        dataclasses.replace(device, foot_grey=(0.1, 60.0)),
        dataclasses.replace(device, foot_grey=(0.0, 60.0)),
''', '''        dataclasses.replace(device, foot_noise=(3.0, 60.0)),
        dataclasses.replace(device, foot_noise=(0.0, 60.0)),
''')
put('''        foot_grey=(0, 0),
''', '''        foot_noise=(0, 0),
''')
put('''    assert not {"gaps", "foot_grey"} & set(fields)
''', '''    assert not {"gaps", "foot_noise"} & set(fields)
''')
put('''    assert read["foot_grey"] == device.foot_grey != (0.0, 0.0)
''', '''    assert read["foot_noise"] == device.foot_noise != (0.0, 0.0)
''')
s = s.replace("grey_at_feet", "haze_at_feet")
F.write_text(s)
F = WT / "octa_helpers.py"; s = F.read_text()
put('''        foot_grey=(0.15, 45.0),
''', '''        foot_noise=(2.5, 45.0),
''')
put('''        "foot_grey": (0.0, 0.0),
''', '''        "foot_noise": (0.0, 0.0),
''')
put('''    this removal leaves grey, one that loses a background of its own and one with a soft grey
    about the feet of rising venules, a local background and a wide one of the picture held
    at a level, the gaps of thin vessels and a drift of the eye."""
''', '''    this removal leaves grey, one that loses a background of its own and one with a stronger
    noise about the feet of rising venules, a local background and a wide one of the picture
    held at a level, the gaps of thin vessels and a drift of the eye."""
''')
F.write_text(s)
F = WT / "test_octa_acquire.py"; s = F.read_text(); put('"removal_background", "foot_grey"), nothing', '"removal_background", "foot_noise"), nothing'); F.write_text(s)
F = WT / "test_octa_package.py"; s = F.read_text(); put('        "grey_at_feet",\n', '        "haze_at_feet",\n'); F.write_text(s)
print("done")
