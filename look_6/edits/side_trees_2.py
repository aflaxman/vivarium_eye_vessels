E = [
('''    # small crowns, corners and lines and ways that begin early, so that the little halo is as
    # wide as they ask
    **dict(crown_longest=0.14, crown_shortest=0.04, crown_clear=0.025, crown_free=0.03),
    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
    **dict(deep_line_lumen_along=0.1, downhill_from_mm2=0.0007),
}
''', '''    # small crowns, corners and lines and ways that begin early, so that the little halo is as
    # wide as they ask, and lines that see less far than their ways read
    **dict(crown_longest=0.14, crown_shortest=0.04, crown_clear=0.025, crown_free=0.03),
    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
    **dict(deep_line_lumen_along=0.1, downhill_from_mm2=0.0007, deep_line_sight=0.6),
}
'''),
('''def test_a_line_that_is_saved_reads_the_crowns_that_the_eye_has_there(little: Little) -> None:
    """A line of the deep bed takes its direction from the nearest crown within
    ``deep_line_sight``, smoothed with the directions about it over ``deep_line_smooth``. So
    what the lines of a field are told of crowns, those of its banks and those beyond its box,
    has to be what the eye has: at every place as near to what is saved as 6.5 widths of that
    smoothing the nearest wall of a crown is the one that is the nearest of the crowns of all
    feet of the eye, grown together. The halo of the little field is narrower than a line reads,
    and without the crowns beyond its box the nearest wall is another at many of these
    places."""
''', '''def test_a_line_that_is_saved_reads_the_crowns_that_the_eye_has_there(little: Little) -> None:
    """A line of the deep bed that is no way takes its direction from the nearest crown within
    ``deep_line_sight``, smoothed with the directions about it over ``deep_line_smooth``; and
    whether a way is a line follows from the crowns to which the bed drains upstream of it. So
    what the lines of a field are told of crowns, those of its banks and those beyond its box,
    has to be what the eye has. At every place as near to what is saved as 6.5 widths of that
    smoothing the nearest wall of a crown is the one that is the nearest of the crowns of all
    feet of the eye, grown together. And in every cell of the lattice of the lines from which a
    way can bring enough into what is saved the bed drains as it does to all these crowns, in
    the same direction. The halo of the little field is narrower than a line reads, and without
    the crowns beyond its box both are otherwise at many of these places."""
'''),
('''    known = beyond_the_walls(in_the_box, (beyond.x, beyond.y, beyond.radius))
    truth = beyond_the_walls((of_the_eye.x, of_the_eye.y, 0.5 * of_the_eye.lumen))
    assert known == pytest.approx(truth, rel=0, abs=1e-12)
    assert (np.abs(beyond_the_walls(in_the_box) - truth) > 1e-6).mean() > 0.05
''', '''    known = beyond_the_walls(in_the_box, (beyond.x, beyond.y, beyond.radius))
    truth = beyond_the_walls((of_the_eye.x, of_the_eye.y, 0.5 * of_the_eye.lumen))
    assert known == pytest.approx(truth, rel=0, abs=1e-12)
    assert (np.abs(beyond_the_walls(in_the_box) - truth) > 1e-6).mean() > 0.05

    # the ways: what lies about the saved square as far as a way of enough cells is long, with
    # as much again about it as the directions of these cells are smoothed over
    side, enough = laid["rule"].cell, round(p["downhill_from_mm2"] / laid["rule"].cell ** 2)
    along, about = math.sqrt(2.0) * side * enough, 0.3
    low = [int(np.floor((v - along - about) / side)) for v in (x0, y0)]
    high = [int(np.ceil((v + along + about) / side)) for v in (x1, y1)]
    lattice = (side, tuple(low), tuple(j - i for i, j in zip(low, high)))
    within = 2 * (slice(int(about / side), -int(about / side)),)

    def draining_to(vessels: Any) -> tuple[np.ndarray, ...]:
        """How the bed drains to some vessels, in the cells from which a way can come."""
        nodes = (vessels.x, vessels.y, vessels.parent)
        rule = capillaries._way_rule(p)
        flow = downhill.towards_the_feet(*lattice, *nodes, laid["outside"], rule)
        way = np.where(flow.runs, np.exp(1j * flow.angle), 0.0)
        return way[within], flow.drains[within]

    told = banks.and_those(beyond)
    way, drains_there = draining_to(told.taken(told.vtype == VEIN))
    way_of_the_eye, drains_in_the_eye = draining_to(of_the_eye)
    assert min(way.shape) > 150 and np.abs(way - way_of_the_eye).max() < 1e-9
    assert np.array_equal(drains_there, drains_in_the_eye)
    in_the_box_alone, _ = draining_to(banks.taken(of_veins))
    assert (np.abs(in_the_box_alone - way_of_the_eye) > 1e-6).mean() > 0.05
'''),
('''import inspect
import json
import os
''', '''import inspect
import json
import math
import os
'''),
('''OF_THE_DRAINAGE = "of the rule of the drainage of the deep bed is"
''', '''OF_THE_DRAINAGE = "of the rule of the drainage of the deep bed is"
OF_THE_WAYS = "of the rule of the ways of the deep bed is"
'''),
('''    ("deep_drain_held", (1.6, 0.6), f"'deep_drain_held' {OF_THE_DRAINAGE} "),
''', '''    ("deep_drain_held", (1.6, 0.6), f"'deep_drain_held' {OF_THE_DRAINAGE} "),
    (
        "downhill_from_mm2",
        0.0043,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and whether a line of the deep bed runs at a place "
        "follows from the ways up to 1.516 mm from it ('downhill_from_mm2', 0.0043 mm^2)",
    ),
    ("downhill_from_mm2", 0.021, f"'downhill_from_mm2' {OF_THE_WAYS} at most 0.02 mm^2"),
    ("downhill_road", 1.1, f"'downhill_road' {OF_THE_WAYS} a share from 0 to 1; got 1.1"),
    ("downhill_reach", 0.0, f"'downhill_reach' {OF_THE_WAYS} above 0; got 0.0"),
    ("downhill_weak", 3.1, f"'downhill_weak' {OF_THE_WAYS} at most 3 mm; got 3.1"),
    ("downhill_weak_mm", (1.2, 0.3), f"'downhill_weak_mm' {OF_THE_WAYS} two finite numbers"),
    ("downhill_edge_mm", 0.0, f"'downhill_edge_mm' {OF_THE_WAYS} above 0; got 0.0"),
'''),
('''    the trees, that of the lines of a bed, that of the crowns or that of the drainage refuses,
    with the names of the numbers of these rules given as those of their parameters. Without
''', '''    the trees, that of the lines of a bed, that of the crowns, that of the ways or that of the
    drainage refuses, with the names of the numbers of these rules given as those of their
    parameters; and a line that begins where so much has come together that a halo does not
    hold what lies upstream of it. Without
'''),
('''def test_a_halo_holds_what_a_corner_and_the_lumen_of_a_vessel_read(
''', '''def test_a_halo_holds_what_a_corner_a_lumen_and_a_way_read(
'''),
('''    defaults, below three times the distance over which the strands of a line share their
    lumens, in whichever bed, or, where the vessels of the deep bed are wider for what drains
    through them, below the 1.3 mm that this was seen to follow from. It is refused by its own
    name, with the number that asks for more, and one that is just as wide is taken."""
''', '''    defaults, below three times the distance over which the strands of a line share their
    lumens, in whichever bed, below the way of as many cells as have to drain through one for a
    line to run there, from corner to corner, and the 0.3 mm over which directions are smoothed,
    or, where the vessels of the deep bed are wider for what drains through them, below the 1.3
    mm that this was seen to follow from. It is refused by its own name, with the number that
    asks for more, and one that is just as wide is taken."""
'''),
('''        ({"deep_drain_power": 0.01}, 1.3, "drains through it ('deep_drain_power' 0.01)"),
    ):
''', '''        (
            {"downhill_from_mm2": 0.0016},
            0.3 + math.sqrt(2.0) * 0.005 * 64,
            "('downhill_from_mm2', 0.0016 mm^2)",
        ),
        ({"deep_drain_power": 0.01}, 1.3, "drains through it ('deep_drain_power' 0.01)"),
    ):
'''),
('''    vessel or as far as one may, lines whose strands have nothing in common or as much as may
    be, and the defaults. The door of the parameters builds nothing and returns nothing: no
    plan is made, no drawn vessel is cut, no forest and no crown is grown and no bed is laid
    or grown."""
''', '''    vessel or as far as one may, lines whose strands have nothing in common or as much as may
    be, a deep bed without ways or with lines that begin as late as the halo allows, ways to
    which all crowns are alike, and the defaults. The door of the parameters builds nothing and
    returns nothing: no plan is made, no drawn vessel is cut, no forest and no crown is grown,
    no way is looked for and no bed is laid or grown."""
'''),
('''        (crowns, "grow"),
        (lines, "lay"),
        (beds, "grow_bed"),
    ):
        monkeypatch.setattr(module, name, not_to_be_asked)
''', '''        (crowns, "grow"),
        (downhill, "towards_the_feet"),
        (lines, "lay"),
        (beds, "grow_bed"),
    ):
        monkeypatch.setattr(module, name, not_to_be_asked)
'''),
('''        {"line_lumen_along": 0.5, "line_lumen_tie": 5.0, "deep_line_lumen_along": 0.5},
    ):
''', '''        {"line_lumen_along": 0.5, "line_lumen_tie": 5.0, "deep_line_lumen_along": 0.5},
        {"downhill_from_mm2": 0.0},
        {"downhill_from_mm2": 0.0042},
        {"downhill_road": 1.0, "downhill_weak": 0.0, "downhill_weak_mm": (0.5, 0.5)},
        {"downhill_road": 0.0, "downhill_reach": 3.0, "downhill_weak": 3.0},
    ):
'''),
]
