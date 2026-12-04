## 5. The same curve for networks (round 3, eyes 6001 to 6004)

**Where the regions are.** Four regions per eye, each as large as Giarratano's (91 x 91 px of 9.87 um), their
centres 0.95 mm from the fovea of the eye superior, inferior, nasal and temporal, so that each reaches from 0.50
to 1.40 mm along its axis. Why there: one region in five of Giarratano's holds the avascular zone (6 of 30), the
others show no zone at any side, and a region is as wide as a third of the 3 mm scan; that fits a central region
and its four neighbours. The files carry no record of where a region was cut, so this is my reading of the pictures
(`sheets/real_regions_1_to_30.png`), not a fact I could check. A region was rendered as a field of its own (the
tool's region device; every piece of the network that reaches into it or into its margin; the bed-coded depths of
the whole network), because a whole field took 58 s under the night's load. Test: the four regions of eye 6001
rendered both ways (other seeds) agree to 1 mm/mm2 at every cut and to 0.01 W in the floor's level, and hold the
same length to 0.2 mm/mm2 (`log.md`, 00:16).

**How the superficial bed was thinned.** A "vessel between junctions" is a chain of superficial capillaries
(bed 1, role "capillary") through nodes that hold two pieces, junctions counted over the whole network (a feeding
arteriole or a vessel to another bed makes a junction). A chain is taken out only if it ends at two different
nodes that both hold three pieces or more at that moment; a node gives up one chain a pass; then the chains are
found again (a node left with two pieces joins its two vessels into one). Chains are taken from the whole field
with the same chance until the ring 0.5 to 1.4 mm holds the target, counted in three dimensions as the pattern's
"33 to 40" is. No blind end can arise, and none did: the count of nodes with one piece is the same before and
after in every network (923 and 923 in eye 6001). Planted test (`out/test_thin.json`): a lattice with twigs of
another kind and blind tips, asked for 85, 70 and 50 % of its length: left 7984.0 of 7984.9, 6574 of 6575.8,
4690 of 4697; new blind ends 0, edges cut in part 0, pieces of another kind taken 0.

**What the regions hold.** As built, the 16 regions hold 39.8 mm/mm2 projected in the AngioVue superficial slab
(bed-coded depth -10 to 102 um): 27.2 of superficial capillaries (31.5 in three dimensions), 4.4 of nerve-fibre
capillaries, 7.5 of drawn vessels, 0.6 of other pieces. By eye: 48.0, 39.9, 36.6, 34.8 (superficial capillaries
in three dimensions 36.3, 31.6, 28.9, 29.3; nerve-fibre capillaries 8.0, 4.9, 2.9, 1.9). Only eye 6001 is inside
the "33 to 40" of the question in these regions.

@@TABLE2@@

Where the networks meet the real pictures (mm/mm2 of everything in the slab, projected; interval from drawing
network regions and real regions again):

| | D17 fitted | I1 fitted | D17, published B | I1, published B |
|---|---|---|---|---|
| with the nerve-fibre bed, four eyes (members hold 30.3 to 39.8): L(0.20) | 36.9 [33.9, 39.2] | 37.8 [34.2, 39.8] | 37.3 [34.2, 39.8] | 39.0 [36.0, 39.8] |
| tracer's length | 34.2 [31.8, 36.6] | 35.2 [32.7, 37.9] | 35.6 [33.1, 38.3] | 39.2 [36.2, 39.8] |
| floor's level | 33.2 [30.8, 35.4] | 32.9 [30.7, 35.3] | 35.4 [32.9, 38.1] | 36.5 [33.8, 39.0] |
| floor's grain | 38.6 [34.2, 39.8] | 36.1 [30.3, 39.8] | 38.7 [33.1, 39.8] | 36.3 [30.3, 39.8] |
| without the nerve-fibre bed, eyes 6001 and 6002 (members hold 19.1 to 37.5): L(0.20) | 34.8 [32.0, 37.5] | 36.2 [32.5, 37.5] | 35.6 [32.7, 37.5] | 36.8 [33.4, 37.5] |
| tracer's length | 32.2 [29.5, 34.8] | 33.1 [29.8, 36.3] | 33.6 [31.2, 37.1] | 36.9 [33.1, 37.5] |
| floor's level | 31.7 [29.7, 33.9] | 31.3 [29.4, 33.9] | 33.9 [31.6, 36.2] | 34.8 [32.3, 37.5] |

(An interval that ends at 39.8 or 37.5 ends at the densest member of its family: the reading has no say beyond.)

**The surprise, and what explains it.** The network as built holds 39.8 mm/mm2 and shows no more line than the
hand layouts of 26.9: L(0.20) 24.7 against 24.8, the tracer's length 24.1 against 24.0 (D17 fitted). A network
that holds what the hands drew (thinned to 20, without the nerve-fibre bed: 25.9 mm/mm2) shows far too little:
L(0.20) 21.0 (5.9 standard errors under the real 24.0), floor's level 0.154 W (5.8 under). This is geometry, not
instrument (`code/merged.py`, `out/merged.json`; chart, right panel): centre lines drawn on a grid of 1.2 um,
widened by half a merge distance, thinned again and measured by the same rule. Planted test
(`out/test_merged.json`): pairs of parallel lines 8, 16, 26, 36 and 46 um apart, along the grid and at 27 degrees,
merged at 10, 20 and 30 um: one line where the pair is closer than the merge distance and two where it is not, in
all ten cases. (On the first grid, of 2.5 um, three oblique pairs came out as ladders, up to 1.7 times too long;
the lengths below are from the finer grid and differ from the first by 0.6 mm/mm2 at most:
`out/merged_grid_2p5um.json`.)

| true projected length (mm/mm2) | left after merging at 10 um | at 20 um | at 30 um |
|---|---|---|---|
| hand layouts as drawn: 26.85 | 26.6 | 26.0 | 25.4 |
| hand layouts + 25 % at random: 33.7 | 32.1 | 30.3 | 28.3 |
| hand layouts + 50 %: 40.4 | 37.3 | 33.9 | 30.2 |
| hand layouts + 100 %: 53.8 | 46.4 | 39.1 | 31.8 |
| network as built: 39.8 | 36.4 | 33.1 | 28.1 |
| network without the nerve-fibre bed: 35.4 | 33.4 | 31.5 | 27.6 |
| network thinned to 20: 30.3 | 28.1 | 26.2 | 23.7 |
| thinned to 20, without the nerve-fibre bed: 25.9 | 24.7 | 23.9 | 22.3 |
| thinned to 10, without the nerve-fibre bed: 18.2 | 17.4 | 16.9 | 16.0 |

A hand draws lines that stand apart: its 26.85 mm/mm2 are still 25.4 when everything closer than 30 um (three
pixels; the distance is my choice, the table gives 10 and 20 um beside it) is merged. Of the network's
39.8 mm/mm2, 11.7 lie within 30 um of another line, and what is left, 28.1, is within 1.3 mm/mm2 of what the
hands drew of the real slabs. **A centre-line count on pixels of 10 um is a count after merging; the hand tracings'
24 to 27 mm/mm2 and the pattern's 40 projected do not contradict each other by themselves.**

Reading of the networks.
- As built, the pattern is over the real pictures, but by tenths, not by a factor: under the fitted instruments
  1.2 to 1.7 standard errors too much line at 0.20 W, 3.1 to 6.1 at 0.30 to 0.40 W, and 3.6 to 3.7 in the floor's
  level (0.215 W against 0.183). With the published constant it is nearer still: 0.4 to 1.4 standard errors at
  0.20 W and 1.7 to 2.3 in the floor's level. The eyes differ more than that: eye 6001 (48.0 mm/mm2; floor 0.256 W, L(0.40)
  20.4 against a real 15.3) is far outside, eyes 6003 and 6004 (36.6 and 34.8; floor 0.195 and 0.199 W, L(0.20)
  24.3 and 24.4) are near the real pictures.
- Under I1 fitted the network thinned to 25 (34.5 mm/mm2 in the slab: 21.9 of superficial capillaries projected,
  25.2 in three dimensions, with 4.4 of nerve-fibre capillaries and 7.5 of drawn vessels) is within 1.6 standard
  errors of the real pictures in every cut of the table, in the tracer's length and in the floor; under D17
  fitted it has 1.0 to 1.6 mm/mm2 too much line at 0.30 to 0.40 W (2.3 to 3.3 standard errors), where the hand
  layouts rendered by the same instrument have 2.2 to 2.4 mm/mm2 too much. Thinned to 20 (30.3) it shows too
  little line at 0.20 W under all four instruments (4.5 to 5.0 standard errors).
- On eyes 6001 and 6002 the family without the nerve-fibre bed meets L(0.20) at 34.8 mm/mm2 and the floor's level
  at 31.7, the family with it at 39.1 and 34.1 (D17 fitted): the bed's 6.5 mm/mm2 are worth 2.4 to 4.3 mm/mm2 of
  other line to the picture. Hypothesis for why: its capillaries run side by side along the fibres.
- Every rendering has too few free ends: 3.5 to 4.5 per mm of traced line for the hand layouts and for the
  networks as built, against a real 6.1; thinning to 20 brings 5.4 to 6.3. That is the open bed of the continuity
  experiment and not a measure of content.
