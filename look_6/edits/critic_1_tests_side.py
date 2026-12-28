E = [
("""    ("downhill_from_mm2", 0.021, f"'downhill_from_mm2' {OF_THE_WAYS} at most 0.02 mm^2"),
""",
"""    ("downhill_from_mm2", 0.021, f"'downhill_from_mm2' {OF_THE_WAYS} at most 0.02 mm^2"),
    (
        "downhill_from_mm2",
        1e-9,
        f"'downhill_from_mm2' {OF_THE_WAYS} 0, or at least 8 cells of the lattice of the lines, "
        "0.0002 mm^2; got 1e-09",
    ),
"""),
("""    ("downhill_edge_mm", 0.0, f"'downhill_edge_mm' {OF_THE_WAYS} above 0; got 0.0"),
""",
"""    (
        "downhill_weak_mm",
        (0.3, 101.0),
        f"'downhill_weak_mm' {OF_THE_WAYS} two lengths of at most 100 mm; got (0.3, 101.0)",
    ),
    ("downhill_edge_mm", 0.0, f"'downhill_edge_mm' {OF_THE_WAYS} above 0; got 0.0"),
    ("downhill_edge_mm", 3.1, f"'downhill_edge_mm' {OF_THE_WAYS} from 0.001 to 3 mm; got 3.1"),
"""),
]
