E = [
('''  outside the inner edge of the bed, ``deep_edge_wide`` farther beside the fovea than above
  and below it, and neither a foot nor a landing lies inside of that. The lumen that a line
''', '''  outside the inner edge of the bed, ``deep_edge_wide`` farther beside the fovea than above
  and below it; no foot and no landing lies nearer to that edge than
  ``deep_points_from_edge_mm``, and no branch of a crown nearer than
  ``deep_crowns_from_edge_mm``. The ways are drawn out round the fovea, the more so the nearer
  to the edge (``downhill_around``, ``downhill_around_edge``), and at the edge a line begins
  only where more of the bed has come together than elsewhere (``downhill_from_edge``): so what
  runs along the avascular zone are a few long vessels. The lumen that a line
'''),
('''# mm: the radius of a point at which a vessel comes to a deeper bed, for the lines that stand
# on it, where it is neither an artery nor a vein to them; and what the branches of a crown
# keep from the inner edge of the lines of the deep bed.
_POINT_OF_A_BED = 0.004
_CROWNS_FROM_THE_EDGE = 0.01
''', '''# mm: the radius of a point at which a vessel comes to a deeper bed, for the lines that stand
# on it, where it is neither an artery nor a vein to them.
_POINT_OF_A_BED = 0.004
'''),
('''        two_lengths("deep_edge_lengths"),
        (
            "deep_patch_sd",
''', '''        two_lengths("deep_edge_lengths"),
        (
            "deep_points_from_edge_mm",
            0.0 <= p["deep_points_from_edge_mm"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "deep_crowns_from_edge_mm",
            0.0 <= p["deep_crowns_from_edge_mm"] <= farthest,
            f"a distance from 0 to {farthest} mm",
        ),
        (
            "deep_patch_sd",
'''),
('''    A crown is named by its pathway, and its branches keep 0.01 mm from the inner edge of the
    lines. Its pieces''', '''    A crown is named by its pathway, and its branches keep ``deep_crowns_from_edge_mm`` from the
    inner edge of the lines. Its pieces'''),
('''        _made(build.pathways),
        build.params,
        _where_lines_of_the_deep_bed_stand(build),
        max(reads''', '''        _made(build.pathways),
        build.params,
        _where_vessels_come_to_the_deep_bed(build),
        max(reads'''),
('''    may_stand = _where_lines_of_the_deep_bed_stand(build, _CROWNS_FROM_THE_EDGE)
''', '''    may_stand = _where_lines_of_the_deep_bed_stand(
        build, build.params["deep_crowns_from_edge_mm"]
    )
'''),
('''        build.params,
        _where_lines_of_the_deep_bed_stand(build) if with_side_trees else None,
    )
''', '''        build.params,
        _where_vessels_come_to_the_deep_bed(build) if with_side_trees else None,
    )
'''),
('''def _with_crowns(
    build: _Build, points''', '''def _where_vessels_come_to_the_deep_bed(build: _Build) -> beds.Mask:
    """Where the foot of a collecting venule and the landing of an arteriole may lie in the deep
    bed of a field with side trees: where its lines stand, ``deep_points_from_edge_mm`` and
    more outside their inner edge."""
    return _where_lines_of_the_deep_bed_stand(build, build.params["deep_points_from_edge_mm"])


def _with_crowns(
    build: _Build, points'''),
]
