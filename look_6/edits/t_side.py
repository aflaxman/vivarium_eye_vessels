E = [
('''# And of the two deeper beds: the radius of a point at which a vessel comes to a bed and that
# is no artery and no vein to its lines (mm), what a crown keeps from the inner edge of the
# lines of the deep bed (mm), how far from its terminal a foot lies (mm), and which noise of
# its stream each of three things of these beds is.
A_POINT, CROWNS_FROM_THE_EDGE, A_FOOT_BESIDE = 0.004, 0.010, 0.014
''', '''# And of the two deeper beds: the radius of a point at which a vessel comes to a bed and that
# is no artery and no vein to its lines (mm), how far from its terminal a foot lies (mm), and
# which noise of its stream each of three things of these beds is.
A_POINT, A_FOOT_BESIDE = 0.004, 0.014
'''),
('''            *("deep_rim_", "deep_drain_", "deep_sway_", "deep_held_", "downhill_"),
''', '''            *("deep_rim_", "deep_drain_", "deep_sway_", "deep_held_", "downhill_"),
            *("deep_points_", "deep_crowns_"),
'''),
('''    feet of the collecting venules and the landings of the arterial pathways, the last two only
    where a line of the bed may stand: off the nerve head and outside the inner edge of its
    lines. The crowns are grown about all the feet of the box in one call, each under a hash of
    the name of its pathway, with the capillary lumen of the eye and the rule that the
    parameters make, where a line may stand and 0.01 mm outside that edge. They are told the
''', '''    feet of the collecting venules and the landings of the arterial pathways, the last two only
    where a line of the bed may stand: off the nerve head and ``deep_points_from_edge_mm`` and
    more outside the inner edge of its lines. The crowns are grown about all the feet of the box
    in one call, each under a hash of the name of its pathway, with the capillary lumen of the
    eye and the rule that the parameters make, where a line may stand and
    ``deep_crowns_from_edge_mm`` outside that edge. They are told the
'''),
('''    sure = np.abs(outside - CROWNS_FROM_THE_EDGE) > 1e-9
    may = grown["allowed"](x, y)
    assert np.array_equal(may[sure], (outside > CROWNS_FROM_THE_EDGE)[sure])
''', '''    feet_from, crowns_from = p["deep_points_from_edge_mm"], p["deep_crowns_from_edge_mm"]
    assert 0.0 < crowns_from < feet_from
    sure = np.abs(outside - crowns_from) > 1e-9
    may = grown["allowed"](x, y)
    assert np.array_equal(may[sure], (outside > crowns_from)[sure])
'''),
('''        lambda px, py: outside_the_deep_lines(build, px, py) > 0.0,
        (reads - p["halo"])''', '''        lambda px, py: outside_the_deep_lines(build, px, py) > feet_from,
        (reads - p["halo"])'''),
('''    assert len(landings) >= 2 and (outside_the_deep_lines(build, *stand.T) > 0.0).all()
''', '''    from_the_edge = outside_the_deep_lines(build, *stand.T)
    assert len(landings) >= 2 and (from_the_edge > feet_from).all()
'''),
('''        lambda x, y: outside_the_deep_lines(build, x, y) > 0.0,
        2.5,
    )
''', '''        lambda x, y: outside_the_deep_lines(build, x, y) > p["deep_points_from_edge_mm"],
        2.5,
    )
'''),
('''    side, enough = laid["rule"].cell, round(p["downhill_from_mm2"] / laid["rule"].cell ** 2)
    along, about = math.sqrt(2.0) * side * enough, 0.3
''', '''    side, enough = laid["rule"].cell, round(p["downhill_from_mm2"] / laid["rule"].cell ** 2)
    enough = math.ceil(p["downhill_from_edge"] * enough)
    along, about = math.sqrt(2.0) * side * enough, 0.3
'''),
('''            ("deep_edge_rough", 0.51, "a distance from 0 to 0.5 mm"),
''', '''            ("deep_edge_rough", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_points_from_edge_mm", -0.01, "a distance from 0 to 0.5 mm"),
            ("deep_points_from_edge_mm", 0.51, "a distance from 0 to 0.5 mm"),
            ("deep_crowns_from_edge_mm", -0.01, "a distance from 0 to 0.5 mm"),
            ("deep_crowns_from_edge_mm", 0.51, "a distance from 0 to 0.5 mm"),
'''),
('''        {"middle_level_um": 50.0, "deep_edge_farther": 0.0, "crown_trunks": 0.0},
''', '''        {"middle_level_um": 50.0, "deep_edge_farther": 0.0, "crown_trunks": 0.0},
        {"deep_points_from_edge_mm": 0.0, "deep_crowns_from_edge_mm": 0.0},
        {"deep_points_from_edge_mm": 0.5, "deep_crowns_from_edge_mm": 0.5},
'''),
]
