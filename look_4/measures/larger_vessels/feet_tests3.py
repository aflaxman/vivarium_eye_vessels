exec(open("/dev/shm/look2/feet_tests1.py").read().split('edit("octa_helpers.py",[')[0])
p=R/"test_octa_forms.py"; s=p.read_text(); a=s.index("def test_a_displaced_scan_has_the_grey_where_its_a_scans_read_and_none_in_a_blink()"); b=s.index("def test_the_black_hides_no_vessel_that_stands_on_the_grey_about_a_foot()")
new='''def test_a_displaced_scan_has_the_grey_where_its_a_scans_read_and_none_in_a_blink() -> None:
    """Two volumes, the B-scans of the one along the rows and of the other along the columns,
    with an event each, a dark line and a blink: the grey of a volume lies where the shifts
    in the record of the shot say, is as dim as the dark line makes a flow and is not in the
    B-scans that the blink took, and the picture has the mean of the two."""
    device = with_feet(small("angiovue_6mm_hd", smooth_px=0.0), 0.3, 40.0)
    display = dataclasses.replace(
        device.display, local_background=(0.0, 0.0), row_offset_removal=0.0, gamma=1.0
    )
    device = dataclasses.replace(device, display=display)
    empty = network([vessel((0.0, 2.0), 0.0, 8.0, 160.0, bed=3)])
    made = build_scene(*with_risers(empty, RISERS), FLAT, device)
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
    x, y = places_of_the_a_scans()
    grey = np.zeros((100, 100))
    for number, (one, plan) in enumerate(zip(shot.record["volumes"], plans)):
        shift = one["shift_px"]
        assert np.ptp(shift) >= 4
        left = np.where(plan.blink, 0.0, plan.gain)
        of_volume = at_feet_by_hand(
            0.3, 40.0, x + 0.0025 * shift[..., 0], y + 0.0025 * shift[..., 1]
        )
        grey += of_volume * (left[:, None] if number == 0 else left[None, :]) / 2.0
    by_hand = 255.0 * np.clip(grey / float(shot.record["white"]), 0.0, 1.0)
    assert by_hand.max() > 50.0
    np.testing.assert_allclose(shot.images["deep"], by_hand, atol=1.0)


'''
s=s[:a]+new+s[b:]; p.write_text(s)
