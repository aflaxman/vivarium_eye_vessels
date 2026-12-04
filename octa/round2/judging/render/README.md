# The renderer of round 2: one glass for every capillary-bed design (version 2)

`octa_render.py` takes a network in the exchange format and a device and gives the superficial slab, the deep
slab and the slab of both as the device would show them, with labels on the picture's grid. It knows nothing
about which design a network comes from.

**Version 2 (3 December, afternoon and evening) adds forms and switches and changes nothing of what version 1
gave.** The forms `all` and `loss`, weighted forms and the mode `experiment` are the pictures of version 1,
pixel for pixel (`update/test_update.py`: nine cases, 60 comparisons, 0 differences; the tables of E3 and E6 made again: nine cases on round 1 networks, 0 pixels and 0 numbers differ).
New: the forms `vl` and `vlb` (the instrument of the continuity experiment), three network switches, a display
per export. What changed, on what evidence, and what is still missed: `update.md`. Every run and what came
out: `LOG.md` (version 1 up to 12:14; the update from 15:04 on).

All paths below are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/render/`.
Version 1 as it was delivered stays at `octa/round3/render_v1/` (sha256 of its `octa_render.py` 07332c43...0b51,
the one the round 2 training sets recorded).

## Run it

Python as everywhere in this project (one thread, no window):

```
export MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=/opt/vev/bin/python
```

The module needs numpy, scipy, pandas (with pyarrow), Pillow, scikit-image and matplotlib (all in `/opt/vev`);
it is one file and does not need the engine or the kit on the path. Only the switch `course_rule` calls the
thin-twigs experiment's interpreter (`octa/twigs/run.sh`) and needs `course_rule_driver.py` beside the module.

### One network, one device

```
$PY -B octa_render.py PREFIX DEVICE OUT_DIR [--seed 1] [--forms all,loss] [--name NAME] [--no-labels]
                      [--drawn-cut-um 15] [--no-nerve-fibre-bed] [--course-rule T6@20] [--export NAME]
```

- `PREFIX`: the prefix of `PREFIX_nodes.parquet`, `PREFIX_segments.parquet`, `PREFIX.json` and
  `PREFIX_layers.npz`, e.g. `.../round2/lobules/networks/6001_fovea3mm`,
  `.../round2/sprouts/networks/eye6001_3mm_fovea` or `.../round2/fitted/networks/6001_fovea3mm`.
- `DEVICE`: `angiovue_3mm` (304 px, 9.87 um), `triton_3mm` (320 px, 9.375 um) or `plex_3mm` (300 px, 10 um).
- `--forms`: any of `all`, `loss`, `vl`, `vlb` (see "The forms"); the default is version 1's, `all,loss`.
- `--seed`: the noise seed. The same network, switches, device, form, export and seed give the same pictures.
- the three switches and `--export`: see below; without them the network is rendered as delivered.

It writes, for each form, `NAME__DEVICE__FORM__sSEED__superficial.png`, `...__deep.png`, `...__all.png`
(8-bit grey; row 0 superior, column 0 at the smallest x), `...__labels.npz` and `...__record.json`. With
switches the name carries them (`NAME~no_nfl+drawnlt15__DEVICE__vl__s1__...`), another export than the device's
default follows the form (`vl-giarratano`). The record of every picture, of every form, has `switches`; the
record of a new form also `instrument` (looks, law, pairs, CV, overlap constant, limit of looks, trains, export).

### Every 3 mm network of a design

```
$PY -B render_design.py DESIGN_FOLDER OUT_DIR [--devices angiovue_3mm,triton_3mm,plex_3mm] [--seeds 1] [--eyes 6001,6002]
                        [--no-labels] [--forms all,loss] [--drawn-cut-um 15] [--no-nerve-fibre-bed] [--course-rule T6@20] [--export NAME]
```

As in version 1 (every prefix under `networks/` with a 3 mm field at the fovea; `OUT_DIR/renders.json`; a render
whose record exists is skipped), with the forms and switches of version 2.

### From Python

```python
import sys; sys.path.insert(0, ".../round2/judging/render")
import octa_render as R

net = R.load_network(PREFIX)                    # reads and checks the four files
scene = R.build_scene(net, "triton_3mm")        # geometry, once per network and device: 41 to 52 s of processor time and 0.9 GB for the largest network (fitted 6001); 1.3 GB with trains
full = R.render(scene, seed=1, form="all")      # version 1: every capillary
lost = R.render(scene, seed=1, form="loss")     # version 1: after the stand-in loss
new = R.render(scene, seed=1, form="vl")        # version 2: looks by height, the estimate's law of a look, no loss
new.images["superficial"], new.images["deep"], new.images["all"]         # uint8 pictures
new.linear[...]                                 # float32, in units of V (plateau of a wide vessel), before the white
lab = R.labels(scene, new)                      # labels of that form, on the picture's grid
R.save(new, OUT_DIR, "eye6001", lab)            # the files of the command line

scene = R.build_scene(net, "triton_3mm", trains=True)                    # trains: only `vlb` needs them
beads = R.render(scene, seed=1, form="vlb")     # vl with red cells in single file as trains

net2 = R.apply_switches(net, drawn_cut_um=15, nerve_fibre_bed=False)     # a copy; `net` is not changed
scene2 = R.build_scene(net2, "triton_3mm")      # or: R.build_scene(net, "triton_3mm", drawn_cut_um=15, nerve_fibre_bed=False)
R.render(scene2, 1, "vl").record["switches"]    # {'drawn_cut_um': 15.0, 'nerve_fibre_bed': False, 'course_rule': None, 'drawn': 'no_nfl+drawnlt15', 'left_out': {...}}

R.render(R.build_scene(net, "angiovue_3mm"), 1, "vl", export="giarratano")   # the display of another export
R.forms_of(scene)                               # ['all', 'loss', 'vl', 'vlb']
vd = R.form_device(R.device("angiovue_3mm"), "vl")   # the device with the numbers of the new forms
R.plateau_gain(vd)                              # its unit V; for a device of the new forms always this call
```

Switches of `render` as before: `floor=False`, `tails=False`, `removal=False`, `speckle=False`;
`dev=` renders with other numbers of floor and display (for a new form start from `R.form_device(device, "vl")`).
`R.plateau_gain(cv, cells)` with two numbers is the gain of log-normal looks, as in version 1, and is wrong for
a device of the new forms: give it the device.

## The forms

| Form | Scene | What |
|---|---|---|
| `all` | any | version 1: every capillary at full signal; the chain of the final specification (3.2 to 3.11) |
| `loss` | judging | version 1: after the stand-in loss (`Device.loss_rule`, `Device.loss_number`) |
| a name of `weights={...}` | judging | version 1: any weight per segment as a form of its own |
| `all`, `flow` in mode `experiment` | `mode="experiment"` | version 1: the chain of E3 and E6, to the letter |
| `vl` | judging | **new**: every capillary (no loss); a lumen has one look per 5 um of its height and at least one (I1: a capillary 1.3 looks, not 2.3); one look is the mean of P Weibull variates at the CV of the decorrelation estimate (I2); an overlap constant, floor, deep slab and display of its own (`Device.vl`) |
| `vlb` | judging, `trains=True` | **new**: `vl` with red cells in single file (I3): every lumen under 12 um carries a train (gamma spacings of 20 +- 8 um, cells 9 um long) that is new in every volume and moves by 1.3 mm/s between the repeats of a B-scan; a pair of repeats sees the mean of its two times |
| `vl:NAME` | judging | **new**: the instrument of `vl` on the weighted form NAME of the scene (for whoever plugs in weights) |

I1, I2, I3: `octa/continuity/model/model_answer.md`, section 7; reference code `continuity/model/code/chainm.py`.
The experiment was verified while this update was made (`octa/continuity/verify/verify_answer.md`, 16:37 UTC):
I1 and I2 "can be applied to the AngioVue and Triton presets as start values of a fit", not to PLEX Elite as
they stood; the CV of a look is a fitted number on every device, and the overlap constant becomes one,
because a capillary with one look is dimmer against the plateau than the published constant was checked for.
Both were then fitted together here, and with them the number of variates behind a look where the start
value has no derivation (`update/fit_core.py`). **What is still a start value that nobody verified**: the
numbers of the trains (I3; the verifier read them against the reference code and measured what they add, he
did not check them against a real picture) and the limit of 8 looks, which under I1 is 40 um of blood and
not 35 um (kept because the reference has it; a vessel of 35 to 40 um lets one look through).

**Which count of looks is right is open.** An experiment on a raw complex volume and its check (`octa/rawlaw/`;
the coordinator's notes of 17:44 to 19:05 in this folder) confirm the law of a look as a Weibull variate and
leave open whether a lumen has the looks of I1 or of version 1. The overlap constants below are what a
capillary with the looks of I1 needs to be as bright as a real one; the AngioVue's fall from 0.32 to 0.14 "is
probably I1 being paid back" (the coordinator, 18:16) and is not to be read as a constant of the instrument.
The other candidate, a form "v" with version 1's looks and the law of I2 at the published constant, was
measured beside `vl` (`update.md`, section 2.5; `update/test_v_form.py`) and is **not** a form of this module.

| | `angiovue_3mm` | `triton_3mm` | `plex_3mm` | set on |
|---|---|---|---|---|
| variates behind a look (P) | 1 | 3 | 1 | start values 1, 3, 3; fitted with the CV and the constant: the Triton keeps 3 for want of a difference (least cost 2.8 against 2.7 with one), PLEX Elite has 1 (least cost 1.5 against 4.2 with three; weak evidence) |
| CV of a look | 0.60 (start 0.60; version 1: 0.45 log-normal) | 0.41 (0.35; 0.30) | 0.30 (0.35; 0.30) | with the overlap constant: grain of wide vessels, beading of capillary ridges, capillary ridges over V (the judge's statistics, superficial slab) |
| overlap constant of the new forms | 0.14 (version 1, published: 0.32) | 0.40 (0.50) | 0.44 (0.55) | the same three statistics |
| B-scans per place and volume (trains) | 2 | 4 | 4 | the instruments' own |
| white (V at grey 255) | 1.243 (version 1: 1.243) | per picture, as version 1 | 0.8893 (0.8546) | the plateau of wide vessels (the judge's V) at its real grey level |
| inner noise | cells per um 0.03, scale per um 0.016 (version 1: 0.07; none) | cells per um 0.07, scale per um 0.008 (0.1; none) | offset 0.15 V, local background 0.5 (0.184; 0.5825) | floor level, grain, black share in the ring between the capillaries (the continuity target 8) and two unquantised statistics of the grain; ring at the pit's edge; the pit held |
| outer noise | as version 1 | cells per um 0, scale per um 0.008 (0.4; none) | as version 1 | the same statistics of the deep slab |
| residue of tails | 0.26 (0.48) | 0.55 (0.48) | 0.18 (0.26) | copy of wide superficial vessels in the deep slab, grey on them |
| gain of the deep slab; of the slab of both | 1.211; 0.967 (1.25; 1.05) | 1.288; 1.05 as version 1 (no real slab of both) (1.25; 1.05) | 0.873; 1.0 (1.0; 1.0) | deep (both) capillary ridges over V |

All fitted on round 1 "units" (eyes 9001 to 9003 for the look and the overlap constant, 9001 to 9004 for the
rest) with the switches `drawn_cut_um=15, nerve_fibre_bed=False`, form `vl`, against development pictures only
(ROSE-1 training folders, OCTAGON, AROMA graded Good; numbers only): `update/fit_core.py`, `update/fit_vl.py`,
`update/out/fit_core_DEVICE.json`, `update/out/fit_vl_DEVICE.json`, `LOG.md` from 15:57 on. No number was set on a
network of a design under judgement, nor on density, skeleton length, median grey or zone size.
`scale_per_um` is one number per noise zone that the final specification (3.9) does not have: the scale of one
cell of noise grows with the tissue of the zone, `scale x (1 + scale_per_um x thickness)`; with 0 the module
has the family of 3.9 (its best numbers are in the fit files). By the check of the raw-volume experiment a
mask on weak signal or a black point of the display produces such a growth, and static tissue alone does
not: the number stands for that, not for a law of the noise. `vlb` has the numbers of `vl`.

These numbers were fitted on the probe, a slab that holds about what a real one holds. A network as delivered holds more, and
under the new forms it shows it (`update.md`, sections 4 and 6).

The stand-in loss is not part of the new forms. The numbers of version 1 (`loss_number` 0.6525, 0.2859, none) are
unchanged and serve `loss` only.

## The network switches

The same for every design, applied to a copy of the network before the scene is built, written into the record
of every picture; the default of each is the network as delivered. A picture made with `drawn_cut_um` or
without the nerve fibre bed is a **probe**, not a model of a network: it is to be named so wherever it is
shown or scored, and a change of the network is to be judged at equal length of line, never at a fixed
share of white (the coordinator, 16:43).

| Switch | Values | What |
|---|---|---|
| `drawn_cut_um` | `None`, 12, 15, 20 | drawn pieces of the trees whose lumen, in an eye of average calibre (their lumen over the eye's trait `caliber`, veins also over `vein_to_artery`), is under the cut are left out. A probe and not a design: what is left out carries blood, and a wide vessel then ends where its thin continuation was taken |
| `nerve_fibre_bed` | `True`, `False` | `False`: every piece of bed 0 that is no drawn vessel of the trees is left out |
| `course_rule` | `None`, `"T6@20"` | the meander of the thin-twigs experiment on drawn pieces under 20 um, by its own code (`octa/twigs/code/twigs.py` through `octa/twigs/run.sh`), applied first; off by default; `T3` and `T1` are refused (`octa/twigs/verify/verify_answer.md`) |

Which pieces are drawn vessels is read from the column `role` and the list `roles` of the description (the roles
"drawn vessel" and, after a course rule, "pathway vessel"): the one place where a column that the designs add is
read; all three designs and round 1 "units" carry it in the same form, and a network without it is refused with
a message when a switch is asked for. In the record the switches are also named as the continuity experiment
names them (`"drawn": "no_nfl+drawnlt15"`), with what was left out (pieces and mm). `R.apply_switches` returns the
copy (`.kept`: the rows of the delivered segment table it holds; `.switches`); weights passed to `build_scene`
together with switches are given for the rows of the network as delivered.

## Exports

A device can have more than one display of the new forms: `R.render(scene, seed, "vl", export=NAME)`.
`angiovue_3mm`: `rose1` (default; whole 3 mm pictures) and `giarratano` (the regions of Giarratano et al.);
`triton_3mm`: `octagon`; `plex_3mm`: `aroma`. The white of `giarratano` is 1.230 V against 1.243: the two real
sets have the same top of the grey scale (99th percentile 210 and 210, share of pixels at 255 0.0001 and 0.0002),
so their whites differ by one per cent; what differs between them is the middle of the scale, which a white
cannot make (`update.md`, section 3).

## What it reads

As version 1 (`x`, `y`, `depth` of nodes; `a`, `b`, `radius`, `kind`, `bed` of segments; `field`,
`avascular_zone_outline_mm`, `anat` of the description; the layer file), and for the switches `role` of the
segments, `roles` and `anat.eye.caliber`, `anat.eye.vein_to_artery` of the description. The networks of lobules,
sprouts and fitted (eye 6001 on all three devices; fitted also in the tests of both versions) and round 1
"units" (eyes 6001 to 6004, 9001 to 9004) are read alike.

## Labels (`R.labels(scene, shot)`)

The names and definitions of version 1. For `vl` and `vlb` the expected ridge of 6.4 is computed with the looks
of I1, the gain of the law of I2 and the overlap constant of the forms (for `vlb` times 0.94 for a lumen in
single file), and the noise level with the fitted floor. Under the new forms `visible_<slab>` keeps fewer
centre lines than under `all` (superficial slab, median of seven networks: AngioVue 0.89 against 0.93, Triton 0.58 against 0.92 and 0.51 with trains, PLEX Elite 0.79 either way; deep slab 0.87, 0.87 and 0.95 either way), because the fitted floor is as grainy as the real one: callers of
`visible_*` and `traced_superficial` must know it. Lumen and centre-line labels are geometry and do not change.
Labels sit within 0.10 px of their pictures on every design and device under the new forms too.

## Files

| File | What |
|---|---|
| `octa_render.py` | the renderer, version 2 (made by `update/build_module.py` from the snapshot of version 1 by 54 replacements; `update/octa_render_v2.patch` is the difference) |
| `render_design.py` | a design folder through the renderer (version 2: forms and switches) |
| `course_rule_driver.py` | run by the switch `course_rule` through the interpreter of the thin-twigs experiment |
| `update.md` | what the update changed, on what evidence, what a caller has to change, what is still missed |
| `update/` | the update's scripts, results, logs and pictures (below) |
| `instrument_stats.py`, `real_reference.py`, `calibrate.py`, `angiovue_regions.py`, `reproduce_experiments.py`, `make_sheets.py`, `test_render.py`, `tables.py`, `units_ref/`, `work/` | version 1, unchanged (`calibrate.py` set the numbers of `loss` and of version 1's floor) |
| `sheets/` | version 1's sheets (`sheet_DEVICE.png`, `labels_DEVICE.png`) and the update's (`sheet_vl_DEVICE.png`, `pixels_vl_superficial_DEVICE.png`, `pixels_vl_deep_DEVICE.png`); no ROSE picture |

In `update/`:

| File | What |
|---|---|
| `build_module.py`, `vl_numbers.json`, `apply_fit.py` | make the module from the snapshot; the numbers of the new forms; fit results into them |
| `test_update.py` | version 1's forms and mode experiment pixel for pixel against the snapshot; `vl` at the experiment's start values against the continuity colleague's patched copy -> `out/test_update.json` |
| `test_v2.py` | tests of what version 2 adds -> `out/test_v2.json` |
| `run_v1_tests.py`, `run_v1_experiments.py` | version 1's tests and the tables of E3 and E6, unchanged, run against version 2 |
| `fit_core.py` | the CV of a look, the overlap constant and the variates behind a look, fitted together -> `out/fit_core_DEVICE.json` |
| `fit_vl.py`, `real_floor_extra.py`, `look_fit.py`, `look_exports.py` | white, floor and deep slab of the new forms -> `out/fit_vl_DEVICE.json`; two statistics of the floor's grain on the real pictures; viewers |
| `measure_update.py`, `direct_closed.py`, `tables_update.py`, `condensed_tables.py` | the forms of both versions measured as the real pictures were -> `out/measured__DEVICE.jsonl`, `out/direct_closed.json`, `out/table_update_DEVICE.md`, `out/condensed_tables.md` |
| `cost_update.py`, `cost_cpu.py` | what the forms cost, by the clock and in processor time -> `out/cost_forms.json`, `out/cost_cpu.json` |
| `test_v_form.py` | the coordinator's test of 18:16: version 1's looks with the law of I2 at the published overlap constant, beside `vl` -> `out/measured_v__DEVICE.jsonl`, `out/v_form.md` |
| `show_core.py`, `show_fit.py`, `fill_docs.py`, `doc_parts/` | print a fit; make `README.md` and `update.md` from their drafts and the numbers |
| `make_sheets_update.py` | the sheets (from the pictures under `renders/`) |
| `run.sh`, `fit_core_all.sh`, `fit_core_more.sh`, `fit_core_last.sh`, `fit_all.sh`, `refit_chain.sh`, `measure_all.sh`, `after_measures.sh`, `after_tests.sh`, `after_tests2.sh` | one job at a time, at low priority; the queues |
| `out/*_start_values*`, `renders_start_values/` | the measures and pictures made under the experiment's start values, before the verification's verdict was followed |

## Tests

```
$PY -I -B update/test_update.py        # version 1's forms pixel for pixel against the snapshot: 9 cases, 40 minutes on a busy machine
$PY -I -B update/test_v2.py            # the new forms and switches: 65 checks, 65 pass; five minutes
$PY -I -B update/test_v2.py quick      # without the networks on disk: a minute
$PY -I -B update/run_v1_tests.py       # version 1's 98 checks against version 2: 98 of 98 pass; six minutes
$PY -I -B update/run_v1_experiments.py # the tables of E3 and E6 again, held against version 1's file: nine cases on round 1 networks, 0 pixels and 0 numbers differ
```

## Doing the fits of the new forms again

```
$PY -I -B update/real_floor_extra.py        # a minute; opens ROSE-1 training scans, writes numbers only
update/fit_core_all.sh; update/fit_core_more.sh   # the look and the overlap constant: 8 to 10 minutes a device, and the cells beyond the first grid
$PY -I -B update/apply_fit.py && $PY -I -B update/build_module.py     # numbers into vl_numbers.json and into the module text
update/fit_all.sh                           # fit_vl.py for the three devices under those numbers: 4 to 6 minutes each (move the old out/fit_vl_DEVICE.json away first)
$PY -I -B update/apply_fit.py && $PY -I -B update/build_module.py
cp update/octa_render.py octa_render.py     # put the module in place
update/measure_all.sh                       # measures, pictures for the sheets, cost, tests: about two hours on a shared machine
$PY -I -B update/tables_update.py && $PY -I -B update/condensed_tables.py && $PY -I -B update/make_sheets_update.py out=sheets
```

`update/refit_chain.sh` is the lines from the first `apply_fit.py` to `measure_all.sh` in one queue. `-I` because
these scripts open downloaded pictures. One process at a time; the largest took 1.35 GB.
