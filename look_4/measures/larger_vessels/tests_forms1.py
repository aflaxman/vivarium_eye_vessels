from pathlib import Path
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
F = WT / "tests/test_octa_forms.py"
s = F.read_text()
def put(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)

put('''def losing(device: Preset, loss: float, power: float = 1.0) -> Preset:
    """A preset whose deep slab has its projections removed and loses a share of itself
    with them."""
    removing = with_slab(device, "deep", removal=True)
    return dataclasses.replace(removing, removal_loss=loss, removal_loss_power=power)


def greying(device: Preset, grey: float, power: float = 1.0) -> Preset:
    """A preset whose deep slab has its projections removed and is left with a grey where
    they were."""
    removing = with_slab(device, "deep", removal=True)
    return dataclasses.replace(removing, removal_grey=grey, removal_grey_power=power)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
@pytest.mark.parametrize(
    "loss, loss_power, grey, grey_power",
    [(0.6, 1.0, 0.0, 1.0), (0.6, 2.5, 0.3, 8.0), (0.0, 2.0, 0.3, 1.0)],
)
def test_a_slab_loses_a_share_of_itself_by_the_vessels_that_a_scan_shows_above_it(
    name: str, loss: float, loss_power: float, grey: float, grey_power: float
) -> None:
''', '''def losing(device: Preset, loss: float) -> Preset:
    """A preset whose deep slab has its projections removed and loses a share of its flow
    with them."""
    return dataclasses.replace(with_slab(device, "deep", removal=True), removal_loss=loss)


def greying(device: Preset, grey: float) -> Preset:
    """A preset whose deep slab has its projections removed and is left with a grey where
    they were."""
    return dataclasses.replace(with_slab(device, "deep", removal=True), removal_grey=grey)


@pytest.mark.parametrize("name", ["plex_3mm", "angiovue_6mm_hd"])
@pytest.mark.parametrize("loss, grey", [(0.6, 0.0), (0.6, 0.3), (0.0, 0.3)])
def test_a_slab_loses_a_share_of_its_flow_by_the_vessels_that_a_scan_shows_above_it(
    name: str, loss: float, grey: float
) -> None:
''')
put('''    and the lines of every volume leave of its flow, in the mean of the volumes and
    smoothed, is A, and a is min(A / V, 1). The flow and the noise of the slab are 1 - loss
    x a^(power of the loss) of themselves; the flow is kept where that is above what is left
    of the tail; the slab is the largest of the three; V x grey x a^(power of the grey) is
    added to it; and a bright line raises the sum. The record has the share, the grey in units
    of V, and the masks. So it is with a loss alone in proportion, with both and a power each,
    and with a grey alone."""
    device = greying(losing(small(name), loss, loss_power), grey, grey_power)
''', '''    and the lines of every volume leave of its flow, in the mean of the volumes and
    smoothed, is A. The flow of the slab is 1 - loss x min(A / V, 1) of itself, and is kept
    where that is above what is left of the tail; the slab is the largest of that, of what is
    left of the tail and of its noise, which loses nothing; grey x A is added to it; and a
    bright line raises the sum. The record has the share, the grey in units of V, and the
    masks. So it is with a loss alone, with both and with a grey alone."""
    device = greying(losing(small(name), loss), grey)
''')
put('''    share = np.where(above > unit, 1.0, above / unit)
    lost, left_grey = loss * share**loss_power, grey * share**grey_power
''', '''    share = np.where(above > unit, 1.0, above / unit)
    lost, left_grey = loss * share, grey * above / unit
''')
put('''    own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise
    gain = device.slabs["deep"].gain
    kept = np.where(own_flow > rest, gain * own_flow, 0.0)
    composed = np.maximum(np.maximum(kept, rest), own_noise) / unit + left_grey
''', '''    own_flow, gain = (1.0 - lost) * flow, device.slabs["deep"].gain
    kept = np.where(own_flow > rest, gain * own_flow, 0.0)
    composed = np.maximum(np.maximum(kept, rest), noise) / unit + left_grey
''')
put('''    for of_the_record, expected, most in (
        ("lost_to_removal", lost, loss),
        ("grey_of_removal", left_grey, grey),
    ):
        maps = shot.record[of_the_record]
        assert list(maps) == (["deep"] if most > 0 else []), of_the_record
        if most > 0:
            np.testing.assert_allclose(maps["deep"], expected, atol=1e-6)
            assert (maps["deep"] == np.float32(most)).any(), of_the_record

    removed = (gain * flow > noise) & (own_flow <= rest) & (flow > 0.2 * unit)
    assert np.array_equal(shot.record["removed_flow"]["deep"], removed)
    assert removed.any() or (loss, loss_power) != (0.6, 1.0)
''', '''    for of_the_record, expected, most in (
        ("lost_to_removal", lost, loss),
        ("grey_of_removal", left_grey, grey),
    ):
        maps = shot.record[of_the_record]
        assert list(maps) == (["deep"] if most > 0 else []), of_the_record
        if most > 0:
            np.testing.assert_allclose(maps["deep"], expected, atol=1e-6)
    # the loss is held at that of the plateau, and the grey is not
    assert loss == 0 or shot.record["lost_to_removal"]["deep"].max() == np.float32(loss)
    assert grey == 0 or shot.record["grey_of_removal"]["deep"].max() > 1.2 * grey

    removed = (gain * flow > noise) & (own_flow <= rest) & (flow > 0.2 * unit)
    assert np.array_equal(shot.record["removed_flow"]["deep"], removed)
    assert removed.any() or loss == 0
''')
put('''def test_a_deep_vessel_and_the_ground_are_dimmer_under_another_vessel_alone() -> None:
''', '''def test_a_deep_vessel_is_dimmer_under_another_vessel_alone_and_the_ground_is_not() -> None:
''')
put('''    on, the deep picture is what it is without a loss, to the bit, and so is all of it in
    the eye without the vessel above. The static noise of the slab is dimmed by the same
    share, where no deep vessel lies as well."""
''', '''    on, the deep picture is what it is without a loss, to the bit, and so is all of it in
    the eye without the vessel above. The static noise of the slab loses nothing: where no
    deep vessel lies the picture is under the vessel above what it is without its tail, to
    the bit."""
''')
a = s.index("    # the ground, in a device that leaves nothing of a tail: the noise of the scan without\n")
b = s.index('@pytest.mark.parametrize("over_um, power", [(60.0, 12.0), (60.0, 1.0), (6.0, 12.0)])\n')
s = s[:a] + '''    # the ground, in a device that leaves nothing of a tail
    device = dataclasses.replace(device, removal_residue=0.0)
    noisy = dataclasses.replace(still, background=1.0)
    noise = deep_picture(device, [over], dataclasses.replace(noisy, tails=0.0))
    ground = deep_picture(device, [over], noisy)
    assert ground.record["lost_to_removal"]["deep"][row].min() > 0.25
    assert np.array_equal(ground.linear["deep"], noise.linear["deep"])
    assert ground.linear["deep"][row].mean() > 0.05


''' + s[b:]
put('''@pytest.mark.parametrize("over_um, power", [(60.0, 12.0), (60.0, 1.0), (6.0, 12.0)])
def test_the_removal_leaves_a_grey_under_vessel_and_gap_alike(
    over_um: float, power: float
) -> None:
''', '''@pytest.mark.parametrize("over_um", [60.0, 6.0])
def test_the_removal_leaves_a_grey_under_vessel_and_gap_alike(over_um: float) -> None:
''')
put('''    that the vessel above shows its noise-free signal a. The deep picture with a grey is the
    one without, and 0.3 x a^power on it at every A-scan, on the vessels and in the gap
    between them alike: the gap, which is black without the grey, has 0.3 V under a wide
    vessel. With a power of 12 that is so where the vessel above is at its plateau, and next
    to nothing under a thin one, which shows seven tenths of it. Beside the vessel above, and
    in the slab from the inner surface, in the slab of all, in the noise-free map and before
    the removal, the scan is what it is without the grey, to the bit."""
''', '''    that the vessel above shows its noise-free signal a. The deep picture with a grey is the
    one without, and 0.3 x a on it at every A-scan, on the vessels and in the gap between
    them alike: the gap, which is black without the grey, has 0.3 V under a wide vessel, and
    under a thin one, which shows seven tenths of it, 0.2 V. Beside the vessel above, and in
    the slab from the inner surface, in the slab of all, in the noise-free map and before the
    removal, the scan is what it is without the grey, to the bit."""
''')
put('''        for device in (plain, greying(plain, 0.3, power))
''', '''        for device in (plain, greying(plain, 0.3))
''')
put('''    grey = 0.3 * above**power
''', '''    grey = 0.3 * above
''')
put('''    if over_um == 60.0:
        assert above[row].min() > 0.999
        np.testing.assert_allclose(shot.linear["deep"][row, gap], 0.3, atol=1e-3)
    else:
        assert 0.6 < above[row, 50] < 0.8 and shot.linear["deep"][row, gap].max() < 0.03
''', '''    least, most = (0.299, 0.301) if over_um == 60.0 else (0.18, 0.24)
    under = shot.linear["deep"][row, gap]
    assert least < under.min() and under.max() < most
''')
put('''    A power beside a loss of 0 and a grey of 0 asks for nothing."""
''', '''    A loss of 0 and a grey of 0 ask for nothing."""
''')
put('''    both = losing(greying(device, 0.3, 5.0), 0.6, 2.0)
''', '''    both = losing(greying(device, 0.3), 0.6)
''')
put('''        (greying(losing(device, 0.0, 2.0), 0.0, 5.0), 0),
''', '''        (greying(losing(device, 0.0), 0.0), 0),
''')
put('''        shot, after = of(acting(plain, 0.6, 2.0))
''', '''        shot, after = of(acting(plain, 0.6))
''')
put('''        weaker, _ = of(acting(plain, 0.6, 2.0), dataclasses.replace(scan, tails=0.1))
''', '''        weaker, _ = of(acting(plain, 0.6), dataclasses.replace(scan, tails=0.1))
''')
F.write_text(s)
print("first part done")
