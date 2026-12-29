E = [
(
'''    "speckle_corr": ({"speckle_corr": 1.0}, {}),
''',
'''    "speckle_corr": ({"speckle_corr": 1.0}, {}),
    "speckle_corr of a beam": ({"speckle_corr": 0.99995, "speckle_rule": "beam"}, {}),
''',
),
(
'''    "display.gamma": ({}, {"gamma": 0.0}),
''',
'''    "veil.reach_um": (
        {
            "veil": dataclasses.replace(GREY_PATCHES, reach_um=1290.0),
            **{side: 200 for side in ("a_scans", "b_scans", "export_pixels")},
        },
        {},
    ),
    "display.gamma": ({}, {"gamma": 0.0}),
''',
),
(
'''    of_preset, of_display = REFUSED_PRESETS[field]
    made = build_scene(*few, FLAT, shown(small(**of_preset), **of_display))

    with pytest.raises(ValueError, match=f"Field '{field}' of the preset 'angiovue_3mm' is"):
''',
'''    of_preset, of_display = REFUSED_PRESETS[field]
    made = build_scene(*few, FLAT, shown(small(**of_preset), **of_display))

    (name, *_) = field.split(" ")
    with pytest.raises(ValueError, match=f"Field '{name}' of the preset 'angiovue_3mm' is"):
''',
),
(
'''def test_speckle_that_is_correlated_in_depth() -> None:
    shape, depth_um = (200, 200), 18.0
''',
'''def weights_of_a_beam(corr: float) -> np.ndarray:
    """The weights of a mean over independent numbers by which numbers m apart are alike by
    ``corr`` ^ (m^2), written out: the spectrum of that likeness as a sum of cosines, its root,
    and the numbers whose spectrum that is, again as a sum of cosines. They stand from the
    middle on, being the same on either side, as far as they are a ten-thousandth of the
    greatest, and the sum of all their squares is 1."""
    angles = 2.0 * np.pi * (np.arange(1024) + 0.5) / 1024
    spectrum = np.ones(1024)
    for apart in range(1, 30):
        spectrum += 2.0 * corr ** (apart * apart) * np.cos(apart * angles)
    weights = np.array([(np.sqrt(spectrum) * np.cos(k * angles)).mean() for k in range(60)])
    weights = weights[: 1 + np.flatnonzero(np.abs(weights) >= 1e-4 * weights[0]).max()]
    return weights / math.sqrt(2.0 * float((weights**2).sum()) - weights[0] ** 2)


@pytest.mark.parametrize("corr", [0.15, 0.7])
@pytest.mark.parametrize("volume", [0, 1])
def test_the_speckle_of_a_beam_is_alike_by_the_square_of_the_distance(
    volume: int, corr: float
) -> None:
    """By the rule "beam" the speckle of A-scans m apart along the fast axis is alike by
    ``speckle_corr`` ^ (m^2), and by the rule "chain" by its power m; along the slow axis it is
    not alike by either. By the first every number is a weighted mean of independent ones,
    of which as many lie beyond both ends of a row as the weights reach, so that a row is as
    strong at its ends as in its middle."""
    shape = (304, 304)
    fast, slow = (1, 0) if volume == 0 else (0, 1)
    of = (5, "speckle", volume, 6, shape, corr)
    normals, chain = speckle_normals(*of, rule="beam"), speckle_normals(*of)

    def alike(values: np.ndarray, axis: int, apart: int) -> float:
        along = np.moveaxis(values, axis, 0)
        return float((along[apart:] * along[:-apart]).mean() / (values**2).mean())

    assert normals.mean() == pytest.approx(0.0, abs=0.02)
    assert normals.std() == pytest.approx(1.0, abs=0.02)
    for apart in (1, 2, 3):
        assert alike(normals, fast, apart) == pytest.approx(corr ** (apart**2), abs=0.025)
        assert alike(chain, fast, apart) == pytest.approx(corr**apart, abs=0.025)
        assert alike(normals, slow, apart) == pytest.approx(0.0, abs=0.025)
    ends = np.take(normals, [0, 1, -2, -1], axis=fast)
    assert ends.std() == pytest.approx(1.0, abs=0.08)

    # the rule a second time, from the numbers of the generator of the cell
    weights = weights_of_a_beam(corr)
    reach = len(weights) - 1
    wider = [304, 304]
    wider[fast] += 2 * reach
    drawn = np.random.default_rng(
        np.random.SeedSequence([5, STREAMS["speckle"], volume, 6 + CELL_KEY])
    ).standard_normal(tuple(wider))
    along = np.moveaxis(drawn, fast, 0)
    by_hand = np.zeros((304, 304))
    for away in range(-reach, reach + 1):
        by_hand += weights[abs(away)] * along[reach + away : reach + away + 304]
    assert reach >= 3
    np.testing.assert_allclose(normals, np.moveaxis(by_hand, 0, fast), atol=1e-9)


def test_the_rules_of_the_speckle_are_two_and_a_beam_has_a_bound() -> None:
    """Without a likeness of neighbours the two rules are one, the numbers of the generator.
    What is no rule is refused, and by the rule of a beam neighbours that are as good as the
    same as well: their weights would reach over as many A-scans as one likes. By the other
    rule they are taken."""
    of = (5, "speckle", 0, 6, (30, 40))
    assert np.array_equal(
        speckle_normals(*of, 0.0, rule="beam"), speckle_normals(*of, 0.0, rule="chain")
    )
    with pytest.raises(ValueError, match="The rule of the speckle is one of .*; got 'spot'"):
        speckle_normals(*of, 0.3, rule="spot")
    with pytest.raises(ValueError, match=r"no more than 0\.9999 .*'beam'.* got 0\.99995"):
        speckle_normals(*of, 0.99995, rule="beam")
    assert speckle_normals(*of, 0.99995).shape == (30, 40)
    assert speckle_normals(*of, 0.9999, rule="beam").shape == (30, 40)


@pytest.mark.parametrize("rule", ["chain", "beam"])
def test_speckle_that_is_correlated_in_depth(rule: str) -> None:
    shape, depth_um = (200, 200), 18.0
''',
),
(
'''    of_cells = [
        speckle_normals(8, "speckle", 0, cell, shape, 0.15, depth_um) for cell in (4, 5, 9)
    ]
''',
'''    of_cells = [
        speckle_normals(8, "speckle", 0, cell, shape, 0.15, depth_um, rule)
        for cell in (4, 5, 9)
    ]
''',
),
(
'''    by_hand = sum(
        weight * speckle_normals(8, "speckle", 0, 4 + away, shape, 0.15)
        for away, weight in zip(range(-reach, reach + 1), weights)
    )
''',
'''    by_hand = sum(
        weight * speckle_normals(8, "speckle", 0, 4 + away, shape, 0.15, rule=rule)
        for away, weight in zip(range(-reach, reach + 1), weights)
    )
''',
),
(
'''    alone = speckle_normals(8, "speckle", 0, 4, shape, 0.15)
    assert np.array_equal(speckle_normals(8, "speckle", 0, 4, shape, 0.15, 1.0), alone)
''',
'''    alone = speckle_normals(8, "speckle", 0, 4, shape, 0.15, rule=rule)
    assert np.array_equal(speckle_normals(8, "speckle", 0, 4, shape, 0.15, 1.0, rule), alone)
''',
),
(
'''        with pytest.raises(ValueError, match="no more than 500 um of depth .* got"):
            speckle_normals(8, "speckle", 0, 4, shape, 0.15, too_deep)
    made = build_scene(*little_eye(), FLAT, small(speckle_depth_um=1e12))
''',
'''        with pytest.raises(ValueError, match="no more than 500 um of depth .* got"):
            speckle_normals(8, "speckle", 0, 4, shape, 0.15, too_deep, rule)
    made = build_scene(
        *little_eye(), FLAT, small(speckle_depth_um=1e12, speckle_rule=rule)
    )
''',
),
(
'''@pytest.mark.parametrize("depth_um", [0.0, 18.0])
def test_a_volume_is_projected_by_the_rule(eye: Tables, depth_um: float) -> None:
    """The rule a second time, cell by cell from the top, on the little eye."""
    made = build_scene(*eye, FLAT, small(speckle_depth_um=depth_um))
''',
'''@pytest.mark.parametrize("depth_um, rule", [(0.0, "chain"), (18.0, "chain"), (18.0, "beam")])
def test_a_volume_is_projected_by_the_rule(eye: Tables, depth_um: float, rule: str) -> None:
    """The rule a second time, cell by cell from the top, on the little eye."""
    made = build_scene(*eye, FLAT, small(speckle_depth_um=depth_um, speckle_rule=rule))
''',
),
(
'''            normals = speckle_normals(
                13, "speckle", volume, int(k), (100, 100), 0.15, depth_um
            )
''',
'''            normals = speckle_normals(
                13, "speckle", volume, int(k), (100, 100), 0.15, depth_um, rule
            )
''',
),
]

E.append((
"""    CORE,
    FLAT,
    PATTERN,
    VEIN,
    Tables,
    a_shot_of_the_little_eye,
""",
"""    CORE,
    FLAT,
    GREY_PATCHES,
    PATTERN,
    VEIN,
    Tables,
    a_shot_of_the_little_eye,
""",
))
