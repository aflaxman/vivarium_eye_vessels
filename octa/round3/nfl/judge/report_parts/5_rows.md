## 5. The bed itself: how much of it, and the rows before and after

Eight eyes (6001 to 6008), mean +- SD over eyes; "before" is the delivered refined prototype (round 1's bed), "now" my builds of the new one. Rows marked B are judge B's code unchanged (`measure_net.py`; before: his own measurement files); the others are scripts of this judging (`jm_bed.py`, `jm_expect.py`, `jm_ends.py`, `jm_through.py`), never the builder's. Each quantity stands by itself; there is no sum.

### 5.1 How much of this bed a macular field holds (the coordinator's first note)

"About 2 mm/mm2 in the ring" was never computed: the harness's start table cites `continuity/model/model_answer.md`, N2, which gives "4 to 12 % of the device density". **Rule 2.2 by itself** (my own writing of 2.1 and 2.2, which agrees with the prototype's `layers.py` and `nfl.Model` to 1e-14; nothing built) gives:

| Region (mm/mm2 of projected length) | Rule 2.2, prototype's layer model, eyes 6001 to 6008 | Rule 2.2, the package's layer model, 300 eyes not grown | Before | Now | Links now (label 4, beside the bed) |
|---|---|---|---|---|---|
| ring 0.5 to 1.4 mm | 4.92 +- 1.64 (2.64 to 7.55) | 3.77 +- 1.42 (5 %: 1.71; 95 %: 6.09) | 4.71 +- 2.18 | 4.72 +- 1.60 | 1.12 +- 0.31 |
| by eye, 6001 to 6008 | 7.55, 5.35, 4.35, 2.79, 6.15, 5.33, 5.16, 2.64 | - | 7.59, 5.54, 3.00, 2.36, 5.92, 6.42, 5.45, 1.39 | 7.70, 4.92, 4.53, 2.89, 5.11, 5.20, 4.97, 2.44 | - |
| over the rule, by eye | 1 | - | 1.01, 1.04, 0.69, 0.85, 0.96, 1.20, 1.06, 0.53 | 1.02, 0.92, 1.04, 1.03, 0.83, 0.98, 0.96, 0.92 | - |
| ring, nasal | 6.87 | 5.54 | 7.42 +- 2.85 | 6.73 +- 1.83 | 1.40 |
| ring, temporal | 1.59 | 0.80 | 0.55 +- 0.60 | 1.39 +- 1.07 | 0.34 |
| ring, superior | 5.75 | 4.30 | 5.69 +- 2.80 | 5.33 +- 1.32 | 1.36 |
| ring, inferior | 5.43 | 4.42 | 5.17 +- 3.31 | 5.43 +- 2.64 | 1.37 |
| 0.50 to 0.75 mm | 0.07 | - | 0.06 | 0.09 | 0.06 |
| 0.75 to 1.00 mm | 2.15 | - | 1.75 | 2.00 | 0.51 |
| 1.00 to 1.25 mm | 6.55 | - | 6.18 | 6.10 | 1.50 |
| 1.25 to 1.50 mm (corners of the field) | 10.04 | - | 10.54 (nasal 16.0) | 9.74 (nasal 13.8) | 2.17 |
| field proper, 3 mm | 6.69 +- 1.80 | - | 6.65 +- 2.33 | 6.36 +- 1.67 | 1.43 +- 0.32 |
| window 1 x 1 mm at (2, 0) | 20.6 +- 4.0 | 18.7 +- 3.0 | 20.87 +- 6.33 (B) | 20.57 +- 4.63 (B) | 3.0 |
| 6 mm field of eye 6001: 1.50 to 1.75 / 2.00 to 2.25 / 2.75 to 3.00 mm | 16.5 / 19.1 / 20.2 (the builder's numbers, not recomputed: unverified) | - | 20.2 / 17.1 / 17.3 | 15.5 / 18.4 / 21.2 (nasal 35.0, temporal 3.0 in the last) | - |

What this says.
- **The number is about 5, not about 2, with this layer model, and about 3.8 with the package's**; nasal about 7 (5.5), temporal about 1.5 (0.8), nothing inside 0.5 mm and next to nothing inside 0.75 mm. "About 2" is what the rule gives at one thickness near the mean of the ring (2.4 mm/mm2 at 19.9 um, the package's mean); but the rule is zero below its threshold and steep above it, so its mean over a ring whose layer runs from 13 um (inner edge) to 28 um (outer edge) is higher than the rule at the mean. The harness's start table should carry these numbers, by ring and side.
- **Which number sets it:** the threshold of 17.9 um against the thickness of the layer in the ring: 21.3 +- 2.3 um in the prototype's model (17.9 to 23.6 by eye; nasal 23.7, temporal 17.3; the bed is present on 68 % of the ring), 19.9 +- 2.1 um in the package's. At the threshold the rule rises by 1.25 mm/mm2 per um of layer. One number changed at a time (my own writing of 2.2, eight eyes, ring; the rule as it is: 4.92): threshold 16 um 6.27, 20 um 3.59, 22 um 2.55; rise 18 um 6.17, 30 um 4.08; plateau 21 instead of 30: 3.44; every eye with a layer of mean thickness (`nfl_scale` 1): 4.02; with mean density: 4.77. So 2 um of threshold, or of layer, move it by about a quarter, and the plateau moves it in proportion. Between eyes it runs from 2.6 to 7.6 (SD 1.64); the trait `nfl_scale` (SD 0.10) makes a third of that spread (SD 1.09 without it, 1.14 without it and without the density trait), the rest is the eye's own anatomy. The builder's three variations are reproduced to the digit.
- **The new bed is the rule, eye by eye** (0.83 to 1.04 of it in the ring; the old one 0.53 to 1.20) and side by side. It makes 0.93 of what is asked in what a field saves, by the build's own record, which my measurement bears out: traced 1.18, clear of drawn walls 1.00, clear of a capillary of higher priority 0.91, bed 1 within reach 0.89, no short parts 0.88, after the removal 0.77, plus joins 0.15 (0.928 +- 0.044; six eyes nobody tuned on: 0.909 +- 0.069; disc fields 0.929 +- 0.015). So **the walls of drawn vessels take 18 % of what is traced**, and that share will move with the drawn table (section 2, last paragraph).
- All of it lies in the superficial slab of a device, and the links add 1.1 mm/mm2 of steep vessel (65 degrees to the plane, 60 um long) that a projection sees as short dashes.

### 5.2 The rows

| Quantity | Target or real | Before | Now | Verdict |
|---|---|---|---|---|
| Length in the window 1 x 1 mm at (2, 0), by label (mm/mm2) (B; spec A1) | 21.0 +- 12 % (Chan 2012) | 20.87 +- 6.33 | 20.57 +- 4.63 | inside the target (as before; the spread between eyes is smaller) |
| The same by calibre (B) | 21.0 +- 12 % | 21.14 +- 6.13 | 20.51 +- 4.60 | inside the target |
| Length in the ring 0.5 to 1.4 mm (mm/mm2) | none measured; rule 2.2 by itself 4.92 +- 1.64 | 4.71 +- 2.18 | 4.72 +- 1.60 | no target; at the rule eye by eye |
| Share of the bed's length below the border to the ganglion cell layer (spec C5) | 0, at most 1 % | 16.8 +- 2.1 % | 0 | inside the target (was outside) |
| Largest step of depth over two pieces in a row (um) | none (version 1: 15 to 29) | 24.5 +- 0.3 | 0.35 +- 0.05 (1.24 in the 6 mm field) | no target; repaired |
| Nearer than 10 um to the inner limiting membrane (rule 2.2's limit) | 0 | 0 | 0 | inside the target |
| Depth of the bed (um below the membrane), mean | sheets of rule 2.2 | 24.8 +- 1.4 | 19.3 +- 1.5 | no target |
| Lumen of the bed (um): mean by length; SD (spec A5) | 6.5 +- 0.4; 0.9 +- 0.3 | 6.81; 0.73 | 6.76; 0.88 | inside the target |
| A capillary between its two ends (um): mean; median; 95 % | the rule draws 250 to 700 before walls | 295; 308; 659 | 190; 163; 443 | no target; 56 % of the capillaries are cut at a drawn wall, into 1.39 parts each |
| Length over chord of a capillary | none for this bed | 1.032 | 1.000 | no target; ruler-straight |
| Vessel of the bed between two junctions in the window: length over chord (B; spec A7, all capillaries) | at least 1.10 | 1.37 +- 0.09 | 1.07 +- 0.05 | near (just under; was inside) |
| The same: mean length (um); turn per 100 um (B) | 40 to 230 (A6, reported) | 608; 92 degrees | 68; 27 degrees | inside the range of A6 |
| Angle of the capillaries to the fibre axis, weighted by length (degrees) | 0 by the rule | 16.8 | 0.49 | no target; the rule |
| Share of the bed's length within 10 degrees of the fibre axis; of the perpendicular | none | 30.4 %; 2.4 % | 84.5 %; 11.1 % | no target; a ladder |
| Joins per mm of capillary; their length (um); their angle to the fibre axis | "every 0.14 mm" from each side, within 70 um | 1.83; 59; 64.5 degrees | 4.18; 41; 82 degrees | no target |
| Links per mm of capillary; per mm2 of field; length in space (um); inclination | "each end and every 0.30 mm" | none | 11.3; 61; 60; 65 degrees | no target; one per 88 um, because the parts are short |
| Capillaries without any link: by number; by length | 0 | - | 3.4 %; 0.9 % | near |
| Ends of capillary parts per mm2 (points of the bed's own graph with one piece) | none | 18.9 | 46.9 | no target |
| Share of the ends that stand 3 to 6 um from the wall of a drawn vessel of the layer; nearer than 8 um | none | 0 to 0.7 %; 1 to 5 % | 11.5 to 15.2 %; 24 to 28 % | no target; rows of ends along drawn vessels |
| Nearest piece of the bed to the foveal centre (mm), eight eyes | 0.9 +- 0.1 on a device (Mase 2016, abstract only) | 0.66 to 0.85 | 0.63 to 0.84 | near (a network's label against a device's slab) |
| Share of the window in closed loops, between centrelines (B) | none | 0.149 +- 0.151 | 0.237 +- 0.126 | no target |
| Mean area of closed loops, wall to wall (um2) (B; spec A3) | 4,940 +- 25 % (Chan 2012) | 6,961 +- 2,130 | 3,450 +- 762 | outside (above before, below now) |
| The same between centrelines (the number the builder holds against 4,940) (B) | - | 5,311 +- 2,580 | 4,464 +- 989 | no target by this definition |
| Loops, length over width, median (B) | none | 4.85 | 3.19 | no target |
| Slivers under 100 um2 per mm2 (B) | none | 50.8 | 2.8 | no target; repaired |
| How closed the mesh is, round 1's rule, wall to wall (B; spec A4) | at least 0.60 | 0.099 +- 0.078 | 0.145 +- 0.072 | outside (between centrelines 0.094 and 0.198) |
| Share of junctions with four or more vessels, window, all vessels (B; spec A6) | at most 0.10 | 0.045 | 0.020 | inside the target |
| Lumens through each other with the bed in the pair, per 3 mm field: crossings en face at one depth (B) | 0 | 142.4 +- 56.0 (drawn 112.1; itself 19.8; superficial 9.3; between beds 1.3) | 0 in all eight | inside the target (was outside) |
| The same in space, my second count: pieces of the bed whose lumen overlaps another, beyond 20 um of a junction they share | 0 | 305 to 996 per field (186 to 531 with one axis inside the other lumen) | 0 to 3 per field, all with a link, none with an axis inside | near |
| Pieces of links that overlap another lumen in space, the same count | 0 | no links | 12 to 35 per field (10 to 26 with a superficial capillary, 0 to 10 with a vessel between beds); 0 to 5 with an axis inside | near |
| Crossings at one depth with the bed in the pair in larger fields (B) | 0 | disc fields of eyes 6001, 6003: 474 and 508; 6 mm: not measured here | 11 larger fields: one crossing in four (6 mm of eyes 6001, 6101; disc of 6002, 6003), two in one (disc of 6004), none in six | near |
| Vessels not drawn through the lumen of a drawn vessel, at one depth, per mm2 (B, row 72) | 0 | 14.15 +- 4.80 | 1.69 +- 0.59 | near; what is left is the other beds' |
| Lumens side by side: the bed with itself; any vessel not drawn with a drawn vessel (mm/mm2) (B) | 0 | 0.174; 0.436 | 0; 0.017 | inside the target; near |
| Crossings en face of the bed with the superficial bed, per mm2 (B) | none | 99.0 +- 44.3 | 118.8 +- 41.5 | no target |
| Vessels between beds (label 4), not drawn, in the ring (mm/mm2) (B) | none | 2.97 +- 0.19 | 4.08 +- 0.43 | no target; the links |
| Superficial bed: vessel between junctions in the ring (um); number (B) | 40 to 230 (A6) | 69.1; 2,352 | 63.9; 2,533 | inside the range; cut at the landings |
| Blind ends; islands; bare tips; vessels on no way; one-sided parts, 3 mm field proper (B) | 0 | 0 in all eight | 0 in all eight | inside the target (larger fields: section 3) |

**Two definitions held beside each other.** Judge B's "lumens through each other" is the count the builder mended his rules against until it read 0. My second count asks the same thing in space with no reference to his rule, and it reads next to 0 for the bed as well (0 to 3 pieces per field where 305 to 996 overlapped before), so the repair is real and not a fit to one definition. It is not complete in two places: the links (12 to 35 pieces per field lean into a superficial lumen by up to 6 um; the builder gives the smoothing of the other beds' courses after the bed is laid as the cause, which I did not check: unverified), and the disc margin (section 7).
