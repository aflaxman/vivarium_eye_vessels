## 3. The cost at fundus scale

The package's own report (`./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/NAME.yaml --output-dir
work/reports/NAME`, run from the copy on the seeds 101 to 108; 4.5 to 6.5 minutes each on the loaded machine)
for the unchanged engine and for four variants, compared row by row (`code/report_diff.py`; every row of
both scorecards for every variant: `tables/report_diff__NAME.md`; the reports themselves: `work/reports/`).
The report of the unchanged copy gives the numbers of `docs/validation.md`, section 3.5 (17 of 49 quantities
beyond one tolerance, 4 beyond two, no statistic with its mean outside the real range). The report says of
itself how it is to be read: diagnostics, no score, a panel decides. Counts of rows are given below because the
report prints them; they add nothing up.

### 3.1 The scorecards

| | unchanged | closing stage `ref40_f15_tm1_nt` | the same holding every vessel of 0.485 mm2 `ref40_f15_tm1_nt_hold` | rule 1 while developing `tthinneg` | rules 1 and 2 while developing `tthinneg_f15` |
|---|---|---|---|---|---|
| anatomy, mean within one tolerance / one to two / beyond two (49) | 32 / 13 / 4 | 34 / 12 / 3 | 33 / 13 / 3 | 31 / 13 / 5 | 30 / 15 / 4 |
| quantities unchanged to the last digit (anatomy / statistics) | | 9 / 1 | 9 / 1 | 8 / 1 | 5 / 0 |
| image statistics with the mean outside the real range (31) | 0 | 1: junctions per DFD 4.298 (range to 4.295) | 0 (junctions per DFD 4.286) | 1: junctions per DFD 4.369 | 1: fovea to the nearest wide vessel 0.581 DFD (range to 0.536) |
| statistics outside the real range per eye (a real eye held out: 3.7) | 6.1 | 5.6 | 5.4 | 5.1 | 5.1 |

**The closing stage (`ref40_f15_tm1_nt`).** Nine anatomical rows move by 0.3 tolerances or more, or by more
than 2.5 standard errors of the difference eye by eye, or change their class:

| quantity | unchanged | variant | shift in tolerances | where the mean stands, before -> after (tolerances from target) |
|---|---|---|---|---|
| vessels over 40 um: distance from the fovea (DFD) | 0.251 | 0.213 | -0.90 | +0.50 -> -0.40 |
| vessels over 60 um: distance from the fovea (DFD) | 0.481 | 0.452 | -0.45 | +2.06 -> +1.61 (a known miss, smaller) |
| arteries over 31 um on the circle round the disc | 10.12 | 9.63 | -0.42 | +0.76 -> +0.33 |
| veins on the circle round the disc, all | 12.50 | 11.75 | -0.42 | +1.26 -> +0.84 |
| veins over 31 um on that circle | 10.38 | 10.00 | -0.34 | +1.81 -> +1.47 |
| labelled centreline per area (DFD per DFD2) | 10.78 | 10.57 | -0.26 (6 se) | +1.60 -> +1.35 |
| artery to nearest vein (DFD) | 0.0802 | 0.0821 | +0.22 (4 se) | +0.08 -> +0.31 |
| unbranched runs (DFD) | 0.1139 | 0.1163 | +0.19 | -1.84 -> -1.65 |
| arc over chord of thin vessels | 1.035 | 1.034 | -0.11 | +1.05 -> +0.94 |

No anatomical row moves by more than 0.6 of the SD between the eight eyes of the unchanged engine (of the
statistics the share of hairpins by 0.8: 0.0008 -> 0.0018, inside the real range). The circle round the
disc (0.4 DFD from its centre) reaches to 2.8 mm of the fovea: the vessels between disc and macula carry
other flows after the stage, and half a vessel per eye falls out of a calibre class there. Of the image
statistics seven move by 0.14 to 0.35 real SDs (centreline density -0.25, mean calibre +0.14, share of
one-pixel strokes -0.17, junctions per DFD +0.24, fovea to the nearest vessel -0.31, the 95th percentile of
the voids +0.21, hairpins +0.35); the mean of the junctions per DFD passes the upper end of the real range by
0.003 (4.212 -> 4.298; 5 of 8 eyes lie outside it before and after).

**The closing stage that holds every vessel of 0.485 mm2 (`ref40_f15_tm1_nt_hold`)** moves the same rows by
a little less: vessels over 40 um 0.251 -> 0.219 DFD from the fovea (-0.75 tolerances, from +0.50 to -0.25),
vessels over 60 um 0.481 -> 0.452 DFD (from +2.06 to +1.61), the counts on the circle round the disc by -0.34
to -0.42 tolerances, the labelled centreline 10.78 -> 10.59 (-0.23; 6 se). Nine statistics move by 0.10 to
0.41 real SDs (centreline density -0.24, mean calibre +0.15, one-pixel strokes -0.15, wide share +0.10,
terminal branches -0.33, fovea to the nearest vessel -0.32, fovea to the nearest wide vessel +0.41 (0.473 ->
0.502 DFD, inside the range), the 95th percentile of the voids +0.16, hairpins +0.34); the mean of none
leaves the real range (junctions per DFD 4.212 -> 4.286, range to 4.295).

**Rule 1 while the eye develops (`tthinneg`).** In the mean almost nothing moves: three anatomical rows
(veins over 31 um at the disc -0.34 tolerances; vessels across the raphe 3.75 -> 4.25, from +0.93 to +1.27;
unbranched runs 0.1139 -> 0.1116 DFD, from -1.84 to -2.02, across the second tolerance) and two statistics
(junctions per DFD 4.21 -> 4.37, the mean outside the real range; fovea to the nearest wide vessel 0.473 ->
0.531 DFD, +0.8 real SDs, at the upper end of the range). But no eye is the eye it was (3.2).

**Rules 1 and 2 while the eye develops (`tthinneg_f15`).** The wide vessels move away from the fovea, where the
engine already misses: nearest labelled vessel 0.107 -> 0.125 DFD (+0.89 tolerances, from +0.14 to +1.03),
vessels over 60 um 0.481 -> 0.538 DFD (from +2.06 to +2.91), and in the drawings the nearest wide vessel 0.473
-> 0.581 DFD (+1.5 real SDs; the mean leaves the real range of 0.277 to 0.536). The fine law makes the macula
dearer to enter for every channel that is still thin while the eye develops, the trunks included. This is a
cost of the fine law as a rule of development, not of the closing stage, which acts when the trunks stand.

### 3.2 The drawings and the vessels themselves

Three measures of how much of an eye is another eye, none of them a statistic of the scorecards.

**Drawings** (`code/render_diff.py`: the drawings that the two reports measured, the same seed in the same
frame; vessel pixels of either drawing without a vessel pixel of the other within 2 px, 42 um, over the vessel
pixels of the unchanged drawing; the tolerance is needed because the labeller's hand is drawn again when the
list of vessels changes):

| | within 1.5 mm of the fovea | 1.5 to 2.4 mm | 2.4 to 4 mm | beyond 4 mm |
|---|---|---|---|---|
| closing stage `ref40_f15_tm1_nt` | 0.49 | 0.29 | 0.039 | 0.015 (the floor of the measure) |
| the same holding every vessel of 0.485 mm2 `ref40_f15_tm1_nt_hold` | 0.46 | 0.27 | 0.033 | 0.016 |
| rule 1 while developing `tthinneg` | 1.10 | 0.73 | 0.37 | 0.35 |
| rules 1 and 2 while developing `tthinneg_f15` | 1.26 | 0.85 | 0.35 | 0.32 |

The vessel pixels within 2.4 mm of the fovea are 6 to 7 % of those of a drawing.

**The vessels a photograph shows** (`code/kept_courses_state.py`, read from the trees themselves of the two
eyes whose growth states were kept, 6001 and 6002: the channels of 0.485 mm2 and more of the unchanged eye,
23.5 um in an eye of average calibre; a channel is a tissue site with the site through which it is perfused):

| variant | distance of the site from the fovea | such channels (two eyes) | same parent site | same parent and still 0.485 mm2 and more | lumen of those with the same parent, variant over unchanged: median (5th to 95th percentile) | lumen within 1 % | channels of 0.485 mm2 and more that only the variant has |
|---|---|---|---|---|---|---|---|
| closing stage `ref40_f15_tm1_nt` | within 1.5 mm | 212 | 0.892 | 0.745 | 1.06 (0.62 to 1.35) | 0.016 | 65 |
| | 1.5 to 2.4 mm | 491 | 0.886 | 0.676 | 0.99 (0.34 to 1.24) | 0.069 | 66 |
| | 2.4 to 4 mm | 981 | 1.000 | 0.950 | 1.00 (0.76 to 1.07) | 0.559 | 26 |
| | beyond 4 mm | 7623 | 1.000 | 1.000 | 1.00 (1.00 to 1.00) | 0.994 | 0 |
| the same holding every vessel of 0.485 mm2 `ref40_f15_tm1_nt_hold` | within 1.5 mm | 212 | 1.000 | 0.788 | 1.04 (0.25 to 1.33) | 0.024 | 61 |
| | 1.5 to 2.4 mm | 491 | 1.000 | 0.721 | 0.97 (0.35 to 1.22) | 0.059 | 49 |
| | 2.4 to 4 mm | 981 | 1.000 | 0.959 | 1.00 (0.82 to 1.07) | 0.560 | 22 |
| | beyond 4 mm | 7623 | 1.000 | 1.000 | 1.00 (1.00 to 1.00) | 0.994 | 0 |
| rules 1 and 2 while developing `tthinneg_f15` | within 1.5 mm | 212 | 0.552 | 0.255 | 0.77 (0.19 to 1.30) | 0.034 | 156 |
| | 1.5 to 2.4 mm | 491 | 0.550 | 0.285 | 0.86 (0.16 to 1.47) | 0.026 | 244 |
| | 2.4 to 4 mm | 981 | 0.779 | 0.645 | 0.99 (0.21 to 1.46) | 0.131 | 337 |
| | beyond 4 mm | 7623 | 0.706 | 0.576 | 0.99 (0.22 to 1.44) | 0.247 | 2738 |

Three things follow.

- **The stage as first built does not leave the vessels of a photograph where they were**: it held a channel
  only while it carried 0.485 mm2, and one in nine within 2.4 mm of the fovea lost its blood to a neighbour and
  moved. `refine_hold` = 1 holds for the whole stage whatever carried 0.485 mm2 when it began: every such
  channel keeps its parent (all 9,307 of the two eyes), at no loss on the rows of section 2 (`..._hold` in the
  tables there). With `refine_below` = 0.3 mm2 as well (18 um; `..._hold_b03`) nothing moves that the most
  sensitive of the fifteen labellers draws at half visibility (19.4 um), and the rows of section 2 give a
  little (rows across 1.2 mm 30.4, supplying vessels 18.9, branches 4.75 per mm).
- **Holding the course is not holding the lumen, and the engine's rules do not allow both.** A lumen is the
  engine's function of the flow, and the flow is the demand that hangs on a channel: a held vessel whose
  tissue a neighbour takes over thins. Within 2.4 mm of the fovea a quarter of the held channels fall below
  0.485 mm2 (some to a tenth of their flow: the 5th percentile of the lumen ratio is 0.25 to 0.35), others
  widen by up to a third, and 110 channels of the two eyes become vessels of 0.485 mm2 that were none. This is
  why the drawing of the macula changes almost as much with the hold as without. Between 2.4 and 4 mm the
  feeders of the macula carry other flows (lumens within -18 to +7 %; 4 % fall below 0.485 mm2); beyond 4 mm
  no channel changes and 99.4 % of the lumens stay within 1 %.
- **Under a rule that acts while the eye develops** nearly half of the channels a photograph shows near the
  fovea are other channels, and 29 % beyond 4 mm as well: the same kind of eye, another eye.

(The same from the node tables of all eight eyes, `code/kept_courses.py`, `work/kept_courses__NAME.md`: there
the geometry moves the foot of a side branch along its trunk by the calibres, so a channel can read as another
although the tree is the same; those shares, 0.86 to 0.87 for the stage as first built and 0.91 to 0.95 for
the hold within 2.4 mm, are lower bounds. Beyond 4 mm they are 1.000 for every form of the stage, and 95 % of
the lumens are equal to the last digit.)

**The two eyes that the tests pin** (`tests/test_retina_engine.py`, seed 11 on the coarse plexus and with the
defaults; `code/pins.py`, `work/pins.json`). The unchanged copy gives both to the last digit. Under any
variant both change, as they must:

| | steps | branch points | terminals | nodes | vessel length (mm) | sums of parent sites (artery, vein) |
|---|---|---|---|---|---|---|
| coarse eye, pinned | 201 | 2750 | 2780 | 40173 | 2789.644 | 5567835, 5513037 |
| coarse eye, `ref40_f15_tm1_nt` | 201 | 2763 | 2794 | 40174 | 2790.574 | 5555715, 5511411 |
| coarse eye, `ref40_f15_tm1_nt_hold` | 201 | 2761 | 2792 | 40178 | 2790.587 | 5563480, 5512375 |
| coarse eye, `tthinneg_f15` | 201 | 2737 | 2778 | 40212 | 2791.911 | 5570664, 5577549 |
| default eye, pinned | 217 | 3499 | 3533 | 60377 | 3396.986 | (not pinned) |
| default eye, `ref40_f15_tm1_nt` | 217 | 3526 | 3562 | 59752 | 3373.657 | |
| default eye, `ref40_f15_tm1_nt_hold` | 217 | 3529 | 3565 | 59777 | 3375.076 | |
| default eye, `tthinneg_f15` | 217 | 3528 | 3564 | 60102 | 3386.612 | |

The landmarks, the tissue sites, the planned zone and the flow at the root do not change under any of the
rules of section 2.2 (the anatomy and the mesh are drawn before any rule of this study acts, and no rule draws a random number
while the eye develops; the stage draws its own after development has ended).

**How long development takes.** The closing stage changes no day of development (it follows the last step):
211 to 255 steps on the eyes 6001 to 6008, eye by eye as before. The rules that act while the eye develops leave the mean within three
days (227 to 230 on the eyes 6001 to 6008 against 230; `wave0`, a probe, 201). The stage costs 1.2 processor
seconds per eye (7.75 against 6.53 s for growth alone, two eyes grown in turn in one process:
`code/time_stage.py`), a fifth more.
