E = [
    ('''### 12.15 Side trees, crowns and beds in lines (`side_trees.py`, `crowns.py`, `drains.py`, `lines.py`)
''', '''### 12.15 Side trees, crowns and beds in lines (`side_trees.py`, `crowns.py`, `drains.py`, `downhill.py`, `lines.py`)
'''),
    ('''but on no wide artery. Those of the deep bed stand about its **crowns**, small venule trees that
gather at the feet of the collecting venules. The bed of the nerve fibre layer is that of every
field (12.10). The default of the parameter is 0, and a field without side trees is what 12.1 to
12.14 say that it is: the modules of this section change no byte of it. Two things of the package
set it to 1 where nobody says otherwise: `octa_dataset`, for the eyes that it grows (13.8), and
the shipped model specification, for the fields that a user adds to its list (section 7).
`vnv_capillary_report` builds its fields without them.

The four modules know nothing of the retina. They take plain arrays and functions of the place,
and return plain arrays. `side_trees.py` and `crowns.py` import `tissue` and `doors` alone,
`drains.py` `doors`, `lines.py` `tissue`, `beds` and `doors`, and of the package `capillaries.py`
alone imports the four, which tests hold. The numbers of their rules, 79 in `side_trees.Rule`, 23
in `crowns.Rule`, 3 in `drains.Rule` and 71 in `lines.Rule`, are parameters of the beds, and this
section names them as such: what each is stands in 12.5 for the ones that a user is most likely to
change, and for all of them in `bed_params.py`.''', '''but on no wide artery. Those of the deep bed join one another, as small streams do, on their way
to its **crowns**, small venule trees that gather at the feet of the collecting venules. The bed
of the nerve fibre layer is that of every field (12.10). The default of the parameter is 0, and a
field without side trees is what 12.1 to 12.14 say that it is: the modules of this section change
no byte of it. Two things of the package set it to 1 where nobody says otherwise: `octa_dataset`,
for the eyes that it grows (13.8), and the shipped model specification, for the fields that a user
adds to its list (section 7). `vnv_capillary_report` builds its fields without them.

The five modules know nothing of the retina. They take plain arrays and functions of the place,
and return plain arrays. `side_trees.py` and `crowns.py` import `tissue` and `doors` alone,
`drains.py` and `downhill.py` `doors`, `lines.py` `tissue`, `beds`, `downhill` and `doors`, and of
the rest of the package `capillaries.py` alone imports the five, which tests hold. The numbers of
their rules, 79 in `side_trees.Rule`, 23 in `crowns.Rule`, 3 in `drains.Rule`, 6 in
`downhill.Rule` and 71 in `lines.Rule`, are parameters of the beds, and this section names them as
such: what each is stands in 12.5 for the ones that a user is most likely to change, and for all
of them in `bed_params.py`.'''),
    ('''   Every fourth of its nodes sends an arm to one of its sides, and its end sends three. So a part
   of a crown leaves the foot along one way, as the twigs of a small tree do: the trunk and what
   stands on it are 42 % of the length of a crown in the median of 400 crowns grown alone (31 to
   53 % between the 10th and the 90th percentile). The rest leaves along the arms of the next
   step, of which some ten leave the foot.
''', '''   Every fourth of its nodes sends an arm to one of its sides, and its end sends three. So the
   most of a crown leaves the foot along one way, as the twigs of a small tree do: the trunk and
   what stands on it are 71 % of the length of a crown in the median of 400 crowns grown alone (55
   to 82 % between the 10th and the 90th percentile). The rest leaves along the arms of the next
   step, of which two leave the foot in the median. All branches of such a crown together are 2.9
   mm long in the median, and 1.1 to 4.5 mm between the same percentiles.
'''),
    ('''that the eye has there. It grows the crowns of feet outside the box as well, as far away as a line
that it saves can take its direction from them; they are no vessels of the field (12.11).
''', '''that the eye has there. It grows the crowns of feet outside the box as well, as far away as a line
that it saves can take its way from them; they are no vessels of the field (12.11).
'''),
    ('''2. *Lines.* White noise on a lattice of `line_cell` is filtered at every place to the direction
   and to the distance that the lines have there, and the middle of a ridge of what comes out is a
   line. The distance is `line_amount` over the length that is asked for, uneven from place to
''', '''2. *Lines.* White noise on a lattice of `line_cell` is filtered at every place to the direction
   and to the distance that the lines have there, and the middle of a ridge of what comes out is a
   line. (In the deep bed most lines are found otherwise, below.) The distance is `line_amount`
   over the length that is asked for, uneven from place to
'''),
    ('''A number of the deep bed is the parameter `deep_line_*` of its name, and where there is none the
`line_*` of the superficial bed; one of the intermediate bed is `middle_line_*`, and else that of
the deep bed.

''', '''A number of the deep bed is the parameter `deep_line_*` of its name, and where there is none the
`line_*` of the superficial bed; one of the intermediate bed is `middle_line_*`, and else that of
the deep bed.

**How the deep bed drains** (`downhill.py`). Within `downhill_reach` of its crowns a line of the
deep bed is not the middle of a ridge but a way on which the bed drains. Fine vessels come from
afar, join one after another and reach a foot as a few, so that what gathers there looks like a
small tree of veins. The ridges of a noise know of no such place: they pass each other and cross
like the threads of a web, and so readers had seen them ([validation.md](validation.md), section
7.9).

1. *Downhill.* A place drains to the branch of a crown that costs it the least. A node of a branch
   costs the way to it and `downhill_road` times the way from there along the branches to the foot.
   One of a small crown costs more: by `downhill_weak` where the branches of the crown together are
   no longer than the first number of `downhill_weak_mm`, by nothing from the second on, and in
   proportion between. So a strong gathering takes more of the bed than a weak one beside it. The
   slope of that cost, smoothed over 0.03 mm, is the direction in which the bed drains, and the
   lines stray from it a little, as those of the other beds do from theirs.
2. *Along the inner edge.* No crown lies inside of the inner edge, so ways that begin beside it
   would stand on it side by side like the teeth of a comb. There the direction turns along the
   edge, to the side to which it leans already, within a bell of `downhill_edge_mm` where it leads
   away from the edge and of twice that where it leads towards it.
3. *Streams.* The noise is filtered along these directions as in step 2 above, everywhere by the
   same number, `deep_line_steer`. From every cell of the lattice, 5 um wide, a way goes on to one
   of the eight cells beside it: the highest of those that lie ahead, where one that is straight
   ahead counts as higher. So the ways keep to the ridges, two that meet are one from there on, and
   all end on a branch. A line runs where `downhill_from_mm2` of the bed or more drain through a
   cell, 64 cells with the defaults: it begins where so much has come together.

@@WAYS_SHARE@@ Farther from every crown, and everywhere with a `downhill_from_mm2` of 0, the lines
are the middles of ridges. What comes after is the same for both kinds: how lines are cut at a
vessel, joined, left out and given their lumens, and how the gaps between them are crossed. The
intermediate bed has no ways of this kind. In what order the capillaries of a retina join each
other was not measured for this rule, which is a device of the drawing, chosen by readers (below).

'''),
    ('''   strands of the next factor. The factor is the share over `deep_drain_unit` to the power
   `deep_drain_power`, held between the two numbers of `deep_drain_held`. So a crown is a small
   tree with a stem, and a line that others join on the way to a foot is wider than they are;
''', '''   strands of the next factor. The factor is the share over `deep_drain_unit` to the power
   `deep_drain_power`, held between the two numbers of `deep_drain_held`. So a crown is a small
   tree with a stem, and a line that others join on the way to a foot is wider than they are. These
   ways follow from the bed as it lies, and not from those by which its lines were laid;
'''),
    ('''no vessel of the two beds is thinner than 3 um or wider than 12 (`deep_held_um`): the factors
alone made some of them 0.7 and 40 um wide. In pictures of nine eyes nothing is to be seen of the
bounds. All four factors are devices of the drawing.''', '''no vessel of the two beds is thinner than 3 um or wider than 12 (`deep_held_um`): the factors
alone made some of them @@HELD_LEAST@@ and @@HELD_MOST@@ um wide. All four factors are devices of the drawing.'''),
    ('''([validation.md](validation.md), section 7.9); no lumen of a deep bed was measured for them. A
power of 0.10 is far below that of a tree whose radii go with the cube root of the flow (0.33): in
a first trial with 0.30 the trees stood out too much.
''', '''([validation.md](validation.md), section 7.9); no lumen of a deep bed was measured for them. A
power of 0.18 is below that of a tree whose radii go with the cube root of the flow (0.33). With
0.32, wider bounds and lines less like each other eight readers put the pictures of six eyes
behind those of the bed as it is in 32 of 48 orders.
'''),
    ('''  such a network is a collecting venule of the deep bed (role 6). About every foot grows its
  crown, and the lines stand on the crowns. A piece of a crown is a venule of the bed (role 3) and
''', '''  such a network is a collecting venule of the deep bed (role 6). About every foot grows its
  crown, and the lines run to the crowns and stand on them. A piece of a crown is a venule of the
  bed (role 3) and
'''),
    ('''from as far as which a branch can say where a vessel lies, one
below three times `line_lumen_along` or `deep_line_lumen_along`, from as far along a line as
which its lumen can follow; a `side_tree_pull_um` of more than 0.75 of `side_tree_pull_mm`, with
''', '''from as far as which a branch can say where a vessel lies, one
below three times `line_lumen_along` or `deep_line_lumen_along`, from as far along a line as
which its lumen can follow, one below 1.3 mm where `deep_drain_power` is above 0, and one below
how far upstream of a line of the deep bed the ways begin that make it one (0.75 mm with the
defaults); a `side_tree_pull_um` of more than 0.75 of `side_tree_pull_mm`, with
'''),
    ('''mm; and a number of the drawn vessels, of the trees, of the crowns, of the lines of a bed
and of their lumens, of the depth and the edge of the deeper beds or of the ring with which
''', '''mm; and a number of the drawn vessels, of the trees, of the crowns, of the lines of a bed
and of their lumens, of the ways of the deep bed, of the depth and the edge of the deeper beds or
of the ring with which
'''),
    ('''the model among published ones is in `docs/validation.md`, section 7.9.

The numbers of the bends at which branches leave''', '''the model among published ones is in `docs/validation.md`, section 7.9.

That the lines of the deep bed are ways, the numbers of these ways, and those of the crowns, of
the directions and of what drains through a vessel as they are now came last of all, by readers
alone: nine comparisons of two versions each, of the same six eyes, by eight new readers each
time, who said for every eye which of the two is nearer to the four published pictures beside
them. The first form of the ways came before the bed without them in 46 of 48 orders. The version
that is in the package came before each of seven others, with 29 to 43 of 48 (`docs/validation.md`,
section 7.9, has every one). The readers were AI vision models. No count of a picture was a target
of that search.

The numbers of the bends at which branches leave'''),
]
