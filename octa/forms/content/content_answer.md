# What a real superficial slab holds

Stage 3 of the experiment "real layouts through the instrument", 3 to 4 December, 23:50 to 00:56 UTC.
Folder: `octa/forms/content/` (`code/`, `out/`, `sheets/`, `log.md`). Chart: `sheets/curves.png`.

## The answer in short

The question was: the pattern puts 33 to 40 mm/mm2 of capillary into the superficial slab near the fovea (plus 9
of nerve-fibre capillaries and 8 of drawn vessels), hand tracings of real AngioVue regions hold 24 to 25; is the
pattern too dense, the hand too sparse, or the slab another slab?

1. **The two numbers do not measure the same thing, and so do not contradict each other.** A tracing on pixels of
   10 um holds the lines that stand apart. Merged at 30 um, the tracings' 26.9 mm/mm2 (the 24 regions beside the
   fovea) are still 25.4; of the pattern's 39.8 mm/mm2 projected in the slab (four eyes as built), 28.1 are left.
   Rendered by the same instrument, the pattern as built shows the same length of line as the hand layouts
   (24.7 against 24.8 mm/mm2 at a fifth of white; real 24.0).
2. **The hand is not too sparse.** The real pictures show, at a fifth of white, what 25.2 mm/mm2 [23.8, 26.3] of
   their own tracings show: 1.7 less than the hand drew, and nothing beyond it (at most 0.5 mm/mm2 of further
   lines) if the floor is as grainy as the export's. Planted lengths came back to within 1.5 mm/mm2 under wrong
   instruments.
3. **The pattern is at the upper edge of what the pictures allow, not outside by a factor; which side of the edge
   depends on the floor.** With the export's floor the pattern must be thinned to about 25 mm/mm2 of superficial
   capillaries (34.5 in the slab) to meet the pictures, and as built it is 1.7 to 3.7 standard errors too bright
   between the lines. With the same floor without its growth with the tissue the pattern as built meets the
   pictures in the same statistics (line at a fifth of white, the tracer's length, the level between the lines)
   and the thinned one is too sparse. The densest eye (6001: 48 mm/mm2 in the slab) is over under both.
4. **The slab is not another slab**: cut at half the superficial bed the pattern shows far too little line, with
   the intermediate bed inside far too much.
5. **The range that these pictures allow for everything in the slab, projected: 25 to about 40 mm/mm2**
   (24 to 28 after merging at 30 um). The lower end is a count and holds to 1.5 mm/mm2. Inside the range the
   pictures do not decide, because three things hold length without adding a line: vessels within 30 um of
   another (read only through the level between the lines, which leans on the floor, the blur, the constant and
   the lumen), a second capillary under a drawn one (no counter sees it; one under every line reads as 1.5 um
   more lumen), and lines apart that the hand did not draw (the same to the tracer as crests of the floor).
6. **For the specification**: do not take a target from tracings; state the checkable one (24 to 28 mm/mm2 after
   merging at 30 um; the pattern has 28.1) and mark the length itself as not decided by pictures: superficial
   capillaries 24 to 32 mm/mm2 in three dimensions with the sum in the slab at 33 to 40 projected, instead of
   33 to 40 for the superficial capillaries alone. Floor and density have to be set together.
7. **What would decide**: a count of lumens in depth (B-scans of a raw volume) instead of a projection; published
   counts on flat mounts; a picture of finer grain; a floor measured on vessel-free tissue.

No test part was opened, and this stage read no ROSE-1 file. Nothing of the instrument was fitted here.

![The curves of visible line against the cut, and what can be drawn apart](sheets/curves.png)

Left: the 24 real regions beside the fovea and their own hand layouts with lines removed and added, through the
fitted instrument (D17 fitted). Middle: regions of round 3's networks through the same instrument. Right: geometry
only, how much of a layout or a network is left as lines of their own once lines closer than 30 um are one.

## 1. What was done

**Pictures and layouts.** Giarratano's development regions 1 to 30 (AngioVue, superficial slab, 91 x 91 px of
9.87 um, 0.81 mm2 each) with their hand tracings. Six of them hold the avascular zone (1, 6, 13, 17, 22, 27); the
question is about the bed beside the zone, so every number below is of the **24 regions beside the fovea**
(17 of the fit part 1 to 21, 7 of the check part 22 to 30), unless it says otherwise. Regions 31 to 55, the ROSE-1
test folder and OCTA-500 were not opened; nothing in this stage read ROSE-1 at all. The layouts are stage 1's kind
`hand_w` (the skeleton of the hand tracing, smoothed once; every thin stretch with a lumen from the width of its
own ridge, 6.5 um unless the ridge is wide; all at 50 um depth).

**What the hand tracings hold.** 26.85 mm/mm2 (SD between regions 2.4; 19.5 to 29.6), as the Euclidean length of
the smoothed centre lines; a skeleton counted by pixel steps reads 28.0. Of it 19.2 in stretches with a lumen up
to 9 um, 3.5 from 9 to 15 um and 4.2 over 15 um (by the ridge-width rule, which reads 11 to 22 % of planted
capillaries fat). The six regions on the fovea hold 13.8; all 30 together 24.2, which is the "24 to 25" of the
question.

**The instrument.** Stage 2's fitted AngioVue (`fit/out/presets_fitted.json`, the variant fit): the law of I2 with
one Weibull variate, looks_max 8, no correlation along depth, smooth_px 0.5, floor and display of the export
"giarratano". The count of looks is open, so everything was rendered four times: **D17 fitted** (CV 0.52, B 0.227),
**I1 fitted** (CV 0.50, B 0.189), and both with the **published B** 0.32. One seed a region and case.

**The measures** (the tested code, unchanged: `cont_measures.py` as `stats.py` calls it, `tracer.py`):
- the curve L(c): mm/mm2 of centre line whose brightness is at least c W (W: the picture's 99th percentile), for
  c = 0.20, 0.25, ..., 0.70, a region measured whole;
- the tracer (cut 0.25 W): the length it finds, its recall of the hand's skeleton and its precision against it at
  1 and 2 px, the hand's lines without a tracer line within 1.5 px, the tracer's lines more than 1.5 px from every
  hand line;
- between the lines: the share of pixels over 0.25 W among those more than 2.5 px from every hand line, the
  floor's level and grain (`cont_measures.floor`).

**The reading.** For a family of renderings whose content is known (hand layouts with 25 and 10 % of their
stretches removed and with 10, 25, 50 and 100 % more line added at random: 20.3 to 53.8 mm/mm2), every statistic's
mean over the regions is a function of the length of line; x* is the length at which it equals the mean of the
target pictures. The interval is from drawing the regions again with replacement (1000 times). Every statistic is
read by itself; there is no sum.

**Added lines**: random place and direction, 60 to 240 um long, turning by 8 degrees (SD) per pixel, lumen
6.5 um, depth 50 um, until the added length inside the region is the share asked for. **Removed lines**: whole
stretches between forks, at random.

## 2. The planted answers first

Four truths were rendered with OTHER random lines and other seeds than the candidates' and read blind with each of
the four instruments (`out/analysis_planted.md`): P1 +25 % (33.7 mm/mm2) under I1 fitted; P2 the hand layout with
every thin lumen 1 um wider (26.9) under D17 fitted; P3 -10 % (24.2) under D17 with the published B; P4 +50 %
(40.4) under I1 with the published B.

| what was read | P1 (33.7) | P2 (26.9, fatter lumens) | P3 (24.2) | P4 (40.4) | verdict |
|---|---|---|---|---|---|
| tracer's lines away from every hand line | 33.5 to 34.0 | "under 20.3" | 24.9, 25.9, 25.5, "under 20.3" | 39.0 to 39.4 | counts ADDED lines whatever the constant and the count of looks; cannot count removed lines; reads fatter lumens as fewer lines |
| tracer's precision at 1 px | 33.5 to 34.4 | "under 20.3" | 25.7 to 26.2, "under 20.3" | 39.3 to 39.9 | the same |
| bright pixels away from the hand's lines | 33.6 to 34.9 | "under 20.3" | 20.3 to 27.3 | 37.3 to 39.2 | the same, a little low at +50 % |
| L(0.20), the low end of the curve | 33.7 to 36.2 | 27.1 to 27.8 | 24.2 to 24.5 | 37.0 to 39.6 | counts line whatever the instrument AND the lumen; saturates over 35 (intervals reach 46) |
| tracer's length (L at 0.25) | 32.7 to 39.3 | 27.4 to 32.9 | 23.9 to 25.1 | 32.6 to 39.2 | as L(0.20), but leans on the constant |
| hand's lines without a tracer line | 29.4 to 31.0, or no answer | no answer | 24.1 to 24.9 | 32.8 to 36.2 | counts REMOVED lines; no use for added ones |
| floor's level | 33.5 to 38.4 | 27.6 to 31.8 | 21.6 to 24.1 | 34.5 to 39.6 | right to 1 mm/mm2 with the right constant, off by up to 6 with the wrong one, 2 high with fatter lumens |
| L(0.30) to L(0.60), the middle of the curve | 27 to 48 | 29 to over 54 | under 20 to 29 | 24 to 39 | reads the brightness of the lines (constant, looks, lumen) as length: NO counter of line |

Each cell gives the four readings (one per instrument); the intervals are +-1.5 to 2 mm/mm2 for the counters of
the first three rows.

So: lines added at random come back to within 1.5 mm/mm2 under a wrong constant and a wrong count of looks, and
removed lines come back through L(0.20). The middle of the curve does not measure length. One planted case goes
wrong in a way that matters: fatter (brighter) capillaries are read as "fewer lines than drawn" by the three
counters of added lines, because brighter lines raise the white and push crests of the floor under the cut.

## 3. The curve of visible line against the cut: real regions and their hand layouts

Chart: `sheets/curves.png` (left panel). Table 1 below; all four instruments and both parts are in
`out/analysis_regions.md`.

#### Table 1. The curve: mm/mm2 of centre line at least c W bright; mean of the 24 regions beside the fovea (real: mean and standard error)

| c | real pictures | hand layout, D17 fitted | hand layout, I1 fitted | hand layout, D17 published B | hand layout, I1 published B | -25 % (D17 fitted) | -10 % (D17 fitted) | +10 % (D17 fitted) | +25 % (D17 fitted) | +50 % (D17 fitted) | +100 % (D17 fitted) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| line in the layout |  | 26.9 | 26.9 | 26.9 | 26.9 | 20.3 | 24.2 | 29.6 | 33.7 | 40.4 | 53.8 |
| 0.20 | 24.0 (0.3) | 24.8 | 24.8 | 24.8 | 24.7 | 21.7 | 23.4 | 25.4 | 25.9 | 26.6 | 27.4 |
| 0.25 | 22.5 (0.3) | 24.0 | 23.9 | 23.7 | 23.1 | 20.1 | 22.3 | 24.6 | 25.2 | 26.1 | 27.1 |
| 0.30 | 20.4 (0.3) | 22.8 | 22.3 | 21.8 | 20.3 | 18.7 | 21.1 | 23.5 | 24.2 | 25.3 | 26.6 |
| 0.35 | 17.9 (0.3) | 20.7 | 19.7 | 18.9 | 17.0 | 16.9 | 19.2 | 21.5 | 22.3 | 23.7 | 25.4 |
| 0.40 | 15.3 (0.2) | 17.6 | 16.5 | 15.5 | 13.7 | 14.4 | 16.3 | 18.4 | 19.2 | 20.9 | 23.1 |
| 0.45 | 12.8 (0.2) | 14.2 | 13.3 | 12.4 | 10.9 | 11.7 | 13.3 | 15.0 | 15.8 | 17.6 | 19.9 |
| 0.50 | 10.6 (0.2) | 11.5 | 10.7 | 9.9 | 8.8 | 9.2 | 10.6 | 12.1 | 12.8 | 14.5 | 16.8 |
| 0.55 | 8.5 (0.1) | 9.1 | 8.6 | 8.1 | 7.2 | 7.3 | 8.5 | 9.7 | 10.3 | 11.5 | 13.7 |
| 0.60 | 6.8 (0.1) | 7.3 | 6.9 | 6.6 | 5.9 | 5.9 | 6.8 | 7.7 | 8.1 | 9.0 | 10.6 |
| 0.65 | 5.4 (0.1) | 5.8 | 5.5 | 5.3 | 4.8 | 4.7 | 5.5 | 6.0 | 6.3 | 6.9 | 8.0 |
| 0.70 | 4.2 (0.1) | 4.6 | 4.3 | 4.2 | 3.8 | 3.8 | 4.3 | 4.7 | 4.9 | 5.3 | 5.9 |

Where each part of the curve is met (mm/mm2 of layout; the hand's layouts hold 26.9):

| | D17 fitted | I1 fitted | D17, published B | I1, published B |
|---|---|---|---|---|
| L(0.20) | 25.2 [24.1, 26.3] | 25.1 [23.9, 26.3] | 25.2 [24.0, 26.3] | 25.1 [23.8, 26.3] |
| L(0.30) | 22.9 [21.9, 23.9] | 23.7 [22.6, 24.7] | 24.4 [23.2, 25.4] | 27.0 [25.6, 28.9] |
| L(0.40) | 22.2 [21.1, 23.4] | 24.4 [23.0, 25.6] | 26.5 [25.2, 27.9] | 34.3 [32.1, 36.3] |
| L(0.50) | 24.0 [22.9, 25.3] | 26.3 [25.0, 28.0] | 30.1 [28.1, 32.4] | 38.5 [35.8, 41.2] |
| L(0.60) | 24.0 [22.9, 25.6] | 26.4 [24.7, 29.8] | 29.6 [26.5, 32.9] | 40.6 [36.7, 44.3] |

Reading.
- **The low end** is the same under every instrument: the real pictures show at 0.20 W what a layout of
  25.2 mm/mm2 [23.8, 26.3] shows, 1.7 mm/mm2 less than the hand drew. The hand drew lines that the picture holds
  only dimly (section 4).
- **The curve saturates.** A layout of twice the length (+100 %, 53.8 mm/mm2) shows 27.4 mm/mm2 at 0.20 W where
  the layout as drawn shows 24.8. The length of visible line cannot count a dense bed; section 5 says why.
- **The middle** follows the instrument: under the fitted constants the hand layout renders 1.2 to 2.2 mm/mm2 too
  much line at 0.40 W, with the published constant and I1's looks 1.6 too little. By the planted case P2 this is
  the brightness of the lines, not their number, and it is why "34 to 41 mm/mm2" in the last column is no finding
  about the slab: at that length the tracer would find 1.5 to 2.0 mm/mm2 of line away from the hand's, and the
  real pictures have 0.74.
- Check part alone (7 regions; layouts 25.7): L(0.20) is met at 23.2 to 23.8 [19.9, 26.5], the same reading with
  a wider interval.

## 4. What the tracer finds on real pictures and on the renderings

#### Table 3. The tracer (cut 0.25 W) on real pictures and on renderings, held against the skeleton of the hand tracing; mean of the 24 regions (real: mean and standard error)

| | real pictures | hand layout, D17 fitted | hand layout, I1 fitted | hand layout, D17 published B | hand layout, I1 published B | -25 % (D17 fitted) | +10 % (D17 fitted) | +25 % (D17 fitted) | +50 % (D17 fitted) | +100 % (D17 fitted) |
|---|---|---|---|---|---|---|---|---|---|---|
| length found (mm/mm2) | 22.5 (0.3) | 24.0 | 23.9 | 23.7 | 23.1 | 20.1 | 24.6 | 25.2 | 26.1 | 27.1 |
| recall of the hand's lines at 1 px | 0.861 (0.004) | 0.919 | 0.911 | 0.912 | 0.894 | 0.795 | 0.913 | 0.902 | 0.886 | 0.857 |
| recall at 2 px | 0.953 (0.002) | 0.976 | 0.974 | 0.973 | 0.966 | 0.900 | 0.974 | 0.971 | 0.967 | 0.956 |
| precision at 1 px | 0.945 (0.003) | 0.959 | 0.954 | 0.956 | 0.948 | 0.938 | 0.940 | 0.916 | 0.885 | 0.840 |
| precision at 2 px | 0.978 (0.002) | 0.978 | 0.976 | 0.977 | 0.973 | 0.970 | 0.969 | 0.956 | 0.944 | 0.923 |
| hand's lines without a tracer line within 1.5 px (mm/mm2) | 2.15 (0.09) | 1.18 | 1.29 | 1.30 | 1.61 | 3.82 | 1.26 | 1.43 | 1.69 | 2.13 |
| tracer's lines more than 1.5 px from every hand line (mm/mm2) | 0.74 (0.04) | 0.69 | 0.76 | 0.72 | 0.85 | 0.86 | 1.02 | 1.46 | 2.01 | 2.87 |
| pixels over 0.25 W among those more than 2.5 px from every hand line | 0.120 (0.008) | 0.086 | 0.098 | 0.090 | 0.103 | 0.092 | 0.132 | 0.206 | 0.307 | 0.482 |
| floor level (W) | 0.183 (0.004) | 0.171 | 0.174 | 0.163 | 0.162 | 0.143 | 0.181 | 0.196 | 0.224 | 0.281 |
| floor grain (W) | 0.048 (0.001) | 0.042 | 0.044 | 0.042 | 0.043 | 0.043 | 0.043 | 0.044 | 0.051 | 0.063 |

Reading.
- **What is there beyond what the hand drew, as lines of their own: nothing that these pictures show.** The
  tracer's lines away from every hand line are 0.74 mm/mm2 in the real pictures and 0.69 to 0.85 in the renderings
  of the hand layouts as drawn; a tenth more line at random makes 1.02 to 1.11. Read on the grid: at or under the
  hand's length under every instrument, upper ends of the intervals at most 27.3 mm/mm2 (0.5 over what the hand
  drew). The precision at 1 px says the same (met at 25.5 to 26.7, upper ends 26.3 to 27.4). Both hold in the
  check part (upper ends 26.8 to 30.7 with 7 regions). The bias I know of goes the other way: a hand's stroke lies
  up to a pixel beside the crest, which makes real tracer lines count as "away" that a rendering puts exactly on
  its layout.
- **What the hand drew and the picture hardly shows:** 2.15 mm/mm2 of the hand's skeleton has no tracer line
  within 1.5 px in the real pictures, 1.2 to 1.6 in the renderings; the recall of the hand's lines is 0.861 real
  and 0.894 to 0.919 rendered. A hand connects what it knows to be one vessel; the instrument model makes every
  drawn line as bright as the next.
- **The tracer's own length** is 22.5 mm/mm2 real and 23.1 to 24.0 rendered: 84 % of what the hand drew, on real
  and on rendered pictures alike (84 and 86 to 89 %). The tracer loses the same share of a KNOWN layout, so its
  shortfall against the hand is the tracer's (twigs, merged forks, dim stretches), not capillaries that the hand
  invented.
- **Between the lines the real pictures are brighter than the renderings of the hand layouts**: 12.0 % of the
  pixels away from the hand's lines are over 0.25 W (rendered 8.6 to 10.3 %), the floor's level is 0.183 W
  (0.162 to 0.174) and its grain 0.048 W (0.042 to 0.044). Read as random lines of a capillary's lumen that is
  28.2 to 28.9 mm/mm2 [20.0, 30.7], 29.3 to 33.8 [27.4, 35.9] and 37 to 41 [30, 43]: three different lengths,
  and lines that made the floor's level would be seen by the tracer. So the excess between the lines is not
  lines as bright as capillaries standing apart; it is floor that the model lacks, or vessel that lies within a
  beam's reach of drawn lines (section 5).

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

#### Table 2a (D17 fitted). Regions of the networks, four eyes, 16 regions: what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)

| | real pictures (24) | hand layouts rendered (24) | as built | no nerve-fibre bed | thinned to 30 | thinned to 25 | thinned to 20 |
|---|---|---|---|---|---|---|---|
| everything in the slab, projected (mm/mm2) | | 26.9 | 39.8 | 35.4 | 38.3 | 34.5 | 30.3 |
| superficial capillaries, projected | |  | 27.2 | 27.2 | 25.7 | 21.9 | 17.7 |
| the same in three dimensions | |  | 31.5 | 31.5 | 29.7 | 25.2 | 20.2 |
| nerve-fibre capillaries | |  | 4.4 | 0.0 | 4.4 | 4.4 | 4.4 |
| drawn vessels | |  | 7.5 | 7.5 | 7.5 | 7.5 | 7.5 |
| L(0.20) | 24.0 | 24.8 | 24.7 (+1.7) | 24.4 (+1.1) | 24.3 (+0.9) | 23.4 (-1.4) | 22.0 (-4.5) |
| L(0.30) | 20.4 | 22.8 | 23.1 (+5.7) | 22.6 (+5.1) | 22.7 (+5.1) | 21.4 (+2.3) | 19.9 (-0.9) |
| L(0.40) | 15.3 | 17.6 | 18.5 (+6.1) | 17.7 (+5.7) | 18.1 (+6.0) | 16.9 (+3.3) | 15.8 (+1.0) |
| L(0.50) | 10.6 | 11.5 | 12.6 (+4.4) | 11.8 (+3.7) | 12.3 (+4.3) | 11.4 (+2.2) | 10.6 (+0.2) |
| L(0.60) | 6.8 | 7.3 | 7.8 (+3.6) | 7.3 (+2.3) | 7.6 (+3.4) | 7.2 (+1.6) | 6.8 (+0.0) |
| L(0.70) | 4.2 | 4.6 | 4.7 (+3.3) | 4.5 (+2.0) | 4.6 (+2.9) | 4.5 (+1.6) | 4.3 (+0.8) |
| tracer's length (0.25 W) | 22.5 | 24.0 | 24.1 (+3.5) | 23.8 (+2.9) | 23.7 (+2.8) | 22.6 (+0.3) | 21.1 (-3.0) |
| free ends of the tracer's lines per mm | 6.1 | 3.8 | 3.5 (-8.0) | 3.7 (-7.6) | 3.7 (-7.8) | 4.4 (-4.6) | 5.4 (-1.5) |
| floor level (W) | 0.183 | 0.171 | 0.215 (+3.6) | 0.201 (+2.8) | 0.207 (+3.3) | 0.190 (+0.9) | 0.169 (-2.3) |
| floor grain (W) | 0.048 | 0.042 | 0.050 (+1.0) | 0.046 (-1.9) | 0.047 (-0.3) | 0.046 (-1.3) | 0.043 (-2.7) |

#### Table 2a (I1 fitted). Regions of the networks, four eyes, 16 regions: what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)

| | real pictures (24) | hand layouts rendered (24) | as built | no nerve-fibre bed | thinned to 30 | thinned to 25 | thinned to 20 |
|---|---|---|---|---|---|---|---|
| everything in the slab, projected (mm/mm2) | | 26.9 | 39.8 | 35.4 | 38.3 | 34.5 | 30.3 |
| superficial capillaries, projected | |  | 27.2 | 27.2 | 25.7 | 21.9 | 17.7 |
| the same in three dimensions | |  | 31.5 | 31.5 | 29.7 | 25.2 | 20.2 |
| nerve-fibre capillaries | |  | 4.4 | 0.0 | 4.4 | 4.4 | 4.4 |
| drawn vessels | |  | 7.5 | 7.5 | 7.5 | 7.5 | 7.5 |
| L(0.20) | 24.0 | 24.8 | 24.5 (+1.2) | 24.1 (+0.3) | 24.1 (+0.3) | 23.3 (-1.6) | 22.0 (-4.8) |
| L(0.30) | 20.4 | 22.3 | 22.2 (+3.4) | 21.5 (+2.6) | 21.7 (+2.8) | 20.7 (+0.8) | 19.2 (-2.4) |
| L(0.40) | 15.3 | 16.5 | 17.0 (+3.1) | 16.0 (+1.7) | 16.6 (+2.7) | 15.6 (+0.5) | 14.5 (-2.0) |
| L(0.50) | 10.6 | 10.7 | 11.4 (+1.9) | 10.5 (-0.1) | 11.1 (+1.3) | 10.4 (-0.6) | 9.6 (-2.6) |
| L(0.60) | 6.8 | 6.9 | 7.0 (+0.7) | 6.6 (-0.9) | 6.9 (+0.4) | 6.5 (-1.2) | 6.3 (-2.6) |
| L(0.70) | 4.2 | 4.3 | 4.3 (+0.7) | 4.2 (-0.4) | 4.3 (+0.4) | 4.1 (-0.5) | 4.0 (-1.1) |
| tracer's length (0.25 W) | 22.5 | 23.9 | 23.7 (+2.5) | 23.3 (+1.8) | 23.3 (+1.7) | 22.3 (-0.4) | 20.8 (-3.8) |
| free ends of the tracer's lines per mm | 6.1 | 4.1 | 4.2 (-5.1) | 4.5 (-4.9) | 4.5 (-4.7) | 5.2 (-2.0) | 6.3 (+0.4) |
| floor level (W) | 0.183 | 0.174 | 0.215 (+3.7) | 0.201 (+2.8) | 0.208 (+3.4) | 0.191 (+1.1) | 0.171 (-2.0) |
| floor grain (W) | 0.048 | 0.044 | 0.049 (+1.5) | 0.048 (+0.0) | 0.048 (+0.5) | 0.047 (-0.3) | 0.044 (-1.5) |

#### Table 2b (D17 fitted). Regions of the networks, eyes 6001 and 6002 only, 8 regions: what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)

| | real pictures (24) | hand layouts rendered (24) | as built | thinned to 20 | thinned to 15 | thinned to 10 | no nerve-fibre bed | thinned to 30, no nerve-fibre bed | thinned to 25, no nerve-fibre bed | thinned to 20, no nerve-fibre bed | thinned to 15, no nerve-fibre bed | thinned to 10, no nerve-fibre bed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| everything in the slab, projected (mm/mm2) | | 26.9 | 44.0 | 32.4 | 28.4 | 25.6 | 37.5 | 34.4 | 30.1 | 25.9 | 21.9 | 19.1 |
| superficial capillaries, projected | |  | 29.4 | 17.8 | 13.9 | 11.0 | 29.4 | 26.3 | 22.1 | 17.8 | 13.9 | 11.0 |
| the same in three dimensions | |  | 34.0 | 20.2 | 15.4 | 12.1 | 34.0 | 30.3 | 25.3 | 20.2 | 15.4 | 12.1 |
| nerve-fibre capillaries | |  | 6.5 | 6.5 | 6.5 | 6.5 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| drawn vessels | |  | 7.3 | 7.3 | 7.3 | 7.3 | 7.3 | 7.3 | 7.3 | 7.3 | 7.3 | 7.3 |
| L(0.20) | 24.0 | 24.8 | 25.0 (+1.8) | 22.2 (-2.7) | 20.6 (-5.6) | 19.4 (-6.3) | 24.8 (+1.4) | 23.8 (-0.3) | 22.6 (-2.7) | 21.0 (-5.9) | 19.3 (-11.1) | 18.0 (-13.3) |
| L(0.30) | 20.4 | 22.8 | 23.7 (+5.0) | 20.3 (-0.1) | 18.5 (-2.8) | 17.1 (-4.0) | 23.1 (+4.8) | 22.1 (+3.2) | 20.5 (+0.3) | 18.6 (-3.6) | 16.6 (-9.2) | 15.1 (-12.8) |
| L(0.40) | 15.3 | 17.6 | 19.6 (+5.9) | 16.4 (+1.7) | 15.1 (-0.3) | 14.0 (-1.9) | 18.4 (+5.3) | 17.3 (+3.7) | 15.9 (+1.2) | 14.7 (-1.4) | 13.2 (-6.6) | 12.1 (-10.7) |
| L(0.50) | 10.6 | 11.5 | 13.6 (+4.9) | 11.2 (+1.2) | 10.4 (-0.3) | 9.8 (-1.5) | 12.3 (+3.9) | 11.5 (+2.5) | 10.5 (-0.1) | 9.9 (-1.9) | 9.2 (-4.9) | 8.6 (-6.6) |
| L(0.60) | 6.8 | 7.3 | 8.3 (+4.1) | 7.0 (+0.7) | 6.7 (-0.3) | 6.4 (-1.5) | 7.5 (+2.4) | 7.2 (+1.3) | 6.7 (-0.3) | 6.4 (-1.3) | 6.1 (-2.4) | 5.8 (-3.4) |
| L(0.70) | 4.2 | 4.6 | 4.8 (+3.3) | 4.3 (+0.6) | 4.2 (-0.2) | 4.0 (-0.9) | 4.5 (+1.5) | 4.4 (+0.9) | 4.2 (-0.0) | 4.1 (-0.4) | 3.9 (-1.2) | 3.8 (-1.6) |
| tracer's length (0.25 W) | 22.5 | 24.0 | 24.6 (+3.3) | 21.4 (-1.7) | 19.6 (-4.6) | 18.3 (-5.5) | 24.3 (+2.9) | 23.2 (+1.4) | 21.8 (-1.3) | 20.0 (-4.9) | 18.0 (-10.0) | 16.5 (-13.2) |
| free ends of the tracer's lines per mm | 6.1 | 3.8 | 3.1 (-8.7) | 4.7 (-2.6) | 5.9 (-0.3) | 7.6 (+1.7) | 3.3 (-8.4) | 3.8 (-7.2) | 4.7 (-4.4) | 6.2 (+0.4) | 8.0 (+4.1) | 10.2 (+5.9) |
| floor level (W) | 0.183 | 0.171 | 0.233 (+3.8) | 0.174 (-1.1) | 0.157 (-3.1) | 0.145 (-4.1) | 0.213 (+3.4) | 0.196 (+2.0) | 0.175 (-1.3) | 0.154 (-5.8) | 0.138 (-10.1) | 0.127 (-11.4) |
| floor grain (W) | 0.048 | 0.042 | 0.055 (+2.2) | 0.043 (-1.8) | 0.042 (-1.6) | 0.035 (-3.3) | 0.047 (-0.6) | 0.045 (-1.9) | 0.043 (-1.6) | 0.043 (-1.5) | 0.038 (-2.8) | 0.031 (-5.7) |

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

## 6. What the readings depend on: the assumptions, varied

On the 17 fit regions beside the fovea, D17 fitted (`out/analysis_extras.md`). "Reads" is the length that a
statistic gives on the grid of section 1 under the same instrument: a case that holds x and reads x is counted
right.

#### Table 4. variations on 17 regions beside the fovea, instrument D17 fitted: means, and (last columns) the length in mm/mm2 that a counter reads on the grid of the same instrument

| case | line in the layout | L0.20 | L0.40 | L0.50 | tracer_mm | precision_1px | tracer_only_mm | hand_only_mm | share_away_over_0.25 | floor_level | floor_grain | W | reads: L0.20 | reads: tracer_only_mm | reads: precision_1px | reads: share_away_over_0.25 | reads: floor_level | reads: L0.40 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real pictures |  | 24.25 | 15.48 | 10.54 | 22.80 | 0.946 | 0.73 | 2.24 | 0.125 | 0.189 | 0.048 | 211.87 | 25.8 | 25.8 | 25.8 | 29.8 | 31.7 | 22.6 |
| hand layout | 27.3 | 25.06 | 17.80 | 11.70 | 24.25 | 0.962 | 0.65 | 1.21 | 0.083 | 0.173 | 0.043 | 204.94 | 27.3 | 27.3 | 27.3 | 27.3 | 27.3 | 27.3 |
| thin lumens + 1 um | 27.3 | 25.08 | 19.78 | 13.57 | 24.40 | 0.965 | 0.61 | 1.12 | 0.080 | 0.181 | 0.043 | 207.24 | 27.4 | <20.7 | <20.7 | <20.7 | 29.4 | 35.9 |
| thin lumens - 1 um | 27.3 | 25.01 | 15.99 | 10.32 | 23.97 | 0.959 | 0.68 | 1.31 | 0.087 | 0.166 | 0.042 | 201.80 | 27.2 | 26.7 | 26.9 | 25.3 | 25.8 | 23.6 |
| +25 % at 6.5 um | 34.3 | 26.14 | 19.36 | 12.96 | 25.48 | 0.921 | 1.38 | 1.42 | 0.206 | 0.198 | 0.043 | 205.54 | 34.3 | 34.3 | 34.3 | 34.3 | 34.3 | 34.3 |
| +50 % at 6.5 um | 41.1 | 26.91 | 21.09 | 14.58 | 26.42 | 0.890 | 1.94 | 1.72 | 0.305 | 0.227 | 0.051 | 205.86 | 41.1 | 41.1 | 41.1 | 41.1 | 41.1 | 41.1 |
| +100 % at 6.5 um | 54.8 | 27.47 | 23.30 | 17.02 | 27.26 | 0.848 | 2.72 | 2.16 | 0.476 | 0.286 | 0.065 | 206.88 | 54.8 | 54.8 | 54.8 | 54.8 | 54.8 | 54.8 |
| +50 % at 4.5 um | 41.1 | 26.41 | 19.63 | 13.37 | 25.81 | 0.911 | 1.59 | 1.52 | 0.249 | 0.216 | 0.047 | 205.19 | 36.7 | 36.8 | 36.5 | 37.2 | 38.6 | 35.3 |
| +100 % at 4.5 um | 54.8 | 27.15 | 21.48 | 14.97 | 26.76 | 0.878 | 2.18 | 1.76 | 0.405 | 0.261 | 0.065 | 206.07 | 46.9 | 45.2 | 45.0 | 49.1 | 49.2 | 43.5 |
| +50 % at 3.5 um | 41.1 | 26.22 | 19.17 | 12.85 | 25.46 | 0.927 | 1.26 | 1.30 | 0.205 | 0.210 | 0.046 | 205.15 | 35.0 | 33.1 | 33.1 | 34.2 | 37.1 | 33.3 |
| +100 % at 3.5 um | 54.8 | 26.68 | 20.38 | 13.95 | 26.13 | 0.904 | 1.70 | 1.55 | 0.330 | 0.246 | 0.061 | 205.82 | 39.1 | 38.1 | 37.9 | 43.1 | 45.6 | 38.3 |
| a second capillary under 50 % of the lines | 40.3 | 25.23 | 20.19 | 14.27 | 24.49 | 0.965 | 0.63 | 1.09 | 0.082 | 0.177 | 0.042 | 205.82 | 28.3 | <20.7 | <20.7 | <20.7 | 28.5 | 37.5 |
| a second capillary under every line | 53.1 | 25.40 | 22.26 | 16.48 | 24.73 | 0.967 | 0.59 | 0.97 | 0.080 | 0.182 | 0.042 | 207.24 | 29.2 | <20.7 | <20.7 | <20.7 | 29.7 | 48.3 |
| hand layout, floor without growth | 27.3 | 23.66 | 17.48 | 11.49 | 23.40 | 0.993 | 0.08 | 1.20 | 0.001 | 0.109 | 0.022 | 204.94 | 24.7 | <20.7 | <20.7 | <20.7 | <20.7 | 26.7 |
| hand layout, no floor | 27.3 | 23.58 | 17.36 | 11.44 | 23.30 | 0.994 | 0.07 | 1.22 | 0.001 | 0.088 | 0.000 | 204.94 | 24.5 | <20.7 | <20.7 | <20.7 | <20.7 | 26.4 |
| +25 %, floor without growth | 34.3 | 25.05 | 19.01 | 12.72 | 24.77 | 0.942 | 0.95 | 1.41 | 0.123 | 0.143 | 0.022 | 205.36 | 27.3 | 29.9 | 30.5 | 29.7 | <20.7 | 32.5 |
| +25 %, no floor | 34.3 | 25.01 | 18.95 | 12.66 | 24.73 | 0.942 | 0.94 | 1.44 | 0.122 | 0.133 | 0.020 | 205.36 | 27.2 | 29.8 | 30.4 | 29.6 | <20.7 | 32.1 |

#### Table 5. the real pictures of 17 regions read on the grid of D17 fitted as fitted and with 0.2 px more smoothing after the merge

| statistic | real | hand layout rendered, as fitted | with more smoothing | met at, as fitted [95 %] | met at, with more smoothing [95 %] |
|---|---|---|---|---|---|
| L0.20 | 24.25 | 25.06 | 24.83 | 25.8 [25.1, 26.5] | 26.1 [25.3, 27.0] |
| L0.30 | 20.60 | 23.09 | 22.89 | 23.4 [22.7, 24.2] | 23.6 [22.8, 24.6] |
| L0.40 | 15.48 | 17.80 | 17.02 | 22.6 [21.5, 23.6] | 24.2 [23.0, 25.2] |
| L0.50 | 10.54 | 11.70 | 10.74 | 23.8 [22.6, 25.1] | 26.8 [25.4, 28.4] |
| tracer_mm | 22.80 | 24.25 | 24.05 | 25.1 [24.4, 25.7] | 25.2 [24.5, 25.9] |
| precision_1px | 0.946 | 0.962 | 0.954 | 25.8 [25.3, 30.7] | 26.8 [26.2, 27.4] |
| tracer_only_mm | 0.73 | 0.65 | 0.75 | 25.8 [20.9, 28.5] | <20.7 [20.4, 27.6] |
| hand_only_mm | 2.24 | 1.21 | 1.50 | 24.9 [24.4, 39.7] | 34.5 [32.8, 36.5] |
| share_away_over_0.25 | 0.125 | 0.083 | 0.108 | 29.8 [28.5, 31.2] | 28.3 [20.6, 29.7] |
| floor_level | 0.189 | 0.173 | 0.205 | 31.7 [30.4, 32.9] | 24.4 [23.4, 25.3] |
| floor_grain | 0.048 | 0.043 | 0.047 | 38.3 [36.4, 40.8] | 39.2 [23.5, 55.6] |

Reading.
- **The lumen of a capillary** (every thin lumen 1 um wider or narrower; 27.3 mm/mm2): L(0.20) reads 27.4 and
  27.2: the low end of the curve does not see the lumen. The floor's level reads 29.4 and 25.8, and the middle
  of the curve (L(0.40)) 35.9 and 23.6: both read one micrometre of lumen as 1.5 to 9 mm/mm2 of line.
- **Thin capillaries do not hide.** Half as much line again at a lumen of 4.5 um (41.1 mm/mm2) reads 36.5 to
  38.6 in every counter, at 3.5 um 33.1 to 37.1; as much again at 3.5 um (54.8) reads 37.9 to 45.6. A capillary
  would have to be much thinner than 3.5 um, or without flow, to go unseen as a line.
- **A second capillary under a drawn one is not seen by any counter.** Under half the lines (40.3 mm/mm2) L(0.20)
  reads 28.3, the floor's level 28.5 and the tracer's lines away from the hand's "under 20.7"; under every line
  (53.1 mm/mm2) 29.2, 29.7 and the same. Only the middle of the curve moves (L(0.40) 20.2 and 22.3 against 17.8),
  and one micrometre of lumen moves it as much as a second capillary under half the lines (19.8). So how much
  length lies under drawn lines can be read only by someone who knows the lumen and the constant.
- **The floor decides what the counters of added lines say.** With the export's floor but without its growth
  with the tissue (scale_per_um 0), the rendering of the hand layout has 0.08 mm/mm2 of tracer lines away from the
  hand's (0.65 with the export's floor; real 0.73), 0.1 % of bright pixels away (8.3 %; real 12.5 %), a precision
  of 0.993 (0.962; real 0.946) and a floor level of 0.109 W (0.173; real 0.189). So what the tracer finds away
  from the hand's lines in a rendering is crests of the floor's noise, and "nothing beyond what the hand drew"
  (section 4) holds only if the real floor is as grainy as the export's. Under the floor without growth the same
  real pictures read as 30.3 (L(0.20)), 32.5 (tracer's lines away), 33.7 (precision) and 34.4 mm/mm2 (bright
  pixels away): a tenth to a quarter more than the hand drew (two points of the grid only: the hand layout and
  +25 %), and no amount of line reaches the real floor's level or grain. Stage 2 found the floor without growth
  too smooth on vessel-free tissue and the export's growth too strong, so the truth lies between these readings.
- **More smoothing** (0.2 px after the merge, which stage 1 found the ridge widths to ask for): L(0.20) is met at
  26.1 for 25.8, the tracer's length at 25.2 for 25.1, the precision at 26.8 for 25.8, the bright pixels away at
  28.3 for 29.8. The floor's level is met at 24.4 for 31.7: smoothing lifts the floor of a rendering by 0.03 W.
  The counters of line hold under the blur; the floor's level, as a measure of content, does not.

So of the statistics, only the low end of the curve and the tracer's length count line without leaning on the
lumen, the constant, the count of looks or the blur; they lean on the floor's noise (25 to 26 mm/mm2 with the
export's floor, 30 without its growth) and on the arrangement (section 5). The floor's level leans on
everything.

## 7. The answer

### 7.1 Too dense a pattern, too sparse a hand, or another slab?

- **The hand is not too sparse for what a hand can draw.** It drew every line that stands apart in these pictures,
  and 1.7 mm/mm2 that the pictures hold only dimly; by the counters of added lines there is at most 0.5 mm/mm2
  more with the export's floor, and a tenth to a quarter more (30 to 34 mm/mm2) if the floor has no growth with
  the tissue. But a hand's count, like a tracer's, is a count after merging at about 30 um: it would draw the
  pattern's 39.8 mm/mm2 as 28.1. **The 24 to 27 mm/mm2 of the tracings are no measure of what the slab holds, and
  the pattern's density cannot be held against them.**
- **Whether the pattern is too dense hangs on the floor.** With the export's floor the pattern as built
  (39.8 mm/mm2 in the slab) gives 0.4 to 1.7 standard errors too much line at a fifth of white and a level between
  the lines that is 1.7 to 3.7 too high; thinned to 25 it meets the pictures (every statistic of Table 2a but the
  free ends within 1.6 under I1 fitted), thinned to 20 it shows too little line (4.5 to 5.0). With the same floor without its
  growth with the tissue the pattern AS BUILT meets the pictures (line at 0.20 W 0.1 to 1.0 standard errors
  under, tracer's length 0.9 to 2.2 over, floor's level 1.2 to 1.6 under; D17 and I1 fitted, 16 regions; the
  middle of the curve stays over, by 2.3 standard errors under I1 fitted and 4.7 to 5.5 under D17 fitted, as it
  does for the hand layouts) and thinned to 25 it is too sparse (4.0 to 4.6 under in line, 6.3 to 6.7 in the
  floor's level). Stage 2 found the
  floor without growth too smooth on vessel-free tissue (here its grain is 0.026 W against a real 0.048) and the
  export's growth too strong, so the truth lies between: **the pattern's mean is at the upper edge of what these
  pictures allow, not outside it by a factor.** Eye 6001 alone (48 mm/mm2: 36 of superficial capillaries in three
  dimensions with 8 of nerve-fibre capillaries) is over under both floors (floor's level 0.256 and 0.226 W
  against 0.183; L(0.40) 20.4 and 20.0 against 15.3; D17 fitted). The constant matters as well: under I1's looks
  with the published constant the two densest eyes as built (44 mm/mm2) are within 1.2 standard errors of the
  real pictures from 0.20 to 0.40 W (2.6 over in the floor's level, 2.4 to 3.1 under above 0.50 W).
- **The slab is not another slab**, as far as the pattern's own beds can say (Table 2c, eyes 6001 and 6002). With
  its lower border at 62 um (the upper half of the superficial bed; 27.1 mm/mm2) the picture has far too little
  line under all four instruments (L(0.20) 18.8 to 19.0, 7.5 to 8.4 standard errors under the real 24.0, and
  twice the free ends); with the border at 130 um (the intermediate bed inside; 72.7 mm/mm2) far too much
  (L(0.20) 27.2 to 27.6, 6.8 to 9.8 over; floor's level 0.29 to 0.35 W against 0.183). The border at 102 um,
  between the two beds, is the one of the three that the pictures allow. This says that the real slab does not
  hold a second bed as dense as the pattern's intermediate one; it does not say where a device cuts.

#### Table 2c (D17 fitted). Regions of the networks, eyes 6001 and 6002 only, 8 regions: other lower borders of the slab: what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)

| | real pictures (24) | hand layouts rendered (24) | as built | as built, slab to 62 um | as built, slab to 130 um |
|---|---|---|---|---|---|
| everything in the slab, projected (mm/mm2) | | 26.9 | 44.0 | 27.1 | 72.7 |
| superficial capillaries, projected | |  | 29.4 | 13.0 | 29.4 |
| the same in three dimensions | |  | 34.0 | 16.4 | 34.0 |
| nerve-fibre capillaries | |  | 6.5 | 6.5 | 6.5 |
| drawn vessels | |  | 7.3 | 7.3 | 7.3 |
| L(0.20) | 24.0 | 24.8 | 25.0 (+1.8) | 18.9 (-7.8) | 27.6 (+9.8) |
| L(0.30) | 20.4 | 22.8 | 23.7 (+5.0) | 15.9 (-6.4) | 27.2 (+17.6) |
| L(0.40) | 15.3 | 17.6 | 19.6 (+5.9) | 12.8 (-4.8) | 24.7 (+18.7) |
| L(0.50) | 10.6 | 11.5 | 13.6 (+4.9) | 9.4 (-2.9) | 18.8 (+13.1) |
| L(0.60) | 6.8 | 7.3 | 8.3 (+4.1) | 6.4 (-1.2) | 11.9 (+9.9) |
| L(0.70) | 4.2 | 4.6 | 4.8 (+3.3) | 4.2 (-0.1) | 6.4 (+8.2) |
| tracer's length (0.25 W) | 22.5 | 24.0 | 24.6 (+3.3) | 17.4 (-7.8) | 27.5 (+12.7) |
| free ends of the tracer's lines per mm | 6.1 | 3.8 | 3.1 (-8.7) | 11.8 (+5.3) | 1.9 (-14.3) |
| floor level (W) | 0.183 | 0.171 | 0.233 (+3.8) | 0.143 (-5.2) | 0.351 (+14.9) |
| floor grain (W) | 0.048 | 0.042 | 0.055 (+2.2) | 0.035 (-4.5) | 0.073 (+8.7) |

#### Table 2d (D17 fitted). Regions of the networks, four eyes, 16 regions, under the export's floor WITHOUT its growth with the tissue (the column of the hand layouts is under the export's floor as it is): what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)

| | real pictures (24) | hand layouts rendered (24) | as built | thinned to 25 | thinned to 20 |
|---|---|---|---|---|---|
| everything in the slab, projected (mm/mm2) | | 26.9 | 39.8 | 34.5 | 30.3 |
| superficial capillaries, projected | |  | 27.2 | 21.9 | 17.7 |
| the same in three dimensions | |  | 31.5 | 25.2 | 20.2 |
| nerve-fibre capillaries | |  | 4.4 | 4.4 | 4.4 |
| drawn vessels | |  | 7.5 | 7.5 | 7.5 |
| L(0.20) | 24.0 | 24.8 | 23.9 (-0.1) | 22.1 (-4.0) | 20.3 (-8.5) |
| L(0.30) | 20.4 | 22.8 | 22.7 (+4.7) | 20.9 (+1.2) | 19.2 (-2.6) |
| L(0.40) | 15.3 | 17.6 | 18.2 (+5.5) | 16.5 (+2.6) | 15.3 (-0.0) |
| L(0.50) | 10.6 | 11.5 | 12.3 (+4.0) | 11.2 (+1.8) | 10.4 (-0.6) |
| L(0.60) | 6.8 | 7.3 | 7.7 (+3.4) | 7.1 (+1.3) | 6.7 (-0.4) |
| L(0.70) | 4.2 | 4.6 | 4.7 (+3.0) | 4.4 (+1.6) | 4.3 (+0.6) |
| tracer's length (0.25 W) | 22.5 | 24.0 | 23.6 (+2.2) | 21.8 (-1.5) | 20.0 (-5.5) |
| free ends of the tracer's lines per mm | 6.1 | 3.8 | 2.5 (-12.9) | 3.0 (-11.4) | 3.4 (-9.7) |
| floor level (W) | 0.183 | 0.171 | 0.169 (-1.2) | 0.133 (-6.3) | 0.107 (-11.7) |
| floor grain (W) | 0.048 | 0.042 | 0.026 (-9.8) | 0.022 (-33.0) | 0.022 (-32.8) |

#### Table 2d (I1 fitted). Regions of the networks, four eyes, 16 regions, under the export's floor WITHOUT its growth with the tissue (the column of the hand layouts is under the export's floor as it is): what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)

| | real pictures (24) | hand layouts rendered (24) | as built | thinned to 25 | thinned to 20 |
|---|---|---|---|---|---|
| everything in the slab, projected (mm/mm2) | | 26.9 | 39.8 | 34.5 | 30.3 |
| superficial capillaries, projected | |  | 27.2 | 21.9 | 17.7 |
| the same in three dimensions | |  | 31.5 | 25.2 | 20.2 |
| nerve-fibre capillaries | |  | 4.4 | 4.4 | 4.4 |
| drawn vessels | |  | 7.5 | 7.5 | 7.5 |
| L(0.20) | 24.0 | 24.8 | 23.5 (-1.0) | 21.8 (-4.6) | 20.0 (-9.0) |
| L(0.30) | 20.4 | 22.3 | 21.6 (+2.3) | 19.9 (-0.9) | 18.3 (-4.4) |
| L(0.40) | 15.3 | 16.5 | 16.5 (+2.3) | 15.1 (-0.5) | 13.9 (-3.4) |
| L(0.50) | 10.6 | 10.7 | 11.0 (+1.2) | 10.0 (-1.5) | 9.3 (-3.8) |
| L(0.60) | 6.8 | 6.9 | 6.9 (+0.4) | 6.4 (-1.8) | 6.1 (-3.3) |
| L(0.70) | 4.2 | 4.3 | 4.3 (+0.5) | 4.1 (-0.8) | 4.0 (-1.3) |
| tracer's length (0.25 W) | 22.5 | 23.9 | 23.0 (+0.9) | 21.2 (-2.5) | 19.5 (-6.4) |
| free ends of the tracer's lines per mm | 6.1 | 4.1 | 3.2 (-9.5) | 3.8 (-7.4) | 4.2 (-6.1) |
| floor level (W) | 0.183 | 0.174 | 0.166 (-1.6) | 0.132 (-6.7) | 0.107 (-12.1) |
| floor grain (W) | 0.048 | 0.044 | 0.027 (-9.0) | 0.023 (-31.3) | 0.023 (-31.3) |

### 7.2 The range that these pictures allow

For the regions beside the fovea (0.5 to 1.4 mm), everything in the superficial slab (capillaries of the
superficial bed and of the nerve fibre layer, and the drawn vessels), projected length per area:

| what is asked | what the pictures say | how sure |
|---|---|---|
| line that stands apart (centre lines merged at 30 um) | **24 to 28 mm/mm2**: the tracings hold 25.4 by this measure (26.9 as drawn), and the pictures show at a fifth of white what 25.2 [23.8, 26.3] mm/mm2 of the tracings show (24.0 after merging); the networks that meet the pictures hold about 27 to 28 after merging (read between two networks); up to 29 if the floor has no growth | sure to about 1.5 mm/mm2 with the export's floor: four planted truths came back under wrong instruments, the fit and the check part agree, and lumen, constant, looks and blur do not move it |
| everything in the slab, if its vessels stand apart as a hand draws them | **25 to 27 mm/mm2** with the export's floor; 30 to 34 with the floor without growth | as sure as the floor |
| everything in the slab, if it is arranged like round 3's pattern | **33 to 39 mm/mm2** with the export's floor (L(0.20) met at 36.9 to 39.0 [33.9, 39.8], tracer's length at 34.2 to 39.2, floor's level at 32.9 to 36.5; without the nerve-fibre bed 2 to 4 less); **about 40** with the floor without growth (as built meets the pictures, thinned to 25 does not) | the intervals end at the densest network tried; the published constant allows 2 to 4 more |
| a second capillary under drawn lines | **not bounded**: one under every line (twice the length) changes no counter and reads as 1.5 um more lumen | cannot be told from the lumen and the constant |
| all together | **25 to about 40 mm/mm2 projected**; the pictures do not decide inside it | the lower end is a count; the upper end is where the tried networks end |

In capillaries: the drawn vessels take 7.5 mm/mm2 in the networks (the hand layouts hold 7.7 in stretches whose
ridge is wide), so 25 to 40 in the slab are 17 to 32 mm/mm2 of capillary projected. The pattern's superficial
capillaries are 1.16 times as long in three dimensions as in projection; whether real ones are is not known.

What it depends on, in the order of what it moved:
1. **The arrangement** (how much of the length lies within 30 um of other line, or under it): 12 to 14 mm/mm2.
2. **The floor's noise**: 5 to 8 mm/mm2 in the counters of added lines, and the difference between "thin the
   pattern to 25" and "leave it as built".
3. **The instrument's constant and count of looks**: nothing in the low end of the curve (25.1 to 25.2 under all
   four); 2 to 4 mm/mm2 in the floor's level; everything in the middle of the curve (22 to 41).
4. **The lumen of a capillary**: nothing in the low end (27.4 and 27.2 for 27.3); 2 mm/mm2 per um in the floor's
   level; 4 to 9 per um in the middle of the curve.
5. **The blur**: 0.3 mm/mm2 in the low end; 7 in the floor's level.
6. **The slab's borders**: decisive if they were wrong (27 or 73 mm/mm2 in the slab), and the pictures reject both
   other borders.

### 7.3 What the capillary specification's target for the superficial slab should say

1. **Not a number taken from tracings.** "Hand tracings hold 24 to 25 mm/mm2" is true of lines that stand 30 um
   apart and says nothing against 33 to 40 mm/mm2 of capillary. If the specification wants a target that tracings
   can check, it is this: **the projected centre lines of everything in the slab, merged at 30 um
   (`code/merged.py`), hold 24 to 28 mm/mm2 at 0.5 to 1.4 mm from the fovea.** The pattern as built holds 28.1
   (27.6 without its nerve-fibre bed): at the upper edge, not outside.
2. **The length itself, marked as not decided by pictures:** with the pattern's own arrangement the pictures are
   met at 33 to 39 mm/mm2 in the slab under the export's floor and at about 40 under the floor without growth.
   Beside 4.4 of nerve-fibre capillaries and 7.5 of drawn vessels that is 20 to 28 mm/mm2 of superficial
   capillaries projected, **24 to 32 in three dimensions**. The four eyes hold 28.9 to 36.3 there (mean 31.5).
   So the target should read: superficial capillaries 24 to 32 mm/mm2 in three dimensions, and the sum of
   everything in the slab 33 to 40 projected. The present "33 to 40" for the superficial capillaries alone, with
   9 of nerve-fibre capillaries and 8 of drawn vessels on top, is what eye 6001 has (48 in the slab), and that is
   over under either floor.
3. **The nerve-fibre bed counts for less than its length**: on eyes 6001 and 6002 its 6.5 mm/mm2 are worth 2.4 to
   4.3 mm/mm2 of other line to the picture. These pictures cannot say how much of it a real slab holds.
4. **Floor and density must be set together.** The export's floor was fitted on the floor between the
   capillaries of rendered networks (the renderer's README: level, grain and black share in the ring), so a
   denser network asks for a weaker floor and the other way round (section 6 and 7.1). A floor measured on
   vessel-free tissue would break the circle.
5. **What a picture can be held to** (for the judging, not for the bed): the real regions beside the fovea show
   24.0 (SE 0.3) mm/mm2 of line at 0.20 W and 22.5 (0.3) at 0.25 W. With the export's floor the network thinned to
   25 shows 23.3 to 23.4 and 22.3 to 22.6, as built 24.5 to 24.7 and 23.7 to 24.1; with the floor without growth
   as built 23.5 to 23.9 and 23.0 to 23.6.

### 7.4 What would decide

- **A count in depth instead of a projection.** Two capillaries that are one line in an en face picture are two
  lumens in a B-scan wherever they lie more than the axial resolution apart. Counting flow profiles per mm of
  B-scan inside the superficial slab gives the projected length per area directly (pi / 2 times the profiles per
  unit length of the cut, for directions that are even in the plane), without merging. The project holds one raw
  volume with the fovea (the raw-volume experiment's, one eye, a research system, 5.2 um per A-line). That the
  count can be made there is a hypothesis: I did not open the volume.
- **Published counts on flat mounts** (confocal microscopy of the perifoveal plexuses, length per area by layer).
  Not looked up in this stage.
- **A picture of finer grain** at the same place (adaptive optics, 3 um pixels): at a merge distance of 10 um the
  tracings' arrangement holds 26.6 mm/mm2 and the pattern's 36.4, which a tracing on such a picture would tell
  apart.
- **The floor, measured where there is no vessel**: with the floor's grain on vessel-free tissue of the same
  export known (stage 2 began this on ROSE-1), the lines away from the hand's become a count of what the hand did
  not draw, and the choice between "thinned to 25" and "as built" is made.

## 8. What was not done

- **No test part was opened**: Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500. ROSE-1 was not read at all in
  this stage (the question was asked of the hand-traced regions, and the time went there), so nothing was written
  under `octa/restricted/`.
- Only the AngioVue. Nothing for the Triton or the PLEX Elite, and nothing for the deep slab.
- No number of the instrument was fitted or changed, and no measure was changed. The four instruments are
  stage 2's two fitted forms and the same with the published constant; the specification's log-normal form and the
  form that follows the light were not rendered.
- One seed for every region and case. The spread between acquisitions was not measured (the second seed was
  dropped when the variations were trimmed for time), so every standard error is the spread between regions.
- The standard errors treat the 24 regions as independent. They are cut from about six scans, five regions a
  scan; the files do not say which regions share an eye, and I did not correct for it. Intervals may be too narrow
  by a factor of up to two.
- Where Giarratano's regions lie in their scans is my reading of the pictures (a central region and its four
  neighbours), not a record. The network regions are placed by that reading.
- The variations of section 6 ran on the 17 fit regions beside the fovea and under D17 fitted only. Dropped for
  time: added lines of another length, removal of the dimmest stretches, the layouts with one lumen for every thin
  line. The reading under the floor without growth rests on two points of the grid.
- The second network phase (thinning to 15 and 10, and the family without the nerve-fibre bed) and the other slab
  borders ran on eyes 6001 and 6002 only; the networks under the floor without growth under the two fitted
  instruments only.
- Added lines were placed at random. Lines that follow the bed's own pattern (a second mesh between the first) were
  not tried; the networks stand in for that case.
- The merge distance of 30 um for "what a tracing can hold" is my choice (three pixels); I did not measure at what
  distance a hand, or the tracer, stops drawing two lines. The table gives 10 and 20 um beside it.
- The lumen classes of the hand layouts (19.2, 3.5, 4.2 mm/mm2) lean on stage 1's ridge-width rule, which reads
  11 to 22 % of planted capillaries fat.
- No floor between the export's and the one without growth was tried, and no other law of a cell.
- Published counts from histology were not looked up, and the raw volume was not opened: section 7 names them
  as what would decide, and that they can is a hypothesis.
- I looked at the real regions (the sheet) and at the chart; I made no sheet of renderings, so nothing here rests
  on how a rendering looks.

## 9. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/forms/content/`.

- `content_answer.md`: this answer. `log.md`: the running log (23:50 to the end, UTC).
- `sheets/curves.png`: the chart (numbers only). `sheets/real_regions_1_to_30.png`: the 30 development regions of
  Giarratano as pictures (no ROSE image anywhere).
- `code/content.py` (measures, added and doubled lines, the instruments), `run_regions.py`, `run_networks.py`,
  `thin.py` (thinning and its planted test), `merged.py`, `analyse.py`, `tables.py`, `chart.py`, `assemble.py`,
  `run.sh` and the queues. The colleagues' code in `octa/forms/code` and `octa/forms/fit/code` is imported and
  was not changed.
- `out/regions.jsonl` (one row per region, case, instrument, floor: real pictures, renderings, planted truths),
  `out/networks.jsonl` (one row per network region, variant and instrument, with what the region holds and the
  record of its thinning), `out/networks_whole_field_6001.jsonl` (the same regions cut from whole fields, for the
  test of the region method), `out/merged.json` (and `out/merged_grid_2p5um.json`, the first grid),
  `out/test_merged.json`, `out/hand_layout_lengths.json`, `out/test_thin.json`.
- `out/analysis_regions.md` / `.json` (every statistic, three parts, four instruments), `out/analysis_planted.md`
  / `.json`, `out/analysis_networks.md` / `.json`, `out/analysis_extras.md` / `.json`, `out/answer_tables.md`.
- Nothing was written under `octa/restricted/`: this stage read no ROSE-1 file.
