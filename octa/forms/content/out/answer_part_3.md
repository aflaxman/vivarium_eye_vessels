## 6. What the readings depend on: the assumptions, varied

On the 17 fit regions beside the fovea, D17 fitted (`out/analysis_extras.md`). "Reads" is the length that a
statistic gives on the grid of section 1 under the same instrument: a case that holds x and reads x is counted
right.

@@EXTRAS@@

@@BLUR@@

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
