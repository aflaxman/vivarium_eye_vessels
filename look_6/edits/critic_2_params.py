E = [
(
"""    # the deep bed: the distance between lines, times the mm of vessel per mm^2 that the bed
    # is asked for, and standard deviation of its logarithm from place to place
    deep_line_amount=0.92,
""",
"""    # the lines of the deep bed, and those of the intermediate one where it has no number of its
    # own above. Where the deep bed drains on ways (downhill_*, below), as it does wherever a
    # branch of a crown lies within their reach, its lines take their course from these. Then
    # deep_line_level, _steer_wall, _steer_uneven, _way_lumen, _sight, _lean, _smooth, _around
    # and _around_mm say nothing of it: they are read for the intermediate bed, which has no
    # ways and no crowns to lean to, and for the deep one with a downhill_from_mm2 of 0.
    #
    # the distance between lines, times the mm of vessel per mm^2 that the bed is asked for,
    # and standard deviation of its logarithm from place to place. For the deep bed that is the
    # distance in the noise by which its ways go, and from which its gaps are measured; how far
    # its lines lie apart follows from downhill_from_mm2 as well
    deep_line_amount=0.92,
""",
),
(
"""    # share of the inner edge along which lines run, and weight of the direction round the
    # fovea farther out
    deep_line_edge_level=0.4,
""",
"""    # share of the inner edge along which lines run and lie closer (ways turn along all of it,
    # so that of the deep bed it says where they lie closer alone), and weight of the direction
    # round the fovea farther out
    deep_line_edge_level=0.4,
""",
),
(
"""    # so that these beds hold capillaries and no wide vessels: the factors alone made some of
    # them 0.7 and 40 um wide, 6 % of the length of the deep bed below 3 um and 6 % above 12,
    # and 7 and 2 % of that of the intermediate one (eleven eyes). In pictures of nine eyes
    # nothing is to be seen of the bounds
""",
"""    # so that these beds hold capillaries and no wide vessels: the factors alone would make some
    # of them 0.7 and 38 um wide (two eyes), and the bounds hold @@HELD_3@@ % of the length of the deep
    # bed at 3 um and @@HELD_12@@ % at 12, and @@HELD_M3@@ and @@HELD_M12@@ % of that of the intermediate one (eleven
    # eyes). While the lines of the deep bed were no ways yet it was 6 and 6 % of it, and in
    # pictures of nine eyes nothing was to be seen of the bounds
""",
),
]
