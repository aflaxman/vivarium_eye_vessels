# Check of `code_integration.md`: the measurements on which the capillary model will be attached

An independent check of the note `code_integration.md`, of its numbers in `code_measurements.json`
and of its six figures. The repository was read only and nothing in it was changed. Paths
without a directory are under `src/vivarium_eye_vessels/` of `/home/user/vivarium_eye_vessels`
(commit c632059; the eyes of the note were grown at 1939139, and no file under `src/` or `tests/`
differs between the two). The scripts of the check are in `_scripts/check/` beside the note.

Contents: [1. Verdict](#1-verdict) · [2. What was recomputed](#2-what-was-recomputed-and-how) ·
[3. Eye by eye](#3-the-headline-numbers-eye-by-eye) · [4. Corrections](#4-corrections) ·
[5. The average eye](#5-the-average-eye-what-the-six-eyes-overstate) ·
[6. Statements about the code](#6-statements-about-the-code-against-the-code) ·
[7. Figures](#7-the-figures) · [8. A side finding](#8-a-side-finding-outside-the-note-shared-edges) ·
[9. The summary with the corrections applied](#9-the-authors-summary-with-the-corrections-applied) ·
[10. Files](#10-files)

## 1. Verdict

The note can be relied on. Its numbers were recomputed with code written from its definitions
and agree; its statements about the code hold at the lines it cites; its figures show what their
captions say. Thirteen points need a correction or a qualification, none of which overturns a
conclusion. Four of them matter for the design:

1. **The six eyes are an unusual draw of three traits, not two** (C3). Besides wide calibers and
   small avascular zones they have a sparse macula: `h_macula`, the spacing of the tissue sites
   at the centre of the macula, is 0.1226 mm in the six against 0.1180 +/- 0.0048 in the model.
   The numbers of the 3 x 3 mm field follow that trait. In 24 further eyes the 3 mm field has 8 %
   more tissue sites, a median gap of 38.9 um where the note has 41, a 99th percentile of 158 um
   where it has 170, and 7.26 mm of vessel per mm^2 where it has 7.02 (section 5).
2. **The arterial length that overlaps a vein in projection is understated in the disc field**
   (C1): 20 % (17 to 25), not 19 % (16 to 23). The note tested the nearest venous centreline
   only.
3. **Positions do depend on the caliber trait, a little** (C4). The note says they do not. The
   growth state does not; the drawn paths do: nodes move by 1 to 4 um in the median and by up
   to 0.3 mm, and the number of ties between arteries and veins changes by up to a third.
4. **Two statements about what other rows would break are too narrow** (C7): rows in another
   layer are invisible to the fundus drawing and to the scorecard, but the growth film and the
   viewer draw them; and a third vessel type is painted by the viewer where it continues the
   path of an artery or a vein.

The other corrections are one table cell (C2), a statistic of the twelve eyes (C5), a shape that
is not the same in every eye (C6), a difference that the note left untraced and that is traced
here (C8), entries of the JSON file (C9), a unit (C10), a panel of a figure that is not to scale
(C11), two seeds that the task took for unseen (C12) and a count of quantities (C13).

Counted on the author's summary (37 entries of numbers, 10 things the state offers, 16
constraints, 15 extension points, 6 figures: 84 items), 78 are confirmed as they stand and 6
carry a correction or a qualification: the eyes measured (C3, C4), the overlap of arterial and
venous lumens (C1), and the constraints on rows in layer 0 and other layers (C7), on a third
type (C7), on depth (C1) and on the draw of the seeds (C3).

## 2. What was recomputed, and how

- **Eyes.** Seeds 2001 to 2012 (all twelve of the note) and 2013 and 2014 were grown again with
  `plexus.run(seed)` and `network.vessel_network(state, seed)`. The twelve tables and states are
  identical to the ones the note cached (every column, bit for bit). For section 5, 24 more eyes
  were grown (seeds 3001 to 3024).
- **The task named seeds 2011 and 2012 as eyes the note did not use.** It did: they are part of
  its second set (2007 to 2012, its section 1.6), and it holds per-eye records of them. Seeds
  2013 and 2014 were added as eyes that it has not seen (C12).
- **Code.** `_scripts/check/chk_lib.py` and `chk_measure.py` were written from the definitions in
  the note ("How it was measured" and the text above each table) before any of its scripts was
  read. They differ from the note's method on purpose: distances are exact distances to the
  segments of the table (the note takes the nearest of points 2 um apart), lengths in a field
  are the lengths of segments clipped to the field (the note sums pieces whose middle is in the
  field), crossings are proper intersections of segments found here (the note calls
  `vnv.anatomy.crossing_points`), and the template of directions was written out from the
  formula (the note probes the private function). The note's scripts were read afterwards, only
  to explain a difference.
- **Comparison, eye by eye.** For each of the twelve eyes 567 quantities were compared with the
  note's own per-eye records (`_scripts/cache/*_<seed>.json`): 6,804 pairs, with a tolerance of
  1 um on distances, 0.005 on shares and densities and 0.1 % elsewhere. 6,759 agree. Of the 45
  that do not, 12 are C1 (one per eye), 1 is C2 and 3 are C5; 18 are sums of two sampled
  distances that differ by 1 to 2 um, 6 are areas that differ by 0.1 %, 2 are distances that
  differ by 1.0 to 1.1 um, and 3 are shares of the disc field of seed 2004, where the note's
  two scripts count 82 and 81 venous terminals (a terminal that the removal of crossings moved
  off its site, which lies on the other side of the edge of the field) (`chk_compare.py`).
- **Comparison of the tables.** 1,380 numbers of the eight per-field tables of the note (1.1 to
  1.5, 2.3 to 2.5) were compared with six-eye means computed here (`chk_tables_of_report.py`).
  14 differ: 3 are C1; 7 were an error of the check, not of the note (the check had counted the
  two root rows as vessels; without them the note's numbers are reproduced: section 6.1); 3 are
  maxima that differ by 1.2 um; 1 is a share that rounds to 45 or 46 %.
- **The note's distances are 0 to 1 um too large, as it says.** Its centreline points are the
  middles of 2 um pieces, so the last micrometre before the tip of a vessel is not there. In the
  3 mm field of seed 2001 its map exceeds the exact distance by 0.13 um in the mean (0.3 um
  between 100 and 200 um, where the nearest vessel is often a twig tip) and by 0.9994 um at
  most. Medians are 0.1 um high, 99th percentiles 0.5 um.
- **Experiments repeated** with code of the check: the stand-in rows of section 5.3 and every
  reader of its table, the veins lifted in z, the links, the file round trips, the extra draw
  from the generator, the keys of the geometry, the field-independent random fields, the cost
  of growth, geometry and `to_volume`, the traits of seeds 1 to 4000 (and to 6000).

## 3. The headline numbers, eye by eye

Two of the note's six eyes (2001, 2002), two of its second set (2011, 2012) and two it has not
seen (2013, 2014). In the first four columns the value of the check stands before the note's own
record of that eye. The last two columns set the unseen eyes against the twelve.

| Quantity | 2001: check / note's record | 2002 | 2011 | 2012 | 2013 (unseen) | 2014 (unseen) | The twelve eyes of the note: mean (range) | 2013, 2014 inside that range? |
|---|---|---|---|---|---|---|---|---|
| Arterial terminals, 3 mm | 69 / 69 | 71 / 71 | 68 / 68 | 91 / 91 | 83 | 89 | 76 (68 to 91) | yes, yes |
| Venous terminals, 3 mm | 75 / 75 | 68 / 68 | 78 / 78 | 86 / 86 | 75 | 82 | 79 (68 to 90) | yes, yes |
| Arterial terminals, 6 mm | 196 / 196 | 209 / 209 | 218 / 218 | 230 / 230 | 225 | 223 | 217 (196 to 236) | yes, yes |
| Venous terminals, 6 mm | 200 / 200 | 209 / 209 | 218 / 218 | 229 / 229 | 213 | 239 | 222 (200 to 255) | yes, yes |
| Arterial terminals, disc field | 89 / 89 | 86 / 86 | 89 / 89 | 80 / 80 | 83 | 82 | 87 (79 to 95) | yes, yes |
| Arterial terminals, temporal-superior | 21 / 21 | 35 / 35 | 28 / 28 | 24 / 24 | 24 | 33 | 28 (21 to 35) | yes, yes |
| Arterial terminal to nearest venous terminal, 3 mm, median um | 136.5 / 136.5 | 134.9 / 134.9 | 120.6 / 120.6 | 120.0 / 120.0 | 136.7 | 114.9 | 132.8 (120.0 to 144.6) | yes, no (-2.4 sd) |
| the same, 6 mm | 155.0 / 155.0 | 153.0 / 153.0 | 160.3 / 160.3 | 149.5 / 149.5 | 156.8 | 132.0 | 153.4 (141.1 to 162.9) | yes, no (-3.3 sd) |
| Venous terminal to nearest arterial terminal, 3 mm, median um | 137.2 / 137.2 | 136.1 / 136.1 | 133.4 / 133.4 | 117.9 / 117.9 | 130.8 | 110.2 | 133.4 (117.9 to 144.3) | yes, no (-3.3 sd) |
| Arterial terminal to nearest venous vessel, 3 mm, median um | 56.8 / 56.8 | 27.2 / 27.2 | 16.5 / 16.5 | 44.4 / 44.4 | 56.1 | 57.5 | 49.0 (16.5 to 95.9) | yes, yes |
| Tissue to nearest vessel, 3 mm: median um | 41.3 / 41.4 | 46.3 / 46.4 | 38.5 / 38.6 | 36.0 / 36.1 | 40.0 | 37.8 | 39.6 (35.6 to 46.3) | yes, yes |
| 90th percentile | 105.9 / 106.1 | 119.9 / 120.2 | 101.0 / 101.2 | 90.3 / 90.5 | 100.6 | 92.3 | 100.6 (89.1 to 119.9) | yes, yes |
| 99th percentile | 158.4 / 158.9 | 213.1 / 213.7 | 160.2 / 160.4 | 142.5 / 142.7 | 159.6 | 137.0 | 160.7 (135.3 to 213.1) | yes, yes |
| largest | 217.7 / 218.3 | 297.4 / 298.3 | 239.7 / 240.4 | 242.9 / 243.3 | 233.3 | 224.9 | 237.6 (183.5 to 300.2) | yes, yes |
| Tissue to nearest vessel, 6 mm: median um | 43.7 / 43.8 | 44.9 / 45.0 | 42.2 / 42.3 | 41.0 / 41.1 | 44.0 | 40.9 | 42.2 (40.2 to 44.9) | yes, yes |
| 99th percentile, 6 mm | 176.1 / 176.3 | 187.1 / 187.4 | 174.9 / 175.1 | 158.5 / 158.8 | 172.4 | 163.8 | 169.8 (158.5 to 187.1) | yes, yes |
| Tissue to nearest vessel, disc field: median um | 50.5 / 50.5 | 53.1 / 53.2 | 53.7 / 53.8 | 49.5 / 49.6 | 51.1 | 50.6 | 51.1 (48.9 to 53.7) | yes, yes |
| Tissue to nearest vessel, temporal-superior: median um | 55.8 / 55.8 | 52.2 / 52.3 | 58.6 / 58.7 | 54.5 / 54.5 | 60.2 | 52.1 | 54.4 (50.9 to 58.6) | no (+2.3 sd), yes |
| Tissue to nearest artery, 3 mm: median um | 72.1 / 72.2 | 76.2 / 76.4 | 72.2 / 72.3 | 62.4 / 62.6 | 67.0 | 63.2 | 68.2 (59.8 to 76.2) | yes, yes |
| Vessel length, 3 mm, mm/mm2: all | 6.97 / 6.97 | 6.42 / 6.41 | 7.20 / 7.20 | 7.71 / 7.71 | 6.98 | 7.21 | 7.24 (6.42 to 8.03) | yes, yes |
| thinner than 15 um | 2.52 / 2.52 | 3.44 / 3.44 | 3.00 / 3.01 | 2.78 / 2.78 | 3.24 | 2.83 | 3.02 (2.52 to 3.51) | yes, yes |
| 15 to 30 um | 3.09 / 3.09 | 2.68 / 2.68 | 3.38 / 3.38 | 3.22 / 3.22 | 3.10 | 3.16 | 3.28 (2.66 to 3.92) | yes, yes |
| 30 to 60 um | 1.36 / 1.36 | 0.30 / 0.30 | 0.82 / 0.82 | 1.57 / 1.57 | 0.64 | 1.22 | 0.92 (0.30 to 1.57) | yes, yes |
| Vessel length, 6 mm: all | 6.67 / 6.67 | 6.60 / 6.60 | 6.89 / 6.89 | 7.09 / 7.09 | 6.69 | 7.16 | 6.97 (6.60 to 7.29) | yes, yes |
| wider than 60 um, 6 mm | 0.37 / 0.37 | 0.00 / 0.00 | 0.38 / 0.38 | 0.43 / 0.43 | 0.17 | 0.38 | 0.28 (0.00 to 0.43) | yes, yes |
| Vessel length, disc field: all | 6.80 / 6.80 | 6.22 / 6.22 | 6.30 / 6.30 | 6.57 / 6.57 | 6.48 | 6.48 | 6.48 (6.16 to 6.80) | yes, yes |
| Vessel length, temporal-superior: all | 5.29 / 5.29 | 5.69 / 5.69 | 5.11 / 5.11 | 5.33 / 5.33 | 4.80 | 5.65 | 5.39 (5.02 to 5.87) | no (-2.5 sd), yes |
| Fovea to nearest vessel, um | 359 / 359 | 431 / 432 | 477 / 477 | 473 / 474 | 469 | 459 | 403 (354 to 477) | yes, yes |
| Planned zone, radius trait, mm | 0.376 | 0.359 | 0.486 | 0.448 | 0.461 | 0.439 | 0.397 (0.359 to 0.486) | yes, yes |
| Innermost vessel beyond outline, median of 36 sectors, um | 93 / 94 | 240 / 241 | 76 / 77 | 112 / 112 | 156 | 98 | 128 (72 to 240) | yes, yes |
| Area inside innermost vessels, mm2 | 0.76 / 0.76 | 1.24 / 1.24 | 1.14 / 1.14 | 1.11 / 1.11 | 1.36 | 1.01 | 1.01 (0.76 to 1.24) | no (+2.1 sd), yes |
| Distance on the outline, nasal ray, um | 92.2 / 92.2 | 152.8 / 153.7 | 52.1 / 52.1 | 128.6 / 128.6 | 193.7 | 132.3 | 113.7 (52.1 to 193.5) | no (+1.9 sd), yes |
| Median distance 0.7 to 1.5 mm out, temporal ray, um | 20 / 21 | 20 / 20 | 45 / 43 | 41 / 42 | 32 | 50 | 31 (12 to 67) | yes, yes |
| Artery-vein crossings, eye | 1987 / 1987 | 2031 / 2031 | 2012 / 2012 | 2053 / 2053 | 2033 | 2075 | 2036 (1986 to 2102) | yes, yes |
| Arterial channels below q_min | 5637 / 5637 | 5608 / 5608 | 5606 / 5606 | 5740 / 5740 | 5646 | 5777 | 5685 (5498 to 5925) | yes, yes |
| Path arteriole-site-venule, 3 mm, median um | 162 / 162 | 160 / 160 | 143 / 143 | 135 / 135 | 149 | 139 | 151 (135 to 162) | yes, yes |
| All channels drawn: mm/mm2, 3 mm | 15.61 / 15.61 | 14.75 / 14.75 | 15.43 / 15.43 | 16.96 / 16.96 | 15.89 | 16.57 | 16.01 (14.75 to 17.00) | yes, yes |
| All channels drawn: median gap, 3 mm, um | 19.8 / 19.8 | 21.8 / 21.9 | 19.4 / 19.4 | 17.8 / 17.9 | 19.0 | 18.3 | 19.4 (17.8 to 21.8) | yes, yes |

- **Seeds 2001, 2002, 2011, 2012: agreement.** Counts are equal. Distances differ by 0.0 to
  0.9 um, in the direction and of the size that the note's sampling explains; the median along a
  ray, which the note reads every 10 um and the check every 2 um, by up to 2 um. Lengths per area
  differ by less than 0.01 mm per mm^2.
- **Seeds 2013 and 2014: within the spread between eyes.** 69 of the 76 values lie inside the
  range of the twelve. The seven outside are 1.9 to 3.3 standard deviations from the mean of
  the twelve. Three are distances between terminals in seed 2014, which has the densest macula
  the model allows (`h_macula` 0.108 mm, the lower limit of the trait): 115 um from an arterial
  to the nearest venous terminal in the 3 mm field and 132 um in the 6 mm field, closer than in
  any of the twelve. Two belong to the avascular zone of seed 2013, which is large (0.461 mm).
  Two are its temporal-superior field, which happens to be sparse (4.80 mm per mm^2; the 24
  further eyes of section 5 range from 4.74 to 5.94). Seed 2014 also keeps two shared plexus
  edges (section 8).
- **The six-eye means of the note** were recomputed from the check's own per-eye values and
  agree (section 2). In the whole eye: 60,668 (59,916 to 61,281) nodes, 3,393 (3,372 to 3,414)
  mm, 1,772 and 1,780 terminals, thinnest vessel 8.88 (8.06 to 9.61) um, widest 186 (161 to 239)
  um, 2,029 (1,986 to 2,087) crossings, 5,643 and 5,634 channels below `q_min` with 1,038 and
  1,036 mm, 11,762 sites, 35,088 mesh edges; with `q_min` 0: 109,607 nodes, 5,461 mm, 9,327
  terminals, thinnest 3.1 um, no crossing within a system.

## 4. Corrections

Each with where it stands in the note, what it says, what it should say and how that was found.

**C1. Arterial length whose lumen overlaps a venous lumen (section 1.5, last row of the table;
summary item on crossings; constraint 8).**

| Field | Note | Corrected |
|---|---|---|
| Fovea, 3 x 3 mm | 19 % (17 to 23) | 19 % (17 to 23) |
| Fovea, 6 x 6 mm | 14 % (13 to 17) | 14 % (13 to 17) |
| Disc, 4.5 x 4.5 mm | 19 % (16 to 23) | 20 % (17 to 25) |
| Temporal-superior, 3 x 3 mm | 10 % (8 to 12) | 10 % (8 to 12) |
| Whole eye (not in the note) | | 10.7 % (10.1 to 11.6) |

The note defines the overlap as "the two centrelines are closer than the sum of the two radii"
but tests each arterial point against the nearest venous centreline only
(`_scripts/measure_crossings.py:42-46`). A wide vein whose centreline is farther away than that
of a thin one can still overlap. With every vein tested the share is 0.1 to 0.2 points higher in
three fields in the mean and 0.7 to 1.8 points higher in the disc field, in every one of the
twelve eyes. A brute-force count on seed 2001 (every arterial point against every venous segment
near the field) gives 17.59, 13.28, 24.73 and 11.61 %; the method of the check gives 17.58,
13.27, 24.72 and 11.61 %; the same brute force with the nearest centreline only gives 17.47,
13.19, 22.94 and 11.45 %, against the note's 17.42, 13.15, 22.91 and 11.40 %
(`chk_overlap_bruteforce.py`). "10 to 19 %" in the note becomes "10 to 20 %".

**C2. Nasal-inferior ray, "where the ray first comes within 20 um of a vessel" (section 3,
table by direction).** The note has 0.55 (0.39 to 0.81) mm. In seed 2003 this ray does not come
within 20 um of a vessel inside the 1.5 mm that the profile covers; the note's record holds no
value for it and the mean is that of the other five eyes (`common.spread` drops what is not
finite; `n` is 5 in the JSON). Followed further, the ray of seed 2003 comes within 20 um of a
vessel at 1.60 mm. Six eyes: **0.72 (0.39 to 1.60) mm**; twelve eyes 0.64 (0.37 to 1.60). The
other 47 cells of that table are reproduced within the 10 um step of the note's rays.

**C3. "The six seeds are an unusual draw of two traits" (How it was measured; summary item 11;
constraint 14).** Of three:

| Trait | Seeds 2001 to 2006 | Seeds 2007 to 2012 | Model (seeds 1 to 4000) | Runs of six consecutive seeds as extreme |
|---|---|---|---|---|
| `caliber` | 1.058 (0.954 to 1.116) | 1.050 | 1.002 +/- 0.053 | 0.5 % |
| `faz_radius`, mm | 0.381 (0.359 to 0.401) | 0.413 | 0.422 +/- 0.049 | 1.6 % |
| `h_macula`, mm | 0.1226 (0.1168 to 0.1280) | 0.1173 | 0.1180 +/- 0.0048 | 0.9 % |

The first two rows are the note's and are confirmed (so are its 36 % of eyes with a zone smaller
than the largest of the six, and the area of 0.57 +/- 0.13 mm^2). The third is new. One of the
six (seed 2002) sits at the upper limit of the trait (0.128). `h_macula` sets the density of the
tissue sites in the macula (`retina/plexus.py:1106-1107`), and over fourteen eyes the number of
sites per mm^2 of the 3 mm field follows it with r = -0.91, the median gap with r = +0.80. No
other trait of the six is unusual (the radius of the cup 3.6 % and its ratio to the disc 4.1 %,
all others above 7 %; `chk_traits_all.py`). Consecutive seeds are independent: the traits have
no autocorrelation over 6,000 seeds and block means spread as independent draws do
(`chk_seed_correlation.py`).
The difference between the note's two sets of six in its section 1.6 (68.9 against 75.9 sites
per mm^2, 41.4 against 38.0 um, 7.02 against 7.45 mm per mm^2) is this trait: (0.1226 /
0.1173)^2 is 1.09. Section 5 gives the numbers of the average eye.

**C4. "Positions, lengths, flows, counts and distances between centrelines do not depend on
the caliber trait" (How it was measured; summary; caveat of the JSON).** Flows, sites and trees
do not: the growth engine draws the two caliber traits and never reads them. Positions do. The
geometry computes the paths from calibers that carry the traits (`_of_eye`,
`retina/geometry.py:1083`): the two lengths of the rod (`_rod`, `:358-365`), which arteries and
veins are tied (`couple_min_um` 28 um, `:844-845`), the gap of a couple (`:875-879`), which
forks open (`fork_min_um` 18 um, `:917`). The geometry of four of the six eyes was computed
again with the traits taken out (`eye_caliber` and `eye_vein_to_artery` set to the inverse of
the traits):

| Seed | Traits (caliber, vein to artery) | Nodes at sites moved, um: median / 90th / 99th / largest | Vessel length | Ties between arteries and veins |
|---|---|---|---|---|
| 2001 | 1.116, 1.044 | 3.9 / 16 / 49 / 283 | 3,372.3 -> 3,367.5 mm (-0.14 %); one row more | 2,387 -> 1,641 |
| 2002 | 0.954, 0.982 | 1.3 / 4.8 / 21 / 96 | +0.03 % | 1,342 -> 1,557 |
| 2004 | 1.116, 1.071 | 4.0 / 16 / 48 / 224 | -0.09 % | 2,666 -> 1,749 |
| 2005 | 1.115, 0.894 | 0.2 / 7.1 / 20 / 68 | 0.00 % | 1,853 -> 1,661 |

In the 3 mm field of seed 2001 the median gap is 41.3 um with the traits and 41.0 um without,
the 99th percentile 158.4 and 159.1 um, the length 6.97 and 6.99 mm per mm^2. So the numbers of
sections 1 and 2 stand within 1 %, but a capillary that is placed against the drawn vessels
meets them a few micrometres elsewhere in an eye of another caliber, and "divide every diameter
by the trait" gives the calibers of the average eye on the paths of this eye, not the average
eye (`chk_caliber_dependence.py`).

**C5. Innermost drawn vessel in 36 sectors, twelve eyes (section 3, first table, and section
1.6).** The note has a median of 129 (77 to 241) um beyond the outline, an area inside the
innermost vessels of 1.02 mm^2 for the twelve and of 1.04 (0.86 to 1.22) for the second six. In
seed 2009 the tip of a twig reaches less than 1 um into the sector from 30 to 40 degrees; the
note's points, 2 um apart at the middles of their pieces, miss it and give that sector 235 um
where it has 62 um. With points 0.5 um apart, ends included: **128 (72 to 240) um; 1.01 mm^2;
second six 1.03 (0.84 to 1.22)**. The six-eye column is unchanged (142 (90 to 240) um here,
143 (91 to 241) in the note; 1.00 (0.76 to 1.24) mm^2). The statistic is sensitive to where the
sector boundaries lie; the note's conclusion, that the vessel-free centre is 0.8 to 1.2 mm^2,
is not.

**C6. `state["mesh"]["nbr"]` is "(n, 10)" (section 2.2, table; `state.mesh_keys` of the
JSON).** It has as many columns as the largest number of neighbours of a site in that eye
(`retina/plexus.py:1183`): 9, 10 or 11 in the fourteen eyes. The same holds for `nlen`, `glen`
and the two `raphe_sys` arrays. The mean of 6.0 neighbours per site is confirmed (5.97).

**C7. What other rows would break (section 5.3, its bullets; summary item 8; constraints 3 and
4).** Three qualifications; everything else of that section was reproduced exactly (section
6.5).

- *"In another layer they change nothing"; "rows in another layer are invisible to the fundus
  harness".* True of the fundus drawing (`observation.render`: no pixel differs) and of the
  scorecard (`anatomy.read_network`). Not of `vnv_growth_gif`: the growth film draws every
  segment of `network.segments(nodes)`, whatever its layer, in the artery colour for type 1 and
  the vein colour for any other type, at a least line width (`vnv/animate.py:125-132`). Nor of
  the viewer, which the note lists correctly as not reading `layer`
  (`components/vessel_visualizer.py:132-134`). `network.summary`, the description file and the
  log line of the component count such rows, as the note says.
- *A third type "is not painted by the viewer".* Partly. The viewer gives a path the type of
  its first row and follows the widest child (`_vessel_paths`,
  `components/vessel_visualizer.py:146-149`, `:183`), so a row of type 3 that continues the path
  of an artery or a vein is painted in that vessel's colour. The note's own table shows it:
  6,847 of 12,599 pieces painted, against 6,671 without the rows.
- *"Crossings within a type, as the tests count them: 0" for the third type.* Correct as
  worded, because the tests look at types 1 and 2 only (`tests/test_retina_engine.py:119`). The
  rows of type 3 cross each other 2,723 times in projection (the arterial-side channels of the
  stand-in with its venous-side ones), 1.4 times as often as the drawn arteries cross the drawn
  veins. One type for the whole bed would have to give up the no-crossing rule or carry depth.

**C8. "What is left of the difference was not traced" (section 5.3).** With the drift of the
threshold, the wobble, the wander and the rule of the rim switched off, 111 and 152 pixels
still differ when thin rows are added in layer 0 (reproduced). Two causes account for all of
them (`chk_residual.py`, `chk_residual2.py`):

- The rule of the cup draws two random numbers per course (`vnv/observation.py:1424-1426`), so
  its outcome changes with the number of courses. 13 of the 111 and 63 of the 152 pixels lie on
  the nerve head.
- A thin row that hangs on a terminal continues the course of that twig, because a course
  follows its widest child (`_courses`, `vnv/observation.py:1147-1167`), and the stamps along
  the twig are placed anew. With `cup_depth` 0 as well, rows that hang on no terminal change no
  pixel (0 and 0), and the rows that hang on terminals change 103 and 92.

So even a labeller without random numbers draws another picture when rows are appended to the
ends of twigs in layer 0. Rows that leave from the side of a vessel do not have that effect.

**C9. Entries of `code_measurements.json`** (corrected in place; section 10).
`per_field.*.{artery,vein}_terminal_to_other_vessel_um.min` and `.p10` held 0.2 to 1.0 um where
the distance is 0 to 1e-7 um: the floor of the sampling for a terminal that lies on a vessel of
the other system. The entries of C1, C2 and C5 were replaced, a note was added for C6 and a
caveat for C3. The note itself prints none of the two low percentiles.

**C10. "MB" in sections 5.2 and 6.1 are MiB** (2^20 bytes: `ru_maxrss` / 1024 and bytes /
2^20). The default volume is 100 MB, 95 MiB. Times and peaks were measured again on a machine
that other jobs shared: 18 x 18 x 1.8 mm at 36 um 0.48 s and 309 MiB; 3 x 3 x 0.3 mm at 10 um
0.16 s and 194; 6 x 6 x 0.3 mm at 10 um 1.19 s and 369; 3 x 3 x 0.3 mm at 3 x 3 x 10 um 1.76 s
and 469; en face 304 x 304 x 1 0.08 s and 162. Slices that hold lumen: 8, 6, 18, 6, 1, as in
the note.

**C11. The centre panel of `figures/code_faz_radial_profiles.png` is not to scale in vessel
width** (section 7). Positions, sites and the two outlines are; the vessels are drawn 1.4 times
as wide as their calibers. The caption does not claim calibers for that panel.

**C12. Seeds 2011 and 2012** are not eyes that the note left out (section 2).

**C13. "`anatomy.anatomy_card` | 49 quantities" (table of section 5.3).** The card returns 53
numbers, of which 49 have a target in the scorecard. None of the 53 changes with the added rows.

## 5. The average eye: what the six eyes overstate

24 eyes of seeds 3001 to 3024, default parameters, measured with the code of the check
(`chk_more_eyes.py`). Their `h_macula` is 0.1179 +/- 0.0034 mm, the mean of the model; their
planned avascular zone has a radius of 0.433 +/- 0.064 mm (model 0.422). Their calibers happen
to be thin (trait 0.969 +/- 0.037), so the classes of diameter are not compared here; positions
hardly depend on that (C4). Mean +/- standard deviation (smallest to largest eye).

| Quantity | Note, six eyes | 24 further eyes |
|---|---|---|
| **Fovea, 3 x 3 mm.** Tissue sites per mm^2 | 68.9 (61.7 to 75.5) | 74.6 +/- 4.5 (64.6 to 82.8) |
| Arterial / venous terminals | 74 / 76 | 76.4 +/- 6.9 / 77.5 +/- 6.2 |
| Terminals per mm^2 | 16.7 | 17.1 +/- 1.3 (14.3 to 19.4) |
| Arterial terminal to nearest venous terminal, median um | 134 (127 to 145) | 129 +/- 7 (116 to 150) |
| Tissue to nearest vessel, um: median | 41 (39 to 46) | 38.9 +/- 1.7 (35.6 to 41.2) |
| 90th percentile | 106 (100 to 120) | 99 +/- 5 (91 to 108) |
| 99th percentile | 170 (152 to 214) | 158 +/- 11 (142 to 183) |
| largest | 250 (205 to 301) | 242 +/- 27 (200 to 285) |
| Share of tissue more than 50 um / 100 um from every vessel | 42 % / 12 % | 38.8 % / 9.8 % |
| Vessel length, mm per mm^2 | 7.02 (6.41 to 7.35) | 7.26 +/- 0.35 (6.67 to 8.13) |
| **Fovea, 6 x 6 mm.** Tissue sites per mm^2 | 53.0 (49.8 to 58.7) | 55.6 +/- 2.6 (52.4 to 62.6) |
| Arterial / venous terminals | 212 / 217 | 224 +/- 14 / 224 +/- 16 |
| Tissue to nearest vessel, um: median | 43 (40 to 45) | 41.8 +/- 1.1 (39.3 to 43.5) |
| 90th percentile | 109 (103 to 116) | 105.5 +/- 3.3 (100 to 113) |
| 99th percentile | 173 (164 to 187) | 167 +/- 7 (155 to 186) |
| largest | 285 (254 to 302) | 259 +/- 18 (225 to 289) |
| Vessel length, mm per mm^2 | 6.89 (6.60 to 7.29) | 7.02 +/- 0.20 (6.73 to 7.53) |
| **Disc, 4.5 x 4.5 mm.** Tissue to nearest vessel, median um | 51 (50 to 53) | 51.3 +/- 1.5 (49.5 to 55.1) |
| Vessel length, mm per mm^2 | 6.52 (6.22 to 6.80) | 6.37 +/- 0.14 (6.15 to 6.61) |
| **Temporal-superior, 3 x 3 mm.** Tissue to nearest vessel, median um | 55 (52 to 58) | 55.1 +/- 2.6 (49.3 to 60.6) |
| 99th percentile | 207 (192 to 222) | 213 +/- 23 (181 to 261) |
| Vessel length, mm per mm^2 | 5.32 (5.02 to 5.69) | 5.32 +/- 0.27 (4.74 to 5.94) |
| **Whole eye.** Nodes | 60,668 (59,916 to 61,281) | 60,750 +/- 549 (59,104 to 61,609) |
| Vessel length, mm | 3,393 (3,372 to 3,414) | 3,395 +/- 22 (3,332 to 3,424) |
| Tissue sites | 11,762 (11,606 to 11,943) | 11,838 +/- 109 (11,640 to 12,069) |
| Steps to completion | 233 (212 to 252) | 230 +/- 14 (197 to 254) |
| Fovea to nearest drawn vessel, um | 401 (359 to 458) | 419 +/- 65 (301 to 531) |
| Area of the planned avascular zone, mm^2 | 0.458 (0.405 to 0.507) | 0.60 +/- 0.18 (0.35 to 0.90) |

- In the two macular fields the note's six eyes have 5 to 8 % fewer sites, 2 to 5 % fewer
  terminals and 2 to 3 % less vessel than the average eye, and their gaps are 6 % (median and
  90th percentile) to 7 % (99th percentile) larger in the 3 mm field, 2 to 4 % in the 6 mm
  field. A straight line through the fourteen cached eyes, read at `h_macula` 0.118, gives the
  same numbers (74.5 sites per mm^2, 39.1, 98.8 and 156 um, 7.27 mm per mm^2).
- The disc field and the temporal-superior field are unaffected.
- The spread between eyes is larger than the note's ranges of six suggest: the nearest vessel to
  the fovea is 0.30 to 0.53 mm away over 24 eyes (`docs/model.md`, section 3, has 0.32 to 0.55
  over 30), the planned zone 0.35 to 0.90 mm^2.
- A design that is sized on the note's 3 mm numbers is sized on a macula 8 % sparser than the
  average one. The number to carry for the gap that a bed has to fill in the 3 mm field is a
  median of 39 um and a 99th percentile of 158 um, with 36 to 41 um and 142 to 183 um between
  eyes.

## 6. Statements about the code, against the code

Every `file:line` of the note was opened. All are right, apart from the points of section 4.
Listed here by the five questions of the task, with what was recomputed.

### 6.1 What decides the smallest drawn vessel

| Statement of the note | Code | Verdict |
|---|---|---|
| `geometry.q_min` = 0.07 mm^2 decides what is drawn | `retina/geometry.py:108`; `_select` `:416-438`: the test `:426`, the root kept `:427`, a vessel must hang on a vessel `:429-433` | confirmed |
| A parameter of the geometry, not of growth; a specification can set it | `geometry.vessel_nodes(state, params)` `:1067-1083`; `CONFIGURATION_DEFAULTS` `components/vasculature.py:308-320` | confirmed |
| Caliber from flow: a line in log-log from (0.035 mm^2, 6.0 um) to (0.485, 23.5), exponent 1/1.93, times the traits | `diameter_um` `:274-285`; anchors `:112`, `:114`; `_of_eye` `:288-296`; `caliber_exponents` gives 1.9255 | confirmed |
| 8.60 um at `q_min`, 6.0 um for one site, 10.56 um for three, 9.1 um for three sites of the disc, in an eye of average caliber | recomputed: 8.5998, 5.9680, 10.5588, 9.0934 um | confirmed |
| A vessel of the imaged region carries three sites or more, because two fall short of `q_min` | site weight 0.8660254 x 0.2^2 = 0.034641 mm^2 (`retina/plexus.py:1195`); two sites 0.0693 | confirmed |
| Thinnest vessel 8.88 (8.06 to 9.61) um, widest 186 (161 to 239) um | recomputed on the six eyes | confirmed |
| Largest node of the disc field 143 (128 to 151) um arterial, 186 (161 to 239) venous (table 1.1) | the check first got 168 and 217 because it counted the two root rows, whose radius is that of their whole flow and belongs to no segment (`retina/__init__.py:67-69`); without them 143 (128 to 151) and 186 (161 to 239) | confirmed; the note is right to leave the roots out |

### 6.2 What the growth state holds below that level

| Statement of the note | Code | Verdict |
|---|---|---|
| The state is the dict of `_init_state`; its public part is documented | `retina/plexus.py:1800-1831`; `retina/__init__.py:23-59`; 29 keys in a finished state | confirmed |
| `trees[...]`: `par`, `flow`, `attached`, `root` (interface), `pk`, `pressure`, `fixed`, `raphe` | `Tree`, `retina/plexus.py:1252-1276` | confirmed |
| `mesh`: `nbr`, `glen`, `nlen`, `src`, `dst`, `weight`, `is_disc`, `raphe_sys` | `build_plexus` `:1051-1216`; the lines of the note's table | confirmed, but `nbr` is (n, 9 to 11) (C6) |
| `nlen` is length x log-normal noise x template x the resistance of a planned vessel | `:1173-1174`, `_lay_vessel` `:1602-1603` | confirmed |
| Demand of a site 0.0346 mm^2 within 7 mm, 0.026 on the nerve head, 0.17 in the far periphery; 563 (555 to 571) mm^2 per eye | `:1195-1205`; recomputed 0.03464, 0.02598, 0.1715; 563 (555 to 571) | confirmed |
| Every site is attached to both systems when development is complete | all sites of all fourteen eyes | confirmed |
| 5,643 arterial and 5,634 venous channels below `q_min` (48 % of sites), 1,038 and 1,036 mm, flow 0.0095 to 0.070 (median 0.0346), 6.3 um by the caliber law (6.0 at average caliber), length 186 um (128 to 232), 68 % directly on a drawn vessel, 28 % one channel back, 4 % further | recomputed on the six eyes: the same numbers | confirmed |
| No site of the four fields is more than two channels from a drawn vessel of either system | all fourteen eyes: no site at three; up to 7 in the periphery | confirmed |
| 11,762 sites, 35,088 edges, 10,274 in the fine ellipse of 310 mm^2, 290 on the nerve head | recomputed; pi x 11.2 x 8.8 = 309.6 | confirmed |
| Two simulants per site; `parent_id` and `flow` are those of the trees, `z` is 0, `radius` is NaN where the table draws nothing | `components/vasculature.py:211-219`, `:420-422`, `:27-38`, `:542-562`, `:538`, `:591-601` | confirmed |
| Only the viewer reads the channels below `q_min`, one pixel wide | `components/vessel_visualizer.py:203-218`, `:60`, `:898-907`, `_rasterize_segments` `:221-229` | confirmed |
| `q_min` 0 draws every channel as two valid trees: 109,607 nodes, 5,461 mm, 9,327 terminals, thinnest 3.1 um, no crossing within a system | recomputed on the six eyes and on 2013 and 2014 (110,670 and 111,437 nodes, no crossing) | confirmed |
| Sites that hold a drawn vessel of each system: 50 to 51 % two passing vessels, 40 to 41 % one twig end, 8 to 11 % two ends | recomputed: 49.6 to 50.7 %, 39.7 to 41.2 %, 8.2 to 10.7 % | confirmed |
| The geometry moves nodes off their sites: 0 / 21 / 233, 22 / 50 / 227, 33 / 74 / 232, 50 / 112 / 361 um by class; 27 terminals of twelve eyes off their sites, 0 to 9 per eye, up to 233 um | recomputed: the same; terminals and roots are pinned at `retina/geometry.py:757`, moved by `_remove_crossings` `:987` | confirmed |

One fact that the note does not state and a design may use: in an eye 295 (275 to 320) arterial
terminals lie on a venous terminal to within a nanometre (the "distance 0" rows of table 1.2),
0 to 3 terminals lie as exactly on a passing node of the other system, and no passing node lies
on a passing node: the geometry has moved every passing vessel off its site by more than that.

### 6.3 What the direction template is

| Statement of the note | Code | Verdict |
|---|---|---|
| `_direction_field` returns a factor on the hydraulic resistance of an edge; used once, when the mesh is built; the state holds only the product in `nlen` | `retina/plexus.py:995-1039`, `:1174`, `:1188` | confirmed |
| log factor = -G_d cos 2(phi - phi_d) - G_f cos 2(phi - phi_f), with G_d the larger of the nasal sector and the collar | `:1019` (1 - 2 cos^2 is -cos 2 phi), `:1026-1038` | confirmed |
| Parameters 0.22, (55, 95) degrees, 0.35, (0.3, 0.5, 1.4) mm, 0.45, (1.5, 2.4) mm; onset 0.5 mm | `:311-329`, `:149` | confirmed |
| One axis and one strength per place; readable with two probe edges | the formula written out in `chk_template.py` agrees with the private function to 1e-9 in strength and 1e-7 degrees in axis | confirmed |
| Acts in 100 / 48 / 73 / 0 % of the four fields; A above 0.1 in 100 / 41 / 64 / 0 %; mean and largest A 0.44 and 0.45, 0.15 and 0.45, 0.17 and 0.35, 0 | recomputed: 100 / 48.2 / 73.0 / 0; 100 / 40.7 / 63.5 / 0; 0.435 and 0.45, 0.154 and 0.45, 0.168 and 0.35 | confirmed |
| Axis radial from the disc in 9 / 8 / 73 / 0 %, from the fovea in 100 / 46 / 7 / 0 % | recomputed: 8.9 / 7.7 / 73.0 / 0 and 100 / 46.1 / 7.1 / 0 | confirmed |
| Not a map of nerve fibre bundles; no arcuate bundles, no raphe; the model has no astrocytes and no fibre layer | docstring `:1001-1007`; `docs/model.md:281` | confirmed |
| Vessels of 23.5 um or more lie 18 degrees off the radius in the nasal sector with it and 25 without | `docs/model.md:848` (18.4 and 25.3) | confirmed |
| Computable from a saved table: disc, disc radius and the six parameters are in `attrs` | `attrs["anat"]` and `attrs["metadata"]["plexus_parameters"]` of a table hold them | confirmed |
| The outline of the avascular zone needs the axis and the lobes, which a table does not carry | `attrs["anat"]["eye"]` has `faz_radius` and `faz_oval` only | confirmed |

### 6.4 How z, layer and link are used

| Statement of the note | Code | Verdict |
|---|---|---|
| Constants 0.0, 0 and -1 in every row | `retina/geometry.py:1140`, `:1144-1145`; all fourteen eyes | confirmed |
| Declared with dtypes; survive the files with extra rows and columns | `retina/network.py:34-45`, `:399-456`; round trip repeated, parquet and CSV, bit for bit | confirmed |
| `z` is read by `network.segments` (and so by `summary` and `to_volume`) and by the viewer's status line | `retina/network.py:147-153`, `:238-239`; `components/vessel_visualizer.py:193-200`; a search of the package finds no other reader | confirmed |
| `layer` is read by `observation._stamps` and `anatomy.read_network`, which keep layer 0; a parent in another layer makes its child a root | `vnv/observation.py:1187-1191`; `vnv/anatomy.py:339-341`; no other reader | confirmed |
| `link` is drawn by the fundus model at the caliber of the node it leaves and counted as a visible anastomosis by the scorecard | `vnv/observation.py:1199-1206`, `:1240-1242`; `vnv/anatomy.py:371-374`, `:1272-1273`; repeated: one wide and one thin link count 1 | confirmed |
| `vtype`: `to_volume` has a channel for 1 and one for 2; the fundus model stamps 1 and 2; the scorecard takes what is not an artery for a vein; `_element_radius` makes a block of the type | `retina/network.py:249-250`; `vnv/observation.py:1919-1922`; `vnv/anatomy.py:1247`, `:1254-1256`; `components/vasculature.py:599-600` | confirmed |
| In the particle model `layer_id` was the plexus (planes `layer_z`) and `anastomosis_id` the vessel fused onto | commit 091564c: `components/plexus.py:37-39`, `components/boundaries.py:825-826` | confirmed |
| `to_volume` is a three-dimensional rasteriser of lumen for any block and resolution, in batches; one voxel along z gives an en face projection | `retina/network.py:204-267`, `:291-337`, `:67`; the lumen of the 304 x 304 x 1 array of the 3 mm block is 0.02727 mm^3, the same as length x pi r^2 of the clipped segments | confirmed |
| Veins lifted to z = 0.02 mm: drawing and length unchanged, veins two 10 um slices above the arteries | repeated: identical drawing, 3,372.3 mm, slices 14 and 16 | confirmed |

### 6.5 What would break

The experiment of section 5.3 was repeated on seed 2001 with a stand-in built by the check (one
row per perfused channel below `q_min`, at the mesh position of its site; 11,177 rows).

| Reader or check | Note | Check |
|---|---|---|
| Rows | 59,916 and 71,093 | the same |
| Crossings within a type, rows in layer 0 or in layer 1 | 95 | 95 and 95 |
| `network.summary`: mm | 3,372; 5,531; 5,582 | 3,372.3; 5,531.2; 5,582.0 |
| `to_volume`, lumen in mm^3 | 0.0139 / 0.0127; 0.0157 / 0.0147; 0.0158 / 0.0148; third type 0.0139 / 0.0127 | the same |
| Fundus drawing, frame 07_h | 55,387 vessel pixels; 5,058 differ in layer 0; none in layer 1; 5,058 as a third type | the same |
| Fundus drawing, frame 12_h | 55,926; 9,718; none; 9,718 | the same |
| Another labeller seed on the table as made | 6,183 and 11,064 | 6,183 and 11,064 with seed 6; 6,376 to 6,434 and 11,000 to 11,037 with seeds 7 and 8 |
| Random rules off | 111 and 152 pixels | 111 and 152; traced in C8 |
| Scorecard | no quantity changes | none of 53 changes |
| `RetinalVasculature._element_radius` | 12,035; 23,212; IndexError for a third type | 12,035; 23,212; "index 23213 is out of bounds for axis 0 with size 23212" |

The invariants of section 5.4 and the tests that hold them stand at the lines given:
`tests/test_retina_engine.py:375-427` (`:380` types, `:383-394` one tree and one root per type,
`:389` parent of the same type, `:396` no crossing, `:406` no vessel wider than its parent,
`:411-415` radius from flow, `:418-419` one node per site and type), `:466-487` (drawing leaves
the state as it is), `:500-514` (a seed is an eye), `:578-598` (the noise is fixed in the
tissue), `:679-688`; `tests/test_vasculature_component.py:233`, `:483-499`, `:571-604`,
`:1086-1110`; `tests/test_vnv_anatomy.py:196-211`, `:597-607`;
`tests/test_vnv_observation.py:1148-1167`, `:1178-1187`; `tests/test_retina_network.py:81-86`.
`plexus.PARAMS` has 124 entries and `geometry.GEOMETRY_PARAMS` 42. Simulants are created once,
two per site (`components/vasculature.py:376-377`, `:485-487`). The three qualifications are
in C7.

### 6.6 Seeding, cost, the validation code and the history

- **Seeding.** One generator (`retina/plexus.py:1778`, `:1803`). One extra draw before the
  first step changes 2,038 channels within 40 steps (1,016 arterial and 1,022 venous of 2,566
  attached sites): repeated. A step draws exactly 8 n numbers (three sweeps and one look-ahead
  sweep for each system, `:1482`, `:1958-1966`): checked on the state of the generator. The
  seven unread variates are at `:591-594`; one normal and six uniform numbers drawn as arrays
  equal the same draws made one by one, so a trait can take them and leave every eye as it is.
  The key of the geometry (`retina/geometry.py:318-329`) is the same at step 0 and in the
  finished eye and differs in all fourteen eyes; a table carries the seed but not the first
  sites. A negative entry of a seed sequence raises "expected non-negative integer"; a 30-digit
  seed in a list is accepted. 2^32 keys give one expected pair of equal keys at 92,700 eyes
  (an even chance of at least one at 77,000).
- **Random fields.** The noise of the geometry on a 3 mm grid and on the same points of a 6 mm
  grid differs by 3.5e-14 at most, not bit for bit; points drawn tile by tile from
  `[key, stream, tile_x, tile_y]` are the same from a 3 mm field, a 6 mm field and a shifted
  field: repeated (`chk_fields_random.py`).
- **Cost.** In a process of its own, with other jobs on the machine: interpreter with imports
  127 MiB; growth of seed 2001 5.6 s (init 0.48 s, 212 steps of 24 ms), peak 142 MiB, pickle
  5.5 MB; geometry 0.99 s, peak 250 MiB with the state loaded at 132; table 5.3 MB in memory
  and 2.2 MB as parquet. Seed 2003: 6.1 s, 252 steps, 141 MiB; geometry 1.09 s, 230 MiB. The
  note's times of growth and its peaks are reproduced; its times of the geometry (0.73 s) were
  taken on a quiet machine and are a quarter to a third shorter. Geometry with `q_min` 0: 2.7
  (2.3 to 3.5) s here, 2.6 (2.2 to 3.0) in the note.
- **Validation code.** 42 of the 49 targets have the kind "measured" (5 "literature", 2
  "invariant"); 31 statistics; the 15 frames have visibility thresholds of 19.4 to 26.8 um and
  the scorecard reads from 22.57 um (`d50_px` 4.34 x 5.2 um); the voids leave out 0.30
  disc-fovea distances (`vnv/structure.py:101`); the controls "chords" and "lattice" must fail
  for few terminal branches and many loops (`:1116-1127`). The lines given for
  `vnv/observation.py`, `anatomy.py`, `structure.py`, `panel.py`, `report.py`,
  `contact_sheet.py`, `simulation.py` and `reference_data.py` are right, and so are the line
  counts of the modules.
- **History.** Commit 091564c has `octa_window` (3 mm at 304 pixels), `vascular_signal`,
  `avascular_zone`, `faz_metrics`, `angiogram_vessels`, `capillary_morphology` and
  `capillary_statistics` at the lines given, and `fetch_rose_images` and `fetch_rose_labels`
  at `:65` and `:93`. `CHANGELOG.rst` (v0.32.0) and `docs/comprehensive_review.md` (`:25-27`,
  `:364-375`, `:440`, `:447`, `:612-614`, `:660-661`, `:695`, `:716`) say what the note quotes.
  The cache of this machine holds the three HRF directories and no ROSE data. `CLAUDE.md` at
  c632059 has the data use rules as the note gives them.
- **Other documents.** `docs/model.md:128` (0.25 to 0.28 mm^2 for the avascular zone of OCT
  angiography), `:146-150` (the zone of the model is larger because it was set for what a
  fundus label shows), `:1000` ("not a capillary bed at its real scale"), section 10, items 2
  and 9; `README.rst:147` and `docs/model.md:765` (124 and 42); `setup.py:39-51`
  (`CONSOLE_SCRIPTS` begins one line before the range the note gives). The anatomy note
  `plexuses.md` has the 30 to 34 mm per mm^2 and the 15.3 to 16.3 per mm that section 2.7
  quotes from it.

## 7. The figures

| Figure | What was checked | Verdict |
|---|---|---|
| `code_field_seed2001_3mm.png`, `code_field_seed2001_6mm.png`, `code_field_seed2002_3mm.png`, `code_field_seed2002_6mm.png` | **Axes.** Both panels span 3 mm or 6 mm over 937 and 935 pixels: 312 and 156 pixels per mm, the same horizontally and vertically, nasal to the right and superior up as labelled. **Titles.** Seed 2001: 69 and 75 terminals, 7.0 mm per mm^2, median 41 um, 90 % within 106, 99 % within 159, largest 218, 396 um in the zone (3 mm); 196 and 200, 6.7, 44, 112, 176, 273 (6 mm). The check has 69, 75, 6.97, 41.3, 105.9, 158.4, 217.7, 396.4 and 196, 200, 6.67, 43.7, 111.4, 176.1, 273.2. Seed 2002: 71 and 68, 6.4, 46, 120, 214, 298, 466; 209 and 209, 6.6, 45, 116, 187, 298. The check has 71, 68, 6.42, 46.3, 119.9, 213.1, 297.4, 465.7 and 209, 209, 6.60, 44.9, 115.8, 187.1, 297.4. **Calibers.** The width of the 40 widest vessels of each left panel was measured across the vessel in the image: 0.94 to 0.98 of the diameter in the table (10th to 90th percentile 0.88 to 1.02), where one pixel is 3.2 or 6.4 um and the soft edge of a line costs about half a pixel on each side. **Distance map.** The colour of 5,300 to 5,600 points of each right panel, read back through the colour bar (a rectangle from 0 to 150 um with a pointed end above), against the exact distance: slope 0.998 to 1.002, mean difference +0.7 to +0.9 um, median absolute difference 2.5 to 2.9 um (the bar has 13 colours); every point beyond 150 um has the top colour. **Outline.** The black outline has the radii of the planned zone (0.33 to 0.44 mm in seed 2001) | show what the caption says; scales right in mm and in um |
| `code_faz_radial_profiles.png` | Eight panels laid out as the directions lie in the fundus; x in mm from the fovea, y in um. Every profile starts at the distance from the fovea to the nearest vessel of its eye (359 to 458 um) and falls by 1,000 um per mm at most, as a distance must. The eight dots of seed 2001 are where the check has them (planned radius and distance there: 0.354 mm and 92 um nasal, 0.439 and 201, 0.336 and 154, 0.379 and 13, 0.357 and 1 to 3, 0.414 and 99, 0.369 and 102, 0.358 and 50). The grey line at 0.29 mm is the radius of a circle of 0.27 mm^2 (0.293), a value inside the 0.25 to 0.28 that `docs/model.md` quotes. One profile of the nasal-inferior panel does not come below 20 um anywhere on the axis: seed 2003 (C2). **Centre panel:** 203 pixels per mm; sites, vessels and outlines are in place, but the vessels are 1.37 times as wide as their calibers (40 vessels of 22 to 42 um; 10th to 90th percentile 1.22 to 1.43), because the line widths were computed from the width of the grid cell before the panel was made square (`_scripts/figure_faz.py:89-90`, `:111`) | shows what the caption says; the centre panel is not to scale in vessel width (C11) |
| `code_template_quiver.png` | Axes in mm: the grey ellipse has semi-axes 11.2 and 8.8 mm about the fovea, the disc circle a radius of 0.98 mm at (4.76, 0.18), as seed 2001 has. Dashes point to the fovea within 2.4 mm, away from the disc in a collar that ends 1.4 mm outside the rim and in the nasal sector, which fades between 55 and 95 degrees from the nasal horizontal; dots elsewhere. Colours: 0.45 round the fovea, 0.35 in the collar, 0.22 in the sector, on a bar from 0 to 0.5 whose label states the meaning of A correctly (an edge along the dash has exp(-A) of the resistance of one at 45 degrees) | shows what the caption says; scales right |

## 8. A side finding outside the note: shared edges

The note says that none of its twelve eyes keeps a shared plexus edge (`shared_edges_left` 0),
which is right. Among the other eyes grown for this check a few do, somewhat more often than the
"1 or 2 in about one eye of a hundred" of `docs/model.md` (section 4.7) and `CLAUDE.md`:

| Eyes | Grown | Keep a shared edge |
|---|---|---|
| The twelve of the note (2001 to 2012) | 12 | none |
| 2013 and 2014 | 2 | seed 2014 (two edges) |
| 3001 to 3024 (section 5) | 24 | seeds 3003 and 3013 (one each) |
| 4001 to 4080 (growth only, `chk_shared_edges.py`) | 80 | seed 4007 (one) |
| All | 118 | 4 eyes, 3.4 % (95 % interval 0.9 to 8.5 %) |

All five edges lie on the nerve head, 0.21 to 0.69 disc radii from its centre and 0.08 to
0.11 mm long, which is the kind that the documentation describes. The documentation calls its
own count a lower bound; among 120 eyes that it checked when they were complete it found one
that keeps an edge (of another kind, away from the nerve head). 4 of 118 is more, though the
two counts do not contradict each other. For the capillary work the
consequence is small: a depth model has to take an artery and a vein in one edge of the nerve
head apart in a few eyes of a hundred, and a set of some hundred eyes will hold several.

## 9. The author's summary with the corrections applied

Only the entries that change. Everything else of the summary stands.

| Entry of the summary | As written | Corrected |
|---|---|---|
| Eyes measured | "caliber trait of the six 1.058 against 1.002 +/- 0.053 ..., so diameters are 5.6 % high; positions, lengths, flows and distances do not depend on it" | add: the six also have a sparse macula (`h_macula` 0.1226 against 0.1180 +/- 0.0048 mm), so the 3 mm field has 8 % fewer sites, 6 to 7 % larger gaps and 3 % less vessel than in the average eye, and the 6 mm field about half of that. Flows, sites and trees do not depend on the caliber trait; positions do by 1 to 4 um in the median and up to 0.3 mm; lengths and distances by less than 1 % |
| Artery-vein crossings in projection | "19 / 14 / 19 / 10 % of arterial length has its lumen overlapping a venous lumen in projection" | 19 / 14 / 20 / 10 % (disc field 17 to 25 %); 10.7 % of the whole eye |
| Tissue to nearest vessel, 3 x 3 mm (and the shares beyond 50 and 100 um) | 41 / 106 / 170 / 250 um; 42 % / 12 % | right for the six eyes; for the average eye 39 / 99 / 158 / 242 um and 39 % / 10 % (24 eyes) |
| Tissue to nearest vessel, 6 x 6 mm | 43 / 109 / 173 / 285 um | right for the six eyes; for the average eye 42 / 106 / 167 / 259 um |
| Vessel length per area | 7.02 / 6.89 / 6.52 / 5.32 | right for the six eyes; for the average eye 7.26 / 7.02 / 6.37 / 5.32 |
| Terminals per field | 74 and 76 (3 mm), 212 and 217 (6 mm) | right for the six eyes; for the average eye 76 and 78, 224 and 224 |
| Tissue sites per mm^2 | 68.9 / 53.0 / 42.1 / 29.2 | right for the six eyes; for the average eye 74.6 / 55.6 / 41.9 / 29.0 |
| Where vessels end at the fovea | "fovea to nearest drawn vessel 401 um (359-458), twelve eyes 403 (354-477)" | right; over 24 further eyes 419 +/- 65 (301 to 531) um |
| What the state offers: the mesh | "neighbours (mesh['nbr'], 6 per site)" | 6 per site in the mean; the array has 9 to 11 columns, as many as the largest number of neighbours in the eye |
| Constraint: layer 0 is the fundus | "Rows in another layer are invisible to the fundus harness" | invisible to `observation.render` and to the scorecard; drawn by the growth film (`vnv/animate.py:125-132`) and by the viewer. In layer 0, with every random rule of the labeller off, rows that hang on terminals still change the drawing (they continue the courses of the twigs); rows that leave from the side of a vessel do not |
| Constraint: a third vessel type | "silently dropped by network.to_volume, the fundus render and the viewer" | dropped by `to_volume` and by the drawing of the fundus model (its stamps still shift the labeller's random numbers); the viewer paints such rows where they continue the path of an artery or a vein; the growth film paints them all as veins; the tests' crossing count does not look at them, and the stand-in as one type crosses itself 2,723 times |
| Constraint: no depth | "10-19 % of arterial length overlapping a vein" | 10 to 20 % |
| Constraint: the draw of the seeds | "a wide-caliber, small-zone draw" | a wide-caliber, small-zone, sparse-macula draw |

## 10. Files

- This note: `code_integration_checked.md`.
- `code_measurements.json` was corrected in place. The entries of C1, C2, C5 and C9 were
  replaced, `state.mesh_keys_note` and a fifth caveat were added, and a block `checked` holds
  the list of corrections, every replaced entry as it was received (`checked.as_received`), the
  24 further eyes (`checked.average_eye`), the two unseen eyes and the traced residual of C8.
  The file as it was received is `_scripts/check/out/code_measurements.as_received.json`.
- `code_integration.md` and the figures were not changed.

Scripts of the check, in `_scripts/check/`, run as the note's own (`PYTHONPATH=.../src
SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python script.py`
from that directory); results are in `_scripts/check/out/`.

| Script | What it does |
|---|---|
| `chk_lib.py`, `chk_grow.py` | grows and caches eyes, compares them with the note's cached tables; exact distances to segments; clipping of segments to a field |
| `chk_measure.py SEED ...` | every measurement of sections 1 to 3 of the note on one eye, from its definitions (`out/eye_<seed>.json`) |
| `chk_compare.py SEED ...` | 567 quantities of an eye against the note's per-eye records |
| `chk_tables_of_report.py` | every cell of the note's per-field tables against six-eye means of the check |
| `chk_headline_table.py` | the table of section 3 |
| `chk_overlap_bruteforce.py` | C1 by brute force |
| `chk_exact_extras.py` | exact low percentiles and the sectors at 0.5 um (C5, C9) |
| `chk_population.py`, `chk_traits_all.py`, `chk_seed_correlation.py` | traits of seeds 1 to 4000 and 1 to 6000; C3 |
| `chk_caliber_dependence.py` | C4 |
| `chk_more_eyes.py`, `chk_average_eye.py` | the 24 further eyes of section 5 |
| `chk_template.py` | the template of directions from its formula |
| `chk_tables.py`, `chk_residual.py`, `chk_residual2.py`, `chk_roundtrip.py` | section 5.3 of the note again; C7, C8 |
| `chk_seeding.py`, `chk_fields_random.py` | section 6.2 and 6.3 of the note again |
| `chk_cost.py`, `chk_volume.py` | time and peak memory of growth, geometry and `to_volume` |
| `chk_figures.py` | scales of the field figures at pixel level |
| `chk_shared_edges.py` | section 8 |
| `chk_json_fix.py`, `chk_write_checked.py` | the corrections of the JSON file; this note from `checked_template.md` |
