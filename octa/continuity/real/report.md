# What "broken and open" is in real single frames, and what the core chain's renders have instead

Part `real` of the continuity work, 2026-12-03. Everything of this part is under `octa/continuity/real/`:
this report, the running log (`log.md`), code and its tests (`code/`), numbers (`out/`), sheets (`sheets/`).
The tables of this report are filled in from the files of `out/` by `code/build_report.py`; a cell is the
median over eyes with the SD between eyes in brackets ("; n k" where fewer eyes than the column's have a
value). W is the white level of a picture, its 99th percentile; "a cut of 0.4 W" is the grey level 0.4 W.

## In short

1. **The rater's number is right, and it is a number about an export.** By the rater's rule (dark ground
   below 0.4 of the 99th percentile; the share of it in closed cells) the real superficial pictures have
   0.018 (OCTAGON, SD 0.018 between eyes), 0.002 (AROMA 3 mm, 0.003) and 0.008 (ROSE-1, 0.006), the chain's
   0.18 to 0.59; the real deep slabs 0.19 (Triton), 0.001 (PLEX Elite), 0.05 (AngioVue), the chain's 0.06
   to 0.80. But another set from the same model of instrument has 0.32 (Cardiff, Triton; SD 0.11), and the 6 mm scans of the AROMA
   eyes, taken a minute after their 3 mm scans, have 0.51 (0.16). Every picture is closed at a low cut and
   open at a high one; the real sets named first are half closed at 0.23 to 0.27 W, the chain's pictures
   at 0.34 to 0.42 W, Cardiff at 0.38 W.
2. **Most of it is how bright the capillary lines are against white.** The cut that leaves 15 mm/mm2 of
   centre line is 0.30 to 0.34 W in OCTAGON, AROMA and ROSE-1, 0.38 to 0.47 W in the chain's pictures, 0.48
   W in Cardiff. With that brightness matched and nothing else changed, the chain's closed share by the
   rater's rule becomes 0.002 to 0.007 on the PLEX Elite (real 0.003), 0.09 to 0.11 on the Triton (real
   0.030) and 0.07 on the AngioVue (real 0.010). Cardiff, moved to OCTAGON's brightness, has OCTAGON's
   number.
3. **"Broken" is the same thing seen at the line.** At 0.4 W a real line set is 10 to 12 mm/mm2 long with 30
   to 36 free ends per mm; the chain's is 14 to 19 mm/mm2 with 12 to 23. At
   equal length of line the two are broken alike: 19.5 to 25.6 free ends per mm in real pictures, 19.3 to
   25.9 in the chain's, with the same runs and gaps. The chain's speckle on a net that has no free end
   makes the real number of free ends.
4. **What real single frames have beyond that, at equal length of line:** a ground half as closed (0.09 to
   0.16 against 0.22 to 0.41), mostly through holes of one or two pixels in the walls (after a 3 x 3
   closing 0.54 to 0.67 against 0.62 to 0.72); more of the line in pieces with two free ends (0.32 to 0.39
   against 0.25 to 0.30) and less between forks; darker gaps; a beading 0 to 20 % larger (26 to 32 % in the
   deep slab) of the same length (a pixel or so). Along a line that can be followed for 140 um there is no slower change of brightness than the beading, in real pictures as in the chain's; between lines the superficial spread is the chain's (0.12 to 0.13 W) or up to a third wider, and wider at the bright end only.
5. **The hand tracing is a closed drawing, not a broken one.** Giarratano's tracings have 92 % of their
   length between forks and 1.2 free ends per mm; one rule of tracing on the same pictures gives 6.0, on
   the other real sets 5.5 to 14, on the chain's pictures 2.1 to 6.1. The free ends of a single frame are
   not anatomical ends, and the chain's pictures are nearer to the hand tracing than real pictures are.
6. **The deep slabs are further off.** With the brightness matched the chain's deep slabs stay 2.5 to 7
   times too closed on the Triton and the AngioVue (0.41 to 0.61 against 0.21 and 0.07); its deep lines are
   more alike in brightness than real ones (SD between lines 0.07 against 0.10 W) and its deep bed reads as
   a net of polygons (alignment between strands -0.19 to -0.15), the real deep slab does not (0.06 to
   0.21).
7. **The floor is not it.** The real floor is grainier on the Triton and the AngioVue and darker on the PLEX
   Elite, but a floor of the real level and grain under the chain's slab changes nothing. More speckle is: with the
   brightness matched and a further pixel-wise speckle that brings the beading to the real size, the
   chain's superficial Triton pictures have the rater's 0.04 against the real 0.03, and at equal length
   the real shares of links and islands; on the AngioVue the same speckle goes half of the way. In the
   deep slabs it takes the closed share at the matched cut from 0.46 to 0.18 (AngioVue, real 0.07) and
   from 0.56 to 0.39 (Triton, real 0.21), with a beading still 9 to 15 % short of the real one.
8. **Two acquisitions of one tissue** share less than the chain's two: of the length that one shows at 0.4
   W, 32 % (Triton, one sampling, weeks apart; SD 10), 23 % (PLEX Elite, a minute apart; SD 5) and 42 %
   (Triton, 3 mm against 6 mm; SD 11) is not in the other at 0.25 W; the chain's two seeds 11 %, 17 % and 8
   %. It is short pieces along lines that both show (55 to 61 % of it in pieces under 30 um, 3 to 12 % in
   pieces over 80 um), spread over the ring, dim lines more than bright ones. With the error of registration
   taken out, 2 % (a minute apart), 5 % (weeks apart) and 10 % (3 mm against 6 mm) of the well seen
   stretches (60 um and more) are absent from the other acquisition as wholes, the dimmer ones; the
   chain's speckle takes none away. The beading
   does not repeat (correlation 0.18 to 0.24). Sampling alone: a 3 mm scan at the 6 mm pitch loses a
   quarter of its free ends per mm and a third of its closed ground and is then the real 6 mm scan
   (Triton).
9. **Mechanisms.** The display (a) carries most of the rater's number; speckle (a) carries the number of
   breaks. What is left (holes in the walls, more islands, a larger beading, acquisitions that differ
   more) is of the kind that red cells in time (b) or more speckle would add; these data do not tell the
   two apart. Segments of low flux (c) can be 2 to 10 % of the
   well seen stretches at most, by what is absent from a second acquisition, and the superficial lines of
   a single frame are not more unequal than the chain's at the dim end; in the deep slab they are. Leaving the slab (d) is not it: the slab of the whole retina is as broken at equal
   length as the superficial slab. Sampling (e) drops detail and does not open the bed. The superficial
   network does not hold too much line or too many forks against the two fullest real sets (f); the deep
   one is too clean a net.

Sheets: `sheets/cuts_triton_3mm.png` and `cuts_plex_3mm.png` (one picture at two cuts), `lines_*.png` (line
sets by how they hang in the net), `tracer_beside_hand.png`, `pairs_octagon.png`, `pairs_cardiff.png`,
`pairs_aroma.png`; charts `chart_closed_share.png`, `chart_closed_share_closing.png`, `chart_line.png`,
`chart_equal_length.png`, `chart_pairs.png`.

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

| quantity | real: OCTAGON (n 36) | real: Cardiff (n 88) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|---|
| closed share, the rater's rule (enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.320 (0.111) | 0.586 (0.069) | 0.580 (0.071) | 0.359 (0.190) |
| closed share, native grid, cut 0.25 W | 0.574 (0.101) | 0.743 (0.101) | 0.842 (0.019) | 0.795 (0.022) | 0.810 (0.001) |
| closed share, native grid, cut 0.3 W | 0.321 (0.105) | 0.718 (0.122) | 0.829 (0.022) | 0.795 (0.023) | 0.757 (0.065) |
| closed share, native grid, cut 0.4 W | 0.030 (0.020) | 0.401 (0.121) | 0.612 (0.075) | 0.609 (0.060) | 0.365 (0.146) |
| closed share, native grid, cut 0.5 W | 0.001 (0.004) | 0.083 (0.040) | 0.150 (0.048) | 0.176 (0.054) | 0.162 (0.063) |
| after a 3 x 3 closing, cut 0.4 W | 0.244 (0.113) | 0.760 (0.087) | 0.759 (0.027) | 0.734 (0.043) | 0.576 (0.112) |
| after smoothing with 1 px, cut 0.4 W | 0.006 (0.007) | 0.246 (0.099) | 0.257 (0.083) | 0.333 (0.077) | 0.213 (0.109) |
| cut below which half of the ground is closed (W) | 0.266 (0.022) | 0.377 (0.035; under 0.2 in 2 of 88) | 0.421 (0.016) | 0.422 (0.014) | 0.369 (0.031) |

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

| set | closed share, the rater's rule (0.4 W) | native grid, 0.4 W | matched cut (W) | closed share at the matched cut | after a 3 x 3 closing |
|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 0.018 (0.018) | 0.030 (0.020) | 0.400 (0.029) | 0.030 (0.021) | 0.242 (0.059) |
| Triton, superficial, real, Cardiff (n 88) | 0.320 (0.111) | 0.401 (0.121) | 0.561 (0.042; n 86) | 0.030 (0.029; n 86) | 0.268 (0.057; n 86) |
| Triton, superficial, chain, lobules (n 8) | 0.586 (0.069) | 0.612 (0.075) | 0.543 (0.020) | 0.113 (0.022) | 0.332 (0.033) |
| Triton, superficial, chain, sprouts (n 8) | 0.580 (0.071) | 0.609 (0.060) | 0.554 (0.020) | 0.092 (0.018) | 0.333 (0.018) |
| Triton, superficial, chain, units (n 2) | 0.359 (0.190) | 0.365 (0.146) | 0.479 (0.054) | 0.184 (0.003) | 0.348 (0.013) |
| PLEX Elite, superficial, real, AROMA (n 109) | 0.002 (0.003) | 0.003 (0.004) | 0.400 (0.035; n 108) | 0.003 (0.004; n 108) | 0.124 (0.049; n 108) |
| PLEX Elite, superficial, chain, lobules (n 8) | 0.183 (0.039) | 0.169 (0.034) | 0.505 (0.012) | 0.007 (0.005) | 0.093 (0.017) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 0.179 (0.030) | 0.143 (0.031) | 0.518 (0.011) | 0.002 (0.005) | 0.074 (0.027) |
| PLEX Elite, superficial, chain, units (n 2) | 0.171 (0.068) | 0.155 (0.080) | 0.476 (0.041) | 0.036 (0.017) | 0.140 (0.070) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 0.008 (0.006) | 0.009 (0.007) | 0.400 (0.051) | 0.010 (0.007) | 0.170 (0.049) |
| AngioVue, superficial, chain, lobules (n 8) | 0.467 (0.079) | 0.462 (0.081) | 0.503 (0.020) | 0.071 (0.025) | 0.265 (0.040) |
| AngioVue, superficial, chain, sprouts (n 8) | 0.434 (0.086) | 0.436 (0.083) | 0.507 (0.019) | 0.071 (0.023) | 0.264 (0.020) |
| AngioVue, superficial, chain, units (n 2) | 0.294 (0.182) | 0.295 (0.160) | 0.446 (0.047) | 0.157 (0.014) | 0.306 (0.006) |
| Triton, deep, real, OCTAGON (n 36) | 0.192 (0.090) | 0.203 (0.095) | 0.400 (0.036) | 0.209 (0.036) | 0.573 (0.067) |
| Triton, deep, chain, lobules (n 8) | 0.796 (0.038) | 0.794 (0.038) | 0.514 (0.015) | 0.606 (0.063) | 0.736 (0.050) |
| Triton, deep, chain, sprouts (n 8) | 0.773 (0.039) | 0.769 (0.038) | 0.523 (0.014) | 0.516 (0.047) | 0.700 (0.034) |
| Triton, deep, chain, units (n 2) | 0.731 (0.017) | 0.725 (0.013) | 0.483 (0.026) | 0.464 (0.060) | 0.676 (0.004) |
| PLEX Elite, deep, real, AROMA (n 109) | 0.001 (0.001) | 0.001 (0.001) | 0.400 (0.053; n 100) | 0.001 (0.002; n 100) | 0.062 (0.053; n 100) |
| PLEX Elite, deep, chain, lobules (n 8) | 0.267 (0.049) | 0.169 (0.034) | 0.574 (0.030) | 0.000 (0.000) | 0.008 (0.008) |
| PLEX Elite, deep, chain, sprouts (n 8) | 0.057 (0.014) | 0.037 (0.013) | 0.536 (0.037) | 0.001 (0.001) | 0.009 (0.008) |
| PLEX Elite, deep, chain, units (n 2) | 0.086 (0.030) | 0.072 (0.015) | 0.481 (0.006) | 0.009 (0.001) | 0.037 (0.006) |
| AngioVue, deep, real, ROSE-1 (n 30) | 0.049 (0.038) | 0.057 (0.053) | 0.400 (0.036) | 0.070 (0.018) | 0.685 (0.073) |
| AngioVue, deep, chain, lobules (n 8) | 0.802 (0.033) | 0.792 (0.032) | 0.502 (0.011) | 0.533 (0.051) | 0.726 (0.043) |
| AngioVue, deep, chain, sprouts (n 8) | 0.782 (0.032) | 0.774 (0.029) | 0.498 (0.011) | 0.414 (0.055) | 0.697 (0.039) |
| AngioVue, deep, chain, units (n 2) | 0.750 (0.019) | 0.739 (0.009) | 0.479 (0.006) | 0.386 (0.055) | 0.641 (0.016) |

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

| at the cut that leaves 15 mm/mm2 of line | cut (W) | free ends per mm | largest piece | bright pixels, share | closed share | after a 3 x 3 closing |
|---|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 0.341 (0.025) | 24.7 (1.8) | 0.096 (0.045) | 0.348 (0.023) | 0.158 (0.045) | 0.550 (0.052) |
| Triton, superficial, real, Cardiff (n 88) | 0.478 (0.039; n 87) | 25.6 (2.1; n 87) | 0.060 (0.025; n 87) | 0.333 (0.015; n 87) | 0.129 (0.044; n 87) | 0.565 (0.063; n 87) |
| Triton, superficial, chain, lobules (n 8) | 0.463 (0.017) | 21.3 (1.0) | 0.135 (0.030) | 0.340 (0.005) | 0.313 (0.042) | 0.621 (0.038) |
| Triton, superficial, chain, sprouts (n 8) | 0.472 (0.017) | 25.9 (1.4) | 0.121 (0.021) | 0.361 (0.005) | 0.289 (0.022) | 0.621 (0.028) |
| PLEX Elite, superficial, real, AROMA (n 109) | 0.302 (0.026; n 108) | 19.5 (1.5; n 108) | 0.116 (0.052; n 108) | 0.368 (0.015; n 108) | 0.089 (0.032; n 108) | 0.670 (0.043; n 108) |
| PLEX Elite, superficial, chain, lobules (n 8) | 0.382 (0.009) | 19.3 (0.7) | 0.193 (0.040) | 0.379 (0.003) | 0.250 (0.024) | 0.698 (0.021) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 0.391 (0.008) | 22.4 (0.8) | 0.134 (0.028) | 0.379 (0.004) | 0.221 (0.023) | 0.715 (0.031) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 0.326 (0.042) | 20.0 (1.5) | 0.110 (0.042) | 0.352 (0.022) | 0.089 (0.035) | 0.536 (0.062) |
| AngioVue, superficial, chain, lobules (n 8) | 0.411 (0.016) | 20.1 (1.3) | 0.192 (0.069) | 0.349 (0.006) | 0.407 (0.028) | 0.658 (0.036) |
| AngioVue, superficial, chain, sprouts (n 8) | 0.414 (0.015) | 24.0 (1.1) | 0.160 (0.027) | 0.369 (0.004) | 0.369 (0.022) | 0.666 (0.030) |
| Triton, deep, real, OCTAGON (n 36) | 0.458 (0.041) | 26.2 (2.5) | 0.078 (0.053) | 0.323 (0.017) | 0.065 (0.037) | 0.427 (0.051) |
| Triton, deep, chain, lobules (n 8) | 0.589 (0.017) | 24.0 (1.7) | 0.070 (0.030) | 0.333 (0.007) | 0.166 (0.044) | 0.608 (0.034) |
| Triton, deep, chain, sprouts (n 8) | 0.600 (0.016) | 28.2 (1.9) | 0.043 (0.026) | 0.338 (0.005) | 0.107 (0.032) | 0.572 (0.040) |
| PLEX Elite, deep, real, AROMA (n 109) | 0.260 (0.034; n 100) | 17.0 (1.8; n 100) | 0.060 (0.030; n 100) | 0.362 (0.015; n 100) | 0.056 (0.040; n 100) | 0.509 (0.035; n 100) |
| PLEX Elite, deep, chain, lobules (n 8) | 0.373 (0.019) | 12.1 (3.6) | 0.237 (0.224) | 0.281 (0.006) | 0.382 (0.137) | 0.631 (0.042) |
| PLEX Elite, deep, chain, sprouts (n 8) | 0.348 (0.024) | 12.3 (4.7) | 0.124 (0.134) | 0.297 (0.005) | 0.268 (0.120) | 0.572 (0.022) |
| AngioVue, deep, real, ROSE-1 (n 30) | 0.423 (0.038) | 28.4 (1.8) | 0.039 (0.026) | 0.350 (0.009) | 0.042 (0.012) | 0.616 (0.075) |
| AngioVue, deep, chain, lobules (n 8) | 0.531 (0.011) | 23.8 (1.7) | 0.069 (0.057) | 0.339 (0.007) | 0.372 (0.040) | 0.601 (0.057) |
| AngioVue, deep, chain, sprouts (n 8) | 0.528 (0.011) | 27.8 (1.9) | 0.057 (0.016) | 0.345 (0.004) | 0.264 (0.043) | 0.573 (0.041) |
| AngioVue regions, real, Giarratano 1 to 30 (n 24) | 0.411 (0.025) | 22.7 (2.9) | 0.325 (0.109) | 0.351 (0.015) | 0.051 (0.033) | 0.459 (0.070) |
| AngioVue regions, real, ROSE-1 (n 111) | 0.331 (0.045; n 108) | 19.6 (2.7; n 108) | 0.354 (0.116; n 108) | 0.356 (0.026; n 108) | 0.053 (0.047; n 108) | 0.429 (0.083; n 108) |
| AngioVue regions, chain, lobules (n 32) | 0.416 (0.028) | 20.2 (1.9) | 0.542 (0.141) | 0.350 (0.015) | 0.248 (0.083) | 0.491 (0.063) |
| AngioVue regions, chain, sprouts (n 32) | 0.419 (0.027) | 25.3 (2.6) | 0.470 (0.101) | 0.369 (0.015) | 0.200 (0.102) | 0.540 (0.073) |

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

| set | length of line at 0.2 W (mm/mm2) | 0.3 W | 0.4 W | 0.5 W | cut that leaves 15 mm/mm2 (W) | cut that leaves 10 mm/mm2 (W) |
|---|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 23.1 (1.1) | 17.5 (1.5) | 11.4 (1.6) | 6.5 (1.3) | 0.341 (0.025) | 0.427 (0.028) |
| Triton, superficial, real, Cardiff (n 88) | 25.5 (1.6) | 22.8 (1.7) | 18.6 (1.7) | 14.1 (1.7) | 0.478 (0.039; n 87) | 0.593 (0.042) |
| Triton, superficial, chain, lobules (n 8) | 23.6 (0.8) | 22.7 (0.8) | 18.4 (1.0) | 13.1 (0.8) | 0.463 (0.017) | 0.570 (0.013) |
| Triton, superficial, chain, sprouts (n 8) | 25.1 (0.9) | 23.8 (1.1) | 19.0 (1.1) | 13.5 (0.8) | 0.472 (0.017) | 0.575 (0.013) |
| Triton, superficial, chain, units (n 2) | 22.2 (0.2) | 19.9 (1.4) | 15.3 (2.2) | 10.9 (2.2) | 0.408 (0.046) | 0.524 (0.059) |
| PLEX Elite, superficial, real, AROMA (n 109) | 19.7 (1.3) | 15.1 (1.3) | 10.3 (1.2) | 6.4 (0.8) | 0.302 (0.026; n 108) | 0.407 (0.028) |
| PLEX Elite, superficial, chain, lobules (n 8) | 23.9 (0.4) | 19.6 (0.5) | 14.0 (0.5) | 9.0 (0.3) | 0.382 (0.009) | 0.478 (0.006) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 25.4 (0.4) | 20.7 (0.6) | 14.4 (0.5) | 9.0 (0.2) | 0.391 (0.008) | 0.480 (0.006) |
| PLEX Elite, superficial, chain, units (n 2) | 22.8 (0.9) | 18.2 (1.7) | 12.9 (1.6) | 8.4 (1.3) | 0.360 (0.031) | 0.461 (0.033) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 21.3 (1.7) | 16.4 (2.1) | 11.6 (1.9) | 7.6 (1.3) | 0.326 (0.042) | 0.437 (0.046) |
| AngioVue, superficial, chain, lobules (n 8) | 23.4 (0.9) | 21.5 (1.0) | 15.6 (1.0) | 9.7 (0.6) | 0.411 (0.016) | 0.495 (0.014) |
| AngioVue, superficial, chain, sprouts (n 8) | 25.0 (0.8) | 22.5 (1.1) | 15.9 (1.1) | 9.6 (0.6) | 0.414 (0.015) | 0.492 (0.012) |
| AngioVue, superficial, chain, units (n 2) | 22.0 (0.2) | 18.4 (1.6) | 13.0 (2.2) | 8.6 (1.9) | 0.364 (0.039) | 0.466 (0.047) |
| AngioVue regions, real, Giarratano 1 to 30 (n 24) | 24.2 (1.4) | 20.8 (1.5) | 15.6 (1.1) | 10.6 (0.8) | 0.411 (0.025) | 0.513 (0.021) |
| AngioVue regions, real, ROSE-1 (n 111) | 20.7 (2.1) | 16.4 (2.3) | 11.8 (2.1) | 7.9 (1.5) | 0.331 (0.045; n 108) | 0.438 (0.052) |
| AngioVue regions, chain, lobules (n 32) | 23.1 (1.2) | 21.5 (1.5) | 15.9 (1.8) | 10.2 (1.4) | 0.416 (0.028) | 0.506 (0.029) |
| AngioVue regions, chain, sprouts (n 32) | 24.5 (1.3) | 22.6 (1.8) | 16.2 (2.0) | 10.1 (1.4) | 0.419 (0.027) | 0.503 (0.028) |
| AngioVue regions, chain, units (n 8) | 21.9 (1.4) | 18.9 (1.9) | 14.2 (1.5) | 9.9 (0.9) | 0.386 (0.036) | 0.497 (0.027) |
| Triton, deep, real, OCTAGON (n 36) | 26.1 (1.2) | 22.6 (2.0) | 17.7 (2.1) | 13.2 (1.9) | 0.458 (0.041) | 0.575 (0.038) |
| Triton, deep, chain, lobules (n 8) | 25.5 (0.9) | 25.3 (0.9) | 23.9 (0.9) | 19.8 (0.9) | 0.589 (0.017) | 0.688 (0.011) |
| Triton, deep, chain, sprouts (n 8) | 27.3 (0.8) | 27.1 (0.8) | 25.2 (0.8) | 20.7 (0.9) | 0.600 (0.016) | 0.697 (0.009) |
| Triton, deep, chain, units (n 2) | 25.0 (0.3) | 24.4 (0.2) | 22.0 (0.7) | 17.6 (1.4) | 0.554 (0.030) | 0.661 (0.034) |
| PLEX Elite, deep, real, AROMA (n 109) | 17.1 (1.6) | 13.3 (1.5) | 10.1 (1.3) | 7.2 (1.0) | 0.260 (0.034; n 100) | 0.402 (0.041) |
| PLEX Elite, deep, chain, lobules (n 8) | 19.5 (1.5) | 17.9 (1.2) | 13.7 (0.6) | 9.1 (0.3) | 0.373 (0.019) | 0.481 (0.009) |
| PLEX Elite, deep, chain, sprouts (n 8) | 18.7 (1.8) | 16.8 (1.3) | 12.7 (0.7) | 8.1 (0.5) | 0.348 (0.024) | 0.457 (0.013) |
| PLEX Elite, deep, chain, units (n 2) | 17.2 (0.1) | 15.4 (0.1) | 11.8 (0.0) | 8.2 (0.3) | 0.312 (0.004) | 0.448 (0.003) |
| AngioVue, deep, real, ROSE-1 (n 30) | 24.4 (0.9) | 20.4 (1.6) | 16.1 (1.8) | 11.6 (1.7) | 0.423 (0.038) | 0.540 (0.041) |
| AngioVue, deep, chain, lobules (n 8) | 25.9 (0.9) | 25.5 (0.9) | 22.8 (0.8) | 16.9 (0.7) | 0.531 (0.011) | 0.613 (0.011) |
| AngioVue, deep, chain, sprouts (n 8) | 27.6 (0.9) | 27.1 (0.9) | 23.5 (1.0) | 16.9 (0.8) | 0.528 (0.011) | 0.603 (0.010) |
| AngioVue, deep, chain, units (n 2) | 25.2 (0.2) | 24.5 (0.0) | 21.1 (0.3) | 15.4 (0.4) | 0.508 (0.006) | 0.597 (0.002) |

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

| set | length in links | in spurs | in islands | largest piece (at 15 mm/mm2) | brightness in a gap over the runs beside it | mean gap (um) | free ends with line ahead within 30 um | the same sideways |
|---|---|---|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 0.311 (0.029) | 0.334 (0.026) | 0.355 (0.039) | 0.096 (0.045) | 0.657 (0.013) | 23.9 (0.8) | 0.304 (0.016) | 0.089 (0.007) |
| Triton, superficial, real, Cardiff (n 88) | 0.257 (0.044; n 41) | 0.363 (0.024; n 41) | 0.391 (0.045; n 41) | 0.060 (0.025; n 87) | 0.650 (0.015; n 41) | 23.0 (0.8; n 41) | 0.310 (0.017; n 41) | 0.091 (0.008; n 41) |
| Triton, superficial, chain, lobules (n 8) | 0.391 (0.028; n 7) | 0.337 (0.015; n 7) | 0.272 (0.020; n 7) | 0.135 (0.030) | 0.687 (0.005; n 7) | 25.0 (0.7; n 7) | 0.322 (0.013; n 7) | 0.080 (0.006; n 7) |
| Triton, superficial, chain, sprouts (n 8) | 0.379 (0.029; n 7) | 0.330 (0.023; n 7) | 0.299 (0.013; n 7) | 0.121 (0.021) | 0.693 (0.007; n 7) | 24.6 (0.8; n 7) | 0.303 (0.014; n 7) | 0.095 (0.007; n 7) |
| PLEX Elite, superficial, real, AROMA (n 109) | 0.301 (0.030; n 80) | 0.344 (0.022; n 80) | 0.349 (0.033; n 80) | 0.116 (0.052; n 108) | 0.578 (0.016; n 80) | 24.3 (0.6; n 80) | 0.205 (0.014; n 80) | 0.055 (0.005; n 80) |
| PLEX Elite, superficial, chain, lobules (n 8) | 0.372 (0.029) | 0.364 (0.015) | 0.251 (0.019) | 0.193 (0.040) | 0.648 (0.010) | 26.3 (0.9) | 0.208 (0.015) | 0.056 (0.005) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 0.352 (0.034) | 0.361 (0.021) | 0.289 (0.018) | 0.134 (0.028) | 0.657 (0.007) | 26.2 (0.6) | 0.210 (0.009) | 0.062 (0.005) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 0.312 (0.026; n 25) | 0.368 (0.022; n 25) | 0.323 (0.031; n 25) | 0.110 (0.042) | 0.612 (0.010; n 25) | 24.0 (0.7; n 25) | 0.241 (0.017; n 25) | 0.059 (0.006; n 25) |
| AngioVue, superficial, chain, lobules (n 8) | 0.423 (0.022) | 0.334 (0.022) | 0.252 (0.011) | 0.192 (0.069) | 0.711 (0.004) | 25.4 (1.0) | 0.253 (0.011) | 0.061 (0.005) |
| AngioVue, superficial, chain, sprouts (n 8) | 0.420 (0.038) | 0.321 (0.028) | 0.264 (0.014) | 0.160 (0.027) | 0.712 (0.007) | 26.7 (0.7) | 0.244 (0.008) | 0.069 (0.003) |
| AngioVue regions, real, Giarratano 1 to 30 (n 24) | 0.282 (0.068) | 0.356 (0.053) | 0.350 (0.056) | 0.325 (0.109) | 0.646 (0.030) | 24.3 (1.4) | 0.231 (0.020) | 0.060 (0.008) |
| AngioVue regions, real, ROSE-1 (n 111) | 0.320 (0.054; n 89) | 0.360 (0.044; n 89) | 0.321 (0.050; n 89) | 0.354 (0.116; n 108) | 0.611 (0.025; n 89) | 24.2 (1.7; n 89) | 0.240 (0.030; n 89) | 0.055 (0.011; n 89) |
| AngioVue regions, chain, lobules (n 32) | 0.412 (0.066) | 0.325 (0.045) | 0.257 (0.039) | 0.542 (0.141) | 0.708 (0.012) | 25.7 (1.7) | 0.259 (0.026) | 0.058 (0.011) |
| AngioVue regions, chain, sprouts (n 32) | 0.395 (0.079) | 0.332 (0.053) | 0.278 (0.043) | 0.470 (0.101) | 0.707 (0.011) | 26.0 (1.6) | 0.241 (0.026) | 0.072 (0.013) |

The real line set holds less of its length between two forks and more in pieces with two free ends (links
0.26 to 0.32 against 0.35 to 0.42; islands 0.32 to 0.39 against 0.25 to 0.30), its largest piece is
smaller, and a gap is darker against the runs beside it (0.58 to 0.66 of their brightness against 0.65 to
0.71). The number of breaks is the same; in the chain's pictures they are shallower, and more of the net
stays in one piece around them.

**Beading.** The brightness along a line, less its running mean over 9 px:

| set | SD from pixel to pixel over the mean | autocorrelation at 1 px (white 0.10; beads of 35 um 0.73) | at 2 px (white -0.24; beads of 35 um 0.12) |
|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 0.181 (0.008) | 0.317 (0.018) | -0.198 (0.016) |
| Triton, superficial, real, Cardiff (n 88) | 0.177 (0.020) | 0.307 (0.025) | -0.202 (0.016) |
| Triton, superficial, chain, lobules (n 8) | 0.159 (0.003) | 0.319 (0.008) | -0.214 (0.013) |
| Triton, superficial, chain, sprouts (n 8) | 0.159 (0.003) | 0.302 (0.009) | -0.219 (0.011) |
| PLEX Elite, superficial, real, AROMA (n 109) | 0.204 (0.011) | 0.406 (0.017) | -0.206 (0.016) |
| PLEX Elite, superficial, chain, lobules (n 8) | 0.200 (0.005) | 0.346 (0.011) | -0.200 (0.009) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 0.203 (0.006) | 0.336 (0.011) | -0.207 (0.013) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 0.197 (0.011) | 0.337 (0.019) | -0.214 (0.020) |
| AngioVue, superficial, chain, lobules (n 8) | 0.156 (0.003) | 0.283 (0.017) | -0.203 (0.013) |
| AngioVue, superficial, chain, sprouts (n 8) | 0.159 (0.004) | 0.274 (0.012) | -0.200 (0.011) |
| Triton, deep, real, OCTAGON (n 36) | 0.210 (0.015) | 0.281 (0.019) | -0.209 (0.013) |
| Triton, deep, chain, lobules (n 8) | 0.153 (0.004) | 0.319 (0.012) | -0.206 (0.013) |
| Triton, deep, chain, sprouts (n 8) | 0.154 (0.004) | 0.306 (0.011) | -0.218 (0.008) |
| PLEX Elite, deep, real, AROMA (n 109) | 0.327 (0.020) | 0.428 (0.019) | -0.213 (0.017) |
| PLEX Elite, deep, chain, lobules (n 8) | 0.242 (0.007) | 0.338 (0.008) | -0.224 (0.008) |
| PLEX Elite, deep, chain, sprouts (n 8) | 0.246 (0.007) | 0.346 (0.008) | -0.209 (0.019) |
| AngioVue, deep, real, ROSE-1 (n 30) | 0.251 (0.017) | 0.277 (0.022) | -0.227 (0.013) |
| AngioVue, deep, chain, lobules (n 8) | 0.171 (0.003) | 0.292 (0.017) | -0.201 (0.012) |
| AngioVue, deep, chain, sprouts (n 8) | 0.171 (0.003) | 0.281 (0.009) | -0.219 (0.013) |
| AngioVue regions, real, Giarratano 1 to 30 (n 24) | 0.188 (0.019) | 0.332 (0.036) | -0.227 (0.040) |
| AngioVue regions, real, ROSE-1 (n 111) | 0.194 (0.019) | 0.347 (0.037) | -0.205 (0.035) |
| AngioVue regions, chain, lobules (n 32) | 0.156 (0.009) | 0.295 (0.026) | -0.197 (0.030) |
| AngioVue regions, chain, sprouts (n 32) | 0.158 (0.010) | 0.278 (0.032) | -0.186 (0.031) |

The chain's beading has the real length along the line (no correlation is left at two pixels in either;
at one pixel it is within 0.06 of the real one on every device). It is weaker than the real one by 0 to 20
% in the superficial slab and by 26 to 32 % in the deep slab.

**Where the spread of the brightness lies: between lines, slowly along a line, or from pixel to pixel.** The
strands of 15 px (about 140 um) and more with a mean of at least 0.3 W; they hold 13 mm/mm2 in real and
rendered Triton pictures alike.

| set | mean brightness of the lines (W) | SD between lines (W) | SD along a line, slow (W) | SD from pixel to pixel (W) | strand means: 10th percentile | median | 90th percentile |
|---|---|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 0.479 (0.021) | 0.127 (0.011) | 0.000 (0.009) | 0.089 (0.006) | 0.336 (0.026) | 0.441 (0.026) | 0.684 (0.050) |
| Triton, superficial, real, Cardiff (n 88) | 0.616 (0.037) | 0.117 (0.011) | 0.000 (0.004) | 0.110 (0.017) | 0.477 (0.038) | 0.607 (0.041) | 0.784 (0.041) |
| Triton, superficial, chain, lobules (n 8) | 0.621 (0.005) | 0.122 (0.007) | 0.000 (0.000) | 0.100 (0.001) | 0.479 (0.010) | 0.600 (0.011) | 0.808 (0.015) |
| Triton, superficial, chain, sprouts (n 8) | 0.621 (0.006) | 0.131 (0.006) | 0.000 (0.000) | 0.101 (0.001) | 0.473 (0.012) | 0.595 (0.011) | 0.826 (0.013) |
| PLEX Elite, superficial, real, AROMA (n 109) | 0.508 (0.015) | 0.162 (0.011) | 0.000 (0.000) | 0.104 (0.005) | 0.328 (0.028) | 0.442 (0.024) | 0.780 (0.041) |
| PLEX Elite, superficial, chain, lobules (n 8) | 0.542 (0.005) | 0.120 (0.007) | 0.000 (0.000) | 0.109 (0.003) | 0.399 (0.013) | 0.515 (0.004) | 0.723 (0.019) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 0.533 (0.006) | 0.120 (0.005) | 0.000 (0.000) | 0.109 (0.003) | 0.396 (0.009) | 0.507 (0.011) | 0.722 (0.019) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 0.520 (0.023) | 0.151 (0.010) | 0.000 (0.007) | 0.104 (0.005) | 0.347 (0.043) | 0.467 (0.041) | 0.766 (0.038) |
| AngioVue, superficial, chain, lobules (n 8) | 0.555 (0.006) | 0.129 (0.007) | 0.000 (0.017) | 0.087 (0.002) | 0.418 (0.011) | 0.519 (0.008) | 0.752 (0.023) |
| AngioVue, superficial, chain, sprouts (n 8) | 0.550 (0.008) | 0.134 (0.010) | 0.027 (0.017) | 0.088 (0.002) | 0.408 (0.015) | 0.519 (0.010) | 0.754 (0.023) |
| Triton, deep, real, OCTAGON (n 36) | 0.597 (0.029) | 0.104 (0.010) | 0.000 (0.000) | 0.124 (0.004) | 0.453 (0.045) | 0.598 (0.033) | 0.722 (0.023) |
| Triton, deep, chain, lobules (n 8) | 0.710 (0.009) | 0.068 (0.002) | 0.000 (0.000) | 0.109 (0.002) | 0.618 (0.012) | 0.715 (0.010) | 0.792 (0.012) |
| Triton, deep, chain, sprouts (n 8) | 0.705 (0.009) | 0.071 (0.003) | 0.000 (0.000) | 0.109 (0.002) | 0.612 (0.012) | 0.705 (0.010) | 0.792 (0.007) |
| PLEX Elite, deep, real, AROMA (n 109) | 0.513 (0.016) | 0.110 (0.009) | 0.000 (0.000) | 0.169 (0.007) | 0.294 (0.054) | 0.491 (0.033) | 0.650 (0.022) |
| PLEX Elite, deep, chain, lobules (n 8) | 0.573 (0.007) | 0.072 (0.003) | 0.000 (0.000) | 0.139 (0.002) | 0.480 (0.010) | 0.578 (0.010) | 0.665 (0.005) |
| PLEX Elite, deep, chain, sprouts (n 8) | 0.556 (0.008) | 0.083 (0.006) | 0.000 (0.000) | 0.137 (0.003) | 0.453 (0.009) | 0.548 (0.006) | 0.658 (0.013) |
| AngioVue, deep, real, ROSE-1 (n 30) | 0.561 (0.030) | 0.101 (0.011) | 0.000 (0.000) | 0.142 (0.006) | 0.447 (0.038) | 0.554 (0.034) | 0.689 (0.029) |
| AngioVue, deep, chain, lobules (n 8) | 0.643 (0.005) | 0.066 (0.003) | 0.000 (0.000) | 0.110 (0.001) | 0.559 (0.006) | 0.642 (0.007) | 0.724 (0.007) |
| AngioVue, deep, chain, sprouts (n 8) | 0.627 (0.004) | 0.073 (0.004) | 0.000 (0.000) | 0.107 (0.002) | 0.537 (0.009) | 0.621 (0.004) | 0.719 (0.009) |
| AngioVue regions, real, Giarratano 1 to 30 (n 24) | 0.575 (0.018) | 0.140 (0.017) | 0.000 (0.011) | 0.109 (0.008) | 0.416 (0.026) | 0.530 (0.025) | 0.804 (0.068) |
| AngioVue regions, real, ROSE-1 (n 111) | 0.544 (0.028) | 0.159 (0.021) | 0.000 (0.021) | 0.105 (0.008) | 0.347 (0.055) | 0.481 (0.053) | 0.795 (0.066) |
| AngioVue regions, chain, lobules (n 32) | 0.578 (0.017) | 0.143 (0.015) | 0.000 (0.020) | 0.091 (0.005) | 0.426 (0.022) | 0.547 (0.028) | 0.806 (0.044) |
| AngioVue regions, chain, sprouts (n 32) | 0.571 (0.020) | 0.142 (0.017) | 0.035 (0.025) | 0.091 (0.006) | 0.415 (0.030) | 0.538 (0.035) | 0.799 (0.046) |

- **Along a line there is beading and nothing slower.** The SD of the running mean about the mean of the
  strand is no larger than what the beading leaks into it, in every real set and in the chain's pictures.
  A real capillary that can be followed for 140 um is as bright at one end as at the other.
- **Between lines the superficial slabs are alike or the real ones a little wider.** The SD of the strand
  means is 0.12 to 0.13 W in the chain's pictures and 0.117 and 0.127 W on the real Triton, 0.140 W in the
  Giarratano regions, 0.151 W in ROSE-1 and 0.162 W in AROMA. Where the real spread is wider it is wider
  at the top: the 90th percentile of the strand means stands 1.55 to 1.76 times above their median in
  OCTAGON, ROSE-1 and AROMA, 1.35 to 1.45 times in the chain's pictures (Cardiff 1.29, Giarratano 1.52). The
  lower end is the same (10th percentile over median 0.74 to 0.79 against 0.77 to 0.81). So the three "open"
  sets have their capillaries further below their arterioles and venules than the chain has; they do not
  have a tail of lines that are dim as wholes.
- **In the deep slab the real lines differ more from each other.** SD between lines 0.10 to 0.11 W against
  0.07 to 0.08 W, and here the lower end is longer (10th percentile over median 0.60 to 0.81 against 0.83
  to 0.87): the chain draws its deep lines at one brightness, the real deep slab has lines that are dimmer
  as wholes.

What this measure cannot see: a line too dim or too broken to be followed for 140 um is in no strand.

## 5. One tracer for both sides, and how far it is from the hand

The tracer is the line set at 0.25 W (`code/tracer.py`); the cut was searched on regions 1 to 21 by the
agreement of its centre lines with those of the hand tracing, and the choice is flat between 0.2 and 0.275
W. The harness's tuned vesselness filter (Dice 0.861; my copy 0.8614) is beside it, thinned.

| 24 regions beside the fovea | hand tracing | tracer (crests at 0.25 W) | harness filter, thinned |
|---|---|---|---|
| length of line (mm/mm2) | 28.4 (27.6 to 29.8) | 22.8 (22.4 to 23.5) | 31.8 (29.5 to 32.7) |
| free ends per mm | 1.17 (0.85 to 1.44) | 5.95 (5.12 to 6.73) | 1.90 (1.44 to 2.26) |
| length in links | 0.917 (0.897 to 0.941) | 0.733 (0.699 to 0.757) | 0.875 (0.840 to 0.908) |
| length in spurs | 0.083 (0.059 to 0.103) | 0.240 (0.209 to 0.261) | 0.125 (0.092 to 0.152) |
| length in islands | 0.000 (0.000 to 0.000) | 0.032 (0.025 to 0.046) | 0.000 (0.000 to 0.004) |
| largest piece, share of the length | 0.994 (0.984 to 0.997) | 0.915 (0.888 to 0.937) | 0.986 (0.980 to 0.998) |
| fork pixels per mm | 14.07 (13.15 to 15.04) | 8.55 (8.07 to 9.00) | 16.52 (14.85 to 17.81) |
| cells per mm2 (redrawn 2 px wide) | 150 (134 to 162) | 63 (56 to 70) | 178 (147 to 191) |
| median area of a cell (um2) | 1120 (974 to 1363) | 2556 (2191 to 2922) | 876 (779 to 986) |
| share of the ground inside cells | 0.724 (0.686 to 0.744) | 0.567 (0.530 to 0.602) | 0.707 (0.679 to 0.740) |
| stroke of the drawing (um) | 19.8 (19.2 to 20.3) | 2 px by rule | 19.1 (18.8 to 19.7) |
| centre lines against the hand's within 1 px: precision, recall | | 0.944 (0.938 to 0.953), 0.864 (0.849 to 0.867) | 0.914 (0.902 to 0.932), 0.953 (0.942 to 0.962) |
| centre lines against the hand's within 2 px: precision, recall | | 0.980 (0.974 to 0.984), 0.954 (0.948 to 0.960) | 0.969 (0.960 to 0.974), 0.981 (0.979 to 0.987) |

| how the two differ | median (quartiles) |
|---|---|
| share of the hand's length with no tracer line within 15 um | 0.083 (0.077 to 0.092) |
| of that, in pieces under 40 um | 0.797 (0.729 to 0.831) |
| median length of such a piece (um) | 20 (10 to 20) |
| brightness of the picture under those strokes (W) | 0.470 (0.460 to 0.486) |
| brightness under the strokes that the tracer has too (W) | 0.628 (0.613 to 0.634) |
| brightness where neither draws a line (W) | 0.101 (0.090 to 0.107) |
| share of the tracer's length that the hand does not have | 0.034 (0.029 to 0.041) |
| brightness on those tracer lines (W) | 0.354 (0.339 to 0.368) |

| the same 24 regions traced at | 0.2 W | 0.25 W | 0.3 W | 0.35 W | 0.4 W | 0.5 W | hand tracing |
|---|---|---|---|---|---|---|---|
| length of line (mm/mm2) | 24.2 | 22.8 | 20.8 | 18.4 | 15.6 | 10.6 | 28.4 |
| free ends per mm | 4.2 | 6.0 | 9.1 | 14.7 | 20.7 | 36.0 | 1.2 |
| length in links | 0.80 | 0.73 | 0.63 | 0.47 | 0.34 | 0.21 | 0.92 |
| share of the picture inside cells | 0.341 | 0.317 | 0.247 | 0.110 | 0.016 | 0.000 | 0.363 |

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

| set | traced length (mm/mm2) | free ends per mm | links / spurs / islands | largest piece | fork pixels per mm | length in links under 60 um | cells per mm2 | ground inside cells |
|---|---|---|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 20.5 (1.3) | 10.39 (2.15) | 0.59 / 0.32 / 0.09 | 0.871 (0.154) | 7.39 (0.73) | 0.238 (0.039) | 43 (11) | 0.748 (0.149) |
| Triton, superficial, real, Cardiff (n 88) | 24.4 (1.7) | 5.45 (3.61) | 0.78 / 0.20 / 0.02 | 0.974 (0.095) | 9.83 (1.13) | 0.399 (0.066) | 82 (15) | 0.845 (0.094) |
| Triton, superficial, chain, lobules (n 8) | 23.5 (0.8) | 2.28 (0.20) | 0.87 / 0.12 / 0.01 | 0.993 (0.005) | 9.74 (0.53) | 0.419 (0.030) | 91 (7) | 0.868 (0.021) |
| Triton, superficial, chain, sprouts (n 8) | 24.8 (0.9) | 2.97 (0.35) | 0.83 / 0.15 / 0.01 | 0.987 (0.003) | 10.08 (0.63) | 0.434 (0.048) | 100 (11) | 0.867 (0.023) |
| Triton, superficial, chain, units (n 2) | 21.4 (0.7) | 4.14 (1.41) | 0.78 / 0.19 / 0.02 | 0.982 (0.011) | 9.00 (0.42) | 0.376 (0.020) | 68 (12) | 0.843 (0.028) |
| PLEX Elite, superficial, real, AROMA (n 109) | 17.5 (1.3) | 13.79 (2.96) | 0.44 / 0.39 / 0.16 | 0.548 (0.224) | 5.11 (0.83) | 0.105 (0.030) | 15 (7) | 0.516 (0.217) |
| PLEX Elite, superficial, chain, lobules (n 8) | 22.1 (0.5) | 6.08 (0.48) | 0.75 / 0.22 / 0.03 | 0.970 (0.006) | 9.16 (0.35) | 0.309 (0.021) | 75 (5) | 0.843 (0.020) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 23.5 (0.5) | 5.56 (0.62) | 0.77 / 0.21 / 0.03 | 0.976 (0.007) | 9.61 (0.31) | 0.334 (0.020) | 85 (6) | 0.851 (0.022) |
| PLEX Elite, superficial, chain, units (n 2) | 20.8 (1.4) | 7.05 (2.06) | 0.72 / 0.24 / 0.04 | 0.952 (0.030) | 8.71 (0.71) | 0.290 (0.032) | 54 (14) | 0.792 (0.054) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 18.9 (2.0) | 10.09 (4.35) | 0.53 / 0.36 / 0.11 | 0.842 (0.267) | 6.00 (1.07) | 0.189 (0.049) | 26 (11) | 0.659 (0.239) |
| AngioVue, superficial, chain, lobules (n 8) | 23.0 (0.9) | 2.37 (0.25) | 0.85 / 0.14 / 0.01 | 0.991 (0.003) | 9.32 (0.57) | 0.418 (0.037) | 92 (8) | 0.858 (0.017) |
| AngioVue, superficial, chain, sprouts (n 8) | 24.4 (0.9) | 3.37 (0.54) | 0.82 / 0.16 / 0.02 | 0.984 (0.006) | 9.75 (0.65) | 0.423 (0.045) | 101 (7) | 0.852 (0.021) |
| AngioVue, superficial, chain, units (n 2) | 20.8 (0.9) | 4.68 (1.82) | 0.77 / 0.21 / 0.03 | 0.967 (0.018) | 8.50 (0.80) | 0.354 (0.048) | 68 (15) | 0.838 (0.026) |
| Triton, deep, real, OCTAGON (n 36) | 24.7 (1.7) | 6.07 (2.44) | 0.77 / 0.20 / 0.02 | 0.968 (0.104) | 10.04 (0.92) | 0.402 (0.064) | 87 (19) | 0.845 (0.126) |
| Triton, deep, chain, lobules (n 8) | 25.4 (0.9) | 1.71 (0.20) | 0.91 / 0.08 / 0.00 | 0.997 (0.001) | 11.48 (0.40) | 0.554 (0.034) | 125 (9) | 0.916 (0.011) |
| Triton, deep, chain, sprouts (n 8) | 27.3 (0.8) | 1.61 (0.11) | 0.92 / 0.08 / 0.00 | 0.997 (0.001) | 12.30 (0.31) | 0.595 (0.033) | 140 (9) | 0.920 (0.008) |
| Triton, deep, chain, units (n 2) | 24.8 (0.1) | 1.88 (0.22) | 0.91 / 0.09 / 0.01 | 0.996 (0.000) | 11.48 (0.04) | 0.552 (0.010) | 117 (2) | 0.904 (0.017) |
| PLEX Elite, deep, real, AROMA (n 109) | 15.1 (1.6) | 16.10 (3.13) | 0.27 / 0.46 / 0.26 | 0.075 (0.061) | 4.09 (0.79) | 0.066 (0.026) | 8 (5) | 0.042 (0.049) |
| PLEX Elite, deep, chain, lobules (n 8) | 19.1 (1.4) | 1.71 (0.35) | 0.89 / 0.11 / 0.01 | 0.994 (0.003) | 8.24 (0.45) | 0.250 (0.026) | 64 (7) | 0.853 (0.018) |
| PLEX Elite, deep, chain, sprouts (n 8) | 18.1 (1.6) | 3.12 (0.57) | 0.76 / 0.21 / 0.02 | 0.979 (0.010) | 6.97 (0.44) | 0.186 (0.023) | 48 (8) | 0.814 (0.033) |
| PLEX Elite, deep, chain, units (n 2) | 16.5 (0.1) | 3.28 (0.22) | 0.81 / 0.17 / 0.02 | 0.976 (0.018) | 7.27 (0.14) | 0.192 (0.015) | 39 (3) | 0.778 (0.045) |
| AngioVue, deep, real, ROSE-1 (n 30) | 22.4 (1.3) | 8.50 (1.68) | 0.64 / 0.31 / 0.05 | 0.856 (0.132) | 8.54 (0.80) | 0.311 (0.055) | 61 (15) | 0.695 (0.125) |
| AngioVue, deep, chain, lobules (n 8) | 25.8 (0.9) | 1.29 (0.09) | 0.93 / 0.07 / 0.00 | 0.998 (0.001) | 11.99 (0.45) | 0.619 (0.031) | 132 (8) | 0.899 (0.009) |
| AngioVue, deep, chain, sprouts (n 8) | 27.5 (0.9) | 1.25 (0.10) | 0.92 / 0.07 / 0.00 | 0.998 (0.001) | 12.40 (0.45) | 0.634 (0.028) | 145 (9) | 0.902 (0.007) |
| AngioVue, deep, chain, units (n 2) | 25.0 (0.2) | 1.57 (0.13) | 0.92 / 0.08 / 0.00 | 0.998 (0.002) | 11.93 (0.11) | 0.599 (0.004) | 123 (3) | 0.888 (0.013) |
| AngioVue regions, real, Giarratano 1 to 30 (n 24) | 22.8 (1.6) | 5.95 (1.24) | 0.73 / 0.24 / 0.03 | 0.915 (0.077) | 8.55 (1.04) | 0.368 (0.062) | 63 (15) | 0.567 (0.094) |
| AngioVue regions, real, ROSE-1 (n 111) | 18.7 (2.3) | 9.77 (4.39) | 0.53 / 0.36 / 0.11 | 0.689 (0.190) | 5.65 (1.21) | 0.169 (0.065) | 22 (13) | 0.258 (0.158) |
| AngioVue regions, chain, lobules (n 32) | 22.8 (1.3) | 2.11 (0.60) | 0.86 / 0.13 / 0.01 | 0.975 (0.016) | 8.94 (0.85) | 0.411 (0.052) | 81 (16) | 0.650 (0.071) |
| AngioVue regions, chain, sprouts (n 32) | 24.2 (1.5) | 3.37 (0.94) | 0.80 / 0.17 / 0.02 | 0.959 (0.037) | 9.19 (1.00) | 0.402 (0.067) | 89 (19) | 0.642 (0.083) |
| AngioVue regions, chain, units (n 8) | 21.0 (1.7) | 3.68 (1.55) | 0.79 / 0.18 / 0.02 | 0.959 (0.095) | 8.37 (1.24) | 0.341 (0.082) | 60 (18) | 0.515 (0.119) |

The chain's pictures are closer to the hand tracing than the real pictures are: at the tracer's cut a real
scan has 5.5 to 14 free ends per mm and 44 to 78 % of its length in links, the chain's 2.1 to 6.1 and 75 to
87 %; the hand has 1.2 and 92 %. A simulated network made to have the hand's 1.46 free ends per mm, drawn
through the chain, would be a third thing again.

## 6. The bed and the floor

| set | next line across (um) | closed cell at 0.3 W (um) | alignment between strands | floor level (W) | grain (W) | black pixels | specks per mm2 at 0.4 W | free ends with a line of the other slab ahead within 30 um | sideways |
|---|---|---|---|---|---|---|---|---|---|
| Triton, superficial, real, OCTAGON (n 36) | 58.7 (2.3) | 41.0 (3.4) | 0.094 (0.128) | 0.178 (0.014) | 0.055 (0.003) | 0.011 (0.004) | 138 (22) | 0.576 (0.030) | 0.515 (0.029) |
| Triton, superficial, real, Cardiff (n 88) | 54.1 (2.2) | 38.1 (2.1) | 0.133 (0.092) | 0.227 (0.038) | 0.070 (0.010) | 0.010 (0.061) | 65 (25) | - | - |
| Triton, superficial, chain, lobules (n 8) | 56.2 (1.3) | 46.7 (3.3) | -0.051 (0.095) | 0.139 (0.026) | 0.030 (0.003) | 0.050 (0.007) | 25 (5) | 0.580 (0.032) | 0.577 (0.014) |
| Triton, superficial, chain, sprouts (n 8) | 50.2 (1.5) | 39.6 (2.7) | 0.055 (0.127) | 0.204 (0.027) | 0.042 (0.006) | 0.029 (0.006) | 31 (7) | 0.610 (0.019) | 0.591 (0.017) |
| Triton, superficial, chain, units (n 2) | 59.3 (0.0) | 49.0 (4.0) | -0.032 (0.114) | 0.109 (0.015) | 0.024 (0.000) | 0.061 (0.005) | 50 (23) | 0.560 (0.004) | 0.555 (0.019) |
| PLEX Elite, superficial, real, AROMA (n 109) | 66.1 (3.0) | 39.9 (7.6) | -0.067 (0.130) | 0.072 (0.016) | 0.021 (0.010) | 0.213 (0.029) | 92 (13) | 0.355 (0.036) | 0.337 (0.038) |
| PLEX Elite, superficial, chain, lobules (n 8) | 59.3 (1.2) | 43.7 (1.7) | -0.162 (0.048) | 0.140 (0.017) | 0.028 (0.008) | 0.176 (0.016) | 81 (4) | 0.404 (0.031) | 0.407 (0.028) |
| PLEX Elite, superficial, chain, sprouts (n 8) | 57.0 (1.7) | 39.5 (1.1) | -0.188 (0.035) | 0.185 (0.014) | 0.055 (0.002) | 0.114 (0.015) | 98 (10) | 0.387 (0.034) | 0.391 (0.035) |
| PLEX Elite, superficial, chain, units (n 2) | 61.5 (1.9) | 43.7 (0.0) | -0.180 (0.015) | 0.125 (0.017) | 0.024 (0.005) | 0.187 (0.010) | 94 (19) | 0.360 (0.007) | 0.357 (0.007) |
| AngioVue, superficial, real, ROSE-1 (n 30) | 60.0 (3.0) | 40.5 (5.6) | 0.187 (0.105) | 0.141 (0.016) | 0.042 (0.006) | 0.010 (0.002) | 103 (16) | 0.529 (0.018) | 0.466 (0.031) |
| AngioVue, superficial, chain, lobules (n 8) | 57.1 (2.7) | 45.9 (3.1) | -0.002 (0.113) | 0.118 (0.023) | 0.007 (0.005) | 0.000 (0.000) | 46 (9) | 0.538 (0.029) | 0.533 (0.021) |
| AngioVue, superficial, chain, sprouts (n 8) | 50.2 (1.0) | 38.6 (2.3) | -0.013 (0.111) | 0.174 (0.025) | 0.021 (0.011) | 0.000 (0.000) | 70 (13) | 0.567 (0.015) | 0.559 (0.013) |
| AngioVue, superficial, chain, units (n 2) | 60.0 (0.0) | 46.5 (2.8) | -0.113 (0.094) | 0.094 (0.010) | 0.007 (0.000) | 0.000 (0.000) | 74 (26) | 0.514 (0.009) | 0.511 (0.010) |
| Triton, deep, real, OCTAGON (n 36) | 54.1 (2.4) | 35.1 (2.3) | 0.115 (0.105) | 0.241 (0.019) | 0.061 (0.005) | 0.000 (0.000) | 96 (37) | 0.473 (0.032) | 0.414 (0.025) |
| Triton, deep, chain, lobules (n 8) | 54.4 (2.5) | 42.3 (3.2) | -0.189 (0.022) | 0.219 (0.034) | 0.039 (0.005) | 0.034 (0.007) | 2 (1) | 0.517 (0.023) | 0.523 (0.024) |
| Triton, deep, chain, sprouts (n 8) | 50.3 (2.1) | 38.9 (1.9) | -0.151 (0.024) | 0.263 (0.030) | 0.048 (0.006) | 0.023 (0.006) | 3 (1) | 0.563 (0.019) | 0.558 (0.028) |
| Triton, deep, chain, units (n 2) | 56.0 (0.3) | 43.6 (0.0) | -0.191 (0.020) | 0.195 (0.010) | 0.036 (0.000) | 0.038 (0.003) | 12 (7) | 0.482 (0.035) | 0.491 (0.010) |
| PLEX Elite, deep, real, AROMA (n 109) | 64.0 (3.2) | 31.9 (5.5) | 0.209 (0.080) | 0.052 (0.013) | 0.020 (0.011) | 0.268 (0.031) | 70 (11) | 0.429 (0.036) | 0.380 (0.029) |
| PLEX Elite, deep, chain, lobules (n 8) | 65.1 (3.8) | 81.0 (7.5) | -0.115 (0.120) | 0.017 (0.007) | 0.000 (0.000) | 0.427 (0.035) | 18 (5) | 0.465 (0.019) | 0.456 (0.011) |
| PLEX Elite, deep, chain, sprouts (n 8) | 62.3 (3.0) | 68.2 (3.1) | 0.142 (0.102) | 0.018 (0.009) | 0.000 (0.000) | 0.423 (0.041) | 29 (8) | 0.491 (0.017) | 0.479 (0.015) |
| PLEX Elite, deep, chain, units (n 2) | 77.7 (0.4) | 74.4 (0.6) | -0.229 (0.049) | 0.008 (0.000) | 0.000 (0.000) | 0.463 (0.003) | 30 (2) | 0.445 (0.050) | 0.422 (0.015) |
| AngioVue, deep, real, ROSE-1 (n 30) | 53.1 (2.8) | 35.2 (2.6) | 0.060 (0.104) | 0.190 (0.014) | 0.052 (0.007) | 0.007 (0.002) | 88 (22) | 0.426 (0.048) | 0.386 (0.054) |
| AngioVue, deep, chain, lobules (n 8) | 52.3 (2.2) | 40.9 (3.3) | -0.193 (0.019) | 0.183 (0.029) | 0.014 (0.007) | 0.000 (0.000) | 3 (1) | 0.473 (0.019) | 0.474 (0.031) |
| AngioVue, deep, chain, sprouts (n 8) | 49.5 (1.0) | 37.8 (2.4) | -0.158 (0.026) | 0.220 (0.027) | 0.031 (0.012) | 0.000 (0.000) | 5 (1) | 0.492 (0.019) | 0.511 (0.021) |
| AngioVue, deep, chain, units (n 2) | 55.1 (2.7) | 41.7 (0.0) | -0.213 (0.031) | 0.168 (0.000) | 0.015 (0.001) | 0.000 (0.000) | 17 (5) | 0.417 (0.039) | 0.422 (0.042) |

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

### A floor like the real one under the chain's own slabs (an experiment on candidate a)

The chain's slabs before the display got a floor field (independent per pixel, gamma-distributed) and went
through the chain's own display again; nothing of the network and of the chain's signal was changed. With
no floor the display gives the chain's picture again (0 of 102,400 pixels differ). The level and the shape
of the field were fitted to the real floor level and grain. On the Triton and the AngioVue, and in the
superficial slab of the PLEX Elite, the chain's floor level is already at or above the real one (the ground
between the lines of a bed this dense is line skirt, not noise), so the fit takes the smallest floor it may
and that changes nothing but the share of black pixels. In the deep slab of the PLEX Elite the chain has
less floor than the real pictures, and there the fitted floor matches both level and grain:

| quantity | real: AROMA (n 109) | chain: lobules (n 8) | lobules, floor raised (n 8) | chain: sprouts (n 8) | sprouts, floor raised (n 8) |
|---|---|---|---|---|---|
| floor level (W) | 0.052 (0.013) | 0.017 (0.007) | 0.049 (0.006) | 0.018 (0.009) | 0.051 (0.009) |
| grain of the floor (W) | 0.020 (0.011) | 0.000 (0.000) | 0.019 (0.000) | 0.000 (0.000) | 0.019 (0.000) |
| share of black pixels | 0.268 (0.031) | 0.427 (0.035) | 0.171 (0.008) | 0.423 (0.041) | 0.161 (0.003) |
| closed share, native grid, cut 0.3 W | 0.014 (0.018) | 0.746 (0.030) | 0.726 (0.037) | 0.592 (0.033) | 0.559 (0.033) |
| closed share, native grid, cut 0.4 W | 0.001 (0.001) | 0.169 (0.034) | 0.130 (0.029) | 0.037 (0.013) | 0.028 (0.008) |
| free ends per mm at 0.3 W | 20.5 (3.3) | 3.8 (0.7) | 3.7 (0.7) | 6.3 (1.0) | 6.3 (0.9) |
| largest piece, share of length, 0.3 W | 0.041 (0.014) | 0.951 (0.018) | 0.954 (0.013) | 0.736 (0.248) | 0.523 (0.219) |
| length in links / spurs / islands, 0.3 W | 0.16 / 0.44 / 0.40 | 0.77 / 0.21 / 0.02 | 0.78 / 0.20 / 0.02 | 0.59 / 0.35 / 0.06 | 0.59 / 0.35 / 0.06 |
| free ends per mm there | 17.0 (1.8; n 100) | 12.1 (3.6) | 12.0 (3.5) | 12.3 (4.7) | 12.4 (4.8) |
| closed share of the ground there | 0.056 (0.040; n 100) | 0.382 (0.137) | 0.352 (0.136) | 0.268 (0.120) | 0.211 (0.134) |
| specks per mm2 at 0.4 W | 70 (11) | 18 (5) | 21 (5) | 29 (8) | 29 (9) |

("there": at the cut that leaves 15 mm/mm2 of line.) A floor like the real one opens nothing and breaks
nothing. The specks do not come with it either: the bright pieces of one to three pixels of which the real
pictures have 70 to 138 per mm2 at 0.4 W are not made by a floor of that level.

### More floor and more speckle on the chain's slabs (a second experiment on candidate a)

Because the fitted floor was so small, floors and speckles of stated size were put on the chain's slabs
whatever they do to the floor level: a floor of 0.14 of white (exponential, independent per pixel) raised
under the slab or added to it, and a further speckle of CV 0.2 and 0.35 that multiplies the slab pixel by
pixel before the chain's display (eight networks: lobules and sprouts of eyes 6001 to 6004). Triton,
superficial; "matched cut": the rater's 0.4 W moved to where the lines are as bright against white as
OCTAGON's (section 3); "there": at the cut that leaves 15 mm/mm2 (links, islands and gaps: 14 mm/mm2).

| quantity | real: OCTAGON (n 36) | chain as it is (n 16) | floor of 0.14 added (n 8) | floor raised to 0.14 (n 8) | speckle of CV 0.2 more (n 8) | speckle of CV 0.35 more (n 8) |
|---|---|---|---|---|---|---|
| grain of the floor (W) | 0.055 (0.003) | 0.036 (0.008) | 0.054 (0.006) | 0.057 (0.004) | 0.036 (0.009) | 0.039 (0.008) |
| floor level (W) | 0.178 (0.014) | 0.182 (0.043) | 0.286 (0.038) | 0.262 (0.032) | 0.187 (0.046) | 0.180 (0.043) |
| SD of the beading over the mean brightness | 0.181 (0.008) | 0.159 (0.003) | 0.145 (0.003) | 0.152 (0.003) | 0.170 (0.004) | 0.191 (0.004) |
| closed share, the rater's rule (enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.580 (0.068) | 0.747 (0.023) | 0.675 (0.040) | 0.492 (0.087) | 0.335 (0.086) |
| closed share at that matched cut (native grid) | 0.030 (0.021) | 0.097 (0.021) | 0.050 (0.011) | 0.084 (0.028) | 0.081 (0.012) | 0.043 (0.017) |
| closed share at that matched cut after a 3 x 3 closing | 0.242 (0.059) | 0.332 (0.026) | 0.271 (0.030) | 0.288 (0.027) | 0.339 (0.024) | 0.343 (0.021) |
| free ends per mm there | 24.7 (1.8) | 23.3 (2.7) | 26.3 (3.2) | 25.6 (2.8) | 24.9 (3.0) | 25.6 (3.2) |
| closed share of the ground there | 0.158 (0.045) | 0.303 (0.035) | 0.299 (0.019) | 0.276 (0.024) | 0.268 (0.015) | 0.222 (0.021) |
| largest piece, share of length, there | 0.096 (0.045) | 0.131 (0.026) | 0.124 (0.051) | 0.134 (0.014) | 0.100 (0.035) | 0.109 (0.026) |
| length in links there | 0.311 (0.029) | 0.381 (0.029; n 14) | - | 0.367 (0.027; n 4) | 0.332 (0.041; n 7) | 0.336 (0.031) |
| length in islands there | 0.355 (0.039) | 0.293 (0.021; n 14) | - | 0.316 (0.029; n 4) | 0.313 (0.027; n 7) | 0.338 (0.021) |
| brightness in a gap over the runs beside it, there | 0.657 (0.013) | 0.688 (0.007; n 14) | - | 0.706 (0.005; n 4) | 0.674 (0.009; n 7) | 0.651 (0.009) |
| specks per mm2 at 0.4 W | 138 (22) | 29 (8) | 16 (3) | 36 (5) | 40 (6) | 58 (7) |

- **A floor with the real grain does little.** Raised to 0.14 of white the floor has the grain of OCTAGON
  (0.057 against 0.055 W); the closed share at equal length goes from 0.30 to 0.28 (real 0.16) and the
  rater's rule goes up, not down.
- **More speckle does most of what is left.** With a further speckle of CV 0.35 the beading has the real
  size (SD over mean 0.191 against 0.181) and its length is unchanged; then, at equal length of line, the
  chain's line set has 0.34 of its length in links (real 0.31; before 0.38), 0.34 in islands (real 0.36;
  before 0.29), its gaps are as dark as the real ones (0.65 against 0.66), its largest piece is 0.11 (real
  0.10), and its closed share is 0.22 (real 0.16; before 0.30). With the brightness of the lines matched as
  well, the closed share by the rater's cut is 0.043 against the real 0.030 (SD 0.021 between eyes): from
  0.61 by the display to 0.10, and by the speckle to 0.04.
- **Not the specks:** 58 per mm2 at 0.4 W with the stronger speckle, 138 in OCTAGON.

Deep slab of the Triton, the same settings:

| quantity | real: OCTAGON (n 36) | chain as it is (n 16) | floor of 0.14 added (n 8) | floor raised to 0.14 (n 8) | speckle of CV 0.2 more (n 8) | speckle of CV 0.35 more (n 8) |
|---|---|---|---|---|---|---|
| SD of the beading over the mean brightness | 0.210 (0.015) | 0.154 (0.004) | 0.129 (0.002) | 0.142 (0.002) | 0.161 (0.003) | 0.179 (0.003) |
| closed share, the rater's rule (enlarged twice, cut 0.4 W) | 0.192 (0.090) | 0.784 (0.040) | 0.719 (0.050) | 0.733 (0.045) | 0.750 (0.036) | 0.726 (0.029) |
| closed share at that matched cut (native grid) | 0.209 (0.036) | 0.560 (0.067) | 0.539 (0.040) | 0.459 (0.044) | 0.510 (0.054) | 0.389 (0.048) |
| free ends per mm there | 26.2 (2.5) | 25.5 (2.6) | 29.7 (2.4) | 28.8 (2.6) | 27.4 (2.3) | 29.6 (3.0) |
| closed share of the ground there | 0.065 (0.037) | 0.133 (0.048) | 0.146 (0.031) | 0.127 (0.029) | 0.096 (0.050) | 0.118 (0.023) |
| specks per mm2 at 0.4 W | 96 (37) | 2 (1) | 14 (4) | 22 (6) | 3 (1) | 9 (2) |

In the deep slab of the Triton the floors do nothing and the stronger speckle takes the closed share at
the matched cut from 0.56 to 0.39 (real 0.21), with the beading still short of the real one (0.179 against
0.210).

AngioVue (real: ROSE-1), the same settings:

| quantity | real: ROSE-1 (n 30) | chain as it is (n 16) | floor of 0.14 added (n 8) | floor raised to 0.14 (n 8) | speckle of CV 0.2 more (n 8) | speckle of CV 0.35 more (n 8) |
|---|---|---|---|---|---|---|
| grain of the floor (W) | 0.042 (0.006) | 0.018 (0.012) | 0.057 (0.005) | 0.060 (0.005) | 0.018 (0.013) | 0.018 (0.013) |
| SD of the beading over the mean brightness | 0.197 (0.011) | 0.157 (0.004) | 0.158 (0.004) | 0.154 (0.003) | 0.183 (0.003) | 0.224 (0.003) |
| closed share, the rater's rule (enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.447 (0.082) | 0.695 (0.040) | 0.550 (0.071) | 0.240 (0.079) | 0.083 (0.033) |
| closed share at that matched cut (native grid) | 0.010 (0.007) | 0.071 (0.023) | 0.039 (0.014) | 0.052 (0.013) | 0.051 (0.017) | 0.029 (0.014) |
| free ends per mm there | 20.0 (1.5) | 22.6 (2.5) | 26.2 (2.8) | 25.3 (2.4) | 24.6 (2.7) | 26.4 (2.9) |
| closed share of the ground there | 0.089 (0.035) | 0.386 (0.031) | 0.273 (0.031) | 0.307 (0.021) | 0.324 (0.016) | 0.235 (0.022) |
| length in links there | 0.312 (0.026; n 25) | 0.421 (0.030) | 0.360 (0.025; n 7) | 0.403 (0.019) | 0.374 (0.035) | 0.355 (0.022) |
| length in islands there | 0.323 (0.031; n 25) | 0.258 (0.016) | 0.322 (0.016; n 7) | 0.282 (0.014) | 0.297 (0.018) | 0.333 (0.022) |
| brightness in a gap over the runs beside it, there | 0.612 (0.010; n 25) | 0.712 (0.006) | 0.728 (0.008; n 7) | 0.729 (0.007) | 0.688 (0.009) | 0.643 (0.011) |
| specks per mm2 at 0.4 W | 103 (16) | 61 (16) | 41 (9) | 79 (12) | 95 (18) | 164 (25) |

| quantity | real: ROSE-1 (n 30) | chain as it is (n 16) | floor of 0.14 added (n 8) | floor raised to 0.14 (n 8) | speckle of CV 0.2 more (n 8) | speckle of CV 0.35 more (n 8) |
|---|---|---|---|---|---|---|
| SD of the beading over the mean brightness | 0.251 (0.017) | 0.171 (0.003) | 0.161 (0.001) | 0.160 (0.002) | 0.192 (0.002) | 0.228 (0.004) |
| closed share, the rater's rule (enlarged twice, cut 0.4 W) | 0.049 (0.038) | 0.789 (0.034) | 0.744 (0.039) | 0.748 (0.038) | 0.745 (0.032) | 0.443 (0.079) |
| closed share at that matched cut (native grid) | 0.070 (0.018) | 0.457 (0.079) | 0.418 (0.037) | 0.444 (0.043) | 0.336 (0.062) | 0.184 (0.043) |
| closed share of the ground there | 0.042 (0.012) | 0.314 (0.063) | 0.258 (0.024) | 0.262 (0.028) | 0.131 (0.052) | 0.091 (0.023) |
| specks per mm2 at 0.4 W | 88 (22) | 4 (1) | 26 (6) | 39 (9) | 16 (2) | 55 (7) |

On the AngioVue the real beading (0.197) lies between the two speckles tried (0.183 and 0.224). The
stronger one gives the real share of islands (0.33 against 0.32) and more than the real specks (164
against 103), and brings the closed share at the matched cut from 0.071 to 0.029 (real 0.010) and at equal
length from 0.39 to 0.24 (real 0.09): about half of the way. In the deep slab it goes further: closed
share at the matched cut 0.46 -> 0.18 (real 0.07), at equal length 0.31 -> 0.09 (real 0.04), with a beading
of 0.228 against the real 0.251. The floors, again, do little.

So more speckle of the kind that is new in every frame is most of what the chain's superficial pictures
lack at equal length on the Triton and about half of it on the AngioVue, and a good part of what its deep
slabs lack; the floor is none of it.

## 7. Real beside rendered, per device and slab

Median over eyes (SD between eyes). Chain: per design the eight eyes 6001 to 6008 (units: two eyes), every
capillary, one acquisition. The full tables, with every cut and the regions on the fovea, are in
`out/tables.md`; the numbers with quartiles in `out/summary.json`.

### Topcon Triton, superficial

| quantity | real: OCTAGON (n 36) | real: Cardiff (n 88) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.320 (0.111) | 0.586 (0.069) | 0.580 (0.071) | 0.359 (0.190) |
| closed share on the native grid, cut 0.25 W | 0.574 (0.101) | 0.743 (0.101) | 0.842 (0.019) | 0.795 (0.022) | 0.810 (0.001) |
| closed share, cut 0.3 W | 0.321 (0.105) | 0.718 (0.122) | 0.829 (0.022) | 0.795 (0.023) | 0.757 (0.065) |
| closed share, cut 0.4 W | 0.030 (0.020) | 0.401 (0.121) | 0.612 (0.075) | 0.609 (0.060) | 0.365 (0.146) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.244 (0.113) | 0.760 (0.087) | 0.759 (0.027) | 0.734 (0.043) | 0.576 (0.112) |
| cut below which half of the ground is closed (W) | 0.266 (0.022) | 0.377 (0.035; under 0.2 in 2 of 88) | 0.421 (0.016) | 0.422 (0.014) | 0.369 (0.031) |
| length of line at 0.2 W (mm/mm2) | 23.1 (1.1) | 25.5 (1.6) | 23.6 (0.8) | 25.1 (0.9) | 22.2 (0.2) |
| length of line at 0.3 W | 17.5 (1.5) | 22.8 (1.7) | 22.7 (0.8) | 23.8 (1.1) | 19.9 (1.4) |
| length of line at 0.4 W | 11.4 (1.6) | 18.6 (1.7) | 18.4 (1.0) | 19.0 (1.1) | 15.3 (2.2) |
| length of line at 0.5 W | 6.5 (1.3) | 14.1 (1.7) | 13.1 (0.8) | 13.5 (0.8) | 10.9 (2.2) |
| free ends per mm of line at 0.3 W | 17.0 (3.5) | 7.4 (4.4) | 3.6 (0.4) | 4.6 (0.7) | 7.0 (3.1) |
| free ends per mm of line at 0.4 W | 35.8 (4.8) | 15.0 (5.4) | 12.1 (1.4) | 14.8 (2.0) | 16.4 (4.8) |
| largest piece, share of the length, 0.3 W | 0.206 (0.124) | 0.725 (0.257) | 0.926 (0.102) | 0.932 (0.189) | 0.582 (0.498) |
| unbroken run that holds a point of the line, 0.4 W (um) | 151 (24) | 166 (21) | 224 (10) | 217 (7) | 209 (37) |
| median run, 0.4 W (um) | 19 (2) | 32 (5) | 41 (4) | 38 (3) | 35 (9) |
| median gap along a strand, 0.4 W (um) | 19 (2) | 9 (2) | 9 (0) | 9 (0) | 14 (7) |
| length in links / spurs / islands, 0.3 W | 0.42 / 0.37 / 0.19 | 0.69 / 0.26 / 0.05 | 0.80 / 0.18 / 0.02 | 0.76 / 0.21 / 0.03 | 0.67 / 0.28 / 0.05 |
| length in links / spurs / islands, 0.4 W | 0.24 / 0.31 / 0.46 | 0.44 / 0.38 / 0.18 | 0.53 / 0.34 / 0.13 | 0.51 / 0.33 / 0.15 | 0.46 / 0.34 / 0.20 |
| beading: SD from pixel to pixel over the mean | 0.181 (0.008) | 0.177 (0.020) | 0.159 (0.003) | 0.159 (0.003) | 0.171 (0.014) |
| beading: autocorrelation at 1 px | 0.317 (0.018) | 0.307 (0.025) | 0.319 (0.008) | 0.302 (0.009) | 0.359 (0.025) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.479 (0.021) | 0.616 (0.037) | 0.621 (0.005) | 0.621 (0.006) | 0.596 (0.049) |
| its SD between lines (W) | 0.127 (0.011) | 0.117 (0.011) | 0.122 (0.007) | 0.131 (0.006) | 0.133 (0.006) |
| its SD along a line over 90 um and more (W) | 0.000 (0.009) | 0.000 (0.004) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| its SD from pixel to pixel (W) | 0.089 (0.006) | 0.110 (0.017) | 0.100 (0.001) | 0.101 (0.001) | 0.103 (0.001) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.341 (0.025) | 0.478 (0.039; n 87) | 0.463 (0.017) | 0.472 (0.017) | 0.408 (0.046) |
| free ends per mm at that cut | 24.7 (1.8) | 25.6 (2.1; n 87) | 21.3 (1.0) | 25.9 (1.4) | 17.2 (0.2) |
| largest piece at that cut | 0.096 (0.045) | 0.060 (0.025; n 87) | 0.135 (0.030) | 0.121 (0.021) | 0.195 (0.060) |
| closed share at that cut | 0.158 (0.045) | 0.129 (0.044; n 87) | 0.313 (0.042) | 0.289 (0.022) | 0.371 (0.000) |
| closed share at that cut after a 3 x 3 closing | 0.550 (0.052) | 0.565 (0.063; n 87) | 0.621 (0.038) | 0.621 (0.028) | 0.557 (0.026) |
| closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's) | 0.030 (0.021) | 0.030 (0.029; n 86) | 0.113 (0.022) | 0.092 (0.018) | 0.184 (0.003) |
| the same after a 3 x 3 closing | 0.242 (0.059) | 0.268 (0.057; n 86) | 0.332 (0.033) | 0.333 (0.018) | 0.348 (0.013) |
| length in links where 14 mm/mm2 are seen | 0.311 (0.029) | 0.257 (0.044; n 41) | 0.391 (0.028; n 7) | 0.379 (0.029; n 7) | 0.410 (0.059) |
| length in islands where 14 mm/mm2 are seen | 0.355 (0.039) | 0.391 (0.045; n 41) | 0.272 (0.020; n 7) | 0.299 (0.013; n 7) | 0.238 (0.022) |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.657 (0.013) | 0.650 (0.015; n 41) | 0.687 (0.005; n 7) | 0.693 (0.007; n 7) | 0.659 (0.014) |
| tracer (0.25 W): length (mm/mm2) | 20.5 (1.3) | 24.4 (1.7) | 23.5 (0.8) | 24.8 (0.9) | 21.4 (0.7) |
| tracer: free ends per mm | 10.39 (2.15) | 5.45 (3.61) | 2.28 (0.20) | 2.97 (0.35) | 4.14 (1.41) |
| tracer: links / spurs / islands | 0.59 / 0.32 / 0.09 | 0.78 / 0.20 / 0.02 | 0.87 / 0.12 / 0.01 | 0.83 / 0.15 / 0.01 | 0.78 / 0.19 / 0.02 |
| tracer: fork pixels per mm | 7.39 (0.73) | 9.83 (1.13) | 9.74 (0.53) | 10.08 (0.63) | 9.00 (0.42) |
| tracer: ground inside cells of the redrawn net | 0.748 (0.149) | 0.845 (0.094) | 0.868 (0.021) | 0.867 (0.023) | 0.843 (0.028) |
| alignment between strands in 300 um blocks, 0.3 W | 0.094 (0.128) | 0.133 (0.092) | -0.051 (0.095) | 0.055 (0.127) | -0.032 (0.114) |
| distance to the next line across, 0.3 W (um) | 58.7 (2.3) | 54.1 (2.2) | 56.2 (1.3) | 50.2 (1.5) | 59.3 (0.0) |
| diameter of a closed cell at 0.3 W (um) | 41.0 (3.4) | 38.1 (2.1) | 46.7 (3.3) | 39.6 (2.7) | 49.0 (4.0) |
| floor level (W) | 0.178 (0.014) | 0.227 (0.038) | 0.139 (0.026) | 0.204 (0.027) | 0.109 (0.015) |
| grain of the floor (W) | 0.055 (0.003) | 0.070 (0.010) | 0.030 (0.003) | 0.042 (0.006) | 0.024 (0.000) |
| black pixels, share | 0.011 (0.004) | 0.010 (0.061) | 0.050 (0.007) | 0.029 (0.006) | 0.061 (0.005) |
| specks per mm2 at 0.4 W | 138 (22) | 65 (25) | 25 (5) | 31 (7) | 50 (23) |
| free ends (0.4 W) with a line of the other slab ahead within 30 um | 0.576 (0.030) | - | 0.580 (0.032) | 0.610 (0.019) | 0.560 (0.004) |
| free ends with a line of the other slab within 30 um sideways | 0.515 (0.029) | - | 0.577 (0.014) | 0.591 (0.017) | 0.555 (0.019) |

### Topcon Triton, deep

| quantity | real: OCTAGON (n 36) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.192 (0.090) | 0.796 (0.038) | 0.773 (0.039) | 0.731 (0.017) |
| closed share on the native grid, cut 0.25 W | 0.606 (0.094) | 0.773 (0.045) | 0.729 (0.056) | 0.770 (0.045) |
| closed share, cut 0.3 W | 0.519 (0.123) | 0.785 (0.041) | 0.748 (0.050) | 0.777 (0.044) |
| closed share, cut 0.4 W | 0.203 (0.095) | 0.794 (0.038) | 0.769 (0.038) | 0.725 (0.013) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.574 (0.115) | 0.758 (0.048) | 0.712 (0.060) | 0.747 (0.037) |
| cut below which half of the ground is closed (W) | 0.305 (0.045; under 0.2 in 3 of 36) | 0.531 (0.006) | 0.528 (0.007) | 0.476 (0.038) |
| length of line at 0.2 W (mm/mm2) | 26.1 (1.2) | 25.5 (0.9) | 27.3 (0.8) | 25.0 (0.3) |
| length of line at 0.3 W | 22.6 (2.0) | 25.3 (0.9) | 27.1 (0.8) | 24.4 (0.2) |
| length of line at 0.4 W | 17.7 (2.1) | 23.9 (0.9) | 25.2 (0.8) | 22.0 (0.7) |
| length of line at 0.5 W | 13.2 (1.9) | 19.8 (0.9) | 20.7 (0.9) | 17.6 (1.4) |
| free ends per mm of line at 0.3 W | 8.7 (3.8) | 1.7 (0.2) | 1.7 (0.1) | 2.3 (0.6) |
| free ends per mm of line at 0.4 W | 18.5 (6.5) | 3.5 (0.4) | 3.6 (0.5) | 5.7 (1.4) |
| largest piece, share of the length, 0.3 W | 0.787 (0.245) | 0.988 (0.003) | 0.989 (0.156) | 0.757 (0.331) |
| unbroken run that holds a point of the line, 0.4 W (um) | 141 (20) | 238 (8) | 237 (16) | 207 (37) |
| median run, 0.4 W (um) | 30 (5) | 84 (4) | 83 (4) | 69 (14) |
| median gap along a strand, 0.4 W (um) | 9 (3) | 9 (0) | 9 (0) | 9 (0) |
| length in links / spurs / islands, 0.3 W | 0.67 / 0.28 / 0.05 | 0.90 / 0.09 / 0.00 | 0.91 / 0.09 / 0.00 | 0.89 / 0.10 / 0.01 |
| length in links / spurs / islands, 0.4 W | 0.36 / 0.40 / 0.22 | 0.83 / 0.16 / 0.02 | 0.83 / 0.16 / 0.01 | 0.76 / 0.22 / 0.03 |
| beading: SD from pixel to pixel over the mean | 0.210 (0.015) | 0.153 (0.004) | 0.154 (0.004) | 0.164 (0.008) |
| beading: autocorrelation at 1 px | 0.281 (0.019) | 0.319 (0.012) | 0.306 (0.011) | 0.344 (0.002) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.597 (0.029) | 0.710 (0.009) | 0.705 (0.009) | 0.684 (0.028) |
| its SD between lines (W) | 0.104 (0.010) | 0.068 (0.002) | 0.071 (0.003) | 0.085 (0.008) |
| its SD along a line over 90 um and more (W) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| its SD from pixel to pixel (W) | 0.124 (0.004) | 0.109 (0.002) | 0.109 (0.002) | 0.113 (0.002) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.458 (0.041) | 0.589 (0.017) | 0.600 (0.016) | 0.554 (0.030) |
| free ends per mm at that cut | 26.2 (2.5) | 24.0 (1.7) | 28.2 (1.9) | 21.5 (0.1) |
| largest piece at that cut | 0.078 (0.053) | 0.070 (0.030) | 0.043 (0.026) | 0.140 (0.062) |
| closed share at that cut | 0.065 (0.037) | 0.166 (0.044) | 0.107 (0.032) | 0.174 (0.007) |
| closed share at that cut after a 3 x 3 closing | 0.427 (0.051) | 0.608 (0.034) | 0.572 (0.040) | 0.457 (0.004) |
| closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's) | 0.209 (0.036) | 0.606 (0.063) | 0.516 (0.047) | 0.464 (0.060) |
| the same after a 3 x 3 closing | 0.573 (0.067) | 0.736 (0.050) | 0.700 (0.034) | 0.676 (0.004) |
| length in links where 14 mm/mm2 are seen | 0.205 (0.039; n 24) | - | - | - |
| length in islands where 14 mm/mm2 are seen | 0.416 (0.037; n 24) | - | - | - |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.622 (0.017; n 24) | - | - | - |
| tracer (0.25 W): length (mm/mm2) | 24.7 (1.7) | 25.4 (0.9) | 27.3 (0.8) | 24.8 (0.1) |
| tracer: free ends per mm | 6.07 (2.44) | 1.71 (0.20) | 1.61 (0.11) | 1.88 (0.22) |
| tracer: links / spurs / islands | 0.77 / 0.20 / 0.02 | 0.91 / 0.08 / 0.00 | 0.92 / 0.08 / 0.00 | 0.91 / 0.09 / 0.01 |
| tracer: fork pixels per mm | 10.04 (0.92) | 11.48 (0.40) | 12.30 (0.31) | 11.48 (0.04) |
| tracer: ground inside cells of the redrawn net | 0.845 (0.126) | 0.916 (0.011) | 0.920 (0.008) | 0.904 (0.017) |
| alignment between strands in 300 um blocks, 0.3 W | 0.115 (0.105) | -0.189 (0.022) | -0.151 (0.024) | -0.191 (0.020) |
| distance to the next line across, 0.3 W (um) | 54.1 (2.4) | 54.4 (2.5) | 50.3 (2.1) | 56.0 (0.3) |
| diameter of a closed cell at 0.3 W (um) | 35.1 (2.3) | 42.3 (3.2) | 38.9 (1.9) | 43.6 (0.0) |
| floor level (W) | 0.241 (0.019) | 0.219 (0.034) | 0.263 (0.030) | 0.195 (0.010) |
| grain of the floor (W) | 0.061 (0.005) | 0.039 (0.005) | 0.048 (0.006) | 0.036 (0.000) |
| black pixels, share | 0.000 (0.000) | 0.034 (0.007) | 0.023 (0.006) | 0.038 (0.003) |
| specks per mm2 at 0.4 W | 96 (37) | 2 (1) | 3 (1) | 12 (7) |
| free ends (0.4 W) with a line of the other slab ahead within 30 um | 0.473 (0.032) | 0.517 (0.023) | 0.563 (0.019) | 0.482 (0.035) |
| free ends with a line of the other slab within 30 um sideways | 0.414 (0.025) | 0.523 (0.024) | 0.558 (0.028) | 0.491 (0.010) |

### Zeiss PLEX Elite, superficial

| quantity | real: AROMA (n 109) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.002 (0.003) | 0.183 (0.039) | 0.179 (0.030) | 0.171 (0.068) |
| closed share on the native grid, cut 0.25 W | 0.337 (0.177) | 0.824 (0.026) | 0.795 (0.029) | 0.769 (0.024) |
| closed share, cut 0.3 W | 0.065 (0.075) | 0.777 (0.033) | 0.750 (0.028) | 0.582 (0.154) |
| closed share, cut 0.4 W | 0.003 (0.004) | 0.169 (0.034) | 0.143 (0.031) | 0.155 (0.080) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.083 (0.084) | 0.643 (0.046) | 0.705 (0.048) | 0.451 (0.159) |
| cut below which half of the ground is closed (W) | 0.225 (0.019; under 0.2 in 19 of 109) | 0.342 (0.008) | 0.345 (0.011) | 0.313 (0.025) |
| length of line at 0.2 W (mm/mm2) | 19.7 (1.3) | 23.9 (0.4) | 25.4 (0.4) | 22.8 (0.9) |
| length of line at 0.3 W | 15.1 (1.3) | 19.6 (0.5) | 20.7 (0.6) | 18.2 (1.7) |
| length of line at 0.4 W | 10.3 (1.2) | 14.0 (0.5) | 14.4 (0.5) | 12.9 (1.6) |
| length of line at 0.5 W | 6.4 (0.8) | 9.0 (0.3) | 9.0 (0.2) | 8.4 (1.3) |
| free ends per mm of line at 0.3 W | 19.7 (3.5) | 9.0 (0.7) | 9.4 (1.1) | 11.1 (3.0) |
| free ends per mm of line at 0.4 W | 32.4 (3.0) | 21.7 (1.1) | 23.3 (1.4) | 23.0 (3.6) |
| largest piece, share of the length, 0.3 W | 0.117 (0.070) | 0.859 (0.017) | 0.862 (0.218) | 0.536 (0.502) |
| unbroken run that holds a point of the line, 0.4 W (um) | 189 (31) | 201 (14) | 175 (14) | 199 (7) |
| median run, 0.4 W (um) | 20 (2) | 30 (0) | 30 (3) | 27 (4) |
| median gap along a strand, 0.4 W (um) | 24 (2) | 20 (0) | 20 (0) | 20 (0) |
| length in links / spurs / islands, 0.3 W | 0.32 / 0.37 / 0.30 | 0.66 / 0.29 / 0.06 | 0.62 / 0.30 / 0.06 | 0.59 / 0.31 / 0.10 |
| length in links / spurs / islands, 0.4 W | 0.23 / 0.26 / 0.50 | 0.38 / 0.37 / 0.25 | 0.36 / 0.37 / 0.26 | 0.38 / 0.35 / 0.26 |
| beading: SD from pixel to pixel over the mean | 0.204 (0.011) | 0.200 (0.005) | 0.203 (0.006) | 0.202 (0.000) |
| beading: autocorrelation at 1 px | 0.406 (0.017) | 0.346 (0.011) | 0.336 (0.011) | 0.363 (0.012) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.508 (0.015) | 0.542 (0.005) | 0.533 (0.006) | 0.534 (0.027) |
| its SD between lines (W) | 0.162 (0.011) | 0.120 (0.007) | 0.120 (0.005) | 0.122 (0.010) |
| its SD along a line over 90 um and more (W) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| its SD from pixel to pixel (W) | 0.104 (0.005) | 0.109 (0.003) | 0.109 (0.003) | 0.108 (0.005) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.302 (0.026; n 108) | 0.382 (0.009) | 0.391 (0.008) | 0.360 (0.031) |
| free ends per mm at that cut | 19.5 (1.5; n 108) | 19.3 (0.7) | 22.4 (0.8) | 17.7 (0.6) |
| largest piece at that cut | 0.116 (0.052; n 108) | 0.193 (0.040) | 0.134 (0.028) | 0.217 (0.049) |
| closed share at that cut | 0.089 (0.032; n 108) | 0.250 (0.024) | 0.221 (0.023) | 0.277 (0.000) |
| closed share at that cut after a 3 x 3 closing | 0.670 (0.043; n 108) | 0.698 (0.021) | 0.715 (0.031) | 0.613 (0.002) |
| closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's) | 0.003 (0.004; n 108) | 0.007 (0.005) | 0.002 (0.005) | 0.036 (0.017) |
| the same after a 3 x 3 closing | 0.124 (0.049; n 108) | 0.093 (0.017) | 0.074 (0.027) | 0.140 (0.070) |
| length in links where 14 mm/mm2 are seen | 0.301 (0.030; n 80) | 0.372 (0.029) | 0.352 (0.034) | 0.420 (0.025) |
| length in islands where 14 mm/mm2 are seen | 0.349 (0.033; n 80) | 0.251 (0.019) | 0.289 (0.018) | 0.228 (0.001) |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.578 (0.016; n 80) | 0.648 (0.010) | 0.657 (0.007) | 0.634 (0.002) |
| tracer (0.25 W): length (mm/mm2) | 17.5 (1.3) | 22.1 (0.5) | 23.5 (0.5) | 20.8 (1.4) |
| tracer: free ends per mm | 13.79 (2.96) | 6.08 (0.48) | 5.56 (0.62) | 7.05 (2.06) |
| tracer: links / spurs / islands | 0.44 / 0.39 / 0.16 | 0.75 / 0.22 / 0.03 | 0.77 / 0.21 / 0.03 | 0.72 / 0.24 / 0.04 |
| tracer: fork pixels per mm | 5.11 (0.83) | 9.16 (0.35) | 9.61 (0.31) | 8.71 (0.71) |
| tracer: ground inside cells of the redrawn net | 0.516 (0.217) | 0.843 (0.020) | 0.851 (0.022) | 0.792 (0.054) |
| alignment between strands in 300 um blocks, 0.3 W | -0.067 (0.130) | -0.162 (0.048) | -0.188 (0.035) | -0.180 (0.015) |
| distance to the next line across, 0.3 W (um) | 66.1 (3.0) | 59.3 (1.2) | 57.0 (1.7) | 61.5 (1.9) |
| diameter of a closed cell at 0.3 W (um) | 39.9 (7.6) | 43.7 (1.7) | 39.5 (1.1) | 43.7 (0.0) |
| floor level (W) | 0.072 (0.016) | 0.140 (0.017) | 0.185 (0.014) | 0.125 (0.017) |
| grain of the floor (W) | 0.021 (0.010) | 0.028 (0.008) | 0.055 (0.002) | 0.024 (0.005) |
| black pixels, share | 0.213 (0.029) | 0.176 (0.016) | 0.114 (0.015) | 0.187 (0.010) |
| specks per mm2 at 0.4 W | 92 (13) | 81 (4) | 98 (10) | 94 (19) |
| free ends (0.4 W) with a line of the other slab ahead within 30 um | 0.355 (0.036) | 0.404 (0.031) | 0.387 (0.034) | 0.360 (0.007) |
| free ends with a line of the other slab within 30 um sideways | 0.337 (0.038) | 0.407 (0.028) | 0.391 (0.035) | 0.357 (0.007) |

### Zeiss PLEX Elite, deep

| quantity | real: AROMA (n 109) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.001 (0.001) | 0.267 (0.049) | 0.057 (0.014) | 0.086 (0.030) |
| closed share on the native grid, cut 0.25 W | 0.057 (0.065) | 0.776 (0.031) | 0.680 (0.031) | 0.644 (0.024) |
| closed share, cut 0.3 W | 0.014 (0.018) | 0.746 (0.030) | 0.592 (0.033) | 0.478 (0.050) |
| closed share, cut 0.4 W | 0.001 (0.001) | 0.169 (0.034) | 0.037 (0.013) | 0.072 (0.015) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.053 (0.056) | 0.536 (0.045) | 0.297 (0.076) | 0.198 (0.062) |
| cut below which half of the ground is closed (W) | under 0.2 (not half closed at 0.2 W in 106 of 109) | 0.360 (0.004) | 0.312 (0.006) | 0.294 (0.013) |
| length of line at 0.2 W (mm/mm2) | 17.1 (1.6) | 19.5 (1.5) | 18.7 (1.8) | 17.2 (0.1) |
| length of line at 0.3 W | 13.3 (1.5) | 17.9 (1.2) | 16.8 (1.3) | 15.4 (0.1) |
| length of line at 0.4 W | 10.1 (1.3) | 13.7 (0.6) | 12.7 (0.7) | 11.8 (0.0) |
| length of line at 0.5 W | 7.2 (1.0) | 9.1 (0.3) | 8.1 (0.5) | 8.2 (0.3) |
| free ends per mm of line at 0.3 W | 20.5 (3.3) | 3.8 (0.7) | 6.3 (1.0) | 5.7 (0.3) |
| free ends per mm of line at 0.4 W | 31.2 (3.6) | 16.4 (1.7) | 22.2 (1.9) | 17.6 (0.7) |
| largest piece, share of the length, 0.3 W | 0.041 (0.014) | 0.951 (0.018) | 0.736 (0.248) | 0.693 (0.342) |
| unbroken run that holds a point of the line, 0.4 W (um) | 83 (9) | 138 (12) | 122 (8) | 134 (6) |
| median run, 0.4 W (um) | 24 (3) | 40 (3) | 34 (2) | 36 (3) |
| median gap along a strand, 0.4 W (um) | 20 (2) | 10 (0) | 15 (5) | 20 (0) |
| length in links / spurs / islands, 0.3 W | 0.16 / 0.44 / 0.40 | 0.77 / 0.21 / 0.02 | 0.59 / 0.35 / 0.06 | 0.70 / 0.25 / 0.05 |
| length in links / spurs / islands, 0.4 W | 0.05 / 0.27 / 0.69 | 0.30 / 0.48 / 0.24 | 0.15 / 0.46 / 0.38 | 0.26 / 0.47 / 0.26 |
| beading: SD from pixel to pixel over the mean | 0.327 (0.020) | 0.242 (0.007) | 0.246 (0.007) | 0.245 (0.003) |
| beading: autocorrelation at 1 px | 0.428 (0.019) | 0.338 (0.008) | 0.346 (0.008) | 0.360 (0.008) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.513 (0.016) | 0.573 (0.007) | 0.556 (0.008) | 0.576 (0.004) |
| its SD between lines (W) | 0.110 (0.009) | 0.072 (0.003) | 0.083 (0.006) | 0.093 (0.008) |
| its SD along a line over 90 um and more (W) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| its SD from pixel to pixel (W) | 0.169 (0.007) | 0.139 (0.002) | 0.137 (0.003) | 0.141 (0.003) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.260 (0.034; n 100) | 0.373 (0.019) | 0.348 (0.024) | 0.312 (0.004) |
| free ends per mm at that cut | 17.0 (1.8; n 100) | 12.1 (3.6) | 12.3 (4.7) | 6.9 (0.0) |
| largest piece at that cut | 0.060 (0.030; n 100) | 0.237 (0.224) | 0.124 (0.134) | 0.549 (0.234) |
| closed share at that cut | 0.056 (0.040; n 100) | 0.382 (0.137) | 0.268 (0.120) | 0.423 (0.036) |
| closed share at that cut after a 3 x 3 closing | 0.509 (0.035; n 100) | 0.631 (0.042) | 0.572 (0.022) | 0.540 (0.034) |
| closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's) | 0.001 (0.002; n 100) | 0.000 (0.000) | 0.001 (0.001) | 0.009 (0.001) |
| the same after a 3 x 3 closing | 0.062 (0.053; n 100) | 0.008 (0.008) | 0.009 (0.008) | 0.037 (0.006) |
| length in links where 14 mm/mm2 are seen | 0.165 (0.032; n 32) | 0.315 (0.090) | 0.290 (0.096) | 0.528 (0.015) |
| length in islands where 14 mm/mm2 are seen | 0.416 (0.053; n 32) | 0.225 (0.066) | 0.267 (0.077) | 0.132 (0.012) |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.469 (0.020; n 32) | 0.599 (0.016) | 0.580 (0.020) | 0.539 (0.001) |
| tracer (0.25 W): length (mm/mm2) | 15.1 (1.6) | 19.1 (1.4) | 18.1 (1.6) | 16.5 (0.1) |
| tracer: free ends per mm | 16.10 (3.13) | 1.71 (0.35) | 3.12 (0.57) | 3.28 (0.22) |
| tracer: links / spurs / islands | 0.27 / 0.46 / 0.26 | 0.89 / 0.11 / 0.01 | 0.76 / 0.21 / 0.02 | 0.81 / 0.17 / 0.02 |
| tracer: fork pixels per mm | 4.09 (0.79) | 8.24 (0.45) | 6.97 (0.44) | 7.27 (0.14) |
| tracer: ground inside cells of the redrawn net | 0.042 (0.049) | 0.853 (0.018) | 0.814 (0.033) | 0.778 (0.045) |
| alignment between strands in 300 um blocks, 0.3 W | 0.209 (0.080) | -0.115 (0.120) | 0.142 (0.102) | -0.229 (0.049) |
| distance to the next line across, 0.3 W (um) | 64.0 (3.2) | 65.1 (3.8) | 62.3 (3.0) | 77.7 (0.4) |
| diameter of a closed cell at 0.3 W (um) | 31.9 (5.5) | 81.0 (7.5) | 68.2 (3.1) | 74.4 (0.6) |
| floor level (W) | 0.052 (0.013) | 0.017 (0.007) | 0.018 (0.009) | 0.008 (0.000) |
| grain of the floor (W) | 0.020 (0.011) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| black pixels, share | 0.268 (0.031) | 0.427 (0.035) | 0.423 (0.041) | 0.463 (0.003) |
| specks per mm2 at 0.4 W | 70 (11) | 18 (5) | 29 (8) | 30 (2) |
| free ends (0.4 W) with a line of the other slab ahead within 30 um | 0.429 (0.036) | 0.465 (0.019) | 0.491 (0.017) | 0.445 (0.050) |
| free ends with a line of the other slab within 30 um sideways | 0.380 (0.029) | 0.456 (0.011) | 0.479 (0.015) | 0.422 (0.015) |

### Optovue AngioVue, superficial (real: ROSE-1, numbers only)

| quantity | real: ROSE-1 (n 30) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.467 (0.079) | 0.434 (0.086) | 0.294 (0.182) |
| closed share on the native grid, cut 0.25 W | 0.500 (0.196) | 0.852 (0.017) | 0.817 (0.022) | 0.801 (0.001) |
| closed share, cut 0.3 W | 0.199 (0.121) | 0.833 (0.023) | 0.810 (0.029) | 0.682 (0.131) |
| closed share, cut 0.4 W | 0.009 (0.007) | 0.462 (0.081) | 0.436 (0.083) | 0.295 (0.160) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.175 (0.122) | 0.693 (0.050) | 0.714 (0.035) | 0.458 (0.143) |
| cut below which half of the ground is closed (W) | 0.250 (0.021; under 0.2 in 5 of 30) | 0.394 (0.013) | 0.389 (0.012) | 0.345 (0.042) |
| length of line at 0.2 W (mm/mm2) | 21.3 (1.7) | 23.4 (0.9) | 25.0 (0.8) | 22.0 (0.2) |
| length of line at 0.3 W | 16.4 (2.1) | 21.5 (1.0) | 22.5 (1.1) | 18.4 (1.6) |
| length of line at 0.4 W | 11.6 (1.9) | 15.6 (1.0) | 15.9 (1.1) | 13.0 (2.2) |
| length of line at 0.5 W | 7.6 (1.3) | 9.7 (0.6) | 9.6 (0.6) | 8.6 (1.9) |
| free ends per mm of line at 0.3 W | 14.9 (5.1) | 5.0 (0.9) | 6.6 (1.2) | 8.9 (3.3) |
| free ends per mm of line at 0.4 W | 29.7 (4.2) | 18.8 (1.6) | 22.7 (2.5) | 20.4 (5.7) |
| largest piece, share of the length, 0.3 W | 0.190 (0.112) | 0.925 (0.135) | 0.906 (0.163) | 0.553 (0.516) |
| unbroken run that holds a point of the line, 0.4 W (um) | 172 (29) | 236 (18) | 225 (28) | 221 (28) |
| median run, 0.4 W (um) | 20 (2) | 30 (2) | 27 (4) | 27 (4) |
| median gap along a strand, 0.4 W (um) | 20 (2) | 20 (3) | 20 (3) | 20 (0) |
| length in links / spurs / islands, 0.3 W | 0.39 / 0.40 / 0.21 | 0.74 / 0.22 / 0.03 | 0.69 / 0.26 / 0.05 | 0.62 / 0.29 / 0.08 |
| length in links / spurs / islands, 0.4 W | 0.24 / 0.33 / 0.42 | 0.46 / 0.33 / 0.20 | 0.47 / 0.32 / 0.24 | 0.47 / 0.29 / 0.24 |
| beading: SD from pixel to pixel over the mean | 0.197 (0.011) | 0.156 (0.003) | 0.159 (0.004) | 0.164 (0.002) |
| beading: autocorrelation at 1 px | 0.337 (0.019) | 0.283 (0.017) | 0.274 (0.012) | 0.315 (0.004) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.520 (0.023) | 0.555 (0.006) | 0.550 (0.008) | 0.540 (0.040) |
| its SD between lines (W) | 0.151 (0.010) | 0.129 (0.007) | 0.134 (0.010) | 0.132 (0.002) |
| its SD along a line over 90 um and more (W) | 0.000 (0.007) | 0.000 (0.017) | 0.027 (0.017) | 0.000 (0.000) |
| its SD from pixel to pixel (W) | 0.104 (0.005) | 0.087 (0.002) | 0.088 (0.002) | 0.089 (0.006) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.326 (0.042) | 0.411 (0.016) | 0.414 (0.015) | 0.364 (0.039) |
| free ends per mm at that cut | 20.0 (1.5) | 20.1 (1.3) | 24.0 (1.1) | 15.7 (0.4) |
| largest piece at that cut | 0.110 (0.042) | 0.192 (0.069) | 0.160 (0.027) | 0.253 (0.175) |
| closed share at that cut | 0.089 (0.035) | 0.407 (0.028) | 0.369 (0.022) | 0.406 (0.046) |
| closed share at that cut after a 3 x 3 closing | 0.536 (0.062) | 0.658 (0.036) | 0.666 (0.030) | 0.574 (0.021) |
| closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's) | 0.010 (0.007) | 0.071 (0.025) | 0.071 (0.023) | 0.157 (0.014) |
| the same after a 3 x 3 closing | 0.170 (0.049) | 0.265 (0.040) | 0.264 (0.020) | 0.306 (0.006) |
| length in links where 14 mm/mm2 are seen | 0.312 (0.026; n 25) | 0.423 (0.022) | 0.420 (0.038) | 0.488 (0.042) |
| length in islands where 14 mm/mm2 are seen | 0.323 (0.031; n 25) | 0.252 (0.011) | 0.264 (0.014) | 0.212 (0.013) |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.612 (0.010; n 25) | 0.711 (0.004) | 0.712 (0.007) | 0.677 (0.004) |
| tracer (0.25 W): length (mm/mm2) | 18.9 (2.0) | 23.0 (0.9) | 24.4 (0.9) | 20.8 (0.9) |
| tracer: free ends per mm | 10.09 (4.35) | 2.37 (0.25) | 3.37 (0.54) | 4.68 (1.82) |
| tracer: links / spurs / islands | 0.53 / 0.36 / 0.11 | 0.85 / 0.14 / 0.01 | 0.82 / 0.16 / 0.02 | 0.77 / 0.21 / 0.03 |
| tracer: fork pixels per mm | 6.00 (1.07) | 9.32 (0.57) | 9.75 (0.65) | 8.50 (0.80) |
| tracer: ground inside cells of the redrawn net | 0.659 (0.239) | 0.858 (0.017) | 0.852 (0.021) | 0.838 (0.026) |
| alignment between strands in 300 um blocks, 0.3 W | 0.187 (0.105) | -0.002 (0.113) | -0.013 (0.111) | -0.113 (0.094) |
| distance to the next line across, 0.3 W (um) | 60.0 (3.0) | 57.1 (2.7) | 50.2 (1.0) | 60.0 (0.0) |
| diameter of a closed cell at 0.3 W (um) | 40.5 (5.6) | 45.9 (3.1) | 38.6 (2.3) | 46.5 (2.8) |
| floor level (W) | 0.141 (0.016) | 0.118 (0.023) | 0.174 (0.025) | 0.094 (0.010) |
| grain of the floor (W) | 0.042 (0.006) | 0.007 (0.005) | 0.021 (0.011) | 0.007 (0.000) |
| black pixels, share | 0.010 (0.002) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| specks per mm2 at 0.4 W | 103 (16) | 46 (9) | 70 (13) | 74 (26) |
| free ends (0.4 W) with a line of the other slab ahead within 30 um | 0.529 (0.018) | 0.538 (0.029) | 0.567 (0.015) | 0.514 (0.009) |
| free ends with a line of the other slab within 30 um sideways | 0.466 (0.031) | 0.533 (0.021) | 0.559 (0.013) | 0.511 (0.010) |

### Optovue AngioVue, deep (real: ROSE-1, numbers only)

| quantity | real: ROSE-1 (n 30) | chain, lobules (n 8) | chain, sprouts (n 8) | chain, units (n 2) |
|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.049 (0.038) | 0.802 (0.033) | 0.782 (0.032) | 0.750 (0.019) |
| closed share on the native grid, cut 0.25 W | 0.667 (0.120) | 0.789 (0.039) | 0.757 (0.048) | 0.784 (0.037) |
| closed share, cut 0.3 W | 0.403 (0.174) | 0.798 (0.037) | 0.774 (0.042) | 0.789 (0.033) |
| closed share, cut 0.4 W | 0.057 (0.053) | 0.792 (0.032) | 0.774 (0.029) | 0.739 (0.009) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.698 (0.176) | 0.760 (0.044) | 0.717 (0.056) | 0.748 (0.031) |
| cut below which half of the ground is closed (W) | 0.282 (0.031) | 0.500 (0.012) | 0.484 (0.012) | 0.464 (0.002) |
| length of line at 0.2 W (mm/mm2) | 24.4 (0.9) | 25.9 (0.9) | 27.6 (0.9) | 25.2 (0.2) |
| length of line at 0.3 W | 20.4 (1.6) | 25.5 (0.9) | 27.1 (0.9) | 24.5 (0.0) |
| length of line at 0.4 W | 16.1 (1.8) | 22.8 (0.8) | 23.5 (1.0) | 21.1 (0.3) |
| length of line at 0.5 W | 11.6 (1.7) | 16.9 (0.7) | 16.9 (0.8) | 15.4 (0.4) |
| free ends per mm of line at 0.3 W | 12.9 (3.1) | 1.5 (0.1) | 1.6 (0.2) | 2.2 (0.3) |
| free ends per mm of line at 0.4 W | 24.8 (5.9) | 5.0 (0.5) | 5.9 (0.7) | 6.8 (0.9) |
| largest piece, share of the length, 0.3 W | 0.299 (0.194) | 0.993 (0.003) | 0.994 (0.003) | 0.987 (0.005) |
| unbroken run that holds a point of the line, 0.4 W (um) | 106 (12) | 225 (11) | 215 (11) | 203 (18) |
| median run, 0.4 W (um) | 30 (4) | 74 (4) | 67 (4) | 60 (4) |
| median gap along a strand, 0.4 W (um) | 10 (4) | 10 (0) | 10 (0) | 10 (0) |
| length in links / spurs / islands, 0.3 W | 0.48 / 0.40 / 0.10 | 0.91 / 0.08 / 0.00 | 0.91 / 0.09 / 0.00 | 0.89 / 0.11 / 0.00 |
| length in links / spurs / islands, 0.4 W | 0.20 / 0.44 / 0.35 | 0.77 / 0.20 / 0.02 | 0.75 / 0.22 / 0.03 | 0.70 / 0.27 / 0.03 |
| beading: SD from pixel to pixel over the mean | 0.251 (0.017) | 0.171 (0.003) | 0.171 (0.003) | 0.173 (0.001) |
| beading: autocorrelation at 1 px | 0.277 (0.022) | 0.292 (0.017) | 0.281 (0.009) | 0.315 (0.002) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.561 (0.030) | 0.643 (0.005) | 0.627 (0.004) | 0.637 (0.003) |
| its SD between lines (W) | 0.101 (0.011) | 0.066 (0.003) | 0.073 (0.004) | 0.087 (0.011) |
| its SD along a line over 90 um and more (W) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| its SD from pixel to pixel (W) | 0.142 (0.006) | 0.110 (0.001) | 0.107 (0.002) | 0.110 (0.001) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.423 (0.038) | 0.531 (0.011) | 0.528 (0.011) | 0.508 (0.006) |
| free ends per mm at that cut | 28.4 (1.8) | 23.8 (1.7) | 27.8 (1.9) | 20.2 (0.3) |
| largest piece at that cut | 0.039 (0.026) | 0.069 (0.057) | 0.057 (0.016) | 0.140 (0.010) |
| closed share at that cut | 0.042 (0.012) | 0.372 (0.040) | 0.264 (0.043) | 0.225 (0.053) |
| closed share at that cut after a 3 x 3 closing | 0.616 (0.075) | 0.601 (0.057) | 0.573 (0.041) | 0.553 (0.019) |
| closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's) | 0.070 (0.018) | 0.533 (0.051) | 0.414 (0.055) | 0.386 (0.055) |
| the same after a 3 x 3 closing | 0.685 (0.073) | 0.726 (0.043) | 0.697 (0.039) | 0.641 (0.016) |
| length in links where 14 mm/mm2 are seen | 0.146 (0.029) | - | - | - |
| length in islands where 14 mm/mm2 are seen | 0.478 (0.042) | - | - | - |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.581 (0.020) | - | - | - |
| tracer (0.25 W): length (mm/mm2) | 22.4 (1.3) | 25.8 (0.9) | 27.5 (0.9) | 25.0 (0.2) |
| tracer: free ends per mm | 8.50 (1.68) | 1.29 (0.09) | 1.25 (0.10) | 1.57 (0.13) |
| tracer: links / spurs / islands | 0.64 / 0.31 / 0.05 | 0.93 / 0.07 / 0.00 | 0.92 / 0.07 / 0.00 | 0.92 / 0.08 / 0.00 |
| tracer: fork pixels per mm | 8.54 (0.80) | 11.99 (0.45) | 12.40 (0.45) | 11.93 (0.11) |
| tracer: ground inside cells of the redrawn net | 0.695 (0.125) | 0.899 (0.009) | 0.902 (0.007) | 0.888 (0.013) |
| alignment between strands in 300 um blocks, 0.3 W | 0.060 (0.104) | -0.193 (0.019) | -0.158 (0.026) | -0.213 (0.031) |
| distance to the next line across, 0.3 W (um) | 53.1 (2.8) | 52.3 (2.2) | 49.5 (1.0) | 55.1 (2.7) |
| diameter of a closed cell at 0.3 W (um) | 35.2 (2.6) | 40.9 (3.3) | 37.8 (2.4) | 41.7 (0.0) |
| floor level (W) | 0.190 (0.014) | 0.183 (0.029) | 0.220 (0.027) | 0.168 (0.000) |
| grain of the floor (W) | 0.052 (0.007) | 0.014 (0.007) | 0.031 (0.012) | 0.015 (0.001) |
| black pixels, share | 0.007 (0.002) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| specks per mm2 at 0.4 W | 88 (22) | 3 (1) | 5 (1) | 17 (5) |
| free ends (0.4 W) with a line of the other slab ahead within 30 um | 0.426 (0.048) | 0.473 (0.019) | 0.492 (0.019) | 0.417 (0.039) |
| free ends with a line of the other slab within 30 um sideways | 0.386 (0.054) | 0.474 (0.031) | 0.511 (0.021) | 0.422 (0.042) |

### Optovue AngioVue, regions of 0.9 mm beside the fovea, superficial

| quantity | real: Giarratano 1 to 30 (n 24) | real: ROSE-1 (n 111) | chain, lobules (n 32) | chain, sprouts (n 32) | chain, units (n 8) |
|---|---|---|---|---|---|
| share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W) | 0.039 (0.035) | 0.001 (0.013) | 0.374 (0.155) | 0.305 (0.178) | 0.209 (0.110) |
| closed share on the native grid, cut 0.25 W | 0.659 (0.102) | 0.373 (0.183) | 0.751 (0.050) | 0.767 (0.048) | 0.694 (0.091) |
| closed share, cut 0.3 W | 0.525 (0.152) | 0.119 (0.125) | 0.714 (0.064) | 0.736 (0.055) | 0.622 (0.172) |
| closed share, cut 0.4 W | 0.064 (0.048) | 0.003 (0.009) | 0.335 (0.161) | 0.341 (0.171) | 0.186 (0.110) |
| closed share, cut 0.4 W, after a 3 x 3 closing | 0.505 (0.124) | 0.110 (0.132) | 0.562 (0.108) | 0.614 (0.083) | 0.349 (0.147) |
| cut below which half of the ground is closed (W) | 0.305 (0.031) | 0.216 (0.022; under 0.2 in 33 of 111) | 0.374 (0.030) | 0.373 (0.026) | 0.339 (0.038) |
| length of line at 0.2 W (mm/mm2) | 24.2 (1.4) | 20.7 (2.1) | 23.1 (1.2) | 24.5 (1.3) | 21.9 (1.4) |
| length of line at 0.3 W | 20.8 (1.5) | 16.4 (2.3) | 21.5 (1.5) | 22.6 (1.8) | 18.9 (1.9) |
| length of line at 0.4 W | 15.6 (1.1) | 11.8 (2.1) | 15.9 (1.8) | 16.2 (2.0) | 14.2 (1.5) |
| length of line at 0.5 W | 10.6 (0.8) | 7.9 (1.5) | 10.2 (1.4) | 10.1 (1.4) | 9.9 (0.9) |
| free ends per mm of line at 0.3 W | 9.1 (1.6) | 14.9 (5.4) | 4.4 (1.5) | 6.3 (2.2) | 6.8 (2.5) |
| free ends per mm of line at 0.4 W | 20.7 (2.6) | 27.4 (5.0) | 17.2 (3.7) | 20.6 (4.5) | 15.2 (2.9) |
| largest piece, share of the length, 0.3 W | 0.831 (0.200) | 0.465 (0.173) | 0.923 (0.052) | 0.898 (0.066) | 0.863 (0.188) |
| unbroken run that holds a point of the line, 0.4 W (um) | 162 (34) | 183 (43) | 238 (38) | 224 (44) | 229 (53) |
| median run, 0.4 W (um) | 30 (3) | 22 (4) | 34 (6) | 30 (6) | 30 (5) |
| median gap along a strand, 0.4 W (um) | 20 (5) | 20 (3) | 17 (5) | 20 (5) | 20 (5) |
| length in links / spurs / islands, 0.3 W | 0.63 / 0.30 / 0.08 | 0.39 / 0.39 / 0.20 | 0.75 / 0.21 / 0.02 | 0.69 / 0.26 / 0.04 | 0.70 / 0.22 / 0.06 |
| length in links / spurs / islands, 0.4 W | 0.34 / 0.40 / 0.29 | 0.26 / 0.33 / 0.41 | 0.46 / 0.32 / 0.20 | 0.46 / 0.32 / 0.24 | 0.52 / 0.27 / 0.20 |
| beading: SD from pixel to pixel over the mean | 0.188 (0.019) | 0.194 (0.019) | 0.156 (0.009) | 0.158 (0.010) | 0.164 (0.018) |
| beading: autocorrelation at 1 px | 0.332 (0.036) | 0.347 (0.037) | 0.295 (0.026) | 0.278 (0.032) | 0.344 (0.023) |
| brightness of the lines (strands of 0.3 W and more; W) | 0.575 (0.018) | 0.544 (0.028) | 0.578 (0.017) | 0.571 (0.020) | 0.588 (0.022) |
| its SD between lines (W) | 0.140 (0.017) | 0.159 (0.021) | 0.143 (0.015) | 0.142 (0.017) | 0.145 (0.022) |
| its SD along a line over 90 um and more (W) | 0.000 (0.011) | 0.000 (0.021) | 0.000 (0.020) | 0.035 (0.025) | 0.000 (0.019) |
| its SD from pixel to pixel (W) | 0.109 (0.008) | 0.105 (0.008) | 0.091 (0.005) | 0.091 (0.006) | 0.097 (0.010) |
| cut at which 15 mm/mm2 of line are seen (W) | 0.411 (0.025) | 0.331 (0.045; n 108) | 0.416 (0.028) | 0.419 (0.027) | 0.386 (0.036) |
| free ends per mm at that cut | 22.7 (2.9) | 19.6 (2.7; n 108) | 20.2 (1.9) | 25.3 (2.6) | 15.2 (2.4) |
| largest piece at that cut | 0.325 (0.109) | 0.354 (0.116; n 108) | 0.542 (0.141) | 0.470 (0.101) | 0.595 (0.196) |
| closed share at that cut | 0.051 (0.033) | 0.053 (0.047; n 108) | 0.248 (0.083) | 0.200 (0.102) | 0.263 (0.077) |
| closed share at that cut after a 3 x 3 closing | 0.459 (0.070) | 0.429 (0.083; n 108) | 0.491 (0.063) | 0.540 (0.073) | 0.429 (0.089) |
| length in links where 14 mm/mm2 are seen | 0.282 (0.068) | 0.320 (0.054; n 89) | 0.412 (0.066) | 0.395 (0.079) | 0.469 (0.099) |
| length in islands where 14 mm/mm2 are seen | 0.350 (0.056) | 0.321 (0.050; n 89) | 0.257 (0.039) | 0.278 (0.043) | 0.206 (0.053) |
| brightness in a gap over the runs beside it, where 14 mm/mm2 are seen | 0.646 (0.030) | 0.611 (0.025; n 89) | 0.708 (0.012) | 0.707 (0.011) | 0.674 (0.013) |
| tracer (0.25 W): length (mm/mm2) | 22.8 (1.6) | 18.7 (2.3) | 22.8 (1.3) | 24.2 (1.5) | 21.0 (1.7) |
| tracer: free ends per mm | 5.95 (1.24) | 9.77 (4.39) | 2.11 (0.60) | 3.37 (0.94) | 3.68 (1.55) |
| tracer: links / spurs / islands | 0.73 / 0.24 / 0.03 | 0.53 / 0.36 / 0.11 | 0.86 / 0.13 / 0.01 | 0.80 / 0.17 / 0.02 | 0.79 / 0.18 / 0.02 |
| tracer: fork pixels per mm | 8.55 (1.04) | 5.65 (1.21) | 8.94 (0.85) | 9.19 (1.00) | 8.37 (1.24) |
| tracer: ground inside cells of the redrawn net | 0.567 (0.094) | 0.258 (0.158) | 0.650 (0.071) | 0.642 (0.083) | 0.515 (0.119) |
| alignment between strands in 300 um blocks, 0.3 W | 0.120 (0.164) | 0.194 (0.217) | -0.102 (0.158) | 0.138 (0.133) | -0.168 (0.173) |
| distance to the next line across, 0.3 W (um) | 56.5 (3.2) | 60.0 (3.7) | 57.0 (3.0) | 49.7 (1.5) | 62.0 (3.9) |
| diameter of a closed cell at 0.3 W (um) | 40.9 (5.4) | 36.9 (10.7) | 46.6 (5.8) | 40.1 (4.0) | 47.2 (3.3) |
| floor level (W) | 0.188 (0.018) | 0.143 (0.019) | 0.118 (0.027) | 0.175 (0.032) | 0.101 (0.014) |
| grain of the floor (W) | 0.048 (0.004) | 0.042 (0.006) | 0.007 (0.005) | 0.022 (0.013) | 0.007 (0.003) |
| black pixels, share | 0.009 (0.001) | 0.010 (0.004) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| specks per mm2 at 0.4 W | 76 (11) | 93 (22) | 38 (19) | 56 (22) | 50 (25) |

## 8. Two acquisitions of the same tissue

| pair | what differs between A and B | pairs used |
|---|---|---|
| OCTAGON, Triton | A the 3 mm scan (9.4 um per pixel), B the 6 mm scan of the same eye (18.8 um) | 33 of 36 eyes (3 left out: correlation after registration under 0.6) |
| Cardiff, Triton | the same eye in two sessions weeks apart, both 3 mm, 9.4 um | 34 eyes, 74 pairs (one line per eye) |
| AROMA, PLEX Elite | A the 3 mm scan (10 um), B the 6 mm scan (12 um) 26 to 531 s later (median 61 s), both graded Good | 30 of 62 pairs (stopped for time) |
| the chain | seeds 1 and 2 of one network: the same simulated tissue, another speckle and noise, the same grid | 18 networks on each device |

A is the reference; B is brought to its grid (similarity and a quadratic warp, `code/pairs.py`). The found
inventory of pairs is in the log (08:42): the AROMA pairs are not named in the inventory of the data. In
reserve and not used: overlapping fields of OCTA-Mosaicking, the repeated B-scans of the MGH volume.

![what one acquisition shows and the other does not](sheets/chart_pairs.png)

### 8.1 Which share of the length is in one and not in the other

Superficial slab; "A not in B": the share of the length of the lines of A at 0.4 W that has no line of B
at 0.25 W within 15 um across, 0.75 px along and 30 degrees.

| quantity | OCTAGON, Triton 3 and 6 mm, superficial (n 33) | AROMA, PLEX Elite 3 and 6 mm, superficial (n 30) | Cardiff, Triton 3 mm, sessions weeks apart, superficial (n 34) | chain, Triton, two seeds, superficial (n 18) | chain, PLEX Elite, two seeds, superficial (n 18) | chain, AngioVue, two seeds, superficial (n 18) |
|---|---|---|---|---|---|---|
| correlation of the pictures smoothed with 20 um | 0.863 (0.073) | 0.835 (0.029) | 0.825 (0.072) | 0.982 (0.003) | 0.959 (0.006) | 0.989 (0.002) |
| distance between the centre lines of the wide vessels (um) | 9.7 (3.5) | 8.0 (2.0) | 9.5 (4.0) | 4.5 (0.5) | 4.9 (5.6) | 3.3 (1.1) |
| length of line of A at 0.4 W (mm/mm2) | 11.2 (1.7) | 10.3 (1.1) | 18.4 (1.7) | 18.4 (1.6) | 14.2 (0.8) | 15.5 (1.4) |
| A not in B | 0.416 (0.107) | 0.230 (0.048) | 0.315 (0.104) | 0.113 (0.027) | 0.167 (0.020) | 0.081 (0.021) |
| the same for B moved by 150 um (what is unmatched when B is another tissue) | 0.831 (0.021) | 0.749 (0.010) | 0.791 (0.016) | 0.790 (0.021) | 0.779 (0.015) | 0.773 (0.020) |
| A not in A sampled as B is (sampling alone) | 0.137 (0.014) | 0.032 (0.004) | - | 0.123 (0.024) | 0.029 (0.003) | - |
| A sampled as B is, not in B (the same sampling, another acquisition) | 0.424 (0.103) | 0.224 (0.048) | - | 0.131 (0.033) | 0.164 (0.021) | - |
| A at 0.4 W, B at 0.4 W | 0.573 (0.099) | 0.283 (0.046) | 0.387 (0.101) | 0.208 (0.026) | 0.304 (0.024) | 0.205 (0.022) |
| lines of 0.4 to 0.5 W in A | 0.552 (0.093) | 0.349 (0.057) | 0.430 (0.095) | 0.151 (0.042) | 0.250 (0.028) | 0.132 (0.032) |
| lines of 0.5 to 0.65 W in A | 0.436 (0.104) | 0.268 (0.053) | 0.371 (0.111) | 0.149 (0.036) | 0.178 (0.024) | 0.094 (0.025) |
| lines above 0.65 W in A | 0.196 (0.140) | 0.109 (0.043) | 0.267 (0.114) | 0.082 (0.017) | 0.097 (0.013) | 0.033 (0.009) |

Deep slab:

| quantity | OCTAGON, Triton 3 and 6 mm, deep (n 33) | AROMA, PLEX Elite 3 and 6 mm, deep (n 30) | chain, Triton, two seeds, deep (n 18) | chain, PLEX Elite, two seeds, deep (n 18) | chain, AngioVue, two seeds, deep (n 18) |
|---|---|---|---|---|---|
| length of line of A at 0.4 W (mm/mm2) | 18.0 (2.1) | 10.1 (1.1) | 24.2 (1.4) | 13.1 (0.9) | 22.9 (1.2) |
| A not in B | 0.481 (0.083) | 0.308 (0.061) | 0.114 (0.015) | 0.079 (0.016) | 0.099 (0.012) |
| the same for B moved by 150 um (what is unmatched when B is another tissue) | 0.787 (0.013) | 0.739 (0.014) | 0.765 (0.016) | 0.826 (0.015) | 0.748 (0.014) |
| A not in A sampled as B is (sampling alone) | 0.171 (0.026) | 0.040 (0.006) | 0.124 (0.015) | 0.014 (0.003) | - |
| lines of 0.4 to 0.5 W in A | 0.576 (0.072) | 0.366 (0.063) | 0.146 (0.029) | 0.080 (0.021) | 0.119 (0.020) |
| lines above 0.65 W in A | 0.449 (0.091) | 0.290 (0.063) | 0.126 (0.014) | 0.095 (0.017) | 0.106 (0.011) |

Reading. Of the length of line that one real acquisition shows at 0.4 W, 23 % (PLEX Elite, a minute apart),
32 % (Triton, weeks apart) and 42 % (Triton, 3 mm against 6 mm) has no line in the other acquisition at
0.25 W; in the deep slab 31 % and 48 %. Another piece of tissue would give 75 to 83 %, the chain's two
acquisitions of one tissue give 8 to 17 %, and a scan against itself at the coarser pitch gives 14 %
(twice the pitch) and 3 % (1.2 times). Dim lines are missing more often than bright ones (0.35 to 0.55 of
the lines of 0.4 to 0.5 W against 0.11 to 0.27 of those above 0.65 W); the brightest lines cannot be absent,
so their 11 to 27 % is what registration and the method lose in the real pairs (the chain: 3 to 10 %).

What an error of registration adds, and the chain's own counterpart of a 3 mm and 6 mm pair:

| quantity | chain, Triton, superficial (n 18) | chain, Triton, deep (n 18) | chain, PLEX Elite, superficial (n 18) | chain, PLEX Elite, deep (n 18) |
|---|---|---|---|---|
| seed 1 as it is, seed 2 sampled as the 6 mm scan is | 0.166 (0.032) | 0.163 (0.021) | 0.167 (0.021) | 0.080 (0.016) |
| both seeds sampled as the 6 mm scan is | 0.132 (0.026) | 0.139 (0.017) | 0.165 (0.021) | 0.078 (0.015) |
| seed 2 moved by one pixel | 0.150 (0.028) | 0.159 (0.018) | 0.205 (0.023) | 0.108 (0.017) |
| seed 2 moved by two pixels | 0.423 (0.022) | 0.425 (0.013) | 0.441 (0.019) | 0.396 (0.013) |
| another tissue (seed 2 moved by 150 um) | 0.791 (0.020) | 0.765 (0.016) | 0.779 (0.014) | 0.826 (0.016) |

One pixel of error everywhere adds 4 points to the chain's 11 % on the Triton, two pixels 31 points. After
registration the centre lines of the wide vessels of the real pairs lie 8 to 10 um apart, where two
acquisitions that need no registration give 3 to 5 um: an error of about one pixel in places. So the
error of registration is worth some points of the real 23 to 42 %, not the most of it, and 8.2 takes it
out for the long stretches. The chain's own "3 mm against 6 mm" (seed 1 as it is, seed 2 at the 6 mm
pitch) leaves 17 % unmatched where OCTAGON leaves 42 %.

### 8.2 Of what kind: dots along a line, or whole segments

The unmatched pixels of A lie in pieces; and every stretch of A between two forks or ends that is 60 um or
longer is matched as a whole (less than 0.34 of it matched: missing as a whole; more than 0.8: present).

| quantity | OCTAGON, Triton 3 and 6 mm, superficial (n 33) | AROMA, PLEX Elite 3 and 6 mm, superficial (n 30) | Cardiff, Triton 3 mm, sessions weeks apart, superficial (n 34) | chain, Triton, two seeds, superficial (n 18) | chain, PLEX Elite, two seeds, superficial (n 18) | chain, AngioVue, two seeds, superficial (n 18) |
|---|---|---|---|---|---|---|
| unmatched length in pieces under 30 um | 0.581 (0.093) | 0.608 (0.060) | 0.548 (0.113) | 0.804 (0.061) | 0.655 (0.029) | 0.864 (0.047) |
| the same, B moved | 0.277 (0.039) | 0.226 (0.024) | 0.156 (0.036) | 0.141 (0.020) | 0.151 (0.014) | 0.212 (0.028) |
| unmatched length in pieces over 80 um | 0.112 (0.085) | 0.028 (0.023) | 0.123 (0.121) | 0.016 (0.012) | 0.008 (0.008) | 0.000 (0.007) |
| stretches of 60 um and more: length in stretches missing as wholes | 0.173 (0.143) | 0.050 (0.026) | 0.099 (0.126) | 0.005 (0.005) | 0.018 (0.008) | 0.003 (0.003) |
| length in stretches present as wholes | 0.410 (0.143) | 0.670 (0.093) | 0.431 (0.126) | 0.835 (0.066) | 0.763 (0.047) | 0.902 (0.035) |
| length in stretches matched in part | 0.397 (0.057) | 0.284 (0.077) | 0.463 (0.045) | 0.160 (0.063) | 0.219 (0.044) | 0.098 (0.033) |
| of the unmatched length in such stretches: in stretches missing as wholes | 0.421 (0.148) | 0.223 (0.066) | 0.269 (0.153) | 0.044 (0.031) | 0.117 (0.041) | 0.031 (0.031) |

(Synthetic references: a quarter of the segments taken out of B gives 0.64 in the last row, breaks of 40
um along every line of B give 0.16; "B moved" is another piece of tissue.)

In the real pairs 55 to 61 % of the unmatched length lies in pieces under 30 um and 3 to 12 % in pieces
over 80 um: mostly dots along lines that both acquisitions have. But 5 to 17 % of the length of the long
stretches is missing as a whole as B lies, where the chain's two seeds give 0.2 to 1.8 %. Before that is
read as segments that come and go, the error of registration has to be out: the centre lines of the wide
vessels lie 8 to 10 um apart after registration (3 to 5 um where nothing was registered) and the reach of
the matching is 15 um. So every long stretch was matched again with B at the best of 25 places within 19
um, each stretch choosing its own (`code/pairs_local.py`); "absent" is the share still missing then, over
the same share for another piece of tissue (the best of 25 places also finds 65 to 85 % of the stretches
of another piece of tissue in a bed this dense, so the raw share understates):

| quantity | OCTAGON, Triton 3 and 6 mm, superficial (n 15) | OCTAGON, Triton 3 and 6 mm, superficial, bright stretches all found (n 12) | OCTAGON, Triton 3 and 6 mm, deep (n 15) | OCTAGON, Triton 3 and 6 mm, deep, bright stretches all found (n 12) | Cardiff, Triton, weeks apart, superficial (n 34) | Cardiff, Triton, weeks apart, superficial, bright stretches all found (n 25) | AROMA, PLEX Elite 3 and 6 mm, superficial (n 25) | AROMA, PLEX Elite 3 and 6 mm, superficial, bright stretches all found (n 23) | AROMA, PLEX Elite 3 and 6 mm, deep (n 25) | AROMA, PLEX Elite 3 and 6 mm, deep, bright stretches all found (n 23) | chain, Triton, two seeds, superficial (n 18) | chain, Triton, two seeds, deep (n 18) | chain, PLEX Elite, two seeds, superficial (n 18) | chain, PLEX Elite, two seeds, deep (n 18) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stretches of 60 um and more of the line set of A at 0.4 W: share of its length | 0.492 (0.044) | 0.485 (0.045) | 0.525 (0.046) | 0.533 (0.050) | 0.530 (0.033) | 0.537 (0.033) | 0.590 (0.027) | 0.590 (0.027) | 0.627 (0.035) | 0.627 (0.037) | 0.527 (0.026) | 0.385 (0.034) | 0.574 (0.020) | 0.662 (0.026) |
| missing as wholes as B lies (less than 0.34 matched at 0.25 W) | 0.180 (0.139) | 0.164 (0.092) | 0.273 (0.137) | 0.246 (0.121) | 0.100 (0.116) | 0.086 (0.045) | 0.058 (0.029) | 0.058 (0.029) | 0.095 (0.056) | 0.095 (0.056) | 0.006 (0.005) | 0.006 (0.003) | 0.016 (0.007) | 0.002 (0.003) |
| missing as wholes after the best move of B within 19 um | 0.036 (0.063) | 0.034 (0.012) | 0.039 (0.024) | 0.039 (0.011) | 0.010 (0.022) | 0.009 (0.006) | 0.003 (0.003) | 0.003 (0.003) | 0.005 (0.006) | 0.005 (0.007) | 0.000 (0.002) | 0.000 (0.001) | 0.003 (0.002) | 0.000 (0.001) |
| the same for another tissue | 0.345 (0.090) | 0.342 (0.080) | 0.215 (0.041) | 0.187 (0.044) | 0.205 (0.039) | 0.207 (0.039) | 0.154 (0.043) | 0.162 (0.040) | 0.104 (0.039) | 0.107 (0.040) | 0.226 (0.061) | 0.167 (0.039) | 0.213 (0.046) | 0.359 (0.060) |
| absent: missing after the best move over the same for another tissue | 0.100 (0.122) | 0.097 (0.050) | 0.200 (0.097) | 0.184 (0.039) | 0.052 (0.101) | 0.042 (0.030) | 0.024 (0.024) | 0.024 (0.024) | 0.046 (0.093) | 0.040 (0.097) | 0.000 (0.007) | 0.000 (0.011) | 0.011 (0.010) | 0.000 (0.004) |
| displaced: missing as B lies, found after a move | 0.142 (0.103) | 0.122 (0.097) | 0.235 (0.122) | 0.206 (0.114) | 0.087 (0.096) | 0.078 (0.042) | 0.054 (0.028) | 0.054 (0.028) | 0.092 (0.054) | 0.092 (0.053) | 0.003 (0.005) | 0.006 (0.003) | 0.015 (0.006) | 0.002 (0.002) |
| present as wholes after the best move | 0.627 (0.115) | 0.658 (0.045) | 0.403 (0.084) | 0.433 (0.079) | 0.659 (0.105) | 0.675 (0.052) | 0.877 (0.035) | 0.877 (0.037) | 0.733 (0.085) | 0.733 (0.088) | 0.900 (0.047) | 0.894 (0.028) | 0.872 (0.031) | 0.956 (0.024) |
| unmatched share of those stretches as B lies | 0.336 (0.120) | 0.322 (0.081) | 0.478 (0.091) | 0.461 (0.080) | 0.288 (0.106) | 0.274 (0.049) | 0.184 (0.045) | 0.184 (0.047) | 0.304 (0.068) | 0.304 (0.068) | 0.090 (0.026) | 0.112 (0.017) | 0.119 (0.021) | 0.073 (0.017) |
| unmatched share after the best move | 0.174 (0.071) | 0.169 (0.016) | 0.264 (0.043) | 0.254 (0.034) | 0.148 (0.049) | 0.145 (0.020) | 0.072 (0.014) | 0.072 (0.015) | 0.126 (0.031) | 0.126 (0.031) | 0.054 (0.018) | 0.060 (0.011) | 0.072 (0.013) | 0.037 (0.011) |
| absent, stretches of 0.5 to 0.65 W | 0.135 (0.160) | 0.114 (0.112) | 0.226 (0.145) | 0.212 (0.095) | 0.062 (0.136) | 0.061 (0.066) | 0.034 (0.037) | 0.026 (0.037) | 0.095 (0.140) | 0.095 (0.145) | 0.000 (0.011) | 0.000 (0.030) | 0.006 (0.021) | 0.000 (0.005) |
| absent, stretches above 0.65 W | 0.000 (0.043) | 0.000 (0.010) | 0.153 (0.089) | 0.141 (0.071) | 0.026 (0.091) | 0.016 (0.014) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.076) | 0.000 (0.079) | 0.000 (0.000) | 0.000 (0.009) | 0.000 (0.010) | 0.000 (0.007) |

With the error of registration out, whole stretches that one acquisition has and the other lacks are
few, and they are the dim ones:

- Cardiff (one sampling, weeks apart): 10 % of the length of the long stretches is missing as wholes as B
  lies and 1.0 % (SD 2.2 between eyes) after the best move; nine tenths of the "missing" stretches were
  displaced. Corrected for chance that is 5 % absent (4 % in the 25 pairs whose brightest stretches are
  all found); the brightest stretches, which cannot be absent, give 2 to 3 % by the same estimate, the
  stretches of 0.5 to 0.65 W 6 %.
- OCTAGON (3 mm against 6 mm, the first 18 eyes): 18 % as B lies, 3.6 % after the best move, 10 % absent;
  the stretches above 0.65 W 0 %, those of 0.5 to 0.65 W 11 to 14 %, those of 0.4 to 0.5 W 25 to 32 % (few
  and noisy). The same 3 mm scans against themselves at the 6 mm pitch: 0 %. Deep slab: 20 %.
- AROMA (PLEX Elite, a minute apart, the first 25 pairs): 5.8 % as B lies, 0.3 % after the best move, 2.4
  % absent (SD 2.4). B is the fuller 6 mm export here and shows nearly all it has at 0.25 W, so this is
  the pair that is easiest to match.
- The chain's two seeds: 0 % on the Triton in both slabs, 1 % on the PLEX Elite. Speckle as the chain has
  it does not take a stretch of 60 um away.
- What differs lies mostly along stretches that both acquisitions hold: after the best move 15 % (Cardiff)
  and 17 % (OCTAGON) of the length of the long stretches is still unmatched, against 5 % in the chain's
  Triton pairs; in AROMA 7 %, which is what the chain's PLEX Elite pairs have (7 %).

So of the capillary length that is well seen in one single frame (stretches of 60 um and more at 0.4 W,
half to three fifths of the line set), 2 to 10 % is absent from another acquisition as whole stretches:
least a minute apart, more weeks apart, most between a 3 mm and a 6 mm scan. Along the stretches that are
there, two Triton acquisitions differ three times as much as the chain's two, two PLEX Elite acquisitions a
minute apart as much as the chain's.

### 8.3 Where

| quantity | OCTAGON, Triton 3 and 6 mm, superficial (n 33) | AROMA, PLEX Elite 3 and 6 mm, superficial (n 30) | Cardiff, Triton 3 mm, sessions weeks apart, superficial (n 34) | chain, Triton, two seeds, superficial (n 18) | chain, PLEX Elite, two seeds, superficial (n 18) | chain, AngioVue, two seeds, superficial (n 18) |
|---|---|---|---|---|---|---|
| 30 to 60 um from a wide vessel | 0.487 (0.101) | 0.272 (0.087) | 0.367 (0.116) | 0.089 (0.056) | 0.122 | 0.094 (0.020) |
| 60 to 120 um from a wide vessel | 0.454 (0.115) | 0.242 (0.064) | 0.358 (0.110) | 0.125 (0.029) | 0.206 (0.067) | 0.102 (0.027) |
| over 120 um from a wide vessel | 0.433 (0.107) | 0.246 (0.049) | 0.331 (0.105) | 0.122 (0.030) | 0.174 (0.023) | 0.089 (0.023) |
| 20 to 150 um from the zone | 0.353 (0.193) | 0.150 (0.102) | 0.237 | 0.077 (0.025) | 0.237 (0.047) | 0.058 (0.020) |
| 150 to 400 um from the zone | 0.422 (0.126) | 0.249 (0.070) | 0.309 (0.113) | 0.108 (0.029) | 0.170 (0.035) | 0.081 (0.027) |
| over 400 um from the zone | 0.443 (0.103) | 0.246 (0.049) | 0.337 (0.105) | 0.125 (0.030) | 0.178 (0.021) | 0.090 (0.022) |

Not beside the wide vessels in particular: the unmatched share is 0.03 to 0.05 higher within 60 um of a
wide vessel than far from one, in the three real sets. Not near the zone in particular either: 150 to 400
um from it the share is that of the rest of the ring (0.42 and 0.44, 0.31 and 0.34, 0.25 and 0.25); the
bin within 150 um of the zone lies almost wholly inside the inner edge of the ring and holds few pixels
(where it has any, the share is lower by about 0.1). What is missing is spread over the ring; it goes
with brightness, not with place: a line of 0.4 to 0.5 W is 1.6 to 3.2 times as likely to be missing in
the other acquisition as a line above 0.65 W (table of 8.1).

### 8.4 Does the beading repeat

| quantity | OCTAGON, Triton 3 and 6 mm, superficial (n 33) | AROMA, PLEX Elite 3 and 6 mm, superficial (n 30) | Cardiff, Triton 3 mm, sessions weeks apart, superficial (n 34) | chain, Triton, two seeds, superficial (n 18) | chain, PLEX Elite, two seeds, superficial (n 18) | chain, AngioVue, two seeds, superficial (n 18) |
|---|---|---|---|---|---|---|
| correlation of the beading of A and B | 0.183 (0.072) | 0.185 (0.042) | 0.239 (0.072) | 0.356 (0.024) | 0.315 (0.020) | 0.410 (0.020) |
| control: B read 5 px further along | -0.021 (0.021) | -0.007 (0.023) | -0.014 (0.022) | -0.008 (0.017) | -0.012 (0.022) | -0.002 (0.018) |
| A and A sampled as B is | 0.613 (0.022) | 0.959 (0.005) | - | 0.588 (0.023) | 0.936 (0.003) | - |
| SD of the beading of A (W) | 0.083 (0.006) | 0.097 (0.003) | 0.103 (0.027) | 0.094 (0.001) | 0.101 (0.003) | 0.081 (0.002) |
| SD of the beading of B (W) | 0.075 (0.005) | 0.088 (0.004) | 0.098 (0.006) | 0.086 (0.002) | 0.095 (0.002) | 0.075 (0.002) |

It does not. Along the lines that both acquisitions show, the brightness of one, less its running mean,
is correlated with that of the other at 0.18 to 0.24 in the real pairs, where a scan against its own
coarser sampling gives 0.61 (twice the pitch) and 0.96 (1.2 times the pitch). The chain's two acquisitions
are correlated at 0.32 to 0.41: about a third of its beading belongs to the tissue (crossings, overlaps,
the depth of a line in the slab) and comes again; in real pictures a fifth to a third does (0.18 over
0.61 on the Triton at two samplings, 0.24 at one sampling, 0.19 over 0.96 on the PLEX Elite). Most of the
beads of a real capillary are new in every acquisition.

### 8.5 What sampling alone does

A real 3 mm scan was sampled as the 6 mm scan samples (every second pixel on the Triton; a pitch 1.2 times
larger on the PLEX Elite) and enlarged again ("twin"), and measured like every picture, beside the real 6 mm
scan of the same eye on the same grid (B).

| quantity | A | twin | B |
|---|---|---|---|
| length of line at 0.3 W (mm/mm2) | 17.4 (1.6) | 16.5 (1.4) | 16.0 (2.7) |
| length of line at 0.4 W (mm/mm2) | 11.3 (1.7) | 10.5 (1.4) | 9.8 (2.2) |
| free ends per mm at 0.3 W | 16.9 (3.7) | 13.3 (2.2) | 12.4 (4.0) |
| free ends per mm at 0.4 W | 36.0 (5.0) | 27.8 (3.2) | 25.2 (3.6) |
| unbroken run that holds a point of the line, 0.4 W (um) | 151 (23) | 144 (20) | 147 (26) |
| closed share, native grid, 0.3 W | 0.320 (0.108) | 0.217 (0.077) | 0.197 (0.116) |
| closed share, native grid, 0.4 W | 0.029 (0.020) | 0.011 (0.010) | 0.009 (0.014) |
| closed share, the rater's rule | 0.018 (0.018) | 0.010 (0.008) | 0.010 (0.012) |
| floor level (W) | 0.178 (0.014) | 0.183 (0.014) | 0.194 (0.026) |
| grain of the floor (W) | 0.055 (0.003) | 0.026 (0.002) | 0.021 (0.002) |
| length in links, 0.3 W | 0.418 (0.066) | 0.459 (0.062) | 0.455 (0.099) |
| brightness on the crests kept at 0.3 W (W) | 0.452 (0.018) | 0.447 (0.017) | 0.441 (0.021) |

On the Triton the 6 mm scan is what the 3 mm scan becomes at the 6 mm pitch: the twin has the measures
of B. Twice the pitch takes a quarter of the free ends per mm away (36.0 -> 27.8 at 0.4 W; B 25.2), 5 to 7 %
of the length of line, half of the grain of the floor, and a third of the closed share at 0.3 W (0.320 ->
0.217; B 0.197). Coarser sampling does not close the bed and does not break it: it loses the short pieces.
Of the length that the 3 mm scan shows at 0.4 W, 14 % is not in its own twin at 0.25 W (the chain's
pictures: 12 %); at 1.2 times the pitch 3 %.

On the PLEX Elite the twin is the 3 mm scan again and the real 6 mm scan is another picture:

| quantity | A | twin | B |
|---|---|---|---|
| length of line at 0.4 W (mm/mm2) | 10.3 (1.2) | 10.1 (1.0) | 20.4 (1.5) |
| free ends per mm at 0.4 W | 32.4 (3.0) | 29.6 (2.4) | 12.0 (3.3) |
| closed share, native grid, 0.4 W | 0.003 (0.004) | 0.003 (0.004) | 0.570 (0.150) |
| closed share, the rater's rule | 0.002 (0.003) | 0.002 (0.002) | 0.507 (0.160) |
| floor level (W) | 0.072 (0.016) | 0.082 (0.013) | 0.262 (0.024) |
| grain of the floor (W) | 0.021 (0.010) | 0.024 (0.004) | 0.069 (0.003) |
| brightness on the crests kept at 0.3 W (W) | 0.468 (0.013) | 0.469 (0.010) | 0.542 (0.017) |

(A here: the 109 scans of the set graded Good, since the pairs carry other keys.) The same eye a minute
later, in the 6 mm export of the same instrument, has a floor at 0.26 W where the 3 mm export has 0.07 W,
twice the length of line at 0.4 W, and a closed share by the rater's rule of 0.51 (SD 0.16) where the 3 mm
export has 0.002. The white level of both is taken on the same field. Whether the grey ground of the 6 mm
scan is a setting of its display or the noise of a scan pattern with fewer repeats, the pictures do not
say; unlike Cardiff against OCTAGON it is not one gain (the floor is 3.6 times higher, the lines 1.16
times brighter). It is the second pair of real exports of one instrument that lie on either side of the
chain's pictures by the rater's rule. `sheets/pairs_aroma.png` shows two such pairs.

### 8.6 Two frames averaged

The mean of the two registered acquisitions against one of them, where both have the same sampling:

| quantity | Cardiff, Triton 3 mm, sessions weeks apart, superficial | chain, Triton, two seeds, superficial | chain, PLEX Elite, two seeds, superficial | chain, AngioVue, two seeds, superficial |
|---|---|---|---|---|
| length of line at 0.3 W (mm/mm2) | 22.6 -> 23.3; x 1.02 (0.04) | 22.8 -> 23.4; x 1.03 (0.01) | 20.1 -> 21.7; x 1.08 (0.01) | 21.7 -> 22.6; x 1.04 (0.01) |
| length of line at 0.4 W (mm/mm2) | 18.6 -> 18.7; x 1.01 (0.05) | 18.6 -> 19.7; x 1.06 (0.01) | 14.3 -> 16.0; x 1.13 (0.01) | 15.6 -> 16.8; x 1.07 (0.01) |
| free ends per mm at 0.3 W | 7.6 -> 5.2; x 0.68 (0.10) | 4.1 -> 3.1; x 0.69 (0.08) | 9.2 -> 6.6; x 0.70 (0.04) | 6.3 -> 4.4; x 0.73 (0.07) |
| free ends per mm at 0.4 W | 15.5 -> 12.4; x 0.77 (0.12) | 13.8 -> 10.9; x 0.79 (0.04) | 22.6 -> 16.3; x 0.73 (0.04) | 20.7 -> 17.3; x 0.83 (0.03) |
| largest piece, share of length, 0.4 W | 0.163 -> 0.237; x 1.46 (0.60) | 0.255 -> 0.524; x 1.24 (0.97) | 0.120 -> 0.196; x 1.64 (0.66) | 0.183 -> 0.242; x 1.26 (0.56) |
| unbroken run that holds a point of the line, 0.4 W (um) | 163 -> 182; x 1.13 (0.08) | 218 -> 233; x 1.08 (0.03) | 192 -> 215; x 1.13 (0.06) | 229 -> 243; x 1.05 (0.06) |
| closed share, native grid, 0.4 W | 0.397 -> 0.423; x 1.08 (0.19) | 0.603 -> 0.734; x 1.24 (0.11) | 0.168 -> 0.435; x 2.59 (0.47) | 0.433 -> 0.591; x 1.42 (0.15) |
| closed share, the rater's rule | 0.303 -> 0.365; x 1.18 (0.25) | 0.569 -> 0.738; x 1.29 (0.11) | 0.181 -> 0.425; x 2.24 (0.41) | 0.434 -> 0.599; x 1.39 (0.12) |
| grain of the floor (W) | 0.070 -> 0.052; x 0.74 (1.34) | 0.033 -> 0.025; x 0.80 (0.09) | 0.041 -> 0.044; x 1.05 (0.06) | 0.011 -> 0.010; x 0.73 (0.26) |

Averaging two frames takes 23 to 32 % of the free ends per mm away in the Cardiff pictures and 21 to 31 %
in the chain's Triton pictures, lengthens the unbroken run by 13 % and 8 %, and leaves the length of line
within 6 %. (Five frames, in the verified reading of the literature: end points -32 %, vessel length +14
%.) The part of a picture that is new in every frame has the right weight in the chain by this test; the
error of registration blurs the real mean and may hide a larger real effect.

## 9. What the evidence says about each candidate mechanism

"For" and "against" are about the mechanism as the cause of the difference between real single frames and
the chain's renders. None of this was fitted; the chain was used as it is in E6, every capillary drawn.

### a. Speckle, noise and display alone

**The display: for, and it is the largest single thing.**
- Two exports of one instrument differ by the rater's rule as much as real differs from rendered: Triton,
  OCTAGON 0.018 and Cardiff 0.320; PLEX Elite, the 3 mm scan 0.002 and the 6 mm scan of the same eye a
  minute later 0.51. The chain's pictures (0.18 to 0.59) lie between.
- With the brightness of the lines against white matched and nothing else changed, the chain's superficial
  pictures have the real closed share on the PLEX Elite (0.002 to 0.007 against 0.003) and come from 0.61
  to 0.10 on the Triton (real 0.030) and from 0.45 to 0.07 on the AngioVue (real 0.010). Cardiff moved to
  OCTAGON's brightness has OCTAGON's closed share.

**The speckle: for, as far as the number of breaks goes.**
- At equal length of line the chain's speckle on a net without free ends gives the real free ends per mm
  (19 to 26 against 19.5 to 25.6), the real runs and gaps, and the real length of a bead (autocorrelation
  of the beading at one pixel 0.27 to 0.35 against 0.28 to 0.43, none at two pixels).
- Averaging two frames does to real pictures what it does to the chain's (free ends per mm x 0.68 and x
  0.69 at 0.3 W, x 0.77 and x 0.79 at 0.4 W).

**Against the chain's speckle and floor as they are.**
- At equal length of line the real ground is two to four times less closed, the real line has more of its
  length in pieces with two free ends (0.32 to 0.39 against 0.25 to 0.30), its gaps are darker (0.58 to
  0.66 of the runs beside them against 0.65 to 0.71) and its beading is larger by 0 to 20 % in the
  superficial slab and 26 to 32 % in the deep slab.
- Two real acquisitions of one tissue differ more than two of the chain's: 32 % (Cardiff, one sampling,
  weeks apart) and 23 % (AROMA, a minute apart) of the length at 0.4 W is not in the other at 0.25 W,
  against 11 % and 17 %; on the brightest lines, where only registration and the method can fail, 27 % and
  11 % against 8 % and 10 %. With the error of registration taken out, 15 to 17 % of the length of the
  long stretches is still unmatched in the other acquisition on the Triton, against 5 % in the chain; on
  the PLEX Elite, a minute apart, 7 % against the chain's 7 %.

**The floor: against.**
- A floor of the real level and grain under the chain's slab changes nothing (PLEX Elite, deep: closed
  share at equal length 0.38 -> 0.35 against the real 0.06; free ends per mm at 0.3 W 3.8 -> 3.7 against
  20.5). A floor of 0.14 of white with the real grain, raised under the chain's Triton slab, moves the
  closed share at equal length from 0.30 to 0.28 (real 0.16).

**More speckle: for, in the superficial slab.** A further pixel-wise speckle of CV 0.35 on the chain's
Triton slab gives the real size of beading (SD over mean 0.191 against 0.181) and then, at equal length of
line, links 0.34 (real 0.31), islands 0.34 (0.36), gaps as dark as the real ones, and a closed share of
0.22 (0.16; before 0.30); with the brightness of the lines matched too, the rater's cut gives 0.043 against
the real 0.030 (SD 0.021 between eyes). A display set per export and a speckle as large as the real
beading carry the superficial slab; whether that larger speckle is speckle or red cells is b.

On the AngioVue the same speckle (beading 0.224 against the real 0.197) gives the real share of islands
and brings the closed share at the matched cut from 0.071 to 0.029 (real 0.010): half of the way.

**In the deep slab: for in part.** With the brightness matched the chain's deep slabs stay at 0.41 to 0.61
against 0.21 (Triton) and 0.07 (AngioVue); under the stronger speckle at 0.39 and 0.18, with a beading that
is still 9 to 15 % short of the real one.

### b. Red cells in time

**Neither for nor against by these data; nothing here separates it from speckle.**
- What red cells in a capillary would make of a single frame (beads about one resolution cell long, new
  in every acquisition) is what speckle makes of it. The beads of real lines are no longer than a pixel or
  so (lag at which the autocorrelation falls to 0.2: 1.2 to 1.4 px, 11 to 14 um) and do not come again in
  the next acquisition (correlation 0.18 to 0.24, a fifth to a third of what a scan against itself
  gives).
- The two things the chain lacks most, a beading that is larger by up to a fifth (a third in the deep
  slab) and two acquisitions that differ more, are what a red-cell term on top of the chain's speckle
  would add, and what more speckle would add.
- What would separate them and was not read: the four repeated B-scans 5 ms apart of the MGH volume
  (speckle of static tissue repeats within 5 ms, red cells do not).

### c. Low red-cell flux in some segments

**Against, for the superficial bed, as more than a few per cent; for, in the deep slab.**
- In a single frame, lines that are dim as wholes would widen the spread of brightness between lines at
  its lower end. The SD between lines is 0.117 to 0.162 W in real superficial pictures and 0.120 to 0.134
  W in the chain's, which draws every capillary by one law, and the lower end is the same (10th
  percentile of the line means over their median 0.74 to 0.79 against 0.77 to 0.81). Along a line there
  is nothing slower than the beading.
- Between two acquisitions, with the error of registration taken out, 2 % (AROMA, a minute apart), 4 to 5
  % (Cardiff, weeks apart) and 10 % (OCTAGON, 3 mm against 6 mm) of the length of the well seen stretches
  is absent from the other acquisition as whole stretches; the chain's speckle gives 0 to 1 %, and
  sampling alone 0 %. They are the
  dimmer stretches (0 to 3 % of those above 0.65 W, 3 to 14 % of those of 0.5 to 0.65 W). That is the size
  of what segments of low or changing flux can be among the lines a single frame shows well. It is also
  what a change of focus or of the slab's borders between two acquisitions would do; these data do not
  tell them apart.
- In the deep slab the real lines differ more from each other than the chain's (SD between lines 0.10 to
  0.11 W against 0.07 to 0.08 W) with a longer lower end (10th percentile over median 0.60 to 0.81 against
  0.83 to 0.87), and 20 % of the long stretches of the 3 mm scan are absent from the 6 mm scan (OCTAGON).
  Lines of low flux would give that, and so would lines that lie partly outside the slab.
- Not testable here: a segment that stays below 0.25 W in every acquisition is in no line set and in no
  pair. The verified reading puts tubes that pass no red cell at about 2 %.

### d. Geometry: a capillary leaves the slab, cross-links lie at another depth

**Against, as a cause of the breaks at these cuts.**
- A free end of the superficial slab (0.4 W) has a line of the deep slab within 30 um ahead only 0.02 to
  0.06 more often than sideways (Triton 0.576 against 0.515, PLEX Elite 0.355 against 0.337, AngioVue 0.529
  against 0.466); in the chain's pictures 0.00 to 0.02. A projected copy of the same line gives the same
  sign, so this is an upper bound.
- What lies ahead of a real free end is what lies ahead of a free end that speckle makes on a closed net:
  at equal length of line a real free end has line of its own slab within 30 um ahead in 21 to 31 % and
  sideways in 6 to 9 %, within 60 um in 72 to 76 % and 55 to 58 %; the chain's free ends in 21 to 32 % and
  6 to 10 %, 73 to 78 % and 50 to 59 %.
- The slab of the whole retina, which no capillary can leave, is as broken at equal length of line as the
  superficial slab of the same scans: AROMA, free ends per mm 21.2 against 19.5, links 0.30 against 0.30,
  islands 0.37 against 0.35, closed share 0.097 against 0.089; ROSE-1 with both plexuses, free ends 25.8
  against 20.0, links 0.28 against 0.31, closed share 0.086 against 0.089.

### e. Resolution and sampling

**Against, as a cause of "open"; for, as a cause of lost detail.**
- A 3 mm scan sampled at the 6 mm pitch has a quarter fewer free ends per mm, 5 to 7 % less line and a
  third less closed ground at 0.3 W, and these are the measures of the real 6 mm scan of the same eye
  (Triton). Coarser sampling neither closes the bed nor breaks it; it drops the short pieces.
- Two lines nearer than 30 um are one line to the tracer (test), and the hand draws both: the hand tracing
  has a quarter more length than the tracer at 0.25 W and 65 % more forks per mm. Of the distances from a
  line to the next line across, 16 % are under 30 um in OCTAGON and 20 to 23 % in the chain's Triton
  pictures: the chain's beds hold more close pairs than the real ones, not fewer.
- All three devices are sampled at 9.4 to 10 um per pixel, at which a capillary is two pixels wide and a
  bead one.

### f. The network holds too much

**Against for the superficial bed; for in the deep slab.**
- Length of line where nearly all of it is seen (0.2 W): the chain's pictures 23.4 to 25.4 mm/mm2, Cardiff
  25.5, the Giarratano regions 24.2 (the chain's regions 23.1 to 24.5); OCTAGON 23.1, ROSE-1 21.3, AROMA
  19.7. Forks per mm of the traced net: 9.2 to 10.1, Cardiff 9.8, Giarratano 8.6. The chain's beds hold what
  the two fullest real sets hold, and up to 29 % more than AROMA.
- Not for, though it looks so: at equal length of line the chain's line set keeps more of its length
  between forks (0.35 to 0.42 against 0.26 to 0.32) and in its largest piece. A larger speckle brings both
  near the real values with the network untouched (links 0.34 against 0.31 on the Triton; section 6), so
  this is the size of the speckle, not the size of the network. The chain's lines are also not more alike
  in brightness than real ones on the Triton (SD between lines 0.122 to 0.131 W against 0.117 to 0.127 W);
  on the PLEX Elite and the AngioVue the real spread is a tenth to a third wider, at the bright end.
- For, in the deep slab: the chain's deep bed is a clean net of polygons (alignment between strands -0.19
  to -0.15 on the Triton and the AngioVue, where the real deep slabs have 0.06 to 0.21; cells of 68 to 81
  um on the PLEX Elite where the real deep slab has 32 um) and stays two and a half to seven times too closed
  when the brightness of its lines is matched (0.41 to 0.61 against 0.21 and 0.07; with a stronger speckle
  0.39 and 0.18). Whether the real deep
  slab is less of a net or is a net with the superficial vessels' projection over it, these pictures do
  not say.

### Added: the hand tracing closes the net

The 1.46 free ends per mm of the hand tracings (1.17 by this counting) are not a number of single frames.
The same regions, traced by one rule at 0.25 W, have 5.95 free ends per mm and 73 % of their length between
forks where the hand has 92 %; the hand joins what is bright without a line of its own. A network model
does not need anatomical free ends to make a single frame look as broken as a real one, and a network with
the hand's free ends would not make it so.

### Added: one brightness per export is not one brightness per instrument

Everything that is read at a fixed share of white (the rater's rule, the panel's impression of a "dotted,
open bed") is first a statement about how the export sets its capillaries against its wide vessels. The
three "open" real sets (OCTAGON, AROMA at 3 mm, ROSE-1) have their lines at 0.30 to 0.34 W by the measure
of target 1, the two "closed" ones (Cardiff, the Giarratano regions) at 0.41 to 0.48 W, the chain at 0.38
to 0.47 W.

## 10. Targets for a model

Each target is a number of a real single frame with its definition; all are measured by `code/cont_measures.py`
(and `spread.py`, `pairs.py`, `pairs_local.py`) in the ring of 0.5 to 1.4 mm about the zone, on a picture of
the export's own sampling. In brackets the SD between eyes. A target is met when the simulated eyes, drawn
as that export, lie in the range of its eyes; none of them is a score, and none should be summed.

| | target | definition | real, per export | the chain now (lobules / sprouts) |
|---|---|---|---|---|
| 1 | how bright the lines are against white | the cut, as a share of the picture's 99th percentile, at which the centre lines at or above the cut are 15 mm/mm2 long; with it the whole curve of length against the cut | superficial: OCTAGON 0.341 (0.025), AROMA 3 mm 0.302 (0.026), ROSE-1 0.326 (0.042), Cardiff 0.478 (0.039), Giarratano regions 0.411 (0.025). Deep: OCTAGON 0.458 (0.041), AROMA 0.260 (0.034), ROSE-1 0.423 (0.038). Length at 0.2 / 0.3 / 0.4 / 0.5 W, OCTAGON: 23.1 (1.1) / 17.5 (1.5) / 11.4 (1.6) / 6.5 (1.3) mm/mm2 | superficial 0.46 / 0.47 (Triton), 0.38 / 0.39 (PLEX), 0.41 / 0.41 (AngioVue); deep 0.59 / 0.60, 0.37 / 0.35, 0.53 / 0.53. Right for Cardiff and Giarratano; 0.08 to 0.13 W too bright for the others |
| 2 | the rater's closed share, per export | dark ground = pixels below 0.4 W of the picture enlarged twice; the share of it in 4-connected dark cells of 12 to 3000 pixels that do not touch the frame | superficial: OCTAGON 0.018 (0.018), AROMA 3 mm 0.002 (0.003), ROSE-1 0.008 (0.006), Cardiff 0.320 (0.111), AROMA 6 mm on the 3 mm field 0.507 (0.160). Deep: OCTAGON 0.192 (0.090), AROMA 0.001 (0.001), ROSE-1 0.049 (0.038) | 0.59 / 0.58, 0.18 / 0.18, 0.47 / 0.43; deep 0.80 / 0.77, 0.27 / 0.06, 0.80 / 0.78. Follows from 1, 4 and 5 |
| 3 | how broken the line is at equal length | free ends per mm of the line set at the cut that leaves 15 mm/mm2 (and 10 mm/mm2) | 15 mm/mm2: OCTAGON 24.7 (1.8), Cardiff 25.6 (2.1), AROMA 19.5 (1.5), ROSE-1 20.0 (1.5), deep 26.2 (2.5), 17.0 (1.8), 28.4 (1.8). 10 mm/mm2: 40.0 (2.6), 42.9 (2.6), 33.1 (1.9), 34.3 (2.4) | 21.3 / 25.9, 19.3 / 22.4, 20.1 / 24.0: met in the superficial slab; PLEX deep 12 against 17 |
| 4 | how closed the ground is at equal length | closed share (native grid) at the cut that leaves 15 mm/mm2; the same after a closing of the bright phase with a 3 x 3 square | 0.158 (0.045), 0.129 (0.044), 0.089 (0.032), 0.089 (0.035); after the closing 0.550 (0.052), 0.565 (0.063), 0.670 (0.043), 0.536 (0.062). Deep: 0.065 (0.037), 0.056 (0.040), 0.042 (0.012) | 0.31 / 0.29, 0.25 / 0.22, 0.41 / 0.37; after the closing 0.62, 0.70 / 0.72, 0.66 / 0.67. Two to four times too closed |
| 5 | how the line hangs together at equal length | shares of the length of the line set in stretches between two forks, with one free end, with two, at the cut that leaves 14 mm/mm2; and the largest piece at 15 mm/mm2 | links / spurs / islands: OCTAGON 0.31 (0.03) / 0.33 (0.03) / 0.36 (0.04), AROMA 0.30 / 0.34 / 0.35, ROSE-1 0.31 / 0.37 / 0.32; largest piece 0.096 (0.045), 0.116 (0.052), 0.110 (0.042) | 0.39 / 0.34 / 0.27 and 0.38 / 0.33 / 0.30 (Triton); largest piece 0.12 to 0.19: too much in links and in one piece |
| 6 | beading | SD of the brightness along the lines less its running mean over 9 px, over the mean brightness (strands of 15 px and more, mean 0.3 W and more); its autocorrelation at one and two pixels | superficial 0.181 (0.008) OCTAGON, 0.204 (0.011) AROMA, 0.197 (0.011) ROSE-1; deep 0.210 (0.015), 0.327 (0.020), 0.251 (0.017); autocorrelation 0.28 to 0.43 at one pixel, -0.20 to -0.23 at two (what white beading gives) | 0.159, 0.200, 0.156; deep 0.153, 0.242, 0.171; autocorrelation 0.27 to 0.35: the length is right, the size 0 to 20 % (deep 26 to 32 %) too small |
| 7 | the spread of the brightness between lines and along them | for the strands of 15 px and more with a mean of at least 0.3 W: the SD of the strand means; the SD of the running mean (9 px) about the strand's mean above what the beading leaks into it; the 10th and 90th percentile of the strand means over their median | between lines, superficial: 0.127 (0.011) W OCTAGON, 0.117 (0.011) Cardiff, 0.162 (0.011) AROMA, 0.151 (0.010) ROSE-1; deep 0.104 (0.010), 0.110 (0.009), 0.101 (0.011). Along a line, slow: none above the leak. 90th percentile over median 1.55, 1.29, 1.76, 1.64; 10th over median 0.76, 0.79, 0.74, 0.74; deep 0.76, 0.60, 0.81 | between lines 0.122 / 0.131 (Triton), 0.120 / 0.120 (PLEX), 0.129 / 0.134 (AngioVue): met on the Triton, a tenth to a quarter short elsewhere; deep 0.07 to 0.08: a third short. 90th over median 1.35 to 1.45; 10th over median 0.77 to 0.81, deep 0.83 to 0.87 |
| 8 | floor, per export | level: median of the 20th percentile in 5 x 5 windows; grain: robust SD of the picture less its 3 x 3 median over the darker half; black: pixels at grey 0 or 1; specks: bright components of one to three pixels per mm2 at 0.4 W | OCTAGON superficial 0.178 (0.014) W, grain 0.055 (0.003), black 0.011, specks 138 (22); deep 0.241, 0.061, 0.000, 96 (37). AROMA 0.072 (0.016), 0.021 (0.010), 0.213 (0.029), 92 (13); deep 0.052, 0.020, 0.268, 70 (11). ROSE-1 0.141 (0.016), 0.042 (0.006), 0.010, 103 (16); deep 0.190, 0.052, 0.007, 88 (22) | Triton 0.14 / 0.20, 0.030 / 0.042, 0.05 / 0.03, 25 / 31; deep specks 2 / 3. PLEX 0.14 / 0.19, 0.03 / 0.06, 0.18 / 0.11, 81 / 98; deep 0.017, 0.000, 0.43, 18 / 29. AngioVue 0.12 / 0.17, 0.007 / 0.021, 0, 46 / 70; deep specks 3 / 5 |
| 9 | the tracer's drawing | line set at 0.25 W: free ends per mm, share of the length in links, length | free ends per mm 10.4 (2.2) OCTAGON, 5.5 (3.6) Cardiff, 13.8 (3.0) AROMA, 10.1 (4.4) ROSE-1, 6.0 (1.2) Giarratano regions; links 0.59, 0.78, 0.44, 0.53, 0.73; length 20.5 (1.3), 24.4 (1.7), 17.5 (1.3), 18.9 (2.0), 22.8 (1.6) mm/mm2. (The hand tracing of the Giarratano regions: 1.2 free ends per mm, 0.92 in links, 28.4 mm/mm2: a target for a drawing, not for a picture) | 2.3 / 3.0, 6.1 / 5.6, 2.4 / 3.4; links 0.87 / 0.83, 0.75 / 0.77, 0.85 / 0.82; length 23.5 / 24.8, 22.1 / 23.5, 23.0 / 24.4 |
| 10 | two acquisitions of one tissue at one sampling | share of the length of the lines of one at 0.4 W with no line of the other at 0.25 W within 15 um across; correlation of the beading of the two along the lines both show; what the mean of the two does to the free ends per mm | Cardiff: 0.315 (0.104); beading 0.239 (0.072); free ends per mm x 0.68 (0.10) at 0.3 W and x 0.77 (0.12) at 0.4 W. AROMA (10 and 12 um, a minute apart): 0.230 (0.048); beading 0.185 (0.042). Whole stretches of 60 um and more absent from the other acquisition, with the error of registration taken out (`pairs_local.py`): Cardiff 0.052 (0.101) of their length, AROMA 0.024 (0.024), OCTAGON 3 mm against 6 mm 0.100 (0.122); still unmatched along those stretches after the best move: 0.148 (0.049), 0.072 (0.014) and 0.174 (0.071) | two seeds: 0.113 (Triton), 0.167 (PLEX), 0.081 (AngioVue); beading 0.36, 0.32, 0.41; free ends x 0.69 and x 0.79: whole stretches absent 0.000 (Triton) and 0.011 (PLEX); unmatched along them 0.054 and 0.072: two acquisitions too alike, the effect of averaging right |
| 11 | what a coarser scan of the same tissue shows | the measures of a 6 mm scan on the field of the 3 mm scan of the same eye | Triton: free ends per mm at 0.4 W 25.2 against 36.0 in the 3 mm scan, length at 0.4 W 9.8 against 11.3 mm/mm2, closed share at 0.3 W 0.197 against 0.320, grain of the floor 0.021 against 0.055: all of it what the 3 mm scan gives at every second pixel (27.8, 10.5, 0.217, 0.026). PLEX Elite: another display (floor 0.26 W against 0.07, rater's rule 0.51 against 0.002) | a model that samples its own tissue at the coarser pitch has this by construction on the Triton; the PLEX Elite needs a display per scan size |
| 12 | the deep bed | alignment between strands in 300 um blocks at 0.3 W (-0.43 for a net of polygons, -0.16 for sticks of every direction, 1 for parallel lines); closed share at the rater's cut with the brightness of the lines matched (section 3) | alignment: OCTAGON 0.115 (0.105), AROMA 0.209 (0.080), ROSE-1 0.060 (0.104). Closed share with the brightness matched: 0.209 (0.036) OCTAGON, 0.070 (0.018) ROSE-1 | alignment -0.19 / -0.15 (Triton), -0.12 / 0.14 (PLEX), -0.19 / -0.16 (AngioVue); closed share 0.61 / 0.52 and 0.53 / 0.41: the chain's deep bed is a clean net of polygons |

Not targets: the free ends per mm of the hand tracings (a property of the drawing), the closed share at one
cut without the export it belongs to, and any single number of this report taken as a mark for realism.

## 11. Limits

- Every cut is relative to the 99th percentile of the picture. Where an export clips its wide vessels at
  white, W is the white of the display and says nothing about the signal; two exports of one instrument then
  differ by a gain (OCTAGON and Cardiff). The comparisons at equal length of line are free of that gain; the
  fixed cuts are not.
- The real sets are not matched to each other or to the simulated eyes: OCTAGON spans ages, Cardiff is women
  of 23 years on average and the best of two scans, AROMA is graded Good by its authors, ROSE-1 holds eyes
  of people with Alzheimer's disease beside controls, and the Giarratano regions are fuller than regions cut
  from ROSE-1 by the same rule (15.6 against 11.8 mm/mm2 at 0.4 W). "Real" is a range here, and the tables
  give each set by itself.
- The tracer draws one line for two that run nearer than 30 um, on both sides alike; a crest on a pixel grid
  is up to 8 % longer than its line; noise alone gives 2.7 mm/mm2 of line at 0.2 W. Lengths are therefore
  comparable between pictures of one sampling and not anatomical lengths.
- The judge's rule for wide vessels takes only the widest 2 to 3 % of a picture; arterioles and venules
  below it are in "the bed" on both sides. If a simulated eye has another share of such vessels in its ring
  than real eyes have, that enters every number of the line.
- Two acquisitions: the reach of the matching (15 um) is not far above the error of registration (the
  centre lines of the wide vessels lie 9.5 um apart after registration, 4.0 to 4.5 um where nothing had to
  be registered). The share of the length "in one and not in the other" holds that error; the statement on
  whole stretches is made after it is taken out (best place within 19 um), and it is a share of the
  stretches of 60 um and more at 0.4 W, which are the well seen part of the bed. OCTAGON's two scans differ
  in sampling, Cardiff's lie weeks apart; no set on disk has two scans of one eye at one sampling minutes
  apart. AROMA's 3 and 6 mm scans come nearest (10 and 12 um per pixel, a minute apart), but they are two
  different exports, and only 30 of its 62 pairs were run (25 for the whole stretches; OCTAGON: 18 of 36
  eyes for the whole stretches).
- The chain was used as it is in E6, every capillary drawn; no setting of it was changed or fitted here. The
  two experiments of section 6 put a floor or a further speckle on its slabs before its own display and
  change nothing else; they ran on two networks (the fit), on all (the fitted floor) and on eight (the
  stated floors and speckles), on the Triton and the AngioVue only for the last.
- Kept in reserve and not used: the raw volume of MGH (four repeated B-scans; this Python has no h5py) and
  the overlapping fields of OCTA-Mosaicking (health of the eyes not stated).
- The reader of the sheets was an AI vision model. No clinician or trained grader has looked at any of it.

## 12. Files

| what | where |
|---|---|
| running log | `log.md` |
| measures and their tests | `code/cont_measures.py`, `code/spread.py`, `code/tracer.py`, `code/pairs.py`, `code/pairs_local.py`; `code/test_cont_measures.py`, `code/test_spread.py`, `code/test_pairs.py`, `code/test_pairs_local.py`; results `out/test_*.json` |
| the chain (a copy of E6's, checked pixel for pixel) and its renders | `code/chain.py`, `code/render_all.py`; `work/renders/<device>/` |
| real pictures and regions | `code/pictures.py` (reads the judge's `realdata.py` and `measures.py`) |
| runs | `code/run_measure.py`, `run_beads.py`, `run_pairs.py`, `run_pairs_extra.py`, `run_pairs_local.py`, `run_tracer.py`, `floor_experiment.py`; one line of JSON per picture or pair in `out/*.jsonl` |
| tables | `code/tables.py` -> `out/tables.md`, `out/summary.json`; `code/pairs_tables.py` -> `out/pairs_tables.md`, `out/pairs_summary.json`; `code/tracer_table.py`; `code/report_fragments.py`; `code/build_report.py` -> this report and `out/report_tables.json` |
| charts (numbers only) | `sheets/chart_closed_share.png`, `chart_closed_share_closing.png`, `chart_line.png`, `chart_equal_length.png`, `chart_pairs.png` (`code/charts.py`) |
| sheets with crops (no ROSE picture) | `sheets/cuts_triton_3mm.png`, `cuts_plex_3mm.png`, `lines_triton_3mm.png`, `lines_plex_3mm.png`, `tracer_beside_hand.png`, `pairs_octagon.png`, `pairs_cardiff.png`, `pairs_aroma.png` (`code/sheets.py`) |

Nothing was written to `octa/restricted/_sheets/continuity/`: no picture of this part shows a ROSE image.
