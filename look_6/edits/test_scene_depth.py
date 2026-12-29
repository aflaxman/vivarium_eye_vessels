E = [
(
'''@pytest.mark.parametrize("seed", [-1, 3.0, "7", None, True])
def test_a_network_without_the_seed_of_an_eye_has_no_numbers_of_its_tissue(seed: Any) -> None:
''',
'''def test_a_share_is_of_what_reaches_into_the_deep_slab_and_of_nothing_above_it() -> None:
    """Of the two deeper beds a vessel above the slab ``deep`` gives all of its signal. On the
    flat surfaces of the tests that slab of PLEX Elite begins at 140 um: a level capillary has
    a share of its own if its lumen comes down to that depth, and of one that sinks through it
    the pieces from there on. Its bed does not matter, nor how much of it lies in the slab."""
    device = dataclasses.replace(small("plex_3mm"), uneven=MANY_SHARES)
    level = [
        (lumen, bottom - lumen / 2.0, bed)
        for lumen in (6.0, 11.0)
        for bottom in (120.0, 139.9, 140.1, 146.0, 170.0)
        for bed in (interchange.INTERMEDIATE, interchange.DEEP)
    ]
    vessels = [
        vessel((0.0, 0.45 - 0.04 * n), 0.0, lumen, depth, bed=bed, speed=0.9)
        for n, (lumen, depth, bed) in enumerate(level)
    ]
    vessels.append(
        vessel((0.0, -0.4), 0.0, 6.0, 140.0, bed=2, speed=0.9, sinks_um_per_mm=60.0)
    )
    nodes, segments, meta = network(vessels)
    before = build_scene(nodes, segments, meta, FLAT, small("plex_3mm"))
    made = build_scene(nodes, segments, meta, FLAT, device).pieces

    lowest_um = made.depth_um.mean(axis=1) + made.radius_um
    expected = lowest_um >= 140.0
    given = uneven.shares(nodes, segments, meta["seed"], MANY_SHARES)[made.row]
    assert (given < 1.0).all()
    assert np.array_equal(made.weight < before.pieces.weight, expected)
    assert np.array_equal(made.weight[expected], (before.pieces.weight * given)[expected])
    # what the vessels of the test are: twelve of twenty reach the slab, and the pieces of the
    # one that sinks from where its middle lies 3 um above it, 50 um before the origin
    reached = {int(strand) for strand in np.unique(made.strand[expected])}
    assert reached == {n for n, (lumen, depth, _) in enumerate(level) if n % 10 >= 4} | {20}
    middle = made.start[:, 0] + made.end[:, 0]
    sinking = made.strand == 20
    fine = before.grid
    assert np.array_equal(
        expected[sinking], middle[sinking] / 2.0 > fine.side_px / 2.0 - 50.0 / fine.fine_um
    )


def test_the_slab_of_the_shares_is_cut_at_the_place_of_the_vessel() -> None:
    """On surfaces that sink towards positive x and thin out about the origin the top of the
    slab is asked at the middle of every piece, and beyond the A-scans of field and margin at
    the nearest of these, where the surfaces need have no depth."""
    device = dataclasses.replace(small("plex_3mm"), uneven=MANY_SHARES)
    depths = (60.0, 90.0, 120.0, 150.0, 180.0)
    rows = [
        vessel((0.0, 0.42 - 0.04 * n), 0.0, 6.0, depths[n % 5], bed=2 + n % 2, speed=0.9)
        for n in range(22)
    ]
    nodes, segments, meta = network(rows)
    grid = layer_grid(meta, tilt_um_per_mm=60.0)
    surfaces = from_layer_grid(grid)
    made = build_scene(nodes, segments, meta, surfaces, device)
    plain = build_scene(nodes, segments, meta, surfaces, small("plex_3mm"))

    pieces, row = made.pieces, made.pieces.row
    a, b = segments["a"].to_numpy()[row], segments["b"].to_numpy()[row]
    x, y = (((at[a] + at[b]) / 2.0) for at in (nodes["x"].to_numpy(), nodes["y"].to_numpy()))
    # the last A-scan of the margin stands at half the field, eight A-scans of 10 um and half
    # an A-scan back
    last = 0.5 + 0.08 - 0.005
    beyond = np.abs(x) > last
    assert beyond.any()
    top, _ = slab_bounds(
        surfaces, device.slabs["deep"], np.clip(x, -last, last), np.clip(y, -last, last)
    )
    expected = pieces.depth_um.mean(axis=1) + pieces.radius_um >= top
    assert 0.2 < expected.mean() < 0.8 and expected[beyond].any() and not expected[beyond].all()
    assert np.array_equal(pieces.weight < plain.pieces.weight, expected)

    # surfaces that end just beyond those A-scans give the same scene
    kept = np.abs(grid["x"]) < last + 2 * GRID_STEP
    cut = {
        name: array[kept] if name in "xy" else array[np.ix_(kept, kept)]
        for name, array in grid.items()
    }
    assert not kept.all()
    assert_same_scene(made, build_scene(nodes, segments, meta, from_layer_grid(cut), device))


def test_shares_ask_for_the_slab_that_they_are_of(eye: Tables) -> None:
    """A preset with an ``uneven`` and no slab of the name ``deep`` is refused, and one with
    neither is a preset like any other."""
    device = small("plex_3mm")
    without = {name: rule for name, rule in device.slabs.items() if name != "deep"}
    assert "superficial" in without
    lacking = unchecked(device, slabs=without)

    with pytest.raises(ValueError, match="has an 'uneven', .* the slab 'deep', and no such"):
        build_scene(*eye, FLAT, unchecked(lacking, uneven=MANY_SHARES))
    assert len(build_scene(*eye, FLAT, lacking).pieces) > 0


@pytest.mark.parametrize("seed", [-1, 3.0, "7", None, True])
def test_a_network_without_the_seed_of_an_eye_has_no_numbers_of_its_tissue(seed: Any) -> None:
'''),
]
