E = [
('''    deep_line_gap_outside 0.0
    deep_line_gap_edge 0.0
''', '''    deep_line_gap_outside 0.35
    deep_line_gap_edge 0.06
'''),
('''    deep_edge_lengths 0.35 1.19
''', '''    deep_edge_lengths 0.35 1.19
    deep_points_from_edge_mm 0.15
    deep_crowns_from_edge_mm 0.06
'''),
('''    deep_held_um 3.0 12.0
''', '''    deep_held_um 6.0 12.0
'''),
('''    downhill_edge_mm 0.16
''', '''    downhill_edge_mm 0.16
    downhill_around 0.75
    downhill_around_edge 0.45
    downhill_around_edge_mm 0.25
    downhill_from_edge 2.5
    downhill_from_edge_mm 0.30
'''),
('''# drawn vessels, the share of the waviness that a node of a tree takes, how far a branch draws
# its vessel and three of its terminal ring; what the depth of the intermediate bed, the inner
# edge and the lumens of the deep bed do; and the lumen of a venule that goes up from a crown
# and the share of their lumens that the vessels between the beds have.
''', '''# drawn vessels, the share of the waviness that a node of a tree takes, how far a branch draws
# its vessel and three of its terminal ring; what the depth of the intermediate bed, the inner
# edge and the lumens of the deep bed do, and what keeps from that edge; and the lumen of a
# venule that goes up from a crown and the share of their lumens that the vessels between the
# beds have.
'''),
('''    deep_edge_lengths deep_patch_sd deep_patch_lengths
    deep_rim_wider deep_rim_wider_mm deep_sway_sd deep_sway_lengths deep_held_um
''', '''    deep_edge_lengths deep_points_from_edge_mm deep_crowns_from_edge_mm
    deep_patch_sd deep_patch_lengths
    deep_rim_wider deep_rim_wider_mm deep_sway_sd deep_sway_lengths deep_held_um
'''),
('''    prefixes += ("deep_rim_", "deep_sway_", "deep_held_", "deep_drain_", "downhill_")
''', '''    prefixes += ("deep_rim_", "deep_sway_", "deep_held_", "deep_drain_", "downhill_")
    prefixes += ("deep_points_", "deep_crowns_")
'''),
('''        (downhill.Rule(), "downhill_", 6),
''', '''        (downhill.Rule(), "downhill_", 11),
'''),
('''    assert len(part) == 1 + 18 + 6 + 79 + 71 + 2 + len(of_the_deeper_beds) + 6 + 23 + 2
''', '''    assert len(part) == 1 + 18 + 6 + 79 + 71 + 2 + len(of_the_deeper_beds) + 11 + 23 + 2
'''),
]
