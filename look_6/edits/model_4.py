E = [
# --- 12.5
("""`bed_params.PARAMS` has 440 parameters, 561 numbers in all, each with its unit and its meaning in
""", """`bed_params.PARAMS` has 447 parameters, 568 numbers in all, each with its unit and its meaning in
"""),
("""what else makes a vessel of these beds wider or thinner (`deep_rim_`, `deep_drain_`, `deep_sway_`,
`deep_held_um`), 6 of the ways on which the deep bed drains (`downhill_`), 24 of the crowns
(`crown_`) and one of the vessels between the beds
(`pathway_lumen`). The numbers of the retina itself are not among them: how thick a layer is,
""", """what else makes a vessel of these beds wider or thinner (`deep_rim_`, `deep_drain_`, `deep_sway_`,
`deep_held_um`), 2 of what keeps away from the inner edge of the deep one
(`deep_points_from_edge_mm`, `deep_crowns_from_edge_mm`), 11 of the ways on which it drains
(`downhill_`), 24 of the crowns (`crown_`) and one of the vessels between the beds
(`pathway_lumen`). The numbers of the retina itself are not among them: how thick a layer is,
"""),
("""| `downhill_edge_mm` | 0.16 mm | The width of the bell within which such ways turn along the inner edge of the bed. |
""", """| `downhill_edge_mm` | 0.16 mm | The width of the bell within which such ways turn along the inner edge of the bed. |
| `downhill_around`, `downhill_around_edge`, `downhill_around_edge_mm` | 0.75; 0.45; 0.25 mm | What a mm of such a way that leads round the fovea costs, in mm of one that leads straight towards it; the same at the inner edge of the bed; and the width of the bell in which the second goes over into the first outside that edge. With 1 for both no way is drawn out round the fovea. |
| `downhill_from_edge`, `downhill_from_edge_mm` | 2.5; 0.30 mm | How many times `downhill_from_mm2` has to drain through a place at the inner edge of the bed before a line begins there, and the width of the bell in which that fades outside the edge; with 1 a line begins there as elsewhere. |
"""),
("""| `deep_line_amount`, `deep_line_uneven`, `deep_line_steer`, `deep_line_edge_calm` | 0.92; 0.12; 4; 0 | Of the deep bed in lines: what `line_amount`, `line_uneven`, `line_steer` and `line_edge_calm` are of the superficial one; the last three are those of the intermediate bed as well. |
""", """| `deep_line_amount`, `deep_line_uneven`, `deep_line_steer`, `deep_line_edge_calm` | 0.92; 0.12; 4; 0 | Of the deep bed in lines: what `line_amount`, `line_uneven`, `line_steer` and `line_edge_calm` are of the superficial one; the last three are those of the intermediate bed as well. |
| `deep_line_wander_deg`, `deep_line_wander_lengths` | 14 degrees; (0.15, 0.45) mm | Of the two deeper beds in lines: by how much the lines stray from the direction of their place, or from that in which the bed drains there (standard deviation), and the wavelengths of that. |
"""),
("""| `deep_held_um` | (3, 12) um | Of the two deeper beds in lines, the crowns among them: no vessel is thinner or wider, whatever the factors of its lumen come to (12.15). |
""", """| `deep_held_um` | (6, 12) um | Of the two deeper beds in lines, the crowns among them: no vessel is thinner or wider, whatever the factors of its lumen come to (12.15). |
"""),
("""| `deep_line_gap`, `deep_line_gap_lumen` | 0.75; 0.52 | Of the deep bed in lines: what `line_gap` and `line_gap_lumen` are of the superficial one. Its gaps are measured by that share alone and are crossed at its inner edge as elsewhere (`deep_line_gap_most`, `deep_line_gap_outside` and `deep_line_gap_edge` 0). |
""", """| `deep_line_gap`, `deep_line_gap_lumen` | 0.75; 0.52 | Of the deep bed in lines: what `line_gap` and `line_gap_lumen` are of the superficial one. Its gaps are measured by that share alone (`deep_line_gap_most` 0). |
| `deep_line_gap_outside`, `deep_line_gap_edge` | 0.35 mm; 0.06 mm | How near to the inner edge of the deep bed a gap stays open, unless its radius is above the second (12.15). |
"""),
("""| `deep_edge_farther`, `deep_edge_wide`, `deep_edge_rough` | 0 mm; 0.13 mm; 0.055 mm | How far outside the inner edge of the bed its lines begin, how much farther beside the fovea than above and below it (12.15), and how uneven that is. |
""", """| `deep_edge_farther`, `deep_edge_wide`, `deep_edge_rough` | 0 mm; 0.13 mm; 0.055 mm | How far outside the inner edge of the bed its lines begin, how much farther beside the fovea than above and below it (12.15), and how uneven that is. |
| `deep_points_from_edge_mm`, `deep_crowns_from_edge_mm` | 0.15 mm; 0.06 mm | How far outside that edge of its lines the foot of a collecting venule and the landing of an arteriole lie at the least, and how far outside it the branches of a crown stay. |
"""),
# --- 12.15, gaps
("""too, unless its radius is above `line_gap_edge`: the dark between the lines about the zone
   belongs to its look. In the deep bed the share alone counts, at its inner edge as elsewhere
   (`deep_line_gap`). With a share of 0 no gap is crossed: so it is in the intermediate bed.
""", """too, unless its radius is above `line_gap_edge`: the dark between the lines about the zone
   belongs to its look. The deep bed has the same rule at its inner edge (`deep_line_gap_outside`,
   `deep_line_gap_edge`), so that the vessels along that edge do not close to a mesh; elsewhere
   the share alone counts there (`deep_line_gap`). With a share of 0 no gap is crossed: so it is
   in the intermediate bed.
"""),
# --- the ways
("""proportion between. So a strong gathering takes more of the bed than a weak one beside it. The
   slope of that cost, smoothed over 0.03 mm, is the direction in which the bed drains, and the
   lines stray from it a little, as those of the other beds do from theirs.
""", """proportion between. So a strong gathering takes more of the bed than a weak one beside it. A
   mm that leads round the fovea counts for less than one that leads straight towards it: for
   `downhill_around` of it, and for `downhill_around_edge` at the inner edge, going over from the
   one to the other as a bell of `downhill_around_edge_mm`. So near the dark middle the ways run
   far along its edge before they come to a crown. (With such a rule the plane is a cone about the
   fovea, on which the shortest way to a branch is a straight line where the cone is laid flat;
   `downhill_reach` is measured on it.) The slope of that cost, smoothed over 0.03 mm, is the
   direction in which the bed drains, and the lines stray from it by `deep_line_wander_deg`, as
   those of the other beds do from theirs.
"""),
("""eyes 11 and 12 did. A line runs where `downhill_from_mm2` of the bed or more drain through a
   cell, 64 cells with the defaults: it begins where so much has come together.
""", """eyes 11 and 12 did. A line runs where `downhill_from_mm2` of the bed or more drain through a
   cell, 64 cells with the defaults: it begins where so much has come together. At the inner edge
   `downhill_from_edge` times as much has to, and the less the farther outside it, as a bell of
   `downhill_from_edge_mm`; a line that has begun goes on to the end of its way, also where that
   comes nearer to the edge. So the vessels at the edge are few, long and far apart.
"""),
("""no vessel of the two beds is thinner than 3 um or wider than 12 (`deep_held_um`): in the fields of
""", """no vessel of the two beds is thinner than 6 um or wider than 12 (`deep_held_um`): in the fields of
"""),
# --- the feet
("""  from place to place (`deep_edge_rough`); neither a foot nor a landing lies inside of that, and
  crowns keep 0.01 mm more. The dark middle of the deep slab is wider than high in real eyes: 1.46
""", """  from place to place (`deep_edge_rough`). No foot and no landing lies nearer to that than
  `deep_points_from_edge_mm`, and no branch of a crown nearer than `deep_crowns_from_edge_mm`: what
  runs along the dark middle are lines. That middle is wider than high in real eyes: 1.46
"""),
("""how far upstream of a line of the deep bed the ways begin that make it one (0.75 mm with the
defaults); a `side_tree_pull_um` of more than 0.75 of `side_tree_pull_mm`, with
""", """how far upstream of a line of the deep bed the ways begin that make it one (1.43 mm with the
defaults, by what a line needs at the inner edge); a `side_tree_pull_um` of more than 0.75 of `side_tree_pull_mm`, with
"""),
]
