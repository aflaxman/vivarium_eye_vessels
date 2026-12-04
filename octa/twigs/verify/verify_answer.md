# Verification of the twig experiment and of its recommendation

Written 3 December 2026 by the verifying agent. Everything of this verification is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs/verify/`
(`code/`, `work/`, `sheets/`, the running log `log.md`); below, `verify/` stands for that folder and `OCTA/`
for `.../scratchpad/octa/`. The colleague's work (`OCTA/twigs/log.md`, `code/`, `work/`, `tiles/`, `key/`,
`ratings/`) was read and run, never changed. Numbers measured on ROSE-1 are from its training folder only
(Ma et al. 2021, doi:10.5281/zenodo.12775880); no ROSE picture was written anywhere. Three abstracts were
read through PubMed; they are cited with their DOI where they are used.

## 0. In brief

**Verdict: apply no rule to the networks before the round 2 panels are made.** The recommended rule
(`T6+T3@20`) does not follow from the evidence: its depth part T3 adds nothing to the two counts it was chosen
by, contradicts section 3.4 of the capillary specification, puts bright vessels into the deep slab, and acts
on two of the three designs and on two of the three devices only; and two raters could not tell the rule's
tiles from the unchanged ones. The course part alone (`T6@20`) does what is claimed for it and costs nothing
in flow, but it is fitted to a picture statistic, nobody saw it, and applied to finished networks it disturbs
what the designs built, unequally. If a rule must be applied all the same, it is `twigs.apply(net, "T6@20")`
on all three designs alike. Section 7 says what section 4 of the specification would have to say.

**What holds of the colleague's work** (each checked with my own code or by running his again):
- his kept node tables are the engine's, bit for bit; his counts on them are mine, eye by eye;
- his counter gives his numbers when I run it on the real pictures and on his renders; his pictures are what
  the judging renderer as it stands gives for his rule, pixel for pixel;
- the rule takes 1.6 +- 0.2 spokes per circle on 12 pairs (his measure; 1.8 +- 0.2 by my own counter) and does
  not lower his count of vessels that stand out;
- under the rule the bed is fed as before (0.986 to 0.992 of the flow at held pressures by other boundary
  conditions than his, on three designs); the taper costs a sixth of the flow;
- the same tissue is the same in two fields, in all three designs;
- the four numbers of the table of section 4 stay inside their tolerances;
- the main finding: what is left of the tell sits on drawn vessels of the node table, and no rule for twigs
  removes it.

**What does not hold, or was not said** (section 6 lists every fault with its evidence):
1. T3 belongs in no recommendation (above; sections 3 and 4).
2. The panel does not support rule A, and its one hint (for rule B) is partly the eyes that fell into group B.
3. "Histology counts 9 pairs across the circle of 1.2 mm radius" is not a measurement: neither source counts
   on a circle.
4. His count of "vessels that stand out" is a count of vessel against bed: it differs by a third between two
   designs with the same trees, and by a third to a half of its excess when the instrument draws drawn vessels
   0.07 V dimmer. The spoke count does not have this weakness.
5. That real eyes have "fewer and wider" vessels is half established: fewer straight ones, yes; wider, no:
   the renderer does not widen a vessel from 25 um up, where published comparisons find 2.7 to 6 um.
6. Both raters put first a tell that his section F does not have: a wide vessel at the rim of the zone.

## 1. The counts

### 1.1 The node tables (`code/tree_count.py`, `code/tree_tables.py`, `work/tree_tables.log`)

Eyes 6001 to 6008 grown by me with the pinned engine are equal to his kept ones in every number. My count of
the segments that cut each circle (exact intersections) equals his in every eye and on every circle, for all
rows and for the rows of 15 um and more. Mean +- SD of eight eyes (range):

| Circle (mm) | all rows | 15 um and more | 20 um and more | 25 um and more | 30 um and more |
|---|---|---|---|---|---|
| lumen in an eye of average calibre (his classes), 1.20 | 48.0 +- 3.6 (42 to 53) | 27.6 +- 2.3 | 17.9 +- 1.6 | 10.6 +- 2.1 | |
| lumen as the eye has it: 0.45 | 4.5 +- 2.3 | 1.8 +- 1.5 | 0.9 +- 1.0 | 0.8 +- 1.0 | 0.2 |
| 0.60 | 15.4 +- 3.0 | 4.5 +- 2.2 | 1.9 +- 1.4 | 0.9 +- 0.8 | 0.2 |
| 0.80 | 31.5 +- 1.8 | 11.6 +- 2.9 | 4.9 +- 2.6 | 2.2 +- 1.2 | 0.4 |
| 1.00 | 37.5 +- 2.7 | 21.0 +- 3.6 | 12.0 +- 2.8 | 5.0 +- 2.7 | 1.4 |
| 1.20 | 48.0 +- 3.6 | 25.4 +- 2.4 | 16.9 +- 2.7 | 9.2 +- 3.6 | 3.2 +- 2.3 |

- His table holds. It is written in the lumen "of an eye of average calibre"; these eight eyes have a calibre
  trait of 0.905 to 1.039 (mean 0.962), so what a picture of them can show is the lower rows: 25.4 rows of
  15 um and more on 1.2 mm, not 27.6; 11.6 on 0.8 mm, not 14.8.
- No row crosses 0.30 mm. 94 to 98 % of the crossings on 1.0 and 1.2 mm run inwards: these are vessels that
  enter, not vessels that pass. On 0.45 mm every row of 15 um and more is venous.
- Arteries carry 9.9 mm2 (the engine's unit) across the 1.2 mm circle in 23.6 rows: 0.42 a row, 22 um by the
  engine's law. In nine arterioles the same blood would need 29 um each (my arithmetic with
  `geometry.diameter_um`), the size of histology's fourth order (31.5 +- 7.6 um, An 2020). "Too many" and
  "too thin" are one property of the trees, not two.
- Vessels of 20 um and more that run into the 3 mm field (cross 1.5 mm inwards): 23.4 +- 2.6 per eye, 12.0 of
  them arterial, 27 um in the median. Along the child of the larger flow they give off 2.9 side branches per mm
  (13 um in the median) and fall by 1.2 Strahler orders.

### 1.2 The networks themselves (`code/network_circles.py`, `work/network_circles.log`)

Drawn pieces of the three-dimensional networks of the 3 mm fields (eyes 6001 to 6008, three designs) that cross
a circle, in the superficial slab of Triton and AngioVue (bed labels 0 and 1): as delivered they are the rows
of the node table in all three designs (the trees are the same). Under the recommended rule, on 0.6 / 0.8 /
1.0 / 1.2 mm:

| | superficial, all | of them 15 um and more | in the deeper beds, all | of them 15 um and more |
|---|---|---|---|---|
| as delivered, every design | 15.4 / 31.5 / 37.5 / 48.0 | 4.5 / 11.6 / 21.0 / 25.4 | 0 | 0 |
| T6@20, every design | 14.9 / 31.8 / 37.8 / 48.5 | 4.6 / 11.6 / 20.9 / 25.4 | 0 | 0 |
| T6+T3@20, lobules | 11.9 / 26.4 / 33.8 / 42.8 | 3.9 / 10.1 / 19.1 / 24.0 | 3.0 / 5.4 / 4.0 / 5.8 | 0.8 / 1.5 / 1.8 / 1.4 |
| T6+T3@20, sprouts | 12.0 / 26.5 / 33.8 / 42.4 | 3.9 / 10.2 / 19.1 / 24.0 | 2.9 / 5.2 / 4.0 / 6.1 | 0.8 / 1.4 / 1.8 / 1.4 |
| T6+T3@20, fitted | 14.9 / 31.5 / 37.5 / 48.2 | 4.6 / 11.6 / 20.9 / 25.4 | 0.0 / 0.2 / 0.2 / 0.2 | 0 |

The rule takes 11 to 23 % of the drawn crossings out of the superficial slab in two designs and none in the
third, and one to two labelled arterioles or venules per circle with them.

### 1.3 My own counter (`code/mycount.py`; tests `code/test_mycount.py`, `work/test_mycount.log`)

Nothing of his `spokes.py` or of the judge's `measures.py` is in it. A crossing is a maximum along the circle;
the ridge is followed 75 um each way by my own tracker; its brightness is the 20th percentile of the smoothed
picture along those 150 um, over the plateau ("persistence": bright all along, not at a point). **A vessel
stands out when its persistence is at least T, a share of the plateau.** No statistic of the bed enters, so
the count cannot depend on how even a bed is. Tested on synthetic pictures of my own whose answer is known,
five tests, all pass: centre of the zone 6 to 16 um off; eight vessels of 26 to 45 um and 0.8 to 1.0 V read
8.6 / 8.1 / 8.0 at T 0.50 / 0.60 / 0.70 (10.8 at 0.45); a bed alone 0.0 at every T; width -0.8 +- 3.7 um,
persistence -0.01 +- 0.09 V; a line as thin as a capillary reads about 0.6 of its brightness (at T 0.50 one of
0.9 V is counted in 0.90 of the cases and one of 0.7 V in 0.02; from T 0.60 none), so T from 0.60 up counts
wide bright vessels only and T 0.45 to 0.50 lets thin bright lines in; a radial vessel with a wave of 0, 4, 8,
12 um rms reads 2.0, 2.7, 4.1, 5.5 um rms and "straight" (at most 3 um) in 0.96, 0.64, 0.28, 0.10.
Three faults of my own were found by these tests and are in the log (14:10).

### 1.4 Real and rendered pictures by both counters (`code/measure_pictures.py`, `work/measured.jsonl`, `work/count_tables.log`)

381 pictures: OCTAGON 36 (Triton), AROMA graded Good, every third (37, PLEX), ROSE-1 training folder (30,
AngioVue, numbers only); his renders (as specified: eyes 6001 to 6008 of lobules and fitted, 16 per device;
each rule: eyes 6001 to 6004, 8 per device) and 26 of mine through the judging renderer as it stands (eyes
6005 and 6006 of lobules and fitted under T0, A, B, so that A and B have 12 pictures on Triton; T6@20 alone
on lobules 6001 to 6006; sprouts 6001 and 6002; PLEX). His pictures of lobules 6001 (T0 and A, superficial
and deep) are mine to the last pixel (`code/compare_pixels.py`: 0 of 102,400 differ, four pictures).

**His counter run by me gives his numbers**: real Triton 4.5 / 8.9 / 11.9 / 15.5 vessels that stand out on 0.6 /
0.8 / 1.0 / 1.2 mm and 0.8 / 2.2 / 3.2 / 3.6 spokes; real AngioVue 5.3 / 10.1 / 12.4 / 13.7; lobules 6.0 / 13.6 /
20.0 / 25.8, fitted 9.6 / 17.0 / 24.4 / 32.8; and his rows of straightness, width and direction, digit for digit.

**Do they depend on the threshold of "standing out"?** Per circle, mean of 0.6 to 1.2 mm, Triton:

| Threshold | real (36) | lobules as specified (8) | fitted (8) | sprouts (2) | lobules / fitted over real |
|---|---|---|---|---|---|
| his, sum of excesses 3 | 14.1 | 22.4 | 26.8 | 21.9 | 1.59 / 1.90 |
| his, 4 (his choice) | 10.2 | 16.3 | 20.9 | 14.5 | 1.60 / 2.05 |
| his, 5 | 8.0 | 11.7 | 16.6 | 10.3 | 1.47 / 2.09 |
| his, 6 | 6.4 | 8.3 | 12.7 | 7.0 | 1.30 / 2.00 |
| mine, T 0.50 | 12.5 | 25.6 | 26.8 | 25.9 | 2.04 / 2.13 |
| mine, T 0.60 | 8.2 | 16.3 | 16.4 | 15.6 | 1.99 / 2.00 |
| mine, T 0.70 | 5.6 | 10.6 | 10.5 | 10.6 | 1.90 / 1.88 |
| mine with the judge's plateau, T 0.50 / 0.60 | 9.6 / 6.1 | 17.2 / 10.1 | 16.4 / 10.0 | | 1.8 / 1.6 |
| spokes among all crossings, his / mine | 2.45 / 1.47 | 8.12 / 6.38 | 8.25 / 6.16 | 7.0 / 5.4 | 3.3 / 4.3 |

- The excess is there at every threshold of both counters, 1.3 to 2.1 times the real number, and it does not
  fade at a high threshold: it is not only thin dim lines.
- **His count depends on the bed, mine does not.** On the same trees his counter finds 16.3 vessels in
  lobules, 20.9 in fitted and 14.5 in sprouts; the beds have a spread of brightness of 0.085, 0.055 and 0.092 V
  by his own measure (real 0.078). An absolute threshold finds 16.3, 16.4 and 15.6. He says this himself for
  fitted; the consequence is that "1.9 to 2.1 times real in fitted" is a statement about a bed, and that the
  count moves with anything that moves brightness (section 5.3).
- My own plateau (99th percentile after smoothing) is 213 grey in real and 199 in rendered pictures, because
  rendered vessels are thinner; with the judge's plateau (239 and 238) my ratio is 1.6 to 1.9, not 2.0. I give
  both.

**The rules, each against the same eye and design as specified** (Triton; mean of the four circles +-
standard error):

| | pairs | his stand out | his spokes | my count, T 0.50 | T 0.60 | my spokes |
|---|---|---|---|---|---|---|
| A = T6+T3@20 | 12 | +0.83 +- 0.75 | -1.62 +- 0.17 | -1.21 +- 0.48 | -0.33 +- 0.34 | -1.79 +- 0.24 |
| A, lobules | 6 | +2.33 +- 1.03 | -1.62 +- 0.28 | -2.38 +- 0.29 | -1.04 +- 0.39 | -1.79 +- 0.33 |
| A, fitted | 6 | -0.67 +- 0.73 | -1.62 +- 0.23 | -0.04 +- 0.63 | +0.38 +- 0.40 | -1.79 +- 0.37 |
| A, sprouts | 2 | +0.50 +- 1.50 | -1.12 +- 0.62 | -2.38 +- 0.62 | -1.00 +- 1.00 | -1.00 |
| T6@20 alone, lobules | 6 | +1.42 +- 1.14 | -1.33 +- 0.29 | +0.29 +- 0.31 | +0.17 +- 0.15 | -2.08 +- 0.39 |
| A minus T6@20, lobules (what T3 adds) | 6 | +0.92 +- 1.44 | -0.29 +- 0.16 | -2.67 +- 0.23 | -1.21 +- 0.34 | +0.29 +- 0.10 |
| B = T1+T6+T3@20 | 12 | -1.54 +- 0.83 | -1.81 +- 0.15 | -2.75 +- 0.43 | -2.42 +- 0.26 | -2.10 +- 0.26 |
| B minus A (what the taper adds) | 12 | -2.38 +- 0.31 | -0.19 +- 0.11 | -1.54 +- 0.22 | -2.08 +- 0.20 | -0.31 +- 0.12 |
| T1 at 15 um | 8 | -0.75 +- 0.79 | -0.28 +- 0.14 | -1.59 +- 0.25 | -0.84 +- 0.21 | +0.06 +- 0.23 |

AngioVue (his 8 pairs): A: his spokes -1.38 +- 0.26, my spokes -1.69 +- 0.45.

- His paired claims hold on half as many pairs again and by a second counter: A takes 1.6 to 1.8 spokes per
  circle (of an excess of 5.7 by his measure, 4.8 by mine) and does not lower his count.
- The spokes come from T6. T3 adds nothing to them.
- **T3 does change the superficial picture, which his two counts cannot show**: by an absolute threshold it
  takes 2.7 +- 0.2 bright lines per circle (a tenth) out of the superficial slab of lobules and of sprouts,
  nothing out of fitted, and on PLEX nothing at all (lobules 6001: 20.25 before and after), because that
  preset holds the intermediate bed in its superficial slab. "T3 by itself moves neither count" is true of
  his counts and false of the picture.
- The taper lowers the count by either counter; at the cut of 15 um, where he found "no effect", mine finds
  -1.6 +- 0.25 at T 0.50.

**The deep slab**, which he looked at once, by eye, at the cut of 15 um (`code/deep_paired.py`,
`sheets/deep_slabs_6001.png`; my counter with the plateau of the superficial picture of the same eye, A
against the same eye as specified): lines at or above 0.60 V per circle: lobules 3.2 -> 5.1 (+2.0 +- 0.2, 6
pairs), sprouts 3.6 -> 7.0, fitted 5.8 -> 6.2 (+0.5 +- 0.3); at or above 0.70 V: lobules 0.2 -> 1.3. By his
counter the deep slab of lobules has 5.7 vessels that stand out and 0.56 spokes per circle as specified (8
eyes) and 6.8 and 1.08 under the rule (6 eyes; on the same six eyes +0.9 +- 0.7 and +0.33 +- 0.11); a real
deep slab has 2.7 and 0.51. In lobules 6001 1,980 pixels of the deep slab become
brighter by more than 40 grey: some thirty stretches of vessel 150 to 400 um long. What leaves the
superficial slab enters the deep one.

## 2. The panel (`code/score_panel.py`, `work/panel_scores.log`; `code/panel_eyes.py`, `code/panel_adjust.py`)

32 tiles, each rated by both raters. Mean (SD) [range]:

| Group (8 tiles) | rater 1: p_real | vessels | bed | rater 2: p_real | vessels | bed |
|---|---|---|---|---|---|---|
| real | 93.2 (1.4) [91 to 95] | 8.9 | 8.4 | 93.4 (1.4) [92 to 96] | 8.9 | 8.8 |
| as specified (T0) | 6.0 (2.0) [3 to 9] | 3.1 | 3.4 | 6.8 (2.1) [4 to 10] | 2.8 | 3.5 |
| rule A | 6.5 (2.9) [3 to 12] | 3.1 | 3.6 | 6.8 (4.1) [3 to 15] | 2.6 | 3.4 |
| rule B | 8.5 (3.1) [5 to 15] | 3.9 | 3.6 | 9.2 (5.6) [4 to 20] | 3.5 | 3.2 |

By design, mean of both raters: lobules p_real 9.5, vessels 3.1, bed 4.0; fitted 5.1, 3.3, 2.9.

- No simulated tile is rated above 20 and no real tile below 91, by either rater.
- **Rule A against T0** (mean of the two raters per tile; exact permutation within design): p_real +0.25
  (p 0.87), vessels -0.06 (p 1.0), bed +0.06 (p 1.0). Nothing.
- **Rule B against T0**: p_real +2.5 (p 0.036; rater 1 alone 0.023, rater 2 alone 0.18), vessels +0.75 (p
  0.089; +0.75 by each rater), bed 0.0. Rule B against rule A: vessels +0.81 (p 0.058). Nine comparisons per
  rater, none corrected: a hint at most, on a scale where 2.5 points separate 6 from 8.5 and 85 points separate
  simulated from real.
- **A difference between the groups that he did not report**: the eyes. Rows of 20 um and more that cross 0.45
  or 0.60 mm, per eye (node tables of the 24 seeds): T0 3.75, rule A 3.13, rule B 2.13. The "vessels" score of
  a tile falls with that number (r = -0.52; -0.16 +- 0.07 per row), and both raters name a wide trunk at the
  zone first. With it in the model rule B minus T0 on "vessels" is +0.49 +- 0.34, not +0.75: a third of the one
  difference the panel shows belongs to the eyes of group B. (p_real is not touched: +2.45 +- 1.30.)
- The raters agree on the simulated tiles (r = 0.86 for p_real, 0.64 vessels, 0.69 bed).
- **What the raters named, by group** (tiles of 8 in which rater 1, rater 2 use a word of the family):
  "spokes, from every side" T0 3, 0; A 2, 2; B 5, 1. "Too many" T0 2, 3; A 0, 2; B 2, 1. "Wavy, knobbly, worm,
  wiry" T0 3, 5; A 3, 3; B 3, 0: the lobules tiles read as wavy before any rule, and fitted tiles under rule A
  are still described as "long straight wide spokes" and "uniformly bright and smooth". "Loop, parallel pair,
  hairpin" T0 2, 3; A 4, 4; B 1, 1. "Closed mesh, honeycomb" 4 of 8 in every group (the fitted tiles). Scan
  lines and grain: every real tile, by both. No family of words falls from T0 to A. One B tile drew "slender
  tapering vessels".
- **A trivial difference he did not report**: the outermost columns of every real tile are dark: their mean
  over that of their neighbours is 0.575 (0.553 to 0.624) in real tiles and 0.96 to 1.05 in all 24 simulated
  ones. It tells real from simulated without a miss, and rater 1 saw it. The same holds for the step of the row
  means from row to row (7.5 against 3.6 to 3.9: scan lines). Neither tells the simulated groups apart; between
  them nothing in the files does (best separation of A from T0 by any file statistic: 0.77 of the pairs), except
  that B has a slightly lower spread of grey (54.2 against 55.5), which is what a taper does. What he reported
  holds as he reported it (file size, black and white pixels, the three bright fitted eyes in A and B). The
  tiles are 32 PNG files of one format with the key's byte counts; their order has 24 runs of groups (24.6
  expected by chance).

**What the panel supports.** (1) Every simulated tile is told at once, mostly by things no twig rule touches:
no trace of a scan, a closed or cobweb bed, and among the vessels a wide trunk at the rim of the zone,
vessels from every side, trunks that keep width and brightness to a blunt end. (2) Rule A changes nothing that
these raters see. (3) A weak hint for the taper, a third of which is the eyes. It does not support choosing A
over B, and it does not support applying A. Its limits: two AI raters, one with the title of a task about
beds in its context; three groups of eight different eyes, not the same eyes three times; p_real on the floor
for every simulated tile, so that only the sub-scores could show a rule, and their spread between eyes (0.8)
is as large as the largest difference found.

## 3. Flow, two fields, targets (`code/net_checks.py`, `code/depth_checks.py`, `code/two_fields.py`, `code/t3_reach.py`)

I applied the rule with his `twigs.apply` to lobules 6003, fitted 6002 and sprouts 6001 (he: lobules and
fitted 6001) and looked at the result with my own code. `apply` did what it reports: in lobules 6001 6,534
nodes moved in the plane (19.53 um at most), 1,543 in depth, 1,206 pieces changed bed, 4,332 got the pathway
role, exactly those below 15 um, no lumen changed.

**Flow.** Other boundary conditions than his: every node of a drawn piece of 20 um or more is held at the
pressure of its tree (node table solved with the nominal flows from 62 and 18 mmHg), nothing else is given;
`hemo.py`, haematocrit 0.42 in drawn vessels and 0.36 elsewhere.

| A against as delivered | blood from the held arteries | capillary flow, beds 1 / 2 / 3 | SD over mean of speed, bed 1 | slow share, bed 1 | tiles of 0.5 mm, least to largest |
|---|---|---|---|---|---|
| lobules 6003 | x 0.987 | x 0.994 / 0.990 / 0.989 | 1.334 -> 1.331 | 0.147 -> 0.147 | 0.94 to 1.07 |
| fitted 6002 | x 0.986 | x 1.000 / 0.989 / 0.985 | 1.159 -> 1.156 | 0.106 -> 0.106 | 0.93 to 1.01 |
| sprouts 6001 | x 0.992 | x 0.997 / 1.005 / 1.015 | 1.433 -> 1.425 | 0.154 -> 0.153 | 0.95 to 1.09 |

The bed is fed as before. With the taper (rule B) the same held pressures drive 0.838 (lobules 6003) and 0.824
(fitted 6002) of the blood: his 0.83 and 0.79 hold.

**Two fields** (eye 6001, the only eye with a 6 mm field, 3 mm inside 6 mm; my own comparison: both ends to
1 nm in x, y and depth, lumen to 1e-12 mm, kind, bed, name of the role): as delivered, T0, T6@20 and T6+T3@20;
lobules, fitted and sprouts each: of 6,458 drawn pieces in the field proper 0 are missing and 0 differ, both
ways, and the same in squares of 2.6 and 3.4 mm; the other pieces are as delivered (lobules its own 39 and 36).
T3 decides the same for all 154 twigs with a piece in the field proper, in all three designs. How near it is
to deciding otherwise: over eyes 6001 to 6008 every one of the 1,301 tips of the 1,152 twigs that enter the
field proper has its unit listed in the description of the 3 mm network, but the farthest tip lies 1.862 mm
from the centre, 38 um inside the margin that lobules and sprouts build (1.9 mm). His claim holds where it can
be checked, and his caveat about T3 is met with 38 um to spare.

**Targets** (label cut 15 um; before -> after A):

| | lobules 6003 | fitted 6002 | sprouts 6001 |
|---|---|---|---|
| kept length in the superficial bed, mm/mm2 (specification 4.2; ROSE-O 4.4) | 4.09 -> 3.89 | 3.95 -> 3.96 | 4.18 -> 3.78 |
| kept arterioles + venules across 1.2 mm, superficial | 15 + 14 -> 16 + 13 | 14 + 16 same | 15 + 13 -> 14 + 11 |
| twigs below 15 um where they leave a kept vessel, per mm2 (node table) | 6.4, 7.8 same | 7.1, 7.3 same | 7.9, 7.8 same |
| of them still superficial themselves | 5.8, 6.0 | 7.0, 6.8 | 6.7, 6.0 |
| artery-vein crossings among kept vessels of the superficial bed (G1: 10 to 28) | 20 -> 21 | 21 -> 19 | 11 -> 10 |
| artery-vein crossings among all drawn vessels | 70 -> 85 | 68 -> 71 | 72 -> 84 |
| of them with lumens that overlap in depth (G4: 0, tolerance 0) | 0 -> 3 | 0 -> 2 | 0 -> 6 |
| drawn length with its centre below the IPL/INL border | 0 -> 8.3 % | 0 -> 1.6 % | 0 -> 13.0 % |
| of it labelled arteriole or venule (15 um and more), mm per field | 1.5 | 0.16 | 3.2 |
| drawn length with its lower wall below z_inl_opl (H2: 0, tolerance 0) | 0 -> 0.56 mm | 0 | 0 |

With T6@20 alone no drawn piece leaves its layer; crossings among all drawn vessels 70 -> 85 (lobules 6003), of
them with overlapping lumens 0 -> 3; kept length 4.09 -> 4.13.

- Pathways per mm2, crossings among kept vessels and kept length stay inside what section 4 and target G1
  allow: as he says. The labels of large vessels lose what dives, in two designs: 0.2 to 0.4 mm/mm2 and up to 3
  vessels on the 1.2 mm circle.
- **T3 moves a rule of the specification that he does not name.** Section 3.4 puts every drawn vessel at the
  top of the ganglion cell layer or in the nerve fibre layer and keeps its lower wall 6 um above z_inl_opl
  (rule 5; target H2). Under A 8 to 13 % of the drawn length of lobules and sprouts runs in the inner nuclear
  layer, 1.5 to 3.2 mm of it labelled arteriole or venule, and where a twig is sent to the deep bed its wall
  lies below z_inl_opl. Section 4 is not the only section that T3 would rewrite.
- **The wave makes crossings.** 12 to 15 new artery-vein crossings among drawn vessels per field (a fifth
  more: vessels that ran side by side now cross), 2 to 6 of them with lumens that run through each other (my
  criterion: the two pieces that cross are nearer in depth than the sum of their radii; he counted 0.75 ->
  1.25 to 1.5 per eye by his). Where a side branch leaves inside a twig the junction moves across one row and
  the first node of the branch across another: 12 to 23 new kinks of more than 45 degrees per field, 1 to 5
  pieces turned round, single pieces 0.3 to 2.2 times their length in the plane. And what hangs on a moved node
  is stretched: 32 (lobules), 43 (sprouts) and 136 (fitted) capillaries and ties more than double in length.
  All of it is below the pixel of every device; all of it is in the network and in its exact labels; none of it
  arises if the rule is applied before crossings are separated and capillaries are laid, as he advises. On the
  finished networks of round 2 it would arise, and not equally in the three designs.

## 4. Anatomy or fit; and is something simpler as good?

**T6 is fitted to the picture.** Its amplitude and wavelengths (8 um rms at 150 to 400 um) were set so that the
vessels of 15 to 20 um read, by his counter on Triton pictures, about as straight as real vessels of the same
apparent width, and then checked on the same statistic. No measurement of the course of arterioles and
venules of 10 to 20 um is cited, and the verified research has none: its only tortuosity is of capillary
segments at the zone (1.31 +- 0.40, Neriyanuri 2023). That real small vessels wind more than the rows of the
node table is a fair reading of the pictures (and scan jitter is not the reason: shifting every row of a render
by a random 0.21 or 0.42 px leaves the share of straight vessels at 0.61 to 0.62, `work/counterfactual.log`),
but the numbers are a fit, on one device, of one statistic. And "as straight as real ones on every circle"
describes a mixture: the treated vessels are waved to 7.6 um rms where real ones of their width have 6.2,
while the vessels of 20 um and more stay at 3.0 to 3.4 um where real ones have 5.3.

**T3 has an anatomical idea and the wrong geometry.** That a fifth of the arteriolar branches feed the
intermediate bed first is measured (An 2020: 79 to 21). That such a branch dives within 60 um of where it
leaves its vessel and then runs for 0.2 mm and more as a vessel of 10 to 20 um inside the inner nuclear
layer is not: the specification, from the same sources, keeps arterioles and venules in the superficial
layers and lets a vessel between beds go down at the tip. The rule is also not a function of the eye: it
reads the units that one design wrote into its description and asks one field's network what hangs on a twig.

**Something simpler is as good.** T6 at 20 um alone takes the spokes that A takes (lobules, 6 pairs: -1.33 +-
0.29 by his measure against -1.62 +- 0.28 for A; -2.08 +- 0.39 against -1.79 +- 0.33 by mine), costs as little
flow (0.985), keeps two fields the same, treats the three designs alike (the same 6,534 nodes move in each)
and every device alike, and leaves every drawn vessel in its layer. What T3 adds is the removal of a tenth of
the bright lines from the superficial slab of two designs on two devices, at the prices of section 3.
And simplest of all, nothing: the panel could not tell.

## 5. The diagnosis of his section F: the trees, or the instrument?

### 5.1 What the sources behind "9 pairs" and "7 pairs" say

Based on articles retrieved from PubMed. Yu et al. 2010 ([doi:10.1167/iovs.10-5415](https://doi.org/10.1167/iovs.10-5415)),
abstract: "The parafoveal region was supplied by dense vasculature with approximately nine closely arranged
pairs of arterioles and venules. Each arteriole had abundant branches and a high degree of asymmetry (~10
generations and 3.5 orders within 1.2-mm length). Only a few arterioles (average ~2.9) supplied the terminal
capillary ring." Bonnin et al. 2015 ([doi:10.1097/IAE.0000000000000839](https://doi.org/10.1097/IAE.0000000000000839)),
abstract: "The SCP was composed on average of 7 pairs of arterioles and venules obvious on each 3-mm x 3-mm
optical coherence tomography angiography scanning area." (The bodies were not accessible to the research check
either.) Neither counts on a circle. The 1.2 mm of Yu 2010 is a length of an arteriole; the nine pairs are
the vessels that supply the parafovea, Bonnin's seven pairs those obvious on a whole scan. "Count on a circle
of 1.2 mm radius" is the research table's proposal of how to count on a graph (row 38, column "on the graph"),
and the specification's table and his section F took it for the measurement.

Held against the node tables: 14 to 18 supplying vessels are measured; the trees have 23.4 vessels of 20 um
and more that run into the field, 16.9 of 20 um and more and 9.2 of 25 um and more on the 1.2 mm circle. And
the second sentence of Yu 2010 is something the trees can be held against and do not have: about ten
generations within 1.2 mm of an arteriole, a trunk that keeps its size and sheds small branches, against 2.9
side branches per mm and a trunk that halves in a few forks (the node table draws nothing below 8 um, so its
first-order branches are missing by construction; the forks are not). This is what both raters describe:
"many vessels of similar middle width, not a few trunks with dim fine branches"; real trunks "carry short thin
side branches every 10 to 20 px".

Histology does not say that vessels of 15 to 20 um are rare near the fovea: its third order is 17.9 +- 4.2 and
18.8 +- 4.0 um (An 2020) at about ten feeding and ten draining per mm2 (An 2020, Cabral 2022). It says they are
branches. Whether many of them cross a circle depends on their length, which no source in hand gives.

### 5.2 How the renderer draws a lumen of a known size (`code/synth_lumens.py`, `work/synth/`, `work/synth_tables_a160.json`)

Synthetic networks of my own: a Voronoi bed (capillaries of 6.5 um, 22.8 mm/mm2) round a zone, fourteen straight
vessels of 12 to 40 um (each lumen once as an artery with a free zone of 25 um and once as a vein), four trunks
in the corners, the layer file of a delivered network; four scenes per device through the judging renderer. By
his measure the bed reads 0.358 +- 0.049 V and 17.3 um (real 0.379 +- 0.078, 18.8), with 34 / 46 / 57 / 65
crossings per circle (real 29 / 43 / 54 / 66): a little dimmer and more even than a real bed.

| Lumen (um) | Triton: brightness (V) | apparent width (um) | width - lumen | AngioVue: brightness | width | width - lumen | by Mo's method, AngioVue |
|---|---|---|---|---|---|---|---|
| 12 | 0.57 | 19.5 | +7.5 | 0.56 | 19.6 | +7.6 | +7.7 |
| 15 | 0.65 | 19.9 | +4.9 | 0.63 | 20.9 | +5.9 | +7.2 |
| 18 | 0.71 | 21.1 | +3.1 | 0.71 | 23.2 | +5.2 | +4.2 |
| 20 | 0.77 | 22.4 | +2.4 | 0.76 | 24.9 | +4.9 | +4.7 |
| 25 | 0.84 | 26.4 | +1.4 | 0.83 | 27.4 | +2.4 | +2.1 |
| 30 | 0.91 | 29.7 | -0.3 | 0.92 | 31.5 | +1.5 | +2.1 |
| 40 | 0.97 | 39.4 | -0.6 | 0.99 | 40.2 | +0.2 | +1.9 |

(Median of 32 crossings; quartiles within 0.03 V and 1.5 um. Arteries and veins read alike. Read directly at
the known place the top is 0.04 to 0.06 V higher and the width 0.4 to 1.8 um larger than his least-of-thirds
reading.) On this bed every one stands out and every one is followed as a straight spoke (rms 0.6 to 1.9 um).
His own records of the rendered eyes give the same map, and what stands out on a bed as uneven as a real one
(lobules): 0.18 of the crossings on drawn vessels below 12 um, 0.28 at 12 to 15, 0.68 at 15 to 18, 0.83 at 18
to 20, 0.95 at 20 to 23, all above (`work/extra_tables.log`, E).

So the renderer widens a thin vessel and not a wide one, and its Triton preset draws 18 to 25 um 1.0 to 2.5
um thinner than its AngioVue preset. What is published: Mo et al. 2016
([doi:10.1167/iovs.15-18932](https://doi.org/10.1167/iovs.15-18932); AngioVue against adaptive-optics
fluorescein angiography, 273 segments, lumens 3.6 to 38.7 um, mean 14.2): +5.7 +- 3.2 um, "no association" with
calibre, though the three SDs of the paper (6.3, 5.9, 3.2 um) imply -0.19 um per um (my arithmetic). By Mo's
own method (read in steps of 2.5 um) the renderer has +7.7 to +2.1 um between 12 and 30 um (-0.34 um per um):
within 1.7 um of the line that Mo's SDs imply, and 3.6 um short of Mo's constant 5.7 at 25 and 30 um. For
wider vessels the comparisons of `research/imaging_verified.md` give +2.7 to +6 um (+4.7 near 50 um; Yao
2021), where the renderer gives +1.9 (AngioVue) and nothing (Triton).

### 5.3 What real pictures show for the same classes (`work/extra_tables.log`, `work/counterfactual.log`)

By his measure, crossings of 0.6 to 1.2 mm.

**Number by apparent width, whether or not they stand out** (under 18 / 18-20 / 20-22 / 22-24 / 24-26 / 26-30 /
30-36 / 36 um and more, per circle): real Triton 13.9 / 10.3 / 8.1 / 5.3 / 3.6 / 3.5 / 1.4 / 0.8; lobules 19.1 /
14.5 / 7.9 / 4.8 / 2.8 / 3.7 / 1.2 / 0.3. Their median brightness: real 0.38 / 0.40 / 0.42 / 0.45 / 0.53 / 0.69 /
0.86 / 0.91; lobules 0.40 / 0.48 / 0.57 / 0.70 / 0.82 / 0.87 / 0.92 / 0.95 (fitted and sprouts alike; PLEX and
AngioVue like Triton). A real picture has as many lines of 20 um and more of apparent width as a rendered one
(22.7 against 20.7 per circle); in the real one those of 20 to 26 um are as dim as the bed, in the rendered
one they are bright.

**Are the dim wide lines of real pictures the vessels of 15 to 20 um, drawn wide and dim by the real
instrument?** That is the other explanation in its strongest form, and it can be tested without knowing a
lumen: a vessel is straighter than the bed.

| Real Triton | per circle | brightness | followed 200 um | length over chord | rms from a line (um) | straight |
|---|---|---|---|---|---|---|
| stand out, 22 um and wider | 8.3 | 0.79 | 0.98 | 1.028 | 5.3 | 0.52 |
| stand out, under 22 um | 1.7 | 0.66 | 0.97 | 1.039 | 6.0 | 0.38 |
| do not stand out, 24 um and wider | 2.6 | 0.38 | 0.95 | 1.177 | 11.4 | 0.04 |
| do not stand out, 22 to 24 um | 3.6 | 0.40 | 0.93 | 1.157 | 10.5 | 0.06 |
| do not stand out, 20 to 22 um | 7.0 | 0.40 | 0.94 | 1.176 | 11.4 | 0.06 |
| the bed (under 20 um) | 23.7 | 0.38 | 0.95 | 1.181 | 11.9 | 0.04 |

The dim wide lines are bed: as crooked as the capillaries, on all three devices. And the real bed hides no
straight lines: 4 % of its crossings are straight, where the rendered bed of lobules, which does hold the twigs
below 15 um, has 14 %. His own test says a thin straight line one bed SD above the bed is followed as straight
in 0.31 of the cases and at two SDs in 0.62; so a real picture can hide 1 to 4 straight vessels per circle at
most, and the rendered pictures have about 8 straight lines per circle on drawn vessels below 20 um. **The long
straight vessels of 12 to 20 um of the rendered pictures are not in the real pictures, bright or dim.**

**Brightness of the vessels that stand out at the same apparent width** (20-22 / 22-24 / 24-26 / 26-28 / 28-30 /
30-36 / 36+): real Triton 0.68 / 0.71 / 0.76 / 0.77 / 0.83 / 0.86 / 0.92, rendered 0.71 / 0.76 / 0.82 / 0.85 / 0.89
/ 0.92 / 0.95 (0.03 to 0.08 V brighter); real AngioVue 0.78 / 0.81 / 0.85 / 0.87 / 0.89 / 0.93 / 0.96, rendered 0.66
/ 0.72 / 0.78 / 0.84 / 0.87 / 0.90 / 0.98 (0.02 to 0.12 V dimmer). No error of one sign on both devices: the
brightness of a vessel of a given apparent width is right to about +- 0.07 V. Their width: real 25.8 (Triton)
and 26.3 um (AngioVue); rendered 22.9 and 24.1 um on the same trees.

**Counterfactuals on his records of the 16 pictures as specified** (his threshold code run again):

| | lobules: stand out | spokes | fitted: stand out | spokes |
|---|---|---|---|---|
| as rendered (real: 10.2 and 2.45) | 16.3 | 8.1 | 20.9 | 8.3 |
| instrument: drawn vessels 0.07 V dimmer | 14.0 (38 % of the excess gone) | 8.1 | 15.7 (49 %) | 8.3 |
| instrument: drawn vessels 0.07 V brighter | 22.5 | 8.1 | 26.0 | 8.3 |
| instrument: drawn vessels of 18 um and more 2.5 um wider | 16.9 | 8.1 | 21.1 | 8.3 |
| instrument: every row shifted by a random 0.21 px (the picture measured again; both designs: 18.6 and 8.2 before) | 16.8 (-1.9) | 7.8 (-0.4) | | |
| trees: no drawn vessel below 15 um crosses | 15.4 | 5.8 | 15.1 | 5.4 |
| trees: none below 20 um | 10.0 | 3.8 | 9.4 | 3.5 |

A picture of the bed and of the drawn vessels of 20 um and more alone has the real number of vessels that
stand out and 1.5 times the real spokes.

### 5.4 The shares

| Part of the tell | Size | The trees' share (node table) | The instrument's share | A design's share |
|---|---|---|---|---|
| Straight radial lines among all crossings (spokes) | 8.2 per circle against 2.45 (his counter); 6.3 against 1.5 (mine) | at least 94 %: 76 to 81 % of the excess on drawn vessels below 20 um (41 to 48 % below 15 um, a third on 15 to 20 um), 19 to 24 % on vessels of 20 um and more, which alone give 3.4 where a real picture has 2.45 in all | at most 6 % (0.4 per circle, the scan jitter the renders lack); brightness and width do not enter this count | none |
| Vessels that stand out | 16.3 (lobules) against 10.2 by his counter; 1.6 to 1.9 times by an absolute threshold at every level | at least a half, and all of it if the instrument is right: the whole excess sits on drawn vessels below 20 um | none to about a half by his counter (0.07 V dimmer: 38 to 49 %; jitter: 1.9 per circle; not additive), up to two thirds by an absolute threshold (0.07 V is the step from T 0.50 to 0.57: 17.2 -> about 12 against a real 9.6). The sign is not known: on Triton the real pictures ask for dimmer, on AngioVue for brighter | fitted: 4.6 of its 10.7 are its even bed acting on his threshold |
| Apparent width of those that stand out | 21.4 to 23.4 um against 24.0 to 28.4 on the four circles; medians 22.9 against 25.8 (Triton), 24.1 against 26.3 (AngioVue) | the mix: more vessels of 15 to 20 um among those that stand out (about 1 to 2 um of the median) | a third of the deficit at least, possibly all: 1.0 to 2.5 um on Triton by the presets alone (its preset against the AngioVue preset, while the real devices agree to 0.5 um); on AngioVue 1.5 um at 25 to 30 um against the line that Mo's SDs imply and 3.6 um against Mo's constant 5.7; from 25 um up the renderer adds nothing where 2.7 to 6 um are published | none |
| "Too few wide ones" (30 um and more of apparent width on 1.2 mm: 2.5 to 3.4 against 5.0) | | not shown: the node tables hold 9.2 rows of 25 um and more and 3.2 of 30 um and more there | all of it within what is known: with 2.5 um of widening the rows of 27.5 um and more read 30 um, and there are about as many as real pictures show | none |
| Course of the vessels of 20 um and more | 3.0 to 3.4 um rms from a line in the node table and in the picture, real 5.3; 76 to 84 % straight, real 52 % | all | none (row jitter leaves it unchanged) | none |
| A wide vessel at the zone (not in his section F) | vessels that stand out and look 26 um or wider on 0.45 mm: 1.1 to 1.4 per rendered picture, 0.47 per real one; 0.8 rows of 25 um and more per eye, all venous | all, as far as it goes (the renderer under-widens, so the real difference is larger) | none | none |
| Direction | 0.45 to 0.49 of those that stand out within 20 degrees of the radius on 0.8 to 1.2 mm, real 0.38 to 0.40 | all (small) | none | none |

So his diagnosis stands in its main line: what remains is in the node table, in the number of long, nearly
straight vessels of about 12 to 25 um that run towards the fovea, in the straightness of the wider ones, and
in wide vessels at the rim of the zone. Three of its sentences do not stand: that histology counts 9 pairs
on that circle (5.1); that real vessels are "wider" and the trees' calibre is at fault (the width is the one
part where the instrument has the larger share); and the number "18.8 against 10.2" as a count of vessels
(it is a count against a bed, and up to half of its excess is within the uncertainty of the instrument's
brightness).

### 5.5 What evidence would be needed to be sure

1. **Brightness and apparent width of vessels of known lumen between 10 and 30 um, on each device, by this
   counter.** Either paired adaptive-optics and OCTA pictures of the same vessels (Mo 2016 had 273 matched
   segments and published only the difference of widths), or a flow phantom with channels of 12 to 30 um
   (Su's channels are 8, 12, 24 and 32 um, and nothing for a display). It would fix the +- 0.07 V and the
   +- 2.5 um on which the count and the calibre hang.
2. **Counts by lumen on circles about the fovea in real eyes**, and the length and branching of the vessels of
   15 to 20 um: adaptive-optics montages, or the confocal flat mounts behind Yu 2010 and An 2020 (number of
   vessels of 15, 20 and 25 um and more that cross circles of 0.6 to 1.2 mm; side branches per mm of an
   arteriole, which Yu puts near eight and the node table at 2.9). The bodies of both papers were not
   accessible.
3. **Inside the project, cheap:** (a) render the same eyes with the drawn vessels below 20 um 0.07 V dimmer
   and with a row jitter, and count on the pictures (my figures for these are counterfactuals on records, not
   renders); (b) count the labelled vessels on circles of 1.0 to 1.5 mm about the fovea in the HRF labels and in
   the fundus drawings of the same model: the fundus scorecard has the distance from the fovea to the nearest
   vessel (0.105 against 0.107 disc-fovea distances) and to the nearest vessel wider than 40 um (0.23 against
   0.25), which the model meets, but no count on a circle; (c) the same panel paired (each eye as specified
   and under each rule), with human graders if any can be had.

## 6. Faults

| # | Severity | Fault | Evidence | Remedy |
|---|---|---|---|---|
| 1 | the recommendation does not follow | T3 is in the recommended rule. By his own two counts it adds nothing; it contradicts section 3.4 and target H2 of the specification; it puts bright vessels into the deep slab; it acts on two of three designs and two of three devices | sections 1.4, 3; spokes of T6@20 alone -1.33 +- 0.29 against -1.62 +- 0.28 with T3; 8 to 13 % of the drawn length in the inner nuclear layer; deep slab 3.2 -> 5.1 lines per circle at 0.60 V in lobules, 5.8 -> 6.2 in fitted; PLEX unchanged | drop T3 |
| 2 | the recommendation does not follow | The panel, judged after the recommendation was written, does not support it | section 2: A minus T0 +0.25 p_real (p 0.87), -0.06 vessels; the one hint is for B, and a third of it is the eyes | do not present A as preferred by any judge; pair the next panel |
| 3 | wrong number | "Histology counts about 9 pairs across the circle of 1.2 mm radius, OCTA about 7" (his section F; the specification's table; target G3) | section 5.1: the abstracts of Yu 2010 and Bonnin 2015 | say what is measured (7 to 9 pairs of supplying vessels; ten generations per 1.2 mm of arteriole) and compare the count on a circle with real pictures |
| 4 | weak evidence | "Vessels that stand out" is taken as a count of vessels; it is a count against the bed, and sensitive to the instrument | section 1.4: 16.3, 20.9, 14.5 on the same trees; section 5.3: 0.07 V = 38 to 49 % of the excess; row jitter 1.9 per circle | lead with the spokes; give an absolute count beside his; state the excess as 1.3 to 2.1 times |
| 5 | weak evidence | Section F, item 2: the trees bring the blood in vessels that are too thin; real eyes show "fewer and wider ones" | section 5.2 and 5.4: the renderer adds nothing to a lumen of 25 um and more; the Triton preset is 1.0 to 2.5 um thinner than the AngioVue preset; 9.2 rows of 25 um and more against 9.6 real vessels of 26 um and more of apparent width on 1.2 mm | do not put calibre to the trees until the widening of 20 to 40 um is measured |
| 6 | weak evidence | T6 is called the waviness "of real small vessels"; it is a fit of one picture statistic on one device, and "as straight as real ones on every circle" is a mixture of treated vessels waved past real ones and untreated ones left straighter | section 4 | say so; if it is kept, set it to 7 um as his own numbers ask, and state that the vessels of 20 um and more are untouched |
| 7 | weak evidence | Tried on two of the three designs of round 2, two of three devices, flow and two fields on one eye, the deep slab once by eye | my runs: sprouts behaves as lobules; PLEX does not show T3; flow on three other networks and two fields on three designs hold | as done here |
| 8 | weak evidence | The panel is not paired, and its groups differ in their eyes in the feature the raters weigh most | section 2: wide rows near the zone 3.75, 3.13, 2.13 per eye | pair it; report the eyes of each group |
| 9 | minor | A trivial difference between real and simulated tiles is not reported: dark outermost columns (0.575 of their neighbours) in every real tile | section 2 | crop one column from every tile, or say it |
| 10 | minor | The cost of applying the rule to finished networks is understated: 12 to 15 new artery-vein crossings among drawn vessels per field, 2 to 6 with overlapping lumens, 12 to 23 new kinks at side branches, 32 to 136 stretched attachments | section 3 | apply before crossings and beds; let a side branch start with the displacement of its junction |
| 11 | minor | "7 twigs dive in fitted" is eye 6001 at the cut of 15 um; at 20 um 11 to 27 dive | `work/jobs1.log`, `work/net_tables.log` | |
| 12 | minor | Classes "of an eye of average calibre" are held against pictures of eyes whose calibre is 0.96 on average | section 1.1: 25.4, not 27.6, rows of 15 um and more on 1.2 mm | count by the lumen the eye has when a picture is the comparison |
| 13 | minor | "The taper at 15 um has no effect on either count": by an absolute threshold it takes 1.6 +- 0.25 lines per circle | section 1.4 | |
| 14 | not a fault of his: missing | Wide vessels at the rim of the zone, which both raters put first, are not in section F | sections 2, 5.4 | add it to the list for the owner |

Not faults: his node tables, his tree counts, his counter's numbers, his paired differences, his flow figures
for A and B, his two-field check, his label counts, his account of the tiles as far as it goes, and his own
catch of the role fault at 13:01 (the roles are right in what `apply` writes now: 4,169 of 4,169 pieces below
15 um in lobules 6003).

## 7. Verdict

**Which rule.** None before the round 2 panels. The three designs share their trees, so the tell is common
to all of them and takes nothing from the comparison of beds; a rule that treats the designs unequally (T3)
would; and the one judged trial of a rule found no effect of it. Judge the designs on the networks they
delivered, and say in the panel's notes that vessels are common to all designs and what their known tells
are (a wide trunk at the zone; many straight vessels of middle width from every side; trunks that keep
width and brightness to their ends).

**If one is wanted all the same**, the only one that survives is the course rule alone:
`twigs.apply(net, "T6@20")` (the label cut stays 15 um by default), on every network of all three designs,
pictures and anatomy measured on the same networks, and never `T3`, never `T1`. It takes 1.3 to 2.1 of the
4.8 to 5.7 excess spokes per circle, costs 1.5 % of the flow at held pressures, keeps two fields the same, and
makes two to three crossings with overlapping lumens per field that the designs did not make.

**What section 4 of `capillaries_spec.md` would have to say.**

With no rule (the verdict), three corrections of what it says now:
1. In its table, the cell "about 9 pairs (histology), 7 (OCTA)" under "kept arterioles and venules across the
   1.2 mm circle", and the sentence "the 9 pairs across the 1.2 mm circle would need 20 um": no source counts
   on a circle. Measured are about nine pairs of arterioles and venules that supply the parafovea, each
   arteriole with about ten generations of branches within 1.2 mm of its length (Yu 2010, abstract), and seven
   pairs obvious on a 3 mm scan (Bonnin 2015, abstract). On the circle of 1.2 mm radius real superficial slabs
   show 15.5 +- 2.6 (Triton, 36 eyes), 15.5 (PLEX) and 13.7 +- 2.9 (AngioVue) vessels that stand out from the
   bed, 9.6 of them 26 um or wider in the picture (the counter of the twig experiment); the node tables hold
   48.0 rows there, 25.4 of 15 um and more, 16.9 of 20 um and more, 9.2 of 25 um and more (lumen as the eye
   has it). Target G3 with it.
2. A paragraph "what a pathway vessel looks like": through the judging renderer a pathway vessel is a bright
   straight line (a lumen of 12 um reads 0.57 of the plateau and 19.5 um wide; 15 um 0.65 and 20 um), and so is
   a kept vessel of 15 to 20 um (0.65 to 0.77; 20 to 22 um). The drawn vessels below 20 um carry the whole
   excess of vessels that stand out and three quarters of the excess of straight radial lines of a rendered
   superficial slab; the vessels of 20 um and more the rest. No rule for twigs removes this; it is a property
   of the node table and a question for the owner (risks; questions).
3. "They are what histology calls the arterioles and venules of the second order (10.9 and 12.1 um)": the
   counts it sets beside its twigs (9 to 11.6 and 10 to 11 per mm2) are counts of the vessels that leave the
   large vessels, the third order of the research table (17.9 and 18.8 um); the twigs below the cut have 10.5
   to 15 um. Say which is meant.

If the course rule were taken into the specification later, section 4 would in addition have to say:
- two numbers, not one: `twig_cut` = 0.205 mm2 (15 um) says which drawn pieces are pathway vessels in the
  labels; `course_cut` = 0.3555 mm2 (20 um) says which drawn pieces are waved; a kept vessel of 15 to 20 um
  then no longer "keeps its course", and the sentence must be: a drawn piece keeps lumen, type, flow label and
  depth; below the course cut its place in the plane is the node table's moved across its row by amplitude x
  ease x w(s) (three sines of the length from the base of its twig, wavelengths 150 to 400 um, phases and
  wavelengths hashes of eye, vessel type, the tissue site that names the twig and the number of the wave;
  ease = min(1, s / 40 um) x min(1, length to the farthest tip / 40 um); amplitude 7 to 8 um rms; no node more
  than 20 um from its row); a side branch inside a twig starts with the displacement of its junction;
- where it is applied: in step 1 of 3.4, when the segments are cut into pieces, before crossings are found
  and separated (3.4, steps 3 to 5), before the capillary-free zones and before any bed is laid, so that G4,
  H1 and I1 to I3 are measured on the waved course; the node table is not changed and `tree_segment` still
  names the row, but a piece below the course cut no longer lies on it;
- its evidence, as it is: fitted to the straightness of vessels that stand out in Triton pictures; 1.3 to 2.1
  spokes per circle fewer of an excess of 4.8 to 5.7; not seen by two raters; no anatomical measurement behind
  its two numbers.

Section 4 should not take T3. If the owner wants twigs that serve no superficial bed to leave the
superficial layers, that is a change of section 3.4 (rule 2 and rule 5), of target H2 and of what the deep
slab of each device shows, to be decided there and in the plan of the eye, not in a rule applied to networks.

## 8. Limits of this verification, and files

- The rule was applied with his `twigs.apply`; I did not write the rule a second time. Its output was checked
  from outside (what moved, by how much, which pieces changed bed, lumen and role).
- Flow: three networks (lobules 6003, fitted 6002, sprouts 6001), pressures held on the wide trees; I did not
  repeat his solve with given inflows. Two fields: eye 6001 only, because no other eye has a 6 mm field.
- My synthetic bed is dimmer and more even than a real one; the share of single lumens that stands out on it
  is an upper bound, the brightness and the width are not affected.
- The counterfactuals of section 5.3 change his records of crossings, not pictures (except the row jitter).
- The shares of section 5.4 are bounded by two numbers I took from the pictures themselves (+- 0.07 V, 1.0 to
  2.5 um); no measurement of a real vessel of known lumen was in hand.
- PLEX: one rendered eye. Sprouts: two rendered eyes. Rule A and B on Triton: 12 pictures each (his 8 and my
  4), not paired with real eyes.
- I did not run his `test_spokes.py` (it writes into his folder); his counter was checked by running it on
  real and rendered pictures and on my single lumens instead.
- Giarratano's regions, the ROSE-1 test folders and OCTA-500 were not opened. Nothing was written outside
  `OCTA/twigs/verify/`. Three PubMed requests were made, by author and title words only.

Files: `verify/log.md` (the running log); `verify/code/` (every script named above); `verify/work/` (`tree_count.json`,
`tree_tables.log`, `panel_scores.json` and `.log`, `panel_eyes.json`, `panel_adjust.log`, `measured.jsonl`,
`count_tables.log`, `extra_tables.log`, `counterfactual.log`, `deep_paired.log`, `network_circles.log`,
`net_tables.log` and `net_checks_*.json`, `depth_checks.log`, `two_fields.json`, `t3_reach.json`,
`synth_tables_a160.json` and `synth/`, `test_mycount.log`, `renders/` with `jobs1.log`); `verify/sheets/`
(`deep_slabs_6001.png`, `my_counter_marked.png`).
