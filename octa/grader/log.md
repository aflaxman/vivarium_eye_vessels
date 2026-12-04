# Grader model: running log (stage 1 of 3)

Times are UTC by the clock (date -u +%H:%M), 3 December.

## 19:53 start
- Folder made: code/, out/, sheets/, sets/; restricted derivatives go to octa/restricted/grader/ only.
- No NOTE_FROM_THE_COORDINATOR_* in this folder at start.
- Machine: 4 processors, load 6.4; 13 GB of disk free; 12 GB of memory available.
- Plan: (0) read protocol sections 2, 3, 6, 9.4, the harness loaders, the set maker's log and what truth is stored per picture;
  (1) measure what graders mark on the training parts; (2) rules, cost stated before the fit, fit on training, one reading on validation;
  (3) planted tests and the bound with graders' labels standing in for the truth; (4) sets g1_*; (5) sheet; (6) variants.

## 19:55 to 20:01 Reading; what truth is stored per picture; first look
- Read: protocol sections 2, 3, 6, 9.4; datasets.py, simset.py, evaluate_simulated.py; the set maker's log (all of it), render_sets.py,
  policies.py, common.py, large2_rule.py, apparent.py, label_measures.py; the renderer's labels() and render(); the measuring judge's measures.py
  (trace_paths, hessian, wide_vessels, ridge_map, line_profile_measures).
- What is stored per eye and form (work/kept/<design>/e<seed>__<form>.npz and __geometry.npz), picture grid AS RENDERED (even seeds are
  mirrored in the set files, so the kept arrays have to be flipped for them):
  - noise_free_{superficial,deep,all} (float16): the noise-free signal of the slab (a wide vessel = 1);
  - visible_{superficial,deep,all} (bool): one-pixel centre lines of every piece of the slab whose expected ridge stands above the static
    noise there; in the form "all" every capillary has full signal, so this is the centre-line truth of the slab;
  - calibre_{superficial,deep}_half_um (uint8): lumen diameter of the widest vessel over the pixel centre (0 outside every lumen);
    lumen_large_{slab}_255: share of the pixel over lumen of arteries and veins; zone_outline (inside the declared avascular zone);
  - per piece, ONLY for arteries, veins and capillaries of 9 um and more: ends, radius, kind, bed, slab, depth. The centre lines of the
    other capillaries are not stored piece by piece; the networks are deleted (they can be built again from the records).
  So the truth I can use without building anything again: visible_<slab> (centre lines) and calibre_<slab> > 0 (lumens).
- The set maker's large2: the rule has a picture form (large2_rule.picture_rule: pieces of the centre lines a picture shows, marked where the
  grey on the ridge is Z_STAR = 1.61 SD of the picture above its mean, stroke = apparent width - 0.51 px) and a network form (arteries and
  veins from a lumen of 18.2 um, strokes by a width model of the renderer). The SETS r2_*_loss_inner_large2 carry the NETWORK form: their
  label is cut by lumen, at a lumen calibrated on the pictures of the form "loss". The task here asks for the picture form with marks on
  no vessel removed.
- First look (by me, an AI model: weak evidence; work/look_giarratano_train.png; ROSE looks only under restricted/grader/):
  Giarratano's label is a traced network of strokes one to two pixels wide on nearly every ridge, wider on the wide vessels, nothing in the
  avascular zone. ROSE-1 superficial: thick = the tree down to twigs two pixels wide, as pixels; thin lines off the tree are few, long,
  smooth paths through the bed, large areas of bed without any. ROSE-1 deep: two or three loops round the zone and nothing else.
- Machine: load 5 to 7 (three heavy jobs of other experiments; a training queue that has priority).

## 20:01 to 20:08 The front end (code/grader.py) and a first surprise on Giarratano
- Written: code/gpaths.py, code/grader.py (front(): candidates = thin ridges at sigma 1 px, generous, up to the border, and the skeletons of the
  measuring judge's wide vessels; pieces of about 8 px with peak, gap, width at half height from the judge's line_profile_measures;
  marked_pixels, component_filter, hysteresis, centre_lines, draw_strokes, on_vessel, found_share, planted()).
- Run: code/try_front.py. Planted lines without noise: widths 2 / 3 / 5 px read 2.00 / 3.14 / 5.01, heights 60 / 60 / 120 read 60.0 / 58.5 / 118.3,
  every true pixel reached; with additive noise of 10 grey levels: 2.12 / 3.19 / 5.02 px, 60.9 / 59.0 / 118.6; 1.1 s for a noisy picture of 3,335 pieces.
- Q: do the ridges of a Giarratano region reach the graders' label? R: yes for place, no for amount. 84 to 89 % of the label's skeleton lies
  within a pixel of a candidate ridge and 96 to 98 % within two, and 99 % of the candidate length is marked (regions beside the zone), BUT the
  label's skeleton is 2,070 px where the ridges at sigma 1 px are 1,200 px: the label holds far more line than a ridge detector at that scale gives.
- Q (code/explore_pixels.py, training regions 1 to 21, 173,901 pixels): which reading of the picture says "in the label" pixel by pixel?
  R: the raw grey, unsmoothed. One cut for all 21 regions (grey >= 63 of 255) gives a Dice of 0.876 with the graders and an area under the curve
  of 0.959; any smoothing lowers it (sigma 0.5: 0.857; 0.7: 0.824; 1.0: 0.779); z of the region 0.864; grey against its surroundings 0.85.
  The cut of a region of its own (as much marked as the graders marked) has a median of 67 and an SD of 5.6 grey levels between regions
  (0.28 of the band from a quarter to three quarters marked); as (grey - p5) / (p99 - p5) 0.22 bands; as z 0.36; over the median 0.87.
  Reading: this label is a tracing at the level of single pixels of the raw export; the grader's cut is an absolute grey (or one against the
  range of the picture), not a contrast and not a z. The best classical filter of the harness scores 0.861 on these parts.
- The same for ROSE-1 thick (25 training pictures): no threshold does it. Best: z of the picture smoothed at sigma 1 px >= 0.60, Dice 0.728
  (raw grey 0.649). So thick is a choice of vessels, not of pixels.

## 20:08 to 20:11 Step 1: what the graders mark, by the look of every line that their picture shows (training parts only)
Run: code/measure_graders.py fronts (52 s), tables (-> out/graders_marks.json, out/graders_marks.txt). A candidate is a piece (about 8 px) of a
centre line that the picture shows; it counts as marked when half of its pixels lie within a pixel of the label (two pixels for hand-drawn lines).
- Do the graders' lines lie on lines that the picture shows? Yes. Within 2 px of a candidate: 96.8 % of the skeleton of Giarratano's label,
  98.9 % of the ROSE-1 superficial centre lines (98.1 % of those off the thick vessels), 99.6 % of the skeleton of thick, 99.3 % of the deep lines
  (within 1 px: 84.8, 87.7, 79.7, -, 92.3 %). Only 0.16 % of the candidate length has no ridge profile.
- Giarratano "all": 93.8 % of the candidate length is marked. Not marked: ridges in the avascular zone (3 % marked) and dim ones: marked
  share 0.04 below z = -0.5, 0.32 from -0.5 to 0, 0.79 from 0 to 0.25, 0.95 and more above (half at z = -0.08, band 0.38 SD; area under
  the curve 0.964; by the step from gap to ridge: half at 0.74 SD). Short pieces are marked as well (0.87 of components under 8 px).
  Stroke across a marked ridge 2.75 px (median) where the vessel looks 2.13 px at half height: the label is wider than the look.
- ROSE-1 superficial, thick: 40.8 % of the candidate length. Decided by brightness, with a wide band: marked share 0.03 at z 0 to 0.25, 0.24
  at 0.75 to 1, 0.54 at 1.25 to 1.5, 0.77 at 1.5 to 2, 0.95 at 2 to 2.5, 0.99 above (half at z = 1.27, band 0.75 SD: twice the band of
  OCTA-500's large label; area under the curve 0.90). Continuity adds: 0.15 of components under 8 px, 0.79 from 32 to 64, 0.92 above; paths of
  24 to 32 px 0.89, of 32 px and more 0.97. Apparent width alone: area 0.73 (0.25 at 1.5 to 2 px, 0.59 at 2.5 to 3, 0.81 at 3.5 to 4).
  Only 3.9 % of the candidate length is a "wide vessel" (35 um and bright), so thick is mostly vessels 2 to 3 px wide.
  Stroke of thick across a marked ridge: median 2.94 px where the vessel looks 2.44 px (stroke = look + 0.35 px in the median;
  2.1 px at a look of 1.5 to 2 px, 2.4 at 2 to 2.5, 3.4 at 2.5 to 3, 4.0 at 3 to 3.5, 4.4 at 4 to 5, 5.1 at 5 to 6).
- ROSE-1 superficial, class: of the labelled pieces, thick against line alone: brightness says it best (area 0.855, half at z = 1.05), width
  0.73, length of path 0.69. So the two classes were divided by how bright a vessel is more than by how wide it looks.
- ROSE-1 superficial, capillary lines (pieces not on thick; 40.8 % of their length has a thin line within 2 px): NO look says well which ones.
  Area under the curve 0.725 (curvature), 0.71 (z, step), 0.67 (component), 0.64 (path length). Marked share 0.21 at z 0 to 0.25, 0.44 at 0.5
  to 0.75, 0.60 at 1 to 1.25, and never above 0.69: a third of the brightest capillary ridges is left out. Long paths are traced more often (0.28 under
  4 px, 0.51 at 8 to 12, 0.79 at 24 to 32). Reading: the graders traced a share of the clear capillaries; which ones is not in the picture
  (areas without any line, as seen in the first look). A rule can match amount and look, not the choice: this bounds every label of this kind.
- ROSE-1 deep: 7.0 % of the candidate length. The label is a ring: of its pixels the median lies 12.6 px outside the edge of the avascular zone
  (zone by the measuring judge's fixed rule, found in 25 of 25 pictures, inscribed radius 208 um), 90 % within 23 px, 95 % within 25 px, the farthest
  31 px. And inside the ring the graders traced nearly EVERYTHING: marked share of the candidate length 0.90 within 3 px of the zone, 0.88 (3 to 6),
  0.83 (6 to 15), 0.66 (15 to 20), 0.50 (20 to 25), 0.28 (25 to 30), 0.07 (30 to 40), 0 beyond. Within 25 px the look decides the rest: 0.01 below
  a step of 0.75 SD, 0.34 at 1 to 1.25, 0.71 at 1.5 to 2, 0.80 and more above (area 0.844); components under 8 px 0.29, from 16 px 0.77 and more.
  So "1.1 mm/mm2: the clearest vessels only" is not the right reading: it is every clear ridge within about 0.2 mm of the zone, and none beyond.

## 20:11 The cost, stated before any fit (the two headings above were first stamped by guess and are corrected to the clock)
For a rule with parameters p, on the training pictures (means of per-picture values; every term has weight 1):
  found      share of the graders' label that the rule finds. Pixel labels (all, thick): share of the label's pixels that the rule marks.
             Line labels (thin, deep): share of the graders' line pixels with a line of the rule within 2 px.
  left       the label the rule would leave after its marks on no vessel are removed. On a real picture those marks are not known. Two readings:
             (a) nothing removed (every mark counts against the rule); (b) the graders' label stands in for the truth.
             Reading (b) is used for "all" (that label claims every visible vessel, as the truth of a simulated picture does).
             Reading (a) is used for thick, thin and deep: their labels are a CHOICE of the vessels, so with (b) the cheapest rule would mark
             everything and let the label take the rest away. (b) is reported for them as the bound of point 3.
  cost(p) = (1 - found) + |ln(F_left / F_graders)| + |ln(L_left / L_graders)| + W + C
             F marked fraction of the picture (pixel labels only); L length per area of the skeleton (pixel labels) or of the lines;
             W (pixel labels) half the sum of the absolute differences of the three shares of the skeleton that are 1 to 2, 3 to 4, 5 and more px wide;
             C (thin only) |share of the rule's line pixels on its thick label - the graders' share (0.514)|.
For thick the graders' own centre lines of the thick vessels (thin lines on thick) stand for the skeleton in the terms of place and length while
the choice of vessels is fitted (a hand-painted mask has a ragged skeleton); the stroke is fitted after it on F, W and found pixels.
Dice is reported and not fitted. The validation part is read once, after the fit, with the fitted numbers.

## 20:14 to 20:29 First fits, and what they showed about my own centre lines
- 20:14 `fit_rules.py fit all` (Giarratano, cost with the label as the truth): T_ALL 64, N_ALL 1: cost 0.303 = miss 0.090 + fraction 0.066 +
  length 0.072 + width 0.076; found 0.910, F 0.463 (graders 0.434), skeleton 24.3 mm/mm2 (26.1), Dice 0.875 with nothing removed and 0.881 with
  the label as the truth (which takes 1.2 % of the marks away). The cost is flat from 62 to 66 and for N of 1 or 2 (0.303 to 0.306).
- 20:15 to 20:24 superficial fits on the first version of the centre lines (maxima across a ridge). Choice of thick by z with hysteresis
  1.375 / 1.25: finds 0.847 of the graders' centre lines of thick at the graders' length (4.65 against 4.57 mm/mm2). Three forms of the PIXELS of thick, by the same cost (miss +
  fraction + width classes): a band of the width at half height + 0.5 px 0.433 (Dice 0.712); the bright pixels that hang together with
  very bright ones, no centre lines at all, 0.340 (Dice 0.734); the bright pixels within 2 px of a chosen centre line 0.290 (Dice 0.719).
  All three end at a Dice of 0.72 to 0.74 with the graders' thick: that is what a rule reaches on this hand-painted label.
- H: lines found as maxima across a ridge are what a person traces. R: refuted by counting. The graders' lines of a ROSE-1 picture are 7 to
  30 connected nets (mean 28); my rule's lines were 759 dashes (median 7 px), and already the candidates were 1,300 to 1,550 dashes per picture
  (code/look_rule_rose.py, code/try_skeleton.py; the look is under restricted/grader/). The lines break at every branching and crossing.
- Change of the front end (20:26): the candidates are now the skeleton of the ribbon about every ridge (Hessian low eigenvalue below
  -0.1 SD per px2, no maxima test) joined with the mask of the wide vessels. On three training pictures: 104 to 221 connected lines instead of
  1,317 to 1,550, 97 to 99 % of the pixels in lines of 30 px and more (before 22 to 33 %), the graders' lines within 1 px of a candidate
  0.90 to 0.96 (before 0.85 to 0.89). The planted lines read as before (2.00 / 3.15 / 5.01 px; with noise 2.18 / 3.19 / 4.96).
- Everything of step 1 measured again on the new candidates (out/graders_marks.json and .txt are of the new ones; the numbers of the entry of
  20:08 are of the first version and are kept as written). What changed: more of the graders' lines lie within ONE pixel of a candidate
  (Giarratano's skeleton 98.6 %, superficial lines 93.0 %, off thick 88.5 %, deep lines 97.3 %), and the looks say a little less, because the net
  holds the dim links between the clear lines too: thick by z, area under the curve 0.854 (half at z = 1.02, band 0.99 SD); class thick against
  line alone 0.807 by z, 0.676 by width; capillary lines 0.658 (never above 0.74 marked); deep within 25 px of the zone 0.81 by z, 0.80 by the
  step; marked share by distance from the zone 0.90 / 0.82 / 0.75 / 0.76 / 0.62 / 0.45 / 0.25 / 0.06 for 0.5-3 / 3-6 / 6-10 / 10-15 / 15-20 /
  20-25 / 25-30 / 30-40 px. Length of path and of component say nothing any more (everything hangs together).
- The fits of the superficial and the deep rule are run again on the new candidates (the cost is the one of 20:11; the form of the pixels of
  thick is the third one above, chosen by that cost on the first candidates).

## 20:32 to 20:41 The front end once more (hairs), and the superficial fit on the final candidates
- H: the thinning of a ragged ribbon leaves hairs that no person traces. Change (20:32): free-ended paths shorter than 4 px are taken away,
  twice (grader.prune_spurs). Planted lines read as before (2.00 / 3.15 / 5.01 px; with noise 2.17 / 3.19 / 5.00).
- `fit_rules.py fit svc` on the connected, pruned candidates (158 s; out/fit_svc.json, fit_svc.txt; the run on the unpruned ones is kept as
  fit_svc_connected_unpruned.*: the same optimum, cost of the choice 0.230 instead of 0.223).
  1. Choice of thick (120 combinations): Z_HI 1.5, Z_LO 1.375, L_THICK 0: cost 0.223 = miss 0.217 + length 0.006. It finds 0.783 of the
     graders' own centre lines of thick at their length (4.60 against 4.57 mm/mm2); 0.847 of its centre lines lie within 2 px of one of theirs.
  2. Pixels of thick (32 combinations): the picture as it is, REACH 2.25 px, LEVEL 0.2 SD: cost 0.329 = miss 0.291 + fraction 0.003 +
     width 0.036: found 0.709 of the thick pixels, precision 0.702, fraction 0.1571 (graders 0.1567), Dice 0.704, skeleton 1-2 / 3-4 / 5+ px
     wide 0.56 / 0.37 / 0.07 (graders 0.59 / 0.38 / 0.04).
  3. Capillary lines (49 combinations): S_THIN 1.25, L_THIN 8: cost 0.179 = miss 0.148 + length 0.018 + class 0.013: found 0.852 of the
     graders' lines within 2 px, 0.813 of the rule's lines within 2 px of theirs, 9.81 mm/mm2 (9.99), share of line pixels on thick 0.528
     (0.514), 176 connected lines to a picture (graders 28; before the change of the front end 759).
- By the stated cost the first candidates (dashes) scored better on the lines (0.108: found 0.929, precision 0.743) and on thick (0.290,
  Dice 0.719). The cost counts what of the graders' label is found and how much is marked, not whether the rule's own marks are right or
  hang together; by found x precision the two are equal (thin 0.824 against 0.829 as F1 at 2 px; cl-F1 at 3 px 0.871 against 0.881).
  I keep the connected candidates: a traced label is a net, not 759 dashes. This is a choice of mine outside the stated cost; the dashes are
  not offered as a variant (no time to carry two front ends through the sets).
- Written meanwhile: code/tests.py (planted tests), make_sets.py, set_tables.py, harness_check.py (the harness's own check functions without
  PyTorch), harness_check_full.sh (the real command, started only when no process has PyTorch loaded), make_sheets.py, freeze.py.

## 20:41 to 20:46 The deep fit, the numbers written down, the planted tests, the first two pictures of each slab
- The deep fit as first written (288 combinations, both readings each) had used 89 s of CPU in 211 s of wall time (the machine: load 8.7) and
  was not near its end. Stopped by me; run again with 80 combinations and reading (a) only (63 s). The measurement of the line ends, which
  stood behind it in the same chain, was stopped with it (to be run after the sets).
- `fit_rules.py fit deep` (out/fit_deep.json, fit_deep.txt): D_RING 25 px, S_DEEP 1.5, L_DEEP 0: cost 0.181 = miss 0.152 + length 0.029:
  found 0.848 of the graders' lines within 2 px, 0.763 of the rule's lines within 2 px of theirs, 1.153 mm/mm2 (graders 1.120), cl-F1 at
  3 px 0.833, 31 connected lines to a picture (graders 13.4). Next: 22 px / 1.25 / 8 px, cost 0.203 (found 0.822, precision 0.806, 12 lines).
  The zone was found in 25 of 25 pictures.
- `freeze.py` -> out/rules.json: T_ALL 64, N_ALL 1; Z_HI 1.5, Z_LO 1.375, L_THICK 0, SIGMA_THICK 0, REACH_THICK 2.25, LEVEL_THICK 0.2;
  S_THIN 1.25, L_THIN 8; D_RING 25, S_DEEP 1.5, L_DEEP 0. Two variants, set by reasons of the training parts and fitted on nothing:
  "s" (stricter: T_ALL 70, Z 1.75 / 1.625, S_THIN 1.5, D_RING 20) and "l" (looser: 58, 1.25 / 1.125, 1.0, 30).
- `tests.py` (planted; out/tests.json): first run 25 of 27. The two that failed were faults of the TESTS, both mended, no rule changed:
  (1) the band drawer was asked to be within 0.35 px at every slope; along the grid and the diagonal a stroke is quantised to whole pixels
  (1.5 px asked: 1.04; 2.3: 3.04), on slanted lines it is within 0.23 px; the check now says so. (No final rule uses that drawer.)
  (2) I expected large2 as the set maker ran it to leave the last 4 px of every vessel unmarked; that holds for thin ridges only (wide
  vessels are taken from a mask and reach the border); the check now plants a thin bright line into the border: marked up to it with the
  mirrored border (0.75 of its last 2 px), not at all without.
  Second run: 27 of 27 hold. Among them: planted widths 2 / 3 / 5 px read 2.00 / 3.15 / 5.01 (with noise 2.17 / 3.19 / 5.00); `all` marks a
  line above the cut along its whole course 3.2 px wide where it is 3.6 px wide at the cut, 5 % of a line 9 grey levels below the cut, none
  of the ground; thick: the bright line is thick 4.8 px wide (5.1 at the rule's level), the clear dim line (z 0.75, step 1.65) gets a centre line
  and no thick pixel, the faint one (step 0.43) nothing; deep: rings within 25 px of the dark disc traced (1.0, 1.0, 1.0), rings beyond and a
  faint ring not (0.0); the truth takes away every mark on a line that is in no truth and adds none; large2 marks planted z of 5.0 to 6.8
  and not 0.75, strokes 4.05 px for a line of 4.6 px (less 0.51).
- `make_sets.py sprouts {svc,dvc,inner} --limit 2`: 4.5 / 2.5 / 1 s per picture (three sets at once for svc and dvc). The truth lies on
  its picture (grey on the truth 109.5 against 72.2 on the flipped truth, picture mean 69.7). First numbers: all 0.516 of the picture
  (real 0.434), thick 0.168 (0.157), thin lines 11.6 to 11.9 mm/mm2 (10.0), deep lines 1.4 to 1.6 (1.12), large 0.063 (0.066).
  The truth takes almost nothing away (0 to 2 % of the marks): in these pictures 46 % of the superficial pixels are a true centre line or lumen.
- 20:46 the chain of all sets started (units and sprouts; svc, dvc, inner), then set_tables.py, harness_check.py, make_sheets.py.

## 20:45 to 21:18 The sets; the rules read on the training parts and, once, on the validation parts
- 20:45:20 to 21:14:57 `make_sets.py` for units and sprouts, svc / dvc / inner: 14 sets of 96 pictures (the fitted rule and the variants s
  and l for svc and dvc; inner has no variant), 393 + 444 + 251 + 257 + 204 + 222 s. Then set_tables.py (out/set_statistics.md),
  harness_check.py (the harness's own check functions, no PyTorch: 14 of 14 pass, no warning for the tests each set is meant for),
  make_sheets.py (five sheets). 136 MB in all.
- What the labels of the sets hold (means of 96 pictures; real training part / before / now):
  units svc: all 0.434 / 0.469 / 0.448 of the picture; thick 0.157 / 0.251 / 0.190; thin lines 10.0 / 18.2 / 13.3 mm/mm2; thick or thin
  0.198 / 0.314 / 0.250. sprouts svc: all 0.434 / 0.537 / 0.513; thick 0.157 / 0.224 / 0.171; lines 10.0 / 17.8 / 13.4; union 0.198 / 0.309 / 0.241.
  deep lines: units 1.12 / 3.05 / 1.32, sprouts 1.12 / 3.49 / 1.52 mm/mm2 (zone found in every picture).
  inner, large: units 0.066 / 0.061 / 0.061 of the picture, but skeleton 2.81 / 2.73 / 2.01 mm/mm2 and stroke 2.37 / 2.27 / 3.07 px:
  on these pictures large2 in its picture form marks fewer, wider pieces than the graders (on real training pictures it gives 2.1 mm/mm2 at 2.7 px).
- Before the numbers came I expected the fitted rules to mark on the simulated pictures what the graders mark on real ones. R: not quite.
  Thick and thin come out a fifth to a third above the real labels (thick 0.19 and 0.17 against 0.157; lines 13.3 against 10.0), the
  variant s lands on the real amounts (thick 0.150 / 0.138, lines 8.7 / 7.9 mm/mm2). The rules read the picture, so this is a statement about
  the pictures: at the graders' look they hold more vessel than the real ones (the set maker found the same for large vessels: 1.21 times).
- The truth takes almost nothing away: 0.0 % of the pixels of all, thick and large, 0.5 to 2.4 % of the superficial lines, 0.0 to 0.1 %
  of the deep lines. In the form "all" 46 % of the superficial pixels are a true centre line or lumen, so nearly every mark has a vessel
  next to it. The labels of these sets are in effect the rules on the pictures.
- Sheets looked at by me, an AI model (weak evidence): the rule `all` on two Giarratano training regions is the graders' label but for
  single pixels and specks in the avascular zone (Dice 0.874 and 0.889); on the simulated pictures thick follows the bright trees with
  ragged widths and the lines form nets where the labels before were a dense scatter of short pieces; the deep label is a broken ring
  where the label before was a filled band.
- 21:15:40 `fit_rules.py read train` (out/rules_train.json): all Dice 0.875 (0.881 with the label as truth); thick found 0.709, right 0.702,
  Dice 0.704 (0.741); lines found 0.852, right 0.813, cl-F1 at 3 px 0.881 (0.938); thick or thin Dice 0.664 (0.696), marked fraction 0.198
  (graders 0.198); deep found 0.848, right 0.763, cl-F1 0.833 (0.944), 1.153 mm/mm2 (1.120).
- 21:15:56 `fit_rules.py read val`, ONCE (out/rules_val.json; the command refuses a second run): all Dice 0.864 (0.873); thick found 0.728,
  right 0.669, Dice 0.696 (0.746), fraction 0.155 (graders 0.143); lines found 0.822, right 0.796, cl-F1 0.847, 9.49 mm/mm2 (10.21); thick or
  thin Dice 0.640 (0.680); deep found 0.757, right 0.619, cl-F1 0.706 (0.872), 1.165 mm/mm2 (0.914): on these five eyes the deep rule marks a
  quarter more than their graders did.
- Reading: the rules carry to the validation parts with a loss of 0.01 (all, thick), 0.02 (union), 0.03 (lines) and 0.13 (deep, five
  pictures). And a thing to say plainly: the union of thick and thin by my rule has a Dice of 0.66 with the graders (0.64 on validation);
  the harness's best filter has 0.740 / 0.719 on that label, the sets of round 2 0.69 to 0.70. A network that learned my rule perfectly would
  not beat them on Dice. The deep rule is the other way: cl-F1 at 3 px of 0.83 / 0.71 where the best filter has 0.367 / 0.353.

## 21:18 to 21:26 large2 checked; where lines end; how far beside the vessel a hand-drawn line lies; a fault of my check
- `fit_rules.py large train` (every fourth training eye, 35; 151 s): my take-over WITHOUT the mirrored border gives the set maker's own
  numbers (Dice 0.753, fraction 0.0549, skeleton 2.06 mm/mm2, stroke 2.71 px; his log, on all 140: 0.754, 0.0548, 2.07, 2.69), so the rule
  was taken over as it stands. With the border: Dice 0.770, found 0.726, right 0.825, fraction 0.0577 (graders 0.0659), skeleton 2.16 (2.82),
  stroke 2.71 (2.37) px. The graders' label as truth: Dice 0.795. `large val`, once (10 eyes): 0.768 with the border, 0.751 without, 0.794 with
  the label as truth.
- `measure_graders.py ends` (out/line_ends.json): superficial lines: 6,044 ends in 25 pictures (689 connected lines); 15.8 % at the border,
  19.4 % where the picture's centre line ends too, 64.8 % where it goes on. Where it goes on: step under the traced end 1.39 SD (median),
  of the line ahead 0.95; ahead is dimmer in 72 %. Deep: 1,160 ends (334 lines); 0 % / 19.7 % / 78.9 %; 1.93 against 1.38; dimmer in 68 %.
  Reading: a traced line stops where the vessel grows dim; the fitted S_THIN (1.25) lies between the two medians. Limit of the measure:
  in a dense net some centre line lies ahead of nearly every end, so "goes on" is an upper value.
- H: a hand-drawn line wanders smoothly beside the centre line of its vessel. `wander.py measure` (out/line_offsets.json): of the pixels of
  the superficial lines off thick 32.4 % lie on a centre line that the picture shows, 46.5 % one pixel beside, 9.0 % a diagonal step, 9.5 %
  two pixels, 2.6 % further (mean 0.85 px); deep 48.0 / 45.2 / 3.8 / 2.6 / 0.4 % (mean 0.57 px). R for "beside": holds. R for "smoothly":
  NOT shown: along a line the distance loses its correlation within 2 px (0.38 at 1 px, 0.07 at 2 px, none beyond). That is the distance to
  the NEAREST centre line of a dense net, and the nearest one changes along the way; the measure cannot tell a smooth wander from a jump.
  So the variant g1w takes the SD from the measurement (1.20 px: the Gaussian offset that leaves 32 % of the pixels on the line) and the
  length (8 px) by assumption; `wander.py` says so in its code and in the meta.json of the sets. A first run of the sets with the
  measured "length" of 1 px (white jitter) was overwritten.
- `wander.py test`: a straight line wanders by the asked SD (0.65 for 0.6 px; 1.02 for 1.0 px), stays one line, keeps both ends; a crossing
  stays a crossing.
- `check_sets.py`, first run: registration holds in every set (every label fits its own picture better than the mirrored one in 96 of 96
  pictures; e.g. grey under thick 142 against 69), no marked pixel of `all` or of a line lies off the truth, every picture is its source
  file byte for byte. But 14 sets were flagged for "a 2 x 2 block in the thin label". Counted: 8.4 such blocks to a superficial picture
  (of 10,400 line pixels), 0.4 to 0.7 to a deep one; the thinning leaves them at branchings. The hand-drawn lines of ROSE-1 hold 0.6 to a
  picture (7 of 25 pictures have one). One more thinning would take 180 pixels to remove 7 blocks. Decision: the labels stay, the rule is
  not touched after the validation reading, the check counts the blocks instead of calling them a fault. "One pixel wide" holds but for
  those blocks; the harness does not ask for more than a mask.

## 21:26 to 21:35 The wander sets, three times; the checks of all sets; the answer filled
- g1w, first form (each path between two branchings moved by itself, branchings held still; SD 1.2 px, lasting 8 px): 66 % of the line pixels
  stayed where they were. The graders' lines leave 32 % on the centre line. Cause: in a net the paths are a few pixels long and their ends
  were held. H: a displacement of the whole label (two smooth random components, lines and branchings moving together; the lines grown to
  three pixels, moved, thinned again) gives the asked wander. R: holds on planted lines (`wander.py test`, 4 of 4): SD 0.64 / 0.99 / 1.17 px
  for 0.6 / 1.0 / 1.2 asked; share of the pixels still on the line 0.61 / 0.40 / 0.33 where a Gaussian offset leaves 0.60 / 0.38 / 0.32; one
  connected line in every draw; a crossing stays one line in 20 of 20 draws.
- Second form on the sets: 31 % of the line pixels on the line before, but lines 13.9 and 14.3 mm/mm2 and the share of line pixels on thick
  down from 0.48 to 0.38: the centre lines of the thick vessels had wandered out of their vessels. The offset was measured on the lines
  OFF thick. Third form: only the lines off thick are moved, the centre lines inside thick stay. A fault of mine on the way: moving all lines
  and cutting afterwards left a second line beside every thick vessel (lines off thick 7.8 instead of 6.6 mm/mm2); mended by moving the
  lines off thick alone. Final sets g1w_units_svc, g1w_sprouts_svc: of the line pixels off thick 29 % lie where they lay before (graders:
  32 % on a centre line), lines 13.35 and 13.62 mm/mm2 (13.32 and 13.43 before the wander), share on thick 0.473 (0.478).
- `check_sets.py` (all 16 sets; out/check_sets.json): 0 faults. Every label fits its own picture better than the mirrored one in 96 of 96
  pictures of every set; no marked pixel of `all` further than 2 px from the truth, no line pixel off it; every picture is its source file;
  no two acquisitions share a label; blocks of 2 x 2 in the thin labels 7.1 to 8.4 to a picture (g1 svc), up to 26.7 (variants), 0.3 to 1.1 (dvc).
- `harness_check.py` (the harness's own functions, no PyTorch): 16 of 16 pass. The harness's real command has not been run: the queue of
  the transfer experiment trains back to back (about 190 s a training, 10 s between two), and a check would have PyTorch loaded beside one.
- rules_answer.md: sections 1 to 5, 9 to 11 written by hand; sections 6 and 7 by `fill_answer.py` from out/rules_train.json, rules_val.json,
  large2_*.json; section 8 by `fill_sets_section.py` from out/set_statistics.json, check_sets.json, harness_check.json.

## 21:35 to 21:38 What the rules mark, read back by lumen; two sentences of the meta files
- `what_rules_mark.py` (out/what_the_rules_mark_by_lumen.json; the truth used for a table only): share of the lumen pixels of a class of
  lumen that a label covers, every fourth picture. thick (units / sprouts): 0.21 / 0.15 at 8 to 10 um, 0.50 / 0.43 at 12 to 14, 0.82 / 0.78 at
  16 to 18, 0.97 / 0.96 at 20 to 23: half at 13.0 / 13.9 um. A line within a pixel: half at 6.5 / 7.5 um. large on the inner pictures: 0.13 at
  18 to 20 um, 0.29 at 20 to 23, 0.56 at 23 to 27, 0.73 at 27 to 35, 0.83 / 0.80 above: half at 24.2 um.
  Before the numbers I expected large2 on these pictures to start near the set maker's 18.2 um. R: it starts near 23 um. His cut was
  calibrated on the form "loss"; on the form "all" a rule that reads the picture marks fewer large vessels (2.0 mm/mm2 against the graders'
  2.8 on real eyes). Likely the brighter bed lowers the z of a vessel; I did not measure z by lumen on these pictures.
- meta.json of all 16 sets: the sentence of round 2 "The labels do not depend on the acquisition: one label per eye and form" had been
  copied and is false here; replaced by "Every acquisition has a label of its own, made from its own picture". "groups of fewer than 1
  marked pixels are dropped" replaced by a full stop. make_sets.py mended to write both so. The checksum of make_sets.py that the meta
  files record is of the version that wrote the labels (the two sentences are the only change since). The harness's check functions
  pass again for all 16 (meta text is not part of a set's fingerprint: pixel size, device, slab, role, pictures and labels are).

## 21:38 to 21:42 Closing checks
- `tests.py` once more on the code as it stands at the end: 27 of 27 checks hold.
- `verify_sets.py` (out/verify_sets.json): three pictures of every set (e6301_a0, e6312_a2, e6324_a4: an odd seed, an even seed, a validation
  eye) labelled again from their pictures by the final code and compared with the files pixel for pixel; for g1w the wander again from the
  same random numbers, and `all` / `thick` as the very files of g1. 96 labels of 16 sets, 0 differ.
- `check_nan.py` on the final candidates: 2.7 % of the centre lines of a ROSE-1 superficial picture belong to a "wide vessel" (the answer
  said 4 %, the number of the first candidates; corrected to 3 %); 0.5 % of the length has no ridge profile.
- Intermediates deleted: the 60 cached fronts of ROSE-1 pictures under octa/restricted/grader/cache/ (87 MB) and the 21 of Giarratano
  under work/cache/. Left under octa/restricted/grader/: look_rose1_train_01.png, look_rose1_train_13.png, look_rule_svc_train_01.png and
  sheet_rules_on_rose1_training.png (new: `sheet_rules_rose.py`; training pictures 01 and 13, both slabs: picture, graders' label, the final
  rules' marks). Looked at by me, an AI model: thick follows the same trees as the graders' with a few twigs more or fewer, the rule's lines
  are shorter pieces where the graders' are long nets, the deep ring lies where the graders' lies and is more broken.
- A trap found on the way: grader.py puts the measuring judge's code folder first on the import path, and that folder holds a
  `make_sheets.py` of its own; `import make_sheets` after `import grader` gave the judge's. Only the new sheet script imports it (first,
  with an assertion); no other name of mine exists in the folders that get on the path (checked by listing them: the judge's, the
  harness's, the set maker's; the set maker's `tests.py` is never imported, mine is only run).
- Folder: 155 MB (sets 150 MB). Nothing was written outside octa/grader/ and octa/restricted/grader/.

## 21:43 to 21:50 Two comparison sets with the lumen-cut label
- Sheet simulated_inner_large.png looked at (by me, an AI model): large2 in its picture form marks the trunks that the label before
  marked, in pieces with gaps at crossings and dim stretches, with wider strokes; thinner large vessels are missing in places.
- The coordinator's note 2 asks for "large2 labels on r2_units_all_inner and r2_sprouts_all_inner". The task defines a label as the
  rule applied to the picture; the sets of round 2 that scored 0.867 carry the OTHER form of large2 (cut by lumen). Both readings are now
  served: `g1_<pattern>_inner` (the picture form) and, new, `g1lumen_<pattern>_inner` (`make_lumen_sets.py`): the pictures of
  r2_<pattern>_all_inner with the label files of r2_<pattern>_loss_inner_large2, byte for byte. That label is made from the network: it
  is the same for every acquisition and for both forms (no capillary reaches 18.2 um; arteries and veins are shown by every form), so it
  IS the lumen-cut label of the form "all". Its meta.json says in capitals that it is not a rule of the picture and names its renderer
  numbers (lumen 18.2 um, width model 18.89 um and 0.904, calibrated by the set maker on the form "loss", not again for "all").
  Statistics: 0.0818 and 0.0837 of the picture, 3.22 and 3.28 mm/mm2, strokes 2.57 and 2.58 px (the set maker's own numbers for his sets:
  0.0819 and 0.0838). check_sets.py: 0 faults (the label fits its picture better than the mirrored one in 96 of 96); the harness's check
  functions: pass. 18 sets in all; the folder holds 172 MB.
- With them a training on OCTA-500 can tell the form of the label from the pictures: g1_units_inner against g1lumen_units_inner (same
  pictures, two labels) and g1lumen_units_inner against r2_units_loss_inner_large2 (same label, two forms of the pictures).

## 21:51 to 21:58 The border of the picture (ROSE-1 superficial, training pictures 01 to 25): a reading, nothing fitted

- Question: the task asks which lines are in the label by their distance from the edge of the picture. The table of step 1
  (out/graders_marks.json) had it and the answer did not: Giarratano's regions lose nothing at the border (0.97 of the centre lines
  marked within 2 px of it, 0.87 more than 16 px in, where the avascular zone lies). In ROSE-1 the marked share falls towards the
  border. Is that the look (dimmer vessels there) or the graders, and does the fitted rule follow?
- Run: code/border_reading.py (fronts computed again in memory, nothing cached, nothing image-like written) -> out/border_reading.json.
  Per class of distance from the border, 0-4 / 4-8 / 8-16 / 16-32 / more than 32 px:
  centre-line pixels in pieces per picture 960 / 779 / 1575 / 2978 / 10006; mean z 0.68 / 0.71 / 0.71 / 0.70 / 0.71; mean step
  1.06 / 1.32 / 1.35 / 1.35 / 1.38.
  graders' thick: 0.21 / 0.28 / 0.31 / 0.33 / 0.38 of the centre lines; the rule picks 0.16 / 0.18 / 0.18 / 0.17 / 0.18.
  graders' line within 2 px: 0.32 / 0.44 / 0.50 / 0.54 / 0.62; the rule picks 0.28 / 0.36 / 0.38 / 0.37 / 0.42.
  At the same look: graders' thick at z 1 to 1.5: 0.36 / 0.50 / 0.56 / 0.60 / 0.63; at z 1.5 to 2: 0.72 / 0.73 / 0.83 / 0.86 / 0.85.
  graders' line at a step of 1.25 to 2: 0.53 / 0.54 / 0.59 / 0.66 / 0.76; at 2 and more: 0.85 / 0.89 / 0.93 / 0.95 / 0.96.
  Of the pieces the rule picks, the graders have a line at 0.65 / 0.73 / 0.76 / 0.81 / 0.87, and thick at 0.77 / 0.88 / 0.92 / 0.94 / 0.92.
- Reading: the look is the same up to 4 px from the border (z 0.70 to 0.71; in the last 4 px the step reads lower because the
  profile across is cut). The graders mark less towards the border AT THE SAME LOOK, and from about 32 px (0.3 mm) in, not only in the
  last pixels: it is the graders, not the picture and not the front end. The fitted rules do not know the border: they pick the
  same share everywhere, so near the border a third of the rule's lines lie where the graders have none (0.65 against 0.87 inside).
  The frame of 32 px is 38 % of a picture. No rule was changed for it (the validation part has been read; a rule with a term for the
  border would be a new rule with a new tag) and no set carries it. It goes into the answer as a finding and as a thing not done.
- Checked on the way (six training pictures): of the 21,238 centre-line pixels of a picture 16,397 lie in pieces and 4,841 are
  branching pixels; the shares "of the centre lines" of step 1 are shares of the pixels in pieces. The rule's centre lines of thick:
  2,908 px in picked pieces, 4,031 px with the branching pixels that touch them = 4.7 mm/mm2 by the set maker's length measure
  (graders' lines inside thick: 3,640 px, 4.4 mm/mm2). So 0.18 of the pieces and 4.6 mm/mm2 are the same lines.

## 22:00 to 22:04 The harness's real command, and the end

- 22:00:46 the queue of the transfer experiment wrote "queue ended: 46 trainings run, 0 failed"; its lock file was gone and no
  process on the machine had PyTorch loaded.
- Run: code/harness_check_full.sh 120 (the harness's own `evaluate_simulated.py --set SET --tag NAME --check-only` for each of the
  18 sets, one at a time, nice 15, each started only at a moment without another PyTorch process) from 22:01:01 to 22:02:45.
  Result: 18 of 18 exit 0 (out/harness_check_full.txt; failed 0, not run 0). The superficial sets carry the expected warning for the
  one test they are not meant for (rose1_dvc: slab of the set svc, of the test dvc); no warning for the tests they are meant for.
- These calls were --check-only: the command stops before any real picture is loaded, trains nothing and writes no record.
  Checked afterwards: no file of a tag g1* in eval/runs, eval/runs_dev or eval/weights; those folders last changed at 22:00:11 (the
  queue's last training). eval/protocol.md changed at 22:01:11: that was the transfer experiment's own closing step
  (fill_protocol.py, its log, "protocol.md filled; 643 values"), not these calls. Its log notes at 22:02 that another session started
  evaluate_simulated.py on a set under octa/grader/sets: that was this check; it was no development run, so the harness's
  check_protocol.py is as that experiment left it.
- No set was written or changed after 21:48:22 (the newest file under sets/), so both checks (the harness's functions without
  PyTorch at 21:48, the real command at 22:01) are of the sets as delivered.
- Answer: section 8 filled with the result (fill_sets_section.py with the sentence); section 11 corrected (the real command WAS run);
  section 2 has the reading of the border; section 9 says that the wandering lines are a third variant of the superficial lines,
  one more than the task allows, and which one to leave out.
- State at the end: 18 sets (166 MB), folder 172 MB; octa/restricted/grader holds four pictures and nothing else (the 60 cached
  fronts were deleted between 21:38 and 21:42; border_reading.py cached nothing); no array, cache or .pyc under octa/grader; no process of mine
  left. No NOTE_FROM_THE_COORDINATOR file appeared (looked at the start, before the sets, at 21:45, 21:53, 22:03 and now).
- Not done: no training (none was asked for in this stage and none was queued); no test part opened; the border is in no rule.
