# The renderer of round 2: one glass for every capillary-bed design

`octa_render.py` takes a network in the exchange format and a device and gives the superficial slab, the deep
slab and the slab of both as the device would show them, each in two forms (every capillary; after a stand-in
loss of capillaries), with labels on the picture's grid. It knows nothing about which design a network comes
from. How it was set and how far it can be trusted: the running log `LOG.md` (every hypothesis, every run and
what came out, with the closing tables from 11:31 on), the result files under `out/`, and `tables.py`, which
prints the tables from those files.

All paths below are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/render/`.

## Run it

Python as everywhere in this project (one thread, no window):

```
export MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=/opt/vev/bin/python
```

The module needs numpy, scipy, pandas (with pyarrow), Pillow, scikit-image and matplotlib (all in `/opt/vev`);
it does not need the engine or the kit on the path.

### One network, one device

```
$PY -B octa_render.py PREFIX DEVICE OUT_DIR [--seed 1] [--forms all,loss] [--name NAME] [--no-labels]
```

- `PREFIX`: the prefix of `PREFIX_nodes.parquet`, `PREFIX_segments.parquet`, `PREFIX.json` and
  `PREFIX_layers.npz`, e.g. `.../round2/lobules/networks/6001_fovea3mm`,
  `.../round2/sprouts/networks/eye6001_3mm_fovea` or `.../round2/fitted/networks/6001_fovea3mm`.
- `DEVICE`: `angiovue_3mm` (304 px, 9.87 um), `triton_3mm` (320 px, 9.375 um) or `plex_3mm` (300 px, 10 um).
- `--forms`: `all` is every capillary at full signal, `loss` is after the stand-in loss; default both.
- `--seed`: the noise seed. The same network, device, form and seed give the same pictures, pixel for pixel.

It writes, for each form, `NAME__DEVICE__FORM__sSEED__superficial.png`, `...__deep.png`, `...__all.png`
(8-bit grey; row 0 superior, column 0 at the smallest x), `...__labels.npz` and `...__record.json` (seed,
form, loss rule and number, white level, seconds).

### Every 3 mm network of a design

```
$PY -B render_design.py DESIGN_FOLDER OUT_DIR [--devices angiovue_3mm,triton_3mm,plex_3mm] [--seeds 1] [--eyes 6001,6002] [--no-labels]
```

`DESIGN_FOLDER` is a folder with `networks/` (for example `.../round2/fitted`). Every prefix under
`networks/` whose description gives a 3 mm field at the fovea is rendered, both forms, three slabs, labels;
files are named `eye<seed>__DEVICE__FORM__sN__...`; `OUT_DIR/renders.json` holds the cost and the counts of
every scene and where the labels of every render sit on its pictures. A render whose record exists is
skipped, so a stopped run can be started again.

### From Python

```python
import sys; sys.path.insert(0, ".../round2/judging/render")
import octa_render as R

net = R.load_network(PREFIX)                    # reads and checks the four files
scene = R.build_scene(net, "triton_3mm")        # geometry, once per network and device (both forms): 24 to 45 s
full = R.render(scene, seed=1, form="all")      # every capillary: 1 to 3 s for the first form of a seed
lost = R.render(scene, seed=1, form="loss")     # after the stand-in loss (same speckle, same floor): 0.2 to 0.6 s
full.images["superficial"], full.images["deep"], full.images["all"]      # uint8 pictures
full.linear[...]                                # float32, in units of V (plateau of a wide vessel), before the white
lab = R.labels(scene, lost)                     # dict of arrays on the picture's grid: 0.4 to 1.5 s
R.save(lost, OUT_DIR, "eye6001", lab)           # the files of the command line
R.registration(lab["lumen_superficial"], lost.images["superficial"])   # where a label sits on a picture
```

Switches of `render`: `floor=False` (no static noise), `tails=False`, `removal=False` (the deep slab before
the removal of projections), `speckle=False`; `dev=R.device(name, ...)` renders the scene with other numbers
of floor and display. `R.device(name, field=value, ...)` gives a device with other numbers. One scene with
labels takes 0.74 GB.

### The loss, and how to exchange it

`build_scene(net, device)` uses the device's loss rule and number (`Device.loss_rule`, `Device.loss_number`).
The rule ("graded") gives every capillary strand (the pieces between two junctions, found from the graph) a
weight from a hash of its place in the tissue: weight = 1 - exp(-exp(z) / number), z a standard normal number
from the hash. The weight multiplies the flow signal of the strand's pieces; arteries and veins keep theirs.
The numbers: `angiovue_3mm` 0.6525, `triton_3mm` 0.2859, `plex_3mm` none (0: its form `loss` is its form
`all`). `LOG.md` (11:31) says how they were set.

- `build_scene(net, device, loss_number=x)`: another number (0: no loss).
- `build_scene(net, device, loss_rule="threshold")`: the all-or-nothing rule (a share `number` of the strands gone).
- `R.LOSS_RULES["name"] = function(hash per segment, number) -> weight per segment`: another rule of the same kind.
- `build_scene(net, device, weights={"name": array})`: any weight per segment (one number from 0 to 1 for
  each row of the segments table) as a form of its own, rendered with `R.render(scene, seed, "name")`. This
  is where a mechanism that replaces the stand-in is plugged in (the continuity experiment's, for instance):
  compute a weight per segment by any rule and hand it over; nothing else in the renderer changes. Several
  forms can be given at once; they share the geometry, the speckle and the floor of a seed.

### The experiments E3 and E6

`build_scene(net, device, mode="experiment", flow=True)` builds the chain as it stood in the experiments of
version 1 of the instrument specification (one look per touched cell, no limit on the looks, B 0.32 and
speckle 0.45 on every device, their noise and display, no loss); `render` of such a scene gives their
pictures pixel for pixel (forms `all`: saturated; `flow`: the flow response on the speeds of the network).
`reproduce_experiments.py` uses it. Designs are judged in the default mode, `judging`: the chain of the final
specification (`design/instrument_spec.md`, 3 December, sections 3.2 to 3.11) without motion.

## What it reads

| File | Read | Use |
|---|---|---|
| `PREFIX_nodes.parquet` | `x`, `y` (mm; fovea at the origin), `depth` (mm below the ILM); node ids 0 to n - 1 | place; the depth only to keep a piece's offset inside its bed |
| `PREFIX_segments.parquet` | `a`, `b`, `radius` (mm, lumen), `kind` (1 artery, 2 vein, 3 capillary), `bed` (0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep, 4 between beds) | everything; `speed` only with `flow=True` (experiments on round 1) |
| `PREFIX.json` | `field` (`centre`, `side`, `margin`), `avascular_zone_outline_mm`, `anat` | grid, checks, the label `zone_outline` |
| `PREFIX_layers.npz` | `x`, `y`, `z_ipl_inl`, `z_opl_onl` | thickness of the two noise zones; without the file a profile round the zone outline |

Columns that the designs add (`role`, `unit`, `link`, `pressure`, `flow`, `speed`) are not read in judging
mode: strands are found from the graph, the same way for every network. The network must hold the device's
field and should reach 0.08 mm beyond it (the designs give 0.4 to 0.6 mm). Refused with a message: a missing
column, a radius or depth that is not in mm, a kind or bed outside the lists, coordinates that are not
finite, a field smaller than the device's, a loss on a bed-coded copy without a graph. Read and rendered:
eye 6001 of lobules, sprouts and fitted on all three devices, round 1 "units" (eyes 2001, 6001, 9001 to 9004)
and the measuring judge's bed-coded copies of round 1 (mesh, units, growth).

## Labels (`R.labels(scene, shot)`, all on the picture's grid)

| Name | Type | What |
|---|---|---|
| `lumen_<slab>` | float32, 0 to 1 | share of the pixel over lumen of a vessel whose lumen reaches the slab (slabs `superficial`, `deep`, `all`): geometry, the same in both forms |
| `lumen_<slab>_<kind>_bed<n>` | float32 | the same by kind (`large`: artery or vein; `capillary`) and bed (0 to 4); only the combinations that occur |
| `centreline_<slab>`, `centreline_<slab>_<kind>_bed<n>` | bool | one-pixel centre lines of the same vessels |
| `calibre_<slab>` | float32, um | lumen diameter of the widest vessel over the pixel centre |
| `lost_<slab>` | float32 | lumen of the capillaries that the loss leaves with less than half their signal (empty in the form `all`) |
| `noise_free_<slab>` | float32 | noise-free signal of the slab in this form (a wide vessel = 1) |
| `visible_<slab>` | bool | centre lines of the pieces whose expected ridge, after the loss, stands above the noise there (97.5th percentile, at least one grey level; in the deep slab also above what the removal leaves of the tail) |
| `traced_superficial` | bool | every visible vessel of the superficial slab as a person would trace it: a stroke along each visible piece, as wide as the hand tracings of Giarratano et al. by their own measure (drawn at 1.60 px, which reads 1.66 px as area over skeleton length), the lumen where that is wider |
| `zone_outline` | bool | inside the outline of the avascular zone that the network declares |

Lumen and centre-line labels are geometry: a trunk whose lumen reaches under the cut is in the lumen label of
the deep slab although the picture does not show it there. What the picture shows is `visible_*`. Lumen and
traced labels sit within 0.01 px of their pictures; line labels sit 0.05 to 0.10 px towards +x and +y (the
thinning).

## Files

| File | What |
|---|---|
| `octa_render.py` | the renderer: devices, network check, bed coding, strands and loss, chain, floor, display, labels, registration, command line |
| `render_design.py` | a design folder through the renderer |
| `instrument_stats.py` | the judge's `measure_scan` plus hot pixels, zone ring and top of the scale; used by all fits and tables |
| `real_reference.py` | real pictures (development parts only) -> `out/real_reference.json` (statistics of sets, numbers only) |
| `calibrate.py` | loss number, floor and display white per device on round 1 "units" -> `out/calibration_DEVICE.json` |
| `angiovue_regions.py` | AngioVue: regions of 91 px, both real sets beside both forms -> `out/angiovue_regions.json` |
| `reproduce_experiments.py` | the tables of E3 and E6 beside this renderer -> `out/reproduce_experiments.json` |
| `make_sheets.py` | `sheets/sheet_DEVICE.png`, `sheets/labels_DEVICE.png`; `out/sheet_DEVICE.json` (cost, labels on pictures) |
| `test_render.py` | the tests; `out/test_render.json` |
| `tables.py` | prints the tables (real beside rendered per device, the experiments, the regions) from the result files; saved as `out/table_*.txt` |
| `units_ref/` | an unchanged copy of round 1's "units" and the four calibration eyes (9001 to 9004) |
| `work/` | scripts and logs of single experiments named in `LOG.md` |

## Tests

```
$PY -I -B test_render.py          # 98 checks, about 4 minutes; exit code = number of failures
$PY -I -B test_render.py quick    # without the networks on disk, about 1 minute
```

## Doing the fits again

```
(cd units_ref && PYTHONPATH=.../scratchpad/wt/engine_pin/src:.../octa/design/kit $PY make_units.py 9001 9002 9003 9004)
$PY -I -B real_reference.py                 # 5 minutes; opens ROSE-1 training scans, writes numbers only
work/run_calibration.sh                     # calibrate.py for the three devices, one after the other: 13 to 17 minutes each
work/run_after.sh                           # numbers into DEVICES, stroke, tests, experiments, regions, sheets: 30 minutes
```

`-I` because these scripts open downloaded pictures. One process at a time; the largest took 1.4 GB.
