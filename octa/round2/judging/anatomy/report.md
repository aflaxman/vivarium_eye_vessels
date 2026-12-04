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

## 1. What was measured, on what, and how

**Networks.** One code was applied to every network; a network is a prefix in the exchange format.

| | 3 mm at the fovea, eyes 6001 to 6008 | 6 mm, eye 6001 | window at 2 mm nasal, eight eyes | eyes no designer built (6101 to 6104) | rules |
|---|---|---|---|---|---|
| lobules, sprouts, fitted | the delivered networks | the delivered network | 4 mm fields at (0.5, 0), built by the judge with an unchanged copy of the prototype | 3 mm fields of 6101 to 6104, 6 mm fields of 6101 and 6102, built by the judge | the 3 mm field of eye 6001 built twice in fresh processes (PYTHONHASHSEED 0 and 4242); built with less tissue round it; a 3 mm field about (0.137, -0.291) |
| round 1 units | built by the judge with `design/units/proto` (unchanged copy, margin 0.6 as in its own script) | built by the judge | the same | the same | the same |

The designers' folders were not written to: the judge ran copies (`build/<design>/proto`, checked against the
delivered files by md5 before and after). Every delivered 3 mm and 6 mm network of eye 6001 that the judge
built again came out byte for byte the same (node table, segment table, layer file), so what is measured is
what the prototypes make.

**Code.** Round 1's judge library (`design/judging/anatomy_code`, copied) with new measures in
`code/r2graph.py` (vessels between junctions, junctions and their angles, vessels followed straight through
junctions), `code/r2fields.py` (density in windows, rings and tiles, loops on a raster with a pad so that no
loop is lost at the edge of a window, directions, rows), `code/r2zone.py` (zone, ring, bands), `code/r2deep.py`
(collecting venules, lobules, the intermediate bed against the deep bed), `code/r2wiring.py` (ends, islands,
ways from artery to vein, crossings), `code/r2free.py` (capillary-free zone), `code/flow_solve.py`,
`code/same_tissue.py`. Self-tests on synthetic networks with known answers (`code/selftest_r2.py`,
`code/selftest_flow.py`) pass. No measuring script of a designer was used. On units the code gives what round
1's judge found on other eyes (junctions per mm2 and share of four or more: 502 and 0.50 here, 458 and 0.52
there).

**Definitions.** Capillary: a vessel that is not drawn (not of the node table) with a lumen under 10 um; "by
label" is kind 3. Junction: a node off the drawn vessels with three or more segments. Blind end: a node with
one segment farther than 25 um from the edge of what is saved. "On no way from an artery to a vein": a vessel
between junctions that lies on no simple path from a drawn artery to a drawn vein (biconnected components with
one source and one sink; ends cut by the edge count as open to both, so the count is a lower bound). Crossing
without a junction at one depth: two vessels that cross en face, share no node there, and whose centres are
nearer in depth than the sum of their radii. Collecting venule: a vein-labelled vessel of 10 um or more between
beds that touches the deep bed; feet nearer than 40 um are one. Parafoveal ring: 0.5 to 1.4 mm from the foveal
centre. Window at 2 mm nasal: 1 x 1 mm at (2, 0).

**Flow.** Solved by the judge for the 3 mm field of eye 6001 of each design with the specification's solver
(`design/growth/proto/hemo.py`: in vivo viscosity law, plasma 1.2 cP, haematocrit 0.36 in the beds) and its
boundary conditions (section 5.4): venous roots hold the pressure of the venous tree, every arterial root
receives the demand of the tissue nearest to it, drawn vessels are not in the solve. Two things in that are
this judge's reading and are tested in the table: which tissue is "nearest to a root" (the root nearest in the
plane, on a 20 um grid) and that every arterial root is a source of its own (case B lets the roots of one thin
arterial part share a pressure). Red-cell speed is flow over the lumen less a cell-free layer of 0.9 um.

**What is real and what is a target.** The second column gives a published measurement with its source, or the
target and tolerance of the specification (section 7) where the specification derived one. Nothing in this
report was measured by this judge on real pictures or tracings: the matched measurement of pictures is another
judge's task, and where a designer's tracing number is quoted it is marked as his. No ROSE file was opened.
No rater, human or model, took part in this report. There is no composite score, and no row is a verdict by
itself.

## 2. The table

How to read it. A cell is the mean ± SD over the eight eyes 6001 to 6008 (SD: spread between eyes) unless the
row says otherwise; three numbers with slashes are superficial / intermediate / deep bed. "Round 1 units" is
round 1's prototype built by this judge for the same eyes, measured by the same code. "Nearest" is a reading
aid as in round 1: the column (units included) whose numbers lie nearest to the target of the row, columns
within 2 points of it named with it, "-" where the row has no number to hold against; for the loop areas it
is said bed by bed, because a design can be inside the tolerance in one bed and far outside in another. No sum
over rows is made
and none should be: the rows are not of one weight, and several are of one construction that all designs share
(the outline of the zone, the drawn vessels, the plan of the units, the nerve fibre bed are units' in every
design). "n/a" is a quantity that could not be taken from that network; "not measured" a design that was not
run.

### A. The beds: length, lumen, loops

| Quantity | Target or real value (source) | Round 1 units | lobules | sprouts | fitted | Nearest |
|---|---|---|---|---|---|---|
| Capillary length per area at 2 mm nasal, superficial / intermediate / deep (mm/mm2; window of 1 x 1 mm at (2, 0); vessels not drawn with a lumen under 10 um, by bed label): the 6 mm field of eye 6001 *(one eye; eye 6001 is a dense eye, its density trait is 1.16, so it is not held against the target of the mean)* | 26.9 / 23.6 / 21.7, ± 12 % each for the mean of eight eyes (Chan 2012, area fraction over 8.3 um: a derived anchor; spec A1) | 23.3 / 23.8 / 22.2; nerve fibre bed 33.9 | 30.4 / 25.8 / 24.9; nerve fibre bed 34.4 | 31.4 / 26 / 25.2; nerve fibre bed 34.6 | 33.6 / 25.9 / 25.9; nerve fibre bed 34.6 | - |
| The same window in eight eyes (4 mm fields at (0.5, 0) built by the judge with the design's prototype), mean ± SD between eyes | 26.9 / 23.6 / 21.7 ± 12 % (as above); nerve fibre bed 21.0 | 22.8 ± 2.8 / 22.6 ± 1.5 / 20.9 ± 1.6; nerve fibre bed 24.8 ± 6.3 | 26.8 ± 3.6 / 23.1 ± 2.2 / 21.9 ± 1.7; nerve fibre bed 25.8 ± 6.4 | 27.4 ± 4.5 / 24.2 ± 2.1 / 22.5 ± 3.6; nerve fibre bed 25.1 ± 6.6 | 26.8 ± 5 / 23.8 ± 2.3 / 23.9 ± 3.9; nerve fibre bed 25.6 ± 6.4 | all in the target |
| The same by label of kind (kind 3) where it differs from the calibre rule, eight eyes | as above | 22.1 ± 2.7 / 20.1 ± 1.3 / 18.3 ± 1.5 | 26.8 ± 3.6 / 21.8 ± 1.8 / 20.7 ± 1.1 | 26.9 ± 4.2 / 22.3 ± 1.9 / 20.7 ± 3.3 | 27.5 ± 4.5 / 23.9 ± 2.1 / 24.8 ± 3.4 | - |
| Capillary length per area in the parafoveal ring 0.5 to 1.4 mm, superficial / intermediate / deep (3 mm fields, eight eyes) | no number of its own for the ring; Chan's values hold at 2 mm | 23.3 ± 1.3 / 23.1 ± 0.94 / 22.4 ± 1.2; all four beds 74.2 ± 4.2 | 26 ± 2.2 / 23.1 ± 2.5 / 22.8 ± 2.6; all four beds 77.5 ± 6.8 | 28.7 ± 2.3 / 25.3 ± 1.9 / 22.1 ± 2.8; all four beds 81.6 ± 6.9 | 26.1 ± 3.4 / 24.8 ± 2.2 / 22.5 ± 5; all four beds 78.9 ± 9.6 | - |
| Capillary length per area against distance from the foveal centre: rings 300-400 / 400-500 / 500-600 / 600-800 / 800-1000 / 1000-1200 / 1200-1400 um (mm/mm2, mean of eight eyes), superficial; intermediate; deep | flat from about 400 um outside the margin of the zone (device density in 200 um rings from the margin: 0.78, 0.95, 1.00, 1.00, 0.99, 0.99, 0.97 of the plateau, Rosen 2019; no fall between 1 and 2 mm in any slab, Lavia 2020) | 17.4 / 19.9 / 24.5 / 24.3 / 22.9 / 22.8 / 23; 13.2 / 19.7 / 21.9 / 24.2 / 23.1 / 23.1 / 22.9; 10.4 / 20.3 / 22.9 / 22.9 / 22.7 / 22.5 / 21.6 | 17.6 / 23.8 / 28.7 / 27.6 / 25.8 / 25.2 / 25.4; 7.58 / 16.7 / 22.1 / 22.4 / 23.4 / 23.2 / 23.3; 5.38 / 14.5 / 21.5 / 23 / 23 / 23.2 / 22.6 | 20.4 / 27.2 / 30.6 / 30.1 / 29 / 28.8 / 27.2; 5.66 / 15.5 / 23.5 / 25.6 / 25.6 / 25.5 / 25; 2.3 / 10.5 / 18 / 22.4 / 22 / 22.6 / 22.4 | 25.7 / 30.1 / 30.5 / 27.2 / 26.1 / 25.6 / 24.9; 9.09 / 18.1 / 24.3 / 25.2 / 25.5 / 24.5 / 24.6; 4.66 / 13.6 / 18.5 / 22.1 / 22.8 / 22.4 / 23.4 | - |
| Spread between eight eyes of that length (SD over mean): superficial, intermediate, deep; the sum of the beds *(the eight eyes share their traits between designs, so this row compares how strongly a pattern follows the density trait)* | 0.10 in vivo (Pinhas 2014, 16 eyes); 0.19 to 0.24 per network and 0.16 for the sum are upper bounds (Chan 2012, one field per eye); device density 0.06 / 0.09 / 0.14 (Lavia 2019) | 0.058, 0.041, 0.054; 0.056 | 0.085, 0.11, 0.12; 0.087 | 0.082, 0.075, 0.13; 0.084 | 0.13, 0.09, 0.22; 0.12 | fitted |
| Variation of length per area over tiles of 0.3 mm inside one field (SD over mean; tiles farther than 0.55 mm from the centre): superficial / intermediate / deep capillaries; the three beds together; a superficial slab (beds 0, 1 and drawn vessels) | no anatomical number in the verified tables (a tracing or a device shows what survives; the designers' 0.07 and 0.09 are of tracings by their own codes) | 0.21 ± 0.021 / 0.13 ± 0.011 / 0.18 ± 0.016; 0.11 ± 0.01; 0.23 ± 0.011 | 0.21 ± 0.033 / 0.17 ± 0.027 / 0.16 ± 0.034; 0.11 ± 0.016; 0.23 ± 0.011 | 0.24 ± 0.026 / 0.097 ± 0.016 / 0.15 ± 0.033; 0.1 ± 0.011; 0.21 ± 0.01 | 0.31 ± 0.037 / 0.096 ± 0.014 / 0.26 ± 0.069; 0.14 ± 0.022; 0.24 ± 0.021 | - |
| Lumen of the capillaries, length-weighted mean; SD within the ring (um; superficial / intermediate / deep, eight eyes) | 6.5 ± 0.4; SD 0.9 ± 0.3 (spec A5); 6.9 ± 0.9 in fixed tissue (An 2020); 4.3 to 7.3 in vivo by instrument | 6.48 ± 0.29 / 6.58 ± 0.3 / 6.45 ± 0.36; SD 1.3 / 1.4 / 1.4 | 6.79 ± 0.36 / 6.94 ± 0.33 / 6.92 ± 0.34; SD 0.87 / 1 / 0.99 | 6.53 ± 0.32 / 6.71 ± 0.3 / 6.71 ± 0.31; SD 0.98 / 1.1 / 1.1 | 7.19 ± 0.23 / 6.92 ± 0.32 / 7 ± 0.22; SD 1.2 / 1 / 1.1 | lobules and sprouts and fitted |
| Lumen along one vessel between junctions: share of vessels with one lumen throughout; SD within a vessel over SD between vessels (um) | a living capillary varies along its course (no number in the tables) | 0.86 ± 0.008; 0.36 / 1.4 | 0.95 ± 0.0049; 0.26 / 0.93 | 0.17 ± 0.014; 0.63 / 0.88 | 0.82 ± 0.014; 0.67 / 1 | - |
| What lies between capillary and drawn twig in calibre: share of the length that is not drawn with a lumen of 8 to 10 / 10 to 12 / 12 to 15 / 15 to 20 um; thinnest drawn vessels in the ring (mm/mm2 of 10 to 12 / 12 to 15 um) | a1 8.4 ± 0.8, a2 10.9 ± 1.6, v1 9.8 ± 0.9, v2 12.1 ± 1.4 um (An 2020): two orders between capillary and the third-order vessels of 18 um | 0.16 / 0.027 / 0.018 / 0.013; 1.9 / 1.6 | 0.13 / 0.024 / 0.0091 / 0.0088; 1.9 / 1.6 | 0.11 / 0.027 / 0.0086 / 0.012; 1.9 / 1.6 | 0.17 / 0.063 / 0.012 / 0.011; 1.9 / 1.6 | - |
| Loop area wall to wall at 2 mm nasal, mean (um2; superficial with the drawn vessels (in brackets the bed's own vessels alone) / intermediate / deep; padded raster, so that no loop is lost at the edge of the window; eight eyes) | 3,954 / 5,424 / 6,867 ± 25 % (Chan 2012: enclosed loops chosen by eye, 6 to 9 per specimen; spec A3) | 4,130 ± 418 (4,756 ± 714) / 8,175 ± 1,026 / 9,286 ± 1,537 | 3,721 ± 649 (4,759 ± 882) / 8,313 ± 1,398 / 8,462 ± 1,372 | 3,559 ± 797 (3,211 ± 618) / 8,001 ± 1,668 / 9,868 ± 3,105 | 2,570 ± 562 (1,856 ± 458) / 7,352 ± 1,559 / 5,995 ± 1,756 | superficial: units and lobules and sprouts; intermediate: fitted; deep: lobules and fitted |
| The same by round 1's rule, which the designers calibrated on (the window alone rasterised, so loops cut by its edge are lost; each bed's own vessels): superficial (in brackets with the drawn vessels) / intermediate / deep | as above | 4,024 ± 580 (3,390 ± 344) / 6,424 ± 791 / 7,036 ± 1,749 | 4,088 ± 607 (3,103 ± 384) / 7,007 ± 1,396 / 7,275 ± 1,320 | 2,846 ± 469 (2,888 ± 315) / 6,584 ± 1,260 / 7,677 ± 1,430 | 1,739 ± 329 (2,306 ± 483) / 7,184 ± 1,568 / 5,618 ± 1,676 | superficial: units and lobules; intermediate: units and sprouts; deep: all in the target |
| Slivers: enclosed loops under 100 um2 between centrelines per mm2 (a loop that no lumen leaves open), superficial with the drawn vessels / intermediate / deep | 0 (a mesh smaller than a capillary's own width is two vessels in one place) | 112 ± 26 / 62.1 ± 12 / 70.1 ± 17 | 164 ± 38 / 65.2 ± 23 / 40.5 ± 11 | 35.2 ± 20 / 8.25 ± 1.7 / 11.5 ± 7.5 | 31.1 ± 17 / 44.1 ± 9.3 / 10.4 ± 5.2 | - |
| Loop area wall to wall, median (um2; same loops) | not given by the source | 1,975 ± 255 / 4,347 ± 712 / 3,989 ± 963 | 2,216 ± 525 / 4,988 ± 934 / 6,141 ± 1,220 | 2,131 ± 365 / 5,130 ± 927 / 5,162 ± 974 | 1,754 ± 371 / 6,803 ± 1,532 / 4,650 ± 1,765 | - |
| Shape of the loops between centrelines: length over width, median; share longer than twice their width (bed's own vessels; superficial / intermediate / deep; eight eyes at 2 mm nasal) | no anatomical number in the verified tables; Chan's pictures show loops of mixed shape; (designers' tracing numbers: 1.99 to 2.17 and 0.46, by their own codes on what a device showed) | 1.79 ± 0.054 / 1.78 ± 0.077 / 1.82 ± 0.061; 0.35 / 0.35 / 0.39 | 2.01 ± 0.091 / 1.87 ± 0.11 / 2.07 ± 0.14; 0.51 / 0.44 / 0.52 | 2.21 ± 0.13 / 1.94 ± 0.074 / 2.45 ± 0.15; 0.6 / 0.47 / 0.7 | 1.88 ± 0.13 / 1.53 ± 0.047 / 2.27 ± 0.16; 0.43 / 0.17 / 0.63 | - |
| How closed a bed is: share of the window at 2 mm nasal inside enclosed loops, padded raster, no correction (superficial with the drawn vessels / superficial alone / intermediate / deep; eight eyes) | 1 (the source shows and measures closed loops; spec A4 asks at least 0.85 of round 1's number below) | 0.93 ± 0.098 / 0.69 ± 0.12 / 0.97 ± 0.032 / 0.97 ± 0.024 | 0.94 ± 0.086 / 0.71 ± 0.095 / 0.99 ± 0.0099 / 0.96 ± 0.1 | 0.88 ± 0.13 / 0.55 ± 0.13 / 0.96 ± 0.039 / 0.94 ± 0.061 | 0.93 ± 0.087 / 0.37 ± 0.13 / 1 ± 7.1e-06 / 0.99 ± 0.013 | units and lobules and fitted |
| Round 1's 'closedness' (window alone, share over 1 - 2 w): superficial with the drawn vessels / intermediate / deep | at least 0.85 (spec A4) | 0.75 ± 0.12 / 0.76 ± 0.1 / 0.74 ± 0.1 | 0.77 ± 0.11 / 0.85 ± 0.071 / 0.81 ± 0.087 | 0.67 ± 0.14 / 0.79 ± 0.12 / 0.74 ± 0.13 | 0.8 ± 0.088 / 0.94 ± 0.031 / 0.9 ± 0.044 | fitted |

### B. The course of a capillary, junctions, directions (parafoveal ring 0.5 to 1.4 mm, eight eyes)

| Quantity | Target or real value (source) | Round 1 units | lobules | sprouts | fitted | Nearest |
|---|---|---|---|---|---|---|
| Capillary between two junctions: length, mean (median), um; superficial / intermediate / deep | between 40 um (every projected loop closed by junctions) and 230 ± 128 um (Neriyanuri 2023: 46 segments chosen for tracking, an upper guide) | 84.1 ± 2.8 (75.6) / 80.2 ± 3.3 (72.6) / 79.7 ± 2.9 (71.9) | 56.7 ± 3.1 (52) / 67.2 ± 5.6 (61) / 71 ± 5.8 (65.5) | 65.6 ± 4.6 (56.7) / 66.4 ± 4.5 (56.2) / 75 ± 4.2 (61.9) | 46.8 ± 3.2 (37.2) / 60.1 ± 6.3 (53.7) / 65.3 ± 12 (52.6) | all in the target |
| How far it bends: length over chord in space, mean per vessel (round 1's number); farthest point from the chord over the chord, median | at least 1.10 (spec A7); 1.31 ± 0.40 on chosen segments (Neriyanuri 2023) | 1.11 ± 0.0049 / 1.12 ± 0.009 / 1.1 ± 0.009; 0.1 / 0.11 / 0.11 | 1.09 ± 0.0057 / 1.11 ± 0.0087 / 1.07 ± 0.0041; 0.092 / 0.11 / 0.095 | 1.19 ± 0.01 / 1.09 ± 0.0063 / 1.09 ± 0.012; 0.12 / 0.099 / 0.096 | 1.07 ± 0.0069 / 1.1 ± 0.018 / 1.04 ± 0.0088; 0.053 / 0.11 / 0.066 | units and lobules and sprouts |
| The vessel the eye follows: vessels joined where they run straight on through a junction (150 degrees or more). Length of the through vessel that a random place lies on, mean (um); share of the bed's length in through vessels longer than 200 um; their length over chord, median | no number; real slabs are described as long smooth rows (superficial) and stems with ribs (deep) | 233 ± 13; 0.52; 1.14 / 251 ± 11; 0.56; 1.1 / 263 ± 19; 0.55; 1.09 | 228 ± 15; 0.52; 1.14 / 276 ± 24; 0.56; 1.13 / 329 ± 15; 0.65; 1.1 | 181 ± 12; 0.34; 1.26 / 225 ± 18; 0.47; 1.12 / 263 ± 20; 0.56; 1.09 | 99.5 ± 8.3; 0.054; 1.09 / 162 ± 16; 0.25; 1.1 / 172 ± 23; 0.3; 1.04 | - |
| Junctions of four or more vessels, share of all junctions off the drawn vessels; by bed superficial / intermediate / deep; where labels meet | at most 0.10 (spec A6; capillary junctions are three-way in the sources) | 0.5 ± 0.017; 0.56 / 0.33 / 0.47; 0.71 | 0.02 ± 0.002; 0.00098 / 8.7e-05 / 0.00019; 0.16 | 0.037 ± 0.0041; 0 / 0 / 0.023; 0.23 | 0.11 ± 0.0068; 0.014 / 0 / 0.031; 0.53 | lobules and sprouts |
| The same at 2 mm nasal (window of 1 mm, eight eyes): share of junctions with four or more vessels; capillary between junctions, mean length (um) and length over chord, superficial / intermediate / deep | at most 0.10; 40 to 230 um; at least 1.10 (spec A6, A7) | 0.54 ± 0.024; 81.8 / 88.6 / 86.3; 1.1 / 1.11 / 1.1 | 0.013 ± 0.0041; 48.1 / 66.2 / 73; 1.08 / 1.09 / 1.07 | 0.041 ± 0.0053; 55.7 / 68.2 / 77; 1.14 / 1.09 / 1.08 | 0.11 ± 0.018; 42.2 / 63.1 / 60.2; 1.05 / 1.1 / 1.03 | lobules and sprouts |
| Junctions per mm2 of the ring (all beds together; superficial / intermediate / deep) | not measured | 502 ± 33; 131 / 138 / 131 | 807 ± 112; 295 / 210 / 208 | 819 ± 102; 290 / 232 / 183 | 989 ± 179; 364 / 224 / 222 | - |
| Angles at junctions of three: share with two branches straight on (150 degrees or more) / share like a Y (no angle above 150, none below 60) / smallest angle, median (degrees); all beds | no anatomical number (branching of arterioles of 20 to 100 um: 78 ± 18 degrees, Luo 2017); a honeycomb has 0 / 1 / 120 | 0.7 ± 0.01 / 0.14 ± 0.0085 / 55.6 ± 1.2 | 0.89 ± 0.0075 / 0.055 ± 0.0054 / 58.3 ± 0.68 | 0.79 ± 0.011 / 0.15 ± 0.0061 / 68.8 ± 0.47 | 0.56 ± 0.021 / 0.41 ± 0.025 / 84.2 ± 1.4 | - |
| Angle at which a vessel leaves a drawn artery under 15 um / a drawn vein under 15 um (to the axis, median, degrees); such vessels per mm2 (arteries / veins, all calibres) | side branches leave at about 78 degrees in larger vessels (Luo 2017); no number for capillaries | 50.7 ± 2.4 / 50.2 ± 2.6; 37 / 42 | 56.4 ± 3.2 / 61.6 ± 1.5; 33.7 / 42.7 | 66.5 ± 1.2 / 65.3 ± 2.5; 59.1 / 64.7 | 74 ± 2.4 / 76.8 ± 1.1; 62.8 / 91.7 | - |
| Direction to the radius from the foveal centre (cos^2, 0.5 without order) in the ring 0.5 to 1.4 mm: superficial / intermediate / deep | no number for the bed; Henle's fibres and the arcades give real beds a weak radial order near the fovea | 0.51 ± 0.0094 / 0.5 ± 0.0035 / 0.5 ± 0.0066 | 0.51 ± 0.0051 / 0.5 ± 0.005 / 0.49 ± 0.011 | 0.55 ± 0.012 / 0.46 ± 0.0058 / 0.48 ± 0.018 | 0.48 ± 0.0056 / 0.5 ± 0.0031 / 0.5 ± 0.014 | - |
| Direction of the superficial capillaries to the radius 30 to 300 um outside the edge of the zone (cos^2) | below 0.5: thin vessels run round the zone there (on the tracings of regions 1 to 30 the sprouts designer measured 0.30 and the fitted designer 0.39 to 0.46 in four bands, each with his own code on drawings; not repeated by the judge) | 0.51 ± 0.015 | 0.51 ± 0.018 | 0.58 ± 0.024 | 0.48 ± 0.021 | - |
| Direction to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces that lie between such a pair, both within 0.3 mm): superficial / intermediate / deep; superficial where the pair is 60 to 250 um apart | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number); the deeper beds are not ordered by the superficial vessels | 0.5 ± 0.0096 / 0.51 ± 0.0036 / 0.5 ± 0.0087; 0.5 ± 0.01 | 0.5 ± 0.0091 / 0.51 ± 0.0043 / 0.51 ± 0.0057; 0.5 ± 0.011 | 0.63 ± 0.0066 / 0.56 ± 0.0053 / 0.51 ± 0.008; 0.63 ± 0.0074 | 0.5 ± 0.0057 / 0.5 ± 0.0064 / 0.51 ± 0.0053; 0.5 ± 0.0055 | - |
| Superficial capillaries beside drawn arteries of 15 um and more: cos^2 to the axis of the artery within 30 um of the wall / 30 to 60 um / 60 to 120 um | 0.5 without order; above 0.5: a capillary runs along the artery (a 'tram line'), below: it stands across | 0.6 ± 0.017 / 0.65 ± 0.016 / 0.53 ± 0.0062 | 0.63 ± 0.15 / 0.73 ± 0.026 / 0.48 ± 0.012 | 0.63 ± 0.025 / 0.55 ± 0.023 / 0.5 ± 0.014 | 0.74 ± 0.08 / 0.6 ± 0.039 / 0.48 ± 0.01 | - |
| Rows: neighbours side by side 20 to 60 um apart, mean cos 2 (difference of directions) (1 parallel rows, 0 none): superficial / intermediate / deep | positive in the superficial bed ('parallel rows of capillaries between an arteriole and a venule'); no number | -0.08 ± 0.012 / -0.13 ± 0.0098 / -0.17 ± 0.019 | -0.0043 ± 0.02 / -0.068 ± 0.022 / -0.011 ± 0.044 | 0.087 ± 0.0099 / -0.018 ± 0.014 / 0.08 ± 0.024 | 0.092 ± 0.019 / -0.2 ± 0.037 / 0.11 ± 0.028 | - |
| Alignment in blocks of 300 um (0 none, 1 one direction), and its floor when whole vessels are turned at random: superficial / intermediate / deep | no anatomical number | 0.16 (floor 0.13) / 0.13 (floor 0.14) / 0.14 (floor 0.14) | 0.16 (floor 0.12) / 0.11 (floor 0.12) / 0.17 (floor 0.14) | 0.17 (floor 0.1) / 0.17 (floor 0.12) / 0.23 (floor 0.14) | 0.24 (floor 0.11) / 0.096 (floor 0.12) / 0.22 (floor 0.15) | - |

### C. The avascular zone and its ring (3 mm fields, eight eyes)

| Quantity | Target or real value (source) | Round 1 units | lobules | sprouts | fitted | Nearest |
|---|---|---|---|---|---|---|
| Area, all vessels projected (mm2) | 0.278 ± 0.101 (Linderman 2018, 350 eyes); eight eyes cannot test a distribution, and the outline is units' in every design | 0.279 ± 0.086 | 0.316 ± 0.091 | 0.293 ± 0.099 | 0.288 ± 0.09 | units and sprouts and fitted |
| Zone of the graph over the outline that the network declares (area ratio) | 1 (the declared outline is the label of the zone) | 0.998 ± 0.0045 | 1.14 ± 0.058 | 1.04 ± 0.063 | 0.992 ± 0.0069 | units and fitted |
| Acircularity of the outline followed at 10 um (and at 2 um); axis ratio | 1.13 to 1.19, tolerance 1.10 to 1.22; 1.19 ± 0.12, tolerance 1.12 to 1.24 (Linderman 2018; spec D2) | 1.13 ± 0.025 (1.17 ± 0.03); 1.19 ± 0.084 | 1.12 ± 0.043 (1.17 ± 0.061); 1.18 ± 0.084 | 1.13 ± 0.042 (1.19 ± 0.051); 1.2 ± 0.1 | 1.09 ± 0.022 (1.14 ± 0.024); 1.2 ± 0.091 | all in the target |
| Deepest point of a vessel inside the declared outline (um); vessel length more than 3 um inside (mm) | 0; at most 3 um (spec D3) | 13.3 ± 5.5; 0.51 ± 0.16 | 0.0901 ± 0.25; 0 ± 0 | 11.1 ± 6.4; 0.48 ± 0.18 | 15.6 ± 17; 0.048 ± 0.054 | lobules |
| Largest circle that fits the zone of each bed label, superficial / intermediate / deep (um) | 515 / 522 / 740 ± 120 (Bonnin 2024, 10 eyes, SD 184 to 240; spec D5: weigh lightly) | 489 ± 78 / 606 ± 85 / 674 ± 88 | 527 ± 83 / 625 ± 72 / 647 ± 81 | 504 ± 80 / 680 ± 84 / 754 ± 108 | 502 ± 71 / 671 ± 123 / 688 ± 107 | units and lobules and fitted |
| Edge of the zones of the deeper beds: acircularity at 10 um of the zone of the intermediate / of the deep label | no number; real deeper slabs thin out towards the fovea without a drawn edge | 1.21 ± 0.08 / 1.28 ± 0.091 | 1.69 ± 0.2 / 1.34 ± 0.082 | 1.5 ± 0.18 / 1.53 ± 0.14 | 1.19 ± 0.045 / 1.36 ± 0.15 | - |
| Is the ring closed by junctions? Eyes in which the vessels of the superficial slab that touch the zone (within 4 um) are one connected chain round it; the same for the vessels within 30 um; within 60 um | every eye (spec D6: the terminal ring is one closed chain of capillaries) | 8 of 8; 8 of 8; 8 of 8 | 4 of 8; 8 of 8; 8 of 8 | 8 of 8; 8 of 8; 8 of 8 | 8 of 8; 8 of 8; 8 of 8 | - |
| The outline of the projection of all vessels: share of its length that is superficial bed; that is a vessel of a deeper bed or between beds | one layer of capillaries at the edge (Chui 2014) | 0.96 ± 0.027; 0.038 | 0.91 ± 0.065; 0.087 | 0.98 ± 0.028; 0.022 | 0.96 ± 0.032; 0.035 | - |
| The ring in numbers: its sides (vessels between junctions on it): count; length mean (um); longest (um); sides longer than 100 um | 'a polygon of a few longer segments with gaps and stubs' (what the raters of round 1 saw in real pictures; no count) | 26.2 ± 5.5; 85.3 ± 8.6; 252 ± 36; 7.9 ± 2.2 | 36.6 ± 11; 67.1 ± 9.4; 249 ± 64; 7.1 ± 1.7 | 25.1 ± 8.1; 98.8 ± 14; 290 ± 87; 9.9 ± 3.8 | 23.8 ± 3.7; 91.4 ± 5.8; 175 ± 43; 8.1 ± 2.6 | - |
| Vessels that leave the ring outward (spokes) per mm of ring; free ends within 150 um of the edge; lumen of the ring: mean, SD over its sides (um) | about 2.9 arterioles feed the ring (Yu 2010); real rings show stubs (free ends in a picture); no count | 4.1 ± 0.91; 0 ± 0; 6.55, 0.95 | 9.47 ± 1.9; 0.38 ± 0.52; 6.69, 0.73 | 8.27 ± 1.3; 0 ± 0; 6.49, 0.61 | 7.6 ± 1.3; 0.12 ± 0.35; 6.76, 0.9 | - |
| The outline as a polygon (8 um tolerance): corners; corners that turn more than 30 degrees; longest side (um) | no count in the sources | 27.2 ± 5.5; 17.9 ± 5.6; 161 ± 24 | 28.8 ± 3.9; 17.1 ± 3.4; 160 ± 34 | 29 ± 8.9; 16.1 ± 6.7; 165 ± 32 | 22.9 ± 4.5; 12.4 ± 3.4; 206 ± 88 | - |
| Behind the ring: direction of the superficial capillaries to the radius (cos^2) 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um outside the edge | about 0.4 by the designers' measurements of tracings (0.40 and 0.41 within 60 um of the border; their codes); a second ring concentric with the first (named by the raters of round 1 as a tell) shows as a band well below that, spokes standing on the ring as a band above 0.5 | 0.69 / 0.68 / 0.59 / 0.49 | 0.57 / 0.66 / 0.57 / 0.48 | 0.32 / 0.36 / 0.38 / 0.48 | 0.66 / 0.38 / 0.47 / 0.5 | - |
| Loops that touch the ring: per mm of ring; median area (um2); share with the long axis along the ring | no number | 9.57 ± 1.2; 9,919 ± 5,660; 0.21 ± 0.088 | 9.25 ± 1.1; 9,539 ± 2,381; 0.4 ± 0.18 | 7.73 ± 1.9; 5,289 ± 1,433; 0.75 ± 0.18 | 10.3 ± 0.41; 4,415 ± 423; 0.65 ± 0.13 | - |
| Density just outside: superficial capillary length in the band of 45 um outside the outline of the zone (mm/mm2) | 30.3 to 34.0 (Tam 2010, one layer); tolerance 28 to 37 (spec B1) | 34.6 ± 1.8 (all beds 47.6 ± 4.8) | 36.8 ± 2.3 (all beds 50.9 ± 8.6) | 35.6 ± 2.2 (all beds 39.7 ± 3) | 38.2 ± 2.6 (all beds 44.1 ± 4.5) | units and lobules and sprouts |
| Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 ± 0.08 (Rosen 2019; spec B2) | 0.83 ± 0.072 | 0.83 ± 0.11 | 0.76 ± 0.038 | 0.95 ± 0.11 | units and lobules and sprouts |
| Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre (mm/mm2) | 35; 46, ± 20 % (Pinhas 2014, one superficial focus; spec B3) | 30.6 ± 8.8; 46.3 ± 2.5 | 25.2 ± 8; 48.5 ± 3.6 | 26 ± 8; 52.9 ± 4 | 34.8 ± 14; 52.2 ± 5.6 | units and fitted |

### D. The deep bed, the intermediate bed against it, the capillary-free zone

| Quantity | Target or real value (source) | Round 1 units | lobules | sprouts | fitted | Nearest |
|---|---|---|---|---|---|---|
| Collecting venules of the deep bed per mm2 of the ring 0.5 to 1.4 mm; their lumen (um) | 3.5 to 4.3, tolerance 3 to 5; 18.8 ± 4.0, tolerance 15 to 21 (An 2020, Cabral 2022; spec E4) | 3.4 ± 0.72; 13.6 ± 1.1 | 4.37 ± 0.77; 18.1 ± 0.97 | 4.33 ± 0.69; 19.4 ± 0.96 | 4.28 ± 0.81; 18.1 ± 0.94 | lobules and sprouts and fitted |
| Capillaries that converge on one: segments of the deep bed at its foot; vessels of the deep bed across a circle of 50 um / of 100 um about it | not measured in humans (the lobules designer counted six to ten capillaries reaching a centre in OCTAGON pictures; a rater's reading) | 2.22 ± 0.14; 5.02 ± 0.59 / 9.01 ± 0.66 | 2.79 ± 0.084; 6.61 ± 0.62 / 10.1 ± 1.1 | 2.08 ± 0.14; 5.92 ± 0.53 / 10.3 ± 1.1 | 3.34 ± 0.33; 5.11 ± 0.74 / 9.87 ± 1.9 | - |
| Do capillaries run to the collecting venule? cos^2 of deep capillaries to the direction of the nearest foot, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number); 1 would be a star | 0.6 ± 0.042 / 0.53 ± 0.013 / 0.54 ± 0.017 / 0.53 ± 0.013 | 0.69 ± 0.036 / 0.65 ± 0.013 / 0.62 ± 0.01 / 0.62 ± 0.012 | 0.57 ± 0.019 / 0.59 ± 0.018 / 0.6 ± 0.008 / 0.61 ± 0.012 | 0.72 ± 0.025 / 0.59 ± 0.015 / 0.57 ± 0.014 / 0.54 ± 0.015 | - |
| The same for the capillaries of the intermediate bed (to the feet of the deep bed, en face), 15 to 150 um / beyond; and of the superficial bed, 15 to 150 um | not known; if the two deeper beds share their venules but not their order, a slab of both hides the fans | 0.53 ± 0.0063 / 0.53 ± 0.0092; 0.51 ± 0.01 | 0.52 ± 0.0068 / 0.51 ± 0.0069; 0.5 ± 0.012 | 0.51 ± 0.0082 / 0.51 ± 0.0086; 0.51 ± 0.0094 | 0.51 ± 0.01 / 0.5 ± 0.0065; 0.5 ± 0.0048 | - |
| Size of a lobule: distance from a collecting venule to the nearest other, mean ± SD between eyes (SD within an eye) (um); diameter of the circle whose area its gathered length stands for (um) | not measured in humans; 3.5 to 4.3 per mm2 mean about 0.5 mm between neighbours; pig 0.3 to 0.6 mm | 355 ± 35 (135); 692 ± 98 | 318 ± 39 (121); 575 ± 39 | 317 ± 40 (119); 577 ± 39 | 317 ± 39 (120); 591 ± 36 | - |
| A fan or a mesh? Way along the vessels of the deep bed from a place to its venule over the straight distance, mean; longest way inside a lobule (um) | 1 for a fan of straight ribs; a honeycomb gives about 1.2 to 1.3 | 1.46 ± 0.014; 812 ± 156 | 1.25 ± 0.014; 581 ± 44 | 1.4 ± 0.039; 679 ± 40 | 1.29 ± 0.019; 599 ± 43 | - |
| What feeds the deep bed: inlets per mm2 (per collecting venule); of these from the intermediate bed / by an arteriole between beds or a drawn artery / from the superficial bed; drawn arteries that touch the deep bed | only from the intermediate bed (An 2020, Cabral 2022, Bonnin 2024; spec E3: at most 1 % otherwise); no count of inlets | 34.3 ± 4.4 (11); 34.3 / 0 / 0; 0 | 18.5 ± 1.8 (4.3); 18.4 / 0.074 / 0; 0 | 44.2 ± 4.4 (10); 43.8 / 0.19 / 0.42; 0 | 59.8 ± 19 (14); 59.7 / 0.56 / 0; 0 | - |
| Where the inlets land: distance from an inlet to the nearest collecting venule, mean (um), beside the same distance for a random place of the bed | blood enters at the rim of a lobule and leaves at its centre (vortex; no number) | 285 ± 34 beside 258 ± 33 | 270 ± 21 beside 213 ± 17 | 245 ± 18 beside 214 ± 17 | 253 ± 25 beside 221 ± 17 | - |
| Is the intermediate bed sparser? Its capillary length over that of the superficial bed / over that of the deep bed (ring) | 0.88 / 1.09 (Chan 2012: 23.6 against 26.9 and 21.7); device density 0.95 / 1.44 (Lavia 2019: 45.4 against 47.8 and 31.6 %) | 0.996 / 1.04 | 0.889 / 1.01 | 0.883 / 1.15 | 0.962 / 1.14 | lobules and sprouts |
| Is it drained by the same venules? Draining places of the intermediate bed per mm2; over the collecting venules of the deep bed; share of the deep bed's collecting venules with one within 60 um | 1.53 times as many venules drain the intermediate as the deep bed (An 2020: 181 against 118 of 518); 85 % (An 2020) to 97 % (Cabral 2022) of the venules that drain the deep bed drain the intermediate bed too | 6.58 ± 1.1; 2.05 ± 0.67; 0.85 ± 0.12 | 6.52 ± 0.97; 1.51 ± 0.2; 0.86 ± 0.11 | 6.63 ± 1; 1.55 ± 0.23; 0.87 ± 0.11 | 6.7 ± 1.1; 1.59 ± 0.24; 0.8 ± 0.11 | lobules and sprouts |
| Is it a plane? Mean inclination of its capillaries to the plane (degrees) and SD of their depth (um): superficial / intermediate / deep | the intermediate network is three-dimensional with oblique segments, the deep one planar (Chan 2012, description); no number | 11 and 14 / 5.2 and 15 / 2.9 and 16 | 16 and 14 / 7.3 and 15 / 3.7 and 16 | 21 and 15 / 9.3 and 15 / 4.2 and 15 | 21 and 16 / 7.4 and 15 / 4.2 and 15 | - |
| Beside drawn arteries of 15 to 20 / 20 to 30 / 30 to 45 / 45 to 70 um: distance from the wall at which the superficial capillary length per area reaches half of its plateau (um; the eight 3 mm fields added) | about 30 to 50 a side (histology, Balaratnasingam 2018); not dependent on calibre; 'not as pronounced' beside arterioles | 20 / 30 / 30 / n/a (6 mm field of eye 6001: 25 / 35 / 35 / 35) | 25 / 30 / 25 / n/a (6 mm field of eye 6001: 20 / 25 / 25 / 30) | 10 / 20 / 20 / n/a (6 mm field of eye 6001: 15 / 20 / 20 / 20) | 20 / 30 / 25 / n/a (6 mm field of eye 6001: 20 / 25 / 25 / 25) | - |
| The same arteries: width of the zone by the length that is missing below the plateau (um a side) | 36 to 39 (Tang 2021, by area), tolerance 25 to 45 for arteries of 20 to 70 um, spread between classes at most 8 um (spec I2) | 13.7 / 23.7 / 20.4 / n/a (6 mm field of eye 6001: 15.2 / 23.5 / 27.9 / 24) | 10.7 / 13.1 / 8.44 / n/a (6 mm field of eye 6001: 4 / 7.51 / 9.39 / 11.9) | 9.62 / 14.2 / 10.7 / n/a (6 mm field of eye 6001: 7.83 / 15.5 / 14.3 / 17.5) | 16.4 / 22.7 / 20.3 / n/a (6 mm field of eye 6001: 16.4 / 20.7 / 20.9 / 21.7) | units and fitted |
| The same arteries: superficial capillary length within 20 um of the wall over the plateau; under the lumen over the plateau | near 0; at most 0.10 for arteries of 20 to 70 um (spec I1); no capillary of the superficial bed crosses an artery in its plane | 0.25 / 0.068 / 0.14 / n/a (6 mm field of eye 6001: 0.15 / 0.063 / 0.03 / 0.025); under the lumen 0.13 / 0.038 / 0.084 / n/a | 0.14 / 0.005 / 0.012 / n/a (6 mm field of eye 6001: 0.2 / 0.0074 / 0.0098 / 0.0081); under the lumen 0.1 / 0.0029 / 0.0068 / n/a | 0.41 / 0.18 / 0.15 / n/a (6 mm field of eye 6001: 0.36 / 0.12 / 0.09 / 0.14); under the lumen 0.1 / 0.022 / 0.037 / n/a | 0.11 / 0.023 / 0 / n/a (6 mm field of eye 6001: 0.095 / 0.019 / 0.018 / 0); under the lumen 0.025 / 0.0086 / 0 / n/a | lobules and fitted |
| Beside drawn arteries under 12 um / of 12 to 15 um (twigs): half-plateau distance (um); density within 20 um over plateau | 0: a twig that feeds the bed has no zone (spec I3, at most 5 um) | 0; 0.65 / 15; 0.44 | 0; 0.81 / 0; 0.95 | 5; 0.73 / 10; 0.59 | 20; 0.43 / 20; 0.36 | - |
| Beside drawn veins of 15 to 20 / 20 to 30 / 30 to 45 um: half-plateau distance (um); density within 20 um of the wall over plateau | 0, at most 5 um (no zone beside veins under 45 um: Balaratnasingam 2018; spec I4) | 0; 0.84 / 0; 0.91 / 0; 0.91 | 0; 0.9 / 0; 1 / 0; 1 | 5; 0.79 / 5; 0.88 / 5; 0.88 | 30; 0.25 / 30; 0.26 / 25; 0.37 | units and lobules and sprouts |

### E. Wiring (3 mm fields, field proper; sums or means over the eight eyes)

| Quantity | Target or real value (source) | Round 1 units | lobules | sprouts | fitted | Nearest |
|---|---|---|---|---|---|---|
| Blind ends of vessels that are not drawn (sum over eight eyes); islands (parts of the graph without a drawn vessel, certain) | 0; 0 | 0; 0 | 0; 0 | 0; 1 | 0; 0 | - |
| Vessels on no way from a drawn artery to a drawn vein (a dead branch or a loop on one node: no blood whatever the pressures): number per eye; their length (mm per eye); share of the length that is not drawn; of these loops on one node (per eye) | 0 (every capillary joined to both sides) | 10.9 ± 3.6; 1.4 ± 0.27; 0.0019; 5.6 | 1.62 ± 2.5; 0.16 ± 0.24; 0.00023; 0.5 | 35.6 ± 23; 3 ± 1.9; 0.0038; 6.2 | 0.5 ± 1.4; 0.034 ± 0.096; 4.1e-05; 0 | fitted |
| Parts of the graph of vessels that are not drawn that touch only veins or only arteries, certain (per eye; mm in the field proper) | 0 | 0.38; 0 | 0; 0 | 2.5; 0.2 | 0; 0 | - |
| Share of the superficial bed in its largest connected part (its own vessels alone) / intermediate / deep | at least 0.95 for the superficial bed in a 3 mm field at the fovea (spec H5) | 0.99 ± 0.0068 / 1 ± 0.0012 / 1 ± 0.0019 | 0.96 ± 0.065 / 1 ± 0.0014 / 1 ± 0.00072 | 0.69 ± 0.15 / 1 ± 0.0012 / 1 ± 0.0017 | 0.55 ± 0.068 / 1 ± 0.00031 / 1 ± 0.00082 | units and lobules |
| Tips of drawn vessels with nothing at the tip (per eye); drawn vessel beyond its last junction (mm per eye; longest stub, um) | 0 (the end of a twig beyond its last capillary carries no blood) | 2 ± 1.3; 0.22 ± 0.14 (204) | 12.8 ± 2.8; 0.78 ± 0.18 (659) | 2.38 ± 1.4; 0.14 ± 0.1 (210) | 8 ± 2.8; 1 ± 0.4 (470) | - |
| Two vessels of one bed that cross without a junction at one depth (lumens run through each other), per mm2: superficial / intermediate / deep; all three per eye | 0 (two capillaries of one plane that cross are joined) | 2.61 ± 0.61 / 9.03 ± 1.4 / 14 ± 2.2; 231 | 32.5 ± 5.9 / 34.6 ± 3.8 / 18.4 ± 3.3; 769 | 0.431 ± 0.15 / 0.289 ± 0.13 / 0.178 ± 0.061; 6.5 | 4.65 ± 1 / 25.3 ± 3.2 / 3.01 ± 1; 297 | sprouts |
| Two lumens in one place along their course: length of vessel that is not drawn whose centre lies inside the lumen of another vessel of its bed, more than 20 um from a junction they share (mm per mm2: superficial / intermediate / deep); the same inside the lumen of a drawn vessel (mm per mm2); share of the length that is not drawn that lies inside any other lumen (of its bed, of another label or drawn) | 0 (spec H1 for drawn vessels) | 0.25 / 0.41 / 0.76; 0.47 ± 0.16; 0.032 | 1.3 / 1.1 / 0.81; 0.53 ± 0.19; 0.06 | 0.2 / 0.086 / 0.14; 0.54 ± 0.19; 0.025 | 0.76 / 0.19 / 0.55; 0.45 ± 0.15; 0.037 | sprouts |
| The same as a share of the junctions of the three beds (a crossing without a node is a junction of four that the graph does not have) | 0 | 0.064 | 0.12 | 0.0011 | 0.042 | - |
| Capillaries of the nerve fibre bed against those of the superficial bed: crossings en face per mm2; of these at one depth | the two lie in different layers where the nerve fibre layer is thick; in the macula they are one slab | 111 ± 39; 1.4 ± 0.66 | 129 ± 52; 4.04 ± 1.6 | 131 ± 49; 1.89 ± 0.66 | 125 ± 49; 2.94 ± 1.2 | - |
| Vessels that are not drawn through the lumen of a drawn vessel (crossings at one depth per mm2); drawn arteries through drawn veins (crossings with lumens through each other, sum of eight eyes, of crossings) | 0 (spec H1); 0 (spec G4) | 16.9 ± 5.1; 6 of 623 | 17.3 ± 5.7; 6 of 623 | 17.2 ± 5.8; 6 of 623 | 16 ± 5.4; 6 of 623 | - |

### F. Flow, solved by the judge with the specification's solver and boundary conditions (3 mm field of eye 6001; ring 0.5 to 1.4 mm unless said)

| Quantity | Target or real value (source) | Round 1 units | lobules | sprouts | fitted | Nearest |
|---|---|---|---|---|---|---|
| Could it be solved? Share of the length that is not drawn without a pressure; largest imbalance at a node over its throughput | 0; conserved | 0; 5.4e-10 | 0; 5e-10 | 0; 2.4e-09 | 0; 2e-09 | - |
| Speed of red cells in capillaries, median (quartiles); mean (mm/s), three beds | 1.0 to 1.6 (cycle means 1.18 to 1.49 in five studies; spec F3) | 0.35 (0.13 to 0.81); 0.646 | 0.67 (0.27 to 1.4); 1.08 | 0.59 (0.25 to 1.2); 0.939 | 0.41 (0.17 to 0.86); 0.707 | lobules |
| The same within 0.75 mm of the fovea: median; mean; flow per capillary (pL/s) | 1.18 to 1.49 mm/s; 19.9 pL/s ± 25 % (Ding 2026; spec F3) | 0.36; 0.595; 12.8 | 0.6; 0.995; 19.3 | 0.52; 0.823; 15.2 | 0.34; 0.572; 11.7 | lobules |
| Spread: SD over mean of the speed per vessel, superficial / intermediate / deep | 0.50 ± 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 (spec F4) | 1.3 / 1.2 / 1.1 | 1.4 / 1.1 / 1 | 1.3 / 1.1 / 0.9 | 1.3 / 1.1 / 1 | sprouts |
| Nearly at rest: share of the capillary length of a bed below a tenth of its mean speed, superficial / intermediate / deep; share of the length of the three beds with red cells below 0.1 mm/s | about 2 % of capillaries without red cells (Ding 2026, a lower bound); at most 6 % (spec F5) | 0.15 / 0.12 / 0.11; 0.21 | 0.12 / 0.096 / 0.089; 0.11 | 0.13 / 0.088 / 0.094; 0.12 | 0.094 / 0.085 / 0.074; 0.16 | fitted |
| Speed in the deep bed over that in the two beds above | 0.7 ± 0.15 (Hwang 2023; spec F6) | 0.46 | 0.63 | 0.64 | 0.38 | lobules and sprouts |
| Pressure that the solve needs at the arterial roots (mmHg, weighted by inflow: mean; highest) beside the pressure of the arterial tree there; share of roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg from arteriole to venule; no measurement in man (spec F7: reported) | 43.8; 622 beside 46; 0.25 | 62.8; 333 beside 45.8; 0.58 | 58.4; 206 beside 46; 0.63 | 46.2; 245 beside 46.2; 0.26 | - |
| Venous roots that give blood to the beds (share); arterial / venous roots per mm2 of what is saved | at most 1 % (spec F8) | 0.043; 17.9 / 25 | 0.049; 29.8 / 46.8 | 0.054; 35.9 / 40.9 | 0.13; 40.2 / 83.4 | - |
| Does the answer hang on the judge's reading of the roots? Case B (roots of one thin arterial part share one pressure): median; mean; SD over mean (three beds); share below a tenth of the mean | as above | 0.25; 0.463; 1.36; 0.13 | 0.64; 1; 1.09; 0.11 | 0.55; 0.842; 1.16; 0.11 | 0.4; 0.626; 1.11; 0.091 | - |
| The pattern alone: case C (every vessel that is not drawn 6.5 um): median; mean; SD over mean (three beds); share below a tenth; deep over the two beds above | as above; with one lumen everywhere the three patterns of round 1 gave SD over mean 1.2 to 1.4 and 8 to 13 % | 0.54; 1.01; 1.3; 0.14; 0.28 | 0.7; 1.27; 1.28; 0.13; 0.25 | 0.59; 1.06; 1.29; 0.13; 0.3 | 0.46; 0.876; 1.41; 0.15; 0.19 | - |
| Blood of the deep bed in the solve (case A, field proper): share of its inflow through vessels between beds labelled capillary / artery / vein, straight from a drawn artery; share of its outflow through veins of 10 um and more between beds (collecting venules) / through capillaries between beds | supplied only from the intermediate bed, drained by collecting venules (An 2020, Cabral 2022, Bonnin 2024: anatomy, not flow); the specification counts the inflow that does not come through a diving arteriole (E3: at most 1 %) | 0.24 / 0.76 / 0, 0; 0.66 / 0.17 | 0.14 / 0.86 / 0, 0; 0.96 / 0.038 | 0.34 / 0.66 / 0, 0; 0.9 / 0.085 | 0.36 / 0.63 / 0.0092, 0; 0.75 / 0.23 | - |
| The flow that the network itself carries in its files, where its maker solved one (same vessels, same rule for red cells): median; mean (mm/s); SD over mean; share of length below a tenth of the mean | as above (round 2 asked no flow of the designs; units wrote its lumens with its own solve, which is why its saved flow is even and the judge's solve of the same lumens is not: spec experiment E4) | 0.57; 0.823; 0.86; 0.04 | none saved | none saved | none saved | - |

## 3. The rules a pattern must keep

Every number here is from a field that this judge built with an unchanged copy of the prototype, one process
at a time, and compared piece by piece with `code/same_tissue.py` (a piece is a row of the segment table; two
pieces are the same when both ends agree to 1 nm in x, y and depth; lumen, kind, bed and role are compared
separately). "Field proper" is the field without its margin; "what the files hold" is field and margin, which
the specification asks to be "complete and the same in every field" (section 1.3). The nerve fibre bed is
round 1's code in every design and is counted apart.

| Rule | Round 1 units | lobules | sprouts | fitted |
|---|---|---|---|---|
| Same bytes from two fresh processes (PYTHONHASHSEED 0 and 4242); the judge's build against the delivered files (3 mm and 6 mm of eye 6001) | same; nothing was delivered | same; byte for byte the delivered files | same; byte for byte | same; byte for byte |
| Generators with state; anything from the engine's generator | `layers.py` (traits), `plan.py` (one number per tissue site), `tissue.py` (points per tile, waves), each seeded with eye and stream or tile; the engine's generator is dropped from the state | only those of units' files; the new pattern is hashes of whole numbers | only those of units' files; hashes of whole numbers | only those of units' files (`tissue.Noise` replaced by hashes); hashes of whole numbers |
| 3 mm field in the 6 mm field, field proper: pieces without the same piece, eyes 6001 / 6101 / 6102 | 35 / 14 / 5 of 79,619 to 94,819, and 34,458 / 27,968 / 31,198 with another lumen | 39 / 85 / 18 of 90,227 to 119,183, all nerve fibre bed; no lumen differs | 0 / 0 / 0 of 76,994 to 94,761 | 0 / 39 / 27 of 100,624 to 132,426, all nerve fibre bed; no lumen differs |
| The same over what the files hold (field and margin) | 19,113 / 17,932 / 17,861 (a tenth of the pieces) | 162 / 303 / 114: nerve fibre bed, and in eye 6101 23 superficial pieces 160 to 220 um inside the saved edge and 3 deep pieces at the edge | 0 / 10 / 0 (the 10: nerve fibre bed, 0.3 mm inside the saved edge) | 2,330 / 2,057 / 3,078 (1 %): its own beds up to 0.27 mm inside the saved edge (deep), 0.23 (between beds), 0.14 (intermediate); nerve fibre bed up to 1.0 mm |
| A field with another centre: 3 mm at the fovea against 4 mm about (0.5, 0), eyes 6001 to 6008, field proper | its beds differ in 6 of 8 eyes (3 to 425 pieces), lumens in 8 of 8 | its own beds differ in 4 of 8 eyes (6001: a descending arteriole lands on another rib, 8 and 13 pieces; 6003: 7 and 10 superficial pieces; 6007: 2; 6008: 27), 0.3 to 0.4 mm inside the field proper; nerve fibre bed in 8 of 8 (10 to 205 pieces) | 0 pieces in 8 of 8 eyes, nerve fibre bed included | its own beds: 0 pieces in 8 of 8 eyes; nerve fibre bed in 7 of 8 (1 to 57 pieces) |
| A field about (0.137, -0.291), 3 mm, eye 6001, in the 6 mm field: field proper; field and margin | 44 pieces and 35,446 lumens; 21,059 | 102 (89 nerve fibre bed, 13 between beds); 269 (35 between beds) | 0 of 94,804; 0 of 156,592 | 0 of 132,729; 1,581 (944 nerve fibre bed, 464 deep, 109 between beds, 64 intermediate) |
| Reach: tissue built beyond what is saved; what a smaller surrounding changes (3 mm field of eye 6001 against the default build) | none built; with a margin of 0.3 instead of 0.6 mm 680 pieces of the field proper and 51,877 lumens change (flow is solved per field) | 0.9 mm built. With 0.6 mm: 407 pieces of what is saved differ, the farthest 0.83 mm inside the saved edge (a vessel between beds), deep bed 0.22 mm, superficial 0.09 mm; with 0.3 mm: 4,110, deep 0.50 mm, intermediate 0.33 mm; with none: 26,307. Dependence at least 1.43 mm, more than is built | 1.0 mm built. With 0.6 mm: 8 pieces (nerve fibre bed) and 46 lumens, the farthest 0.19 mm inside (deep); with 0.3 mm: 675 pieces to 0.26 mm and 519 lumens to 0.40 mm; with none: 7,646 to 0.57 mm, lumens to 0.71 mm. Dependence at least 0.78 mm, less than is built; the field proper is unchanged from 0.3 mm on | 0.3 mm built (a constant, `field.BUILD_PAD`). With none: 22,868 pieces differ, the farthest 0.45 mm inside the saved edge (between beds), deep 0.44, intermediate 0.38, superficial 0.16 mm. Default against the 6 mm field: to 0.27 mm inside. Dependence at least 0.57 mm, more than is built; the margin of 0.6 mm keeps the field proper clear of it |
| Joined to both sides: vessels on no way from a drawn artery to a drawn vein, per 3 mm field (length); parts that touch only one side | 10.9 ± 3.6 (1.4 mm); 0.4 per eye | 1.6 ± 2.5 (0.16 mm; none in 5 of 8 eyes); none | 35.6 ± 23 (3.0 ± 1.9 mm; 11 to 83); 2.5 per eye joined to veins only | 0.5 ± 1.4 (0.03 mm: four vessels in eye 6008, none in the other seven); none |
| Eyes no designer built (6101 to 6104; zones planned at 0.236, 0.070, 0.354, 0.440 mm2) | all built; zone of the graph 0.99 to 1.00 of the declared one; 9 to 22 vessels on no way | all built; zone 1.14, 1.40, 1.14, 1.11 of the declared one (the small zone comes out 40 % too large); ring closed within 30 um in 4 of 4; no blind end, no vessel on no way; 669 to 826 same-bed crossings without a junction per eye | all built; zone 1.15, 1.11, 1.01, 1.12 of the declared one; ring closed in 4 of 4; no blind end; 24, 15, 39 and 107 vessels on no way (2.4, 2.0, 3.1 and 9.3 mm; the last is the eye with the largest zone); superficial bed in its largest part 0.78, 0.75, 0.67, 0.66 | all built; zone 0.99, 0.96, 1.00, 0.99 of the declared polygon, a vessel up to 42 um inside it (eye 6102, the smallest zone); ring closed in 4 of 4; no blind end; 0, 0, 7 and 0 vessels on no way; superficial bed in its largest part 0.33, 0.72, 0.55, 0.54; 229 to 317 same-bed crossings without a junction per eye |
| Cost on the shared machine: 3 mm field; 6 mm field (seconds, peak memory) | 3.6 to 5.4 s, 0.30 to 0.32 GB; 6.8 to 10.3 s, 0.44 GB | 8.7 to 12.7 s, 0.47 to 0.52 GB; 20.7 to 30.2 s, 0.82 GB | 11.2 to 16.5 s, 0.35 to 0.44 GB; 21.7 to 32.7 s, 0.66 GB | 6.0 to 10.4 s, 0.45 to 0.60 GB; 21.1 to 31.5 s, 0.94 to 1.20 GB |
| Flow by the specification's solver and boundary conditions (part F of the table) | solved; nothing unsolved | solved; nothing unsolved | solved; nothing unsolved | solved; nothing unsolved |
| Does a number of the generator lean on a test part? | not judged here (round 1) | one, weakly: "distance along twig / arm / stem that counts 0.6 / 0.4 / 0.5" comes from a look at four traced regions of which one (37) is of the test part; the look was repeated on regions of the development part with the same reading | three were first set with numbers of all 55 regions in view and then set again from other sources (lives of sprouts, band along the zone, pull to the fovea); the pull (0.8) was lowered for a traced number that the development part alone also gives (0.304 against 0.295); a comment in `proto/beds.py` still cites the traced value | none found: every script that opens the tracings names regions 1 to 30 |

**Same tissue in two fields.** The comparison every designer ran, a 3 mm field inside the 6 mm field with the
same centre, is passed by all three new designs in the field proper (the differing pieces are of round 1's
nerve fibre bed). It is not a sufficient test. Two fields with the same centre have built boxes whose corners
differ by 1.5 mm on every side, so anything that hangs on the box in a regular way repeats; and a rule that
works through its objects in order can agree by chance. I therefore built two more kinds of field: 4 mm about
(0.5, 0) for all eight eyes (the fields of the window at 2 mm nasal, which hold the whole 3 mm field), and
3 mm about (0.137, -0.291).

- *sprouts* is the same in every comparison made: no piece of any bed, no lumen and no label differs in the
  field proper of ten eyes, in the fields with another centre, or in the margin (but for ten pieces of the
  nerve fibre bed in the margin of eye 6101).
- *lobules* is not a function of the tissue alone. In four of eight eyes a vessel of its own beds inside the
  field proper is another vessel when the field has another centre: in eye 6001 the descending arteriole of
  one pathway lands at (-1.16, 0.55) in the delivered 3 mm and 6 mm fields and at (-1.19, 0.55), with an extra
  capillary between beds, in the 4 mm field, in the field about (0.137, -0.291) and in every build with a
  smaller halo; in eye 6003 a superficial capillary of 53 um at (0.83, 1.13) is a capillary of 65 um beside
  it. Both places lie more than 1.6 mm from the nearest place where the two built boxes differ. The cause, as
  far as I read it (`proto/field.py`, lines 692 to 714, and the laying of strands in `proto/strands.py`): rules
  that work through pathways and strands in order, each taking what the ones before left (the set
  `used_seeds`; "a strand ends where a strand that goes before it comes closer"). Such a rule has no reach to
  state; what is built round a field decides only how often it shows.
- *fitted* is the same in the field proper in every comparison made (its own beds; round 1's nerve fibre bed
  differs in the field proper of the unseen eyes, as it does in lobules). Its files are not the same in every
  field: it saves a margin of 0.6 mm and builds 0.3 mm beyond it, while its own rules reach 0.45 to 0.57 mm
  by measurement (its design states 0.5 mm for a vertex and 0.42 + 0.32 mm for the stems), so the outer 0.3 mm
  of the saved margin holds pieces, about 1 % of all, that another field does not have. That is a matter of one constant (or of saving less),
  not of the pattern.
- *units* (round 1): a third of the lumens of a place differ between two fields, as round 1 found; it is the
  reference, not a candidate.

**Reach.** Sprouts builds more than it needs by measurement (0.78 mm needed, 1.0 mm built) though its own
strict bound for the deep bed is 2.9 mm, which it says. Fitted needs at least 0.57 mm and builds 0.3 mm beyond
a margin of 0.6 mm; the field proper is safe, the margin is not. Lobules cannot be given a number: with a
halo of 0.6 mm a vessel 0.83 mm inside the saved edge changes, and with the default halo vessels change in
fields with another centre.

**What shaped the patterns.** No design reads ROSE or OCTA-500 (searched in every script of the three folders),
and no generator reads a data file. Lobules and sprouts both looked at traced regions of the test part early on
and say so; what remains of that is small and is in the last row of the table. I did not find a number in
either generator that would change if regions 31 to 55 had never been seen, with one reservation for each:
lobules' three weights for the distance along twig, arm and stem rest on a reading ("barbs") first made on a
sheet that held test region 37, and sprouts' pull to the fovea was tuned to a number of all 55 regions before
it was confirmed on regions 1 to 30. Fitted read regions 1 to 30 only, from its first script on.

## 4. Per design: what it gets wrong that its designer did not say

What a designer wrote himself under "what a rater would still name" or in his table is not repeated here
unless my number differs from his. The numbers are those of the table.

### lobules

1. **Its beds are not a function of the tissue** (section 3): in four of eight eyes a vessel inside the field
   proper differs between two fields with different centres. The design says of its reach "a test, not a
   proof" and reports the concentric comparison only; it does not say that rules which take things in order
   cannot have a reach.
2. **Two capillaries of one bed run through each other.** 769 times per 3 mm field two vessels of the same bed
   cross without a junction with their centres nearer in depth than their radii add up to (32.5 / 34.6 / 18.4
   per mm2 in the three beds; sprouts 6.5 per field, fitted 297, units 231): one for every eight junctions. In
   eye 6001, 475 of 922 are plain crossings of two vessels that share no junction, 433 are between two
   vessels that also meet at a junction (braids and slivers), 14 of a vessel with itself; I looked at two
   places to make sure
   (`work/look/lobules_cross_svp.png`, `lobules_cross_icp.png`). The same shows as enclosed loops smaller than
   a capillary is wide (164 / 65 / 41 per mm2 at 2 mm nasal; units 112 / 62 / 70, sprouts 35 / 8 / 12), and as
   length of vessel whose centre lies inside the lumen of another vessel of its bed more than 20 um from a
   junction they share: 1.3 / 1.1 / 0.8 mm per mm2 (units 0.25 / 0.41 / 0.76, sprouts 0.2 / 0.09 / 0.14).
   Counted as junctions of four, which is what they would be in tissue, these crossings would bring the share
   of such junctions from 0.02 to about 0.13.
3. **Tips of drawn twigs with nothing at the tip**: 12.8 ± 2.8 per field, 0.78 ± 0.18 mm of drawn vessel
   beyond its last junction, the longest stub 659 um (units 2.0, sprouts 2.4, fitted 8 per field). Blood in
   them has nowhere to go.
4. **The capillary-free zone is a wall with a fence.** Within 20 um of arteries of 20 um and more there is
   next to nothing (0.005 and 0.012 of the plateau), as the designer says; but the zone ends in a line of
   capillaries along the artery on either side, 35 to 50 um from the wall, with up to twice the density of
   the bed (44 to 56 against 26 mm/mm2 for arteries of 20 to 30 um; direction to the axis cos^2 0.73 at 30 to
   60 um).
   By the specification's measure, the length that is missing below the plateau, the zone is therefore 8 to
   13 um wide a side against 36 to 39 (tolerance 25 to 45); by the distance at which half the plateau is
   reached it is 25 to 30 um. The designer names "a capillary [that] follows the border of each free zone"
   as something a rater would see; he does not give the width.
5. **The avascular zone grows with the designer's bays, most where it is small.** 1.14 ± 0.06 of the declared
   outline over eight eyes (he says so), but 1.40 in the unseen eye with the smallest zone (0.097 against
   0.070 mm2), and 8.7 % of the outline of all vessels projected is a vessel of a deeper bed or between beds
   (units 3.8 %, sprouts 2.2 %). The ring is one chain of vessels at the wall of the zone in 4 of 8 eyes
   only; with the vessels within 30 um of the zone it is closed in all eight and in the four unseen eyes.
6. **Behind the ring the capillaries stand on it like spokes** (cos^2 to the radius 0.57 / 0.66 / 0.57 at
   10 to 30 / 30 to 60 / 60 to 100 um), 9.5 vessels leave the ring per mm, and its sides are short (37 sides
   of 67 um). The fitted designer measured on the tracings of the development part that thin vessels there
   run round the zone (cos^2 0.39 to 0.41 within 120 um of its border, by my conversion of his numbers; his
   code on drawings of whole slabs, not repeated by me and not the same measurement).
7. **The deep bed has few inlets**: 18.5 per mm2, 4.3 per collecting venule, against 34, 44 and 60 in units,
   sprouts and fitted. There is no published count; it matters for flow (below) and is not in the design.
8. **Flow** (not asked of the designer; the judge's solve): median red-cell speed 0.67 mm/s and mean 1.08 in
   the ring (published means 1.0 to 1.6), SD over mean 1.4 / 1.1 / 1.0 against at most 0.90 / 0.90 / 0.95,
   and 12 / 10 / 9 % of the length nearly at rest against at most 6 %. With every vessel 6.5 um wide the
   spread is the same (1.28), so it is the pattern and the places where it meets the trees, not the lumens.
9. Rows: capillaries side by side at 20 to 60 um are not parallel in the superficial bed (mean cos of twice
   the angle between them -0.004; sprouts 0.09), although near-parallel capillaries are what the design
   lays; the designer names "rows of parallel capillaries weaker than real", and by this measure there are
   none. One lumen along 95 % of the vessels between junctions (he says "one lumen along a strand").

### sprouts

1. **Vessels that no blood can pass.** 35.6 ± 23 vessels per 3 mm field (11 to 83; 3.0 ± 1.9 mm, 0.4 % of
   the length) lie on no way from a drawn artery to a drawn vein: dead branches, loops on one node (6 per
   field), and parts of the bed that touch only veins (in 7 of 8 eyes) or only arteries. Two thirds of that
   length is superficial, one third deep. The solve agrees: 34 vessels of eye 6001 carry no flow where the
   graph rule finds 31. The design lists "parts without a drain" among what regression removes and reports
   "blind ends 0, islands 0"; both are true as far as they go (one island of 0.14 mm lies in the margin of
   eye 6008) and neither says this. Units has 11 such vessels per field, lobules 1.6. In the unseen eyes
   sprouts has 24, 15, 39 and 107 (9.3 mm in the eye with the largest zone, 6104).
2. **The superficial bed is in pieces.** Its own vessels hold together in one part for 0.69 ± 0.15 of their
   length (specification H5: at least 0.95; units 0.99, lobules 0.96). Drawn vessels are barriers for the
   growing tips, so the bed is a set of compartments between drawn vessels that meet only through them:
   under the lumen of a drawn vein of 20 to 30 um there is 0.07 of the plateau density (units 0.83, lobules
   0.90), and 10 to 20 um from its wall 1.3 times the plateau.
3. **The capillary-free zone beside arteries leaks.** Within 20 um of the wall 0.41 / 0.18 / 0.15 of the
   plateau for arteries of 15 to 20 / 20 to 30 / 30 to 45 um (specification I1: at most 0.10 from 20 um up);
   half of the plateau is reached at 10 to 20 um; by the missing length the zone is 10 to 14 um wide against
   36 to 39. The design gives no number for it.
4. **A band of capillaries runs round the zone behind the ring**: cos^2 to the radius 0.32 / 0.36 / 0.38 at
   10 to 30 / 30 to 60 / 60 to 100 um, and three quarters of the loops that touch the ring lie along it. This
   is the rule "along the edge inside 0.10 to 0.22 mm" of the design, and the sign is the one the tracings
   show; it is a little stronger than they show (two designers measured 0.39 to 0.41 on the tracings within
   120 um of the border, by their own codes on drawings, which I did not repeat), and beyond it the bed turns
   radial (0.58 at 30 to 300 um; the designer names that). A second ring concentric with the first was
   a tell that round 1's raters named.
5. **Close to the fovea the two deeper beds begin late and the first ring is thin**: beds 1 and 2 together
   hold 26 mm/mm2 at 300 to 400 um (35 ± 20 %) and 53 at 400 to 800 um (46 ± 20 %), which the designer gives;
   the profile by bed shows where it comes from: at 400 to 500 um the intermediate bed has 15.5 and the deep
   bed 10.5 mm/mm2 where units has 19.7 and 20.3.
6. **Flow** (the judge's solve): median 0.59 mm/s, mean 0.94, SD over mean 1.3 / 1.1 / 0.9, 13 / 9 / 9 % of
   the length nearly at rest; 15.2 pL/s per capillary near the fovea against 19.9 ± 25 %. Not better and not
   worse than the other patterns under one physics.
7. Smaller things: 1.4 % of the deep bed's inlets by count do not come from the intermediate bed (0.4 per
   mm2 from the superficial bed, 0.2 by an arteriole) where the sources have none; the lumen of the collecting
   venules is 19.4 ± 1.0 um over eight eyes, at the top of the range the design gives (16.7 to 19.3).

### fitted

The design was delivered while the judging ran and went through the same code. Its designer is plain about
much of what follows in kind (a closed net, small superficial loops, a capillary along both sides of every
artery, a zone that is too full at its edge); the numbers below are the ones he does not give or that differ
from his.

1. **A lane without a mesh beside every drawn vessel, veins and twigs included.** Each point of a drawn vessel
   in the sheet is an empty cell of the foam, so the bed begins half a cell away and only single capillaries
   cross the lane to enter the vessel. Beside veins of 15 to 45 um half of the plateau density is reached only
   25 to 30 um from the wall and the first 20 um hold 0.25 to 0.37 of the plateau (published: no zone beside
   veins of this size; specification I4: at most 5 um; units and lobules 0 um, sprouts 5 um). Beside the
   twigs under 15 um, which feed the bed: 20 um, and 0.43 and 0.36 of the plateau within 20 um (I3: at most
   5 um). Beside arteries of 20 um and more the zone is the nearest of the three to the target by the
   specification's measure, 20 to 23 um a side against 36 to 39 (lobules 8 to 13, sprouts 11 to 14), and empty
   at the wall (0.02 and 0 of the plateau). The design reports the arteries only.
2. **Between those lanes the superficial bed is half as dense again as the bed is meant to be.** Its length
   per area is right on average (26.8 / 23.8 / 23.9 mm/mm2 at 2 mm nasal, as he reports), but where the nearest drawn vessel is 90 to
   150 um away it is 38 to 45 mm/mm2 (units and lobules 26 to 31, sprouts 34 to 37; the target of the mean is
   26.9). The designer gives the result, loops of 1,505 um2 in eye 6001 against 3,954 (over eight eyes I find
   1,739 ± 329 for the bed's own vessels by round 1's rule and 2,570 ± 562 with the drawn vessels on the padded
   raster), and the cause (the drawn
   vessels "take a quarter of the ground"); the density between the vessels says how far that is from a bed
   that is even.
3. **The superficial bed is in pieces**: 0.55 ± 0.07 of its length in the largest connected part of its own
   vessels (H5: at least 0.95; units 0.99, lobules 0.96, sprouts 0.69), because no capillary crosses a drawn
   vessel in the sheet.
4. **No vessel runs on.** At a junction of three the two straightest branches make 150 degrees or more in
   0.56 of the junctions (lobules 0.89, sprouts 0.79, units 0.70), 0.41 are like a Y, and the smallest angle
   is 84 degrees in the median. Followed straight through junctions a vessel is 100 / 162 / 172 um long in
   the three beds (lobules 228 / 276 / 329, sprouts 181 / 225 / 263), and 0.05 of the superficial length lies
   in such vessels longer than 200 um (lobules 0.52, sprouts 0.34). The design says that at a junction "the two
   edges that make the straightest pair run on into each other"; in the graph they mostly do not. Long smooth
   rows are what a real superficial slab is described by, and what the sprouts designer names as missing in
   his own.
5. **Junctions of four or more: 0.11 ± 0.01 of all junctions** against at most 0.10 (the design: 0.05 / 0.01 /
   0.05 by bed, from a raster). Inside a bed there are few (0.014 / 0 / 0.031); where vessels of two labels
   meet 0.53 have four or more, because a vessel between beds arrives at a junction of three.
6. **Capillaries are short and, in two beds, nearly straight.** 47 / 60 / 65 um between junctions (989
   junctions per mm2 against about 810 in lobules and sprouts); length over chord 1.07 / 1.10 / 1.04 against
   at least 1.10 (the design gives 1.09 / 1.12 / 1.11; mine is the mean per vessel in space, round 1's
   number).
7. **Crossings without a junction**: 4.7 / 25.3 / 3.0 per mm2 in the three beds at one depth, 297 per field:
   fewer than lobules (769), far more than sprouts (6.5), and three in four of them in the intermediate bed,
   which has the largest warp. A foam is planar by construction; its courses are not.
8. **The zone.** The ring is closed in every eye and the zone of the graph is 0.99 of the declared polygon,
   but a vessel lies 15.6 ± 17 um inside that polygon (up to 46 um in eye 6001; D3: at most 3 um; the design
   gives 22 ± 11 um against the planned outline). The edge is too full: the first 200 um hold 0.95 ± 0.11 of
   the plateau against 0.78 ± 0.08 (he gives 0.90 and calls it a miss), and by the judge's rule the band of
   45 um outside the declared outline holds 38.2 ± 2.6 mm/mm2 (tolerance 28 to 37; the design's 30.1 is
   against the planned outline). The outline is rounder than asked (acircularity 1.09 ± 0.02 against 1.13 to
   1.19, tolerance from 1.10). Behind the ring the row of cells that stands on the outline shows as walls
   across it (cos^2 to the radius 0.66 at 10 to 30 um) and a second line along it (0.38 at 30 to 60 um).
9. **Tips of drawn twigs with nothing at the tip**: 8 ± 2.8 per field, 1.0 ± 0.4 mm of drawn vessel beyond its
   last junction, the longest stub 470 um.
10. **The deep bed** has fans at the foot of a venule and little beyond (cos^2 0.72 / 0.59 / 0.57 / 0.54 at
    15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um; lobules holds 0.62 out to 250 um), 60 ± 19 inlets per
    mm2, 14 per venule (lobules 4, sprouts 10), and a length that differs between eyes more than in the other
    designs (SD over mean 0.22 by calibre, 0.16 by label; lobules and sprouts 0.12 to 0.13). In the three eyes
    with the widest lumens 17 to 27 % of its length is wider than 10 um.
11. **Flow** (the judge's solve of eye 6001): median 0.41 and mean 0.71 mm/s in the ring, the slowest of the
    three; 11.7 pL/s per capillary near the fovea (19.9 ± 25 %); SD over mean 1.3 / 1.1 / 1.0; 9 / 9 / 7 % of
    the length nearly at rest; the deep bed at 0.38 of the speed of the two beds above (0.7 ± 0.15; lobules
    and sprouts 0.63 and 0.64); and 13 % of the places where the bed meets a vein give blood to the bed
    instead of taking it (at most 1 % asked; the others 4 to 5 %). That goes with joining every capillary
    that reaches a vein to it: 83 such places per mm2 against 25 to 47 in the others.
12. **What it saves is not the same in every field** (section 3): about 1 % of the pieces in the margin.
    The design states reaches of 0.5 and 0.74 mm and builds 0.3 mm beyond what it saves; it reports the field
    proper only.

## 5. Claims I could not reproduce

Most of what the designers measured, I measure too. Reproduced to the digit or within the spread between eyes,
by my code on their networks: lengths at 2 mm nasal (lobules 26.8 / 23.1 / 21.9, sprouts 27.4 / 24.2 / 22.5,
fitted 26.8 / 23.8 / 23.9), loop areas and closedness by round 1's rule, lumens, lengths between junctions and over
chord, the numbers of the zone (area ratio, deepest vessel, largest circles, the band of 45 um, the first
200 um), collecting venules, the concentric same-place comparison of each design, cost. The exceptions:

**lobules**

1. *"Reach: stated 1.3 mm."* The numbers of his test reproduce (with 0.7 mm of tissue round the field 29
   pieces of his beds differ in the field proper, with 1.0 mm 13), but 1.3 mm is not a reach: built as
   delivered, vessels inside the field proper differ between fields with different centres in four of eight
   eyes, and one place of eye 6001 changes with every surrounding I tried but the two concentric ones.
2. *"Function of the eye: 0 of 102,011 pieces differ."* True of the pair he compared. Not true of the 3 mm
   field against a 4 mm field about (0.5, 0) of the same eye (8 and 13 pieces between beds), nor of eyes
   6003, 6007 and 6008, nor of a field about (0.137, -0.291).
3. *"Junctions of four or more vessels 0.017: meets."* The count reproduces (0.013 at 2 mm nasal, 0.020 in the
   ring). It leaves out 769 places per field where two vessels of one bed cross at one depth without a
   junction.
4. *"Capillary length taken out 0.11 %."* A count inside the generator; it cannot be checked on a network.
   Neither reproduced nor contradicted.

**sprouts**

1. *"Blind ends; islands (nine networks): 0; 0"*, and regression that removes "parts without a drain". Blind
   ends: 0, reproduced. Islands: one, of 0.14 mm, in the margin of eye 6008. Parts without a drain (joined to
   arteries only): two in eye 6007; parts without a feed (joined to veins only): 18 in seven of the eight eyes;
   and 36 vessels per field through which no blood can pass.
2. *Reach, "0.6 mm: 8 (nerve fibre layer bed)".* The eight pieces reproduce; besides, 46 pieces change their
   lumen with that halo, up to 0.19 mm inside the saved edge (deep bed).
3. *"Junctions with four or more vessels 0.06 to 0.08."* I find fewer: 0.041 ± 0.005 at 2 mm nasal, 0.037 in
   the ring. In his favour; the two counts are not of the same junctions (mine leaves out junctions on drawn
   vessels).

**fitted**

1. *"At a junction the two edges that make the straightest pair run on into each other and the third ends
   there (a T, as measured)."* Not in the networks: of the junctions of three, 0.56 have two branches within
   30 degrees of straight on and 0.41 are like a Y (lobules 0.89 and 0.06, sprouts 0.79 and 0.15).
2. *"Length over chord 1.09 / 1.12 / 1.11: near."* By round 1's number (mean per vessel between junctions, in
   space) 1.07 / 1.10 / 1.04 in the ring and 1.05 / 1.10 / 1.03 at 2 mm nasal.
3. *"Junctions of four or more 0.05 / 0.01 / 0.05: meets."* By bed I find fewer still (0.014 / 0 / 0.031). Over
   all junctions, with those where a vessel between beds arrives, 0.11 ± 0.01 in the ring and 0.11 ± 0.02 at
   2 mm nasal: just over the 0.10 asked.
4. *"Superficial length, first 45 um outside the outline 30.1 ± 2.2: meets."* He measures against the planned
   outline. By the judge's rule, outside the outline that the network declares, 38.2 ± 2.6: above the
   tolerance of 28 to 37.
5. *"3 mm field in the 6 mm field: same pieces 100 %: meets."* True of the field proper, where I find it too,
   also for two eyes he did not build and for fields with other centres. The files hold the margin as well,
   and there about 1 % of the pieces differ.

**All three**: the rows that hold a network against tracings or pictures (by `measure_trace.py`,
`trace_measure.py`, `graphstats.py` and the designers' copies of the instrument) were not repeated; they are
another judge's to check. One thing shows without repeating them: the two codes that measure the direction of
thin vessels near the zone on the same regions 1 to 30 agree close to the border (cos^2 to the radius 0.40 at
30 to 60 um by the sprouts designer, 0.41 at 0 to 60 um by the fitted designer) and not farther out (0.30 over
30 to 300 um against 0.39 to 0.46 in four bands), so the number for the wider band should not be used as a
target before the two definitions are compared.

## 6. The intermediate bed against what is published

The coordinator's question: both designers say that the fans of the deep bed vanish when the intermediate bed
lies in the same slab; is the intermediate bed of the designs what is published (is it sparser, is it ordered
round the same venules)?

| | Published | units | lobules | sprouts | fitted |
|---|---|---|---|---|---|
| Length of capillaries: intermediate over superficial / over deep | 0.88 / 1.09 at 2 mm nasal (Chan 2012: 23.6 against 26.9 and 21.7 mm/mm2); by device 0.95 / 1.44 (Lavia 2019) | 0.99 / 1.08 (in the ring 0.99 / 1.03) | 0.86 / 1.06 (in the ring 0.89 / 1.01) | 0.88 / 1.07 (in the ring 0.88 / 1.14) | 0.89 / 0.99 (in the ring 0.95 / 1.10) |
| Venules that drain it, over those of the deep bed; share of the deep bed's collecting venules that drain it too | 1.53 (An 2020: 181 against 118); 85 % (An 2020) to 97 % (Cabral 2022) | 2.05; 0.85 | 1.51; 0.86 | 1.55; 0.87 | 1.59; 0.80 |
| Order round the venules of the deep bed (cos^2 of its capillaries to the direction of the nearest foot, within 150 um; 0.5 is none) | none described: 80 % of its venules form from two capillaries, where a deep venule collects a vortex (Cabral 2022) | 0.53 | 0.52 | 0.51 | 0.51 |
| The same for the deep bed, 15 to 50 um from the foot | above 0.5 (a vortex; no number) | 0.60 (both beds by their lengths: 0.56) | 0.69 (both beds by their lengths: 0.60) | 0.57 (both beds by their lengths: 0.54) | 0.72 (both beds by their lengths: 0.61) |
| Is it a plane? Mean inclination of its capillaries (degrees), beside the superficial and the deep bed | "the most three-dimensional and the most tortuous; vertical and oblique segments, irregular loops, few closed loops within the plane" (Chan 2012, An 2020); the deep bed planar | 5.2 (superficial 11, deep 2.9) | 7.3 (superficial 16, deep 3.7) | 9.3 (superficial 21, deep 4.2) | 7.4 (superficial 21, deep 4.2) |
| Share of the window at 2 mm nasal inside loops that its own vessels close in the plane; mean loop area (um2) | few closed loops; 5,424 um2 for the loops that could be measured (Chan 2012) | 0.97; 8,175 | 0.99; 8,313 | 0.96; 8,001 | 1.00; 7,352 |

What the numbers say. The intermediate bed of every design is as long as the deep bed and a little shorter than
the superficial one, as published; it is not sparser than published and should not be made sparser to let the
fans show. It is drained at one and a half times as many places as the deep bed, most of them the same
venules, as published (this is units' plan, kept by all three designs). Its capillaries have no order towards
those venules (0.51 to 0.53), and that too agrees with what is published: no source describes a vortex in the
intermediate bed. So a slab that holds both beds is, by anatomy, half fan and half not: with the two lengths
about equal, the order of the two together is the mean of the two rows (about 0.60 in lobules, 0.54 in
sprouts and 0.61 in fitted close to a foot, by my arithmetic from the rows, not a measurement of a slab). Giving the
intermediate bed the lobules of the deep bed, which the lobules designer proposes, would leave what is
published.

Where the designs do differ from the published intermediate bed is its third dimension. It is described as
the bed with the most vessels out of the plane and the fewest loops closed within it; in every design it is a
flat mesh, inclined by 5 to 9 degrees (less than the designs' superficial bed), closed over 0.96 to 1.00 of the
window, with loops a third to a half larger than the ones Chan measured. A real slab cut by depth would hold of such a
bed short pieces seen from above and broken loops, not a second closed net of one line width over the fans.
That is a reading for the designers and for the instrument judge to test; I measured graphs, not slabs. One
more number bears on the same question: the fans themselves are weak. The way along the vessels from a place
of the deep bed to its venule is 1.25 (lobules) to 1.46 (units) times the straight distance, where a fan of
straight ribs has 1 and a honeycomb 1.2 to 1.3, and close to a foot cos^2 is 0.57 to 0.72 where a star has 1.

## 7. What this judging does not cover

- Eight eyes for anatomy, one eye (6001) for flow and for reach, ten eyes for "same tissue" (three pairs of
  fields with one centre, eight pairs with two centres, one field with an odd centre). Spreads between eyes
  are given; a difference between two designs smaller than the SD of a row is not a difference.
- Nothing was measured on real pictures or tracings, and no rater saw anything for this report. Where real
  values of tracings appear they are the designers' own, by their codes, and marked.
- The flow rests on the specification's boundary conditions as I read them (section 1). With the other
  reading (case B: the roots of one thin arterial part share a pressure) the spread over the three beds falls
  from 1.2 to 1.4 to 1.1 to 1.2 in the three designs and the share nearly at rest stays at 9 to 11 %: lower,
  and still above what is asked. No design was asked to solve flow, and none is judged on it against the
  others beyond what the rows say.
- "On no way from an artery to a vein" is a lower bound (ends cut by the edge of a field count as open).
  "At one depth" for crossings is by the radii as saved; a design that set its depths to avoid such crossings
  by a micrometre would pass it.
- For lobules I show that two fields differ and name the rules that take things in order; I did not trace the
  chain from the edge of a field to the vessel that differs.
- The design fitted was delivered while this judging ran. It went through the same code without a change to
  the measures; the pipeline was made general for it (a prototype without a halo parameter), and the same
  commands run on any further design (`code/README.md`).
- Timings are from a machine that other jobs shared; two runs of one field differ by up to a quarter.
- Things all designs inherit from units and that are not the designers' to answer in this round, but that a
  reader of the table should know: the nerve fibre bed is 18 to 23 % over its target at 2 mm nasal (24.8 to
  25.8 against 21.0 mm/mm2) and is not the same in two fields; drawn arteries pass through drawn veins in 6 of
  623 crossings; 17 vessels per mm2 that are not drawn pass through the lumen of a drawn vessel; the lumen of
  units' collecting venules (13.6 um) is below the target, which the three designs corrected.

## 8. Files

All under `round2/judging/anatomy/`.

- `report.md`, `report.json` (every row of the table as text, the rules with the numbers behind them).
- `log.md`: the running log, with times, hypotheses, what was run and what came out, mistakes included.
- `code/`: the judge's code. `README.md` says how to run it on another design; `selftest_r2.py` and
  `selftest_flow.py` are the checks on synthetic networks.
- `work/m/<design>/<network>.json`: every measurement of every network; `work/flow/`: the solves;
  `work/rules/`: the comparisons piece by piece; `work/table.json`, `work/rules.json`: what the report is made
  from; `work/look/`: two pictures of crossings in lobules (no real data in them).
- `nets/<design>/`: the fields built by the judge, with what each cost (`*.build.json`); `build/<design>/proto`:
  the unchanged copies of the prototypes.
- `work/md5_delivered_*.txt`: checksums of what the designers delivered, taken before and after.
