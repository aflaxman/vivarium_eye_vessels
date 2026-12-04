# Running log: what "broken and open" is in real single frames, and what the core chain's renders have instead

Part `real` of the continuity work. Times are UTC on 2026-12-03, read from the clock. Newest entries at the
bottom. Each entry: the hypothesis or question, what was run, what came out, what follows.
Everything of this part is under `octa/continuity/real/` (code in `code/`, numbers in `out/`, sheets in
`sheets/`, scratch in `work/`); the one exception is `octa/restricted/_sheets/continuity/` for anything that
shows a ROSE picture. Other folders are only read.

## 08:42 Start. What is on disk, what I take from it

Read in full: the task; `restricted/README.txt`; `eval/splits.json`; the note on test parts
(`judging_instrument/NOTE_FROM_THE_COORDINATOR_0810_TEST_PARTS.md`); `data/inventory_checked.md` and sections
1.4 to 1.17 of `data/inventory.md`; `research/imaging_verified.md` and `research/depth_flow_verified.md`
(tables and sections b to d); rater 2's log, entries 7 to 10, and the scripts of the measurement
(`scratchpad/rater_2_work/measure2.py`, `measure3.py`, `measure4.py`; outputs `measures2.txt`);
`judging_instrument/panel.md`; `spec_work/LOG.md`; `e3_core_chain.py` and `e6_slab_rule_display.py`;
`measure_code/measures.py`, `realdata.py`, `measure_run.py`, `render_lib.py`; `eval/code/filters.py` and the
records `eval/runs_dev/dev__filter__giarratano__*.json`; `round2/lobules/proto/measure_trace.py` and both
round 2 READMEs; the coordinator's notes of 05:55 and 07:30.

Facts that shape the work:

- The rater's closed-cell number (rater 2, entry 8a): dark ground = pixels below 0.4 of the tile's 99th
  percentile; closed = share of that ground in 4-connected dark components of 12 to 3000 px that do not touch
  the frame. Tiles were 608 px for the central 2.85 mm (4.7 um per pixel; the script says 4.93), i.e. every
  export enlarged about twice. In um2 the size window is about 265 to 66,000 um2. Rendered "bright / foam"
  0.75 to 0.83; real superficial 0.001 to 0.037; real deep, Triton 0.14 to 0.31, PLEX 0.000 to 0.002.
- Core chain, final settings of E6 (LOG 06:48): beam 8.6 um, B 0.32, speckle CV 0.45 per 5 um cell,
  independent in depth, 0.15 along the fast axis; AngioVue: 304 px, two volumes, slabs -10..102 and 102..190
  um on bed-coded depths, smoothing 0.5 px, 99th percentile at grey 209; Triton: 320 px, one volume,
  AngioVue's cut, smoothing 0.55 px, ceiling at grey 240 reached by the 96th percentile, deep gain 1.25,
  JPEG 75; PLEX: 300 px, one volume, Zeiss rule (-10..140, 140..200), smoothing 0.58 px, local background
  0.35 x 6 px, 99th percentile at grey 215, no deep gain. "Every capillary" = flow response off.
- The harness's tuned filters for the Giarratano regions (searched on regions 1 to 21, Dice on 1 to 30):
  vesselness, sigmas 0.5 and 1.0 px, beta 1.0, c_rel 0.25, cut 0.15, smallest component 10 px: Dice 0.861;
  adaptive threshold, no pre-smoothing, window 64 px, cut -0.1 SD, smallest component 3 px: Dice 0.848.
  The vesselness filter scales by the largest Hessian norm of the picture, so its cut means something else
  in a 91 px region than in a 3 mm scan with wide vessels.
- Split: Giarratano 1 to 30 development (1 to 21 train, 22 to 30 validation), 31 to 55 never read here.
  ROSE-1: the 30 scans of the training folders only. OCTA-500: not touched.

Sets with two acquisitions of the same tissue (question 4), found in the inventory and checked on disk:

| set | device | what the pair is | pairs | sampling of the two |
|---|---|---|---|---|
| OCTAGON healthy | Triton | 3 mm and 6 mm scan of one eye, superficial and deep | 36 eyes | 9.4 and 18.8 um |
| AROMA | PLEX Elite | 3 mm and 6 mm scan of one eye on the same day, 26 to 531 s apart (median 61 s; read from the file names) | 115 eyes (found by folder name: `... 3x3` / `... 6x6`, `-M3` / `-M6`) | 10 and 12 um |
| Cardiff | Triton (other software) | the same eye in two or three sessions weeks apart, 3 mm, superficial | 34 eyes with 2 or 3 sessions, 74 pairs | 9.4 and 9.4 um |
| OCTA-Mosaicking | Triton | overlapping 6 mm fields of one eye, same session | 19 eyes | 18.7 and 18.7 um (health not stated; kept in reserve) |
| MGH raw volume | research | 4 repeated B-scans 5 ms apart at 240 positions | 1 eye | needs h5py, which this Python lacks (kept in reserve) |

The AROMA pairs are new: the inventory lists 3 mm and 6 mm scans but not that 115 eyes have both, a minute
apart, at nearly the same sampling. That is the nearest thing on disk to a repeated acquisition on a
second device.

Plan (order of work):
1. `code/cont_measures.py` + `code/test_cont_measures.py`: closed-cell share as a curve over the cut, with a
   one-pixel closing and with noise; centre lines that follow through gaps (oriented line filter), strands,
   runs and gaps at several cuts, free ends per mm and what lies ahead of a free end; cells, alignment,
   cross-link share; floor. Each with a synthetic test.
2. `code/tracer.py`: one tracer, set beside the hand tracings on regions 1 to 30, the harness filter beside it.
3. `code/chain.py` (the E6 chain with the device as an argument; checked pixel for pixel against an E6
   picture) and renders of lobules, sprouts (eyes 6001 to 6008) and units (2001, 57), every capillary.
4. Real and rendered pictures through the same code; tables.
5. Pairs: register, match centre lines, classify what is missing.
6. Report and sheets.

Hypotheses at the start (to be tested, not assumed):
- H1. The rater's closed share falls steeply with the cut in real pictures because their lines are beaded
  (CV 0.16 to 0.18) on a floor that is high; a one-pixel closing will restore much of it on Triton and less
  on PLEX Elite. If so the measure is mostly a measure of pixel-wide gaps (candidate a).
- H2. In two acquisitions of one eye most of the capillary length that is in one and not in the other lies
  as short pieces along lines that both show (dots), not as whole segments; the beading pattern along a
  line does not repeat. If instead whole segments come and go, flux (c) or geometry (d) is at work.
- H3. Even at a cut where real and rendered pictures show the same length of line, the rendered bed has
  more and shorter cross-links and less alignment: part of "closed" is the network (f).

## 09:05 The measures (`code/cont_measures.py`) and their tests (`code/test_cont_measures.py`)

What the module measures is defined at its top. The decisions, and what the synthetic tests made me change:

- Closed share: the rater's rule kept as it is (picture enlarged twice, cut 0.4 of the 99th percentile,
  cells of 12 to 3000 px), and beside it the same share on the native grid as a curve over nine cuts (0.2 to
  0.7 W), after a closing of the bright phase with a 3 x 3 square (fills gaps of up to two pixels) and with a
  radius of 2, after smoothing with one pixel, and at fixed shares of bright pixels.
- Lines: I first cut the picture and thinned the mask. Dropped before any real picture was measured: a
  skeleton of a thick mask has spurs. Instead: crests (maxima across the line of the picture smoothed with
  10 um, no cut on brightness), the brightness on the crest, and the line set S(c) = crest pixels at or
  above the cut c W. "Unbroken run" and "gap" are read along strands (a crest followed straight on through
  junctions), so a tracer that follows a line through its dim stretches is what measures the gaps.
- Four faults that synthetic pictures showed, each now a test:
  1. A bright bead on a line gave a crest across the line (a rib), because at the bead the direction of
     least curvature is along the line. Fixed: the direction across is taken from the picture smoothed with
     20 um where that shows a line, else from 10 um; twigs of one or two pixels are taken off S(c).
  2. scipy's derivative kernels do not sum to exactly zero, so flat ground beside a line counted as crest
     and thinning then moved the centre line off the line (two lines 40 um apart were drawn as one).
     Fixed: a least curvature across of 0.002 W per px2 (a line of 0.05 W has ten times that).
  3. A crest stops two or three pixels short of a junction or a sharp crossing, where two lines are one
     blob: a closed net of polygons had 0.49 free ends per mm. Fixed: an end is joined to the nearest
     crest within 3 px if the picture does not dip by more than a fifth on the way and the end is at least
     half as bright as what it joins. The same net then has 0.02 ends per mm and is one piece.
  4. A strand was cut wherever another crest crossed it. Fixed: pixels within two steps of a fork may be
     passed by every strand; at a fork a strand looks three steps ahead and takes the way that turns it
     least, none above 55 degrees.
- A measure I gave up: "length across the block's main direction over length along it". Its value for
  sticks of every direction (0.39) was not far from that of a ladder (0.25), because the main direction is
  chosen from the same lines. In its place: the shares of the length of S(c) in links (a fork at both ends),
  spurs (one free end) and islands (two), and the plain and the between-strand alignment in blocks.
- Stated nulls (notes of the test run, `out/test_cont_measures.json`): noise alone (mean 0.12 W, CV 0.5)
  gives 2.7 mm/mm2 of "line" at a cut of 0.2 W and 0.05 at 0.3 W, and no closed cell at 0.4 W; two parallel
  lines are drawn as one below 30 um; plain alignment of sticks without order is 0.27 in 300 um blocks and
  0.44 in 150 um blocks (few stretches per block), the between-strand alignment is -0.16 and -0.30 (sharp
  crossings merge), a polygon net gives -0.43.

54 of 54 checks pass, 30 notes. A picture of 320 x 320 takes 1.0 to 1.7 s.

## 09:12 The chain (`code/chain.py`) is E6's, pixel for pixel

`chain.py` is a copy of the functions of `e6_slab_rule_display.py` with the device as an argument.
`python chain.py work/nets` renders three of E6's settings again (Triton, every capillary, mesh 2001; Triton
with the flow response, units 2001; PLEX with the flow response, units 2001; seed 1, both slabs) and
compares with E6's files: 0 pixels differ in all six pictures. The round 2 networks are bed-coded with the
judge's own `render_lib.bed_coded` (cached in `work/nets`, nothing written to the judge's folder).
Rendering (`code/render_all.py`): lobules and sprouts 6001 to 6008, units 2001 and 57, three devices, every
capillary, seeds 1 and 2 (two acquisitions of the same simulated tissue), 11 to 16 s and 0.5 GB each.

## 09:30 Two acquisitions: the code (`code/pairs.py`) and its tests (`code/test_pairs.py`)

Registration: similarity (shift, rotation, scale) on the pictures smoothed with 20 um, then a quadratic warp
fitted to the shifts of 25 blocks. On a synthetic tissue (polygon net with two wide vessels, speckle and a
noisy floor) moved by 6 px, turned by 1.5 degrees, scaled by 1 % and warped by up to 1.5 px the map is found
to 0.07 px on average (largest error 0.28 px); to a scan of half the sampling to 0.13 px.

Matching went through three forms; the first two are dropped:
1. "A pixel of A's lines is matched if a line pixel of B lies within 15 um." In a bed this dense that
   matches 42 % of the length of an unrelated picture, and a gap of two or three pixels in B is bridged from
   its two ends.
2. Reach 15 um across the line but 0.75 px along it: gaps are kept, chance still 42 %.
3. As 2, and the two lines must have the same direction within 30 degrees: chance 11 to 16 %.
Every number of the comparison is given with the same number for B moved by 150 um ("chance"), because the
chance is not small and depends on how full the floor of B is at the cut.

What the tests fix (21 of 21 pass, 17 notes, `out/test_pairs.json`): the same tissue acquired twice with
independent speckle: 2 % of the length that A shows at 0.4 W is not in B at 0.25 W, 18 % is not in B at
0.4 W (the same cut: a line near the cut is in or out by chance), beading correlation 0.08. A quarter of
the segments missing in B: unmatched 0.267 (built in 0.268), and 64 % of the unmatched length that lies in
stretches of 60 um and more lies in stretches missing as wholes. Dark breaks of 40 um along every line of B
instead: 16 % (79 % in partly matched stretches). Beading that belongs to the tissue: correlation 0.88
(control, 5 px along: 0.08). A wrong first version of the stretch statistic is worth a line: I labelled the
stretches between forks with an 8-connected labelling after taking the fork pixels out, which joins the
arms of a fork diagonally; stretches are now labelled by the joins of the neighbour table
(`cont_measures.stretches_of`), also in the link / spur / island shares.

## 09:34 The tracer beside the hand tracings (`code/tracer.py`, `code/run_tracer.py`)

Tracer = the line set at one cut. Search on regions 1 to 21 (centre-line F1 at 1 px against the skeleton of
the hand tracing; `out/tracer_search.json`): best at a cut of 0.25 W with no removal of short pieces, F1
0.896 (0.958 at 2 px); 13 of the 85 settings lie within 0.005 of it (cuts 0.2 to 0.275), so the choice is
flat. Frozen: `TRACER_CUT = 0.25`, `TRACER_LEAST_UM = 0`.

My copy of the harness's vesselness filter gives Dice 0.8614 on regions 1 to 30; the harness recorded 0.861.

Regions 1 to 30 (`out/tracer_giarratano.json`); medians and quartiles of the 24 regions beside the fovea
(regions 1, 6, 13, 17, 22, 27 lie on it):

| | hand tracing | my tracer (0.25 W) | harness filter, thinned |
|---|---|---|---|
| length, mm/mm2 | 28.4 (27.6 to 29.8) | 22.8 (22.4 to 23.5) | 31.8 (29.5 to 32.7) |
| free ends per mm | 1.17 (0.85 to 1.44) | 5.95 (5.1 to 6.7) | 1.90 (1.4 to 2.3) |
| share of length in links / spurs / islands | 0.92 / 0.08 / 0.00 | 0.73 / 0.24 / 0.03 | 0.875 / 0.125 / 0.00 |
| largest piece, share of length | 0.994 | 0.915 | 0.986 |
| cells per mm2 (redrawn 2 px wide); median area um2 | 150; 1120 | 63; 2560 | 178; 880 |
| share of the ground inside cells | 0.72 | 0.57 | 0.71 |
| against the hand at 1 px: precision, recall | | 0.944, 0.864 | 0.914, 0.953 |

(The designers' 1.46 free ends per mm is the same tracings with their counting; mine takes twigs of one or
two pixels off first.)

How the tracer differs from the hand, in numbers:
- 8.3 % of the hand's length has no tracer line within 15 um; 80 % of that lies in pieces under 40 um
  (median 20 um). The picture under those strokes is at 0.47 W: below the matched strokes (0.63 W), far
  above the floor (0.10 W) and above the tracer's cut. So the hand does not bridge dark gaps: they draw a
  line where the picture is bright but has no crest of its own: short joins between neighbouring lines,
  second lines in a bright blob. The tracer draws one line for two below 30 um (test "merge").
- 3.4 % of the tracer's length is not in the hand tracing: pieces under 40 um on ground of 0.35 W.
- Result: the hand's drawing has 2.4 times the cells, a fifth of the free ends, and 25 % more length. The
  tracer cannot reach the hand's length at any cut (24 mm/mm2 at 0.2 W).
- The hypothesis that the hand tracings are "broken and open" is wrong as stated. They are closed drawings:
  92 % of their length lies between two forks and 72 % of their ground inside cells. What is open is the
  picture at the rater's cut: the same regions traced at 0.4 W give 15.6 mm/mm2, 20.7 ends per mm, 34 % in
  links and 1.6 % of the picture inside cells; at 0.25 W 22.8 mm/mm2, 6 ends per mm, 73 % in links and 32 %
  of the picture inside cells.

## 10:07 Real and rendered pictures through the same code: what came out (`code/run_measure.py`, `code/tables.py`)

Run: `run_measure.py real giarratano | triton_3mm | plex_3mm | rose1 | cardiff` and `rendered triton_3mm |
plex_3mm | angiovue_3mm` (one process after the other; 1.0 to 1.7 s per picture). Pictures: OCTAGON healthy
3 mm (36 eyes, superficial and deep), AROMA graded Good 3 mm (109 scans; superficial, deep, whole retina),
Giarratano regions 1 to 30, ROSE-1 training folders (30 scans, three slabs; numbers only), Cardiff (88
scans; a second set of the Triton, added because it has repeated sessions), and the chain's renders of
lobules and sprouts 6001 to 6008 and units 2001 and 57 on the three devices, every capillary, seed 1.
Tables: `out/tables.md` (medians with the SD between eyes), numbers `out/summary.json`.

What the tables say, superficial slab, ring of 0.5 to 1.4 mm (real | chain on lobules | on sprouts):

- The rater's rule (enlarged twice, cut 0.4 W): Triton 0.018 | 0.586 | 0.580; PLEX 0.002 | 0.183 | 0.179;
  AngioVue 0.008 | 0.467 | 0.434. So the rater's number is reproduced by my code.
- The same share as a curve over the cut: every picture is closed at a low cut and open at a high one.
  The cut below which half of the ground is closed: Triton 0.266 | 0.421 | 0.422; PLEX 0.234 | 0.342 |
  0.345; AngioVue 0.256 | 0.394 | 0.389 W. The rater's 0.4 W lies above the real pictures' and at or
  below the chain's.
- Length of line at 0.2 / 0.3 / 0.4 / 0.5 W: Triton 23.1 / 17.5 / 11.4 / 6.5 against 23.6 / 22.7 / 18.4 /
  13.1; PLEX 19.7 / 15.1 / 10.3 / 6.4 against 23.9 / 19.6 / 14.0 / 9.0; AngioVue 21.3 / 16.4 / 11.6 / 7.6
  against 23.4 / 21.5 / 15.6 / 9.7 mm/mm2. Real lines are dimmer against the white level: the brightness
  on the crests kept at 0.3 W is 0.452 against 0.565 (Triton), 0.468 against 0.497 (PLEX), 0.481 against
  0.497 (AngioVue).
- Free ends per mm at 0.4 W: 35.8 | 12.1 | 14.8 (Triton); 32.4 | 21.7 | 23.3 (PLEX); 29.7 | 18.8 | 22.7 (AngioVue).

H1 (the closed share falls because of pixel-wide gaps; a closing restores it): half right. After a 3 x 3
closing at 0.4 W the real closed share is 0.244 (Triton), 0.083 (PLEX), 0.175 (AngioVue): more than
before (0.030, 0.003, 0.009), far from the chain's (0.76, 0.64, 0.69). At the rater's cut the first
cause is that less line is above the cut at all.

A comparison I had not planned and that turned out to be the clearest: at equal length of line. For
each picture the cut at which its line set is 15 mm/mm2 long, and the measures there (straight line
between the two neighbouring cuts):

| | cut (W) | free ends per mm | largest piece | closed share | after 3 x 3 closing |
|---|---|---|---|---|---|
| Triton, OCTAGON | 0.341 | 24.7 | 0.096 | 0.158 | 0.550 |
| Triton, Cardiff | 0.478 | 25.6 | 0.060 | 0.129 | 0.565 |
| chain, Triton, lobules / sprouts | 0.463 / 0.472 | 21.3 / 25.9 | 0.135 / 0.121 | 0.313 / 0.289 | 0.621 / 0.621 |
| PLEX, AROMA | 0.302 | 19.5 | 0.116 | 0.089 | 0.670 |
| chain, PLEX, lobules / sprouts | 0.382 / 0.391 | 19.3 / 22.4 | 0.193 / 0.134 | 0.250 / 0.221 | 0.698 / 0.715 |
| AngioVue, ROSE-1 | 0.326 | 20.0 | 0.110 | 0.089 | 0.536 |
| chain, AngioVue, lobules / sprouts | 0.411 / 0.414 | 20.1 / 24.0 | 0.192 / 0.160 | 0.407 / 0.369 | 0.658 / 0.666 |

So once the cut is set so that the same length of line is seen, real and rendered lines are broken alike
(free ends per mm within the spread of the two designs), and the real ground is still two to four times
less closed; a 3 x 3 closing takes most of that away on Triton and PLEX and half of it on AngioVue. The
deep slab says the same (Triton deep: ends 26.2 against 24.0 / 28.2; closed 0.065 against 0.166 / 0.107).

H3 (at equal length the rendered bed has more cross-links and less alignment): not shown in the
superficial slab. Alignment between strands in 300 um blocks: Triton 0.094 (SD 0.128) against -0.051 /
0.055, PLEX -0.067 (0.130) against -0.162 / -0.188, AngioVue 0.187 (0.105) against -0.002 / -0.013: the
real bed is the more aligned one on each device, by about one SD between eyes. In the deep slab it is shown: Triton 0.115
(0.105) against -0.189 / -0.151 (0.02), PLEX 0.209 against -0.115 / 0.142: the chain's deep bed on
lobules is a net of polygons (a net of polygons alone gives -0.43, sticks of every direction -0.16), the
real deep slab is not.

The Cardiff set (Triton, another export of the instrument, women of 23 years on average, the best of two
scans) is a different picture from OCTAGON on the same instrument: brightness on the crests 0.580 W
against 0.452, rater's rule 0.320 (SD 0.111) against 0.018, cut of half closure 0.378 against 0.266. Its
curves over the cut lie on the chain's. At equal length of line it is OCTAGON again (table above). So
"open at 0.4 W" is a property of an export (how bright the capillaries are against the 99th percentile)
before it is one of an instrument, and the chain's Triton display happens to sit near the Cardiff export.

The Giarratano regions (AngioVue) are fuller than the ROSE-1 tiles cut by the same rule: 15.6 against
11.8 mm/mm2 at 0.4 W, closed share at 0.3 W 0.525 against 0.119. Two sets of one instrument again.

## 10:15 Beading along the lines (`cont_measures.beading`, `code/run_beads.py`)

Question: are the real lines broken into longer beads than the chain's (speckle too white along the line)?
Measure: along the strands of 15 px and more with a mean of 0.3 W and more, the brightness less its
running mean over 9 px; its SD over the mean brightness and its autocorrelation. Test: white along the
line gives 0.10 at one pixel and -0.24 at two (the running mean makes it negative), beads of SD 1.5 px
give 0.73 and 0.12.

| | SD over mean, real | chain | autocorrelation at 1 px, real | chain |
|---|---|---|---|---|
| Triton superficial | 0.181 | 0.159 | 0.317 | 0.319 / 0.302 |
| Triton deep | 0.210 | 0.153 | 0.281 | 0.319 / 0.306 |
| PLEX superficial | 0.204 | 0.200 | 0.406 | 0.346 / 0.336 |
| PLEX deep | 0.327 | 0.242 | 0.428 | 0.338 / 0.346 |
| AngioVue superficial (ROSE-1) | 0.197 | 0.156 | 0.337 | 0.283 / 0.274 |
| AngioVue deep (ROSE-1) | 0.251 | 0.171 | 0.277 | 0.292 / 0.281 |
| AngioVue regions (Giarratano) | 0.188 | 0.156 | 0.332 | 0.295 / 0.278 |

The idea was wrong: the beading of the chain has the right length along the line (the autocorrelation
at one pixel is within 0.06 of the real one everywhere, and nothing is left at two pixels in either).
It is too weak: by 0 to 20 % in the superficial slab and by 26 to 32 % in the deep slab.

## 10:21 Sheets and charts so far (`code/sheets.py`, `code/charts.py`)

`sheets/cuts_triton_3mm.png` (one real and two rendered scans at 0.25 and 0.4 W, closed cells filled),
`sheets/lines_triton_3mm.png` (line sets at three cuts, links, spurs and islands in three colours),
`sheets/tracer_beside_hand.png`, and the charts `chart_closed_share.png`, `chart_closed_share_closing.png`,
`chart_line.png`, `chart_equal_length.png` (numbers only; ROSE-1 enters as medians). Looked at each: the
first version of the charts had the legend over the subtitle; moved. Looking at a whole real scan beside
a rendered one (`work/look_wide.png`): the judge's rule for wide vessels takes 2 to 3 % of the picture,
so arterioles and venules below it are "lines" in the ring like capillaries, in real and rendered alike.

## 10:38 Two acquisitions of the same tissue: OCTAGON (3 and 6 mm), Cardiff (weeks apart), the chain (two seeds)

Run: `run_pairs.py octagon`, `cardiff`, `rendered triton_3mm` (13 s, 6 s and 20 s per pair). Tables:
`code/pairs_tables.py` -> `out/pairs_tables.md`. Pairs with a correlation of the smoothed pictures under
0.6 after registration are left out (3 of 36 OCTAGON eyes); Cardiff: one line per eye (the mean of its
pairs). Chain: 18 networks, seed 1 against seed 2 on the same grid.

| quantity | OCTAGON 3 and 6 mm, superficial (n 33) | OCTAGON 3 and 6 mm, deep (n 33) | Cardiff, weeks apart, superficial (n 34) | chain (Triton), two seeds, superficial (n 18) | chain (Triton), two seeds, deep (n 18) |
|---|---|---|---|---|---|
| correlation of the pictures smoothed with 20 um | 0.863 (0.073) | 0.863 (0.073) | 0.825 (0.072) | 0.982 (0.003) | 0.982 (0.003) |
| distance between the centre lines of the wide vessels (um) | 9.7 (3.5) | - | 9.5 (4.0) | 4.5 (0.5) | - |
| A not in B | 0.416 (0.107) | 0.481 (0.083) | 0.315 (0.104) | 0.113 (0.027) | 0.114 (0.015) |
| the same for B moved by 150 um (what is unmatched when B is another tissue) | 0.831 (0.021) | 0.787 (0.013) | 0.791 (0.016) | 0.790 (0.021) | 0.765 (0.016) |
| A not in A sampled as B is (sampling alone) | 0.137 (0.014) | 0.171 (0.026) | - | 0.123 (0.024) | 0.124 (0.015) |
| A sampled as B is, not in B (the same sampling, another acquisition) | 0.424 (0.103) | 0.507 (0.077) | - | 0.131 (0.033) | 0.140 (0.018) |
| unmatched length in pieces under 30 um | 0.581 (0.093) | 0.407 (0.080) | 0.548 (0.113) | 0.804 (0.061) | 0.738 (0.037) |
| unmatched length in pieces over 80 um | 0.112 (0.085) | 0.264 (0.102) | 0.123 (0.121) | 0.016 (0.012) | 0.028 (0.012) |
| stretches of 60 um and more: length in stretches missing as wholes | 0.173 (0.143) | 0.271 (0.125) | 0.099 (0.126) | 0.005 (0.005) | 0.005 (0.005) |
| of the unmatched length in such stretches: in stretches missing as wholes | 0.421 (0.148) | 0.480 (0.127) | 0.269 (0.153) | 0.044 (0.031) | 0.041 (0.028) |
| 30 to 60 um from a wide vessel | 0.487 (0.101) | 0.538 (0.097) | 0.367 (0.116) | 0.089 (0.056) | 0.161 (0.053) |
| over 120 um from a wide vessel | 0.433 (0.107) | 0.503 (0.084) | 0.331 (0.105) | 0.122 (0.030) | 0.128 (0.017) |
| 20 to 150 um from the zone | 0.353 (0.193) | 0.451 (0.155) | 0.237 | 0.077 (0.025) | 0.070 (0.029) |
| over 400 um from the zone | 0.443 (0.103) | 0.507 (0.082) | 0.337 (0.105) | 0.125 (0.030) | 0.129 (0.018) |
| lines of 0.4 to 0.5 W in A | 0.552 (0.093) | 0.576 (0.072) | 0.430 (0.095) | 0.151 (0.042) | 0.146 (0.029) |
| lines above 0.65 W in A | 0.196 (0.140) | 0.449 (0.091) | 0.267 (0.114) | 0.082 (0.017) | 0.126 (0.014) |
| correlation of the beading of A and B | 0.183 (0.072) | 0.144 (0.046) | 0.239 (0.072) | 0.356 (0.024) | 0.382 (0.017) |
| A and A sampled as B is | 0.613 (0.022) | 0.588 (0.024) | - | 0.588 (0.023) | 0.584 (0.019) |

What two frames give when they are averaged (Cardiff and the chain: the same sampling):

| quantity | Cardiff, Triton 3 mm, sessions weeks apart, superficial | chain, Triton, two seeds, superficial | chain, Triton, two seeds, deep | chain, PLEX Elite, two seeds, superficial | chain, PLEX Elite, two seeds, deep |
|---|---|---|---|---|---|
| length of line at 0.4 W (mm/mm2) | 18.6 -> 18.7; x 1.01 (0.05) | 18.6 -> 19.7; x 1.06 (0.01) | 24.5 -> 25.6; x 1.05 (0.01) | 14.8 -> 16.9 | 14.5 -> 17.3 |
| free ends per mm at 0.3 W | 7.6 -> 5.2; x 0.68 (0.10) | 4.1 -> 3.1; x 0.69 (0.08) | 1.7 -> 1.4; x 0.81 (0.08) | 8.3 -> 5.6 | 4.0 -> 1.7 |
| free ends per mm at 0.4 W | 15.5 -> 12.4; x 0.77 (0.12) | 13.8 -> 10.9; x 0.79 (0.04) | 3.6 -> 2.3; x 0.65 (0.05) | 21.2 -> 14.7 | 16.9 -> 7.8 |
| unbroken run that holds a point of the line, 0.4 W (um) | 163 -> 182; x 1.13 (0.08) | 218 -> 233; x 1.08 (0.03) | 235 -> 260; x 1.09 (0.07) | 187 -> 202 | 136 -> 199 |
| closed share, the rater's rule | 0.303 -> 0.365; x 1.18 (0.25) | 0.569 -> 0.738; x 1.29 (0.11) | 0.778 -> 0.788; x 1.01 (0.02) | 0.240 -> 0.551 | 0.304 -> 0.743 |
| grain of the floor (W) | 0.070 -> 0.052; x 0.74 (1.34) | 0.033 -> 0.025; x 0.80 (0.09) | 0.042 -> 0.033; x 0.81 (0.07) | 0.048 -> 0.050 | 0.000 -> 0.000 |

What sampling alone does to the measures (OCTAGON, superficial; A the 3 mm scan, twin = A at every second
pixel, B the 6 mm scan on the grid of A):

| quantity | A | twin | B |
|---|---|---|---|
| length of line at 0.3 W (mm/mm2) | 17.4 (1.6) | 16.5 (1.4) | 16.0 (2.7) |
| length of line at 0.4 W (mm/mm2) | 11.3 (1.7) | 10.5 (1.4) | 9.8 (2.2) |
| free ends per mm at 0.4 W | 36.0 (5.0) | 27.8 (3.2) | 25.2 (3.6) |
| closed share, native grid, 0.3 W | 0.320 (0.108) | 0.217 (0.077) | 0.197 (0.116) |
| closed share, the rater's rule | 0.018 (0.018) | 0.010 (0.008) | 0.010 (0.012) |
| grain of the floor (W) | 0.055 (0.003) | 0.026 (0.002) | 0.021 (0.002) |
| length in links, 0.3 W | 0.418 (0.066) | 0.459 (0.062) | 0.455 (0.099) |

Reading:
- H2 (what is in one acquisition and not in the other is dots, not whole segments): mostly right, not
  wholly. In the real pairs 55 to 58 % of the unmatched length lies in pieces under 30 um and 11 to 12 %
  in pieces over 80 um. But 10 % (Cardiff) and 17 % (OCTAGON) of the length of the stretches of 60 um and
  more are missing as wholes, where the chain's two seeds give 0.5 %. Before that is read as segments
  that come and go, the error of registration has to be taken out: the centre lines of the wide vessels
  lie 9.5 um apart after registration (4.0 um in the chain, where nothing is registered), and the reach
  of the matching is 15 um. Next: every stretch matched again at its best place within 19 um
  (`code/pairs_local.py`, tests pass 10 of 10).
- The chain's two acquisitions of one tissue are far more alike than two real ones: 11 % of the length
  seen at 0.4 W is not in the other at 0.25 W, against 32 % (Cardiff) and 42 % (OCTAGON). About 11 to 12 %
  is what the method gives for a picture against its own coarser sampling, so the chain's two seeds differ
  by little more than nothing at this pair of cuts.
- The 6 mm scan is what the 3 mm scan becomes at the 6 mm pitch: the twin has the measures of B (free
  ends per mm at 0.4 W 27.8 against 25.2, where A has 36.0; closed share at 0.3 W 0.217 against 0.197,
  where A has 0.320; grain of the floor 0.026 against 0.021, where A has 0.055). Coarser sampling does
  not close the bed: it takes a quarter of the free ends away and a third of the closed share.
- Averaging two frames does to the Cardiff pictures what it does to the chain's: free ends per mm times
  0.68 and 0.69 at 0.3 W, 0.77 and 0.79 at 0.4 W. The part of the picture that is new in every frame is
  of the right size in the chain.
- The beading does not repeat: correlation 0.18 (OCTAGON; a scan against its own coarser sampling gives
  0.61) and 0.24 (Cardiff); the chain 0.36. A third of the chain's beading belongs to the tissue
  (crossings, overlaps); in real pictures a quarter to a third.

Corrected in the tables after this entry: the cut of half closure is now the median over all eyes, an eye
that is not half closed at 0.2 W counting as "under 0.2" (PLEX superficial 0.225, ROSE-1 0.250, where the
entry of 10:07 has 0.234 and 0.256 from the eyes that have a value).

## 10:59 Floor experiment, first form: a floor like the real one under the chain's own slabs (`code/floor_experiment.py`)

Question (candidate a): does a floor of the real level and grain, put under the chain's slabs before the
chain's own display, make its pictures as open and broken as real ones? Nothing of the network and of the
chain's signal is changed. Check first: with no floor added, the display of the stored slabs gives the
chain's own picture again, 0 of 102,400 pixels differ.

Fit (two networks per device, 100 settings): the level and the shape of a gamma field that give the real
floor level and grain. It did what I asked and not what I wanted. On the Triton and in the superficial
slab of the PLEX Elite the chain's floor level is already at or above the real one (the ground between the
lines of a bed this dense is line skirt, not noise), so the fit lands on the smallest floor it may choose
and that floor changes nothing but the share of black pixels (Triton superficial 0.050 -> 0.012, real
0.011; grain 0.030 -> 0.030, real 0.055). Only in the deep slab of the PLEX Elite does the chain have less
floor than the real pictures (0.017 W without grain against 0.052 W with a grain of 0.020), and there the
fitted floor matches both (0.049 W, grain 0.019; black pixels 0.43 -> 0.17, real 0.27).

Result where the experiment means something (PLEX Elite, deep; real | chain | chain with the real floor,
lobules): closed share at 0.3 W 0.014 | 0.746 | 0.726; at 0.4 W 0.001 | 0.169 | 0.130; free ends per mm at
0.3 W 20.5 | 3.8 | 3.7; largest piece at 0.3 W 0.041 | 0.951 | 0.954; at equal length of line: free ends
17.0 | 12.1 | 12.0, closed share 0.056 | 0.382 | 0.352. A floor like the real one opens nothing and breaks
nothing. (Adding the floor to the lines instead of raising the ground under them makes the picture more
closed, 0.169 -> 0.453 at 0.4 W: it lifts the lines over the cut.)

Not yet answered by this: what a grain of the real size does on the Triton and the AngioVue, and what more
speckle does. Second form queued (`floor_experiment.py grid`): floors of 0.08 and 0.14 of white added or
raised, and a speckle of CV 0.2 and 0.35 that multiplies the slab pixel by pixel, on all 16 networks,
whatever that does to the floor level; each picture measured as every picture is.

## 11:08 Corrections to the entry of 10:38, and the PLEX Elite pairs so far

- Wrong in the entry of 10:38: "about 11 to 12 % is what the method gives for a picture against its own
  coarser sampling, so the chain's two seeds differ by little more than nothing". The 12 to 14 % are what
  sampling at twice the pitch does (Triton); at 1.2 times the pitch a picture against itself leaves 3 %
  (PLEX Elite, real and chain). A picture against itself leaves nothing. So the chain's two seeds do
  differ: 11 % (Triton), 17 % (PLEX Elite), 7 % (AngioVue, two volumes averaged) of the length at 0.4 W is
  not in the other seed at 0.25 W. What the method itself loses is better read from the brightest lines,
  which no speckle takes below 0.25 W: 8 to 10 % of the length of the lines above 0.65 W is unmatched in
  the chain's Triton and PLEX pairs (3 % on the AngioVue): crests that lie a pixel off or turn by more
  than 30 degrees at a junction. In the real pairs the same lines are unmatched in 14 % (AROMA), 20 %
  (OCTAGON), 27 % (Cardiff): there the error of registration is on top.
- AROMA, first 12 of 62 pairs graded Good (3 mm and 6 mm scan of one eye about a minute apart): 27 % (SD 4)
  of the length of the 3 mm scan at 0.4 W is not in the 6 mm scan at 0.25 W; sampling alone 3 %; the
  chain's two seeds on the PLEX Elite 17 %.
- Not expected: the 6 mm scan of AROMA is another picture of the same tissue. On the grid and in the ring
  of the 3 mm scan (W of each picture taken on the same field): floor level 0.276 W against 0.072, length
  of line at 0.4 W 20.5 against 10.3 mm/mm2, closed share at 0.4 W 0.560 against 0.003, the rater's rule
  0.519 (SD 0.174) against 0.002. The 3 mm scan sampled at the 6 mm pitch stays what it was (0.001). Looked
  at two pairs (`sheets/pairs_aroma.png`): the 6 mm scan has a grey ground and capillaries nearly as bright
  as the arterioles. So one eye on one instrument a minute apart is "open" in one export and "closed" in
  the other. On the Triton the 6 mm scan of OCTAGON is like its 3 mm scan (0.010 against 0.018). Because of
  this the two directions differ in AROMA (B not in A: 47 %) and only "A not in B" is read.
- To save time the AROMA pairs are stopped after 30 of the 62 (the run is resumable).

## 11:15 How much of the rater's number is the brightness of the lines (`tables.matched_cut`)

Question: if only the display of the chain were changed so that its lines are as bright against white as
the real set's, what would the rater's rule give? For each picture the closed share is read from its own
curve at the cut 0.4 W x (its own cut that leaves 15 mm/mm2) / (the median of that cut in the real set).

Closed share at that cut, real | chain on lobules | on sprouts: Triton superficial 0.030 | 0.113 | 0.092
(from 0.61); PLEX Elite superficial 0.003 | 0.007 | 0.002 (from 0.17 and 0.14); AngioVue superficial 0.010
| 0.071 | 0.071 (from 0.46 and 0.44); Triton deep 0.209 | 0.606 | 0.516; PLEX Elite deep 0.001 | 0.000 |
0.001; AngioVue deep 0.070 | 0.533 | 0.414. Cardiff moved to OCTAGON's brightness: 0.030, OCTAGON's own
0.030. After a 3 x 3 closing at the matched cut: Triton 0.24 | 0.33 | 0.33, AngioVue 0.17 | 0.27 | 0.26.

So: on the PLEX Elite the whole difference by the rater's rule is the brightness of the lines. On the
Triton and the AngioVue (superficial) it is most of it, and a factor of three to seven is left, of holes
of one or two pixels. In the deep slabs of the Triton and the AngioVue the brightness does not explain
it: the chain's deep bed closes as a whole.

## 11:17 Candidate d tested on thick slabs

If free ends were capillaries that leave the slab, the slab of the whole retina, which nothing can leave,
would be less broken at equal length of line than the superficial slab of the same scan. It is not:
AROMA, whole retina against superficial: free ends per mm at 15 mm/mm2 21.2 against 19.5, largest piece
0.102 against 0.116, closed share 0.097 against 0.089, links at 14 mm/mm2 0.299 against 0.301, islands
0.374 against 0.349. ROSE-1, both plexuses against superficial: free ends 25.8 against 20.0, closed share
0.086 against 0.089, links 0.282 against 0.312. (At a fixed cut the thick slab is the fuller picture:
tracer length 19.7 against 17.5 mm/mm2 and free ends per mm 10.2 against 13.8 in AROMA.)

And what lies ahead of a free end at equal length is the same in real pictures and in the chain's, whose
free ends are made by speckle on a closed net: line of the same slab within 30 um ahead in 21 to 31 %
(sideways 6 to 9 %) against 21 to 32 % (6 to 10 %).

## 11:22 Where the spread of the brightness lies (`code/spread.py`, 25 of 25 checks; `run_beads.py ... spread`)

Question (candidate c in a single frame): do real pictures hold lines that are dim as wholes, which the
chain, drawing every capillary by one law, cannot have? Measure: for the strands of 15 px and more, the SD
of the strand means (between lines), of the running mean about the strand's mean (slow, along a line) and
of the rest (pixel to pixel). Table `out/spread_rows.md`.

- Along a line: nothing slower than the beading, in every real set and in the chain (the slow SD is not
  above what the beading leaks into it).
- Between lines, superficial: Triton 0.127 W (OCTAGON) and 0.117 W (Cardiff) against 0.122 / 0.131 W in
  the chain; PLEX Elite 0.162 against 0.120; AngioVue 0.151 (ROSE-1) and 0.140 (Giarratano regions)
  against 0.129 / 0.134 and 0.143 / 0.142. Where the real spread is wider, it is wider at the top (90th
  percentile of the strand means over the median 1.55 to 1.76 against 1.35 to 1.45), not at the bottom
  (10th over median 0.74 to 0.79 against 0.77 to 0.81).
- Deep: 0.10 to 0.11 W against 0.07 to 0.08 W, and here the lower end is longer (0.60 to 0.81 against 0.83
  to 0.87).
So in the superficial slab no tail of dim lines; in the deep slab there is one. The idea that the chain's
lines are "all one brightness" is wrong for the superficial slab and right for the deep one.
Limit: a line that cannot be followed for 140 um is in no strand.

## 11:25 Whole stretches with the error of registration taken out (`code/pairs_local.py`, 10 of 10 checks)

The 10 % (Cardiff) and 17 % (OCTAGON) of long stretches "missing as wholes" of the entry of 10:38 held
the error of registration. Each stretch of 60 um and more is now matched at the best of 25 places of B
within 19 um; "absent" = the share still missing over the same share for another piece of tissue (0.21 to
0.35 in beds this dense; test: a quarter of the segments taken out and B displaced by 22 um, built in
0.260, measured 0.283).

| | missing as B lies | after the best move | absent | absent above 0.65 W | 0.5 to 0.65 W | unmatched along the stretches after the move |
|---|---|---|---|---|---|---|
| Cardiff, 34 eyes | 0.100 | 0.010 | 0.052 (SD 0.101) | 0.026 | 0.062 | 0.148 |
| OCTAGON, 15 of the first 18 eyes, superficial | 0.180 | 0.036 | 0.100 (0.122) | 0.000 | 0.135 | 0.174 |
| OCTAGON, deep | 0.273 | 0.039 | 0.200 (0.097) | 0.153 | 0.226 | 0.264 |
| OCTAGON against itself at the 6 mm pitch | 0.008 | | 0.000 | | | |
| chain, Triton, two seeds, superficial | 0.006 | 0.000 | 0.000 | 0.000 | 0.000 | 0.054 |

H2 settled: nine tenths of the stretches that looked missing in Cardiff were displaced. Whole stretches
that one acquisition has and the other lacks are 4 to 10 % of the well seen ones, and the dimmer ones; the
rest of what differs lies along stretches that both have (about 14 % of their length against 5 % in the
chain). The chain's speckle never takes a stretch of 60 um away.

## 11:29 Floor experiment, second form: floors and speckles of stated size (`floor_experiment.py grid`)

Run on the Triton, lobules and sprouts of eyes 6001 to 6004 (eight networks; four settings, for time).
Superficial slab, real OCTAGON | chain as it is | floor raised to 0.14 | speckle of CV 0.2 more | of 0.35 more:

- grain of the floor 0.055 | 0.036 | 0.057 | 0.036 | 0.039 W
- beading, SD over mean 0.181 | 0.159 | 0.152 | 0.170 | 0.191
- the rater's rule 0.018 | 0.580 | 0.675 | 0.492 | 0.335
- closed share at the cut matched to OCTAGON's brightness 0.030 | 0.097 | 0.084 | 0.081 | 0.043
- at equal length of line: closed share 0.158 | 0.303 | 0.276 | 0.268 | 0.222; links 0.311 | 0.381 | 0.367
  | 0.332 | 0.336; islands 0.355 | 0.293 | 0.316 | 0.313 | 0.338; brightness in a gap over the runs beside
  it 0.657 | 0.688 | 0.706 | 0.674 | 0.651; largest piece 0.096 | 0.131 | 0.134 | 0.100 | 0.109
- specks per mm2 at 0.4 W 138 | 29 | 36 | 40 | 58

Reading: the floor is not it, even with the real grain. More speckle is most of what was left at equal
length: with the beading at the real size (CV 0.35 more) links, islands and gap depth are the real ones
within 0.03, the closed share at equal length comes two thirds of the way (0.30 -> 0.22, real 0.16), and
with the brightness of the lines matched as well the rater's cut gives 0.043 against 0.030 (SD 0.021
between eyes). This revises what I wrote at 10:59: "speckle, noise and display alone" does carry the
superficial Triton slab, if the display is set per export and the speckle is as large as the real
beading; it is the floor that does nothing. Not reached: the specks (58 against 138), and the deep slab
(closed share at the matched cut 0.39 with the stronger speckle, 0.46 to 0.54 with the floors, real 0.21;
beading 0.179 against 0.210).
Whether the missing third of the beading is speckle or red cells in time, this experiment cannot say:
both are a pixel-wise factor that is new in every frame.

## 11:36 The same floors and speckles on the AngioVue; the chain's counterparts of the pairs

`floor_experiment.py grid angiovue_3mm` (real: ROSE-1, numbers only), real | chain | speckle 0.2 more | 0.35
more: beading 0.197 | 0.157 | 0.183 | 0.224; closed share at the matched cut 0.010 | 0.071 | 0.051 | 0.029;
at equal length 0.089 | 0.386 | 0.324 | 0.235; islands 0.323 | 0.258 | 0.297 | 0.333; specks 103 | 61 | 95
| 164. Deep: beading 0.251 | 0.171 | 0.192 | 0.228; closed share at the matched cut 0.070 | 0.457 | 0.336 |
0.184; at equal length 0.042 | 0.314 | 0.131 | 0.091. Floors of 0.14: little (matched cut 0.039 to 0.052
superficial, 0.42 to 0.44 deep).
Correction of the entry of 11:29: "the deep slab is not reached" was the Triton with a beading still 15 %
short. On the AngioVue the stronger speckle takes the deep slab from 0.46 to 0.18 (real 0.07). So more
speckle is a good part of the deep slabs' difference too, and half of the AngioVue's superficial one.

`run_pairs_extra.py triton_3mm`: seed 1 as it is against seed 2 at the 6 mm pitch 0.166 (OCTAGON's pair:
0.416); both at the 6 mm pitch 0.132 (0.424); seed 2 moved by one pixel 0.150 and by two pixels 0.423
(unmoved 0.113): an error of registration of one pixel is worth 4 points.

## 11:41 AROMA with the error of registration taken out; end state

`run_pairs_local.py aroma` (first 25 pairs) and `rendered plex_3mm`: long stretches missing as wholes as B
lies 0.058, after the best move 0.003, absent 0.024 (SD 0.024); the chain's PLEX pairs 0.016, 0.003, 0.011.
Unmatched along the long stretches after the best move: 0.072 in AROMA and 0.072 in the chain's PLEX pairs.
So a minute apart, on the PLEX Elite, two real acquisitions differ along their stretches as the chain's two
do; weeks apart on the Triton (Cardiff) three times as much (0.148 against 0.054). The 6 mm export of AROMA
is the fuller picture and is matched at a generous cut, which makes this the easiest pair; still, the
order (a minute < weeks < 3 mm against 6 mm: 2 %, 5 %, 10 % of stretches absent) says that some of what
differs between two real acquisitions is not new in every frame but changes over longer times.
`run_pairs_extra.py plex_3mm`: one pixel of error adds 4 points on the PLEX Elite as well (0.167 -> 0.205).

All four test files run again at the end: 58, 25, 21 and 10 checks, all pass.

Where the three hypotheses of 08:42 ended:
- H1 (the closed share falls with the cut because of pixel-wide gaps on a high floor; a closing restores
  it): the floor has no part in it; pixel-wide gaps are the second cause, not the first. The first is how
  bright the lines are against white (an export's display); with that matched the PLEX Elite difference
  is gone and a factor of 3 to 7 is left on the Triton and the AngioVue, most of which a larger speckle
  takes away.
- H2 (what is in one acquisition and not in the other is dots, not whole segments): right for nine
  tenths of it once registration is out; 2 to 10 % of the well seen stretches are absent as wholes.
- H3 (at equal length the rendered bed has more cross-links and less alignment): the superficial line set
  of the chain does hold more of its length between forks at equal length (0.35 to 0.42 against 0.26 to
  0.32), but a larger speckle brings that to the real share without touching the network, and the fork
  density of the traced net is the real one in the two full real sets. Shown only in the deep slab
  (alignment, spread of brightness between lines).

Not done: the MGH raw volume (repeated B-scans; would separate speckle from red cells in time) and the
overlapping fields of OCTA-Mosaicking; AROMA pairs 31 to 62; the local matching for OCTAGON eyes 19 to 36;
the floor and speckle grid on the PLEX Elite and on more than eight networks.

Deliverables: `report.md` (built by `code/build_report.py` from `code/report_text.md` and the fragments in
`out/`; `code/rebuild.sh` makes everything derived again), sheets and charts in `sheets/` (13 pictures, no
ROSE image), numbers in `out/`. Nothing was written to `octa/restricted/_sheets/continuity/`.
