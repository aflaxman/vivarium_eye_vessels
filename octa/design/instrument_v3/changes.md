# The OCTA instrument model: every change of version 3 against version 2

4 December 2026. Version 2: `design/instrument_spec.md` (md5 230a7a93dd1b101d18b1fe9fb2019558). Version 3:
`design/instrument_v3/instrument_spec_v3.md`. One row per change. All evidence files are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`
unless a row says otherwise. "Checked" names the independent check that stands behind a row; "no" means
that nobody but the builder of the result has held it, and such a result enters version 3 only as a
question, a hypothesis or a declared option. "Built" names the module or test of the built core (branch
`wip/octa-instrument`, built and checked at f929a9f; its tip is 7315828) that the change touches, or the work package that will hold it.

**Reworked after two reviews of version 3** (`design/instrument_v3/review_evidence/review.md`, findings R1
to R18, and `review_builder/review.md`, findings A1, A2, B1 to B8, C1 to C25, D1 to D12). Every row below
says what the text says now. The last two parts of this file say which rows the rework changed, and for
every finding whether it held and what changed; the files as the reviewers read them are in
`design/instrument_v3/before_reviews/`.

**Citations of the two sources whose numbers this file quotes and whose data it must not carry.** ROSE-1
(restricted, for academic research only; numbers with this citation and no picture, label or array): Ma et
al. 2021; Hao et al. 2022; doi:10.5281/zenodo.12775880. The raw volume (its record states no licence;
numbers with this citation and no series of values, no array, no picture): Jie, Ruiz Lopera, Bouma,
Uribe-Patarroyo, figshare 2026, doi:10.6084/m9.figshare.30334420.v1, with the preprint bioRxiv 2026,
doi:10.64898/2026.09.30.755749.

Short names of the evidence: **raw** = `rawlaw/raw_answer.md`, check `rawlaw/verify/raw_verify.md`;
**cont** = `continuity/model/model_answer.md`, check `continuity/verify/verify_answer.md`; **update** =
`round2/judging/render/update.md` (no check); **forms** = `forms/fit/fit_answer.md`, check
`forms/verify/verify_answer.md`; **content** = `forms/content/content_answer.md` (no check); **transfer** =
`round2/judging/transfer/results.md`, check `round2/judging/transfer/verify.md`; **sets** =
`round2/judging/sets/README.md`; **grader** = `grader/rules_answer.md`, `grader/runs/out/tables.md`, check
`grader/verify/verify_answer.md`; **journal** = the journal of the build (thirteen reports; its departures
and findings in `design/instrument_v3/work/journal_departures.txt`); **last check** =
`design/instrument_v3/LAST_CHECK_RESULT.md`; **cap3** = `design/v3/capillaries_spec_v3.md`; **note 0220** =
`design/instrument_v3/NOTE_FROM_THE_COORDINATOR_0220.md`; **digest** =
`design/NOTE_instrument_amendment_1905.md` (the coordinator's digest of the raw volume, with its addition
of 22:00 UTC); **review E** = `design/instrument_v3/review_evidence/review.md`; **review B** =
`design/instrument_v3/review_builder/review.md` with its scripts in `review_builder/work/`; **rework** =
the scripts and their outputs in `design/instrument_v3/rework/`.

| # | Section | Version 2 said | Version 3 says | Evidence | Checked | Built |
|---|---|---|---|---|---|---|
| 1 | preamble | the evidence of versions 1 and 2 | adds the evidence of version 3 with its checks, the rule that a check's wording holds, the citation and the limits of the raw volume, the words form, built core, D17, I1, I2, W; that the preprint of the raw volume was read after the experiment and its check (5.24 um per A-line and 11.2 um per place: the scale that the experiment assumed holds to 2 %); that two reviewers read the text and where their findings are | all of the above; digest | the scale: the coordinator's reading of the preprint, by nobody else | none |
| 2 | 0, D4 | the law of one look is log-normal (assumed) | a declared form of the preset: `lognormal` (held by every preset) or `weibull`; no preset moves before the joint fit | raw (the Weibull form at the voxel and at the model's cell); forms (pictures do not decide the law) | yes: raw check; forms check, line 1 in its narrower wording | `presets.py`, `acquire.largest_look`, `presets.looks_gain` (package C); T-P6, T-A20 |
| 3 | 0, D5; 3.4 | the overlap constants are start values, fitted in steps 1 and 2 | they stay as published numbers and start values; fits on real layouts can neither confirm nor replace them; the 0.14 of the renderer update is no constant of the device, its reading as "the looks of I1 paid back" is the update's and unchecked, the fit on real layouts did not show it, and why every fit returns less than 0.32 is open (the constant, the lumen given to a traced line, or the count of looks); the Triton's beam is open | forms; update | yes: forms check, lines 3 and 7, and its 3.3; the update's reading: no, and named so | words of `EVIDENCE` (C) |
| 4 | 0, D7; 3.9 | static noise by zones, K a straight line | the same, and a declared option `scale_per_um` (0 everywhere) that is no law of the instrument | update (the number); raw (static tissue alone does not give it, a cut does); forms (a mask or a black point does not make it in this family) | update: no. Raw check and forms check, line 10: yes | `presets.Noise` (C); `compose.static_noise` (6); T-A12 |
| 5 | 0, D8; 3.8 | one tail weight for every vessel | the same, and a declared option: a weight that rises with the calibre (`tail_by_calibre_um`, 0 everywhere; start value of the option 37.5 um), w = `tail_weight` x (1 - exp(-d / h0)) / (1 - exp(-35 / h0)), not capped: 0.406, 0.540, 0.635, 0.718 at 19.4, 28.9, 37.5 and 47.0 um, 0.160 under a capillary of 6.5 um; which pieces count, and d as twice the drawn radius | raw (0.47, 0.48, 0.61, 0.71 at 19 to 47 um; own grain) | yes: raw check (the weight under a capillary and right under a lumen were not derived again, and the text says so); the numbers of the formula were computed by both reviews and again in the rework | `presets.py` (C); `compose.tail_weights` (6); T-A11 |
| 6 | 0, D11; 4.3 step 1 | `smooth_px` fitted on the edge of wide vessels and the width of ridges | its values stay; it is not fitted on the edge of wide vessels nor on the width of ridges of a tracer's layout; step 1 fits nothing and reports | forms | yes: forms check, lines 8 and 13 | `vnv/octa_fit.py` (9) |
| 7 | 0, D12 | labels in the acquired geometry | adds that the principle is D21 and the large-vessel label D22 | grader | yes: grader check | `labels.py` (8) |
| 8 | 0, D17; 3.2; 3.7 | a lumen has one look and one more per 5 um; an A-scan sees 8 looks because "the reflectance falls under blood" | the count of looks is a declared form (`plus_one` as built, `at_least_one` = I1), open; the limit of looks is a model of the device's output, not of the light; three things that would decide the count, the third the raw check's own (a synthetic through an instrument), run by nobody | cont (I1); raw (the measure read as "keep D17" does not see a lumen; no limit in blood) | yes: cont check; raw check ("does not follow"; its fault 1 with its remedy); forms check, line 2 | `raster.occupancy`, `presets.looks_rule` (C); T-R5 |
| 9 | 0, D18; 4.3 | fits use development parts | adds: the numbers of `angiovue_3mm` on all 39 ROSE-1 scans are marked and listed by a test; validation parts are not clean for pictures of a renderer fitted on the whole development part; check parts are named beforehand, from a search of every row file of the experiments and not of their design files (ROSE-1: five scans; OCTAGON: eight eyes; AROMA: thirty scans; Edinburgh regions: none) | journal; transfer; forms; rework (`rendered.py`, `rendered_out.txt`: 54 row files) | yes: transfer check (its section 6, point 4); forms check (fault 6); last check. The lists: both reviews searched the row files and so did the rework; the reviews differ in two ROSE-1 scans and the row files under `restricted/forms` decide (the last part of this file, R1 and A2) | `tests/test_octa_presets.py` (built); `vnv/octa_fit.py` (9); T-F1 |
| 10 | 0, D20 (new) | - | forms are words, numbers are numbers; no number of a preset changes without a fit that returned it with the numbers it depends on and a check on an unused part | raw (the numbers move together: 1.74, 1.96, 1.72, 1.56); forms (entered pairs were never fitted) | yes: raw check (fault 8, section 6); forms check (fault 2); cont check | `presets.py` (C); 4.3 |
| 11 | 0, D21 (new); 6 | "nothing is detected in the picture" | a label is drawn from the truth; a rule that reads the picture may choose among true vessels and never draws; rules of the picture alone are measuring instruments; a policy is data. What the grader experiment measured of the graders (curves by brightness and width, line ends, offsets) is its first stage's and was not made again: hypotheses for a policy until package 9 measures them | grader (30 trainings of labels read from the picture) | yes: grader check ("a label that is a function of the picture is a filter"); its section 7 lists the first stage's measurements as not checked | `labels.py` (8); `vnv/octa_graders.py` (9); T-L11, T-L12 |
| 12 | 0, D22 (new); 6.5; 6.7 | `policy_large`: role 0, median lumen from 19.8 um, strokes of 2.3 px | arteries and veins from a lumen cut, each as wide as it looks less a margin; cut and width curve by a calibration that is run after every change of the renderer (18.2 um and (18.89 um, 0.904) are the round 2 renderer's); Z_STAR 1.61 and the margin 0.51 px are the graders'; a calibration is a record in `labels.CALIBRATIONS` (the digest of the preset, slab, pixel size, the digest of the parameters of the networks, eyes, cut, stroke), and a data set says "calibrated" exactly when a record matches | sets, section 4; transfer; grader | yes: transfer check (the two numbers made again from stored profiles; +9.6 and +3.7; the lumen cut and the width curve themselves "not made again"; the areas under the curve 0.976 and 0.828 are the set maker's and were not made again); grader check. The record: new, by nobody | `labels.py` (8); `presets.digest` (C); `vnv/octa_graders.py` (9); T-L13, T-G1 |
| 13 | 0, D23 (new); 3.9; 7.3 | a folder `inner_retina` for OCTA-500, without a reason | a training set has the slab of its test's pictures; table "which slab for which use" | transfer (+11.8, +3.5, +0.9) | yes: transfer check, Q1 | `dataset.py` (10) |
| 14 | 0, D24 (new); 2.1; 12 | thirteen roles; role 0 kept, 1 pathway, 2 to 12 the rest | the format as cap3 has it: twelve roles; the instrument reads kind, bed and `TREE_ROLES`, and finds the two roles that it writes in the format's tables. The sources of the built core read a network of twelve roles as they are (one role found by a name that the port keeps; the range of the roles from the description); what the port breaks is the test helpers at import and eleven test lines | cap3, section 1.3; the built code; review B (`port_roles.py`) | the built code was run with the port's tables swapped in, by review B and again in the rework | `scene.legacy_network`, phantoms of `vnv/octa_measures.py` (the lookup by rule instead of by name), `tests/octa_helpers.py` and eleven test lines (C); T-C9 |
| 15 | 0, D25 (new); 1.1 | names as designed | where the built core differs, the built layout stands | journal; last check | yes: two reviews and the last check | none (the text follows the code) |
| 16 | 1.1 | module list; `preset(name, **changes)`; "everything else is private" | modules with their state; the 74 public names as built; new modules `compose.py`, `motion.py`, `vnv/octa_graders.py`, `vnv/octa_continuity.py` (package 11a); `preset(name=None, /, **changes)`; the rule "Doors"; new public names that other packages need: `presets.digest`, `presets.rests_on_all_scans`, `presets.NOT_CLAIMED`, `acquire.settings_without_a_step` (until 7b), `labels.CALIBRATIONS`, `dataset.KNOWN_MISSES`, `dataset.scene_of` | journal (fix: departures 1, 2, 12, 14); review B (C13, C14, C15, B7) | the built names: yes, last check and review B (`sigs.py`); the new names: specified, not built | `tests/test_octa_package.py` (`PUBLIC`) |
| 17 | 1.2 | scene and acquisition as designed | adds "As built": cells kept sparse, `Scene.cell`, `cached`, `kept`, `without_cache`; nothing of a scene can be written to; counts; the core takes two kinds of scan and refuses the nominal one | journal (packages 4 and 5; reviews; fix) | yes: last check | `scene.py`, `acquire.py` (`_WITHOUT_A_STEP`) |
| 18 | 1.3, point 4 | `STREAMS` in `acquire.py`; key = cell + 1000 | `STREAMS` in `randomise.py`, 7001 to 7008, never 0 and above every key (numpy takes a seed in words of 32 bits); new stream `plateau` 7009; `DATASET_STREAMS` 7101 to 7103; generators only for cells that hold lumen; the key of every generator, also of the steps that are not built (`tail`, `plan` with three generators, `strips`, `texture`, `floaters`), with draws of fixed size | journal (randomiser; integration); review B (C21); a built test fixes `noise` at (0, zone) | the built keys: yes; the keys of the steps not built: this text's | `randomise.py` (C adds one stream); 6, 7a |
| 19 | 1.3, point 9 (new) | - | between numerical environments nothing is promised to the last bit; stored numbers with a tolerance | journal (second review, finding on processors; fix) | yes: last check | tests (tolerances), built |
| 20 | 2.1 | the list of what is read; seventeen cases | the same under cap3: `meta["roles"]`, `flow["solved"]`, the list of `check_network` as built, the border as built, the count `segments_over_15um` (defined), pieces of 12 and 12.5 um; `tree_segment` is not used to group; the note on the cell-free layer only where a speed is read | cap3; journal; review B (D8, D11, B5) | built code read | `scene.py` (C); T-C9 |
| 21 | 2.2 | surfaces; a minimal shape of `z_ilm` | as built (what `from_layer_grid` refuses; no depth outside the grid); `z_ilm` is 0 in a network of the port; what the base's changed defaults move (computed here for one eye: `z_rpe` by up to 1.15 um, `ZEISS_IPL` by up to 0.8 um) | cap3; the development branch at 3cbe420; a computation made for this text | the computation: made again by both reviews | none; `scene.legacy_network` keeps the older numbers |
| 22 | 2.3 | adapter writes roles 0 and 9 | the two roles by lookup; the adapter keeps the outer retina of the files it was written for; the cached files are read by five built test functions with 14 cases, named | last check, finding 8 (c); D24; review B (D4: collected at 7315828) | yes | `scene.legacy_network` (C: docstring, lookups) |
| 23 | 3.1 | k_bottom = ceil(max(..., greatest depth + radius) / 5), over the whole network | by a floor with 10^-6 um of room at both ends; over the pieces that can reach the fine grid; 44 and 45 cells where 3.14 has 55 | journal (scene; review; fix departure 0) | yes: last check ("depth axis: code unchanged, documents have the rule as built") | `scene._depth_axis`; `test_every_lumen_lies_inside_the_depth_axis` |
| 24 | 3.2 | one rule of the looks | two rules; as built: where pieces meet the looks sum to a little more; an upright piece | cont; journal (raster, departure 1) | yes | `raster.occupancy` (C); T-R2, T-R5 |
| 25 | 3.3 | the flow weight | as built (`flow_alpha_per_ms` 0; refusals); a network without a solve; the raw volume: saturated for wide lumens | journal; cap3; raw | yes: raw check ("stands for wide lumens") | `scene.py` (C: note) |
| 26 | 3.4, table | `overlap_b` 0.41, 0.52, 0.33 at 6 mm | 0.4145, 0.51575, 0.3335 | journal (fix departure 8) | yes: last check | `presets.py` (built) |
| 27 | 3.5 | displacements limited to 24 fine pixels | limited by the reach of the beam of the scan: 24 in focus, 17, 21, 16, 23, 17, 19 at 20 um of defocus, the end of the filter taken from the code that filters; record keys `shift_px` and `limited`. One convention for a displacement (um in the frame of the eye; offset and strips summed in um, rounded with `numpy.rint`, limited; the A-scan reads at fine column c + sx and fine row r - sy; `motion.shifts` returns an integer array (rows, columns, 2) and a mask). The order of the draws of a plan, so that the events at a smaller `motion` are the first events of the plan at 1. The reference script differs in three things, which the text names | both reviews of the built core (the gap); computed here; review B (B8, C1: `a6_motion_strip.py`) | the gap: yes; the reach numbers came out again in both reviews of this text; the rule of the reach, the convention and the order of the draws: no (new, not run) | `motion.py` (7a); `acquire.cells_at_a_scans` (7b); T-A13, T-A23 |
| 28 | 3.7, formulas | log-normal quantile; speckle as the reference script made it | the law by form, with the Weibull quantile functions and a rule for the mean of two or three (the last two tables are kept); the speckle series as built (stationary); a slab from the ILM takes every cell above its top | raw; cont; journal (package 5) | yes for the law (raw check); the rule for P = 2, 3 is this text's, held against 4,000,000 draws, and review B built it from the paragraph alone and got the table (`weibull.py`) | `acquire.py`, `presets.py` (C) |
| 29 | 3.7, plateau gain | `looks_gain(c, looks_max)` | a table for both laws; with a correlation along depth a unit of its own, by a reference column made with the chain's own `speckle_normals`, in blocks of under 100 MB. The quotients of the gains (0.740, 0.625, 0.713, 0.574) are not what the chain renders: the built core gives 0.697 for the first, because the beam averages the looks over the lumen | raw check (1.96, 1.72, 1.56 on model volumes); the construction is this text's; review B (`plateau_depth.py`, `plateau_weibull.py`, `ta20.py`); review E (`unit_v_depth.py`) | the numbers of the check: yes; the construction was run twice outside the package, by the two reviewers (1.716 to 1.717 and 1.546 to 1.548 at 11 and 18 um under the Weibull law at 0.60; within 1 % of what the built chain renders under the log-normal law); 0.697: run by review B and again in the rework (0.6965) | `presets.plateau_gain`, `randomise.STREAMS` (C); T-A20, T-A21 |
| 30 | 3.7, table and "since version 2" | four parameters | rows `look_law`, `speckle_pairs` (P 3 stands for all six pairs of four repeats; the three neighbouring pairs would be P 2; which a device uses is not known), `looks_rule`; what was learned of the law, the count, the correlation along depth; the fitted numbers that are not entered; trains | raw; cont; forms; update | raw, cont, forms: yes; update: no (named so); "as well a gamma or a log-normal law" is the raw answer's for three pairs and was not derived again (said) | `presets.py` (C) |
| 31 | 3.9, slabs | - | which slab for which use | transfer | yes | `dataset.py` (10) |
| 32 | 3.9, floor | the fit of step 5 on the core of the zone and the ring | where the fit of the floor is done (the core of the pit and the slope inside the zone from 0.7 of its radius; the ring is reported and not in the cost; the sentence kept from version 2 says so now); floor and density of the bed as a question | forms; content | forms check: yes; content: no (a question) | `vnv/octa_fit.py` (9) |
| 33 | 3.11 | resize of the picture | as built: the float maps resized and cut; the white per picture; refusals of a preset; a white per export (unchecked) | journal (fix departure 9); update | journal: yes; update: no | `acquire.py` (built) |
| 34 | 3.12 | the record | the keys as built; `forms` with `scale_per_um` of the two zones (C); `reflectance_parts` (6); `shift_px` of every volume and `limited` (7b); the unseen lumen as the mean of the volumes | journal (fix departure 10); review B (C23, C1, D12) | the built keys: yes, last check | `acquire.py` (C, 6, 7b) |
| 35 | 3.13 | not modelled | adds trains, a form of the looks that follows the light, a mask as a step of its own, a second source of beading, what differs between two scans of one eye | cont; forms | yes | none |
| 36 | 3.14 | cost from the scripts | adds the built core as measured (the table of the branch) | journal; last check | yes | none |
| 37 | 3.15 (new) | - | the forms in one table: settled, open, and why no preset has moved | raw, cont, forms checks | yes | `presets.py` (C) |
| 38 | 4.1 | the record of a preset | 28 fields as built, 32 with package C (the four new ones without a default; `Noise.scale_per_um` 0.0); evidence kind R, which no entry of the six presets has; the six new entries of `EVIDENCE` with their kinds; 74 and 78 entries as built, 80 and 84 with C; `SPECIFIED`; `interscan_ms` of two presets flagged (question 15) | journal (presets); review B (C16, D7) | yes for what is built | `presets.py`, `tests/test_octa_presets.py` (C) |
| 39 | 4.3 | seven steps, one number after the other; the table "which preset rests on what today" | the rule of a fit; check parts named from the row files, and what so small a part can carry (five scans: condition (a) can refuse and can hardly pass); step 0 (the real numbers again, on the fit part and on regions 1 to 30, and the table "real statistics by part"); step 2 the joint fit of the look with its procedure: candidates K0 to K4 defined; free and held numbers; the lumen curve of a layout made once with K0; a wide vessel as a stroke; a cost that has on the regions the two statistics that a region has, and that is never printed as a measure of realism; planted truths; nothing frozen beside a value that it was not fitted with; freeze; one check on three layouts (thin lumens as built, 1 um smaller, 1 um larger); entry by (a), (a') equal freedom, (b), (c) networks before presets, (d) no point value at an edge of its box, with a condition of its own for the law (the real grain of the two parts) and for the rule of the looks (all three layouts); the set that enters is the set that was checked. How an interval is computed; `--labels`; step 5 on vessel-free tissue; step 6 by class of calibre | forms check, its section 6 ("before the specification is changed"); raw check, section 6; cont check, section 6; review E (R1, R2, R9, R11 to R14, its section 2); review B (A2, C15, C20, C25); rework (`part_means.py`: grain 0.104 and 0.098 on the fit part and the check part, SE of the difference 0.007) | the procedure follows the three checks and the findings of the two reviews. What the rework added beyond their remedies (the second clause of the condition for the law: the check part's real grain set to the mean of all scans; K4 held against both K2 and K3; "the nearer form enters unless the other is ahead in 90 % of the draws"; the fit run again until no undecided number is left) has been read by nobody else. It has not run | `vnv/octa_fit.py` (9); T-F1, T-F2 |
| 40 | 4.4 | restricted pictures | adds the raw volume (no licence: numbers only) and layouts of restricted pictures | the task's rules | - | none |
| 41 | 4.6, 4.7 (new) | - | the evidence of each preset as it stands (A3: how much of a bed that is too closed is the network's and how much the chain's is not separated; P3: on its six check scans the preset as it stands costs 39.1 by the fit's cost and the fitted forms 3.1 to 19.7, and no fitted number is entered all the same); PLEX Elite as a preset without fitted numbers; what a preset must not claim, as data of the package (`presets.NOT_CLAIMED`) | forms, section 8.3 of the fit in the check's wording; forms check 3.4 and 3.6; cont check | yes | `presets.EVIDENCE`, `presets.NOT_CLAIMED` (C); T-P7; the README of a data set (10) |
| 42 | 5.1, 5.3 | `Acquisition` in `acquire.py`; `draw` with five arguments | both the randomiser's; `draw(..., params)`; "As built": 21 numbers, twelve calls for 17 values, the rules that the built code decided | journal (randomiser) | yes: reviews | `randomise.py` (built) |
| 43 | 6.3 | thinning by `skeletonize` | `method="lee"` (the default removes free lines along one diagonal); the count of length is 8.2 % high at 22.5 degrees; amounts by area | journal (raster, departures 4 to 6); grader check (amounts) | yes | `labels.py` (8); T-L5 |
| 44 | 6.5 | five rules as formulas; public numbers measured on all pictures | a `Policy` record and how the code reads it, step by step; a whole vessel is a strand or, for drawn pieces, the chain of drawn pieces between two forks, which `labels` builds itself; the level of a vessel weighed by length; start values, those that rest on all pictures of a set marked (`POLICY_EVIDENCE`, T-L14); the real numbers of the training parts; what has run and what has not; the start values of thick and thin are not the labels that trainings used | sets, section 3; transfer; grader; review B (B5: `seglen.py`, a segment of the node table is 39 um long in the median and a vessel between two forks 261 um; C6, C7) | the real numbers: the set maker's, not made again by a check; the verdicts: yes; the chains, the reading steps and T-L12 for the unit `sd`: new, by nobody | `labels.py` (8); T-L10 to T-L14 |
| 45 | 6.4; 6.7 to 6.10 (6.7 to 6.10 new) | 6.4: the rule with `scale` and `tail_weight` | 6.4 under the forms (the scale with `scale_per_um`, the weight w of 3.8; theta_S through `compose.static_noise` with fields of the constant 0.975; the gain of the looks from a table). The calibration of the large-vessel label; the rules of the picture alone as measuring instruments, with what the first stage found of the graders named as not made again; what is read again when the renderer changes; what stays a start value and what would settle it | sets, section 4; grader; review B (C5, C8) | yes: grader check, sections 5 and 6, and its section 7 for what it did not check | `labels.py` (8); `compose.py` (6); `vnv/octa_graders.py` (9); T-G1 |
| 46 | 7, 7.1 | the capillary API of specification 2; `--params` for engine, capillaries and presets | `--flow` (default off; with it the first network is asked for before `run.json` is written); the API of cap3 (`wiring.eye_plan`, `capillaries.network`); a network per scene, with its prefix; `dataset.scene_of`; the rule while the chain refuses a setting; the stream numbers; the clip of the fixation offset, min(0.3 mm, margin less border); fields off the fovea less known than before; `--params` in sections with `randomise:` and `labels:` | cap3; review B (B1, B7: `amount0.py`; C9, C11, C12) | B7 run by review B and again in the rework; the rest read | `dataset.py` (10); `acquire.settings_without_a_step` (C, taken out by 7b) |
| 47 | 7.2, 7.3 | `run.json`; the harness folders; rows with the seconds of each step | `run.json` holds forms, the randomiser's numbers, the policies and the flow; a row holds no time (`times/<id>.json`), so that two runs give the same tables; the columns that are fixed and those that package 10 decides and has reviewed; which picture goes with which label; no folder for the harness's fifth test `rose1_svc_dvc`; the state of the calibration in `meta.json`, by record | transfer; D22; review B (B6, C10, C13, D6) | yes for the slabs; the rest specified | `dataset.py` (10); T-DS1, T-DS7 |
| 48 | 7.4 | the README; three entry points | six kinds of sentence that the README builds from the run, each from data of the package (`dataset.KNOWN_MISSES`, `presets.NOT_CLAIMED`, `presets.rests_on_all_scans`); the label numbers that rest on all pictures and both test parts named; an entry point comes with the package that builds its module | forms check (4.7); transfer check; journal; review B (C14); review E (R18 d) | yes | `dataset.py`, `setup.py` (10); `presets.py` (C) |
| 49 | 8.1 | V as the judge reads it; real numbers of all 39 scans | V measured against the unit V (0.94 to 1.0); 123 quantities; the real numbers of the training folder (0.563, 0.099, 14.0, 0.239); the grain of wide vessels by parts | journal; cont check, section 1.4; rework (`part_means.py`) | yes | `vnv/octa_measures.py` (built) |
| 50 | 8.2 | the bench of the version 1 chain; "work package 5 runs B1 to B5" | the bench as run on the built core, with what each number is read with | journal (documentation step; second review, finding 4) | yes: last check (every number again) | `tests/test_vnv_octa_measures.py` (`PUBLISHED`) |
| 51 | 8.5, 8.6, 8.7 | V4 by the public numbers; fourteen misses; the panel | V4 by the training parts; misses 15 to 21 (18: how much of the closed bed is the network's and how much the instrument's is not separated; 19: that a network has less beading of its own is a hypothesis, and what its rendering keeps with the speckle off is measured by package 11b); no panel since | sets; forms check 3.5; cont check, section 0 | yes, but item 20 (content: no) | `vnv/octa_report.py` (11b) |
| 52 | 8.8 (new) | - | the measures at equal length of line, the real numbers, how they are used | cont; forms check, section 3.5 | yes | `vnv/octa_continuity.py` (11a); T-K1 |
| 53 | 8.9 (new) | - | the few-label test, named as what the data sets are for, with no result: 180 trainings and 16 readings of saved networks are planned (196 jobs); at 03:48 UTC its table held records of 132 of them, unchecked and incomplete, and nothing of it is quoted | `eval/few_dev/addendum.md`, `results.md` | no result exists | none |
| 54 | 8.10 (new) | - | what trainings on simulated pictures alone have shown, and what must not be made of it; its two validation numbers named as of parts that are not clean for pictures | transfer | yes: transfer check, sections 5 and 6 | none |
| 55 | 9 | the tests as designed | 9.1 with the wording of the built tests where a test could not hold as worded (T-R1, T-R2, T-A3, T-A6, T-A7, T-A9, T-A10, T-A18, T-L5, T-M4 and others); 9.2 the tests that exist, by file; 9.3 sixteen new tests (T-P6, T-P7, T-R5, T-C9, T-A20 to T-A23, T-L11 to T-L14, T-G1, T-K1, T-DS7, T-F2), T-A20 at the number that the built core gives and with stored numbers instead of digests of float maps | journal; last check; review B (B3, C24, C17, D10); review E (R14, R18 h, i) | the built tests: yes | the eight test files (built); new tests by package |
| 56 | 10.1 | three stand-ins in a scratch directory | in the cache directory; the capillaries of the synthetic network get bed 1; which stand-ins have names and the one that gets them (`gate_network(named=True)`), a tree with forks (`forked_tree()`), and `as_format`, which makes a stand-in a network of the format | journal; last check; review B (C19: `standins.py`; D3) | C19 run by review B and again in the rework | `tests/octa_helpers.py` (C, 8a, 10) |
| 57 | 10.2 | packages 0 to 11 | 0 to 5 built; C; 6; 7a and 7b; 8a and 8b; 10; 11a (the measures at equal length of line, now); what 9 and 11b wait for; who writes which file, with a rule for the four files that every package edits and for the documents; signatures of every new module (`compose`, `motion`, `labels`, `dataset`, `vnv/octa_continuity`, `vnv/octa_fit`, `vnv/octa_graders`, `vnv/octa_report`); two built tests changed by name; fallbacks | the task; last check; note 0220; review B (B4, C15, C18, D9, D12) | - | all |
| [Left out of this copy: a passage written for the owner of the project.] | | | | | | |
| 59 | 11, risks | R1 to R21 | each as it stands now; R22 to R29 new; after the reviews R5 (the cost of the PLEX preset), R18 (the first lists of the check parts were a leak), R19 (the row files), R24 and R25 (five scans, eight eyes), R28 (the rework has no second reader) | - | - | none |
| [Left out of this copy: a passage written for the owner of the project.] | | | | | | |
| 61 | 12 | requirements Q1 to Q25 against capillary specification 2 | against cap3; Q26 to Q30 new; Q16 met for the vessels of the beds and not for the drawn ones (the instrument builds its chains); Q26 met by the format (`roles` is a key of the description); three sentences asked of the capillary specification (the seeds 9000 to 9023; a name for "the solve is in the package"; what `interchange.load` takes); what changes when the port's first network exists | cap3; `retina/interchange.py` of the branch (read and run); review B (B5, C12, C22, D2) | - | `scene.py` (C) |
| 62 | whole text | pronouns for authors and builders; "this version" for version 2 | no gendered pronoun for an author, a rater or a grader; "version 2" where version 2 was meant | note 0220 | - | none (the key of `vnv/octa_measures.py` is renamed on the branch already) |

## Numbers of version 2 that version 3 corrects

| Where | Version 2 | Version 3 | Source |
|---|---|---|---|
| 3.4, `overlap_b` of A6, T6, P6 | 0.41, 0.52, 0.33 | 0.4145, 0.51575, 0.3335 | the function at the pitch; journal; last check |
| 3.1, cells on the 6 mm network | 55 (3.14) | 44 and 45 for the scene of a field | journal (scene) |
| 8.1, real medians of ROSE-1 as targets of A3 | ridges 0.556, grain 0.098, skeleton 13.8, median grey 0.235 (all 39 scans) | 0.563, 0.099, 14.0, 0.239 (training folder, 30 scans) | cont check, section 1.4 |
| 6.5, real labels | Giarratano 28.0 mm/mm2, 1.64 px; thick 5.80 mm/mm2, 2.55 px; thin 9.36 mm/mm2; deep 1.10 mm/mm2 (all pictures) | 26.06, 1.69; 6.21, 2.57; 10.0 (4.5 off the thick label); 1.12 (training parts, the set maker's measure) | sets, section 3 |
| 6.5, `policy_large` | cut 19.8 um, stroke 2.3 px | cut 18.2 um as a start value to be calibrated; stroke by (18.89 um, 0.904) less 0.51 px | sets, section 4 |
| T-A18 (a) | passes a beam that does not travel | fails it, only just, by the width of the ridges (17.61 um for 17.7) | journal (package 5, departure 18) |
| T-A7 | 24 and 32 um within 0.05 | that holds without the smoothing of a preset (0.919, 0.949); with it 0.876 and 0.922 | journal |
| T-L5 | length within 8 % | 0.97 to 1.09 for a straight line; within 0.02 of the count's own bias in the mean | journal (raster) |
| 8.2, bench | version 1 chain | the built core (table of 8.2) | journal; last check |

## Numbers of the first text of version 3 that the rework corrects

| Where | As the reviewers read it | Now | Source |
|---|---|---|---|
| 4.3, check part of A3 | ten scans of ROSE-1 (`train_02, 05, ..., 29`) | five: `train_11`, `14`, `17`, `26`, `29` | the row files (rework, `rendered_out.txt`) |
| 4.3, check part of T3 and T6 | fourteen eyes of OCTAGON | eight eyes (4.3 has the list) | the same |
| 4.3 and 8.1, the grain of wide vessels by parts (ROSE-1 training folder) | "0.097 on one part and 0.116 on the other" | 0.097 and 0.116 are the forms experiment's own halves; the fit part and the check part of 4.3 have 0.104 (SD 0.027; 25 scans) and 0.098 (SD 0.011; five scans); all 30 scans 0.103 (SD 0.025) | the forms experiment's rows of the real pictures, means over parts only (rework, `part_means.py`) |
| 3.8, the weights of the tail by calibre | a formula with `min(1, ...)` beside 0.41, 0.54, 0.64, 0.72 | the formula without the cap: 0.406, 0.540, 0.635, 0.718; 0.160 at 6.5 um | computed by both reviews and in the rework |
| 3.7 and T-A20, a lone capillary of 6.5 um over a vessel of 60 um | 0.74 within 0.04, as what the chain renders | 0.740 is the quotient of the gains; the built core renders 0.697 (0.698 and 0.695 in its two volumes), and T-A20 holds that within 0.02 | review B (`ta20.py`), run again |
| preamble, the lateral scale of the raw volume | "taken from the record alone" | by the preprint 5.24 um per A-line and 11.2 um per place; the assumed 5.35 and 11.4 um hold to 2 % | digest, addition of 22:00 UTC |
| 8.9 | "196 trainings"; 0 of 196 at 02:14 UTC | 180 trainings and 16 readings of saved networks; records of 132 of the 196 jobs at 03:48 UTC, nothing quoted | `eval/few_dev/addendum.md`, `results.md` |
| 2.3 and 10.2, the tests that read the cached files | "three tests", "four tests" | five built test functions with 14 cases, and T-A19 and T-L3, which are not built | collected at 7315828 (review B) |
| 11, question 1 | "the Edinburgh regions (22.3)" | 22.3 over all 55 regions, 25 of which are a test part; to be measured on regions 1 to 30 in step 0 | 8.4 of the text |

## Rows that the rework changed, by finding

R is a finding of review E; A, B, C, D of review B. The part after this one has each with its verdict.

| Rows | Findings |
|---|---|
| 1 | R3, D1 |
| 3 | R4 |
| 5 | R8, B2, C4 |
| 8 | R17 |
| 9, 39, 59, 60 | R1, A2, R2, R9, R11 to R14, R16, R18 c, C15, C20, C25 |
| 11, 44, 45 | R7, R15, R18 d, B5, C5 to C8 |
| 12, 16, 48, 58 | C13, C14 |
| 14, 20, 22, 61 | A1, B5, C12, C17, C22, D2, D4, D5, D8, D11 |
| 18 | C21 |
| 27, 34 | B8, C1, C23, D12, R18 i |
| 28, 29, 30, 55 | B3, C2, C3, C24, D10, R18 f, g, h |
| 32 | R10 |
| 38 | C16, D7 |
| 41, 51 | R5, R6 |
| 46, 47 | B1, B6, B7, C9 to C12, D6 |
| 53, 54 | R18 a, e |
| 56, 57 | B4, C15, C18, C19, D3, D9 |
| head of this file | R18 j |

## The two reviews of version 3: each finding, whether it held, and what changed

Worked in on 4 December 2026, from 03:40 UTC on (the log has the times), by an agent that wrote neither
the specification nor a review. Each finding was held again against the file, the code or the other specification that it names,
and seven by a run. The scripts of the rework and their outputs are in `design/instrument_v3/rework/`,
its log is the second part of `design/instrument_v3/log.md`. (The task asked for this record as a file of
its own beside this one; the tool with which the agent writes files refused a file of that kind, so the
record stands here, in the file that already says for every row which finding changed it.)

Of ROSE-1 the scripts of the rework read identifiers and rows of measures and printed means over parts
only; the citations are at the head of this file.

### In brief

**Every finding of both reviews holds; one remedy does not.** The one thing that does not hold is a list
inside a remedy: review B's A2 proposes a check part of seven ROSE-1 scans, and two of the seven have
renderings in row files that review B did not read.

**Where the two reviewers differ, and what decided.**

1. *How many ROSE-1 scans are left unread: five (R1) or seven (A2).* The row files decide, for five.
   Review B searched `octa/forms/**/*.jsonl`. The forms experiment also wrote row files under
   `octa/restricted/forms/` (rows of the restricted set): there `train_20` has eight rendered variants of
   the floor (`fit/floor__rose1__self_w.jsonl`) and `train_23` has renderings under two fitted forms
   (`fit/check__rose1__self_w__kind.jsonl`, four rows; `fit/check__rose1__hand__kind.jsonl`, two rows).
   Made again by `rework/rendered.py` over all 54 row files of both folders (output
   `rework/rendered_out.txt`): of the 30 scans of the training folder 25 have a rendering and five do not
   (`train_11`, `14`, `17`, `26`, `29`). For OCTAGON both reviews and the rework agree: eight eyes. For
   AROMA review B could not say; the rework finds that none of the 30 scans that 4.3 names is in any row
   file.
2. *The tail weight by calibre: strike the cap (R8) or decide between two ways (B2).* Both name the same
   fault; review B leaves the choice open. The evidence decides for the formula without the cap: the
   option exists for a weight that still rises at 47 um (`rawlaw/verify/raw_verify.md`, 2.3: 0.47, 0.48,
   0.61, 0.71), and with the cap no vessel could have more than the preset's weight.
3. *The grain of wide vessels by parts (R2).* No disagreement, but R2's two part means (0.107 and 0.096)
   are of the parts as the text first named them, which R1 and A2 changed. With the parts as they now
   stand the means are 0.104 (SD 0.027; 25 scans) and 0.098 (SD 0.011; five scans), a difference of 0.006
   with a standard error of 0.007 (`rework/part_means.py`, on the forms experiment's rows of the real
   pictures; means over parts only).

**Run again in the rework** (a script of a reviewer run unchanged from its own folder, with nothing
written there, or a script of `rework/`): `port_roles.py` (A1), `ta20.py` (B3: quotient 0.6965; 0.698 and
0.695 in the two volumes), `amount0.py` (B7), `standins.py` (C19), `seglen.py` (B5: 39 um, 7 segments,
261 um), `rendered.py` (R1, A2), `part_means.py` (R2), and the arithmetic of the tail weights (R8, B2:
0.406, 0.540, 0.635, 0.718 without the cap; 0.610 and 0.610 with it). Nothing was changed in the
checkout of the built core.

**Choices made where a review left one**, each said in the text at the place named:

- the tail weight is not capped (3.8);
- the times of a scan go into `OUT/times/<id>.json` and into no table (7.2, 7.3);
- a network is made per scene, with the prefix `e<eye>_f<field>_p<preset number>` (7.1);
- with `--flow` the first network is asked for before `run.json` is written, and a name that says
  whether the solve is in the package is asked of the capillary specification (7.1, 12);
- a whole drawn vessel is the chain of drawn pieces between two forks, built by `labels`; nothing is
  asked of the format (6.5, Q16);
- a policy of the unit `sd` reads the mean and the SD of the drawn picture and nothing else; T-L12
  bounds what two seeds may differ in (0.05 SD; a bound of this text, not run);
- a policy whose slab was not asked for is left out of the result, and raises when it was asked for by
  name (6.5);
- the record of a calibration holds the digest of the preset and also the digest of the parameters of
  the capillary model (6.7), because the cut is a property of the pictures and the network makes them
  as much as the preset does;
- the harness's fifth test `rose1_svc_dvc` gets no folder (7.3);
- the Edinburgh regions stay in the cost of A3 with the two statistics that a region has (4.3);
- package 11 is split into 11a (the measures at equal length of line, now) and 11b (10.2);
- the four files that every package edits and the documents have a rule and two rows of the table
  (10.2);
- `acquire.settings_without_a_step()` is a public reader that package C adds and package 7b takes out,
  so that the data set command has no list of its own of what the chain refuses (7.1);
- the columns of the two tables are fixed where another package or the harness reads them, and the rest
  is package 10's, with a review before the first data set leaves the machine (7.3).

**New in the text beyond the reviews' remedies, read by nobody else** (risk R28 of the text says so): in
4.3 the second clause of the condition for the law (the candidate also has to pass with the check part's
real grain set to the mean of all scans), K4 held against both K2 and K3, "the nearer form enters unless
the other is ahead in 90 % of the draws", and the fit run again until no undecided number is left; the
digest of the network's parameters in the record of a calibration; the keys and the order of the draws
of the three generators of a plan; the bound of T-L12; `forked_tree()` and `as_format` as helpers.

### Review E: the text against the evidence

"Checked against" is what the rework read or ran to hold the finding; "Changed" names the places of the
text as it now stands.

| # | Holds | Checked against | Changed |
|---|---|---|---|
| R1. Five of the ten ROSE-1 scans and six of the fourteen OCTAGON eyes named as unread were rendered | yes | `rework/rendered.py` over 54 row files; `octa/forms/log.md` (the first look, the probes); a search of every other experiment's folder for the identifiers that are left (readings of real pictures only) | 4.3: the lists are made from the row files; the table of parts (A3: five scans; T3 and T6: eight eyes; the pictures that were rendered join the fit parts); "What so small a check part can carry"; the report of a fit carries the search again. D18 (c). Risks R18, R24, R25. Questions 10 and 12. T-F1 |
| R2. The statistic that carries the law differs between the parts as named, and "0.097 and 0.116" reads as the parts of this procedure | yes | `rework/part_means.py` on `restricted/forms/fit/real__rose1.jsonl` (all 30: 0.103; the forms experiment's halves 0.097 and 0.116; the parts as now named 0.104 and 0.098); `forms/verify/verify_answer.md` 3.4 | 4.3, step 0: the table "real statistics by part", read on all 30 scans before any freeze; rule 8: the law of a look is chosen only if the real grain of the two parts agrees within two standard errors and the candidate also passes with the check part's grain set to the mean of all scans. 4.7, 8.1, 3.7: the numbers named by part |
| R3. "Could not read the preprint": it was read, and 3.4 quotes it | yes | `design/NOTE_instrument_amendment_1905.md`, addition of 22:00 UTC | the head (5.24 um per A-line, 11.2 um per place: the assumed scale holds to 2 %; the paper's "5.5 x 5.5 mm" is not followed; "eleven overlapping bands"); `not_taken.md` 11 |
| R4. The 0.14 of the renderer update read as "what a capillary with 1.3 looks needs": an unchecked reading written as settled | yes | `round2/judging/render/update.md` ("probably", "nobody has checked it"); `forms/fit/fit_answer.md` 3.1, point 3; `forms/verify/verify_answer.md` 3.3 | D5 and 3.4: the reading is the update's and unchecked; on real layouts the point values under I1 are not lower than under D17; why every fit returns less than 0.32 is open |
| R5. A cause that the checks call a hypothesis, or one of three causes, written as the fact (four places) | yes | `forms/verify/verify_answer.md` 3.5; `continuity/verify/verify_answer.md` section 0; 8.8 of the text | 8.6 items 18 and 19; 4.3 (the rule on beading); 4.6, row `angiovue_3mm`; Q25; `not_taken.md` 28; package 11b measures what a network's rendering keeps of its beading with the speckle off |
| R6. `plex_3mm`: "nothing fits the six check scans" is not the check's wording and leaves out what the check says of the preset | yes | `forms/verify/verify_answer.md` 3.4 (39.08; 3.14 to 19.66) and 3.6 | 4.6, row `plex_3mm`; risk R5; question 4; 4.3 rule 8 (d) |
| R7. Measurements of what graders mark that the check did not check, given as findings | yes | `grader/verify/verify_answer.md` section 7 and 2.5; `round2/judging/transfer/verify.md` section 8 and 4.3 | 6.8 (the head of the list: the first stage's, not made again, hypotheses for a policy; the border numbers are the check's own); 6.5, row `policy_deep`; 6.7 (whose the two areas under the curve are) |
| R8. The tail formula has a cap, the numbers beside it are without the cap | yes | arithmetic, computed again; `rawlaw/verify/raw_verify.md` 2.3 | 3.8: the formula without `min(1, ...)`, the five weights, its limit of 1.005 x `tail_weight`; T-A11 names 0.540, 0.635, 0.718 and 0.160 |
| R9. Two steps re-create the forms fit's fault 2 (an undecided number put back beside values it was not fitted with; display, noise and tails fitted again after the one check) | yes | `forms/verify/verify_answer.md`, fault 2 and section 6, item 3; `rawlaw/verify/raw_verify.md` section 3 | 4.3 rule 5 ("nothing is frozen beside a value that it was not fitted with": the fit is run again with the number held); rule 9 ("the set that enters is the set that was checked": a guard of 0.5 SD on the fit part after steps 3 to 7) |
| R10. A sentence kept from version 2 gives step 5 the ring as a statistic, eight lines above the new rule | yes | the two paragraphs of 3.9 | 3.9: the kept sentence now says what version 2 did and what version 3 does |
| R11. A candidate is held against K0 alone (unequal freedom), and eight candidates against one small part | yes | `forms/verify/verify_answer.md`, fault 1, 3.2 and 3.4 | 4.3 rule 1 (K1 to K4 defined), rule 8 (a') equal freedom, the count of candidates beside every verdict, the remark on chance (1 - 0.9^8), "a difference that is not tested chooses no form" |
| R12. The lumen curve of a layout: under which form, and one for all candidates? | yes | `forms/tool_answer.md` (the width curve); `forms/verify/verify_answer.md` 3.1 and section 6, item 6 | 4.3 "Real layouts": the curve is made once, with K0; rule 7: three layouts (thin lumens as built, 1 um smaller, 1 um larger); rule 8: a rule of the looks enters only if it passes on all three |
| R13. How a wide vessel of a layout is laid out is not said | yes | `forms/verify/verify_answer.md`, fault 9 and section 6, item 4; `forms/fit/fit_answer.md` 5.1, 5.3 | 4.3 "Real layouts": a wide vessel is a stroke; rule 5: the planted truths say what the grain of a stroke returns |
| R14. The planted picture with dim lines beside bright ones is missing | yes | `forms/verify/verify_answer.md`, fault 13 and 2.2 | 4.3 rule 4; T-F2 |
| R15. The start values of `policy_thick` and `policy_thin` are not the labels that the grader check says to keep | yes | `grader/verify/verify_answer.md` section 6, item 3, and 2.4 | 6.10 (row of the two policies); 6.5 ("What has run"); `not_taken.md` 22 |
| R16. "The Edinburgh regions (22.3)" has no part | yes | 8.4 of the text (all 55 regions) | question 1; 4.3 step 0 (measured again on regions 1 to 30) |
| R17. The raw check's own route to a decision on the looks is left out | yes | `rawlaw/verify/raw_verify.md`, fault 1, remedy | 3.7: a third thing that would decide, named as the raw check's and as not run |
| R18 a. "196 trainings" | yes | `eval/few_dev/addendum.md`, `results.md` (read at 03:48 UTC: records of 132 of 196 jobs) | 8.9: 180 trainings and 16 readings of saved networks; no result, nothing quoted |
| R18 b. Real numbers in section 0 without their part | yes | D4, D5, D6 of the text | "(all 39 scans)" at each, with the numbers of the training folder beside them |
| R18 c. The box of `overlap_b` ends where the Triton's interval ended | yes | `forms/verify/verify_answer.md`, fault 14 | 4.3 rule 2 (0.08 to 1.2) and "an interval that ends at an edge of its box is not decided" |
| R18 d. The label start values from all pictures of a set are unmarked | yes | 6.5 of the text; the task's rule | 6.5: `POLICY_EVIDENCE` marks them; T-L14 lists them; 7.4: the README names both test parts |
| R18 e. Two validation numbers without the note that those parts are not clean | yes | 8.10 against D18 (b) | 8.10 |
| R18 f. "Repeats less one" against P 3 | yes | `rawlaw/verify/raw_verify.md` (2.0 to 2.3; 2.7 to 3.4) | 3.7, row `speckle_pairs`; 4.1; 4.3 rule 2 (the CV of a Weibull candidate is conditional on P) |
| R18 g. "as well a gamma or a log-normal law" | yes | the raw answer and its check | 3.7: "the raw answer's reading, for three pairs; not derived again" |
| R18 h. T-A21 holds the construction against nothing outside itself | yes | the two reviewers' own runs (1.716 to 1.717, 1.546 to 1.548; 1.544, 1.410) | T-A21: 1.72 and 1.55 within 0.02 (Weibull), 1.54 and 1.41 (log-normal); 3.7 says that the construction was run twice outside the package |
| R18 i. The reach of `angiovue_3mm` stands a hair from another value | yes | computed from the built presets (15.995) | 3.5 and T-A23: the end of the filter is taken from the code that filters |
| R18 j. The companion files quote ROSE-1 and the raw volume without a citation | yes | the two files | the heads of this file and of `not_taken.md` |

**Review E, its section 2 (the joint fit by its design), beyond the numbered findings.** All taken: (i) a
point value at an edge of its box, or outside what raw data allow, is not entered: rule 8 (d), with the
PLEX Elite's 39.1 as the reason; (ii) the CV of a Weibull candidate is conditional on `speckle_pairs`:
rule 2; (iii) the cost decides an entry and is never printed as a measure of how real a preset is: rule
4; the seed of a layout is made from the identifier of its picture: rule 3; "for A3 nothing is left for
a second fit": "What so small a check part can carry"; the reading of the grain on all 30 scans that the
forms check asked for is no longer narrowed to 20: step 0.

**Review E, its sections 4 and 5 (the companion files).** This file: rows 1, 3, 5, 9, 11, 32, 39, 41, 44,
45, 51, 53 and 60 corrected, row 39's "Checked" cell rewritten, and the file reworked as a whole.
`not_taken.md`: entry 11 (the stale reason struck), 17 (the sentence on a cut), 22 (what follows for the
labels), 28 (the reason is a hypothesis); a new part for what the reviews proposed and the text does not
take (entries 31 to 39).

### Review B: the text as a builder reads it

| # | Holds | Checked against | Changed |
|---|---|---|---|
| A1. Four statements on what the built core does with roles are wrong | yes | `review_builder/work/port_roles.py`, run again; `scene.py` 888 to 894 and 1136 to 1150, `vnv/octa_measures.py` 2268 to 2310, `tests/octa_helpers.py` | D24 (evidence); 2.1 "What the built core does today"; 10.2 C, point 5 (the lookup by rule in the two sources, the helpers and eleven test lines; the range of roles from the description is built already); 12: list item 6 and the first point of "What changes" |
| A2. Nine pictures of the named check parts have renderings | yes, and more: eleven. Its list of seven ROSE-1 scans does not hold for `train_20` and `train_23` | "In brief", point 1 | as R1 |
| B1. `capillaries.eye_plan` does not exist | yes | `design/v3/capillaries_spec_v3.md`, 1.1 (`wiring.py`) | 7.1: `wiring.eye_plan(state, nodes, params)` |
| B2. The tail weight: a formula and four numbers that are not of it | yes | as R8 | as R8; which pieces count and which diameter (C4) |
| B3. T-A20 fails on unchanged code | yes | `review_builder/work/ta20.py`, run again: 0.6965 | 3.7 (the quotients are of the gains; the chain renders 0.70 for the first, because the beam averages the looks over the lumen); T-A20 holds 0.697 within 0.02 and three numbers that package C measures |
| B4. Files that builders of one stage all have to write | yes | `tests/test_octa_package.py` 277 to 291 and 1158 to 1209 | 10.2: two rows of the table and the paragraph "The four shared files and the documents"; package 6 changes `test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it` by name |
| B5. The format has no name for a whole drawn vessel | yes | `review_builder/work/seglen.py`, run again; capillary specification 3, 1.3 and 3.4 | 6.5 "What a whole vessel is" (chains of drawn pieces between forks); `Policy.whole`; 2.1; 10.1 (d) (`forked_tree()`); Q16 |
| B6. T-DS1 asks the same bytes of rows that hold seconds | yes | the two sentences | 7.2, 7.3: `OUT/times/<id>.json`; T-DS1 |
| B7. The only scan that the chain takes cannot be asked for | yes | `review_builder/work/amount0.py`, run again; `randomise.py` 566 to 586; `acquire._WITHOUT_A_STEP` | 7.1 "While the chain refuses a setting"; `acquire.settings_without_a_step()` (C; taken out by 7b); the column `settings_not_rendered`; T-DS1; package 10 "Now" |
| B8. The check of 7a contradicts 3.5 | yes | 3.5; `randomise.py` 628 to 648 (how the built randomiser draws a count) | 3.5 "The order of the draws"; 1.3, point 4 (three generators of a plan); package 7a; T-A23 |
| C1. `shifts`: three signatures, no sign | yes | the three places; the reference script | 3.5 "One convention for a displacement"; 1.1; 3.12 (`shift_px`); packages 6, 7a, 7b, 8b |
| C2. The reference column of the unit V: what a builder guesses, and its memory | yes | the signature of `acquire.speckle_normals`; the two reviewers' runs agree | 3.7: the normals of cell j by the chain's own function, the cells of the column, blocks of under 100 MB; T-A21 |
| C3. Tables "made once for each pair and kept" | yes | 3.7 against 5.3 (the speckle setting is drawn per scan) | 3.7: the last two tables are kept |
| C4. The tail by calibre: which pieces, which diameter | yes | 3.8 | 3.8: a piece counts by the upper end of its lumen at the A-scan of its middle; d is twice the drawn radius |
| C5. 6.4 under the forms; how `labels` asks for the noise level | yes | 6.4 against 3.8 and 3.9 | 6.4: the scale with `scale_per_um`, the weight w of 3.8; theta_S through `compose.static_noise` with fields of the constant 0.975; package 6 "Hands on" |
| C6. Quantities of a piece and of a vessel (seven guesses) | yes | 6.2, 6.4, 6.5 | 6.5: when a piece reaches a slab, the ridge of a piece, how a line label is thinned, a ring without a zone, a policy of a slab not asked for, `policy_rose` is no array, a label is bool |
| C7. T-L12 against `level_unit` "sd" | yes | the two places | `Policy.level_unit`; T-L12 in two parts |
| C8. `looks_gain` over a map | yes | `presets.py`: `looks_gain(speckle_cv: float, looks: float) -> float` | 6.4: a table of the gain at steps of 0.05 looks, linear between, made once for a shot |
| C9. One network per field, or per scene | yes | 7.1, 7.3 | 7.1: per scene; the prefixes; the padding of the eye |
| C10. The columns of the two tables are nowhere listed | yes | 7.2 to 7.4 | 7.3: a table of the columns that are fixed, and the rule for the rest |
| C11. T-DS6 against the clip with `--networks` | yes | arithmetic (0.310 and 0.239 mm) | 7.1: min(0.3 mm, margin less border); T-DS6 |
| C12. `--flow` "before the first eye is grown" | yes | capillary specification 3 (`flow=True` raises until its package K) | 7.1 "Flow"; 12 (a name asked of the capillary specification) |
| C13. The digest of a preset has no home | yes | `presets.py` (no such function) | 1.1 `presets.digest`; 6.7 "What a calibration is, as data"; `labels.CALIBRATIONS`; 7.3 `meta.json` |
| C14. What the README is computed from | yes | `presets.py` (the words "all 39 scans" in its entries; no list) | 1.1 and 10.2 C: `presets.rests_on_all_scans`, `presets.NOT_CLAIMED`; `dataset.KNOWN_MISSES`; 4.7; 7.4 |
| C15. Packages 9 and 11: no signatures, `--labels` undefined, an order the wrong way round | yes | 10.2, 4.3, T-F1 | 10.2: signatures of `vnv/octa_fit.py`, `vnv/octa_graders.py`, `vnv/octa_continuity.py`, `vnv/octa_report.py`; 4.3: the interval, the search on the grid of `looks_max`, `--labels`; package 11a before 9; `dataset.scene_of` |
| C16. The six new entries of `EVIDENCE`, and T-P7 | yes | `presets.py` 24 to 37; `tests/test_octa_presets.py` (`test_the_kinds_of_the_numbers`) | 4.1: a table of the six entries with their kinds, none of kind R; T-P2, T-P7 |
| C17. T-C9: where the lookup lives, and a clause no test can hold | yes | the imports of `vnv/octa_measures.py` (nothing of `octa/`) | T-C9; 10.2 C, point 5: the lookup stands twice, a test holds the two equal under both tables |
| C18. Nobody writes the documents between C and 11 | yes | `CLAUDE.md` of the branch; `CHANGELOG.rst` | 10.2: the row "the documents of the branch" and its rule; 11b writes them anew |
| C19. Which stand-in a data set can be read from | yes | `review_builder/work/standins.py`, run again | 10.1: "A stand-in as a network of the format" (`as_format`, package 10); the capillaries of 10.1 (a) get bed 1; T-DS1, T-DS2 |
| C20. The check part of A6 and P6 | yes | 4.3 | 4.3: the places 3, 6, 9, ... of the sorted identifiers, counted from 1 |
| C21. Keys of the generators of the steps not built | yes | `tests/test_octa_package.py` 1090 to 1102 | 1.3, point 4: every key, the order of the draws, fixed sizes |
| C22. The seeds that the instrument keeps | yes | capillary specification 3 names no seed 9000 (searched) | Q21; 12 "What this text asks the capillary specification to say" |
| C23. `record["forms"]` leaves one form out | yes | 3.12 against 3.15 | 3.12: `scale_per_um` of the two zones |
| C24. T-A20 stores digests of float maps | yes | the built tests store one digest, of a picture that a test of the measures draws | T-A20: SHA-256 of the 8-bit pictures; mean, SD and twenty pixels of the float maps; one comparison of every array on one machine |
| C25. What of the Edinburgh regions enters the cost | yes | `vnv/octa_measures.py` 1516 to 1527 | 4.3 rule 4: the two statistics that a region has; rule 7: the check on the ROSE-1 check scans alone |
| D1. The built core cites no section | yes | a search of the sources: no section number, no "specification" | the head: "Section numbers" |
| D2. `roles` is in the format | yes | `retina/interchange.py` (`meta["roles"] != list(ROLES)` raises; `load` validates) | Q26; 12 |
| D3. Which stand-ins already have names | yes | `tests/octa_helpers.py` 127 to 129, 214, 273 | 10.1 (d): only `gate_network()` gets names |
| D4. "Three tests", "four tests" | yes | the five test functions, found in the four test files | 2.3 (the five functions with their 14 cases); 10.2; 12 |
| D5. A path | yes | the file is at `design/judging_instrument/engineering/tools/edge_cases.py` | 2.1 |
| D6. The harness's reader lists a fifth test | yes | `eval/code/simset.py` | 7.3 "A fifth test of the harness's reader gets no folder" |
| D7. Defaults of the new fields | yes | `presets.py` (the order of the fields) | 4.1 |
| D8. `segments_over_15um` | yes | 2.1 | 2.1 |
| D9. The label clauses of T-A14 and T-A17 | yes | 10.2 | package 8b writes them into `tests/test_octa_labels.py` |
| D10. T-P6 "in a source of the package" | yes | `tests/test_octa_package.py` 1152 | T-P6: "under `src/`" |
| D11. Two notes for a network without a solve | yes | 2.1 | 2.1: the note on the cell-free layer only where a speed is read |
| D12. `reflectance_parts` missing from package 6 | yes | 3.12 | 10.2, package 6 |

**Review B, beyond the numbered findings.** Its two remarks on the reference code are in the text: what
`label_of` of the set maker takes beside the record of `policy_large` (10.2, package 8), and that the
reference of the motion clips an event's offset and a strip's each by itself, where 3.5 adds them and
limits the sum (3.5; 10.2, package 7). Its sentence for both specifications (what `interchange.load`
takes) is in Q26 and among the three things asked of the capillary specification (12). Its note that
package 6 needs a layer grid with a pit of its own is in package 6.

### What the rework did not do

- It ran no experiment and rendered no picture. Every number that it adds is a count, a mean over a
  part of a set, or arithmetic on numbers that a check holds.
- It did not read the experiments' answers again from end to end; it read the places that a finding
  names, and the two binding lists (the forms check, the raw check) in full.
- The reworked text has not been reviewed. A second reading against the evidence would look first at
  4.3 (the entry rule), 6.5 (the chains) and 3.5 (the convention of a displacement).
- The row files, the reviewers' scripts and the rework's scripts lie in a scratch directory (risk R19,
  question 12).
