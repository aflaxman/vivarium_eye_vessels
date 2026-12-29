E = [
(
'''@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_loss_and_the_grey_go_by_one_projection_of_the_vessels_above(
''',
'''# ----------------------------------------------------------------------------
# a grey ground in patches, and vessels of which each gives a share of its own
# ----------------------------------------------------------------------------
# A grey ground that is whole where 0.05 of the tissue lies over lumen, as over most of a mesh.
A_GROUND = Veil(
    level=0.3, patches_um=150.0, begins=0.2, reach_um=50.0, lumen=0.05, grain=0.6
)


def with_ground(device: Preset, veil: Veil = A_GROUND) -> Preset:
    """A preset whose deep slab has its projections removed and a grey ground in patches."""
    return dataclasses.replace(with_slab(device, "deep", removal=True), veil=veil)


def test_a_picture_has_the_grey_ground_once_its_backgrounds_are_taken() -> None:
    """The deep picture of a scan with static noise is what is left of it when the display has
    taken its local background, with the grey ground of the tissue times the grain of the scan
    laid on, and what is below 0 after that is black: so between the vessels it is grey in
    patches where it is black without. A shadow and a tilt dim that grey as they dim a flow,
    and the display gain makes it brighter as it does the picture. Nothing else of the scan
    changes, and a slab from which nothing is removed has no such ground."""
    share, wide, gain = 0.8, 4.0, 1.2
    display = dataclasses.replace(
        small().display, local_background=(share, 10.0 * wide), row_offset_removal=0.0
    )
    plain = with_slab(small(smooth_px=0.0, display=display), "deep", removal=True)
    scan = Acquisition(motion=0.0, signal=-0.6, tilt=0.2, floaters=1, display_gain=gain)
    made = build_scene(*little_eye(), FLAT, with_ground(plain))
    before = acquire(build_scene(*little_eye(), FLAT, plain), 4, scan)
    shot = acquire(made, 4, scan)
    apart = {name for name, one in digests(shot).items() if one != digests(before)[name]}
    assert apart == {"images.deep"}

    of_flow = flow_factor(
        shot.record["reflectance_log10"].astype(np.float64), -0.6, made.preset.flow_coupling
    )
    assert of_flow.min() < 0.8 * of_flow.max()
    picture = shot.linear["deep"].astype(np.float64)
    weights = weights_of(wide, 100, around=False)
    grey = gain * grain_of_scan(made, 4) * grey_in_patches(made, "deep") * of_flow
    ready = picture - share * (weights @ picture @ weights.T) + grey
    black, white = display.black, float(shot.record["white"])
    shown = np.clip((np.maximum(ready, 0.0) - black) / (white - black), 0.0, 1.0)
    np.testing.assert_allclose(shot.images["deep"], 255.0 * shown**display.gamma, atol=1.0)
    lifted = (before.images["deep"] == 0) & (shot.images["deep"] > 0)
    assert 0.05 < lifted.mean() < 0.7

    kept = with_slab(with_ground(plain), "deep", removal=False)
    of_kept, of_plain = (
        acquire(build_scene(*little_eye(), FLAT, one), 4, scan)
        for one in (kept, dataclasses.replace(kept, veil=None))
    )
    assert digests(of_kept) == digests(of_plain)


def still_vessels() -> Tables:
    """A deep mesh whose blood stands still, so that its slab holds vessels and shows none,
    and one superficial capillary."""
    above = vessel((0.0, 0.0), 0.0, 8.0, 50.0)
    return network([*mesh(0.11, 8.0, 160.0, speed=0.0, bed=3), above])


def test_a_displaced_scan_has_the_grey_ground_where_its_a_scans_read() -> None:
    """Two volumes with an event each, a dark line and a blink: the ground of a volume is that
    of the places which the shifts in the record of the shot name, is as dim as the dark
    line makes a flow and is not in the B-scans that the blink took. The picture has the mean
    of the two, with one grain for both."""
    device = with_ground(small("angiovue_6mm_hd", smooth_px=0.0))
    display = dataclasses.replace(
        device.display, black=0.0, gamma=1.0, levels=256, jpeg_quality=None
    )
    made = build_scene(*still_vessels(), FLAT, dataclasses.replace(device, display=display))
    scan = Acquisition(speckle=0.0, background=0.0, tails=0.0)
    plans = [
        planted(
            events=[event(line=20, step_um=(15.0, -10.0), hold=30, strength=0.0, gain=0.4)],
            blinks=[{"line": 56, "lines": 6}],
        ),
        planted(events=[event(line=40, step_um=(-10.0, 20.0), hold=40, strength=0.0)]),
    ]
    shot = scan_with(made, 5, scan, plans)
    assert not shot.linear["deep"].any()
    grey, unmoved = np.zeros((100, 100)), np.zeros((100, 100))
    for number, (one, plan) in enumerate(zip(shot.record["volumes"], plans)):
        assert np.ptp(one["shift_px"]) >= 4
        left = np.where(plan.blink, 0.0, plan.gain)
        left = left[:, None] if number == 0 else left[None, :]
        grey += grey_in_patches(made, "deep", one["shift_px"]) * left / 2.0
        unmoved += grey_in_patches(made, "deep") * left / 2.0
    of_white = 255.0 * grain_of_scan(made, 5) / float(shot.record["white"])
    by_hand, in_place = (np.clip(one * of_white, 0.0, 255.0) for one in (grey, unmoved))
    np.testing.assert_allclose(shot.images["deep"], by_hand, atol=1.0)
    assert by_hand.max() > 40.0 and np.abs(by_hand - in_place).max() > 10.0


@pytest.mark.parametrize("smooth_px", [0.0, 1.0])
def test_a_label_expects_the_grey_ground_without_the_grain_of_the_scan(
    smooth_px: float,
) -> None:
    """To a label the ground is a grey where the A-scans of the scan read it, as dim as a dark
    line makes a flow, and smoothed as the picture is; and the grain, which is another in
    every scan, is not in it. It is added to the grey about the feet of venules."""
    plain = dataclasses.replace(on_a_plain_display(), smooth_px=smooth_px)
    device = with_ground(plain)
    made = build_scene(*with_risers(little_eye(), RISERS[:1]), FLAT, device)
    scan = Acquisition(speckle=0.0, background=0.0)
    moved = event(line=20, step_um=(30.0, 0.0), hold=60)
    dark = event(line=29, kind="dark", gain=0.6, width=1)
    shot = scan_with(made, 1, scan, [planted(events=[moved, dark])])
    shift = shot.record["volumes"][0]["shift_px"]
    assert set(shift[29, :, 0]) == {12}
    ground = grey_in_patches(made, "deep", shift)
    ground[29] *= 0.6
    weights = weights_of(smooth_px, 100, around=False) if smooth_px else np.eye(100)
    by_hand = np.kron(weights @ ground @ weights.T, np.ones((4, 4)))
    found = as_the_labels_read(made, shot, "deep").grey
    np.testing.assert_allclose(found, by_hand, atol=1e-6)
    assert found.max() > 0.2

    both = dataclasses.replace(device, foot_grey=(0.2, 40.0))
    with_both = build_scene(*with_risers(little_eye(), RISERS[:1]), FLAT, both)
    shot = scan_with(with_both, 1, scan, [planted(events=[moved, dark])])
    about = grey_at_feet(with_both, "deep", shift)
    about[29] *= 0.6
    at_the_foot = np.kron(weights @ about @ weights.T, np.ones((4, 4)))
    of_both = as_the_labels_read(with_both, shot, "deep").grey
    np.testing.assert_allclose(of_both, by_hand + at_the_foot, atol=1e-6)


def test_a_faint_vessel_is_faint_in_a_scan_and_to_a_label_and_whole_in_the_truth() -> None:
    """A deep and a superficial capillary along the rows, under a preset with an ``uneven``
    whose shares change slowly along a line: the noise-free picture of the deep one is, at
    every A-scan of its axis, that of a preset without the form times the share of the vessel
    there, and so is what a label expects of it. The superficial one gives all of its signal,
    and the labels that say where a vessel lies are the same."""
    rule = Uneven((0.2, 1.0), (0.2, 1.0), along_um=2000.0, patches=(1.0, 150.0))
    tables = network(
        [vessel((0.0, 0.205), 0.0, 8.0, 160.0, bed=3), vessel((0.0, -0.205), 0.0, 8.0, 50.0)]
    )
    device = small("plex_3mm", smooth_px=0.0)
    scan = Acquisition(motion=0.0, background=0.0, tails=0.0)
    made, plain = (
        build_scene(*tables, FLAT, one)
        for one in (dataclasses.replace(device, uneven=rule), device)
    )
    shot, of_plain = (acquire(one, 3, scan) for one in (made, plain))
    # the share of the piece under every A-scan of the axis, from the pieces of the scene
    deep = made.pieces.bed == 3
    middle = made.pieces.start[deep][:, 0] / 2 + made.pieces.end[deep][:, 0] / 2
    order = np.argsort(middle)
    centres = made.grid.margin_px + 4 * (np.arange(100) + 0.5)
    share = np.interp(centres, middle[order], made.pieces.weight[deep][order])
    assert share.min() < 0.75 * share.max() and share.max() <= 1.0
    row, above = 29, 70
    ratio = shot.clean["deep"][row] / of_plain.clean["deep"][row]
    np.testing.assert_allclose(ratio, share, rtol=0.02)
    assert np.array_equal(shot.clean["superficial"], of_plain.clean["superficial"])
    assert shot.clean["superficial"][above].min() > 0.05

    to_a_label, without = (
        as_the_labels_read(one, of_it, "deep").expected[4 * row + 2, 2::4]
        for one, of_it in ((made, shot), (plain, of_plain))
    )
    np.testing.assert_allclose(to_a_label / without, share, rtol=0.02)
    found, whole = (labels(one, of_it) for one, of_it in ((made, shot), (plain, of_plain)))
    of_the_truth = [name for name in found if name.startswith(("lumen_", "line_", "kind_"))]
    assert len(of_the_truth) >= 4
    for name in of_the_truth:
        assert np.array_equal(found[name], whole[name]), name


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
def test_the_loss_and_the_grey_go_by_one_projection_of_the_vessels_above(
''',
),
(
'''from vivarium_eye_vessels.octa.compose import (
    flow_factor,
    grey_at_feet,
    noise_gain,
''',
'''from vivarium_eye_vessels.octa.compose import (
    flow_factor,
    grain_of_scan,
    grey_at_feet,
    grey_in_patches,
    noise_gain,
''',
),
(
'''    forms_that_are_off,
    little_eye,
    network,
''',
'''    forms_that_are_off,
    little_eye,
    mesh,
    network,
''',
),
]
