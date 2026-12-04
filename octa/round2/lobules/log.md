# Running log: round 2, stance "lobules" (beds built from the units that histology and the raters describe)

Times are the machine's clock (UTC, 3 December 2026; the times of the first seven entries were corrected at 06:40 to the times of the files they made). Newest entry last. H = hypothesis, T = what was tried, R = what came out.

## 04:44 Start: what was read

- Specification sections 0, 2, 3, 6, 7, 10; units design and prototype (all model files); panel.md; engineering.md (units);
  plexuses_verified.md; the instrument prototype's README and Scene class; the inventory of real data.
- Looked at: two OCTAGON eyes (superficial and deep, 3 mm) whole and at 6 x enlargement
  (`work/look/octagon_a.png`, `octagon_zoom_deep.png`, `octagon_zoom_sup.png`), An 2020 Fig 5 (lectin histology of the
  three beds, 0.635 mm fields), the wiring sheet of round 1's units.

What the real pictures show, written down before building anything:

- **Deep slab (Topcon)**: bright stems 150 to 400 um long that branch once or twice and end in a bright dot; into each stem
  run combs of near-parallel capillaries 40 to 50 um apart and 100 to 250 um long, at 50 to 90 degrees to the stem; round
  the tip of a stem the capillaries converge as a fan. Between two combs the capillaries are continuous from one stem to the
  next. About 3 to 4 such stem systems per mm2. The cells are long (two to four times as long as wide) and their long sides
  are continuous smooth vessels; the short sides are cross-links that meet them as T or Y.
- **Deep bed (histology, An 2020 Fig 5C)**: curved capillaries that merge two by two at acute angles towards the deep venule
  (a drainage tree), with loops between neighbouring branches.
- **Superficial slab**: ladders. Between an arteriolar twig and the venular twig beside it run near-parallel rungs 40 to 50 um
  apart and 100 to 200 um long. Round the zone a chain of capillaries follows the outline; outside it one or two arcades
  parallel to the ring, joined to it by radial pieces. Dark margins beside the larger arterioles.
- **Intermediate bed (histology, Fig 5B)**: meandering capillaries, few loops closed in the plane, many ends that are vessels
  going up or down.
- Round 1's units draws all three as wobbly polygon meshes of even cells: every vessel is one cell edge long, so the eye
  reads polygons.

H1: the difference between a honeycomb and a real bed is that a real bed is made of long continuous strands that run from
an arteriolar structure to a venular structure (the way of the blood), with cross-links between neighbours as the second
thing. A generator that lays strands first and junctions second should read as ladders, combs and fans; one that lays
points or cells first reads as polygons whatever is done to the edges afterwards.

H2: the orientation comes for nothing from geometry: strands are the lines of steepest ascent of
phi = d_feed / (d_feed + d_drain), the relative distance to the nearest feeding and the nearest draining structure.
Between two parallel twigs that gives a ladder, round the tip of a venular stem a fan, round a point a star.
A star is what the raters named in growth, so the draining structures of the deep bed must be lines (stems with branches),
not points.

H3 (arithmetic before building): strands s apart with cross-links every L along them give 1/s + 1/L of length per area
and cells of (s - 8 um)(L - 8 um) from wall to wall. Deep bed: s 62, L 135 um -> 23.5 mm/mm2 and 6,860 um2 (targets 21.7,
6,867). Superficial: s 52, L 105 -> 28.7 and 4,270 (26.9, 3,954). Intermediate: s 56, L 120 -> 26.2 and 5,380 (23.6,
5,424). So cells twice as long as wide meet both targets within their tolerances; longer cells cannot (the length runs
over). Parallel capillaries 46 um apart alone already are 21.7 mm/mm2: the deep bed has room for few cross-links.

## 04:55 Baseline

- Eye 6001 grown on the pinned engine (9 s). The unchanged prototype units (copy in `units_ref/`) builds its 3 mm field
  in 3.9 s, 208,000 segments, 319 MB.

## 05:06 The generator: strands (`proto/strands.py`), first on synthetic structures

T: lattice of 12 um at absolute coordinates; chamfer distances (5, 7, 11) from feeding and draining structures by Dijkstra
(0.12 s for 250,000 nodes); phi = d_feed / (d_feed + d_drain); seeds where phi = 1/2 cuts a lattice edge, thinned to 0.75
spacings; each seed traced both ways along the gradient; strands that converge merged group by group in the order of their
hashes. Synthetic twigs round a zone (`work/look/syn1_sup.png`) and synthetic stems with arteriolar arms (`syn1_deep.png`).
R: between twigs side by side the strands are ladders, and the innermost strand of each pair of twigs hugs the zone: a ring
that nobody drew. Round short arms the strands are the circles of a dipole ("onion" arcs): wrong for the deep bed.
H4: the deep bed has no arteriolar structure in its plane (its blood comes down as capillaries from the intermediate bed),
so its strands must be ribs from stem to stem, seeded on the ridge between two stems and traced down both sides.
T: second kind of bed, "ridge" (`syn2_deep.png`, `syn3_deep.png`). R: combs along stems, fans round their ends.
Merging group by group was replaced by one rule that does not depend on order: a strand ends where the whole line of a
strand with a lower mark comes within the merge distance (`Bed.absorb`). Gaps get a strand of their own, three rounds.

## 05:22 In the eye (round of looking 1): `work/look/r1_*`, `r2_*`, `r3_6001_beside_triton.png`

T: field.py rewritten round the strands: superficial bed between the twigs of S pathways (and larger veins, 0.12 mm
"further away"), intermediate bed between the arms of hubs and drains, deep bed as ribs between the stems of collecting
venules (new: trunk, 1 to 3 further stems, side branches). First build of eye 6001: 10 s, 165,000 pieces, no island,
0.6 % of the length taken out as blind (ends of arms and stems that nothing joins).
R (lines): jagged capillaries. Cause found by measurement (`work/diag2.py`): waves of 45 um with 2.7 um amplitude turn a
line by 10 to 24 degrees per 8 um step (radius of curvature 19 um). The fine waviness of round 1 is what made its "wiggly
wires". Now: 1.5 um at 45 to 140 um, and a meander of 5 to 8 um at 120 to 400 um.
R (through the instrument, beside OCTAGON eye 0): superficial slab crowded with long straight lines (most of them the
bed of the nerve fibre layer of round 1, which this round does not touch); deep slab a web of straight thin lines with
V-shaped kinks on the ridges, too sparse (strands 70 um apart; real ribs 30 to 50 um), zone a sharp polygon.
What would give it away: "cracked glass", straight spokes, sparse, sharp zone.

## 05:29 Round of looking 2: `r4_6001_beside_triton.png`, `r4_6001_zoom.png`

T: swirl (the gradient turned by a smooth angle, SD 0.4 rad in the deep bed), ribs pass straight through their ridge
seed, strand spacing 44 / 50 / 48 um, fewer cross-links in the deep bed.
R: the deep slab reads as fans of curved parallel capillaries for the first time. But too curly (real ribs are straighter),
"fingerprint" regularity, stems hardly brighter than ribs, and the border of the deep zone is one bright line (a strand
that slides along the wall). Superficial slab: nested arcs round twig ends ("onion whorls"), smooth unbroken lines.

## 05:31 What the traced regions show (Giarratano, `work/look/giarratano_a.png`)

Looked at four of the 55 hand-traced regions (0.9 mm, 9.9 um/px). The superficial bed is made of long near-parallel
capillaries 30 to 50 um apart with short cross-links, cells two to five times as long as wide; they do NOT cross from twig
to twig at right angles: they leave a twig at 30 to 50 degrees, like the barbs of a feather, and run on in the direction
of the twigs (towards or away from the fovea). The ring is an irregular polygon with radial pieces outward and a stub
or two into the zone.
H5: a place further along a twig is "further away" for the blood (pressure falls along an arteriole and rises against
the flow of a venule). If a structure point counts kappa x (distance along the vessel) further than it is, the nearest
point by that measure lies back along the vessel and strands leave and join at acos(kappa) to it: barbs.
T: extras along twigs (0.6), arms (0.4) and stems (0.5); ridge seeds taken from the crests of the distance field itself
(with the extras the crest is no longer half way between two stems); arrival tested on the plain distance.
R (`r5_6001_beside_triton.png`): the deep bed is now feathers: stems with ribs that join at an angle. Kept.

## 05:36 Holes (round of looking 3): `r5_6001_lines_3.png`, `work/look/diag3_icp.png`

R: black patches without capillaries in the superficial and the intermediate bed.
Cause (drawn in `diag3_icp.png`): strands between feeding and draining structures exist only round the rarer kind (the
drains of the intermediate bed: "flowers" of strands round each); a bay with hubs only has no half-way surface, and a
strand seeded there runs to a far drain along one ridge and is merged with the others. Round 1 never had this because
its mesh was laid first and the ways second. A bed that "fills every gap" is what the raters asked for first.
H6: only the deep bed is organised round one kind of structure (lobules). The superficial and the intermediate bed are
weaves: strands of limited length (2 to 5 spacings each way) that follow a direction with no sense: the way of the blood
where a feeding and a draining structure lie within 0.25 mm of each other, the way to the nearest structure elsewhere,
plus a direction of its own that turns from place to place (weight 0.25 superficial, 0.8 intermediate: histology shows
the intermediate bed meandering without order), and along a wall the wall itself (the ring). A strand that ends in the
open is tied to its neighbour at an acute angle.
T: third kind of bed, "weave"; gap seeds from every node of a gap, not only its middle.
R: first try 36 s and 4.4 GB (pairs of candidates were searched within the largest radius of any; the fault the
engineering judge found in round 1's settle). Now every point searches its own radius: 17 s, 1.35 GB. Still too slow.
R (`r6_6001_lines_3.png`, `r6_6001_beside_triton.png`): no holes. Superficial slab: a dense irregular mesh to the edge
of the zone with a ring. Deep slab: lobules. Through the instrument beside OCTAGON eye 5 the deep slab is the first one
that I would not call a net at first sight; it is still too clean, its stems are trees where the real ones are seams,
and it is less dense than the real one.

## 05:45 Speed, and the judge's numbers for the first time

T: the candidate share adapted to the spacing, only live lines traced, the smooth fields worked out on every third
lattice node, one batched nearest-neighbour search per side for the ends. R: 3 mm field 11 s, 0.7 to 0.9 GB.
T: measured with the anatomy judge's code of round 1 (`proto/measure_graph.py` calls its netlib, m1 and m24) on a 4 mm
field of eye 6001 that holds the 1 mm window at 2 mm nasal. R: lengths 27.5 / 24.2 / 22.5 (targets 26.9 / 23.6 / 21.7),
loops 4,287 / 6,632 / 7,665 um2 (3,954 / 5,424 / 6,867), closedness 0.56 (0.85 with the drawn vessels) / 0.82 / 0.76
(target at least 0.85), length over chord 1.08 (at least 1.10), junctions of four 9.5 %, no blind end.
R: the intermediate bed reached inside the ring of the superficial bed (its zone 498 um against 578): a wall inside the
ring grown by 12 um. Zone circles then 577 / 608 / 712 um.
T: `work/faces.py` draws the closed and the open loops of a bed in the judge's window. R: the open ones are strips
between parallel ribs that run out of the window without a cross-link.

## 05:55 Note from the coordinator (file in this folder), read at 05:56

Real pictures do not show a closed mesh; the instrument copy shows every capillary; compare what survives a crude loss
or what a loss does not change; the tracings are an upper bound on loop size. What the raters named about order stands:
no direction, capillaries over the trunks, a ring drawn as one even loop with a second concentric ring, a deep net of
closed cells. Read the panel's sorted reasons (judging_instrument/panel.md, 4.1): honeycomb of one cell size; border of
the zone drawn as one unbroken line or two rings (real: ragged, broken, with spurs; deep: thins out without an edge);
"capillaries as loose hairs or long strands that cross without joining (units design)"; no capillary-free band.

## 06:00 to 06:30 Round of looking 4: walls, ring, edges (`work/look/r7_*`, `zone_6001.png`, `diag4_svp.png`, `r8_*`)

H7: capillaries lie over the trunks because the free zone of an artery was only a band in which a strand counts as
longer and dips under the vessel. T: the free zone of an artery of 15 um and more is a wall of the superficial bed
(price 0); a strand that meets it runs along it. R (judge's m6_free_zone on eye 6001): under the lumen of arteries of
20 um and more 0 to 1 % of the plateau (before: capillaries crossed), within 20 um of the wall 16 to 23 % (this eye's
zone is 21 um wide), then a rail of capillary at the border of the zone. In the drawing the black margin beside
arteries is there.
T: thin drawn vessels that the bed does not join as walls too. R: closedness with drawn vessels fell from 0.85 to 0.68
(a capillary beside a vessel that it never joins closes nothing) and length fell by 14 %. Undone. Instead: the pieces of
twigs of superficial units that were no structure (too near a structure of the other kind, 497 of 3,313 thin pieces in
the 4 mm field) end a strand that comes by and are joined; the twigs of units that do not feed the superficial bed
(1,344 pieces) are passed under as in round 1. This is what a rater can still name.
H8: the ring is "one even loop" because one strand slid round the whole zone, and "a second ring" because the
intermediate bed had its own strand along the same wall. T1: along 45 % of the outline strands end at the wall as loops.
R: bays of 100 um where the ends found no neighbour and were pruned; zone 1.56 times the declared outline. Dropped.
T2: (a) the wall of the superficial bed is the outline plus bays (22 um times a smooth field where it is positive,
waves of 100 to 300 um), (b) strands along a rim are at most 0.3 mm long each way, so the ring is made of several, each
with its own lumen, (c) along a rim a strand ends only where another really runs (30 um) and a stretch of rim further
than 70 um from every strand gets a strand, whatever the spacing of the bed, (d) a strand that slides along a rim is
drawn up to the wall (it was traced one to three lattice pitches away: the zone was 20 % larger than declared),
(e) the intermediate and the deep bed have no rim at all: a strand that reaches their inner edge ends there and goes on
into the bed above (to the nearest strand of the superficial or intermediate bed within 0.10 mm, label 4), because
towards the fovea the beds become one.
R: zone of the graph over the declared outline 1.10 to 1.13 (the bays), ring 90 % superficial, no vessel deeper than
0.4 um inside the outline (a guard in `courses` puts back points that a bow carries inside), band of 45 um outside the
outline 36 mm/mm2 (target 28 to 37), beds 1 and 2 in the first 200 um over the plateau 0.86 (0.78 +- 0.08), circles
558 / 601 / 639 um (515 / 522 / 740 +- 120). Before this the first try of the new density at the edge gave 0.99 and the
old one 0.69: the rise of the beds at the edge is now svp (0.2, 50 um), icp (0.3, 45), dcp (0.5, 35), the intermediate
bed begins 8 um and the deep bed 20 um of inner retina beyond the ring (round 1: 20 and 32).
H9: closedness is low because cross-links were thinned by the distance between their middles whatever strands they
join: a fan of ribs 40 um apart got one cross-link per 125 um across the whole fan. T: thinned twice: no two of any
strands closer than 0.55 spacings, no two between the same two strands closer than `link_gap` spacings; candidates
every 1.0 to 1.2 spacings. R: closedness 0.70 (0.86 with drawn vessels) / 0.75 / 0.86, loops 3,879 / 5,956 / 6,478.
The intermediate bed stays at 0.75: its loops are of very unequal size (mean 5,956, median 4,238) and the large ones
are cut by the border of the window.
T: where more than one vessel is attached to one point of a strand the later ones are moved along it, two points each
(`field._stagger`). R: junctions of four or more 1.7 % (before 9 to 10 %).
T: length over chord. Waves of 2.7 um at 100 to 250 um, a sway of 11 to 14 um at 90 to 300 um and cross-links that bow
by up to 26 % of their length give 1.09 (window) to 1.10 (field). Shorter waves gave the jagged lines of round 1 again
(seen at 4.5 um and 90 um). Left at that.
R (through the instrument with the crude loss, `work/look/r8_6001_beside_triton.png`, `r9_*`): the zone had a ring line
with an empty band round it and then the bed (the old density at the edge), and the deep zone a bright border line (a
rib from stem to stem along the edge). After (e) and the new rise both are gone: the superficial bed reaches a ragged
border; the deep bed thins out. The stems of the deep bed were bright thick stars: in the plane they are now venules of
12 to 7.5 um and only the foot has the lumen of the collecting venule (17.7 um). The loss is in `proto/see.py`.

## 06:35 Same place in two fields (`proto/same_place.py`)

T: eye 6001, the 3 mm field against the 6 mm field, piece by piece (two ends within 1 nm). R1: 79 of 109,501 pieces of
the smaller field had no partner, all of them cross-links, up to 1 mm inside the field. Cause: the second thinning of
cross-links puts the links of every pair of strands in a place of its own by adding 4 mm times the number of the pair
to x; the lattice is wider than 4 mm, so links of different pairs met. Now the shift is the width of the lattice plus
1 mm. R2: 0 of 92,892 pieces of the three beds, the vessels between them and the drawn vessels differ, none has another
lumen or label, ends agree to 5e-14 mm. One capillary of the bed of the nerve fibre layer (round 1's code, not
replaced here) differs: 8 of 16,642 pieces.
T: how much tissue round the field proper is needed. R: 1.3 mm (margin 0.4 + halo 0.9): none differs; 0.9 or 0.7 mm:
one deep vessel within 100 um of the edge; 0.5 mm: 0.4 % of the pieces, some 300 um inside. Stated reach: 1.3 mm.
Cost: 3 mm field 9.4 to 9.8 s and 0.49 GB; 6 mm field 21 to 22 s and 0.84 GB (one process, one thread).

## 06:44 to 06:59 Eight eyes: the calibration on one eye was wrong; last changes before the networks

T: the networks of the eyes 6001 to 6008 built (3 mm at the fovea, 4 mm at (0.5, 0) for the window at 2 mm nasal) and
measured with the judge's code. R: mean length per area over the eight eyes 23.0 / 23.0 / 20.2 mm/mm2 against 26.9 /
23.6 / 21.7; loops 5,680 / 7,330 / 8,640 um2. Eye 6001, on which everything had been set, has the density trait 1.16
(the mean of the eight is 1.00) and the narrowest free zone but one (21 um; the others 22 to 37 um). A design set on
one eye is set on its traits. Spacing of strands now 51 / 62.5 / 67 um (was 60 / 63 / 72), cross-links of the
intermediate bed 1.15 spacings apart between the same strands (1.3). All networks built again.
R: the superficial bed is the one that an eye's free zone costs length: the zone is a wall, and its area counts in the
window (eye 6006, zone 32 um: 19.1 mm/mm2 before the recalibration).
T: the smooth fields of the new pattern (density patches, sway, swirl, own direction, bays, waviness) came from
`tissue.Noise` of round 1, which draws its 24 waves from a NumPy generator seeded with the eye and a stream: the same
in every field, but a generator with state. Now `strands.Waves`: lengths, directions and phases are hashes of the eye,
the stream, the component and the number of the wave.
T: what is taken out, counted within the field proper and by kind (before: over the whole region that is built,
where vessels end at the border). R (eye 6001, 3 mm): capillaries of the three beds 0.35 mm of 877 mm kept (0.04 %);
ends of arms and stems beyond their last junction 13.1 mm (1.5 %), which are cut back.
R: the role "terminal ring" was given to every superficial piece within 31 um of any wall, also at the free zone of
an artery; now only at the wall of the zone (301 pieces, 3 mm of ring, in eye 6001). The pieces of beds 2 and 3 at a
wall are plain capillaries (role 10 is no longer used).

## 07:04 to 07:20 The numbers of eight eyes, and round of looking 6 (the sheets of four eyes)

R (eight eyes, spacing 51 / 62.5 / 67 um): length 26.7 +- 3.3 / 23.1 +- 2.2 / 21.9 +- 1.7 mm/mm2 (26.9 / 23.6 / 21.7);
loops 4,180 / 7,020 / 7,300 um2 (3,954 / 5,424 / 6,867); closedness 0.78 (with drawn vessels) / 0.85 / 0.81; zone
circles 525 / 625 / 647 um; no blind end; junctions of four 1.7 %. Same place in two fields: 0 of 101,428 pieces of the
three beds and of the vessels between them differ; 12 of 16,762 of the bed of the nerve fibre layer (round 1) do.
R (deep slabs as pictures, `measure_deep.py`, 36 real, 8 mine, 4 of units): bright runs per mm real 8.7, mine 8.3
(7.5 after the loss), units 7.6 (7.0); density over tiles (SD over mean) real 0.108, mine 0.108 (0.129), units 0.136
(0.154); direction over 50 um real 0.27, mine 0.28 (0.29), units 0.27 (0.30). These measures hardly tell a net from
lobules at 9.4 um per pixel: all three are close. The loss takes more of what runs along the fast axis and leaves
0.93 rows per column of bright runs where real pictures have 1.01: that part of the crude loss is not in Topcon exports.
R (tracings, `measure_trace.py`): by one skeleton rule the tracings hold 28.5 mm/mm2, my drawing of drawn vessels,
nerve fibre bed and superficial bed 27.9 with every capillary and 20.3 after the loss: the tracings hold about what
those two beds hold, the crude loss is too much for them. Loop elongation (median) real 1.99, mine 1.95, units 1.87;
share of loops more than twice as long as wide 0.47 / 0.47 / 0.41; loops parallel 0.30 / 0.24 / 0.20; length over
chord 1.14 / 1.09 / 1.13 (units' wiggles are nearer here); loops half the size of the traced ones in both designs.
R (looking, `work/look/r9b_*`): beside OCTAGON eye 11 the real superficial slab shows rows of parallel capillaries
between arteriole and venule; mine is a crowded tangle of three beds. The superficial bed alone, after the
recalibration to 51 um with a cross-link every 1.2 spacings, had become a mesh of nearly round polygons, and every
artery was outlined by a capillary at one distance on both sides (tram lines).
T: the same length with other proportions: strands 44 um apart, cross-links between the same two strands 1.9 spacings
apart; the width of the free zone uneven along the artery (SD 35 %, the field of the bays).
R (`work/look/r10_6001_svp.png`): bundles of near-parallel capillaries between arteriole and venule, meshes two to
three times as long as wide; the borders of the free zones no longer parallel to the artery.
R (first three eyes of the build with 44 um): superficial length 34.5 / 31.1 / 31.1 against 30.7 / 27.0 / 29.6 with
51 um, loops 2,660 to 3,610 um2: eleven per cent more length than before, not four per cent less as reckoned (the
strands carry more of the length than the cross-links). Stopped; spacing 48 um; all networks built again (fourth
time). The numbers of the table are of this last build.

## 07:28 to 08:02 The last two builds, the final numbers, the last look

T: free zone uneven in both directions (0.4 to 1.8 of the trait). R: superficial capillaries within 20 um of the wall
of arteries of 20 um and more rose from 0.004 to 0.19 of the plateau. Now the zone is never narrower than the trait
(1 to 1.8 times): 0.002. All networks built a fifth time; everything below is of that build.
R (eight eyes, judge's code): length 26.8 +- 3.6 / 23.1 +- 2.2 / 21.9 +- 1.7 mm/mm2 (26.9 / 23.6 / 21.7); loops
4,073 / 7,017 / 7,303 um2 (3,954 / 5,424 / 6,867): the intermediate bed is 29 % over, with a spread between eyes of
1,400; closedness 0.77 (superficial with drawn vessels) / 0.85 / 0.81 against at least 0.85; lumen 6.8 +- 0.4 um, SD
0.90; junctions of four 1.7 %; length over chord 1.097; band of 45 um 36.8; first 200 um over plateau 0.83; zone
over declared outline 1.14; circles 527 / 625 / 647 um; collecting venules 4.1 per mm2 with 18.2 um.
Round 1's units, eye 6001, same code: 23.3 / 23.8 / 22.2; 3,546 / 6,167 / 6,731; 0.76 / 0.83 / 0.84; junctions of
four 53 %; length over chord 1.119; deepest vessel inside the outline 9.4 um.
R (same place): 0 of 102,011 pieces differ; of the nerve fibre bed of round 1 39 of 16,742. Reach test: 1.3 mm of
tissue round the field: none; 0.9 and 0.7 mm: 29 pieces (16 deep, 13 between beds); 0.5 mm: 201.
R (cost): 3 mm fields 8.7 to 10.1 s, 0.47 to 0.51 GB; 6 mm 21.6 s, 0.84 GB.
R (tracings, final): elongation of loops 2.00 (real 1.99, units 1.87); loops parallel 0.24 (0.30; 0.20); share of
junctions with two pieces straight on 0.77 (0.87; 0.89): my strands join at an angle more often than traced vessels
do; density over tiles 0.12 (0.07; units 0.12).
R (last look, `sheets/`): in the sheet of rounds the deep slab of looks 3a and 3b reads as lobules more strongly than
the one delivered: it had ribs 48 um apart with few cross-links (closedness 0.76, loops over target, length over
target). The cross-links that closedness and loop area ask for close the fans into elongated cells. With the lengths
of the targets a mesh of rectangles cannot have loops below about 7,300 um2 wall to wall in the deep bed (square
cells), so the two targets together ask for nearly round cells, and fans cost one of them. Left with the targets;
which capillaries a device loses will decide whether the fans show, and `link_gap` of the deep bed is the parameter.
What a rater would still name is section 8 of design.md.

## 08:05 to 08:18 Two notes from the coordinator (07:30 and 07:40, read at 08:05), and what they changed

Note of 07:30: for OCTAGON a slab pair fits when beds 0 and 1 are above and beds 2 and 3 below (for AROMA the deep
bed alone below); motion lines are a known tell and should be left out of pictures on which patterns are compared.
T: `see.py` cuts so (Triton preset: intermediate bed into the deep slab) and renders with the strength "motion" 0;
the sheets of four eyes and `measure_deep.py` done again. The sheet of rounds keeps the old cut for all its stages.
R: with beds 2 and 3 in one slab the deep slab is a dense net of short strokes in every direction; the fans of the
deep bed cannot be seen under the intermediate weave. Direction over 50 um 0.20 (0.24 after the loss) against 0.27
in the 36 real slabs, skeleton junctions 66 per mm2 against 47; units 0.20 (0.25) and 63. With the deep bed alone
the same measure had been 0.28. This is now the first thing a rater would name.
H10: the intermediate bed hides the fans because its strands follow a direction of their own (weight 0.8).
T: eye 6003 with the own direction at 0.2 and the way to the nearest structure at 1.0 (`work/look/r12_icp_variant.png`).
R: direction over 50 um 0.199 against 0.201 (0.230 against 0.234 after the loss): no gain. The intermediate bed is
built round its own vessels (arms at descending arterioles and ascending venules), which stand elsewhere than the
stems of the deep bed; two beds with two sets of centres give a net when they are seen together. Not adopted. What
would have to change is the unit: one lobule through both beds. Not done in this round.
Not done either: a look through the nearer chain of the instrument specification (e6): it reads the judge's cached
tables, and adapting it was more than the one round of looking allowed for it.
Note of 07:40: Giarratano regions 31 to 55 are the test part of the project and must not shape the simulator.
What I had done: at 05:31 looked at regions 1, 12, 23 and 37 (37 is test part); at 07:12 measured all 55 regions for
the comparison table (`measure_trace.py` listed the folder); its sheet showed regions 1, 12, 23, 37 and 45.
No parameter was fitted to a tracing: the shares along a twig, the length of a strand of the weave and the weights
of its direction were set by eye at 05:31; the choice of the elongated superficial mesh at 07:20 was made on OCTAGON
pictures and on the wording of the stance, after the tracing numbers had been printed but not from them.
T: `measure_trace.py` now takes the regions from octa/eval/splits.json (training and validation part, 1 to 30) and
cannot read the others; measured again; the sheet shows regions 1, 7, 12, 18, 23; `work/look/giarratano_a.png`
remade with regions 1, 12, 23, 28 and looked at again: capillaries in near-parallel rows 30 to 50 um apart that
leave a vessel obliquely (region 23), radial pieces at the zone (regions 1, 28): the same reading, no number changed.
R (24 regions beside the fovea): skeleton 28.3 mm/mm2 (mine 27.7), elongation of loops 1.99 (2.00; units 1.87),
loops parallel 0.31 (0.23; 0.20), length over chord 1.14 (1.10; 1.13), two pieces straight on 0.86 (0.77; 0.87),
density over tiles 0.07 (0.12; 0.12). The earlier numbers on all 55 regions are in the entry of 07:04 and are not
used in design.md or measured.json.
