# The renderer brought up to date (version 2): what changed, on what evidence, what a caller has to change, what is still missed

3 December 2026, 15:04 to @END@ UTC. Written by the agent that made the update (an AI model). Everything named
here is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/render/`;
the running log is `LOG.md` (from "The update of the afternoon" on), the scripts and results are in `update/`.
Every judgement of a picture "by eye" in this file is that of an AI vision model, which is weak evidence; no
clinician, trained grader or blind panel has seen any of it.

## 1. In brief

- **Version 1 is still in version 2.** The forms `all` and `loss`, weighted forms and the mode `experiment` give
  the pictures, linear arrays, thresholds and labels of version 1 element for element (60 comparisons on nine
  cases; @FINALCOMPARE@), version 1's own @V1TESTS@ checks hold on the new module, and the tables of E3 and E6
  made again are version 1's to the last digit (@EXPERIMENTS@). A caller of version 1 changes nothing and gets
  what they got; the record of a picture has one more key (`switches`).
- **New forms.** `vl`: a lumen has one look per 5 um of its height and at least one (I1), one look is the mean of
  P Weibull variates at the CV of the decorrelation estimate (I2), every capillary, no loss. `vlb`: the same
  with red cells in single file as trains (I3); an acquisition costs @VLBCOST@ times one of `vl`, so it is
  built and kept. The numbers of look and trains are the start values of the continuity experiment, **not
  verified yet** (section 7).
- **Network switches**, the same for every design, in the record of every picture: `drawn_cut_um` (None, 12,
  15, 20), `nerve_fibre_bed` (True, False), `course_rule` (None, "T6@20").
- **Fitted again under the new forms**, on round 1 "units" with the drawn vessels under 15 um and the nerve
  fibre bed left out, development pictures only: the white, the floor of the superficial slab in the ring
  between the capillaries, and floor, residue and gain of the deep slab. Two things came out otherwise than
  the task assumed: target 1 cannot set a white (its cuts are shares of the picture's own 99th percentile),
  and the Giarratano regions are not a brighter display of ROSE-1 (section 3). One number was added that the
  final specification does not have: the scale of the static noise grows with the tissue of the zone
  (`Noise.scale_per_um`; section 4).
- **What a judge of designs has to know.** The numbers of the new forms are right for a slab that holds what a
  real one holds. A network as delivered is fuller, and under `vl` it shows it: its floor between the
  capillaries is @FLOORAD@ W on the AngioVue where real pictures have 0.141. And `visible_*` keeps fewer centre
  lines under the new forms (@VISIBLE@).
- **Still missed**: section 8. In one line: capillaries are a tenth to a sixth too dim against wide vessels
  once they have one look; the deep slab is nearer but not there; PLEX Elite's look is too grainy; the two
  slabs do not correlate as real ones do.

## 2. The forms `vl` and `vlb` (task a: I1, I2, I3)

**What was built.** `update/build_module.py` makes the module from the snapshot of version 1 by 39 replacements
(`update/octa_render_v2.patch`). The scene paints a second looks array by the rule of I1 beside the first and
keeps both; `vl` is rendered by its own projection (`_project_new`: the looks an A-scan sees by I1, the law of
I2 as its quantile at N(z)^(1/n), the same normals and streams as version 1) with the device of the new forms
(`R.form_device(device, "vl")`: P and CV, and the floor, deep slab and display fitted under them). For `vlb` a
scene built with `trains=True` keeps every lumen under 12 um as painted entries; an acquisition draws a train
per vessel and volume, moves it between the repeats and evaluates c / (B (1 - o) + c) per pair of repeats at
the four fine pixels round every A-scan centre (`_train_setup`, `_train_signals`). `vl:NAME` is the new
instrument on a weighted form of the scene.

**The colleague's patch, read against section 7 and not taken on trust.** It is I1 and I2 as section 7 writes
them, but it replaces: the looks of every scene and the CV of every device change, so `all` and `loss` of a
patched module are other pictures (the verifier found the same from his side: six of version 1's 73 quick
checks fail on it, among them a silent one: `plateau_gain` without its new third argument gives the wrong law).
The changes were therefore built as new forms beside the old ones.

**Held against the reference.**
- `vl` with the floor and display of version 1 is the form `all` of the colleague's patched copy pixel for
  pixel (0 of all pixels of three slabs differ; six cases: units 9001 on three devices, fitted, lobules and
  sprouts 6001 on one each). His patched copy against `chainm.py` on the same networks and seed is his
  measurement (`continuity/model/out/port_table.md`: every measure within the spread of one acquisition); I
  did not run `chainm.py` myself.
- Gains of the law: largest of 8 looks 1.960 (0.60, one pair) and 1.536 (0.35, three pairs); 1.3 looks 1.125 and
  1.076: the reference's numbers. Looks of a lumen by its height: 1.30 for 6.5 um wherever it lies in the cells,
  2.4 for 12 um, 4.0 for 20 um, 7.0 for 35 um.
- Trains, against the reference's one number: a lone capillary of 6.5 um keeps 0.940 (AngioVue) and 0.947
  (Triton) of its mean (24 capillaries; the reference's one capillary 0.925), its CV along the length rises by
  a train term of 0.18 (reference 0.185). With every weight at nought the train code gives the scene's own
  signals to 2e-7. The vessels of the trains are found from the graph (every lumen under 12 um, chained
  through nodes where two pieces meet), not from the designs' roles as in the reference: a drawn piece of 10
  to 12 um carries a weak train here and none there.

**Cost of `vlb`** (`update/cost_update.py`, fitted 6001, the largest network): @COSTLINE@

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
comes out one per cent lower (@WHITE_G@ against @WHITE_A@ V), inside the spread between regions. What makes
Giarratano's regions fuller in the middle (more capillary in the slab, another slab, or a tone curve) is not
decided here; a white is not it.

## 4. The floor between the capillaries (I4)

**Fitted where the task said**: round 1 "units", eyes 9001 to 9004, with `drawn_cut_um=15,
nerve_fibre_bed=False`, form `vl`; real: the continuity colleague's target 8 in the ring of 0.5 to 1.4 mm
(level, grain, black share; his real values came out again to the digit when I ran his code on the same
pictures) and two statistics of mine of the same residual that do not sit on whole grey levels
(`update/real_floor_extra.py`; his grain is a robust SD of whole grey levels and takes two values on the
AngioVue's lattice), the ring at the pit's edge, the black of the picture; the pit holds the numbers that are
not moved. `update/fit_vl.py`, `update/out/fit_vl_DEVICE.json`.

**The family of noise of the specification cannot do it.** In 3.9 a zone has one scale, and the picture shows
the largest of K values; more tissue means more K, which raises the level and leaves the grain where it is,
and the scale is pinned by the pit. Best of the family against real, AngioVue: floor level 0.082 against 0.141
W, mean |residual| 0.024 against 0.0455 W. The same growth is in a statistic that version 1 already missed and
that holds no vessel: in real AngioVue pictures the SD in the ring at the pit's edge is 1.8 times that of the
pit's core. The new forms therefore use **one number per zone that the specification does not have**,
`scale_per_um`: scale x (1 + scale_per_um x thickness of the zone). With 0 the module has the family of 3.9.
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
them; median of the four) and of eye 6001 of lobules, sprouts and fitted. "before": the forms of version 1;
"switches": `drawn_cut_um=15, nerve_fibre_bed=False`. Full tables: `update/out/table_update_DEVICE.md`.
@TABLES@

## 7. On what evidence, and what of it is verified

@EVIDENCE@

## 8. What is still missed

@MISSED@

## 9. What a caller has to change

@CALLER@

## 10. Checks of trust, cost, files

@TRUST@
