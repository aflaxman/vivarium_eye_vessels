# The renderer brought up to date (version 2): what changed, on what evidence, what a caller has to change, what is still missed

3 December 2026, 15:04 to 22:00 UTC. Written by the agent that made the update (an AI model). Everything named
here is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/render/`;
the running log is `LOG.md` (from "The update of the afternoon" on), the scripts and results are in `update/`.
Every judgement of a picture "by eye" in this file is that of an AI vision model, which is weak evidence; no
clinician, trained grader or blind panel has seen any of it. No number here is a score and none is summed
over quantities; a quantity stands by itself, real beside rendered, by one measurement applied to both.

## 1. In brief

- **Version 1 is still in version 2.** The forms `all` and `loss`, weighted forms and the mode `experiment` give
  the pictures, linear arrays, thresholds and labels of version 1 element for element (60 comparisons on nine cases, 0 differences, with 40 to 48 label arrays in each; `update/test_update.py` on the final module, 20:52 to 21:24),
  version 1's own checks hold on the new module (98 of 98), and the tables of E3 and E6 made again are
  version 1's (nine cases on round 1 networks, 0 pixels and 0 numbers differ). A caller of version 1 changes nothing and gets what they got; the record of a
  picture has one more key (`switches`).
- **New forms.** `vl`: a lumen has one look per 5 um of its height and at least one (I1), one look is the mean of
  P Weibull variates at the CV of the decorrelation estimate (I2), every capillary, no loss. `vlb`: the same
  with red cells in single file as trains (I3); an acquisition costs 1.8 (AngioVue), 2.7 (Triton) and 2.7 (PLEX Elite) times one of `vl`, so it is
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
  overlap constant, was run beside `vl`: with version 1's looks the published constant gives the real ridge brightness (so the fall of the AngioVue's constant to 0.14 is the looks of I1 being paid back, not a constant of the instrument), but "v" does not meet grain and beading together and its ridges are too narrow; on the probe `vl` at its fitted numbers meets three of the four statistics on each device, "v" at start values two. Neither is settled; "v" is not a form of the delivered module.
- **Fitted again under the new forms**, on round 1 "units" with the drawn vessels under 15 um and the nerve
  fibre bed left out, development pictures only: the white, the floor of the superficial slab in the ring
  between the capillaries, and floor, residue and gain of the deep slab. Two things came out otherwise than
  the task assumed: target 1 cannot set a white (its cuts are shares of the picture's own 99th percentile),
  and the Giarratano regions are not a brighter display of ROSE-1 (section 3). One number was added that the
  final specification does not have: the scale of the static noise grows with the tissue of the zone
  (`Noise.scale_per_um`; section 4).
- **What a judge of designs has to know.** The numbers of the new forms were fitted on the probe, a slab that
  holds about what a real one holds. A network as delivered is fuller, and under `vl` it shows it: its floor between the capillaries is 0.184 W on the AngioVue where real pictures have 0.141 (0.158 on the probe), its median grey 0.32 V against 0.24, and at a fixed share of white its bed is as closed as under version 1 (sections 6 and 8). And `visible_*`
  keeps fewer centre lines under the new forms (superficial slab, median of seven networks: AngioVue 0.89 against 0.93, Triton 0.58 against 0.92 and 0.51 with trains, PLEX Elite 0.79 either way; deep slab 0.87, 0.87 and 0.95 either way).
- **Still missed**: section 8. In short: at a fixed share of white the new forms no longer open a network as delivered, because the open look of the start values was in part a capillary that was too dim (at equal length of line they do bring the free ends to the real number on AngioVue and Triton); real capillaries bead more against the grain of a plateau than any number of this look gives; the deep slab is right on the Triton with trains and far off on the AngioVue; the two slabs do not correlate as real ones do; PLEX Elite gains nothing in the superficial slab; and the AngioVue's overlap constant is probably the looks of I1 being paid back.

## 2. The forms `vl` and `vlb` (task a: I1, I2, I3)

### 2.1 What was built

`update/build_module.py` makes the module from the snapshot of version 1 by 54 replacements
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
  form `all` of the colleague's patched copy pixel for pixel (in six cases (units 9001 on three devices; fitted, lobules and sprouts 6001 on one each) 0 pixels of the three slabs differ, the linear arrays are equal and the plateau gains are the same, 1.959925 and 1.536301). His patched copy against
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

`update/cost_cpu.py` (21:50 to 21:58): the processor time of the process, which the other jobs on the machine do not enter; fitted 6001, the largest network; one scene with trains a device; each form the first of its seed, three seeds; what is made once per scene or process not counted. One acquisition: AngioVue `all` 1.2 s, `vl` 2.8 s, `vlb` 5.0 s; Triton 0.54, 1.43, 3.85 s; PLEX Elite 0.68, 1.53, 4.1 s. **`vlb` costs 1.8 (AngioVue), 2.7 (Triton) and 2.7 (PLEX Elite) times one acquisition of `vl`**, inside the task's limit of three, so it is built and kept; against one acquisition of version 1's `all` it costs 4.0, 7.1 and 6.0 times (`vl` itself 2.2, 2.7 and 2.3 times). If the limit was meant against `all`, `vlb` is over it on every device; the coordinator's note of 16:43 wants it as a second arm beside `vl`. By the clock of a machine that other jobs kept at a load of 5 to 10 (`update/cost_update.py`, 20:08) the same acquisitions took 1.9 / 4.7 / 6.3 s, 1.2 / 2.3 / 10.2 s and 1.0 / 2.3 / 5.9 s, and one form varied by a factor of two between repeats: the clock is no measure on this machine. The scene of that network takes 41 to 52 s of processor time with trains and holds 0.4 GB more than without (peak 1.3 GB against 0.9); labels 1.2 to 1.6 s by the clock.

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

**The test** (`update/test_v_form.py`, 21:25 to 21:49; `update/out/measured_v__DEVICE.jsonl`, `update/out/v_form_two_eyes.md`).
"v" is `vl` with one thing changed: the looks an A-scan sees are those of the specification (version 1's:
one look and one more per 5 um of a lumen's height), not those of I1. Law of a look as I2 (one variate on the
AngioVue, three on the Triton), the CVs and limits the coordinator named, the published overlap constant
(0.32, 0.50); floor and display those fitted for `vl` (not fitted for "v"). It was made without touching the
module, by replacing for that process the function that gives the looks seen. **"v" is not a form of the
delivered module**: as a form it needs its own floor fit, its labels and the whole of the tests again. Round
1 "units" as delivered and as the probe, superficial slab, one acquisition; `all` and `vl`: median of the eyes
6001 to 6004; "v": the eyes 6001 and 6002 (the other two were still in the queue when this was written;
`update/out/v_form.md` holds all four once it has ended).


**angiovue_3mm, network as delivered.** Overlap constant of "v": 0.32 (published); variates behind a look: 1.

| quantity | real (SD) | version 1: all (n 4) | vl (CV 0.6, constant 0.14, 8 looks) (n 4) | v: CV 0.55, 8 looks (n 2) | v: CV 0.55, 6 looks (n 2) | v: CV 0.6, 8 looks (n 2) | v: CV 0.6, 6 looks (n 2) |
|---|---|---|---|---|---|---|---|
| grain of wide vessels, CV | 0.099 (0.011) | 0.117 | 0.110 | 0.105 | 0.124 | 0.119 | 0.130 |
| beading of capillary ridges, CV | 0.176 (0.007) | 0.158 | 0.161 | 0.146 | 0.147 | 0.154 | 0.155 |
| capillary ridges over V | 0.563 (0.047) | 0.567 | 0.602 | 0.597 | 0.627 | 0.597 | 0.625 |
| width of capillary ridges (um) | 20.9 (0.7) | 20.1 | 21.4 | 20.6 | 20.6 | 20.7 | 20.6 |
| cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.388 | 0.402 | 0.406 | 0.411 | 0.394 | 0.400 |
| at that cut: closed share, computed at the cut | 0.076 (0.035) | 0.401 | 0.305 | 0.392 | 0.410 | 0.357 | 0.364 |
| at that cut: free ends per mm | 20.0 (1.5) | 16.7 | 19.9 | 18.9 | 18.8 | 18.9 | 19.1 |
| tracer: free ends per mm | 10.1 (4.3) | 3.7 | 5.1 | 5.0 | 4.8 | 5.6 | 5.2 |
| beading along the lines | 0.197 (0.011) | 0.164 | 0.170 | 0.161 | 0.158 | 0.166 | 0.166 |
| floor level in the ring (W) | 0.141 (0.016) | 0.123 | 0.184 | 0.189 | 0.186 | 0.184 | 0.183 |
| median grey over V (a network decides it) | 0.239 (0.021) | 0.261 | 0.316 | 0.314 | 0.330 | 0.309 | 0.322 |

**angiovue_3mm, PROBE: drawn vessels under 15 um and the bed of the nerve fibre layer left out (no model of a network).** Overlap constant of "v": 0.32 (published); variates behind a look: 1.

| quantity | real (SD) | vl (CV 0.6, constant 0.14, 8 looks) (n 4) | v: CV 0.55, 8 looks (n 2) | v: CV 0.55, 6 looks (n 2) | v: CV 0.6, 8 looks (n 2) | v: CV 0.6, 6 looks (n 2) |
|---|---|---|---|---|---|---|
| grain of wide vessels, CV | 0.099 (0.011) | 0.117 | 0.106 | 0.126 | 0.118 | 0.125 |
| beading of capillary ridges, CV | 0.176 (0.007) | 0.176 | 0.165 | 0.163 | 0.171 | 0.171 |
| capillary ridges over V | 0.563 (0.047) | 0.548 | 0.529 | 0.558 | 0.522 | 0.548 |
| width of capillary ridges (um) | 20.9 (0.7) | 20.8 | 19.8 | 19.6 | 19.7 | 19.7 |
| cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.359 | 0.357 | 0.360 | 0.346 | 0.348 |
| at that cut: closed share, computed at the cut | 0.076 (0.035) | 0.197 | 0.284 | 0.266 | 0.248 | 0.243 |
| at that cut: free ends per mm | 20.0 (1.5) | 19.7 | 19.2 | 18.6 | 19.5 | 19.1 |
| tracer: free ends per mm | 10.1 (4.3) | 6.9 | 7.3 | 6.9 | 8.0 | 7.8 |
| beading along the lines | 0.197 (0.011) | 0.183 | 0.178 | 0.177 | 0.186 | 0.186 |
| floor level in the ring (W) | 0.141 (0.016) | 0.158 | 0.152 | 0.149 | 0.150 | 0.146 |
| median grey over V (a network decides it) | 0.239 (0.021) | 0.260 | 0.241 | 0.249 | 0.234 | 0.239 |

**triton_3mm, network as delivered.** Overlap constant of "v": 0.5 (published); variates behind a look: 3.

| quantity | real (SD) | version 1: all (n 4) | vl (CV 0.41, constant 0.4, 8 looks) (n 4) | v: CV 0.3, 8 looks (n 2) | v: CV 0.3, 6 looks (n 2) | v: CV 0.35, 8 looks (n 2) | v: CV 0.35, 6 looks (n 2) |
|---|---|---|---|---|---|---|---|
| grain of wide vessels, CV | 0.062 (0.012) | 0.068 | 0.074 | 0.063 | 0.071 | 0.068 | 0.090 |
| beading of capillary ridges, CV | 0.159 (0.006) | 0.141 | 0.153 | 0.126 | 0.128 | 0.134 | 0.134 |
| capillary ridges over V | 0.513 (0.024) | 0.539 | 0.564 | 0.580 | 0.587 | 0.578 | 0.595 |
| width of capillary ridges (um) | 20.0 (0.5) | 19.3 | 19.8 | 19.8 | 19.9 | 19.8 | 19.8 |
| cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.378 | 0.379 | 0.420 | 0.421 | 0.408 | 0.408 |
| at that cut: closed share, computed at the cut | 0.157 (0.047) | 0.375 | 0.265 | 0.324 | 0.348 | 0.316 | 0.313 |
| at that cut: free ends per mm | 24.7 (1.8) | 16.5 | 24.5 | 21.7 | 21.4 | 22.4 | 21.8 |
| tracer: free ends per mm | 10.4 (2.2) | 5.9 | 8.2 | 5.8 | 5.8 | 6.5 | 6.4 |
| beading along the lines | 0.181 (0.008) | 0.153 | 0.168 | 0.147 | 0.146 | 0.155 | 0.155 |
| floor level in the ring (W) | 0.178 (0.014) | 0.161 | 0.210 | 0.225 | 0.223 | 0.221 | 0.218 |
| median grey over V (a network decides it) | 0.262 (0.015) | 0.261 | 0.299 | 0.330 | 0.336 | 0.322 | 0.327 |

**triton_3mm, PROBE: drawn vessels under 15 um and the bed of the nerve fibre layer left out (no model of a network).** Overlap constant of "v": 0.5 (published); variates behind a look: 3.

| quantity | real (SD) | vl (CV 0.41, constant 0.4, 8 looks) (n 4) | v: CV 0.3, 8 looks (n 2) | v: CV 0.3, 6 looks (n 2) | v: CV 0.35, 8 looks (n 2) | v: CV 0.35, 6 looks (n 2) |
|---|---|---|---|---|---|---|
| grain of wide vessels, CV | 0.062 (0.012) | 0.073 | 0.060 | 0.072 | 0.071 | 0.083 |
| beading of capillary ridges, CV | 0.159 (0.006) | 0.158 | 0.142 | 0.142 | 0.148 | 0.150 |
| capillary ridges over V | 0.513 (0.024) | 0.516 | 0.518 | 0.532 | 0.520 | 0.529 |
| width of capillary ridges (um) | 20.0 (0.5) | 19.4 | 19.2 | 19.2 | 19.2 | 19.2 |
| cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.344 | 0.374 | 0.374 | 0.363 | 0.361 |
| at that cut: closed share, computed at the cut | 0.157 (0.047) | 0.117 | 0.167 | 0.167 | 0.152 | 0.160 |
| at that cut: free ends per mm | 24.7 (1.8) | 26.9 | 23.7 | 23.5 | 25.1 | 24.1 |
| tracer: free ends per mm | 10.4 (2.2) | 10.8 | 8.3 | 8.4 | 9.3 | 9.3 |
| beading along the lines | 0.181 (0.008) | 0.185 | 0.164 | 0.168 | 0.172 | 0.170 |
| floor level in the ring (W) | 0.178 (0.014) | 0.193 | 0.196 | 0.193 | 0.193 | 0.189 |
| median grey over V (a network decides it) | 0.262 (0.015) | 0.268 | 0.278 | 0.282 | 0.275 | 0.274 |

**Which meets grain, beading, ridge brightness and ridge width best** (miss in real SDs between pictures; on
the probe, where the looks act on a slab that holds about what a real one holds):

| on the probe | grain of wide vessels | beading of ridges | ridges over V | width of ridges | within one SD |
|---|---|---|---|---|---|
| AngioVue, `vl` (CV 0.60, constant 0.14) | +1.6 | 0.0 | -0.3 | -0.1 | 3 of 4 |
| AngioVue, "v" (CV 0.55, 8 looks, constant 0.32) | +0.6 | -1.5 | -0.7 | -1.6 | 2 of 4 |
| AngioVue, "v" (CV 0.60, 8 looks) | +1.7 | -0.7 | -0.9 | -1.8 | 2 of 4 |
| Triton, `vl` (CV 0.41, constant 0.40) | +0.9 | -0.2 | +0.1 | -1.2 | 3 of 4 |
| Triton, "v" (CV 0.30, 8 looks, constant 0.50) | -0.2 | -2.8 | +0.2 | -1.6 | 2 of 4 |
| Triton, "v" (CV 0.35, 8 looks) | +0.75 | -1.8 | +0.3 | -1.6 | 2 of 4 |

- **The coordinator's reading is confirmed in its first half.** With version 1's looks the published overlap
  constant gives capillary ridges their real brightness on the probe, on both devices and in every
  configuration (AngioVue 0.52 to 0.56 against 0.563; Triton 0.52 to 0.53 against 0.513), where `vl` at the
  published constant had 0.48 and 0.50. The fall of the constant under `vl` is the looks of I1 being paid
  back; 0.14 is not a constant of the AngioVue.
- **It does not hold in its second half**: "v" at the published constant does not meet grain, beading and
  ridge brightness together. Its capillaries bead too little at the CVs asked for (a capillary with 2.3
  looks beads less than one with 1.3), and the CV that would mend the beading is one its grain of wide
  vessels does not allow: the disagreement of section 2.3, one step stronger. Its ridges are 1.2 um
  (AngioVue) and 0.8 um (Triton) narrower than real ones; `vl`'s are right on the AngioVue.
- A limit of 6 looks makes the grain of wide vessels worse on both devices (0.124 to 0.130 against 0.099;
  0.071 to 0.090 against 0.062), raises the ridges over V by 0.01 to 0.03 and changes little else.
- At equal length of line, on the probe: closed share at the cut that leaves 15 mm/mm2: AngioVue `vl` 0.197,
  "v" 0.24 to 0.28 (real 0.076); Triton `vl` 0.117, "v" 0.15 to 0.17 (real 0.157: "v" is on it, `vl` within one
  SD). Free ends at that cut: both within about one SD of the real number on both devices. On the networks
  as delivered "v" is more closed than `vl` at equal length of line on both devices (closed share at the cut
  0.36 to 0.41 against 0.305; 0.31 to 0.35 against 0.265).
- **So**: neither form meets the four statistics on either device. `vl` at its fitted numbers meets three
  (not the grain on the AngioVue, not the width on the Triton); "v" at start values and the published
  constant meets two. That comparison is not even: `vl` was fitted on these statistics (on other eyes of the
  same probe), "v" was not fitted at all. A fit of "v" (its CV with its limit of looks and, by the raw
  experiment's check, the correlation of a look along depth) is the missing half; both are candidates, and
  neither is "what the raw data say".

## 3. The white per export (I5), and the two real AngioVue sets

The task asked for the white of each export "set on the curve of the length of line against the cut". That
curve cannot set a white, and I say so with the measurement instead of fitting something else under its name:
- The cuts of target 1 are shares of W, the 99th percentile of the same picture. A white moves W and every
  line with it. One rendered picture under other whites (`white_check` in `update/out/fit_vl_DEVICE.json`),
  cut that leaves 15 mm/mm2: AngioVue 0.437 under a white x 0.7 (4.5 % of the pixels at 255), then 0.367 / 0.367 / 0.368 / 0.367 under x 0.85 / 1 / 1.15 / 1.3; Triton, whose white is set per picture, 0.366 / 0.366 / 0.356 / 0.356 / 0.355 (under 1 the picture reaches the ceiling of its JPEG); PLEX Elite 0.400 (4.0 % at 255) / 0.344 / 0.345 / 0.344 / 0.344. The cut moves only where the white is so low that the 99th percentile itself is clipped.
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
comes out one per cent lower (1.230 against 1.243 V), inside the spread between regions. What makes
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

| on the fit networks (four eyes, two acquisitions; form `vl`, switches) | AngioVue | Triton | PLEX Elite |
|---|---|---|---|
| inner noise of the new forms | cells per um 0.03, scale per um 0.016 | cells per um 0.07, scale per um 0.008 | offset 0.15 V, local background 0.5 (a normal family with a pedestal: no cells, no `scale_per_um`) |
| cost of the fit with `scale_per_um`; best of the family of 3.9 | 3.1; 42.1 (cells per um 0.05) | 3.3; 34.1 (cells per um 0.1) | 1.0; the same family |
| floor level in the ring, W: rendered; real (SD) | 0.150; 0.141 (0.013) | 0.187; 0.178 (0.015) | 0.063; 0.072 (0.014) |
| grain of the floor in the ring, W | 0.0435; 0.0422 | 0.0556; 0.0551 | 0.0215; 0.0214 |
| mean absolute residual in the ring, W (mine) | 0.0435; 0.0455 | 0.0567; 0.0536 | 0.0416; 0.0416 |
| black pixels in the ring | 0.013; 0.010 | 0.009; 0.011 | 0.214; 0.213 |
| ring at the pit's edge, mean and SD over V | 0.029, 0.042; 0.051, 0.061 | 0.047, 0.066; 0.045, 0.053 | 0.098, 0.048; 0.095, 0.052 |
| pit, mean and SD over V | 0.027, 0.034; 0.025, 0.034 | 0.027, 0.040; 0.027, 0.040 | 0.109, 0.046; 0.108, 0.048 |

Every row is within about one real SD between pictures, except the ring at the AngioVue pit's edge, which is
one SD too dark and too calm as it was in version 1 (the new number acts on the tissue of the zone, and at the
pit's edge there is little). Specks (pieces of bright pixels in the ring) are 1.5 times the real number on
the slab with the switches whatever the floor is: they are pieces of broken capillary lines, were tried as a
target and dropped (`LOG.md`, 16:13).

**What this floor is conditional on.** It was fitted on a slab with the switches, which by the continuity
colleague's last entry takes too much. How much of the real grain between the capillaries is noise of the
instrument and how much is dim line that a real slab holds cannot be told apart by these statistics; the fit
puts all of it into the noise. On a network as delivered the same floor stands on a fuller bed: units, four eyes: floor level 0.184 W on the AngioVue (real 0.141; on the probe 0.158), 0.210 on the Triton (0.178; 0.193), 0.082 on PLEX Elite (0.072; 0.066); grey beside a ridge 0.185 V (0.135; 0.152), 0.203 (0.159; 0.179), 0.094 (0.073; 0.073). The eyes of the designs of round 2 stand higher still (AngioVue 0.24 to 0.28 W).

## 5. The deep slab (task c)

### 5.1 Fitted again, on what the instrument alone decides

On the fit networks (round 1 "units" 9001 to 9004 as the probe with the two switches, form `vl`, eight pictures a device;
`update/fit_vl.py`, steps deep_gain, outer, residue, gains; after the look and the overlap constant).

| | AngioVue | Triton | PLEX Elite | set on |
|---|---|---|---|---|
| gain of the deep slab | 1.211 (version 1: 1.25) | 1.288 (1.25) | 0.873 (1.0) | deep capillary ridges over V: rendered 0.676, 0.622, 0.380; real 0.6765, 0.624, 0.382 |
| outer noise | as version 1 (still the best of the grid) | cells per um 0, scale per um 0.008 (0.4; none) | as version 1 | level, grain and black share of the deep floor in the ring; the deep pit |
| residue of tails | 0.26 (0.48) | 0.55 (0.48) | 0.18 (0.26) | copy of wide superficial vessels in the deep slab and the grey on them; at half weight the correlation of the slabs |

What that reaches on those networks, and what it does not (rendered; real; miss in real SDs between pictures):
- AngioVue: deep W 197; 206 (-0.7). Floor level 0.211; 0.190 W (+1.3). Grain 0.045; 0.052 (-0.8). Copy of wide
  vessels -0.08; -0.06. Grey on wide vessels 65; 60. Not reached: black pixels 0.0006; 0.0068 (the rendered
  slab has next to none), beading of deep ridges 0.171; 0.189 (-3.7), correlation of the slabs 0.02; 0.175.
- Triton: deep ridges on the real value, but deep W 228; 215 (+3.9; the real SD is 3 grey levels), floor
  level 0.202; 0.241 W (-1.8), grain 0.052; 0.061 (-1.8), ground beside ridges 0.185; 0.216 V (-2.7),
  correlation of the slabs 0.07; 0.27 (-4.2).
- PLEX Elite: deep W 129; 125, floor level 0.050; 0.052 W, ground 0.034; 0.037 V. Not reached: black pixels
  0.21; 0.27 (-1.8), grey on wide vessels 18; 27.5 (-1.9), the sign of the correlation (+0.017; -0.017).

### 5.2 Measured on networks no number was fitted on

Round 1 "units", median of the eyes 6001 to 6004 (the probe: eye 6001): real | version 1 `all` | `vl` | `vlb` |
`vlb` on the probe with a quarter of the capillary strands of the intermediate and deep beds left out. The
full tables are in section 6.

| deep slab | AngioVue | Triton | PLEX Elite |
|---|---|---|---|
| rater's closed share (a switch at 0.4 W) | 0.049 / 0.737 / 0.661 / 0.528 / 0.305 | 0.192 / 0.703 / 0.518 / 0.274 / 0.140 | 0.001 / 0.011 / 0.025 / 0.006 / 0.003 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.037 / 0.192 / 0.097 / 0.094 / 0.087 | 0.059 / 0.193 / 0.129 / 0.088 / 0.109 | 0.044 / 0.450 / 0.373 / 0.199 / - |
| tracer's free ends per mm | 8.5 / 2.4 / 2.7 / 3.3 / 4.3 | 6.1 / 2.1 / 3.2 / 5.0 / 6.1 | 16.1 / 8.4 / 6.7 / 13.2 / 12.2 |
| beading along the lines | 0.251 / 0.179 / 0.188 / 0.197 / 0.193 | 0.210 / 0.175 / 0.195 / 0.208 / 0.204 | 0.327 / 0.292 / 0.270 / 0.308 / 0.310 |
| cut that leaves 15 mm/mm2 of line (W) | 0.423 / 0.506 / 0.499 / 0.485 / 0.456 | 0.458 / 0.504 / 0.470 / 0.444 / 0.414 | 0.260 / 0.223 / 0.256 / 0.221 / - |
| width of capillary ridges (um) | 19.9 / 19.8 / 21.2 / 21.2 / 21.0 | 18.9 / 19.5 / 19.3 / 19.4 / 19.3 | 21.3 / 17.1 / 17.5 / 18.0 / 18.1 |
| 99th percentile W of the deep slab (grey) | 206 / 197 / 194 / 196 / 197 | 215 / 230 / 233 / 236 / 231 | 125 / 144 / 125 / 128 / 131 |
| correlation with the superficial slab | 0.175 / 0.056 / 0.036 / 0.037 / 0.048 | 0.269 / 0.065 / 0.081 / 0.085 / 0.107 | -0.017 / 0.013 / 0.018 / 0.017 / 0.018 |

### 5.3 Side by side at the size of pixels

`sheets/pixels_vl_deep_triton_3mm.png` (OCTAGON), `sheets/pixels_vl_deep_plex_3mm.png` (AROMA graded Good) and, for
the AngioVue, a sheet with two ROSE-1 training scans that lies under `octa/restricted/_sheets/round2_judging/`
and nowhere else. Looked at by an AI vision model; weak evidence.
- Triton, real: a tangle of thin dotted lines, many short pieces and loose ends, bright specks strung along
  the lines, hardly a closed polygon, a pit with a ragged border that holds specks, a speckled ground.
  Rendered, in every form: a net of closed polygons with unbroken walls two to three pixels wide and of even
  brightness, a pit with a crisp scalloped border, a clean ground. `vl` and `vlb` are grainier and their walls
  break here and there; the net stays a net.
- AngioVue, real: broad, lumpy, blurred strands of unequal width with bright nodes, pieces rather than cells,
  a pit with a soft border. Rendered: the same honeycomb of thin even lines as on the Triton.
- PLEX Elite, real (deep slab of the three-bed cut, projections removed): in the middle 1.2 mm mostly a wide
  dark field of fine grain with a few dim short threads at its rim. Rendered: a sharp bright wire net round
  a crisp pit.

### 5.4 What still separates real and rendered deep slabs, and where it lies

**In the instrument:**
1. The lines are too whole. Beading along deep lines: AngioVue 0.19 to 0.20 against 0.25 (3 real SDs),
   PLEX Elite 0.27 against 0.33 without trains. No number of the look reaches it; the look is fitted on the
   superficial slab. **The trains are what moves the deep slab**, on every device: Triton rater's share 0.52
   -> 0.27 (real 0.19), tracer's free ends 3.2 -> 5.0 (6.1), beading 0.195 -> 0.208 (0.210), closed share at
   the cut 0.129 -> 0.088 (0.059); PLEX Elite tracer's free ends 6.7 -> 13.2 (16.1), beading 0.270 -> 0.308
   (0.327). **On the Triton the deep slab of the units with trains lies within one real SD of the real
   value in the five continuity measures of the table** (rater's share, closed share at the cut, free
   ends, beading, cut). On the AngioVue trains do the same in kind and far too little in
   size (0.66 -> 0.53 against 0.05; free ends 3.3 against 8.5). The model of the AngioVue lacks something
   that breaks deep lines; what, I do not know (one candidate that nobody has tested: the renderer takes the
   mean of the x-fast and the y-fast volume, which halves the variance of the look; the real merge may not).
2. The bright end of the Triton's deep slab: W 233 to 236 against 215 with the ridges on their real value.
   The brightest hundredth is too bright (in the largest-of-cells projection crossings and nodes add up,
   and wide vessels leave a copy: +0.11 to +0.13 against -0.005 real, about one real SD). Read in units of that
   W, the floor (0.21 against 0.24) and the ground (0.19 against 0.22 V) then come out low. The check of
   the raw-volume experiment (`octa/rawlaw/verify/raw_verify.md`; passed on by the coordinator at 19:05, not
   measured by me) found that the tail under a vessel has a grain of its own and a weight that rises with
   calibre, 0.47 to 0.71 from 19 to 47 um; the renderer has one weight (0.61) and one residue for all.
3. The two slabs do not correlate as real ones do (AngioVue 0.04 against 0.175, Triton 0.08 against 0.27). No
   residue reaches it: at a residue of 0.8 the correlation is 0.15 and the copy of wide vessels +0.23 (`LOG.md`,
   16:13). Real slabs share something that this projection and this removal do not make.
4. The width of deep ridges. AngioVue 21.2 um against 19.9 (SD 0.4) under the overlap constant that was
   fitted on superficial ridges (version 1: 19.8); PLEX Elite 17.5 against 21.3 in every form. Real deep
   ridges are a micrometre narrower than superficial ones on every device (19.9 and 20.9; 18.9 and 20.0; 21.3
   and 22.4); the model's are not. One overlap constant for all depths cannot give both, and this is a
   reason to doubt the AngioVue's 0.14.
5. Black pixels: the AngioVue's rendered deep slab has next to none (0.0006 against 0.007).

**In what the slab holds:**
6. The deep bed of the networks is one plane of closed meshes. With a quarter of the capillary strands of
   the intermediate and deep beds left out (a probe, not a design: what is left out carries blood) and
   trains, the rater's share falls from 0.53 to 0.31 on the AngioVue and from 0.27 to 0.14 on the Triton
   (real 0.05 and 0.19; the probe is eye 6001), the tracer's free ends rise to 4.3 and 6.1 (8.5 and 6.1). The amount of line of
   the units' deep slab is the real one on the Triton with trains (skeleton 20.7 against 20.7 mm/mm2) and a
   tenth above it on the AngioVue (23.8 against 21.7).
7. The designs of round 2 hold more deep line than the units (skeleton 25 to 29 mm/mm2 under `vlb` against
   21 to 22 real) and stay closed under every form on both devices (rater's share 0.56 to 0.73 with trains;
   section 6). That surplus is the networks'.

**Said plainly:** on the Triton the instrument with trains is enough for a deep slab that holds the real
amount of line, and what is left of the designs' excess is in their networks. On the AngioVue both are
missing: at the real amount of line and with trains the slab is still six times too closed by the rater's
rule and has half the free ends, so there the larger part is the instrument's. On PLEX Elite the fitted
floor, gain and trains bring floor, white, ridges and free ends to or near the real values, and what is
left is the width of the lines (instrument) and the amount of line in the middle of the field (network).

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

**angiovue_3mm, superficial slab.** Real: ROSE-1 training folders (30; numbers only). Round 1 "units", median of the eyes 6001 to 6004 (the probes: eye 6001).

| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches |
|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.388 | 0.307 | 0.402 | 0.393 | 0.359 | 0.345 |
| rater's closed share (enlarged twice, 0.4 W) | 0.008 (0.006) | 0.369 | 0.203 | 0.297 | 0.258 | 0.072 | 0.056 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.076 (0.035) | 0.401 | 0.416 | 0.305 | 0.304 | 0.197 | 0.154 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 20.0 (1.5) | 16.7 | 12.5 | 19.9 | 19.2 | 19.7 | 19.8 |
| tracer: free ends per mm | 10.1 (4.3) | 3.7 | 8.1 | 5.1 | 6.2 | 6.9 | 8.6 |
| beading (SD over mean along the lines) | 0.197 (0.011) | 0.164 | 0.165 | 0.170 | 0.177 | 0.183 | 0.188 |
| floor level in the ring (W) | 0.141 (0.016) | 0.123 | 0.104 | 0.184 | 0.181 | 0.158 | 0.155 |
| grain of the floor in the ring (W) | 0.042 (0.006) | 0.022 | 0.022 | 0.045 | 0.045 | 0.045 | 0.045 |
| black pixels in the ring | 0.010 (0.002) | 0.003 | 0.003 | 0.010 | 0.009 | 0.013 | 0.013 |
| 99th percentile W (grey) | 210 (8) | 202 | 200 | 198 | 198 | 197 | 197 |
| plateau of wide vessels V (grey) | 197 (4) | 196 | 196 | 190 | 188 | 192 | 192 |
| capillary ridges over V | 0.563 (0.047) | 0.567 | 0.518 | 0.602 | 0.615 | 0.548 | 0.553 |
| grain of wide vessels, CV | 0.099 (0.011) | 0.117 | 0.117 | 0.110 | 0.108 | 0.117 | 0.114 |
| beading of ridges, CV | 0.176 (0.007) | 0.158 | 0.162 | 0.161 | 0.163 | 0.176 | 0.173 |
| grey beside a ridge over V | 0.135 (0.015) | 0.133 | 0.116 | 0.185 | 0.186 | 0.152 | 0.150 |
| width of capillary ridges (um) | 20.9 (0.7) | 20.1 | 19.6 | 21.4 | 21.6 | 20.8 | 21.2 |
| pit: mean over V | 0.025 (0.014) | 0.027 | 0.027 | 0.027 | 0.027 | 0.027 | 0.027 |
| pit: SD over V | 0.034 (0.013) | 0.032 | 0.032 | 0.034 | 0.034 | 0.034 | 0.034 |
| ring at the pit's edge: mean over V | 0.051 (0.022) | 0.031 | 0.033 | 0.033 | 0.032 | 0.032 | 0.032 |
| median grey over V (not fitted) | 0.239 (0.021) | 0.261 | 0.191 | 0.316 | 0.310 | 0.260 | 0.251 |
| skeleton, mm/mm2 (not fitted) | 14.0 (2.8) | 21.0 | 14.0 | 22.1 | 20.9 | 17.9 | 16.3 |

Eye 6001 of each design of round 2, angiovue_3mm, superficial: all / vl / vlb / PROBE (vl with the switches).

| quantity | real (SD) | lobules | sprouts | fitted |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.439 / 0.451 / 0.440 / 0.393 | 0.444 / 0.457 / 0.452 / 0.409 | 0.465 / 0.483 / 0.476 / 0.431 |
| rater's closed share (enlarged twice, 0.4 W) | 0.008 (0.006) | 0.611 / 0.555 / 0.499 / 0.100 | 0.552 / 0.562 / 0.520 / 0.095 | 0.727 / 0.677 / 0.630 / 0.193 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.076 (0.035) | 0.355 / 0.285 / 0.275 / 0.138 | 0.342 / 0.241 / 0.284 / 0.096 | 0.238 / 0.132 / 0.157 / 0.073 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 20.0 (1.5) | 22.3 / 23.9 / 22.8 / 25.5 | 26.1 / 26.8 / 26.1 / 28.7 | 26.7 / 27.1 / 27.0 / 30.7 |
| tracer: free ends per mm | 10.1 (4.3) | 2.4 / 3.0 / 3.8 / 4.3 | 2.7 / 3.0 / 3.5 / 4.0 | 1.5 / 1.8 / 2.2 / 3.1 |
| beading (SD over mean along the lines) | 0.197 (0.011) | 0.157 / 0.158 / 0.165 / 0.180 | 0.153 / 0.158 / 0.161 / 0.175 | 0.160 / 0.158 / 0.163 / 0.179 |
| floor level in the ring (W) | 0.141 (0.016) | 0.182 / 0.236 / 0.229 / 0.188 | 0.240 / 0.280 / 0.273 / 0.231 | 0.230 / 0.278 / 0.269 / 0.229 |
| grain of the floor in the ring (W) | 0.042 (0.006) | 0.029 / 0.044 / 0.043 / 0.044 | 0.065 / 0.066 / 0.066 / 0.052 | 0.050 / 0.058 / 0.058 / 0.051 |
| black pixels in the ring | 0.010 (0.002) | 0.002 / 0.005 / 0.005 / 0.009 | 0.001 / 0.002 / 0.002 / 0.004 | 0.001 / 0.002 / 0.002 / 0.005 |
| 99th percentile W (grey) | 210 (8) | 206 / 203 / 206 / 203 | 206 / 203 / 203 / 200 | 206 / 203 / 206 / 203 |
| plateau of wide vessels V (grey) | 197 (4) | 194 / 194 / 194 / 194 | 194 / 197 / 194 / 194 | 197 / 197 / 197 / 194 |
| capillary ridges over V | 0.563 (0.047) | 0.607 / 0.640 / 0.637 / 0.552 | 0.608 / 0.640 / 0.648 / 0.559 | 0.620 / 0.652 / 0.658 / 0.584 |
| grain of wide vessels, CV | 0.099 (0.011) | 0.118 / 0.112 / 0.112 / 0.108 | 0.113 / 0.118 / 0.111 / 0.111 | 0.136 / 0.119 / 0.117 / 0.110 |
| beading of ridges, CV | 0.176 (0.007) | 0.150 / 0.158 / 0.156 / 0.173 | 0.146 / 0.145 / 0.143 / 0.159 | 0.146 / 0.144 / 0.143 / 0.161 |
| grey beside a ridge over V | 0.135 (0.015) | 0.173 / 0.224 / 0.215 / 0.166 | 0.221 / 0.256 / 0.259 / 0.204 | 0.196 / 0.245 / 0.247 / 0.199 |
| width of capillary ridges (um) | 20.9 (0.7) | 20.8 / 21.9 / 21.9 / 20.4 | 20.7 / 22.2 / 22.1 / 20.5 | 20.5 / 21.5 / 21.8 / 20.2 |
| pit: mean over V | 0.025 (0.014) | 0.027 / 0.027 / 0.027 / 0.027 | 0.028 / 0.027 / 0.027 / 0.027 | 0.026 / 0.025 / 0.025 / 0.025 |
| pit: SD over V | 0.034 (0.013) | 0.033 / 0.034 / 0.034 / 0.034 | 0.033 / 0.033 / 0.034 / 0.034 | 0.033 / 0.033 / 0.033 / 0.034 |
| ring at the pit's edge: mean over V | 0.051 (0.022) | 0.033 / 0.034 / 0.034 / 0.034 | 0.032 / 0.033 / 0.033 / 0.033 | 0.034 / 0.035 / 0.035 / 0.036 |
| median grey over V (not fitted) | 0.239 (0.021) | 0.366 / 0.397 / 0.381 / 0.299 | 0.397 / 0.406 / 0.397 / 0.351 | 0.406 / 0.421 / 0.406 / 0.351 |
| skeleton, mm/mm2 (not fitted) | 14.0 (2.8) | 27.2 / 26.5 / 25.4 / 21.9 | 30.3 / 29.1 / 28.1 / 25.3 | 32.2 / 31.1 / 29.9 / 27.8 |

**angiovue_3mm, deep slab.** Real: ROSE-1 training folders (30; numbers only). Round 1 "units", median of the eyes 6001 to 6004 (the probes: eye 6001).

| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches | PROBE: vl, 3/4 deep | PROBE: vlb, 3/4 deep |
|---|---|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.423 (0.038) | 0.506 | 0.441 | 0.499 | 0.485 | 0.499 | 0.484 | 0.472 | 0.456 |
| rater's closed share (enlarged twice, 0.4 W) | 0.049 (0.038) | 0.737 | 0.387 | 0.661 | 0.528 | 0.661 | 0.498 | 0.515 | 0.305 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.037 (0.011) | 0.192 | 0.185 | 0.097 | 0.094 | 0.098 | 0.087 | 0.118 | 0.087 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 28.4 (1.8) | 20.1 | 15.2 | 21.9 | 22.0 | 22.0 | 21.1 | 19.0 | 18.8 |
| tracer: free ends per mm | 8.5 (1.7) | 2.4 | 4.8 | 2.7 | 3.3 | 2.7 | 3.5 | 3.7 | 4.3 |
| beading (SD over mean along the lines) | 0.251 (0.017) | 0.179 | 0.189 | 0.188 | 0.197 | 0.189 | 0.196 | 0.185 | 0.193 |
| floor level in the ring (W of the deep slab) | 0.190 (0.014) | 0.220 | 0.201 | 0.217 | 0.210 | 0.217 | 0.209 | 0.186 | 0.183 |
| grain of the floor in the ring (W) | 0.052 (0.007) | 0.053 | 0.049 | 0.053 | 0.052 | 0.053 | 0.053 | 0.045 | 0.045 |
| 99th percentile W (grey) | 206 (12) | 197 | 182 | 194 | 196 | 194 | 196 | 197 | 197 |
| capillary ridges over V | 0.677 (0.057) | 0.681 | 0.613 | 0.687 | 0.700 | 0.689 | 0.679 | 0.657 | 0.671 |
| grey beside a ridge over V | 0.185 (0.011) | 0.206 | 0.179 | 0.206 | 0.206 | 0.204 | 0.200 | 0.182 | 0.182 |
| width of capillary ridges (um) | 19.9 (0.4) | 19.8 | 19.1 | 21.2 | 21.2 | 21.2 | 21.2 | 20.5 | 21.0 |
| copy of wide superficial vessels | -0.062 (0.148) | -0.024 | 0.033 | 0.007 | -0.020 | -0.010 | -0.004 | -0.074 | -0.074 |
| grey on wide superficial vessels | 60.5 (19.2) | 69.5 | 64.1 | 72.8 | 68.7 | 70.9 | 70.0 | 59.4 | 58.2 |
| correlation with the superficial slab | 0.175 (0.133) | 0.056 | 0.075 | 0.036 | 0.037 | 0.031 | 0.033 | 0.046 | 0.048 |
| median grey over V (not fitted) | 0.278 (0.034) | 0.321 | 0.253 | 0.345 | 0.338 | 0.345 | 0.328 | 0.294 | 0.284 |
| skeleton, mm/mm2 (not fitted) | 21.7 (3.4) | 25.8 | 19.0 | 25.0 | 23.8 | 24.9 | 23.4 | 22.3 | 21.3 |

Eye 6001 of each design of round 2, angiovue_3mm, deep: all / vl / vlb / PROBE (vl with the switches).

| quantity | real (SD) | lobules | sprouts | fitted |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.423 (0.038) | 0.548 / 0.536 / 0.527 / 0.536 | 0.554 / 0.540 / 0.530 / 0.541 | 0.563 / 0.555 / 0.548 / 0.555 |
| rater's closed share (enlarged twice, 0.4 W) | 0.049 (0.038) | 0.750 / 0.745 / 0.695 / 0.745 | 0.727 / 0.730 / 0.698 / 0.730 | 0.749 / 0.744 / 0.726 / 0.746 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.037 (0.011) | 0.102 / 0.077 / 0.047 / 0.077 | 0.090 / 0.051 / 0.055 / 0.051 | 0.145 / 0.070 / 0.055 / 0.071 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 28.4 (1.8) | 25.6 / 26.7 / 25.8 / 26.6 | 29.7 / 29.8 / 28.6 / 29.9 | 28.0 / 28.6 / 28.0 / 28.4 |
| tracer: free ends per mm | 8.5 (1.7) | 1.7 / 1.9 / 2.3 / 2.0 | 1.5 / 1.8 / 2.1 / 1.7 | 1.1 / 1.3 / 1.6 / 1.3 |
| beading (SD over mean along the lines) | 0.251 (0.017) | 0.168 / 0.175 / 0.177 / 0.176 | 0.165 / 0.174 / 0.180 / 0.174 | 0.162 / 0.167 / 0.170 / 0.166 |
| floor level in the ring (W of the deep slab) | 0.190 (0.014) | 0.256 / 0.260 / 0.252 / 0.259 | 0.281 / 0.284 / 0.276 / 0.285 | 0.286 / 0.295 / 0.284 / 0.294 |
| grain of the floor in the ring (W) | 0.052 (0.007) | 0.051 / 0.052 / 0.052 / 0.052 | 0.058 / 0.058 / 0.058 / 0.066 | 0.063 / 0.057 / 0.064 / 0.064 |
| 99th percentile W (grey) | 206 (12) | 203 / 200 / 200 / 200 | 203 / 203 / 203 / 203 | 212 / 209 / 209 / 209 |
| capillary ridges over V | 0.677 (0.057) | 0.727 / 0.716 / 0.710 / 0.715 | 0.717 / 0.709 / 0.716 / 0.719 | 0.744 / 0.743 / 0.736 / 0.753 |
| grey beside a ridge over V | 0.185 (0.011) | 0.245 / 0.235 / 0.229 / 0.234 | 0.265 / 0.259 / 0.255 / 0.262 | 0.269 / 0.257 / 0.251 / 0.259 |
| width of capillary ridges (um) | 19.9 (0.4) | 20.1 / 21.0 / 21.4 / 21.1 | 20.3 / 21.3 / 21.6 / 21.4 | 21.4 / 21.9 / 22.0 / 21.9 |
| copy of wide superficial vessels | -0.062 (0.148) | -0.205 / -0.186 / -0.141 / -0.105 | -0.201 / -0.164 / -0.126 / -0.137 | -0.249 / -0.241 / -0.205 / -0.193 |
| grey on wide superficial vessels | 60.5 (19.2) | 63.6 / 63.9 / 67.2 / 70.9 | 62.8 / 67.3 / 70.5 / 71.0 | 61.5 / 63.5 / 65.0 / 67.9 |
| correlation with the superficial slab | 0.175 (0.133) | 0.051 / 0.044 / 0.044 / 0.045 | 0.059 / 0.058 / 0.063 / 0.047 | 0.055 / 0.059 / 0.061 / 0.051 |
| median grey over V (not fitted) | 0.278 (0.034) | 0.397 / 0.397 / 0.397 / 0.397 | 0.428 / 0.421 / 0.412 / 0.428 | 0.467 / 0.452 / 0.437 / 0.459 |
| skeleton, mm/mm2 (not fitted) | 21.7 (3.4) | 28.6 / 27.5 / 26.7 / 27.5 | 31.3 / 29.6 / 28.5 / 29.5 | 31.3 / 29.9 / 29.2 / 29.9 |

**triton_3mm, superficial slab.** Real: OCTAGON (36). Round 1 "units", median of the eyes 6001 to 6004 (the probes: eye 6001).

| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches |
|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.378 | 0.346 | 0.379 | 0.375 | 0.344 | 0.341 |
| rater's closed share (enlarged twice, 0.4 W) | 0.018 (0.018) | 0.284 | 0.234 | 0.170 | 0.177 | 0.036 | 0.031 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.157 (0.047) | 0.375 | 0.363 | 0.265 | 0.237 | 0.117 | 0.112 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 24.7 (1.8) | 16.5 | 15.4 | 24.5 | 24.1 | 26.9 | 27.6 |
| tracer: free ends per mm | 10.4 (2.2) | 5.9 | 8.0 | 8.2 | 9.6 | 10.8 | 12.5 |
| beading (SD over mean along the lines) | 0.181 (0.008) | 0.153 | 0.151 | 0.168 | 0.177 | 0.185 | 0.190 |
| floor level in the ring (W) | 0.178 (0.014) | 0.161 | 0.155 | 0.210 | 0.207 | 0.193 | 0.189 |
| grain of the floor in the ring (W) | 0.055 (0.003) | 0.043 | 0.043 | 0.062 | 0.059 | 0.056 | 0.056 |
| black pixels in the ring | 0.011 (0.004) | 0.007 | 0.007 | 0.007 | 0.007 | 0.009 | 0.009 |
| 99th percentile W (grey) | 239 (3) | 240 | 240 | 240 | 240 | 240 | 240 |
| plateau of wide vessels V (grey) | 239 (3) | 239 | 240 | 239 | 238 | 241 | 240 |
| capillary ridges over V | 0.513 (0.024) | 0.539 | 0.525 | 0.564 | 0.584 | 0.516 | 0.529 |
| grain of wide vessels, CV | 0.062 (0.012) | 0.068 | 0.070 | 0.074 | 0.079 | 0.073 | 0.073 |
| beading of ridges, CV | 0.159 (0.006) | 0.141 | 0.137 | 0.153 | 0.151 | 0.158 | 0.160 |
| grey beside a ridge over V | 0.159 (0.014) | 0.161 | 0.155 | 0.203 | 0.203 | 0.179 | 0.180 |
| width of capillary ridges (um) | 20.0 (0.5) | 19.3 | 19.1 | 19.8 | 19.9 | 19.4 | 19.6 |
| pit: mean over V | 0.027 (0.009) | 0.029 | 0.030 | 0.028 | 0.028 | 0.029 | 0.028 |
| pit: SD over V | 0.040 (0.011) | 0.044 | 0.046 | 0.044 | 0.044 | 0.045 | 0.045 |
| ring at the pit's edge: mean over V | 0.045 (0.010) | 0.046 | 0.048 | 0.046 | 0.045 | 0.046 | 0.045 |
| median grey over V (not fitted) | 0.262 (0.015) | 0.261 | 0.240 | 0.299 | 0.295 | 0.268 | 0.263 |
| skeleton, mm/mm2 (not fitted) | 15.7 (1.8) | 19.1 | 16.1 | 20.1 | 19.4 | 15.8 | 15.1 |

Eye 6001 of each design of round 2, triton_3mm, superficial: all / vl / vlb / PROBE (vl with the switches).

| quantity | real (SD) | lobules | sprouts | fitted |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.421 / 0.412 / 0.413 / 0.361 | 0.427 / 0.412 / 0.414 / 0.367 | 0.449 / 0.432 / 0.437 / 0.387 |
| rater's closed share (enlarged twice, 0.4 W) | 0.018 (0.018) | 0.480 / 0.280 / 0.295 / 0.023 | 0.447 / 0.341 / 0.288 / 0.018 | 0.596 / 0.428 / 0.391 / 0.024 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.157 (0.047) | 0.304 / 0.244 / 0.228 / 0.134 | 0.319 / 0.265 / 0.236 / 0.073 | 0.284 / 0.226 / 0.234 / 0.065 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 24.7 (1.8) | 21.1 / 25.5 / 25.7 / 29.0 | 25.0 / 29.4 / 29.3 / 33.6 | 27.5 / 30.5 / 29.8 / 32.9 |
| tracer: free ends per mm | 10.4 (2.2) | 3.4 / 5.6 / 6.3 / 8.6 | 4.0 / 5.0 / 5.4 / 7.0 | 2.3 / 3.3 / 4.0 / 5.2 |
| beading (SD over mean along the lines) | 0.181 (0.008) | 0.146 / 0.161 / 0.165 / 0.178 | 0.145 / 0.156 / 0.163 / 0.176 | 0.147 / 0.161 / 0.166 / 0.179 |
| floor level in the ring (W) | 0.178 (0.014) | 0.201 / 0.240 / 0.235 / 0.208 | 0.241 / 0.262 / 0.254 / 0.228 | 0.236 / 0.261 / 0.259 / 0.232 |
| grain of the floor in the ring (W) | 0.055 (0.003) | 0.049 / 0.062 / 0.062 / 0.056 | 0.062 / 0.062 / 0.062 / 0.062 | 0.056 / 0.062 / 0.062 / 0.062 |
| black pixels in the ring | 0.011 (0.004) | 0.005 / 0.005 / 0.005 / 0.006 | 0.003 / 0.003 / 0.003 / 0.004 | 0.004 / 0.003 / 0.003 / 0.004 |
| 99th percentile W (grey) | 239 (3) | 240 / 240 / 240 / 240 | 239 / 240 / 240 / 240 | 239 / 240 / 239 / 239 |
| plateau of wide vessels V (grey) | 239 (3) | 236 / 239 / 239 / 238 | 237 / 240 / 239 / 238 | 237 / 240 / 239 / 240 |
| capillary ridges over V | 0.513 (0.024) | 0.557 / 0.565 / 0.579 / 0.510 | 0.562 / 0.579 / 0.591 / 0.508 | 0.573 / 0.578 / 0.596 / 0.508 |
| grain of wide vessels, CV | 0.062 (0.012) | 0.061 / 0.059 / 0.074 / 0.058 | 0.079 / 0.077 / 0.080 / 0.065 | 0.054 / 0.058 / 0.065 / - |
| beading of ridges, CV | 0.159 (0.006) | 0.133 / 0.143 / 0.145 / 0.156 | 0.129 / 0.140 / 0.133 / 0.142 | 0.125 / 0.136 / 0.143 / 0.149 |
| grey beside a ridge over V | 0.159 (0.014) | 0.183 / 0.217 / 0.216 / 0.190 | 0.216 / 0.246 / 0.241 / 0.206 | 0.202 / 0.233 / 0.234 / 0.197 |
| width of capillary ridges (um) | 20.0 (0.5) | 19.7 / 20.0 / 19.9 / 19.2 | 19.9 / 19.8 / 20.0 / 19.2 | 19.6 / 19.8 / 20.1 / 18.8 |
| pit: mean over V | 0.027 (0.009) | 0.032 / 0.031 / 0.031 / 0.031 | 0.031 / 0.029 / 0.030 / 0.030 | 0.028 / 0.030 / 0.026 / 0.030 |
| pit: SD over V | 0.040 (0.011) | 0.050 / 0.050 / 0.049 / 0.051 | 0.047 / 0.046 / 0.046 / 0.047 | 0.042 / 0.044 / 0.041 / 0.045 |
| ring at the pit's edge: mean over V | 0.045 (0.010) | 0.048 / 0.046 / 0.045 / 0.046 | 0.046 / 0.046 / 0.046 / 0.046 | 0.047 / 0.046 / 0.048 / 0.046 |
| median grey over V (not fitted) | 0.262 (0.015) | 0.335 / 0.339 / 0.335 / 0.294 | 0.359 / 0.350 / 0.343 / 0.307 | 0.367 / 0.358 / 0.356 / 0.312 |
| skeleton, mm/mm2 (not fitted) | 15.7 (1.8) | 25.0 / 24.4 / 23.5 / 18.7 | 27.3 / 25.8 / 25.0 / 20.1 | 29.9 / 27.9 / 27.3 / 22.4 |

**triton_3mm, deep slab.** Real: OCTAGON (36). Round 1 "units", median of the eyes 6001 to 6004 (the probes: eye 6001).

| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches | PROBE: vl, 3/4 deep | PROBE: vlb, 3/4 deep |
|---|---|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.458 (0.041) | 0.504 | 0.480 | 0.470 | 0.444 | 0.469 | 0.445 | 0.440 | 0.414 |
| rater's closed share (enlarged twice, 0.4 W) | 0.192 (0.090) | 0.703 | 0.587 | 0.518 | 0.274 | 0.516 | 0.241 | 0.309 | 0.140 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.059 (0.038) | 0.193 | 0.202 | 0.129 | 0.088 | 0.122 | 0.070 | 0.142 | 0.109 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 26.2 (2.5) | 19.3 | 17.8 | 21.1 | 21.4 | 21.3 | 21.2 | 18.9 | 18.6 |
| tracer: free ends per mm | 6.1 (2.4) | 2.1 | 2.9 | 3.2 | 5.0 | 3.2 | 4.9 | 3.9 | 6.1 |
| beading (SD over mean along the lines) | 0.210 (0.015) | 0.175 | 0.179 | 0.195 | 0.208 | 0.193 | 0.209 | 0.192 | 0.204 |
| floor level in the ring (W of the deep slab) | 0.241 (0.019) | 0.198 | 0.190 | 0.210 | 0.200 | 0.206 | 0.195 | 0.193 | 0.184 |
| grain of the floor in the ring (W) | 0.061 (0.005) | 0.046 | 0.047 | 0.051 | 0.050 | 0.051 | 0.050 | 0.046 | 0.045 |
| 99th percentile W (grey) | 215 (3) | 230 | 223 | 233 | 236 | 234 | 238 | 228 | 231 |
| capillary ridges over V | 0.624 (0.017) | 0.635 | 0.600 | 0.627 | 0.645 | 0.631 | 0.647 | 0.608 | 0.639 |
| grey beside a ridge over V | 0.216 (0.012) | 0.179 | 0.166 | 0.192 | 0.192 | 0.190 | 0.188 | 0.180 | 0.182 |
| width of capillary ridges (um) | 18.9 (0.5) | 19.5 | 19.3 | 19.3 | 19.4 | 19.3 | 19.5 | 19.0 | 19.3 |
| copy of wide superficial vessels | -0.005 (0.117) | -0.007 | 0.028 | 0.107 | 0.129 | 0.093 | 0.097 | 0.106 | 0.095 |
| grey on wide superficial vessels | 84.9 (16.7) | 82.9 | 80.9 | 99.4 | 99.0 | 100.1 | 99.8 | 92.4 | 90.9 |
| correlation with the superficial slab | 0.269 (0.048) | 0.065 | 0.072 | 0.081 | 0.085 | 0.076 | 0.079 | 0.104 | 0.107 |
| median grey over V (not fitted) | 0.287 (0.024) | 0.294 | 0.264 | 0.288 | 0.276 | 0.290 | 0.277 | 0.267 | 0.258 |
| skeleton, mm/mm2 (not fitted) | 20.7 (2.6) | 24.4 | 21.7 | 22.6 | 20.7 | 22.9 | 20.8 | 20.5 | 18.7 |

Eye 6001 of each design of round 2, triton_3mm, deep: all / vl / vlb / PROBE (vl with the switches).

| quantity | real (SD) | lobules | sprouts | fitted |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.458 (0.041) | 0.559 / 0.522 / 0.501 / 0.519 | 0.551 / 0.516 / 0.497 / 0.515 | 0.571 / 0.537 / 0.526 / 0.536 |
| rater's closed share (enlarged twice, 0.4 W) | 0.192 (0.090) | 0.771 / 0.749 / 0.690 / 0.751 | 0.732 / 0.728 / 0.558 / 0.724 | 0.754 / 0.766 / 0.661 / 0.767 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.059 (0.038) | 0.118 / 0.081 / 0.062 / 0.068 | 0.086 / 0.037 / 0.028 / 0.034 | 0.084 / 0.061 / 0.046 / 0.062 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 26.2 (2.5) | 24.5 / 27.0 / 24.4 / 26.7 | 28.9 / 30.4 / 28.6 / 30.1 | 28.2 / 30.2 / 29.3 / 30.1 |
| tracer: free ends per mm | 6.1 (2.4) | 1.5 / 2.6 / 3.5 / 2.4 | 1.6 / 2.0 / 3.3 / 2.2 | 1.2 / 1.7 / 2.6 / 1.8 |
| beading (SD over mean along the lines) | 0.210 (0.015) | 0.164 / 0.182 / 0.191 / 0.183 | 0.159 / 0.180 / 0.191 / 0.180 | 0.156 / 0.173 / 0.180 / 0.172 |
| floor level in the ring (W of the deep slab) | 0.241 (0.019) | 0.247 / 0.247 / 0.234 / 0.242 | 0.271 / 0.263 / 0.246 / 0.260 | 0.280 / 0.270 / 0.257 / 0.268 |
| grain of the floor in the ring (W) | 0.061 (0.005) | 0.053 / 0.058 / 0.057 / 0.058 | 0.059 / 0.063 / 0.056 / 0.063 | 0.063 / 0.062 / 0.061 / 0.061 |
| 99th percentile W (grey) | 215 (3) | 224 / 229 / 234 / 232 | 228 / 234 / 238 / 236 | 235 / 240 / 244 / 242 |
| capillary ridges over V | 0.624 (0.017) | 0.666 / 0.650 / 0.664 / 0.661 | 0.661 / 0.648 / 0.662 / 0.656 | 0.696 / 0.681 / 0.700 / 0.683 |
| grey beside a ridge over V | 0.216 (0.012) | 0.209 / 0.216 / 0.214 / 0.214 | 0.227 / 0.233 / 0.227 / 0.232 | 0.232 / 0.237 / 0.237 / 0.233 |
| width of capillary ridges (um) | 18.9 (0.5) | 20.2 / 19.6 / 19.9 / 19.8 | 20.3 / 19.6 / 19.9 / 19.7 | 20.5 / 20.1 / 20.0 / 20.1 |
| copy of wide superficial vessels | -0.005 (0.117) | -0.135 / -0.031 / -0.014 / -0.004 | -0.151 / 0.024 / 0.036 / 0.010 | -0.190 / -0.035 / -0.017 / -0.001 |
| grey on wide superficial vessels | 84.9 (16.7) | 77.2 / 90.8 / 91.0 / 94.3 | 76.2 / 99.6 / 98.2 / 97.9 | 75.5 / 93.8 / 96.3 / 99.0 |
| correlation with the superficial slab | 0.269 (0.048) | 0.054 / 0.078 / 0.080 / 0.074 | 0.063 / 0.086 / 0.091 / 0.077 | 0.057 / 0.084 / 0.083 / 0.074 |
| median grey over V (not fitted) | 0.287 (0.024) | 0.364 / 0.343 / 0.331 / 0.349 | 0.388 / 0.362 / 0.347 / 0.366 | 0.422 / 0.392 / 0.381 / 0.396 |
| skeleton, mm/mm2 (not fitted) | 20.7 (2.6) | 28.6 / 27.2 / 25.3 / 27.5 | 31.1 / 29.2 / 26.4 / 29.6 | 31.5 / 30.1 / 28.3 / 30.2 |

**plex_3mm, superficial slab.** Real: AROMA graded Good (109). Round 1 "units", median of the eyes 6001 to 6004 (the probes: eye 6001).

| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches |
|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.302 (0.026) | 0.293 | 0.293 | 0.350 | 0.344 | 0.317 | 0.312 |
| rater's closed share (enlarged twice, 0.4 W) | 0.002 (0.003) | 0.049 | 0.049 | 0.139 | 0.133 | 0.034 | 0.034 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.070 (0.032) | 0.342 | 0.342 | 0.349 | 0.324 | 0.233 | 0.176 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 19.5 (1.5) | 16.3 | 16.3 | 16.0 | 16.4 | 16.4 | 17.1 |
| tracer: free ends per mm | 13.8 (3.0) | 13.0 | 13.0 | 8.7 | 10.0 | 10.4 | 11.6 |
| beading (SD over mean along the lines) | 0.204 (0.011) | 0.216 | 0.216 | 0.187 | 0.189 | 0.195 | 0.201 |
| floor level in the ring (W) | 0.072 (0.016) | 0.060 | 0.060 | 0.082 | 0.074 | 0.066 | 0.061 |
| grain of the floor in the ring (W) | 0.021 (0.010) | 0.022 | 0.022 | 0.030 | 0.026 | 0.022 | 0.022 |
| black pixels in the ring | 0.213 (0.029) | 0.236 | 0.236 | 0.201 | 0.211 | 0.212 | 0.216 |
| 99th percentile W (grey) | 215 (14) | 200 | 200 | 196 | 196 | 198 | 199 |
| plateau of wide vessels V (grey) | 206 (16) | 201 | 201 | 201 | 202 | 202 | 203 |
| capillary ridges over V | 0.514 (0.038) | 0.525 | 0.525 | 0.553 | 0.570 | 0.504 | 0.535 |
| grain of wide vessels, CV | 0.076 (0.014) | - | - | - | - | - | - |
| beading of ridges, CV | 0.171 (0.006) | 0.186 | 0.186 | 0.157 | 0.155 | 0.166 | 0.163 |
| grey beside a ridge over V | 0.073 (0.010) | 0.074 | 0.074 | 0.094 | 0.088 | 0.073 | 0.070 |
| width of capillary ridges (um) | 22.4 (0.8) | 20.6 | 20.6 | 21.7 | 21.9 | 21.1 | 21.2 |
| pit: mean over V | 0.108 (0.021) | 0.118 | 0.118 | 0.113 | 0.111 | 0.111 | 0.111 |
| pit: SD over V | 0.048 (0.006) | 0.047 | 0.047 | 0.045 | 0.045 | 0.045 | 0.045 |
| ring at the pit's edge: mean over V | 0.095 (0.016) | 0.109 | 0.109 | 0.105 | 0.104 | 0.104 | 0.103 |
| median grey over V (not fitted) | 0.205 (0.028) | 0.181 | 0.181 | 0.232 | 0.211 | 0.186 | 0.170 |
| skeleton, mm/mm2 (not fitted) | 12.0 (2.2) | 12.3 | 12.3 | 15.6 | 14.9 | 13.0 | 12.8 |

Eye 6001 of each design of round 2, plex_3mm, superficial: all / vl / vlb / PROBE (vl with the switches).

| quantity | real (SD) | lobules | sprouts | fitted |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.302 (0.026) | 0.324 / 0.379 / 0.388 / 0.337 | 0.318 / 0.373 / 0.378 / 0.335 | 0.331 / 0.390 / 0.403 / 0.354 |
| rater's closed share (enlarged twice, 0.4 W) | 0.002 (0.003) | 0.052 / 0.153 / 0.184 / 0.030 | 0.034 / 0.153 / 0.159 / 0.020 | 0.025 / 0.142 / 0.232 / 0.023 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.070 (0.032) | 0.244 / 0.282 / 0.243 / 0.144 | 0.244 / 0.266 / 0.249 / 0.187 | 0.208 / 0.227 / 0.235 / 0.118 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 19.5 (1.5) | 19.0 / 19.0 / 19.1 / 19.1 | 21.8 / 21.2 / 21.7 / 22.0 | 22.1 / 22.6 / 21.8 / 23.5 |
| tracer: free ends per mm | 13.8 (3.0) | 10.9 / 6.8 / 7.5 / 10.0 | 13.3 / 8.1 / 8.7 / 10.6 | 11.2 / 6.3 / 6.5 / 8.2 |
| beading (SD over mean along the lines) | 0.204 (0.011) | 0.211 / 0.183 / 0.183 / 0.191 | 0.205 / 0.174 / 0.181 / 0.192 | 0.209 / 0.177 / 0.179 / 0.188 |
| floor level in the ring (W) | 0.072 (0.016) | 0.081 / 0.130 / 0.117 / 0.083 | 0.108 / 0.163 / 0.149 / 0.123 | 0.106 / 0.161 / 0.152 / 0.121 |
| grain of the floor in the ring (W) | 0.021 (0.010) | 0.029 / 0.045 / 0.037 / 0.029 | 0.051 / 0.067 / 0.060 / 0.051 | 0.058 / 0.067 / 0.067 / 0.051 |
| black pixels in the ring | 0.213 (0.029) | 0.220 / 0.181 / 0.190 / 0.204 | 0.175 / 0.130 / 0.143 / 0.157 | 0.184 / 0.139 / 0.149 / 0.168 |
| 99th percentile W (grey) | 215 (14) | 203 / 199 / 199 / 203 | 202 / 198 / 198 / 202 | 203 / 198 / 198 / 202 |
| plateau of wide vessels V (grey) | 206 (16) | 207 / 198 / 200 / 205 | 199 / 200 / 202 / 205 | 201 / 203 / 207 / 210 |
| capillary ridges over V | 0.514 (0.038) | 0.504 / 0.554 / 0.572 / 0.511 | 0.505 / 0.530 / 0.546 / 0.480 | 0.531 / 0.545 / 0.551 / 0.495 |
| grain of wide vessels, CV | 0.076 (0.014) | - / - / - / 0.118 | - / 0.123 / - / - | - / - / - / - |
| beading of ridges, CV | 0.171 (0.006) | 0.181 / 0.147 / 0.143 / 0.154 | 0.180 / 0.142 / 0.145 / 0.156 | 0.177 / 0.144 / 0.146 / 0.153 |
| grey beside a ridge over V | 0.073 (0.010) | 0.086 / 0.115 / 0.115 / 0.083 | 0.102 / 0.137 / 0.126 / 0.102 | 0.103 / 0.127 / 0.125 / 0.099 |
| width of capillary ridges (um) | 22.4 (0.8) | 21.5 / 22.4 / 22.6 / 21.8 | 21.1 / 22.2 / 22.4 / 21.6 | 21.6 / 22.8 / 22.7 / 21.7 |
| pit: mean over V | 0.108 (0.021) | 0.113 / 0.112 / 0.110 / 0.108 | 0.119 / 0.112 / 0.111 / 0.109 | 0.123 / 0.116 / 0.114 / 0.111 |
| pit: SD over V | 0.048 (0.006) | 0.047 / 0.047 / 0.047 / 0.045 | 0.050 / 0.048 / 0.048 / 0.048 | 0.050 / 0.048 / 0.048 / 0.046 |
| ring at the pit's edge: mean over V | 0.095 (0.016) | 0.101 / 0.099 / 0.099 / 0.096 | 0.109 / 0.102 / 0.101 / 0.100 | 0.104 / 0.096 / 0.095 / 0.094 |
| median grey over V (not fitted) | 0.205 (0.028) | 0.217 / 0.287 / 0.280 / 0.229 | 0.236 / 0.290 / 0.282 / 0.249 | 0.244 / 0.300 / 0.290 / 0.252 |
| skeleton, mm/mm2 (not fitted) | 12.0 (2.2) | 13.3 / 18.4 / 18.2 / 14.4 | 13.4 / 18.0 / 17.6 / 14.0 | 14.0 / 19.1 / 18.7 / 14.7 |

**plex_3mm, deep slab.** Real: AROMA graded Good (109). Round 1 "units", median of the eyes 6001 to 6004 (the probes: eye 6001).

| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches | PROBE: vl, 3/4 deep | PROBE: vlb, 3/4 deep |
|---|---|---|---|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.260 (0.034) | 0.223 | 0.223 | 0.256 | 0.221 | 0.257 | 0.217 | - | - |
| rater's closed share (enlarged twice, 0.4 W) | 0.001 (0.001) | 0.011 | 0.011 | 0.025 | 0.006 | 0.025 | 0.005 | 0.017 | 0.003 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.044 (0.039) | 0.450 | 0.450 | 0.373 | 0.199 | 0.380 | 0.175 | - | - |
| free ends per mm at the cut that leaves 15 mm/mm2 | 17.0 (1.8) | 7.7 | 7.7 | 7.8 | 9.5 | 7.8 | 9.4 | - | - |
| tracer: free ends per mm | 16.1 (3.1) | 8.4 | 8.4 | 6.7 | 13.2 | 6.7 | 12.2 | 6.8 | 12.2 |
| beading (SD over mean along the lines) | 0.327 (0.020) | 0.292 | 0.292 | 0.270 | 0.308 | 0.270 | 0.314 | 0.271 | 0.310 |
| floor level in the ring (W of the deep slab) | 0.052 (0.013) | 0.025 | 0.025 | 0.053 | 0.052 | 0.053 | 0.052 | 0.052 | 0.050 |
| grain of the floor in the ring (W) | 0.020 (0.011) | 0.000 | 0.000 | 0.024 | 0.023 | 0.024 | 0.023 | 0.023 | 0.023 |
| 99th percentile W (grey) | 125 (11) | 144 | 144 | 125 | 128 | 125 | 128 | 127 | 131 |
| capillary ridges over V | 0.382 (0.032) | 0.416 | 0.416 | 0.384 | 0.400 | 0.379 | 0.398 | 0.373 | 0.389 |
| grey beside a ridge over V | 0.037 (0.007) | 0.024 | 0.024 | 0.037 | 0.035 | 0.036 | 0.035 | 0.035 | 0.034 |
| width of capillary ridges (um) | 21.3 (0.6) | 17.1 | 17.1 | 17.5 | 18.0 | 17.5 | 18.0 | 17.8 | 18.1 |
| copy of wide superficial vessels | -0.018 (0.024) | -0.060 | -0.060 | -0.066 | -0.025 | -0.030 | -0.028 | -0.055 | -0.050 |
| grey on wide superficial vessels | 27.5 (4.9) | 15.4 | 15.4 | 17.9 | 22.4 | 20.2 | 22.4 | 16.8 | 17.6 |
| correlation with the superficial slab | -0.017 (0.008) | 0.013 | 0.013 | 0.018 | 0.017 | 0.019 | 0.018 | 0.018 | 0.018 |
| median grey over V (not fitted) | 0.093 (0.019) | 0.045 | 0.045 | 0.065 | 0.064 | 0.064 | 0.064 | 0.063 | 0.062 |
| skeleton, mm/mm2 (not fitted) | 2.9 (1.1) | 5.3 | 5.3 | 4.2 | 3.8 | 4.0 | 4.0 | 3.6 | 3.5 |

Eye 6001 of each design of round 2, plex_3mm, deep: all / vl / vlb / PROBE (vl with the switches).

| quantity | real (SD) | lobules | sprouts | fitted |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 of line (W) | 0.260 (0.034) | 0.341 / 0.374 / 0.324 / 0.374 | 0.323 / 0.354 / 0.303 / 0.354 | 0.339 / 0.376 / 0.352 / 0.376 |
| rater's closed share (enlarged twice, 0.4 W) | 0.001 (0.001) | 0.055 / 0.130 / 0.008 / 0.121 | 0.007 / 0.023 / 0.003 / 0.023 | 0.017 / 0.062 / 0.012 / 0.062 |
| closed share at the cut that leaves 15 mm/mm2, computed at the cut | 0.044 (0.039) | 0.259 / 0.201 / 0.039 / 0.201 | 0.157 / 0.119 / 0.040 / 0.088 | 0.138 / 0.086 / 0.057 / 0.092 |
| free ends per mm at the cut that leaves 15 mm/mm2 | 17.0 (1.8) | 14.7 / 15.0 / 15.0 / 15.0 | 18.5 / 18.3 / 17.7 / 18.4 | 19.1 / 19.5 / 18.4 / 19.5 |
| tracer: free ends per mm | 16.1 (3.1) | 5.0 / 3.8 / 8.5 / 3.7 | 8.3 / 6.1 / 13.0 / 6.2 | 7.3 / 4.9 / 8.3 / 5.0 |
| beading (SD over mean along the lines) | 0.327 (0.020) | 0.279 / 0.255 / 0.286 / 0.254 | 0.285 / 0.262 / 0.290 / 0.260 | 0.281 / 0.250 / 0.271 / 0.248 |
| floor level in the ring (W of the deep slab) | 0.052 (0.013) | 0.026 / 0.052 / 0.049 / 0.052 | 0.030 / 0.055 / 0.052 / 0.055 | 0.033 / 0.056 / 0.052 / 0.056 |
| grain of the floor in the ring (W) | 0.020 (0.011) | 0.000 / 0.024 / 0.023 / 0.024 | 0.000 / 0.023 / 0.023 / 0.023 | 0.000 / 0.022 / 0.021 / 0.022 |
| 99th percentile W (grey) | 125 (11) | 144 / 125 / 130 / 125 | 145 / 127 / 131 / 127 | 155 / 134 / 138 / 134 |
| capillary ridges over V | 0.382 (0.032) | 0.416 / 0.395 / 0.414 / 0.382 | 0.406 / 0.376 / 0.386 / 0.368 | 0.425 / 0.389 / 0.408 / 0.376 |
| grey beside a ridge over V | 0.037 (0.007) | 0.023 / 0.035 / 0.033 / 0.033 | 0.025 / 0.035 / 0.036 / 0.035 | 0.023 / 0.033 / 0.034 / 0.031 |
| width of capillary ridges (um) | 21.3 (0.6) | 16.8 / 17.4 / 17.9 / 17.4 | 16.7 / 17.4 / 17.9 / 17.4 | 16.6 / 17.3 / 17.9 / 17.3 |
| copy of wide superficial vessels | -0.018 (0.024) | -0.140 / -0.125 / -0.084 / -0.093 | -0.112 / -0.070 / -0.092 / -0.081 | -0.140 / -0.135 / -0.139 / -0.127 |
| grey on wide superficial vessels | 27.5 (4.9) | 9.2 / 13.5 / 15.9 / 15.5 | 12.1 / 20.3 / 16.3 / 18.1 | 11.2 / 12.2 / 11.6 / 12.2 |
| correlation with the superficial slab | -0.017 (0.008) | -0.001 / 0.018 / 0.021 / 0.023 | 0.008 / 0.028 / 0.028 / 0.031 | 0.013 / 0.039 / 0.041 / 0.036 |
| median grey over V (not fitted) | 0.093 (0.019) | 0.043 / 0.071 / 0.065 / 0.068 | 0.050 / 0.075 / 0.069 / 0.073 | 0.065 / 0.084 / 0.077 / 0.081 |
| skeleton, mm/mm2 (not fitted) | 2.9 (1.1) | 6.0 / 5.4 / 5.3 / 4.8 | 6.0 / 4.5 / 4.3 / 4.1 | 7.5 / 6.0 / 6.1 / 5.3 |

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

Each quantity by itself; "units": the median of the four eyes 6001 to 6004; SD: between real pictures.

1. **At a fixed share of white the new forms no longer open a network as delivered.** Superficial slab,
   units, real / version 1 `all` / `vl` / the probe (`vl` with `drawn_cut_um=15, nerve_fibre_bed=False`). Cut that leaves 15 mm/mm2 of line
   (target 1): AngioVue 0.326 / 0.388 / 0.402 / 0.359; Triton 0.341 / 0.378 / 0.379 / 0.344; PLEX Elite 0.302 /
   0.293 / 0.350 / 0.317. Rater's closed share (target 2; a switch at 0.4 W, not a measure to judge a network
   by): 0.008 / 0.369 / 0.297 / 0.072; 0.018 / 0.284 / 0.170 / 0.036; 0.002 / 0.049 / 0.139 / 0.034. Under the
   experiment's start values the same AngioVue eye (6001) read 0.368 and 0.187 where it now reads 0.417 and
   0.397: **the open look of the start values was in part a capillary that was too dim**, as the verifier
   warned. **At equal length of line the instrument does act**: free ends per mm at the cut that leaves 15
   mm/mm2 are 19.9 against 20.0 real on the AngioVue (version 1: 16.7) and 24.5 against 24.7 on the Triton
   (16.5), on the network as delivered; the closed share at that cut falls from 0.40 to 0.31 and from 0.38
   to 0.27 and stays 4 and 1.7 times the real one. The rest is the surplus that the probe takes out, and the
   eyes of the designs of round 2 hold more of it than the units (cut 0.39 to 0.43 on the AngioVue even on
   the probe). That is the networks' and is not to be mended here.
2. **The closed share at the cut that leaves 15 mm/mm2** (computed at the cut) is two to three times the
   real one on the AngioVue and on PLEX Elite even on the probe with trains (0.154 against 0.076; 0.176
   against 0.070); on the Triton it is met on the probe (0.117 and 0.112 against 0.157, SD 0.047) and not
   without (0.265).
3. **The tracer's free ends**: AngioVue 5.1 per mm as delivered, 6.9 on the probe, 8.6 on the probe with
   trains, against 10.1 (SD 4.3): the lines are still too whole. Triton 8.2 / 10.8 / 12.5 against 10.4 (met
   from the probe on; with trains a little past). PLEX Elite 8.7 / 10.4 / 11.6 against 13.8, where version
   1 had 13.0.
4. **A real capillary beads more against the grain of a real plateau than the model's** (section 2.3). After
   the fit the grain of wide vessels is 1 to 1.6 SD too high on the AngioVue and the Triton (0.108 to 0.117
   against 0.099; 0.073 to 0.079 against 0.062) while the beading along the lines is still 1 to 2.5 SD too low
   on networks as delivered (0.170 against 0.197; 0.168 against 0.181; 0.187 against 0.204) and near or met
   only on the probe. A miss of the form of the look, or of what a real capillary adds;
   trains add 0.002 to 0.009. The experiment on a raw complex volume (`octa/rawlaw/`, checked at 19:05; the
   coordinator's notes of 17:44 to 19:05 in this folder) names causes that this renderer does not hold: the
   estimator sets the CV before the number of repeats does (three pairs of four repeats are worth 2.1),
   a look of a split-spectrum device is correlated over about 19 um of depth, which lowers the gain of a
   plateau, and the limit of looks is no limit of the light. By its check the CV, the limit of looks, the
   overlap constant and that correlation have to be fitted together, on en face pictures; here two of the
   four were (and for PLEX Elite the pairs).
5. **The floor stands too high on a network as delivered**: floor level in the ring 0.184 W against 0.141 on
   the AngioVue (0.158 on the probe), 0.210 against 0.178 on the Triton (0.193), 0.082 against 0.072 on
   PLEX Elite (0.066); grey beside a ridge 0.185 V against 0.135, 0.203 against 0.159, 0.094 against 0.073. The
   grain of the floor is the real one (0.045 against 0.042; 0.056 to 0.062 against 0.055; 0.022 to 0.030
   against 0.021). How much of the real grain is noise and how much is dim line is not decided (section 4).
6. **The ring at the AngioVue pit's edge** is as dark as in version 1 (0.032 V against 0.051).
7. **The plateau and the white on the AngioVue**: V 188 to 192 against 197 (SD 4) and W 197 to 198 against 210
   (SD 8) on these eyes, although the white puts V at 196 on the fit eyes; W over V is low on every device
   under the new forms (PLEX Elite W 196 to 199 against 215, SD 14).
8. **The overlap constant of the AngioVue (0.14) is the least certain number of this update.** It makes
   superficial ridges as bright and as wide as real ones on the probe, and deep ridges 1.3
   um too wide (section 5.4). The judge's median ridge answers weakly to it; the fit is conditional on the
   probe; nobody has checked it. The coordinator's reading (18:16): its fall from 0.32 "is probably I1 being
   paid back", a capillary with 1.3 looks made bright again by another route. Section 2.5 holds the test
   of the other route (version 1's looks with the law of I2 at the published constant).
9. **The deep slab**: section 5.4. Near on the Triton with trains; far on the AngioVue; the slabs do not
   correlate as real ones do on either.
10. **PLEX Elite gains nothing in the superficial slab.** Version 1's `all` on the network as delivered is
    nearer to the real pictures in the cut (0.293 against 0.302), the free ends (13.0 against 13.8) and the
    amount of line than `vl` with or without switches; `vl` on the probe is nearer in the closed share
    at the cut (0.233 against 0.342; real 0.070), the beading along the lines and along the ridges, and
    the width of the ridges (21.1 um against 20.6; real 22.4). The deep slab of PLEX Elite does gain (section 5). The
    one variate behind its look rests on weak evidence.
11. **Specks** in the ring are 1.5 times the real number on the probe (not a target).
12. **Labels**: `visible_superficial` of the Triton keeps 0.58 of the centre lines under `vl` (0.92 under `all`),
    because its fitted floor is as high and as grainy as the real one. Whether a grader would draw the lines
    that the rule drops is not known; the second label that the verifier names (`shown_<slab>`) is not built.
13. **Not held against a real picture by anyone**: the numbers of the trains; the limit of 8 looks (40 um of
    blood); the three pairs of the Triton. **Not checked by anyone but me**: every fit of this update.
14. **One acquisition per network.** The spread between noise seeds was not measured in this update; a
    difference of a few hundredths between two columns of one row may be that spread.
15. `course_rule` is built and tested on one network (lobules 6001) and was not measured.

## 9. What a caller has to change

- **A caller of version 1 changes nothing.** The module is at the same place and has the same calls; `all`, `loss`,
  weighted forms and the mode `experiment` give the same arrays. What they may notice: the record of a picture
  has one more key (`switches`, with every switch at its default); `Device`, `Scene` and `Network` have new
  fields, all with defaults; `_occupancy` still returns six values (its last, a dict, has two more keys) and
  `_signals` two more optional arguments; a scene holds one more looks array and, where the new forms have
  their own overlap constant, one more signal stack per form and volume (about 15 to 30 MB for the looks and 30 to 60 MB for the signals at 3 mm). Whoever recorded
  the hash of the renderer (the round 2 training sets did) records a new one; version 1 itself stays at
  `octa/round3/render_v1/`.
- **To judge under the new instrument**: `R.render(scene, seed, "vl")`, or `--forms vl` on the command line and
  in `render_design.py`. For `vlb` the scene has to be built with `trains=True` (or `--forms vlb`); the scene then holds 0.4 GB more and an acquisition costs more (section 2.4).
- **The switches** are arguments of `R.build_scene` (or `R.apply_switches`) and flags of the command line;
  file names of a switched network carry them after the name (`~no_nfl+drawnlt15`), so pictures of the same
  network with and without switches do not overwrite each other. Weights passed with switches are given for
  the rows of the network as delivered.
- **Anyone who passes `dev=` to `render`, or reads numbers of the device, for a new form** starts from
  `R.form_device(device, "vl")`: its CV, pairs, overlap constant, floor, gains and white are not those of
  `R.device(name)`. `render` refuses a `dev` whose core (grid, slabs, overlap constant, CV, pairs, limit of
  looks) is not that of the form.
- **`R.plateau_gain`**: for a device of the new forms give it the device, `R.plateau_gain(R.form_device(dev,
  "vl"))`. The call with two numbers is the log-normal gain of version 1 and would be off by 2 to 4 %.
- **Labels**: `visible_<slab>` and `traced_superficial` of a new form keep fewer centre lines than those of
  `all` (superficial slab, median of seven networks: AngioVue 0.89 against 0.93, Triton 0.58 against 0.92 and 0.51 with trains, PLEX Elite 0.79 either way; deep slab 0.87, 0.87 and 0.95 either way). A method trained on `visible_*` of both forms is trained on two different label rules.
- **The numbers of the new forms were fitted on the probe, a slab that holds about what a real one holds.** A judge who renders a
  network as delivered under `vl` sees the network's surplus as a closed, bright bed (section 6); that is a
  finding about the network and must not be mended in the instrument.
- **Who used the continuity colleague's patched copy** (`continuity/model/code/render_vl/octa_render.py`): its form
  `all` is this module's `vl` on a scene built with `dataclasses.replace(R.DEVICES[name], vl={"speckle_cv": 0.60,
  "speckle_pairs": 1})` (Triton, PLEX Elite: 0.35 and 3), pixel for pixel. The pictures and measures of this
  update made under those start values with the floor fitted to them are kept
  (`update/renders_start_values/`, `update/out/measured__DEVICE_start_values.jsonl`), and so is the module as it
  stood then (`update/work/octa_render_start_values_1827879d.py`, loadable by its path).

## 10. Checks of trust, cost, files

**Tests, all on the final module** (`update/octa_render.py`, md5 07f75f0f16641738ce0800e6f97aa77b, sha256
475243b0...d2e4; the same file is `octa_render.py` of this folder):
- Version 1's forms against the snapshot of version 1 (`update/test_update.py`, `update/out/test_update.json`):
  60 comparisons on nine cases, 0 differences, with 40 to 48 label arrays in each; `update/test_update.py` on the final module, 20:52 to 21:24. Compared per case: the three pictures, the linear arrays, the noise-free and the expected
  signal, the thresholds and every label array, for `all` and `loss` (mode experiment: `all` and `flow`) on two
  seeds, with `vl` rendered between the old forms; once with floor, tails, removal and speckle switched off
  and once with other floor numbers through `dev=`.
- `vl` at the experiment's start values against the continuity colleague's patched copy: in six cases (units 9001 on three devices; fitted, lobules and sprouts 6001 on one each) 0 pixels of the three slabs differ, the linear arrays are equal and the plateau gains are the same, 1.959925 and 1.536301.
- Version 1's own tests (`test_render.py`, run unchanged by `update/run_v1_tests.py`): 98 of 98 pass on the new
  module (`update/out/test_render_v1_on_v2.json`).
- Tests of what is new (`update/test_v2.py`, `update/out/test_v2.json`): 65 of 65: the looks by height, the law
  and its gains, the forms on three devices, the forms' own overlap constant (`all` and `loss` do not see it),
  the plateau gain of a device, trains (with no lumen in single file an acquisition is the scene's own;
  the wide vessel stays; a second seed has other trains), exports, the switches (what is left out, the
  record, refusals), file names, the networks of lobules, sprouts and fitted with and without switches
  (labels within 0.2 px).
- The switch `course_rule` (`update/test_course_rule.py`, on the module where it is delivered): 4 of 4 checks pass at 21:38 (T6@20 on lobules 6001 moves 6,534 nodes of drawn pieces by at most 19.5 um, rms 7.7 um, and keeps the rows of both tables; with a cut the rule is applied first; another rule is refused; the moved network renders and its record names the rule). A fault
  of mine found at 21:26: `test_v2.py` loads the module from `update/`, where the path to the interpreter of
  the thin-twigs experiment does not resolve, and it then skipped its two checks of the course rule without
  a word; the 65 checks above do not hold them.
- **The experiments' tables on round 1 networks in the mode `experiment`** (`update/run_v1_experiments.py` runs
  version 1's `reproduce_experiments.py` on the new module): units, mesh and growth 2001 on the three devices:
  0 of 554,496, 614,400 and 540,000 pixels differ from the stored pictures of E3 and E6 in all nine cases,
  and no number of the nine entries differs from version 1's file
  (`update/out/reproduce_experiments_against_v1.json`).

**Registration of labels.** Under `vl`, `vlb` and `vl` on the probe the labels sit within 0.10 px of their
pictures (largest offset of seven labels on seven networks a device: AngioVue 0.094 to 0.099, Triton 0.098 to
0.100, PLEX Elite 0.083 to 0.086; under `all` 0.087, 0.094, 0.083). `update/out/cost__DEVICE.jsonl`.

**Cost.** Section 2.4. In processor time one acquisition of `vl` costs 2.2 to 2.7 times one of `all`, one of `vlb` 1.8 to 2.7 times one of `vl`; the scene of the largest network takes 41 to 52 s of processor time and 0.9 GB, 1.3 GB with trains. The largest process of the update took 1.35 GB (the pixel comparison, which holds the scenes of two modules).

**Files.** This folder holds 123 MB: `units_ref/` 38 MB (version 1's fit networks), `sheets/` 16 MB (version 1's
six sheets and the update's nine), `update/` 68 MB (the 8-bit pictures behind tables and sheets 48 MB, fits,
measures and tables 17 MB, the module and numbers as they stood under the start values 3.5 MB), the rest
scripts, version 1's results and notes. Three sheets with ROSE-1 pictures lie under
`octa/restricted/_sheets/round2_judging/` (2.1 MB) and nowhere else. No network was copied; nothing was written
outside `octa/round2/judging/render/` and that restricted folder. The disk has 12 GB free.
