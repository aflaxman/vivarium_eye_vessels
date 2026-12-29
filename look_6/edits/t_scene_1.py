E = [
(
'''    # the speeds are counted all the same
    assert made.counts["segments_with_speed_0"] == len(made.pieces) // 6


''',
'''    # the speeds are counted all the same
    assert made.counts["segments_with_speed_0"] == len(made.pieces) // 6


def test_a_small_vessel_has_the_weight_of_its_speed_times_a_share_that_is_its_own() -> None:
    """Under a preset with an ``uneven`` every capillary of the deep mesh of the little eye has
    a weight below that of its speed, by the share that its place in the tissue of the eye
    gives it, and every other vessel the weight of its speed. In the cells what moves changes
    by it and the cover does not, and nothing else of a scene is another. Another eye, which
    is another seed of the description, has other shares."""
    nodes, segments, meta = little_eye()
    plain = small("plex_3mm")
    device = dataclasses.replace(plain, uneven=MANY_SHARES)
    before, made = (build_scene(nodes, segments, meta, FLAT, one) for one in (plain, device))

    given = uneven.shares(nodes, segments, meta["seed"], MANY_SHARES)[made.pieces.row]
    assert np.array_equal(made.pieces.weight, before.pieces.weight * given)
    deep = made.pieces.bed == interchange.DEEP
    assert deep.sum() > 1000 and (given[deep] < 1.0).all() and (given[~deep] == 1.0).all()
    assert given[deep].min() < 0.25 and given[deep].max() > 0.8

    first, second = arrays_of(before), arrays_of(made)
    apart = {name for name in first if not np.array_equal(first[name], second[name])}
    of_the_cells = {name for name in apart if name.endswith(".moving")}
    assert apart == {"pieces.weight"} | of_the_cells and of_the_cells

    other = build_scene(nodes, segments, {**meta, "seed": 2**64 + 8}, FLAT, device)
    assert np.abs(other.pieces.weight[deep] - made.pieces.weight[deep]).mean() > 0.1
    assert np.array_equal(other.pieces.weight[~deep], made.pieces.weight[~deep])


@pytest.mark.parametrize("seed", [-1, 3.0, "7", None, True])
def test_a_network_without_the_seed_of_an_eye_has_no_numbers_of_its_tissue(seed: Any) -> None:
    """A preset with a number that belongs to the tissue takes the seed of the network for it:
    what is no whole number from 0 up is refused as the ``seed`` of the description, before a
    piece is drawn. A preset without such a number asks for none."""
    nodes, segments, meta = network([vessel((0.0, 0.0), 0.0, 6.5, 60.0)])
    unnamed = {**meta, "seed": seed}
    device = small("plex_3mm")
    for one in ({"uneven": MANY_SHARES}, {"veil": GREY_PATCHES}):
        with pytest.raises(ValueError, match="'seed' of the description .* whole number from 0"):
            build_scene(nodes, segments, unnamed, FLAT, dataclasses.replace(device, **one))
    assert len(build_scene(nodes, segments, unnamed, FLAT, device).pieces) > 0


''',
),
(
'''    CAPILLARY,
    FLAT,
    ROLE_TABLES,
''',
'''    CAPILLARY,
    FLAT,
    GREY_PATCHES,
    MANY_SHARES,
    ROLE_TABLES,
''',
),
(
'''from vivarium_eye_vessels.octa import raster, scene
from vivarium_eye_vessels.octa.presets import PRESETS, Preset, SlabRule, preset
''',
'''from vivarium_eye_vessels.octa import raster, scene, uneven
from vivarium_eye_vessels.octa.presets import PRESETS, Preset, SlabRule, preset
''',
),
]
