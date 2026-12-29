E = [
('''    **dict(deep_line_lumen_along=0.1, downhill_from_mm2=0.0007, deep_line_sight=0.6),
''', '''    **dict(deep_line_lumen_along=0.1, deep_line_sight=0.6),
    **dict(downhill_from_mm2=0.00045, downhill_from_edge=1.5),
'''),
('''        "downhill_from_mm2",
        0.0043,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and whether a line of the deep bed runs at a place "
        "follows from the ways up to 1.516 mm from it ('downhill_from_mm2', 0.0043 mm^2)",
    ),
''', '''        "downhill_from_mm2",
        0.0018,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and whether a line of the deep bed runs at a place "
        "follows from the ways up to 1.573 mm from it ('downhill_from_mm2', 0.0018 mm^2, at "
        "the inner edge 'downhill_from_edge' times as much, 2.5)",
    ),
    (
        "downhill_from_edge",
        3.0,
        f"'halo' {OF_THE_BEDS} 1.5 mm, and whether a line of the deep bed runs at a place "
        "follows from the ways up to 1.658 mm from it ('downhill_from_mm2', 0.0016 mm^2, at "
        "the inner edge 'downhill_from_edge' times as much, 3.0)",
    ),
    ("downhill_from_edge", 0.9, f"'downhill_from_edge' {OF_THE_WAYS} from 1 to 20; got 0.9"),
    ("downhill_around", 0.1, f"'downhill_around' {OF_THE_WAYS} from 0.2 to 1; got 0.1"),
    (
        "downhill_around_edge",
        1.1,
        f"'downhill_around_edge' {OF_THE_WAYS} from 0.2 to 1; got 1.1",
    ),
'''),
('''        {"downhill_from_mm2": 0.0042},
''', '''        {"downhill_from_mm2": 0.0017},
        {"downhill_from_mm2": 0.0042, "downhill_from_edge": 1.0},
        {"downhill_around": 0.2, "downhill_around_edge": 1.0},
'''),
]
