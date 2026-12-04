# The renderer of round 2: one glass for every capillary-bed design (version 2)

`octa_render.py` takes a network in the exchange format and a device and gives the superficial slab, the deep
slab and the slab of both as the device would show them, with labels on the picture's grid. It knows nothing
about which design a network comes from.

**Version 2 (3 December, afternoon) adds forms and switches and changes nothing of what version 1 gave.** The
forms `all` and `loss`, weighted forms and the mode `experiment` are the pictures of version 1, pixel for pixel
(`update/test_update.py`: 60 comparisons on nine cases, 0 differences; the tables of E3 and E6 made again:
@EXPERIMENTS@). New: the forms `vl` and `vlb` (the instrument of the continuity experiment), three network
switches, a display per export. What changed, on what evidence, and what is still missed: `update.md`. Every
run and what came out: `LOG.md` (version 1 up to 12:14; the update from 15:04 on).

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
record of a new form also `instrument` (looks, law, pairs, CV, trains, export).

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
scene = R.build_scene(net, "triton_3mm")        # geometry, once per network and device: @SCENE@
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
R.form_device(R.device("angiovue_3mm"), "vl")   # the device with the numbers of the new forms
```

Switches of `render` as before: `floor=False`, `tails=False`, `removal=False`, `speckle=False`;
`dev=` renders with other numbers of floor and display (for a new form start from `R.form_device(device, "vl")`).

## The forms

| Form | Scene | What |
|---|---|---|
| `all` | any | version 1: every capillary at full signal; the chain of the final specification (3.2 to 3.11) |
| `loss` | judging | version 1: after the stand-in loss (`Device.loss_rule`, `Device.loss_number`) |
| a name of `weights={...}` | judging | version 1: any weight per segment as a form of its own |
| `all`, `flow` in mode `experiment` | `mode="experiment"` | version 1: the chain of E3 and E6, to the letter |
| `vl` | judging | **new**: every capillary (no loss); a lumen has one look per 5 um of its height and at least one (I1: a capillary 1.3 looks, not 2.3); one look is the mean of P Weibull variates at the CV of the decorrelation estimate (I2); floor, deep slab and display fitted under it (`Device.vl`) |
| `vlb` | judging, `trains=True` | **new**: `vl` with red cells in single file (I3): every lumen under 12 um carries a train (gamma spacings of 20 +- 8 um, cells 9 um long) that is new in every volume and moves by 1.3 mm/s between the repeats of a B-scan; a pair of repeats sees the mean of its two times |
| `vl:NAME` | judging | **new**: the instrument of `vl` on the weighted form NAME of the scene (for whoever plugs in weights) |

I1, I2, I3: `octa/continuity/model/model_answer.md`, section 7; reference code `continuity/model/code/chainm.py`.
**The numbers of the look and of the trains are start values of an experiment that is not verified yet**
(`octa/continuity/verify/` was at work when this was written: @VERIFY@).

| | `angiovue_3mm` | `triton_3mm` | `plex_3mm` | set on |
|---|---|---|---|---|
| pairs of repeats P; CV of a look | 1; 0.60 | 3; 0.35 | 3; 0.35 | start values of the continuity experiment (four independent bands assumed); PLEX Elite was not run there |
| B-scans per place and volume (trains) | 2 | 4 | 4 | the instruments' own |
| white (V at grey 255) | @WHITE_A@ (version 1: 1.243) | per picture, as version 1 | @WHITE_P@ (0.8546) | the plateau of wide vessels (the judge's V) at its real grey level |
| inner noise: cells per um; scale per um | @INNER_A@ (0.07; -) | @INNER_T@ (0.1; -) | unchanged | floor level, grain, black share in the ring between the capillaries (the continuity target 8) and two unquantised statistics of the grain; ring at the pit's edge; the pit held |
| outer noise: cells per um; scale per um | unchanged | @OUTER_T@ (0.4; -) | unchanged | the same statistics of the deep slab |
| residue of tails | @RES_A@ (0.48) | @RES_T@ (0.48) | @RES_P@ (0.26) | copy of wide superficial vessels in the deep slab |
| gain of the deep slab; of the slab of both | @GAIN_A@ (1.25; 1.05) | @GAIN_T@ (1.25; 1.05) | @GAIN_P@ (1.0; 1.0) | deep (both) capillary ridges over V |

All fitted on round 1 "units", eyes 9001 to 9004, with the switches `drawn_cut_um=15, nerve_fibre_bed=False`,
form `vl`, against development pictures only (ROSE-1 training folders, OCTAGON, AROMA graded Good; numbers
only): `update/fit_vl.py`, `update/out/fit_vl_DEVICE.json`, `LOG.md` 15:57 to @FITLOG@. `scale_per_um` is one
number per noise zone that the final specification (3.9) does not have: the scale of one cell of noise grows
with the tissue of the zone, `scale x (1 + scale_per_um x thickness)`; `R.device(name, vl={...})` or
`render(dev=...)` with `scale_per_um=0` gives the family of 3.9 (its best numbers are in the fit files). `vlb`
has the numbers of `vl`.

The stand-in loss is not part of the new forms. The numbers of version 1 (`loss_number` 0.6525, 0.2859, none) are
unchanged and serve `loss` only.

## The network switches

The same for every design, applied to a copy of the network before the scene is built, written into the record
of every picture; the default of each is the network as delivered.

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
`triton_3mm`: `octagon`; `plex_3mm`: `aroma`. The white of `giarratano` is @WHITE_G@ V against @WHITE_A@: the two real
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
of I1 and the gain of the law of I2 (for `vlb` times 0.94 for a lumen in single file), and the noise level with
the fitted floor. Under the new forms `visible_<slab>` keeps fewer centre lines than under `all`
(@VISIBLE@), because the fitted floor is as grainy as the real one: callers of `visible_*` and
`traced_superficial` must know it. Lumen and centre-line labels are geometry and do not change. Labels sit
within @REG@ px of their pictures on every design and device under the new forms too.

## Files

| File | What |
|---|---|
| `octa_render.py` | the renderer, version 2 (made by `update/build_module.py` from the snapshot of version 1 by 39 replacements; `update/octa_render_v2.patch` is the difference) |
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
| `test_update.py` | version 1's forms and mode experiment pixel for pixel against the snapshot; `vl` against the continuity colleague's patched copy -> `out/test_update.json` |
| `test_v2.py` | tests of what version 2 adds -> `out/test_v2.json` |
| `run_v1_tests.py`, `run_v1_experiments.py` | version 1's tests and the tables of E3 and E6, unchanged, run against version 2 |
| `fit_vl.py`, `real_floor_extra.py`, `look_fit.py`, `look_exports.py` | the fits of the new forms; two statistics of the floor's grain on the real pictures; viewers |
| `measure_update.py`, `tables_update.py` | the forms of both versions measured as the real pictures were -> `out/measured__DEVICE.jsonl`, `out/table_update_DEVICE.md` |
| `cost_update.py` | what the forms cost -> `out/cost_forms.json` |
| `make_sheets_update.py` | the sheets (from the pictures under `renders/`) |
| `run.sh`, `fit_all.sh`, `measure_all.sh`, `after_measures.sh` | one job at a time, at low priority; the queues |

## Tests

```
$PY -I -B update/test_update.py        # version 1's forms pixel for pixel against the snapshot: 9 cases, 11 minutes
$PY -I -B update/test_v2.py            # the new forms and switches: @TESTV2@
$PY -I -B update/test_v2.py quick      # without the networks on disk: a minute
$PY -I -B update/run_v1_tests.py       # version 1's 98 checks against version 2: @TESTV1@
$PY -I -B update/run_v1_experiments.py # the tables of E3 and E6 again, held against version 1's file: @EXPERIMENTS@
```

## Doing the fits of the new forms again

```
$PY -I -B update/real_floor_extra.py        # a minute; opens ROSE-1 training scans, writes numbers only
update/fit_all.sh                           # fit_vl.py for the three devices, one after the other: 4 to 5 minutes each
$PY -I -B update/apply_fit.py && $PY -I -B update/build_module.py     # numbers into vl_numbers.json and into the module text
cp update/octa_render.py octa_render.py     # put the module in place
update/measure_all.sh                       # measures, pictures for the sheets, cost, tests: about an hour
$PY -I -B update/tables_update.py && $PY -I -B update/make_sheets_update.py out=sheets
```

`-I` because these scripts open downloaded pictures. One process at a time; the largest took @PEAK@.
