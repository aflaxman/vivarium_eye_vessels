E = [
("""    # deep_line_level, _steer_wall, _steer_uneven, _way_lumen, _sight, _lean, _smooth, _around
    # and _around_mm say nothing of it: they are read for the intermediate bed, which has no
    # ways and no crowns to lean to, and for the deep one with a downhill_from_mm2 of 0.
""",
"""    # deep_line_level, _steer_wall, _steer_uneven, _way_lumen, _sight, _lean, _smooth, _around
    # and _around_mm say nothing of it. All but _lean are read for the intermediate bed, which
    # has no ways and no crowns to lean to, and all for the deep one with a downhill_from_mm2
    # of 0.
"""),
("""    # so that these beds hold capillaries and no wide vessels: the factors alone would make some
    # of them 0.7 and 38 um wide (two eyes), and the bounds hold @@HELD_3@@ % of the length of the deep
    # bed at 3 um and @@HELD_12@@ % at 12, and @@HELD_M3@@ and @@HELD_M12@@ % of that of the intermediate one (eleven
    # eyes). While the lines of the deep bed were no ways yet it was 6 and 6 % of it, and in
    # pictures of nine eyes nothing was to be seen of the bounds
""",
"""    # so that these beds hold capillaries and no wide vessels: the factors alone would make some
    # of them 0.7 and 38 um wide (two eyes). The bounds hold 11 % of the length of the deep bed
    # at 3 um and 11 % at 12, and 7 and 2 % of that of the intermediate one (the mean of eleven
    # eyes). While the lines of the deep bed were no ways yet it was 6 and 6 % of it, and in
    # pictures of nine eyes nothing was to be seen of the bounds
"""),
]
