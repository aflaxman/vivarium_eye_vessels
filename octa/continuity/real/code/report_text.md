# What "broken and open" is in real single frames, and what the core chain's renders have instead

Part `real` of the continuity work, 2026-12-03. Everything of this part is under `octa/continuity/real/`:
this report, the running log (`log.md`), code and its tests (`code/`), numbers (`out/`), sheets (`sheets/`).
The tables of this report are filled in from the files of `out/` by `code/build_report.py`; a cell is the
median over eyes with the SD between eyes in brackets ("; n k" where fewer eyes than the column's have a
value). W is the white level of a picture, its 99th percentile; "a cut of 0.4 W" is the grey level 0.4 W.

[[file:in_short.md]]

## 1. Pictures and rules

| side | device | set | pictures | slabs |
|---|---|---|---|---|
| real | Topcon Triton, 3 mm, 9.4 um per pixel | OCTAGON, healthy | 36 eyes | superficial, deep |
| real | Topcon Triton, 3 mm, 9.4 um per pixel | Cardiff (healthy women of 23 years on average, the best of two scans, sessions weeks apart) | 88 scans of 34 eyes | superficial |
| real | Zeiss PLEX Elite, 3 mm, 10 um per pixel | AROMA, graded Good | 109 scans | superficial, deep, whole retina |
| real | Optovue AngioVue, 3 mm, 9.9 um per pixel | ROSE-1, training folders only (numbers only; the set holds eyes of people with Alzheimer's disease beside controls) | 30 scans, and 141 regions of 91 x 91 pixels cut from them | superficial, deep, both |
| real | Optovue AngioVue, regions of 0.9 mm | Giarratano et al., regions 1 to 30 (the development part), with hand tracings | 30 regions, 24 beside the fovea | superficial |
| rendered | the three devices | the core chain as in `e6_slab_rule_display.py` (`code/chain.py`: 0 pixels differ from E6's pictures), every capillary, on lobules and sprouts 6001 to 6008 and units 2001 and 57 | 18 networks, two acquisitions each (seeds 1 and 2) | superficial, deep |

Rules kept: Giarratano regions 31 to 55 were never read (`pictures.giarratano` refuses them), of ROSE-1 only
the training folders, OCTA-500 not at all. No ROSE picture is in any sheet; ROSE enters this report and the
charts as numbers (Ma et al. 2021, doi:10.5281/zenodo.12775880). No web request was made. Nothing is a
composite score: every quantity stands by itself, real beside rendered, measured by one code path
(`code/cont_measures.py`) on both. The judges of the panels were AI vision models and so is the reader of
the sheets here; nothing below was seen by a clinician.

Where a picture is measured: its bed in the ring of 0.5 to 1.4 mm about the centre of the avascular zone,
without the widest vessels (the judge's rule: 2 to 3 % of the picture) and 30 um about them. Arterioles and
venules below that rule are lines like the capillaries, in real and rendered pictures alike. The closed
share is of the whole picture, as the rater measured it. AngioVue pictures are also cut into the five
regions of Giarratano's set and those are measured whole.

## 2. The measures, and the test of each on pictures whose answer is known

All in `code/cont_measures.py`, `code/spread.py`, `code/tracer.py`, `code/pairs.py`, `code/pairs_local.py`;
tests beside them (`test_cont_measures.py` 58 checks, `test_spread.py` 25, `test_pairs.py` 21,
`test_pairs_local.py` 10: all pass; results with the stated nulls in `out/test_*.json`).

| measure | definition | synthetic test: built in -> measured | stated bias or null |
|---|---|---|---|
| closed share of the ground | dark ground = pixels below a cut; closed = the share of it in 4-connected dark cells of 265 to 66,000 um2 that do not touch the frame. Given as a curve over nine cuts (0.2 to 0.7 W) on the native grid; by the rater's rule (picture enlarged twice, cut 0.4 W); after a closing of the bright phase with a 3 x 3 square (gaps of up to two pixels filled) and with radius 2; after smoothing with one pixel; at fixed shares of bright pixels; and as the cut below which half of the ground is closed | square net with cells of 70 um: 0.9216 -> 0.9216, 144 -> 144 cells per mm2; the same net with a one-pixel gap in every wall: 0 -> 0.000; after the closing 0.9216 -> 0.919; rater's rule 0.9216 -> 0.9217; cut of half closure of lines at 0.6 W on a floor of 0.1 W: 0.55 -> 0.547 | noise alone (mean 0.12 W, CV 0.5) closes nothing at any cut; lines with pixel-wise beading of CV 0.3 at 0.5 W: 0.845 at 0.4 W, 0.905 after the closing |
| centre lines without a cut (crests) | maxima across the line of the picture smoothed with 10 um, direction across from the 20 um Hessian where that shows a line; least curvature 0.002 W per px2; thinned; an end is joined to a crest within 3.2 px if the picture does not dip by more than a fifth on the way | closed net of pitch 80 um: 25.0 -> 25.0 mm/mm2 and one piece; net of polygons: 11.54 -> 11.57 mm/mm2, 0 -> 0.02 free ends per mm | a crest on a grid is up to 8 % longer than its line; two parallel lines nearer than 30 um give one crest (tested from 20 to 50 um) |
| line set S(c), length of line | crest pixels whose brightness (picture smoothed with half a pixel) is at least c W, twigs of one or two pixels taken off; length in mm per mm2 of the region | separate segments: 0.189 -> 0.180 mm/mm2 | noise alone gives 2.7 mm/mm2 of "line" at 0.2 W, 0.05 at 0.3 W, none at 0.5 W |
| free ends per mm | end pixels of S(c) over its length | dashes of 170 um: 11.8 -> 11.2; separate segments: 25.4 -> 26.6; comb with a tooth every 180 um: 5.56 -> 5.64; closed net: 0 -> 0.00; two lines crossing at 60 degrees: 4 -> 4 ends | |
| unbroken runs and gaps | the crest is followed as strands (straight on through forks, no turn above 55 degrees); along a strand, runs at or above the cut and the gaps between them; "the run that holds a point of the line" is the mean run weighted with its length | dash of 150 um at half its brightness: 170 -> 179 um; gap of 60 um: 40 -> 44 um; a line with white beading of CV 0.3: share above the cut 0.827 -> 0.826, mean run 68.9 -> 69.0 um; two lines of 1.8 mm that cross are each followed through the crossing | a run is one line width (20 um) longer and a gap as much shorter than the axis, on both sides alike |
| what lies ahead of a free end | share of the free ends with a pixel of the line set within 30, 60, 80 um in a cone of 30 degrees ahead; the same sideways as the chance value; the same with the line set of another slab as the target | dashes with gaps of 40 um: 0.875 -> 0.875 within 80 um, 0 -> 0 within 30 um, sideways 0; a net with a quarter of its segments taken out: 0.09 ahead against 0.02 sideways; the same net with breaks of 30 um along every line: 0.69 against 0.12 | |
| links, spurs, islands | share of the length of S(c) in stretches with a fork at both ends, with one free end, with two; stretches cut by the edge of the region left out | separate segments: islands 1 -> 1.000; ladder: links 1 -> 1.000; comb: spurs 0.44 -> 0.417; net of polygons: links 1 -> 0.999 | |
| beading | along strands of 15 px and more with a mean of at least 0.3 W: the brightness less its running mean over 9 px; its SD over the mean, and its autocorrelation | white along the line: 0.101 -> 0.100 at one pixel, -0.239 -> -0.241 at two; beads of SD 1.5 px: 0.728 -> 0.729 and 0.121 -> 0.121 | the running mean makes the autocorrelation of white beading negative from two pixels on |
| where the spread of the brightness lies | per strand of 15 px and more: SD of the brightness about its running mean (pixel to pixel), SD of the running mean about the strand's mean (along a line over 90 um and more), SD of the strand means (between lines) | lines of different levels: between 0.113 -> 0.113 W; a wave of 600 um along every line: slow 0.109 -> 0.109; white beading: pixel to pixel 0.120 -> 0.120; all three together: 0.116, 0.127, 0.128 -> 0.116, 0.127, 0.128 | white beading leaks into "slow" with 0.44 of its SD; the leak is worked out from the lag-one correlation and taken off |
| alignment | in blocks of 300 um (and 150 um): length of the vector sum of the doubled directions of the line pixels; "between strands": the same from the mean directions of the stretches | parallel lines: 1 -> 1.000 | sticks of every direction give 0.27 plain (0.44 in 150 um blocks) and -0.16 between strands; a net of polygons -0.43 |
| distance to the next line across | from each line pixel across the line to the next crest of S(c) | lines 43 um apart: 43.3 -> 39.7 um | |
| floor | level: the median over the region of the 20th percentile in 5 x 5 windows; grain: the robust SD of the picture less its 3 x 3 median over the darker half of the region; black: share of pixels at grey 0 or 1; specks: components of the bright phase of one to three pixels per mm2 | a floor of 0.15 W with noise of 0.03 W under lines every 120 um: level 0.136 -> 0.146; grain under lines over grain without: 1 -> 0.98; specks 5.4 -> 5.4 per mm2 | white noise of SD 0.03 W reads as a grain of 0.023 W |
| tracer | the line set at one cut, 0.25 W, nothing removed (the cut was searched on regions 1 to 21 against the hand tracings; 13 of the 85 settings tried lie within 0.005 of the best) | clean net with speckle of CV 0.15: 0.9998 of its pixels on the true lines, 0.997 of the true lines drawn, 0.02 free ends per mm | draws one line for two below 30 um |
| two acquisitions: registration | similarity found on the pictures smoothed with 20 um, then a quadratic warp from the shifts of 25 blocks | shift of 6 px, 1.5 degrees, 1 % of scale and a warp of 1.5 px: found to 0.07 px (largest error 0.28); to a scan of half the sampling 0.13 px | |
| two acquisitions: length in one and not in the other | a pixel of S_A(0.4 W) is matched if S_B(0.25 W) has a pixel within 15 um across the line and 0.75 px along it, on a line of the same direction within 30 degrees; beside it the same for B moved by 150 um ("another tissue") | the same tissue twice with independent speckle: 0 -> 0.019; a quarter of the segments missing in B: 0.268 -> 0.267; another tissue: 0.896 -> 0.870 | a picture against itself leaves nothing unmatched, against itself at twice the pitch 12 to 14 %, at 1.2 times the pitch 3 %; of the brightest lines of the chain's two acquisitions, which no speckle takes below the lower cut, 3 to 10 % stay unmatched (a crest one pixel off or turned at a junction); the value for "another tissue" is 3 to 4 points too high because the moved B has no lines beyond its own ring |
| whole stretches missing | stretches of S_A of 60 um and more of which less than 0.34 is matched; and the same when each stretch is matched at the best of 25 places of B within 19 um (the error of registration taken out); "absent" = the share missing after the best move over the same share for another tissue | B displaced by 22 um: 0 -> 0.000 absent (0.31 missing as B lies); a quarter of the segments taken out of B and B displaced: 0.260 -> 0.283; another tissue: 1 -> 0.87 | |
| does the beading repeat | along the strands that both pictures show: correlation of the brightness of A and of B at the same places, each less its running mean over 7 px | independent speckle: 0 -> 0.08; beading that belongs to the tissue: 0.88, with B read five pixels further along 0.08 | |

Measures I dropped, and why: a skeleton of the thresholded picture (spurs wherever the mask is thick); "length
across the block's main direction over length along it" (sticks of every direction gave 0.39, a ladder 0.25);
matching of two acquisitions without the direction of the line (42 % of another tissue matched).

## 3. The rater's closed share, made honest

![closed share against the cut](sheets/chart_closed_share.png)

The rater's number is reproduced by this code on the real side: superficial slabs 0.018 (OCTAGON), 0.002
(AROMA), 0.008 (ROSE-1), deep slabs 0.19 (Triton) and 0.001 (PLEX Elite), where the rater found 0.001 to
0.037, 0.14 to 0.31 and 0.000 to 0.002. The rater's 0.75 to 0.83 were the rendered tiles of the panel; the
chain's pictures measured here (E6's settings, every capillary) have 0.17 to 0.59 in the superficial slab
and 0.06 to 0.80 in the deep slab. It is a statement about one cut. Every picture,
real or rendered, is closed at a low cut and open at a high one, and the closed share falls from above 0.5
to nothing within about 0.15 W. The rater's 0.4 W lies above that fall in the real sets named and on it or
below it in the chain's pictures:

[[rows:triton_3mm, superficial|CLOSED CELLS::closed share, the rater's rule (enlarged twice, cut 0.4 W); CLOSED CELLS::closed share, native grid, cut 0.25 W; CLOSED CELLS::closed share, native grid, cut 0.3 W; CLOSED CELLS::closed share, native grid, cut 0.4 W; CLOSED CELLS::closed share, native grid, cut 0.5 W; CLOSED CELLS::after a 3 x 3 closing, cut 0.4 W; CLOSED CELLS::after smoothing with 1 px, cut 0.4 W; CLOSED CELLS::cut below which half of the ground is closed (W)]]

Three things follow from the table and the chart.

1. **It is not a property of the instrument.** Cardiff and OCTAGON are both 3 mm scans of healthy eyes on a
   Triton; the rater's rule gives 0.320 (SD 0.111) on one and 0.018 (0.018) on the other. In the Cardiff
   export the floor, the grain of the floor and the brightness of the lines are all 1.27 to 1.28 times
   OCTAGON's (0.227 against 0.178 W, 0.070 against 0.055 W, 0.580 against 0.452 W): the same picture at
   another display gain below white. The chain's Triton display sits on the Cardiff export; its curves
   over the cut lie on Cardiff's.
2. **A 3 x 3 closing does not undo it at the rater's cut.** After the closing the real closed share at
   0.4 W is 0.244 (OCTAGON), 0.083 (AROMA), 0.175 (ROSE-1), against 0.64 to 0.76 in the chain's pictures.
   At 0.4 W the real pictures simply show less line: 10.3 to 11.6 mm/mm2 against 14.0 to 19.0 (section 4).
3. **Floor noise does not make closed cells and does not open them by itself:** noise alone closes nothing
   (test), and smoothing with one pixel lowers the closed share in real and rendered pictures alike
   (0.030 -> 0.006 and 0.61 -> 0.26 to 0.33 on the Triton).

**How much of the rater's number is the brightness of the lines.** For every picture the cut was moved to
where 0.4 W would lie if its lines were as bright against white as those of the real set of its device:
0.4 W times its own cut that leaves 15 mm/mm2 of line, over the median of that cut in the real set. The
closed share is read there from the picture's own curve:

[[file:matched_rows.md]]

With the brightness of the lines matched and nothing else changed, the chain's superficial pictures have a
closed share of 0.09 to 0.11 on the Triton (from 0.61), 0.002 to 0.007 on the PLEX Elite (from 0.14 to
0.17) and 0.07 on the AngioVue (from 0.44 to 0.46), against 0.030, 0.003 and 0.010 in the real pictures. On
the PLEX Elite nothing is left; on the Triton and the AngioVue a factor of three to seven is left, and
most of that goes with a 3 x 3 closing (0.33 against 0.24; 0.26 against 0.17). Cardiff's pictures, moved to
OCTAGON's brightness in the same way, have OCTAGON's closed share (0.030 and 0.030). The deep slabs of the
Triton and the AngioVue are different: there the chain stays at 0.41 to 0.61 against 0.21 and 0.07 with
the brightness matched; part of that is the size of the speckle and part the kind of bed (sections 6 and
9).

A measure that does not hang on the cut at all: read every quantity at the cut at which the picture shows
the same length of line (15 mm/mm2 here; 10 mm/mm2 in `out/tables.md`).

![at equal length of line](sheets/chart_equal_length.png)

[[file:equal_length_rows.md]]

At equal length of line the real lines are as broken as the chain's: the free ends per mm, the share of
bright pixels, the median run (24 to 33 um) and the median gap (12 to 20 um) agree within the spread of the
two designs, on the three devices in the superficial slab and on the Triton and the AngioVue in the deep
slab, and the two real Triton sets, which differ more than tenfold by the rater's rule, coincide. The deep
slab of the PLEX Elite is the exception: there the chain's line is less broken than the real one at equal
length too (12 free ends per mm against 17, a median run of 46 to 49 um against 34). What is left is a closed share two to four times lower in the real pictures
(0.09 to 0.16 against 0.22 to 0.41 in the superficial slab), most of which a 3 x 3 closing takes away on
the Triton and the PLEX Elite (0.55 to 0.67 against 0.62 to 0.72) and about half on the AngioVue (0.54
against 0.66). Section 4 says where that remainder sits.

So "open" in the rater's sense is two things of very different size: (i) how bright the capillary lines are
against the 99th percentile of the picture, which is a matter of the export and moves the rater's number
from 0.02 to 0.3 on one instrument; (ii) at equal length of line, a ground that is half as closed because
the walls of its cells have more holes of one or two pixels.

## 4. The line

![length of line and free ends against the cut](sheets/chart_line.png)

**Length against the cut.** The line set at a cut is the part of the centre lines that is at least that
bright, so its length against the cut is the distribution of the brightness of the lines. The chain's lines
are brighter against white than the lines of OCTAGON, AROMA and ROSE-1 and as bright as those of Cardiff and
of the Giarratano regions:

[[file:length_rows.md]]

**Free ends.** At a fixed cut the real pictures have two to five times the free ends per mm of the chain's
(tables of section 7); at equal length the same number (section 3). A net that has no free end at all,
seen through the chain's speckle, shows 12 to 23 free ends per mm at 0.4 W and 19 to 26 where 15 mm/mm2 are
seen. The free ends of a single frame at these cuts are therefore no count of anatomical ends: Giarratano's
1.46 per mm (1.17 by my counting) is the hand's, not the picture's (section 5).

**Runs and gaps.** At equal length the runs and gaps are alike (above). At the rater's cut the real line
is in shorter runs: the median run is 19 um (OCTAGON) against 38 to 41 um, and half of the length of the
line lies in runs under 60 um (0.489) against a fifth to a quarter.

**What is left at equal length of line** (the cut that leaves 14 mm/mm2, read between the cuts 0.3, 0.4
and 0.5 W):

[[file:equal14_rows.md]]

The real line set holds less of its length between two forks and more in pieces with two free ends (links
0.26 to 0.32 against 0.35 to 0.42; islands 0.32 to 0.39 against 0.25 to 0.30), its largest piece is
smaller, and a gap is darker against the runs beside it (0.58 to 0.66 of their brightness against 0.65 to
0.71). The number of breaks is the same; in the chain's pictures they are shallower, and more of the net
stays in one piece around them.

**Beading.** The brightness along a line, less its running mean over 9 px:

[[file:bead_rows.md]]

The chain's beading has the real length along the line (no correlation is left at two pixels in either;
at one pixel it is within 0.06 of the real one on every device). It is weaker than the real one by 0 to 20
% in the superficial slab and by 26 to 32 % in the deep slab.

[[file:spread_section.md]]

## 5. One tracer for both sides, and how far it is from the hand

The tracer is the line set at 0.25 W (`code/tracer.py`); the cut was searched on regions 1 to 21 by the
agreement of its centre lines with those of the hand tracing, and the choice is flat between 0.2 and 0.275
W. The harness's tuned vesselness filter (Dice 0.861; my copy 0.8614) is beside it, thinned.

[[file:tracer_table.md]]

[[file:tracer_by_cut.md]]

How the tracer differs from the hand, and what that says about the hand:

- The hand tracing is a closed drawing: 92 % of its length lies between two forks, 99 % in one piece, 72 %
  of its ground inside cells. It has 1.17 free ends per mm by this counting (the designers' 1.46 is the same
  tracings with their counting).
- The tracer finds 86 % of the hand's centre lines within one pixel and 95 % within two, and 94 % of what
  it draws is the hand's. It has five times the free ends (5.95 per mm), a fifth less length, and under
  half the cells.
- The 8 % of the hand's length that the tracer lacks are short joins: four fifths in pieces under 40 um,
  on ground of 0.47 W, which is far above the floor (0.10 W) and below the lines that both draw (0.63 W).
  The hand does not bridge dark gaps; it draws a line where the picture is bright without a crest of its
  own: a join between two neighbouring lines, the second line in a bright patch. The tracer draws one line
  for two below 30 um.
- The tracer cannot reach the hand's length at any cut (24.2 mm/mm2 at 0.2 W against 28.4), and at the
  rater's cut the same regions are 15.6 mm/mm2 with 20.7 free ends per mm and 1.6 % of the picture inside
  cells.
- The harness filter with its smallest-component rule is nearer to the hand in free ends (1.9 per mm) and
  cells; it is tuned to the hand and inherits the hand's closing. Its cut is relative to the strongest
  line of a picture, so it means something else in a scan with wide vessels than in a region; that is why
  it is not the tracer here.

The same tracer on both sides (ring of each scan; the cells are of the whole picture, redrawn 2 px wide):

[[file:tracer_rows.md]]

The chain's pictures are closer to the hand tracing than the real pictures are: at the tracer's cut a real
scan has 5.5 to 14 free ends per mm and 44 to 78 % of its length in links, the chain's 2.1 to 6.1 and 75 to
87 %; the hand has 1.2 and 92 %. A simulated network made to have the hand's 1.46 free ends per mm, drawn
through the chain, would be a third thing again.

## 6. The bed and the floor

[[file:bed_rows.md]]

- **Spacing and cells.** The lines of the real beds are 4 to 20 % farther apart at 0.3 W, and the closed
  cells of the bright phase at 0.3 W have the same size (40 to 41 um across against 39 to 47) in the
  superficial slab. In the deep slab of the PLEX Elite the chain's cells are twice the real ones (68 to 81
  um against 32): the real deep slab there is a field of short pieces, the chain's a clean net.
- **Alignment.** Between strands in 300 um blocks the real superficial bed is the more aligned one on each
  device, by 0.04 to 0.20 where the SD between eyes is 0.11 to 0.13; in the deep slab the difference is
  two and a half SD on the Triton (0.115 against -0.19 and -0.15) and on the AngioVue (0.060 against -0.19
  and -0.16), and on the PLEX Elite the two designs lie on either side of the real 0.21 (-0.12 and 0.14). The chain's deep bed on
  lobules reads as a net of polygons (a net of polygons alone gives -0.43); the real deep slab does not.
  Part of that may be the superficial vessels' projection into the real deep slab, which the chain does not
  draw; the measure cannot tell.
- **Short cross-links against long rows.** At the tracer's cut the chain's net has 9.2 to 10.1 fork pixels
  per mm and 31 to 43 % of its length in links shorter than 60 um; Cardiff (9.8; 40 %) and the Giarratano
  regions (8.6; 37 %) have the same, the dimmer sets fewer (5.1 to 7.4; 11 to 24 %) because their lines are
  already broken at 0.25 W. So the two full real sets do not show a network with fewer cross-links than
  the simulated ones.
- **Floor.** Against white the real floor is higher and grainier than the chain's on the Triton and the
  AngioVue (grain 0.042 to 0.055 W against 0.007 to 0.042; 1.5 to 5 times the specks at 0.4 W in the
  superficial slab, twenty to fifty times in the deep slab), and the real Triton pictures have 0 to 1 % of
  black pixels where the chain's have 2 to 5 %. On the PLEX Elite it is the other way round: the real floor
  is at 0.07 W with a fifth of the pixels black, the chain's at 0.14 to 0.19 W with 11 to 18 % black.
- **Does a free end go on in the other slab?** Of the free ends of the superficial slab at 0.4 W, the share
  with a line of the deep slab within 30 um ahead is 0.02 to 0.06 above the share sideways in real scans
  and 0.00 to 0.02 in the chain's. It is small, and a projected copy of the same line would give the same
  sign.

[[file:floor_section_first.md]]

[[file:floor_section_grid.md]]

## 7. Real beside rendered, per device and slab

Median over eyes (SD between eyes). Chain: per design the eight eyes 6001 to 6008 (units: two eyes), every
capillary, one acquisition. The full tables, with every cut and the regions on the fovea, are in
`out/tables.md`; the numbers with quartiles in `out/summary.json`.

### Topcon Triton, superficial

[[main:triton_3mm, superficial]]

### Topcon Triton, deep

[[main:triton_3mm, deep]]

### Zeiss PLEX Elite, superficial

[[main:plex_3mm, superficial]]

### Zeiss PLEX Elite, deep

[[main:plex_3mm, deep]]

### Optovue AngioVue, superficial (real: ROSE-1, numbers only)

[[main:angiovue_3mm, superficial]]

### Optovue AngioVue, deep (real: ROSE-1, numbers only)

[[main:angiovue_3mm, deep]]

### Optovue AngioVue, regions of 0.9 mm beside the fovea, superficial

[[main:angiovue regions of 0.9 mm, superficial, beside]]

[[file:pairs_section_a.md]]

[[file:pairs_section_b.md]]

[[file:pairs_section_c.md]]

[[file:mechanisms_section.md]]

[[file:targets_section.md]]

[[file:limits_section.md]]
