E = [
('''    # mm: it is measured by that share alone, and as near to the inner edge as anywhere, and
    # capillary lumens: its capillary is finer than one of the superficial bed. They stand here
    # so that the two deeper beds do not take those of the superficial bed
    deep_line_gap_most=0.0,
    deep_line_gap_outside=0.0,
    deep_line_gap_edge=0.0,
    deep_line_gap_lumen=0.52,
''', '''    # mm: it is measured by that share alone; mm outside the inner edge: nearer to it a gap
    # stays open unless its radius (mm) is above the next, so that the dark between the vessels
    # along the edge is no mesh; and capillary lumens: its capillary is finer than one of the
    # superficial bed. They stand here so that the two deeper beds do not take those of the
    # superficial bed
    deep_line_gap_most=0.0,
    deep_line_gap_outside=0.35,
    deep_line_gap_edge=0.06,
    deep_line_gap_lumen=0.52,
'''),
('''    deep_edge_rough=0.055,
    deep_edge_lengths=(0.35, 1.19),
''', '''    deep_edge_rough=0.055,
    deep_edge_lengths=(0.35, 1.19),
    # mm outside that edge of the lines: nearer to it no vessel comes to the deep bed, neither
    # the foot of a collecting venule nor the landing of an arteriole, and nearer than the
    # second no branch of a crown stands. In the dark middle of published pictures no star of
    # vessels lies at its rim, and what runs there runs along it
    deep_points_from_edge_mm=0.15,
    deep_crowns_from_edge_mm=0.06,
'''),
('''    # um: no vessel of the two deeper beds, those of the crowns among them, is thinner or wider
    # than this, whatever the factors above and that of what drains through it come to. Chosen,
    # so that these beds hold capillaries and no wide vessels: the factors alone would make some
    # of them 0.6 and 51 um wide. The bounds hold 11 % of the length of the deep bed at 3 um and
    # 11 % at 12, and 6 and 3 % of that of the intermediate one (the median of eleven eyes). While
    # the lines of the deep bed were no ways yet it was 6 and 6 % of it, and in pictures of nine
    # eyes nothing was to be seen of the bounds
    deep_held_um=(3.0, 12.0),
''', '''    # um: no vessel of the two deeper beds, those of the crowns among them, is thinner or wider
    # than this, whatever the factors above and that of what drains through it come to. Chosen,
    # so that these beds hold capillaries and no wide vessels: the factors alone would make some
    # of them 0.6 and 51 um wide. The first was 3 um before: readers, AI vision models, put
    # pictures of the deep bed with 4.5 um in its place before those with 3 in 43 of 48 orders,
    # and those with 6 um before those with 4.5 in 38 of 48 (docs/validation.md, 7.9), for the
    # fine vessels of the outer field broke into dots
    deep_held_um=(6.0, 12.0),
'''),
('''    # mm: the width of the bell in which the ways turn along the inner edge of the bed
    downhill_edge_mm=0.16,
''', '''    # mm: the width of the bell in which the ways turn along the inner edge of the bed
    downhill_edge_mm=0.16,
    # a mm of a way that leads round the fovea costs so much of one that leads towards it: the
    # vessels of published pictures are drawn out round the dark middle; and so much at the
    # inner edge, going over to the first as a bell of so many mm outside it
    downhill_around=0.75,
    downhill_around_edge=0.45,
    downhill_around_edge_mm=0.25,
    # at the inner edge so many times downhill_from_mm2 has to come together for a line to
    # begin, the less the farther outside it, as a bell of so many mm: so the vessels there are
    # fewer and lie farther apart. A line that has begun goes on to the end of its way
    downhill_from_edge=2.5,
    downhill_from_edge_mm=0.30,
'''),
]
