- **A caller of version 1 changes nothing.** The module is at the same place and has the same calls; `all`, `loss`,
  weighted forms and the mode `experiment` give the same arrays. What they may notice: the record of a picture
  has one more key (`switches`, with every switch at its default); `Device`, `Scene` and `Network` have new
  fields, all with defaults; `_occupancy` still returns six values (its last, a dict, has two more keys) and
  `_signals` two more optional arguments; a scene holds one more looks array and, where the new forms have
  their own overlap constant, one more signal stack per form and volume (about @SCENEMEM@). Whoever recorded
  the hash of the renderer (the round 2 training sets did) records a new one; version 1 itself stays at
  `octa/round3/render_v1/`.
- **To judge under the new instrument**: `R.render(scene, seed, "vl")`, or `--forms vl` on the command line and
  in `render_design.py`. For `vlb` the scene has to be built with `trains=True` (or `--forms vlb`); @VLBCALL@.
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
  `all` (@VISIBLE@). A method trained on `visible_*` of both forms is trained on two different label rules.
- **The numbers of the new forms were fitted on the probe, a slab that holds about what a real one holds.** A judge who renders a
  network as delivered under `vl` sees the network's surplus as a closed, bright bed (section 6); that is a
  finding about the network and must not be mended in the instrument.
- **Who used the continuity colleague's patched copy** (`continuity/model/code/render_vl/octa_render.py`): its form
  `all` is this module's `vl` on a scene built with `dataclasses.replace(R.DEVICES[name], vl={"speckle_cv": 0.60,
  "speckle_pairs": 1})` (Triton, PLEX Elite: 0.35 and 3), pixel for pixel. The pictures and measures of this
  update made under those start values with the floor fitted to them are kept
  (`update/renders_start_values/`, `update/out/measured__DEVICE_start_values.jsonl`), and so is the module as it
  stood then (`update/work/octa_render_start_values_1827879d.py`, loadable by its path).
