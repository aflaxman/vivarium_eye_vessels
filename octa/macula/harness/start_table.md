# Where the network as specified stands: the starting line of the macula study

Written by `./py.sh start_table.py` on 03 December 2026, 17:51 UTC from the results of `measure.py --final` under
`harness/out/`. Every number here, in the sentences and in the tables, is read from those files and from
`real_reference.json`; the words between the numbers were written for these results. Rows, definitions, the
file behind every real value and what a row cannot say: `README.md`, section 4. One eye (seed 6001), one
field (3 x 3 mm at the fovea), superficial slab. There is no score: each quantity stands by itself, the
real value beside the network's, measured by one code.

## In short

Each line is rows of the table below, none a score; form VL, two acquisitions.

1. Both networks are closed where real pictures are open: closed share at the cut that leaves 15 mm/mm2 of
   line 0.265 to 0.319 against 0.089 (0.035) and 0.158 (0.045) real (AngioVue and Triton). The bed generator stands
   where sprouts stands: no continuity measure separates the two on both devices.
2. The probe (no drawn vessel under 15 um, no bed of the nerve fibre layer) brings that share to 0.114 to 0.176.
   It leaves 25.0 to 26.0 vessels that stand out on the 1.2 mm circle where real pictures have 13.7 and 15.5,
   7.5 to 9.5 spokes there against 4.0 and 3.6, and in sprouts fewer links than real (0.227 and 0.242 against
   0.312 (0.026) and 0.311 (0.029)).
3. Alignment between strands is negative in both networks (-0.201 to -0.156) and positive in real pictures
   (0.187 (0.105) and 0.094 (0.128)); the probe of the bed generator keeps it negative. This row moved with neither of the
   two open numbers of the instrument (sections 5 and 6).
4. Flow by the specification's solver: the solve needs 58 and 64 mmHg at the arterial roots where the tree
   has 46; the spread of capillary speed in the superficial and the intermediate bed (F4), the share of slow
   capillaries in every bed (F5) and the venous roots that give blood (F8) lie outside the specification's
   tolerances in both networks.
5. Rules: both builders give the same tissue in three fields (0 and 0 differing pieces).
6. The instrument: rows read at a fixed share of white (rater's closed share, the cut, length of line at
   0.5 W, floor, tracer) move with the overlap constant that is to be fitted again; the rows at equal
   length of line, the alignment and the spokes did not, on the AngioVue. On Triton the closed share at
   equal length holds at a coefficient of variation of a look of 0.41 and gives way at 0.86 (0.319 -> 0.294 -> 0.187
   in sprouts), the two values the verification derives for a number that nobody has fitted.

## 1. The columns

- **real, or what is published.** For the continuity measures the median over the real scans with the SD
  between eyes in brackets; for the two counters the mean +- SD between pictures. AngioVue: ROSE-1, the 30
  scans of the training folders (numbers only; Ma et al. 2021). Triton: OCTAGON, 36 healthy eyes. For
  network and flow: what is published or what the specification asks, as README section 4 names it.
- **sprouts 6001 as delivered**: `octa/round2/sprouts/networks/eye6001_3mm_fovea`, the design of round 2
  as it was delivered (155,542 pieces, 10,966 of them rows of the node table).
- **bed generator, eye 6001**: the bed generator this study builds on (`octa/macula/bed_proto_snapshot`:
  round 3's combined pattern as delivered at 15:14), built here for the same eye (155,155 pieces; piece
  for piece the network its builder delivered as `octa/round3/combined/networks/eye6001_3mm_fovea`).
- **its probe** (after each): the same network drawn without the drawn vessels under 15 um of lumen and
  without the bed of the nerve fibre layer (`--probe no_nfl+drawnlt15`). A probe is no design: a wide vessel
  ends where its thin continuation was taken, and what is left out carries no blood. Pictures only.
- **SD of one acquisition**: what two pictures of one network differ by, pooled over the four columns (two
  acquisitions each: four degrees of freedom, so the SD itself is known to about a third). A cell is the
  mean of two acquisitions, so two cells differ by about one such SD by chance alone; less than twice that
  between two columns is nothing. In quick mode (one acquisition each) less than three times is nothing.

## 2. How to read it

1. The instrument is the chain of the continuity experiment in its two proposed forms (VL: looks by the
   height of the lumen and the law of the decorrelation estimate; VLB: the same with red cells as trains).
   The verification of that experiment (`octa/continuity/verify/verify_answer.md`, 16:46) lets both changes
   stand "as start values of a fit" and finds that the overlap constant has to be fitted again with them: a
   lone capillary is now 22 % (AngioVue) and 13 % (Triton) dimmer against a wide vessel than was fitted.
   Until then **a design is to be held first to the rows read at equal length of line** (closed share at the
   cut that leaves 15 mm/mm2, links at 14 mm/mm2, largest piece at 15 mm/mm2), to the alignment and to the
   spokes. The rater's closed share, the cut itself, the length of line at 0.5 W, the tracer, floor and
   grain and the counts of bright lines at a share of the plateau read brightness against white and move
   with that constant.
2. Triton's coefficient of variation of a look (0.35) has no derivation; section 5 gives the Triton rows at
   0.41 and at 0.86, the two values the verification derives for a device with four repeats, and they move
   far. The AngioVue's 0.60 holds on a real volume; section 6 gives its rows at two other overlap constants.
   Of the two devices the AngioVue is the one whose rows stand on firmer numbers of the instrument.
3. This is one eye, and by the experiment's own account (not checked here) the most closed of its four.
   The SD between real eyes (in brackets in the real column) is the measure of what one eye may differ by.
4. Nobody looked at a picture for this table, no person and no model: the harness keeps numbers.

## 3. What the table says, quantity by quantity

Form VL unless said; of two numbers the first is the AngioVue, the second Triton; "SDs" are SDs between
real eyes (or pictures) from the real median (or mean).

**Pictures of the two networks as they are**

- Closed share at the cut that leaves 15 mm/mm2 of line: real 0.089 (0.035) and 0.158 (0.045); sprouts 0.265 and 0.319
  (+5.1 and +3.6 SDs); the bed generator 0.288 and 0.301 (+5.8 and +3.2 SDs). With trains (VLB):
  0.246 and 0.264; 0.279 and 0.275. Both networks are closed where real pictures are open.
- The cut that leaves 15 mm/mm2: real 0.326 (0.042) and 0.341 (0.025); sprouts 0.381 and 0.391 (+1.3 and +2.1 SDs), the bed generator
  0.384 and 0.396 (+1.4 and +2.2 SDs): 15 mm/mm2 of line are left at a higher cut than in real pictures.
- Links at 14 mm/mm2: real 0.312 (0.026) and 0.311 (0.029); sprouts 0.391 and 0.375 (+3.1 and +2.2 SDs), the bed generator
  0.384 and 0.390 (+2.8 and +2.7 SDs): more of the bright line lies between two forks than in real pictures.
- Largest piece at 15 mm/mm2: real 0.110 (0.042) and 0.096 (0.045); sprouts 0.107 and 0.135 (-0.1 and +0.9 SDs), the bed generator
  0.116 and 0.147 (+0.1 and +1.1 SDs). One acquisition alone scatters by 0.015 to 0.056 (the four tables below):
  on one eye this row decides little.
- Alignment between strands: real 0.187 (0.105) and 0.094 (0.128); sprouts -0.164 and -0.156 (-3.3 and -2.0 SDs), the bed generator
  -0.201 and -0.175 (-3.7 and -2.1 SDs). The number is the signed root of the mean of cos 2(angle between
  two strands of a block): as a mean, real +0.035 and +0.009, sprouts -0.027 and -0.024, the bed
  generator -0.040 and -0.031. Real strands of a block run a little more along each other than
  chance would have it, the networks' a little more across each other.
- Rater's closed share: real 0.008 (0.006) and 0.018 (0.018); sprouts 0.178 and 0.231, the bed generator 0.211 and 0.278. This number
  is a switch (README 3, item 3): it says "closed" and not how far.
- Length of line at 0.5 W: real 7.6 (1.3) and 6.5 (1.3); sprouts 8.1 and 8.5, the bed generator 8.5 and 8.7 mm/mm2.
  Beading: real 0.197 (0.011) and 0.181 (0.008); 0.172 and 0.156; 0.168 and 0.150. Floor level: real 0.141 (0.016) and 0.178 (0.014); 0.207 and 0.227;
  0.206 and 0.229. Tracer's free ends per mm: real 10.09 (4.35) and 10.39 (2.15); 6.50 and 5.97; 6.29 and 5.83 (with trains
  7.46 and 7.31; 7.36 and 7.36).
- Vessels that stand out on the circles of 0.6 / 0.8 / 1.0 / 1.2 mm (`spokes.py`): real 5.3 / 10.1 / 12.4 / 13.7 and
  4.5 / 8.9 / 11.9 / 15.5; sprouts 4.5 / 10.5 / 11.0 / 18.0 and 4.0 / 10.5 / 13.0 / 23.5; the bed generator
  4.0 / 7.0 / 11.0 / 19.0 and 7.5 / 11.0 / 15.0 / 24.5. On the three inner circles the largest distance from the real mean is
  2.0 SDs between pictures; on the 1.2 mm circle sprouts stands +1.5 and +3.0 SDs and the bed generator
  +1.8 and +3.4 SDs above it (with trains +2.5 and +1.7; +0.6 and +1.3).
- Spokes among all crossings: real 0.8 / 1.7 / 2.7 / 4.0 and 0.8 / 2.2 / 3.2 / 3.6; sprouts 2.0 / 4.0 / 6.5 / 12.5 and
  3.5 / 4.5 / 6.5 / 13.0; the bed generator 2.5 / 2.5 / 7.0 / 14.0 and 4.5 / 4.5 / 9.0 / 12.0. On the 1.2 mm circle that is
  3.1 and 3.6 times the real number in sprouts and 3.5 and 3.3 times in the bed generator
  (+4.3 and +5.7; +5.0 and +5.1 SDs between pictures).
- Bright lines at or above half the plateau (`mycount.py`, T 0.50): real 9.5 / 15.2 / 18.2 / 20.0 and
  5.0 / 10.3 / 15.1 / 19.8; sprouts 10.5 / 21.0 / 24.0 / 41.0 and 9.5 / 22.5 / 27.0 / 46.0; the bed generator
  9.0 / 22.5 / 29.5 / 44.5 and 11.5 / 24.0 / 28.5 / 48.5: on the 1.2 mm circle 2.0 and 2.3 times the real number in sprouts,
  2.2 and 2.5 times in the bed generator.
- The two networks against each other. Continuity measures in which they differ by more than twice the SD
  of one acquisition on both devices and in the same direction: in form VL none; in form VLB
  none.

**Pictures of the probes** (no drawn vessel under 15 um, no bed of the nerve fibre layer)

- Closed share at equal length: the probe of sprouts 0.114 and 0.166 (+0.7 and +0.2 SDs), that of the bed
  generator 0.159 and 0.176 (+2.0 and +0.4 SDs); with trains 0.084 and 0.128 (-0.1 and -0.7 SDs) and
  0.123 and 0.128 (+1.0 and -0.7 SDs). Real: 0.089 (0.035) and 0.158 (0.045).
- The cut: 0.316 and 0.332; 0.327 and 0.339 (real 0.326 (0.042) and 0.341 (0.025)). Rater's share: 0.009 and 0.012; 0.011 and 0.012.
  Beading: 0.194 and 0.180; 0.195 and 0.172. Tracer's free ends: 11.22 and 10.36; 9.75 and 9.14. In these four
  rows the largest distance of a probe from the real median is 1.0 SDs between eyes.
- Links at 14 mm/mm2: 0.227 and 0.242 in the probe of sprouts (-3.3 and -2.3 SDs: fewer than real now) and
  0.288 and 0.295 in that of the bed generator (-0.9 and -0.5 SDs). Largest piece: 0.043 and 0.056; 0.065 and 0.061
  (-1.6 and -0.9; -1.1 and -0.8 SDs). Length of line at 0.5 W: 5.0 and 5.4; 5.6 and 5.7 (-1.9 and -0.9; -1.5 and -0.6 SDs).
- Alignment: 0.047 and 0.057 in the probe of sprouts (-1.3 and -0.3 SDs), -0.177 and -0.115 in that of the bed
  generator (-3.5 and -1.6 SDs); with trains -0.041 and -0.092 and -0.167 and -0.145. What is left of the bed generator keeps
  its strands across each other; what is left of sprouts lies near no order, above it in form VL and
  below it with trains. Real pictures lie above it on both devices.
- Vessels that stand out on the 1.2 mm circle: 25.5 and 25.0 in the probe of sprouts, 25.0 and 26.0 in
  that of the bed generator, against 13.7 and 15.5 real (+4.0 and +3.6; +3.9 and +4.0 SDs between
  pictures). The node table has 26 drawn pieces of 15 um and more across that circle and 17 of 20 um
  and more. Spokes there: 8.5 and 7.5; 9.0 and 9.5 (real 4.0 and 3.6). So the probe brings the
  closed share to within two SDs between eyes of the real median (within one in sprouts) and leaves the
  number of vessels that stand out on the outer circle at 1.6 to 1.9 times the real one. (Whether the
  crossings the counter marks are those drawn pieces was not checked crossing by crossing.)

**Network** (the two networks hang on one node table: their drawn rows and labels are the same)

- Drawn length in the slab by lumen (under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more): 2.95 / 1.45 / 1.47 / 0.95 / 1.02
  mm/mm2; 4.40 of 7.85 mm/mm2 are under 15 um. Beside them 33.4 (sprouts) and 39.6 (bed generator)
  mm/mm2 of capillaries of the three beds within the slab and 9.2 and 8.8 of the bed of the nerve fibre layer.
- Drawn pieces across the circles of 0.6 / 0.8 / 1.0 / 1.2 mm: 17 / 31 / 37 / 52; of 15 um and more
  5 / 10 / 19 / 26; of 20 um and more 2 / 4 / 10 / 17; of 25 um and more 1 / 3 / 4 / 8.
- Supplying vessels of 20 um and more into the field: 25, of them 12 arterial (published: about 9 pairs supply
  the parafovea, 7 pairs are obvious on a scan; from abstracts). Along 1.2 mm of a supplying arteriole: 3.2
  drawn side branches per mm; 9.1 (sprouts) and 10.0 (bed generator) vessels of any kind that leave it per mm;
  3.9 forks with a drawn branch and 8.2 / 9.0 forks of any kind per 1.2 mm (Yu 2010: about 10
  generations; what a generation is there is assumed, README 4.3); Strahler order dropped along the course 1.3,
  order at entry 2.3 among drawn vessels and 3.4 / 3.4 with the networks' own arterioles (Yu 2010: 3.5
  orders).
- Labels at the cut of 15 um of average lumen: kept length 4.18 mm/mm2 (ROSE-O 4.4), 11 artery-vein
  crossings among kept vessels (ROSE-O 17.2 +- 8.4), 45 bifurcations with every branch kept and 108 with the
  parent kept (ROSE-O 80.5 +- 18.5 marked).
- Places where the beds hang on drawn arteries: 38.8 and 41.1 per mm2, 93 % and 89 % of them on arteries
  under 15 um of average lumen: both networks are fed through the thin drawn vessels that the probe takes
  away.

**Flow** (the judge's solve, case A; sprouts first, then the bed generator)

- F3 flow per capillary 15.2 and 15.3 pL/s (19.9 +- 25 %); mean speed of red cells 0.82 and 0.88 mm/s
  (tolerance 1.0 to 1.6).
- F4 SD over mean of capillary speed in the superficial bed 1.29 and 1.35 (measured 0.50; at most 0.90). F5
  share of the superficial capillary length below a tenth of the mean speed 0.126 and 0.107 (at most 0.06).
  F6 0.64 and 0.68 (0.7 +- 0.15). F8 0.054 and 0.032 (at most 0.01).
- F7: the solve needs 58.4 and 64.0 mmHg at the arterial roots (weighted by inflow) where the tree has 46.0
  and 46.1; at 63 % and 64 % of the roots the tree has less than the solve needs; the highest root needs
  206 and 235 mmHg.
- The way of the blood from the drawn artery it leaves to the drawn vein it enters: median 0.47 and 0.49 mm,
  95 % of the blood within 1.13 and 1.16 mm, the longest way that carries a millionth of the inflow 3.52 and
  4.31 mm.

**Rules**: three fields of eye 6001 by each builder, a process each: 94,761 and 95,883 pieces in the 3 mm
field proper; differing pieces in a field proper over all comparisons: 0 and 0.

## 4. The table

Cells of the picture rows: mean of two acquisitions (seeds 1 and 2).

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | sprouts 6001 as delivered | its probe | bed generator, eye 6001 | its probe | SD of one acquisition |
|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.178 | 0.009 | 0.211 | 0.011 | 0.018 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.265 | 0.114 | 0.288 | 0.159 | 0.021 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.381 | 0.316 | 0.384 | 0.327 | 0.003 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.391 | 0.227 | 0.384 | 0.288 | 0.008 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.107 | 0.043 | 0.116 | 0.065 | 0.015 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.1 | 5.0 | 8.5 | 5.6 | 0.2 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.164 | 0.047 | -0.201 | -0.177 | 0.025 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.172 | 0.194 | 0.168 | 0.195 | 0.003 |
| floor level (W) | 0.141 (0.016) | 0.207 | 0.155 | 0.206 | 0.161 | 0.001 |
| grain of the floor (W) | 0.042 (0.006) | 0.048 | 0.048 | 0.051 | 0.048 | 0.002 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 6.50 | 11.22 | 6.29 | 9.75 | 0.61 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 4.5 / 10.5 / 11.0 / 18.0 | 5.5 / 11.5 / 18.0 / 25.5 | 4.0 / 7.0 / 11.0 / 19.0 | 5.5 / 10.5 / 17.0 / 25.0 | 0.9 / 2.5 / 2.0 / 2.0 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 2.0 / 4.0 / 6.5 / 12.5 | 1.5 / 2.5 / 6.5 / 8.5 | 2.5 / 2.5 / 7.0 / 14.0 | 1.5 / 3.0 / 7.0 / 9.0 | 0.9 / 0.5 / 0.9 / 1.3 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 1.0 / 7.5 / 5.5 / 2.5 / 1.5 | 5.5 / 9.0 / 7.5 / 2.5 / 1.0 | 0.5 / 10.5 / 6.0 / 1.5 / 0.5 | 3.0 / 13.0 / 6.0 / 2.5 / 0.5 | 0.9 / 2.4 / 1.3 / 1.2 / 0.6 |
| of them 26 um and wider | 9.6 | 9.5 | 11.0 | 8.0 | 9.0 | 0.8 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 10.5 / 21.0 / 24.0 / 41.0 | 5.0 / 10.5 / 17.0 / 26.0 | 9.0 / 22.5 / 29.5 / 44.5 | 4.0 / 13.0 / 17.5 / 27.5 | 1.3 / 2.2 / 1.5 / 1.8 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 5.0 / 10.5 / 15.0 / 23.5 | 4.0 / 8.5 / 14.0 / 23.0 | 5.5 / 12.5 / 16.0 / 26.5 | 4.0 / 8.5 / 15.0 / 23.5 | 0.8 / 1.2 / 1.2 / 0.6 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 3.0 / 3.5 / 2.5 / 6.5 | 1.5 / 2.0 / 5.5 / 5.5 | 2.0 / 2.5 / 4.5 / 7.5 | 1.0 / 1.5 / 6.0 / 6.5 | 0.8 / 0.6 / 1.2 / 1.9 |

### Pictures: superficial slab, AngioVue 3 mm, form VLB (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | sprouts 6001 as delivered | its probe | bed generator, eye 6001 | its probe | SD of one acquisition |
|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.147 | 0.010 | 0.189 | 0.011 | 0.007 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.246 | 0.084 | 0.279 | 0.123 | 0.018 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.379 | 0.313 | 0.383 | 0.322 | 0.004 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.383 | 0.222 | 0.415 | 0.282 | 0.012 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.153 | 0.044 | 0.145 | 0.071 | 0.056 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.3 | 5.2 | 8.7 | 5.7 | 0.2 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.152 | -0.041 | -0.187 | -0.167 | 0.061 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.178 | 0.203 | 0.171 | 0.200 | 0.003 |
| floor level (W) | 0.141 (0.016) | 0.201 | 0.151 | 0.200 | 0.157 | 0.000 |
| grain of the floor (W) | 0.042 (0.006) | 0.048 | 0.048 | 0.047 | 0.048 | 0.000 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 7.46 | 12.82 | 7.36 | 11.13 | 0.47 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 5.5 / 8.5 / 12.0 / 21.0 | 8.5 / 12.0 / 19.5 / 25.5 | 5.0 / 7.5 / 11.0 / 15.5 | 5.0 / 11.0 / 19.0 / 25.5 | 1.8 / 2.6 / 2.3 / 2.4 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 3.0 / 3.0 / 7.0 / 13.5 | 1.5 / 2.5 / 7.0 / 9.0 | 3.5 / 2.0 / 8.0 / 13.5 | 2.0 / 2.5 / 6.5 / 9.0 | 0.9 / 0.9 / 0.8 / 1.1 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 2.5 / 7.5 / 7.0 / 2.0 / 2.0 | 6.0 / 9.5 / 7.0 / 2.0 / 1.0 | 0.0 / 7.0 / 5.5 / 2.0 / 1.0 | 2.5 / 13.5 / 6.0 / 2.5 / 1.0 | 1.9 / 1.4 / 2.2 / 0.4 / 0.7 |
| of them 26 um and wider | 9.6 | 11.0 | 10.0 | 8.5 | 9.5 | 1.8 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 10.5 / 22.5 / 27.5 / 41.0 | 5.5 / 10.5 / 17.0 / 26.5 | 8.0 / 21.5 / 29.5 / 44.5 | 4.5 / 12.0 / 17.0 / 27.5 | 1.2 / 3.2 / 2.5 / 1.2 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 5.0 / 11.0 / 15.0 / 22.5 | 5.0 / 9.0 / 14.0 / 24.0 | 5.5 / 11.5 / 16.0 / 25.0 | 4.0 / 8.5 / 15.0 / 23.5 | 0.4 / 1.5 / 1.2 / 0.9 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 3.5 / 1.5 / 3.5 / 5.5 | 1.5 / 1.5 / 5.5 / 5.5 | 2.0 / 3.5 / 3.5 / 6.5 | 0.5 / 1.5 / 5.0 / 6.0 | 0.6 / 1.2 / 1.2 / 1.4 |

### Pictures: superficial slab, Triton 3 mm, form VL (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | sprouts 6001 as delivered | its probe | bed generator, eye 6001 | its probe | SD of one acquisition |
|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.231 | 0.012 | 0.278 | 0.012 | 0.025 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.319 | 0.166 | 0.301 | 0.176 | 0.010 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.391 | 0.332 | 0.396 | 0.339 | 0.001 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.375 | 0.242 | 0.390 | 0.295 | 0.027 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.135 | 0.056 | 0.147 | 0.061 | 0.031 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.5 | 5.4 | 8.7 | 5.7 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.156 | 0.057 | -0.175 | -0.115 | 0.030 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.156 | 0.180 | 0.150 | 0.172 | 0.002 |
| floor level (W) | 0.178 (0.014) | 0.227 | 0.183 | 0.229 | 0.190 | 0.001 |
| grain of the floor (W) | 0.055 (0.003) | 0.062 | 0.056 | 0.062 | 0.056 | 0.000 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 5.97 | 10.36 | 5.83 | 9.14 | 0.22 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 4.0 / 10.5 / 13.0 / 23.5 | 5.5 / 11.0 / 19.0 / 25.0 | 7.5 / 11.0 / 15.0 / 24.5 | 5.5 / 10.5 / 18.5 / 26.0 | 0.9 / 1.3 / 2.6 / 1.8 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 3.5 / 4.5 / 6.5 / 13.0 | 2.5 / 4.0 / 7.0 / 7.5 | 4.5 / 4.5 / 9.0 / 12.0 | 2.0 / 3.5 / 7.0 / 9.5 | 0.6 / 0.6 / 0.4 / 0.9 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 6.0 / 9.0 / 5.0 / 2.5 / 1.0 | 9.0 / 9.5 / 3.5 / 2.0 / 1.0 | 5.0 / 11.5 / 5.0 / 2.0 / 1.0 | 7.0 / 9.0 / 5.0 / 3.5 / 1.5 | 1.7 / 3.4 / 1.8 / 0.5 / 0.4 |
| of them 26 um and wider | 9.6 | 8.5 | 6.5 | 8.0 | 10.0 | 1.1 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 9.5 / 22.5 / 27.0 / 46.0 | 4.5 / 10.0 / 17.0 / 25.5 | 11.5 / 24.0 / 28.5 / 48.5 | 5.5 / 14.0 / 18.0 / 28.5 | 0.7 / 3.1 / 1.8 / 0.9 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 4.0 / 11.5 / 18.0 / 26.5 | 4.0 / 8.0 / 17.0 / 25.0 | 7.0 / 13.0 / 19.5 / 30.0 | 4.0 / 10.0 / 16.5 / 25.0 | 0.0 / 0.8 / 0.5 / 0.4 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 4.0 / 3.0 / 6.5 / 7.5 | 1.5 / 3.0 / 7.0 / 6.0 | 1.5 / 3.0 / 6.0 / 8.5 | 1.0 / 2.0 / 6.0 / 8.0 | 0.5 / 1.2 / 0.8 / 1.3 |

### Pictures: superficial slab, Triton 3 mm, form VLB (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | sprouts 6001 as delivered | its probe | bed generator, eye 6001 | its probe | SD of one acquisition |
|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.225 | 0.010 | 0.239 | 0.014 | 0.024 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.264 | 0.128 | 0.275 | 0.128 | 0.023 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.394 | 0.325 | 0.393 | 0.336 | 0.003 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.394 | 0.250 | 0.384 | 0.288 | 0.015 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.133 | 0.058 | 0.110 | 0.060 | 0.024 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.9 | 5.7 | 9.0 | 6.1 | 0.2 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.147 | -0.092 | -0.184 | -0.145 | 0.010 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.160 | 0.185 | 0.158 | 0.187 | 0.004 |
| floor level (W) | 0.178 (0.014) | 0.219 | 0.176 | 0.219 | 0.182 | 0.001 |
| grain of the floor (W) | 0.055 (0.003) | 0.059 | 0.055 | 0.062 | 0.056 | 0.002 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 7.31 | 12.61 | 7.36 | 10.88 | 0.45 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 4.5 / 9.0 / 12.0 / 20.0 | 6.0 / 10.0 / 20.5 / 24.0 | 5.0 / 9.5 / 11.5 / 19.0 | 5.5 / 13.0 / 20.5 / 26.0 | 2.9 / 1.3 / 2.6 / 2.5 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 4.5 / 3.0 / 8.0 / 12.5 | 2.5 / 2.5 / 7.0 / 8.0 | 4.0 / 2.5 / 7.5 / 12.0 | 2.0 / 3.5 / 6.0 / 9.5 | 0.9 / 0.9 / 0.8 / 1.3 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 4.5 / 6.5 / 6.0 / 2.0 / 1.0 | 8.0 / 9.0 / 3.0 / 3.0 / 1.0 | 2.0 / 8.0 / 5.5 / 3.0 / 0.5 | 7.5 / 9.0 / 6.0 / 2.5 / 1.0 | 1.9 / 1.1 / 1.1 / 1.1 / 0.4 |
| of them 26 um and wider | 9.6 | 9.0 | 7.0 | 9.0 | 9.5 | 0.4 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 9.5 / 21.0 / 29.5 / 43.0 | 4.5 / 11.0 / 18.0 / 25.5 | 11.5 / 20.0 / 29.5 / 47.0 | 5.0 / 13.0 / 18.5 / 29.0 | 1.4 / 1.7 / 0.6 / 1.5 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 4.0 / 11.0 / 19.0 / 26.0 | 4.0 / 9.0 / 16.5 / 24.5 | 6.5 / 11.5 / 20.0 / 30.5 | 4.0 / 8.5 / 16.0 / 26.0 | 0.4 / 1.1 / 1.1 / 1.3 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 3.5 / 4.0 / 7.0 / 7.0 | 2.0 / 2.5 / 6.5 / 8.0 | 2.5 / 2.5 / 7.0 / 9.5 | 1.0 / 2.5 / 7.0 / 8.0 | 0.5 / 0.6 / 1.6 / 1.5 |

### Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more | no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer | 2.95 / 1.45 / 1.47 / 0.95 / 1.02 | 2.95 / 1.45 / 1.47 / 0.95 / 1.02 |
| drawn vessels: all; of them under 15 um; under 20 um | - | 7.85 / 4.40 / 5.87 | 7.85 / 4.40 / 5.87 |
| capillaries of the three beds in the slab | - | 33.4 | 39.6 |
| bed of the nerve fibre layer | the rule of the specification gives about 2 mm/mm2 in this ring (none temporally) | 9.2 | 8.8 |
| other arterioles and venules that the network adds: all; of 10 um and more | - | 1.08 / 0.48 | 1.58 / 0.48 |
| drawn length of the ring that lies below the slab | 0 by section 3.4 of the specification | 0.00 | 0.00 |

### Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| all | vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue) | 17 / 31 / 37 / 52 | 17 / 31 / 37 / 52 |
| of 15 um and more | - | 5 / 10 / 19 / 26 | 5 / 10 / 19 / 26 |
| of 20 um and more | - | 2 / 4 / 10 / 17 | 2 / 4 / 10 / 17 |
| of 25 um and more | 9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton) | 1 / 3 / 4 / 8 | 1 / 3 / 4 / 8 |

### Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| supplying vessels: all; arterial | about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial | 25; 12 | 25; 12 |
| side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries) | no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course | 3.2 / 9.1 | 3.2 / 10.0 |
| generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind | about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract) | 3.9 / 8.2 | 3.9 / 9.0 |
| Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles | 3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020) | 1.3 / 2.3 / 3.4 | 1.3 / 2.3 / 3.4 |
| the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules | - | 3.1 / 11.3 / 1.0 / 2.9 | 3.1 / 10.8 / 1.0 / 2.7 |

### Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| kept length (mm/mm2) | 4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened) | 4.18 | 4.18 |
| artery-vein crossings among kept vessels | 17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1) | 11 | 11 |
| bifurcations: every branch kept; the parent kept | 80.5 +- 18.5 bifurcations marked (ROSE-O) | 45 / 108 | 45 / 108 |
| the same at a cut of 20 um: kept length; crossings | as above | 2.45; 1 | 2.45; 1 |
| kept arteries and veins across the 1.2 mm circle | - | 15 and 13 | 15 and 13 |
| pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous | 9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels | 9.1 / 9.5 | 9.1 / 9.5 |
| crossings of drawn arteries and veins whose lumens overlap in depth | 0 (G4) | 0 | 0 |

### Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen) | no measurement | 38.8; 0.926; 0.997 | 41.1; 0.892; 1.000 |
| places on drawn veins per mm2; share on veins under 15 um; under 20 um | no measurement | 42.8; 0.766; 0.956 | 41.2; 0.757; 0.954 |
| shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.48 / 0.91 / 1.59 | 0.44 / 0.89 / 1.53 |
| the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.68 / 1.15 / 1.82 | 0.64 / 1.09 / 1.89 |
| the first of the two for all three beds: median / 95th percentile / longest | - | 0.63 / 0.98 / 1.59 | 0.62 / 1.00 / 1.53 |

### Flow by the specification's solver and boundary conditions (the judge's flow_solve.py, case A; ring of 0.5 to 1.4 mm unless said)

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel between junctions) | 19.9 pL/s; tolerance +- 25 % | 15.2 | 15.3 |
| F3 speed of red cells there (mm/s): mean; median | 1.18 to 1.49 mm/s (cycle means of five studies); tolerance 1.0 to 1.6 | 0.82; 0.52 | 0.88; 0.53 |
| F4 SD over mean of capillary speed per vessel: superficial / intermediate / deep | 0.50 +- 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.29 / 1.05 / 0.90 | 1.35 / 1.14 / 0.97 |
| F5 share of the capillary length below a tenth of the mean speed of its bed: superficial / intermediate / deep | about 2 % of capillaries without red cells; at most 0.06 in each bed | 0.126 / 0.088 / 0.094 | 0.107 / 0.113 / 0.077 |
| F6 speed in the deep bed over that in the two beds above | 0.7 +- 0.15 (Hwang 2023) | 0.64 | 0.68 |
| F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean; highest | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 58.4; 206 | 64.0; 235 |
| pressure the arterial tree has there (mmHg, weighted by inflow); share of the roots whose tree pressure lies below the solved one | the tree should have what the beds need | 46.0; 0.63 | 46.1; 0.64 |
| F7 pressure from an arterial root to the nearest venous root (mmHg, weighted by inflow): as solved; what the trees leave there | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest | 30.2; 17.8 | 35.8; 17.9 |
| F8 share of venous roots that give blood to the beds | 0; at most 0.01 | 0.054 | 0.032 |
| could it be solved: share of the length that is not drawn without a pressure; arterial / venous roots per mm2 of what is saved | 0 | 0.0000; 35.9 / 40.9 | 0.0000; 40.2 / 38.7 |
| way of the blood through vessels that are not drawn, from the drawn artery it leaves to the drawn vein it enters (mm, by share of the blood): median / 95th percentile / longest way that carries a millionth of the inflow | no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b) | 0.47 / 1.13 / 3.52 | 0.49 / 1.16 / 4.31 |

### Rules: the same tissue in 3 fields of one eye, each built in a process of its own and compared piece for piece where they overlap (the judge's same_tissue.py)

| quantity | real, or what is published | sprouts 6001 as delivered | bed generator, eye 6001 |
|---|---|---|---|
| pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0)) | - | 94761 | 95883 |
| of them without the same piece in the other field | 0 | 0 | 0 |
| pieces of the other field in that region without the same piece in the 3 mm field | 0 | 0 | 0 |
| with another lumen | 0 | 0 | 0 |
| with another kind, bed or role | 0 | 0 | 0 |
| the same over field and margin: without the same piece / another lumen / another label | 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| of the pieces without a partner over field and margin, by bed | 0 | none | none |
| largest count of differing pieces in a field proper, over all comparisons | 0 | 0 | 0 |
| largest count of differing pieces over field and margin, over all comparisons | 0 | 0 | 0 |
| the fields that were built | - | 3 mm about (0, 0), 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); 3 comparisons | 3 mm about (0, 0), 4 mm about (0.5, 0), 3 mm about (0.137, -0.291); 3 comparisons |

## 5. The Triton rows at other coefficients of variation of a look

The experiment's 0.35 takes Triton's three pairs of repeats as independent. The verification derives 0.41
for three pairs of four scans (they share scans) when the spectrum is split in four, and about 0.86 without
a split; what the device does between voxel and export is not known, and the number is to be fitted
together with the overlap constant. Until it is, these columns say which Triton rows hang on it (the same
networks, the same two acquisition seeds; `--cv triton_3mm=VALUE`). At 0.86 the law of a look is still the
chain's (the mean of three independent Weibull variates of that joint CV): a stand-in, not a model of a
device without a split spectrum.

Continuity measures that the other value moves by more than twice the SD of one acquisition in both
networks and in the same direction, form VL:

- 0.35 -> 0.41: rater's closed share (0.231 -> 0.142 in sprouts, 0.278 -> 0.143 in the bed generator; real 0.018); the cut that leaves 15 mm/mm2 (0.391 -> 0.374 in sprouts, 0.396 -> 0.376 in the bed generator; real 0.341); length of line at 0.5 W (8.5 -> 7.7 in sprouts, 8.7 -> 7.9 in the bed generator; real 6.5); beading (0.156 -> 0.167 in sprouts, 0.150 -> 0.162 in the bed generator; real 0.181); floor level (0.227 -> 0.216 in sprouts, 0.229 -> 0.217 in the bed generator; real 0.178); tracer's free ends (5.97 -> 7.63 in sprouts, 5.83 -> 7.57 in the bed generator; real 10.39). Not moved so: closed share at 15 mm/mm2, links at 14 mm/mm2, largest piece, alignment, grain.
- 0.35 -> 0.86: rater's closed share (0.231 -> 0.005 in sprouts, 0.278 -> 0.008 in the bed generator; real 0.018); closed share at 15 mm/mm2 (0.319 -> 0.187 in sprouts, 0.301 -> 0.197 in the bed generator; real 0.158); the cut that leaves 15 mm/mm2 (0.391 -> 0.273 in sprouts, 0.396 -> 0.275 in the bed generator; real 0.341); length of line at 0.5 W (8.5 -> 4.9 in sprouts, 8.7 -> 5.1 in the bed generator; real 6.5); beading (0.156 -> 0.251 in sprouts, 0.150 -> 0.245 in the bed generator; real 0.181); floor level (0.227 -> 0.158 in sprouts, 0.229 -> 0.158 in the bed generator; real 0.178); grain (0.062 -> 0.050 in sprouts, 0.062 -> 0.050 in the bed generator; real 0.055); tracer's free ends (5.97 -> 27.59 in sprouts, 5.83 -> 24.72 in the bed generator; real 10.39). Not moved so: largest piece, alignment.
  Not given by every picture: links at 14 mm/mm2 (the cut that leaves 14 mm/mm2 then lies below 0.3 W).

### Pictures: superficial slab, Triton 3 mm, form VL (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | sprouts 6001, CV 0.35 | the same, CV 0.41 | the same, CV 0.86 | bed generator 6001, CV 0.35 | the same, CV 0.41 | the same, CV 0.86 | SD of one acquisition |
|---|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.231 | 0.142 | 0.005 | 0.278 | 0.143 | 0.008 | 0.021 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.319 | 0.294 | 0.187 | 0.301 | 0.293 | 0.197 | 0.015 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.391 | 0.374 | 0.273 | 0.396 | 0.376 | 0.275 | 0.001 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.375 | 0.402 | - | 0.390 | 0.401 | - | 0.028 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.135 | 0.127 | 0.073 | 0.147 | 0.167 | 0.127 | 0.034 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.5 | 7.7 | 4.9 | 8.7 | 7.9 | 5.1 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.156 | -0.145 | -0.159 | -0.175 | -0.168 | -0.163 | 0.019 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.156 | 0.167 | 0.251 | 0.150 | 0.162 | 0.245 | 0.002 |
| floor level (W) | 0.178 (0.014) | 0.227 | 0.216 | 0.158 | 0.229 | 0.217 | 0.158 | 0.001 |
| grain of the floor (W) | 0.055 (0.003) | 0.062 | 0.056 | 0.050 | 0.062 | 0.059 | 0.050 | 0.002 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 5.97 | 7.63 | 27.59 | 5.83 | 7.57 | 24.72 | 0.52 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 4.0 / 10.5 / 13.0 / 23.5 | 5.5 / 9.0 / 11.5 / 20.5 | 2.5 / 6.0 / 9.0 / 17.5 | 7.5 / 11.0 / 15.0 / 24.5 | 7.0 / 9.0 / 13.0 / 24.5 | 3.5 / 8.0 / 11.0 / 17.5 | 2.1 / 1.7 / 2.8 / 2.7 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 3.5 / 4.5 / 6.5 / 13.0 | 4.5 / 4.0 / 7.5 / 11.5 | 2.0 / 2.0 / 6.5 / 7.5 | 4.5 / 4.5 / 9.0 / 12.0 | 3.0 / 3.0 / 8.0 / 12.5 | 3.0 / 1.5 / 5.0 / 10.5 | 0.8 / 1.0 / 1.0 / 0.8 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 6.0 / 9.0 / 5.0 / 2.5 / 1.0 | 4.5 / 7.5 / 5.5 / 2.0 / 1.0 | 7.0 / 4.0 / 4.5 / 1.5 / 0.5 | 5.0 / 11.5 / 5.0 / 2.0 / 1.0 | 4.0 / 10.5 / 5.5 / 4.0 / 0.5 | 5.5 / 3.5 / 6.5 / 2.0 / 0.0 | 2.9 / 2.6 / 1.3 / 1.2 / 0.4 |
| of them 26 um and wider | 9.6 | 8.5 | 8.5 | 6.5 | 8.0 | 10.0 | 8.5 | 0.8 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 9.5 / 22.5 / 27.0 / 46.0 | 8.0 / 20.0 / 25.5 / 40.0 | 3.5 / 12.5 / 18.5 / 26.5 | 11.5 / 24.0 / 28.5 / 48.5 | 10.5 / 22.0 / 26.5 / 44.0 | 6.5 / 12.5 / 19.0 / 32.0 | 0.9 / 2.4 / 2.9 / 1.2 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 4.0 / 11.5 / 18.0 / 26.5 | 3.0 / 10.0 / 16.5 / 25.5 | 2.0 / 6.5 / 11.0 / 20.0 | 7.0 / 13.0 / 19.5 / 30.0 | 6.0 / 11.5 / 19.0 / 28.0 | 3.0 / 6.0 / 10.5 / 20.0 | 0.6 / 0.8 / 1.8 / 0.4 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 4.0 / 3.0 / 6.5 / 7.5 | 3.5 / 4.0 / 7.0 / 8.5 | 2.0 / 3.5 / 2.5 / 4.5 | 1.5 / 3.0 / 6.0 / 8.5 | 2.0 / 2.5 / 5.5 / 8.0 | 1.5 / 1.5 / 3.5 / 6.0 | 0.5 / 1.3 / 0.6 / 1.8 |

### Pictures: superficial slab, Triton 3 mm, form VLB (real: OCTAGON, 36 eyes)

| quantity | real, or what is published | sprouts 6001, CV 0.35 | the same, CV 0.41 | the same, CV 0.86 | bed generator 6001, CV 0.35 | the same, CV 0.41 | the same, CV 0.86 | SD of one acquisition |
|---|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.225 | 0.139 | 0.006 | 0.239 | 0.150 | 0.009 | 0.025 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.264 | 0.278 | 0.178 | 0.275 | 0.268 | 0.173 | 0.022 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.394 | 0.373 | 0.268 | 0.393 | 0.374 | 0.274 | 0.002 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.394 | 0.395 | - | 0.384 | 0.406 | - | 0.015 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.133 | 0.123 | 0.102 | 0.110 | 0.183 | 0.121 | 0.041 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.9 | 8.0 | 4.9 | 9.0 | 8.2 | 5.1 | 0.1 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.147 | -0.151 | -0.140 | -0.184 | -0.185 | -0.195 | 0.017 |
| beading: SD over the mean brightness along a line | 0.181 (0.008) | 0.160 | 0.167 | 0.248 | 0.158 | 0.168 | 0.250 | 0.006 |
| floor level (W) | 0.178 (0.014) | 0.219 | 0.209 | 0.154 | 0.219 | 0.209 | 0.155 | 0.001 |
| grain of the floor (W) | 0.055 (0.003) | 0.059 | 0.059 | 0.050 | 0.062 | 0.059 | 0.050 | 0.003 |
| tracer (0.25 W): free ends per mm | 10.39 (2.15) | 7.31 | 8.95 | 28.34 | 7.36 | 8.77 | 25.29 | 0.39 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 4.5 / 9.0 / 12.0 / 20.0 | 4.0 / 9.0 / 12.0 / 19.5 | 1.5 / 5.0 / 8.5 / 15.0 | 5.0 / 9.5 / 11.5 / 19.0 | 5.0 / 8.5 / 12.5 / 20.5 | 3.5 / 9.0 / 9.5 / 20.0 | 2.4 / 2.1 / 3.1 / 5.6 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 4.5 / 3.0 / 8.0 / 12.5 | 4.0 / 3.0 / 9.5 / 11.5 | 3.0 / 3.0 / 6.5 / 9.5 | 4.0 / 2.5 / 7.5 / 12.0 | 3.5 / 4.5 / 7.5 / 12.0 | 2.5 / 2.0 / 6.0 / 8.5 | 1.0 / 0.9 / 1.3 / 1.3 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 1.5 / 4.4 / 4.6 / 3.3 / 1.7 | 4.5 / 6.5 / 6.0 / 2.0 / 1.0 | 3.5 / 9.0 / 3.5 / 2.5 / 1.0 | 5.5 / 4.5 / 2.5 / 2.5 / 0.0 | 2.0 / 8.0 / 5.5 / 3.0 / 0.5 | 2.0 / 8.5 / 7.0 / 2.5 / 0.5 | 8.0 / 6.0 / 3.5 / 2.0 / 0.5 | 4.5 / 1.8 / 1.0 / 1.0 / 0.5 |
| of them 26 um and wider | 9.6 | 9.0 | 7.0 | 5.0 | 9.0 | 10.0 | 6.0 | 0.6 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 9.5 / 21.0 / 29.5 / 43.0 | 9.0 / 20.0 / 27.0 / 40.0 | 3.5 / 13.5 / 19.5 / 26.5 | 11.5 / 20.0 / 29.5 / 47.0 | 10.0 / 19.0 / 26.5 / 43.0 | 6.0 / 12.5 / 18.5 / 29.5 | 1.3 / 2.2 / 2.8 / 1.4 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 4.0 / 11.0 / 19.0 / 26.0 | 3.5 / 10.0 / 17.5 / 25.0 | 2.0 / 6.5 / 10.5 / 20.5 | 6.5 / 11.5 / 20.0 / 30.5 | 6.0 / 11.5 / 19.0 / 28.5 | 2.5 / 6.0 / 11.5 / 20.5 | 0.5 / 1.0 / 1.6 / 1.2 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 3.5 / 4.0 / 7.0 / 7.0 | 4.0 / 3.0 / 6.0 / 6.5 | 3.0 / 2.0 / 3.5 / 4.5 | 2.5 / 2.5 / 7.0 / 9.5 | 2.0 / 3.5 / 7.0 / 9.0 | 2.0 / 1.5 / 3.0 / 5.5 | 0.4 / 0.8 / 1.2 / 1.5 |

## 6. The AngioVue rows at other overlap constants

The AngioVue's coefficient of variation of a look (0.60) holds on a real complex volume (0.61 to 0.64 with
four bands), so its rows do not hang on that number as Triton's do. Its overlap constant (0.32, the chain's
start value) is the number the verification asks to be fitted again. These columns are a sensitivity and no
fit: the same networks and acquisition seeds, form VL, at a quarter less and a quarter more
(`--overlap angiovue_3mm=VALUE`). A smaller constant makes a lone capillary brighter against a wide vessel.

Continuity measures that the other value moves by more than twice the SD of one acquisition in both
networks and in the same direction:

- 0.32 -> 0.24: rater's closed share (0.178 -> 0.313 in sprouts, 0.211 -> 0.344 in the bed generator; real 0.008); the cut that leaves 15 mm/mm2 (0.381 -> 0.409 in sprouts, 0.384 -> 0.415 in the bed generator; real 0.326); length of line at 0.5 W (8.1 -> 9.4 in sprouts, 8.5 -> 10.0 in the bed generator; real 7.6); floor level (0.207 -> 0.226 in sprouts, 0.206 -> 0.227 in the bed generator; real 0.141); tracer's free ends (6.50 -> 4.63 in sprouts, 6.29 -> 4.51 in the bed generator; real 10.09). Not moved so: closed share at 15 mm/mm2, links at 14 mm/mm2, largest piece, alignment, beading, grain.
- 0.32 -> 0.40: rater's closed share (0.178 -> 0.106 in sprouts, 0.211 -> 0.119 in the bed generator; real 0.008); the cut that leaves 15 mm/mm2 (0.381 -> 0.358 in sprouts, 0.384 -> 0.359 in the bed generator; real 0.326); length of line at 0.5 W (8.1 -> 7.1 in sprouts, 8.5 -> 7.4 in the bed generator; real 7.6); floor level (0.207 -> 0.191 in sprouts, 0.206 -> 0.191 in the bed generator; real 0.141); tracer's free ends (6.50 -> 8.91 in sprouts, 6.29 -> 8.13 in the bed generator; real 10.09). Not moved so: closed share at 15 mm/mm2, links at 14 mm/mm2, largest piece, alignment, beading, grain.

### Pictures: superficial slab, AngioVue 3 mm, form VL (real: ROSE-1 training, 30 scans)

| quantity | real, or what is published | sprouts 6001, overlap constant 0.24 | the same, 0.32 | the same, 0.40 | bed generator 6001, overlap constant 0.24 | the same, 0.32 | the same, 0.40 | SD of one acquisition |
|---|---|---|---|---|---|---|---|---|
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.313 | 0.178 | 0.106 | 0.344 | 0.211 | 0.119 | 0.021 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.313 | 0.265 | 0.288 | 0.314 | 0.288 | 0.289 | 0.021 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.409 | 0.381 | 0.358 | 0.415 | 0.384 | 0.359 | 0.004 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.387 | 0.391 | 0.389 | 0.401 | 0.384 | 0.421 | 0.014 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.091 | 0.107 | 0.097 | 0.124 | 0.116 | 0.088 | 0.015 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 9.4 | 8.1 | 7.1 | 10.0 | 8.5 | 7.4 | 0.2 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.169 | -0.164 | -0.150 | -0.188 | -0.201 | -0.170 | 0.026 |
| beading: SD over the mean brightness along a line | 0.197 (0.011) | 0.168 | 0.172 | 0.175 | 0.164 | 0.168 | 0.173 | 0.003 |
| floor level (W) | 0.141 (0.016) | 0.226 | 0.207 | 0.191 | 0.227 | 0.206 | 0.191 | 0.001 |
| grain of the floor (W) | 0.042 (0.006) | 0.047 | 0.048 | 0.048 | 0.047 | 0.051 | 0.048 | 0.002 |
| tracer (0.25 W): free ends per mm | 10.09 (4.35) | 4.63 | 6.50 | 8.91 | 4.51 | 6.29 | 8.13 | 0.57 |
| vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 6.0 / 10.0 / 10.0 / 18.5 | 4.5 / 10.5 / 11.0 / 18.0 | 5.0 / 9.5 / 16.0 / 21.5 | 7.0 / 10.0 / 11.0 / 17.0 | 4.0 / 7.0 / 11.0 / 19.0 | 4.0 / 9.5 / 6.5 / 10.5 | 1.4 / 3.1 / 2.8 / 2.8 |
| spokes among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py: straight over 200 um, within 20 degrees of the radius) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 3.5 / 3.5 / 6.5 / 12.5 | 2.0 / 4.0 / 6.5 / 12.5 | 4.0 / 4.5 / 7.0 / 13.0 | 3.5 / 4.5 / 6.0 / 14.5 | 2.5 / 2.5 / 7.0 / 14.0 | 3.5 / 2.5 / 7.0 / 13.5 | 1.6 / 0.6 / 0.9 / 1.4 |
| on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more | 0.8 / 3.2 / 5.0 / 3.6 / 1.1 | 0.5 / 7.0 / 7.5 / 2.0 / 1.5 | 1.0 / 7.5 / 5.5 / 2.5 / 1.5 | 3.5 / 10.0 / 4.5 / 2.5 / 1.0 | 0.0 / 4.5 / 9.0 / 2.5 / 1.0 | 0.5 / 10.5 / 6.0 / 1.5 / 0.5 | 0.5 / 4.5 / 3.0 / 2.0 / 0.5 | 1.0 / 1.5 / 1.3 / 1.3 / 0.6 |
| of them 26 um and wider | 9.6 | 11.0 | 9.5 | 8.0 | 12.5 | 8.0 | 5.5 | 1.3 |
| bright lines at or above 0.50 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 12.0 / 25.5 / 34.0 / 47.0 | 10.5 / 21.0 / 24.0 / 41.0 | 8.0 / 18.5 / 23.5 / 39.0 | 11.0 / 25.0 / 35.0 / 51.0 | 9.0 / 22.5 / 29.5 / 44.5 | 8.0 / 20.0 / 24.5 / 39.0 | 1.6 / 2.4 / 1.7 / 1.8 |
| bright lines at or above 0.60 of the plateau along 150 um on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 6.0 / 12.5 / 17.0 / 27.5 | 5.0 / 10.5 / 15.0 / 23.5 | 3.5 / 10.5 / 14.0 / 23.0 | 6.0 / 15.0 / 18.0 / 31.0 | 5.5 / 12.5 / 16.0 / 26.5 | 5.0 / 10.0 / 15.5 / 24.0 | 0.9 / 1.4 / 1.6 / 0.8 |
| straight radial lines among all crossings on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (mycount.py: 3 um rms from a line over 150 um) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 3.5 / 2.5 / 4.0 / 6.0 | 3.0 / 3.5 / 2.5 / 6.5 | 2.5 / 2.0 / 4.0 / 7.5 | 2.0 / 2.0 / 4.0 / 7.0 | 2.0 / 2.5 / 4.5 / 7.5 | 2.0 / 3.5 / 4.5 / 8.5 | 0.7 / 0.6 / 1.4 / 0.6 |


## 7. What this table cost

Seconds of the four runs of section 4 (`--final`: two acquisitions per device and form; one process, one
thread, nice 15, load average about 4): sprouts 6001 253; its probe 190; the bed generator 279; its probe 183.
Of the first: pictures 110 (AngioVue) and 90 (Triton), network 1, flow 5, rule test 47.
Peak memory 1479 MB.
