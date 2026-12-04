# Round 2 of the capillary beds: what the anatomy judge measured

3 December 2026. Designs: **lobules**, **sprouts**, **fitted** (round 2) and round 1's **units** for the same
eyes, all measured by one code that is none of the designers'. Networks: eight eyes (seeds 6001 to 6008) at
3 mm, eye 6001 at 6 mm, and fields the judge built to test the rules. There is no composite score in this
report and none should be made from it; every quantity stands by itself, the real or target value beside it.
No rater took part, and nothing here was measured on a real picture.

## 0. In short

**The rules a pattern must keep** (section 3).

- *sprouts* is the same tissue in every field I built: no piece of any bed, no lumen and no label differs in
  the field proper of ten eyes, whether the second field has the same centre, another centre or an odd one;
  its margin is the same too. It builds 1.0 mm round what it saves and by measurement needs 0.78 mm.
- *fitted*: its own beds are the same in the field proper in the same tests (round 1's nerve fibre bed,
  which it keeps, is not). What it saves is not the same in every field: about 1 % of the pieces in its
  margin differ, because it builds 0.3 mm beyond what it saves and its rules reach at least 0.57 mm. One
  constant mends that.
- *lobules* is not a function of the tissue. It passes the test its designer ran (3 mm inside 6 mm with one
  centre), but in four of eight eyes a vessel inside the field proper is another vessel when the field has
  another centre, at least 1.3 mm from where the built boxes differ (1.7 and 2.3 mm in the two places I looked
  at). The cause is rules that take pathways and strands in order; they have no reach to state.
- All three give the same bytes from two fresh processes, use no generator with state of their own, read
  nothing from the engine's generator, stay under 1.3 GB at 6 mm and take 6 to 17 s for a 3 mm field.
- No generator leans on a test part in a way that I could show to matter. Fitted read regions 1 to 30 only.
  Lobules and sprouts looked at test regions early and say so; one reservation for each is in section 3.

**Wiring** (table, part E).

- No design leaves a blind end.
- *lobules*: two vessels of one bed cross at one depth without a junction 769 times per 3 mm field, one for
  every eight junctions (fitted 297, units 231, sprouts 6.5); 13 tips of drawn twigs per field have nothing
  at the tip.
- *sprouts*: 36 vessels per field (11 to 83; 107 in an eye its designer never built) lie on no way from an
  artery to a vein, among them parts of the bed that touch only veins; the superficial bed holds together for
  0.69 of its length (at least 0.95 is asked).
- *fitted*: next to no vessel without a way (it removes them), but its superficial bed is in pieces (0.55),
  it has 297 crossings per field, three in four of them in the intermediate bed, and 8 twig tips per field
  with nothing at the tip.

**Anatomy against the targets** (table, parts A to D).

- Within tolerance in all three: capillary length per area at 2 mm nasal in each bed (to the digit what the
  designers report), the length of a capillary between junctions, the number of collecting venules and their
  lumen, the area of the zone (units' outline in all). Capillary lumens sit at the upper edge (6.5 to 7.2 um
  by bed against 6.5 ± 0.4). Junctions of four or more: 0.02 (lobules), 0.04 (sprouts), 0.11 (fitted; at most
  0.10 is asked).
- Loops at 2 mm nasal, wall to wall, on a raster that loses none at the edge of the window: superficial 3,721
  (lobules), 3,559 (sprouts) and 2,570 um2 (fitted) against 3,954 ± 25 %; intermediate 8,313 / 8,001 / 7,352
  against 5,424; deep 8,462 / 9,868 / 5,995 against 6,867. By round 1's rule, on which the designers
  calibrated, lobules and sprouts lie inside or at the edge of the tolerance and fitted's superficial loop
  (1,739) far below it.
- The capillary-free zone beside arteries is too narrow in all three by the specification's measure (8 to 13,
  10 to 14 and 16 to 23 um a side against 36 to 39). Lobules' is empty and fenced by a line of capillaries;
  sprouts' leaks (0.15 to 0.18 of the plateau within 20 um, at most 0.10 asked); fitted's is empty and the
  widest, but fitted has the same lane beside veins and twigs, where there should be none.
- At the fovea the zone of the graph is 14 % larger than the declared outline in lobules (40 % for the
  smallest zone), 4 % larger in sprouts, 1 % smaller in fitted; vessels lie 11 um (sprouts) and 16 um (fitted)
  inside the declared outline; every ring is closed (lobules' when the vessels within 30 um of the zone are
  counted; at its very wall in 4 of 8 eyes). Behind the ring lobules has spokes, sprouts a band that
  runs round, fitted a row of cells; fitted's edge is too full (0.95 of the plateau in the first 200 um
  against 0.78 ± 0.08).
- Deep bed: capillaries turn towards the collecting venule in all three and nowhere like a star (cos^2 to its
  direction: lobules 0.69 at the foot and 0.62 at 250 um, sprouts 0.57 and 0.61, fitted 0.72 and 0.54; a star
  has 1, no order 0.5).
- Superficial bed: vessels that run on through junctions are long in lobules (228 um; half of the length in
  ones over 200 um), shorter in sprouts (181 um; a third) and short in fitted (100 um; a twentieth). Only
  sprouts gives its capillaries the direction from the nearest artery to the nearest vein (cos^2 0.63; the
  others 0.50). Neighbours run side by side weakly in sprouts and fitted (0.09) and not in lobules.

**Flow** (table, part F; the judge's solve of eye 6001 by the specification's solver and boundary
conditions). Every network could be solved. None is even: SD over mean of the speed per vessel is
0.9 to 1.4 by bed in all three against at most 0.90 to 0.95, and 7 to 13 % of the capillary length is nearly at
rest against at most 6 %. Mean red-cell speed in the ring is 1.08 (lobules), 0.94 (sprouts) and 0.71 mm/s
(fitted) against 1.0 to 1.6 published. With every vessel the same width the spread stays (1.3 to 1.4), so it
is not the lumens. Round 2 asked no flow of the designs; the rows are there so that the next step knows
what it starts from.

**The intermediate bed** (section 6). In every design it is as dense as published and drained by the venules
published, and like the published one it has no order round the venules of the deep bed. That, not a fault of
the designs, is why a slab of both beds shows the fans at half strength. What the designs do not have is its
third dimension: published as the bed with the most vessels out of the plane and the fewest closed loops in
it, it is in all three a flat closed net.

**What decides.** No row decides, and I add nothing up. What cannot be mended by changing a number is
this. Lobules' two large faults, that a place is not the same in every field and that its capillaries run
through each other, both come from laying strands and landings in order without testing what they meet: the
core of that generator. Sprouts' two, vessels without a way and a superficial bed in compartments, come from
growth that stops at barriers; a further rule of regression and ways across the drawn vessels would mend them
without touching how the bed grows. Fitted's, the lanes beside veins and twigs with too fine a mesh between
them and a bed in compartments, come from making every drawn vessel a seam of the foam; its junctions without
a vessel that runs on come from the foam itself. Of the three, sprouts is the one whose pattern is a function
of the tissue as delivered, margin included; fitted is one in the field proper; lobules is not.
