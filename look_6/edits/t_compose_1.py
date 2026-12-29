E = [
(
'''# ----------------------------------------------------------------------------
# composition and removal
# ----------------------------------------------------------------------------
def test_the_three_cases_of_the_composition_number_by_number() -> None:
''',
'''# ----------------------------------------------------------------------------
# the grey ground in patches
# ----------------------------------------------------------------------------
# A grey ground with every number another one, whole where 0.12 of the tissue lies over lumen.
GROUND = Veil(level=0.2, patches_um=150.0, begins=0.3, reach_um=60.0, lumen=0.12, grain=0.7)


def half_a_field(centre: tuple[float, float] = (0.0, 0.0), more: float = 0.0) -> Tables:
    """Deep capillaries that run straight up and down, 40 to 70 um apart, in the tissue on the
    left of x = 0.02 mm and none on its right; and one superficial capillary across them.
    ``more`` is laid on top of the margin of the network, mm."""
    apart = np.cumsum(np.tile([0.04, 0.07, 0.05], 12))
    places = [float(x) for x in np.concatenate([[0.0], -apart]) if x > -0.95 - more]
    down = [vessel((x + 0.02, 0.0), 90.0, 12.0, 160.0, bed=3) for x in places]
    across = vessel((0.0, 0.1), 0.0, 8.0, 60.0)
    moved = [
        {**one, "point": (one["point"][0] - centre[0], one["point"][1] - centre[1])}
        for one in (*down, across)
    ]
    return network(moved, margin=0.4 + more, centre=centre)


def mean_about(values: np.ndarray, sigma_px: float, around: bool) -> np.ndarray:
    """The mean of a picture under a Gaussian that ends four sigmas from its middle, by the
    matrix of its weights along either axis: ``around`` goes on at the other end of a row, and
    otherwise the value at the edge is repeated."""
    count, reach = len(values), int(4.0 * sigma_px + 0.5)
    weights = np.zeros((count, count))
    for away in range(-reach, reach + 1):
        there = np.arange(count) + away
        there = there % count if around else np.clip(there, 0, count - 1)
        weights[np.arange(count), there] += math.exp(-0.5 * (away / sigma_px) ** 2)
    weights /= weights.sum(axis=1, keepdims=True)
    return weights @ values @ weights.T


def ground_by_hand(
    made: Scene, veil: Veil, along_x: np.ndarray, along_y: np.ndarray
) -> np.ndarray:
    """The grey ground of the deep slab without a grain, at the places that lie so many fine
    pixels to the right of the A-scans and so many above them: the level times how far the
    smooth number of the tissue there lies above the one from which a patch begins, times how
    far the share over lumen about the place lies above half of the one that makes it whole,
    read between the four A-scans about the place in proportion."""
    of_lumen = made.slabs["deep"].lumen.reshape(100, 4, 100, 4).mean(axis=(1, 3)) / 255.0
    about = mean_about(of_lumen, veil.reach_um / 10.0, around=False)
    whole = np.clip(2.0 * about / veil.lumen - 1.0, 0.0, 1.0)
    row, column = np.indices((100, 100)).astype(np.float64)
    row, column = np.clip(row - along_y / 4, 0, 99), np.clip(column + along_x / 4, 0, 99)
    up, left = np.minimum(row.astype(int), 98), np.minimum(column.astype(int), 98)
    down, right = row - up, column - left
    share = (
        whole[up, left] * (1 - down) * (1 - right)
        + whole[up, left + 1] * (1 - down) * right
        + whole[up + 1, left] * down * (1 - right)
        + whole[up + 1, left + 1] * down * right
    )
    (centre_x, centre_y), at = made.grid.centre_mm, -0.495 + 0.01 * np.arange(100)
    x = centre_x + at[None, :] + 0.0025 * along_x
    y = centre_y - at[:, None] + 0.0025 * along_y
    x, y = np.broadcast_arrays(x, y)
    v = smooth_number(made.meta["seed"], "veil", x, y, veil.patches_um)
    return veil.level * np.maximum(v - veil.begins, 0.0) / (1.0 - veil.begins) * share


def test_a_grey_ground_lies_in_patches_where_a_slab_holds_vessels() -> None:
    """The deep slab of a field whose left half has deep capillaries: at every A-scan the
    grey is that of the rule, worked out place by place. It is up to the level in the patches
    of the left half, none between them, and none on the right farther from the vessels than
    the rule reads. The slab that holds one vessel has none, and a preset without the form
    has none in any slab."""
    made = build_scene(*half_a_field(), FLAT, dataclasses.replace(small(), veil=GROUND))
    ground = grey_in_patches(made, "deep")
    nowhere = np.zeros((100, 100), dtype=int)
    by_hand = ground_by_hand(made, GROUND, nowhere, nowhere)

    np.testing.assert_allclose(ground, by_hand, atol=1e-12)
    left, right = ground[:, :45], ground[:, 60:]
    assert 0.1 < left.max() <= 0.2 and 0.1 < (left == 0.0).mean() < 0.6
    assert not right.any() and (right.shape, left.shape) == ((100, 40), (100, 45))
    assert not grey_in_patches(made, "superficial").any()
    plain = build_scene(*half_a_field(), FLAT, small())
    assert np.array_equal(grey_in_patches(plain, "deep"), np.zeros((100, 100)))


def test_a_grey_ground_is_read_where_the_a_scans_of_a_volume_read() -> None:
    """An A-scan with the shift (sx, sy) has the grey of the place sx fine pixels to its right
    and sy above it: the patches of the tissue there, and the share of the vessels between
    the A-scans about it in proportion. By whole A-scans it is the grey of the neighbour."""
    made = build_scene(*half_a_field(), FLAT, dataclasses.replace(small(), veil=GROUND))
    shifts = np.random.default_rng(4).integers(-9, 10, (100, 100, 2))
    moved = grey_in_patches(made, "deep", shifts)
    by_hand = ground_by_hand(made, GROUND, shifts[..., 0], shifts[..., 1])
    np.testing.assert_allclose(moved, by_hand, atol=1e-12)

    still = grey_in_patches(made, "deep")
    shifts[...] = (8, 4)
    by_two_and_one = grey_in_patches(made, "deep", shifts)
    np.testing.assert_allclose(by_two_and_one[1:, :-2], still[:-1, 2:], atol=1e-12)
    assert np.abs(by_two_and_one - still).max() > 0.02


def test_the_patches_of_a_grey_ground_belong_to_the_tissue() -> None:
    """Two fields of an eye whose middles lie 0.1 and 0.05 mm apart have one grey where both
    see the vessels about a place whole, and another eye has patches in other places."""
    device = dataclasses.replace(small(), veil=GROUND)
    first = build_scene(*half_a_field(), FLAT, device)
    second = build_scene(*half_a_field((0.1, -0.05), more=0.1), FLAT, device)
    of_first, of_second = (grey_in_patches(made, "deep") for made in (first, second))
    # ten columns to the right and five rows down, away from the edges as far as is read
    inside = np.s_[30:70, 40:60]
    np.testing.assert_allclose(of_second[25:65, 30:50], of_first[inside], atol=1e-9)
    assert of_first[inside].max() > 0.05

    nodes, segments, meta = half_a_field()
    other = build_scene(nodes, segments, {**meta, "seed": 8}, FLAT, device)
    of_other = grey_in_patches(other, "deep")
    both = (of_first[:, :40] > 0) & (of_other[:, :40] > 0)
    assert 0.02 < both.mean() < 0.8 and np.abs(of_other - of_first).max() > 0.1


def test_a_reach_that_no_filter_has_and_what_is_no_slab_are_refused() -> None:
    """The reach is a filter over the A-scans, of 256 at the most: a preset that asks for more
    is refused where the grey is made, by the name of the number."""
    dense = {"a_scans": 200, "b_scans": 200, "export_pixels": 200}
    for reach_um, taken in ((1280.0, True), (1281.0, False)):
        device = dataclasses.replace(
            small(**dense), veil=dataclasses.replace(GROUND, reach_um=reach_um)
        )
        made = build_scene(*half_a_field(), FLAT, device)
        if taken:
            assert grey_in_patches(made, "deep").shape == (200, 200)
            continue
        with pytest.raises(ValueError, match=r"\\(veil\\.reach_um\\) is 256\\.2 A-scans"):
            grey_in_patches(made, "deep")
    with pytest.raises(ValueError, match="no slab"):
        grey_in_patches(made, "choroid")


def test_the_grain_of_a_grey_ground_is_that_of_the_scan() -> None:
    """The grain of a scan is 1 and the ``grain`` of the preset times standard normal numbers
    of a stream of its own, which are alike over some 0.6 A-scans, and nowhere below 0: worked
    out from the numbers of the generator of the seed. Every scan has another, whatever the
    eye; with a ``grain`` of 0 it is 1 everywhere."""
    nodes, segments, meta = half_a_field()
    device = dataclasses.replace(small(), veil=GROUND)
    made = build_scene(nodes, segments, meta, FLAT, device)
    drawn = np.random.default_rng(np.random.SeedSequence([5, 7014])).standard_normal(
        (100, 100)
    )
    field = mean_about(drawn, 0.6, around=True)
    by_hand = np.maximum(1.0 + 0.7 * field / field.std(), 0.0)
    grain = grain_of_scan(made, 5)
    np.testing.assert_allclose(grain, by_hand, atol=1e-10)
    # nothing is taken off the numbers, but those below 0 are held there
    held = NormalDist().cdf(-1.0 / 0.7)
    assert (grain == 0.0).mean() == pytest.approx(held, abs=0.02)
    centred = grain - grain.mean()
    beside = float((centred[:, 1:] * centred[:, :-1]).mean() / centred.var())
    assert beside == pytest.approx(math.exp(-1.0 / (4.0 * 0.6**2)), abs=0.06)

    assert np.abs(np.corrcoef(grain.ravel(), grain_of_scan(made, 6).ravel())[0, 1]) < 0.05
    other_eye = build_scene(nodes, segments, {**meta, "seed": 8}, FLAT, device)
    assert np.array_equal(grain_of_scan(other_eye, 5), grain)
    smooth = dataclasses.replace(device, veil=dataclasses.replace(GROUND, grain=0.0))
    of_none = grain_of_scan(build_scene(nodes, segments, meta, FLAT, smooth), 5)
    assert np.array_equal(of_none, np.ones((100, 100)))


# ----------------------------------------------------------------------------
# composition and removal
# ----------------------------------------------------------------------------
def test_the_three_cases_of_the_composition_number_by_number() -> None:
''',
),
(
'''    composed,
    flow_factor,
    grey_of_removal,
''',
'''    composed,
    flow_factor,
    grain_of_scan,
    grey_in_patches,
    grey_of_removal,
''',
),
(
'''from vivarium_eye_vessels.octa.presets import PRESETS, Noise, Preset, SlabRule, preset
''',
'''from vivarium_eye_vessels.octa.presets import (
    PRESETS,
    Noise,
    Preset,
    SlabRule,
    Veil,
    preset,
)
''',
),
(
'''from vivarium_eye_vessels.octa.surfaces import SURFACES, flat, from_layer_grid
from vivarium_eye_vessels.vnv import octa_measures as om
''',
'''from vivarium_eye_vessels.octa.surfaces import SURFACES, flat, from_layer_grid
from vivarium_eye_vessels.octa.uneven import smooth_number
from vivarium_eye_vessels.vnv import octa_measures as om
''',
),
]
