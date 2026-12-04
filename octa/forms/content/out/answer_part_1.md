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

@@TABLE1@@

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

@@TABLE3@@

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
