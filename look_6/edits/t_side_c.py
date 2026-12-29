E = [
('''        "downhill_": ["from_mm2", "road", "reach", "weak", "weak_mm", "edge_mm"],
    }
''','''        "downhill_": [
            *("from_mm2", "road", "reach", "weak", "weak_mm", "edge_mm"),
            *("around", "around_edge", "around_edge_mm", "from_edge", "from_edge_mm"),
        ],
    }
'''),
('''    # the lumens of the crowns by the distance from the foot, without what the place and the
    # way of a piece make of them
    links = bed.places.links
''','''    # the lumens of the crowns by the distance from the foot, without what the place and the
    # way of a piece make of them, where neither bound of ``deep_held_um`` holds them
    links = bed.places.links
'''),
('''    centre = np.column_stack(middles_of(bed.bed))[held]
    from_foot = np.hypot(*(centre - [foot_of[name] for name in links["pathway"]]).T)
    quarters = [
''','''    centre = np.column_stack(middles_of(bed.bed))[held]
    from_foot = np.hypot(*(centre - [foot_of[name] for name in links["pathway"]]).T)
    least, most = (0.0005 * um for um in p["deep_held_um"])
    lumens = bed.bed.radius[held]
    assert least <= lumens.min() and lumens.max() <= most
    free = (lumens > least) & (lumens < most)
    assert free.mean() > 0.4
    wider, from_foot = wider[free], from_foot[free]
    quarters = [
'''),
('''    ("downhill_from_edge", 0.9, f"'downhill_from_edge' {OF_THE_WAYS} from 1 to 20; got 0.9"),
    ("downhill_around", 0.1, f"'downhill_around' {OF_THE_WAYS} from 0.2 to 1; got 0.1"),
    (
        "downhill_around_edge",
        1.1,
        f"'downhill_around_edge' {OF_THE_WAYS} from 0.2 to 1; got 1.1",
    ),
''','''    (
        "downhill_from_edge",
        0.9,
        f"'downhill_from_edge' {OF_THE_WAYS} a number from 1 to 20; got 0.9.",
    ),
    (
        "downhill_around",
        0.1,
        f"'downhill_around' {OF_THE_WAYS} a share from 0.2 to 1; got 0.1.",
    ),
    (
        "downhill_around_edge",
        1.1,
        f"'downhill_around_edge' {OF_THE_WAYS} a share from 0.2 to 1; got 1.1.",
    ),
'''),
('''    lumens, in whichever bed, below the way of as many cells as have to drain through one for a
    line to run there, from corner to corner, and the 0.3 mm over which directions are smoothed,
    or, where''','''    lumens, in whichever bed, below the way of as many cells as have to drain through one for a
    line to run there at the inner edge, where it takes the most, from corner to corner, and the
    0.3 mm over which directions are smoothed, or, where'''),
('''            {"downhill_from_mm2": 0.0016},
            0.3 + math.sqrt(2.0) * 0.005 * 64,
            "('downhill_from_mm2', 0.0016 mm^2)",
        ),
''','''            {"downhill_from_mm2": 0.0016, "downhill_from_edge": 1.0},
            0.3 + math.sqrt(2.0) * 0.005 * 64,
            "('downhill_from_mm2', 0.0016 mm^2, at the inner edge 'downhill_from_edge' times as "
            "much, 1.0)",
        ),
        (
            {"downhill_from_mm2": 0.0011, "downhill_from_edge": 1.51},
            0.3 + math.sqrt(2.0) * 0.005 * 67,  # 44 cells, and 66.44 at the edge
            "('downhill_from_mm2', 0.0011 mm^2, at the inner edge 'downhill_from_edge' times as "
            "much, 1.51)",
        ),
'''),
('''    little_ones = {**even, "deep_drain_power": 0.0}
''','''    little_ones = {**even, "deep_drain_power": 0.0, "downhill_from_edge": 1.0}
'''),
]
