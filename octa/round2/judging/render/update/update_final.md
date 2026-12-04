# The renderer brought up to date (version 2): what changed, on what evidence, what a caller has to change, what is still missed

3 December 2026, 15:04 to @END@ UTC. Written by the agent that made the update (an AI model). Everything named
here is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/render/`;
the running log is `LOG.md` (from "The update of the afternoon" on), the scripts and results are in `update/`.
Every judgement of a picture "by eye" in this file is that of an AI vision model, which is weak evidence; no
clinician, trained grader or blind panel has seen any of it. No number here is a score and none is summed
over quantities; a quantity stands by itself, real beside rendered, by one measurement applied to both.

## 1. In brief

- **Version 1 is still in version 2.** The forms `all` and `loss`, weighted forms and the mode `experiment` give
  the pictures, linear arrays, thresholds and labels of version 1 element for element (@FINALCOMPARE@),
  version 1's own checks hold on the new module (@V1TESTS@), and the tables of E3 and E6 made again are
  version 1's (@EXPERIMENTS@). A caller of version 1 changes nothing and gets what they got; the record of a
  picture has one more key (`switches`).
- **New forms.** `vl`: a lumen has one look per 5 um of its height and at least one (I1), one look is the mean of
  P Weibull variates at the CV of the decorrelation estimate (I2), every capillary, no loss. `vlb`: the same
  with red cells in single file as trains (I3); an acquisition costs @VLBCOST@ times one of `vl`, so it is
  built and kept.
- **The verification of the continuity experiment gave its verdict at 16:37, while this update ran, and it
  was followed** (section 2.3): the two changes of the instrument are start values of a fit, the CV of a look
  is a fitted number, and so is the overlap constant once a capillary has one look. Both were fitted together
  per device; PLEX Elite, which the verdict excludes at its start values, was fitted with the others.
  Everything measured before that under the start values is kept beside the final numbers.
- **Network switches**, the same for every design, in the record of every picture: `drawn_cut_um` (None, 12,
  15, 20), `nerve_fibre_bed` (True, False), `course_rule` (None, "T6@20"). The first two make a probe, not a
  model of a network; every picture and every column made with them is named "probe" here.
- **Five notes of the coordinator** reached this folder between 16:43 and 19:05 and were read at 20:12
  (section 2.5). Their one test, a form "v" with version 1's looks and the law of I2 at the published
  overlap constant, was run beside `vl`: @VBRIEF@
- **Fitted again under the new forms**, on round 1 "units" with the drawn vessels under 15 um and the nerve
  fibre bed left out, development pictures only: the white, the floor of the superficial slab in the ring
  between the capillaries, and floor, residue and gain of the deep slab. Two things came out otherwise than
  the task assumed: target 1 cannot set a white (its cuts are shares of the picture's own 99th percentile),
  and the Giarratano regions are not a brighter display of ROSE-1 (section 3). One number was added that the
  final specification does not have: the scale of the static noise grows with the tissue of the zone
  (`Noise.scale_per_um`; section 4).
- **What a judge of designs has to know.** The numbers of the new forms were fitted on the probe, a slab that
  holds about what a real one holds. A network as delivered is fuller, and under `vl` it shows it: @FLOORAD@. And `visible_*`
  keeps fewer centre lines under the new forms (@VISIBLE@).
- **Still missed**: section 8. @MISSEDBRIEF@

## 2. The forms `vl` and `vlb` (task a: I1, I2, I3)

### 2.1 What was built

`update/build_module.py` makes the module from the snapshot of version 1 by @CHANGES@ replacements
(`update/octa_render_v2.patch`). The scene paints a second looks array by the rule of I1 beside the first and
keeps both; `vl` is rendered by its own projection (`_project_new`: the looks an A-scan sees by I1, the law of
I2 as its quantile at N(z)^(1/n), the same normals and streams as version 1) with the device of the new forms
(`R.form_device(device, "vl")`: P, CV and overlap constant, and the floor, deep slab and display fitted under
them). Where the overlap constant of the new forms is not the device's, the scene keeps their signals beside
those of version 1 (`Scene.signals_vl`; no more filtering, one more stack per form and volume). For `vlb` a
scene built with `trains=True` keeps every lumen under 12 um as painted entries; an acquisition draws a train
per vessel and volume, moves it between the repeats and evaluates c / (B (1 - o) + c) per pair of repeats at
the four fine pixels round every A-scan centre (`_train_setup`, `_train_signals`). `vl:NAME` is the new
instrument on a weighted form of the scene.

### 2.2 The colleague's patch, read against section 7 and not taken on trust; held against the reference

The patch is I1 and I2 as section 7 writes them, but it replaces: the looks of every scene and the CV of
every device change, so `all` and `loss` of a patched module are other pictures (the verifier found the same
from his side: six of version 1's 73 quick checks fail on it, among them a silent one: `plateau_gain` without
its new third argument gives the wrong law). The changes were therefore built as new forms beside the old.
- `vl` at the experiment's start values and with the overlap constant, floor and display of version 1 is the
  form `all` of the colleague's patched copy pixel for pixel (@PATCHCOMPARE@). His patched copy against
  `chainm.py` on the same networks and seed is his measurement (`continuity/model/out/port_table.md`: every
  measure within the spread of one acquisition); the verifier confirmed it on an eye of his own (cut 0.367
  against 0.371, tracer 6.1 against 5.9). I did not run `chainm.py` myself.
- Gains of the law: largest of 8 looks 1.960 (CV 0.60, one variate) and 1.536 (0.35, three); 1.3 looks 1.125 and
  1.076: the reference's numbers. Looks of a lumen by its height: 1.30 for 6.5 um wherever it lies in the cells,
  2.4 for 12 um, 4.0 for 20 um, 7.0 for 35 um.
- Trains, against the reference's one number: a lone capillary of 6.5 um keeps 0.940 (AngioVue) and 0.947
  (Triton) of its mean (24 capillaries; the reference's one capillary 0.925), its CV along the length rises by
  a train term of 0.18 (reference 0.185); under the fitted overlap constants 0.942 and 0.947. With every weight
  at nought the train code gives the scene's own signals to 2e-7. The vessels of the trains are found from
  the graph (every lumen under 12 um, chained through nodes where two pieces meet), not from the designs'
  roles as in the reference: a drawn piece of 10 to 12 um carries a weak train here and none there.

### 2.3 The verdict of the verification, and what was done with each point

`octa/continuity/verify/verify_answer.md` (16:37 UTC), read in full. "The two instrument changes of the patch
(I1 looks by height, I2 the law of a look) can be applied to the AngioVue and Triton presets as start values
of a fit. They should not be applied to PLEX Elite as they are."

| The verdict | What was done here |
|---|---|
| PLEX Elite: at 3 pairs and CV 0.35 ten of 17 superficial quantities get worse; fit its CV (and overlap constant) on AROMA with I1 in, start from 0.30 (fault 1) | fitted (below): one variate, CV 0.30, overlap constant 0.44 |
| the CV of a look is a fitted number per export; 0.35 for Triton and PLEX Elite "follows from nothing those devices do" (fault 3) | fitted per device, together with the overlap constant, on the three statistics the verdict names |
| a lone capillary is 22 % (AngioVue) and 13 % (Triton) dimmer against the plateau; the overlap constant becomes a fitted number; fit it as part of the change, not after, and not the white first (fault 4, step 2) | fitted together with the CV before white, floor and deep slab were fitted again |
| `plateau_gain` without the pairs gives the log-normal gain without a word (fault 13) | `R.plateau_gain(device)` takes a device; the two-number call stays what version 1's callers need |
| under I1 a lumen reaches the 8 looks at 40 um, not at 35 um: decide where the beam stops (fault 14) | 8 looks stay, as the reference `chainm.py` has them; a decision that rests on the reference, not on a measurement; the residue of the deep slab is fitted under it |
| the closed share at equal length is read off a straight line between two cuts and is wrong in the deep slab (fault 8) | computed at the cut itself on every picture of section 6 (`update/direct_closed.py`) |
| the judge's AngioVue references in the answer include test folders (fault 9) | the tables here use the 30 training scans only (0.563, 0.099, 14.0, 0.239) |
| the rows "instrument changed" of the answer's table are with trains; decide on the trains knowing what they carry (step 4) | both forms are measured side by side in section 6 |
| a second label `shown_<slab>`; the network points N1 to N6 | not taken up: not in this task |

**The joint fit** (`update/fit_core.py`, `update/out/fit_core_DEVICE.json`, `LOG.md` 17:10 to 17:56). Networks: round 1
"units", eyes 9001 to 9003, with `drawn_cut_um=15, nerve_fibre_bed=False`; form `vl`, one acquisition; grid of
overlap constants and CVs; cost of a cell: the sum of three squared misses in real SDs between pictures;
the cell of least cost is taken, and the grid was widened until that cell lay inside it. The three
statistics are the measuring judge's, on the superficial slab: the grain of wide vessels (the look alone
decides it), the beading of capillary ridges, the brightness of capillary ridges over the plateau V. Real:
ROSE-1 training folders (numbers only), OCTAGON, AROMA graded Good.

| | AngioVue | Triton | PLEX Elite |
|---|---|---|---|
| start values: variates P; CV; overlap constant (published) | 1; 0.60; 0.32 | 3; 0.35; 0.50 | 3; 0.35; 0.55 |
| fitted: P; CV; overlap constant | 1; 0.60; 0.14 | 3; 0.41; 0.40 | 1; 0.30; 0.44 |
| cost at the start values -> at the fitted cell | 4.0 -> 0.9 | 5.7 -> 2.8 | 13.5 -> 1.5 |
| grain of wide vessels: real (SD); at the fitted cell | 0.099 (0.011); 0.107 | 0.062 (0.012); 0.079 | 0.076 (0.014); 0.086 |
| beading of capillary ridges: real (SD); fitted | 0.1755 (0.009); 0.172 | 0.159 (0.008); 0.152 | 0.171 (0.009); 0.163 |
| capillary ridges over V: real (SD); start; fitted | 0.563 (0.047); 0.478; 0.543 | 0.513 (0.026); 0.497; 0.512 | 0.514 (0.038); 0.455; 0.501 |
| width of capillary ridges, um (not in the cost): real (SD); start; fitted | 20.9 (0.7); 20.2; 21.0 | 20.0 (0.5); 19.3; 19.4 | 22.4 (0.8); 20.5; 21.2 |

- AngioVue: the CV of the experiment stands; the overlap constant has to fall to 0.14 for the ridges to reach
  their real brightness, and their width then is the real one. The judge's median ridge answers weakly to
  the constant (a ridge is kept by a curvature set against V, so dim lines leave the set), which is why the
  constant moves so far.
- Triton: the capillary was 0.6 SD too dim at the published constant, not 2 SD; 0.40 puts it on the real value.
- **The pairs behind a look.** Hypothesis (17:28): the number of variates decides how the grain of a plateau
  stands to the beading of a capillary. Refuted on the Triton (at the same grain a capillary beads 0.1519
  with one variate and 0.1516 with three; least cost 2.66 against 2.79), held on PLEX Elite (0.163 against 0.152
  at a grain of 0.086 to 0.093; least cost 1.5 against 4.2). Rule, set after the Triton's answer was seen and
  said here for that reason: the start value stays unless another number lowers the least cost by more than
  1. PLEX Elite therefore has one variate; on three eyes and one acquisition, and against the Triton's
  answer, that is weak evidence.
- **What no number of this family mends**: real capillaries bead more against the grain of real plateaus
  than the model's (AngioVue 1.78 against 1.61 at the fitted cell; Triton 2.55 against 1.92; PLEX Elite 2.26
  against 1.89). On the grain of wide vessels alone the CVs would be 0.54, 0.32 and 0.26. Trains do not close
  it in the judge's measure (section 6). It is a miss of the form of the look, or of what a real capillary
  adds to its beading, and it is in section 8.
- The fit is conditional on the slab it was made on (the switches), as the floor is (section 4).

### 2.4 Cost of `vlb`

@COSTLINE@

### 2.5 The coordinator's notes of 16:43 to 19:05, and the form "v"

The notes lie in this folder (`NOTE_FROM_THE_COORDINATOR_1643.md` to `_1905.md`); I read them at 20:12, after
the fits and the measures. What they ask and what was done:
- 16:43: the verdict's points (done, section 2.3); "`vlb` is wanted for the judging as a second arm beside
  `vl`" (it is built for the three devices; its cost is in 2.4); the probe is to be named a probe and
  network changes judged at equal length of line, never at a fixed share of white (sheets and tables name it;
  the tables hold the rows at the cut that leaves 15 mm/mm2 beside those at a fixed share of white).
- 17:44: the limit of 8 looks stands for version 2 (the note takes back the 7 looks of 16:43).
- 17:44 to 19:05, the experiment on a raw complex volume and its check (`octa/rawlaw/`; neither is mine): the
  law of a look as a Weibull variate stands by two derivations; which count of looks is right (version 1's
  or I1) is **open** and "turns on the band width of the device and on how bright blood is against tissue";
  a look of a split-spectrum device is correlated along depth, so CV, limit of looks and overlap constant
  "cannot be fitted one at a time". And, on my numbers: "the fall of your overlap constant (AngioVue 0.32 to
  0.14) is probably I1 being paid back. Do not deliver 0.14 as an instrument number without saying so."
  **Said so**: the 0.14 of the AngioVue, and to a smaller degree the 0.40 and 0.44 of the other two, are what
  a capillary with 1.3 looks needs to be as bright as a real one on the probe; with another count of looks
  the constant would be another.
- 18:16 and 19:05, the one test asked for: a form "v" with version 1's looks and the law of I2 at the
  published overlap constant, with a limit of 8 and of 6 looks, beside `vl` at the fitted numbers; "deliver
  both with their numbers and say which meets grain, beading, ridge brightness and ridge width best on
  each device; call neither what the raw data say".

@VFORM@

## 3. The white per export (I5), and the two real AngioVue sets

The task asked for the white of each export "set on the curve of the length of line against the cut". That
curve cannot set a white, and I say so with the measurement instead of fitting something else under its name:
- The cuts of target 1 are shares of W, the 99th percentile of the same picture. A white moves W and every
  line with it. One rendered picture under other whites (`white_check` in `update/out/fit_vl_DEVICE.json`),
  cut that leaves 15 mm/mm2: @WHITECHECK@
- None of the development exports clips its 99th percentile: W is 210 (ROSE-1), 212 (Giarratano regions), 239
  (OCTAGON), 215 (AROMA Good); under 0.1 % of their pixels are at 255.
So the white is set as in version 1, on the plateau of wide vessels (the judge's V) at its real grey level, and
target 1 is reported in section 6, not fitted.

**Giarratano's regions are not a display 1.25 times brighter.** (This contradicts the coordinator's note, which
passes on the continuity colleague's reading; his 1.25 is the ratio of target 1 of the two sets, 0.411 / 0.326.)
Grey percentiles 1 / 5 / 25 / 50 / 75 / 90 / 95 / 99 / 99.9 of regions 1 to 30: 3 / 10 / 32 / 64 / 103 / 146 / 171 /
210 / 238; of regions cut the same way from the 30 ROSE-1 training scans (111 beside the zone): 3 / 9 / 25 / 48 /
88 / 134 / 164 / 210 / 241; pixels at 255: 0.0001 and 0.0002 (`update/look_exports.py`; numbers only). Top and
bottom of the scale are the same; the middle is fuller. A white 1.25 times lower would put the 99th
percentile at 255. The export `giarratano` therefore gets its own white by the same rule as ROSE-1 and it
comes out @WHITE_GNOTE@ (@WHITE_G@ against @WHITE_A@ V), inside the spread between regions. What makes
Giarratano's regions fuller in the middle (more capillary in the slab, another slab, or a tone curve) is not
decided here; a white is not it. Nobody has checked this finding of mine.

## 4. The floor between the capillaries (I4)

**Fitted where the task said**: round 1 "units", eyes 9001 to 9004, with `drawn_cut_um=15,
nerve_fibre_bed=False`, form `vl`; real: the continuity colleague's target 8 in the ring of 0.5 to 1.4 mm
(level, grain, black share; his real values came out again to the digit when I ran his code on the same
pictures) and two statistics of mine of the same residual that do not sit on whole grey levels
(`update/real_floor_extra.py`; his grain is a robust SD of whole grey levels and takes two values on the
AngioVue's lattice), the ring at the pit's edge, the black of the picture; the pit holds the numbers that are
not moved. `update/fit_vl.py`, `update/out/fit_vl_DEVICE.json` (the fit under the experiment's start values:
`..._third_at_start_values.json`).

**The family of noise of the specification cannot do it.** In 3.9 a zone has one scale, and the picture shows
the largest of K values; more tissue means more K, which raises the level and leaves the grain where it is,
and the scale is pinned by the pit. The same growth is in a statistic that version 1 already missed and
that holds no vessel: in real AngioVue pictures the SD in the ring at the pit's edge is 1.8 times that of the
pit's core. The new forms therefore use **one number per zone that the specification does not have**,
`scale_per_um`: scale x (1 + scale_per_um x thickness of the zone). With 0 the module has the family of 3.9.
By the check of the raw-volume experiment (the coordinator's note of 19:05) static tissue alone does not
make the grain of a floor grow with its thickness, but a mask on weak signal or a black point of the
display does, 1.3 to 1.9 times: the number stands for whatever in the export does that, not for a law of
the noise.
@FLOORTABLE@

**What this floor is conditional on.** It was fitted on a slab with the switches, which by the continuity
colleague's last entry takes too much. How much of the real grain between the capillaries is noise of the
instrument and how much is dim line that a real slab holds cannot be told apart by these statistics; the fit
puts all of it into the noise. On a network as delivered the same floor stands on a fuller bed: @FLOORAD2@

## 5. The deep slab (task c)

@DEEP@

## 6. What the change did: real, before, after

Measured with code that is not the renderer's: the continuity colleague's `run_measure.measure_scan`
(`cont_measures.py`, the tracer; ring of 0.5 to 1.4 mm) and the measuring judge's `measures.py` (through
`instrument_stats.scan_statistics`). Real: ROSE-1 training folders (30; numbers only), OCTAGON (36), AROMA graded
Good (109). Rendered: one acquisition (seed 1) of round 1 "units" eyes 6001 to 6004 (no number was fitted on
them; median of the four) and of eye 6001 of lobules, sprouts and fitted. "all", "loss": the forms of version
1 ("before"); "PROBE": the same network with `drawn_cut_um=15, nerve_fibre_bed=False`, which is no model of a
network; a second probe in the deep tables leaves out a quarter of the capillary strands of the
intermediate and deep beds. The rater's closed share and the cut are read at a fixed share of white and
are not for judging a change of the network; the rows "at the cut that leaves 15 mm/mm2" are at equal
length of line. Full tables: `update/out/table_update_DEVICE.md`;
the same under the experiment's start values, before the verdict was followed:
`update/out/table_update_DEVICE_start_values.md` (AngioVue and Triton).

@TABLES@

## 7. On what evidence, and what of it is verified

| Change | Rests on | Verified? |
|---|---|---|
| `all`, `loss`, weighted forms, mode `experiment` unchanged | `update/test_update.py` against the snapshot; version 1's tests and experiments on the new module | by my own tests, run on the final module; by nobody else |
| I1, looks by height | the continuity experiment (`model_answer.md`, section 7) | by its verification, as a start value of a fit, on an unseen eye of two designs for AngioVue and Triton; its side effect at 35 to 40 um is decided here by the reference, not by a measurement |
| I2, the law of a look | the same | the form of the law: as a start value. Its CV: fitted here; nobody has checked my fit. The pairs: 1 for the AngioVue has a derivation (the verifier's Monte Carlo: 0.60 for one pair and four bands); 3 for the Triton has none and stays for want of a difference; 1 for PLEX Elite is my fit on weak evidence |
| the overlap constant of the new forms | the verifier's fault 4 and my own measure of 16:13 (ridges on the mended slab 0.48, 0.49, 0.45 against 0.56, 0.51, 0.51) | the need: by two measurements made apart. The values: my fit, unchecked, conditional on the slab with the switches |
| I3, trains | the experiment's start values (spacing 20 +- 8 um, cell 9 um, 1.3 mm/s, single file up to 8 um) | the verifier read text and reference code line by line and measured what trains add on an unseen eye (tracer's free ends 6 -> 8 to 9 per mm; deep rater's share 0.7 to 0.8 -> 0.45 to 0.47); my port against the reference on a lone capillary only; no number of the trains is held against a real picture |
| white per export | the judge's V at its real grey level; that target 1 cannot set it and that Giarratano is no brighter display: my measurements | unchecked; the second contradicts a colleague's reading that was itself unverified |
| the floor in the ring, `scale_per_um` | my fit; the family of 3.9 fails by a wide margin | unchecked; not in the specification; conditional on the slab with the switches |
| deep slab: gain, outer floor, residue | my fit on what the instrument alone decides | unchecked |
| the switches `drawn_cut_um`, `nerve_fibre_bed` | the continuity experiment's probe | the verifier: on an unseen eye the probe brings the closed shares to the real values on Triton; it is "a probe that cannot be built", and on it the ridges were 2 SD too dim before the overlap constant was fitted |
| the switch `course_rule` "T6@20" | the thin-twigs experiment, by its own code | by its own verification (`octa/twigs/verify/verify_answer.md`), which refused T3 and T1 |

## 8. What is still missed

@MISSED@

## 9. What a caller has to change

@CALLER@

## 10. Checks of trust, cost, files

@TRUST@
