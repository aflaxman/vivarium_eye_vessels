E = [
(
'''def test_of_many_nodes_within_reach_the_nearest_are_asked() -> None:
''',
'''def test_every_place_is_asked_however_many_there_are() -> None:
    """The places are asked some 30,000 at a time. What one costs does not hang on where it stands
    among them, to the last of 70,000."""
    given, rule = some_crowns(1), numbers()
    places = np.random.default_rng(3).uniform(-1.6, 1.6, (700, 2))
    cost, near = downhill._costs(*given, places, rule)
    of_all, within_reach = downhill._costs(*given, np.tile(places, (100, 1)), rule)
    np.testing.assert_array_equal(of_all, np.tile(cost, 100))
    np.testing.assert_array_equal(within_reach, np.tile(near, 100))
    assert len(of_all) > 2 * downhill._AT_ONCE and 0 < near.sum() < len(near)


def test_of_many_nodes_within_reach_the_nearest_are_asked() -> None:
''',
),
(
'''def test_the_teeth_of_an_edge_turn_no_way() -> None:
''',
'''def test_far_from_the_edge_a_way_stays_what_it_was() -> None:
    """Many widths of the bell outside the edge no way is turned, those as little that lead straight
    away from it or straight to it. There the arithmetic has its two traps, for which numpy raises
    here: a bell that is less than the least number of the machine, and the part of a direction
    beside another of the same course, the square of whose length can come out below 0 by a last
    digit."""
    rule, wide = numbers(), 4 * SIDE
    i, j = np.meshgrid(np.arange(-8, 8), np.arange(-8, 8), indexing="ij")
    for turn in np.linspace(0.0, 2.0 * math.pi, 90, endpoint=False).tolist():
        out = (math.cos(turn), math.sin(turn))
        outside = 40.0 * rule.edge_mm + wide * (i * out[0] + j * out[1])
        for way in (out, (-out[0], -out[1]), (out[1], -out[0])):
            as_they_were = [np.full(i.shape, part) for part in way]
            x, y = downhill._along_the_edge(*as_they_were, outside, wide, rule)
            np.testing.assert_allclose([x, y], as_they_were, atol=1e-9)


def test_the_teeth_of_an_edge_turn_no_way() -> None:
''',
),
(
'''def test_a_way_ends_on_a_branch() -> None:
''',
'''def test_so_much_of_a_bed_is_a_whole_number_of_cells() -> None:
    """``from_mm2`` is rounded to whole cells, and less than one is one. The default is 64 of
    0.005 mm, also where the machine divides to a last digit less."""
    for cells, due in ((0.2, 1), (1.4, 1), (1.6, 2), (15.7, 16), (16.3, 16)):
        assert downhill._enough(numbers(from_mm2=cells * SIDE**2), SIDE) == due
    assert downhill._enough(downhill.Rule(), 0.005) == 64
    just_less = numbers(from_mm2=np.nextafter(ENOUGH * SIDE**2, 0.0).item())
    assert downhill._enough(just_less, SIDE) == ENOUGH


def test_a_way_ends_on_a_branch() -> None:
''',
),
(
'''##############################################
# Streams of a bed                           #
##############################################
''',
'''@pytest.mark.parametrize("apart, are_one", ((3, True), (5, True), (6, False)))
def test_ways_that_run_aslant_beside_each_other_are_one_line_as_well(
    apart: int, are_one: bool
) -> None:
    """Of ways along a diagonal those are one line whose middles lie less than four cells from
    each other, as of ways along the lattice: ``apart`` cells in a row are 0.71 times as many
    across them."""
    shape = (60, 70)
    i, j = np.indices(shape)
    of_a_way = (j - i == 0) | (j - i == apart)
    flow = a_flow(np.full(shape, math.pi / 4.0), runs=of_a_way)
    every, height = np.ones(shape, dtype=bool), np.where(of_a_way, 2.0, 0.0)
    line = downhill.streams(flow, flow.angle, height, every, SIDE, numbers())
    among = (i > 30) & (i < 45)
    assert line[of_a_way & among].all()
    between = among & (j > i) & (j < i + apart)
    assert (line[between] == are_one).all()
    assert not line[among & ((j < i) | (j > i + apart))].any()
    assert are_one == (apart * math.sqrt(0.5) < 4.0)


##############################################
# Streams of a bed                           #
##############################################
''',
),
]
