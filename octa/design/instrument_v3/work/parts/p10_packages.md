## 10. Work packages

### 10.1 The networks to build and check on, until the capillary model is in the package

The port of the capillary model has started and will take some days; its first network comes with its
third wave (12). Until then the instrument is built and tested on four kinds of stand-in. None of them is
a network of the capillary specification, so nothing that is found on them is a result about the model's
eyes. The files of (b) and (c) lie in the cache directory (`~/.cache/vivarium_eye_vessels/octa_gate/`, or
`VEV_DATA_DIR`; 21 files, copied there on 3 December), which is not distributed: the tests that read them
are skipped elsewhere (`tests/octa_helpers.cached`).

**(a) The synthetic network of the first check**, which a test builds; it needs no file
(`tests/octa_helpers.gate_network()`; the reference was `gate_network()` in
`judging_instrument/answer_work/scripts/a7_gate.py`). Lengths in mm, angles in degrees from +x towards
+y.

- Capillaries (radius 0.00325, depth 0.030, kind 3, bed 0; role: a capillary of a bed, 2.1): two families
  of parallel straight lines, at 20 and at 110 degrees, 0.120 apart, the lines of a family at the signed
  distances (m + 0.5) x 0.120 from the origin along the normal (-sin, cos) of its direction, m = -24 ...
  23. Nodes along a line every 0.010 from -2.8 to +2.8, counted from the foot of the perpendicular from
  the origin. A piece between two consecutive nodes is kept when both nodes lie in the square |x|, |y| <=
  1.9 and its middle lies at least 0.30 from the origin.
- Wide vessels (radius 0.030, depth 0.040, bed 1; kinds 1, 2, 1; role: a drawn vessel, 2.1): three
  straight lines, through (0, 0.95) at 8 degrees, through (0, -0.85) at -6 degrees and through (-1.0, 0)
  at 96 degrees; nodes every 0.010 from -2.8 to +2.8 along each, counted from the named point; a piece is
  kept when both nodes lie in the square.
- `speed` NaN, `strand` and `tree_segment` -1; meta: `format_version` 1, `seed` 0, `field` centre (0, 0),
  side 3.0, margin 0.4, `anat` with `fovea` (0, 0), `avascular_zone` with a circle of radius 0.30 as
  `outline_mm`; flat surfaces at the depths of 2.3. 24,722 pieces, of which 17,374 reach the fine grid of
  an `angiovue_3mm` scene.

**(b) Three networks of the designs as the measuring judge cached them** (bed-coded depths; three files
each, no layer file; read through `legacy_network`, 2.3). MD5 of nodes, segments and JSON:

| Network | `_nodes.parquet` | `_segments.parquet` | `.json` |
|---|---|---|---|
| `mesh_2001_3` | 520ab22e607ce6aeeb6bb0f3a88aa129 | 4ea9fc2ade4453fa9e54472edd079ad0 | 072e2d223043118e5d4994668c0c3f91 |
| `units_2001_3` | cb2e96ab07df798ad74ffce1809522ed | 7cfc93f9ee5e2a0dc23e86ed2979f22a | e44cc774b792dd32ffdc3093065b6f89 |
| `growth_2001_3` | e43b912e21d9102c686d26c1ab23ec73 | ce3d335d656be60798d868e9da9ee2d0 | e6954524dd3c86adcfaf9d4af1cda4a9 |

**(c) Networks of the units design with their own depths and a layer file** (four files each; the layer
file is of before version 2 of the capillary specification; read through `legacy_network(...,
layer_grid=...)`, 2.3): `2001_fovea6mm` for the 6 mm check (T-A19; layers
df4e7523caaee8520751a3aa658259c5, nodes 2250d727a7929e38448651f93db6c0c4, segments
b88fdca02e168d0b4c730ae20864955e, JSON 65fc53738c9b018348a2dcd0aa5c048e), and `2001_fovea3mm` and
`57_fovea3mm`, on which the tables of 3.7 and 3.9 were made.

**(d) Networks with names, for the policy labels** (new in version 3; built by tests, no file). A legacy
network has no vessel that a label could keep or drop whole (2.3), and the labels of 6.5 need `strand`
and `tree_segment`. Two stand-ins have them:

- the network of (a) with names: `strand` of a capillary piece is the number of its line (0 to 95: 48
  lines of each family) and -1 on a wide vessel; `tree_segment` of a piece of a wide vessel is the number
  of its vessel (0, 1, 2) and -1 on a capillary (`tests/octa_helpers.gate_network(named=True)`, added
  by package 8);
- the phantom of the bench (`octa_measures.parallel_vessels`), to whose table a test gives one
  `tree_segment` per vessel.

They test that the code draws what a record says (T-L11 to T-L13). They cannot test a number of a policy:
their vessels have no tree, no calibre that falls along a course, and no bed.

### 10.2 The packages

State, and an order that can be built. "After" names what has to be merged first; packages without a
common "after" can be built side by side, and the table of files below says who writes which file, so
that no two builders of one stage write one file.

**Built** (branch `wip/octa-instrument`, f929a9f; 9.2): 0 measures, 1 presets and surfaces, 2 raster, 3
randomiser, 4 scene, 5 the core of the acquisition, with the first check (T-A18) met and the bench run
(8.2). What 10.2 of version 2 asked of them and they do not have is named with the package that brings
it: the nominal scan (6 and 7), T-A3 as worded (7).

| # | Package | Files it writes | After | Can start |
|---|---|---|---|---|
| C | The core amended | `octa/presets.py`, `octa/raster.py`, `octa/scene.py`, `octa/acquire.py`, `octa/randomise.py` (one line), `vnv/octa_measures.py` (the roles of its phantoms), `tests/octa_helpers.py`, `tests/test_octa_package.py`, the tests of those, the documents of the branch | - | now, on the branch as it stands |
| 6 | Reflectance, static noise, tails, composition, removal | `octa/compose.py` (new), `tests/test_octa_compose.py` (new); and it is the one package that edits `octa/acquire.py` and `tests/test_octa_acquire.py` in its stage | C | now, on the stand-ins |
| 7a | Motion: the plan and its arrays | `octa/motion.py` (new), `tests/test_octa_motion.py` (new) | C | now, beside 6 |
| 7b | Motion: into the chain | `octa/acquire.py`, `tests/test_octa_acquire.py`, `tests/test_octa_package.py` | 6, 7a | when 6 is merged |
| 8a | Labels without motion | `octa/labels.py` (new), `tests/test_octa_labels.py` (new), `tests/octa_helpers.py` (the named network) | C | now, beside 6 and 7a |
| 8b | Labels through displaced B-scans | `octa/labels.py`, `tests/test_octa_labels.py` | 7b, 8a | after 7b |
| 10 | Data set command | `octa/dataset.py` (new), `tests/test_octa_dataset.py` (new), `setup.py` (one entry point), `tests/test_packaging.py` | 8a (it runs with the scans that the chain takes; the full tree needs 6, 7b, 8b) | with 8a |
| 9 | Fit of the presets, calibration of the labels | `vnv/octa_fit.py`, `vnv/octa_graders.py`, their tests, `setup.py` (`vnv_octa_fit`) | 6, 7b, 8b; **networks of the port with its solve and its drawn table** | its code and planted tests now; its runs only after the capillary port |
| 11 | Report and validation | `vnv/octa_continuity.py`, `vnv/octa_report.py`, their tests, `setup.py` (`vnv_octa_report`), `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | 9, 10; **the capillary model in the package** | `octa_continuity.py` now; the rest only after the capillary port |

[Left out of this copy: a passage written for the owner of the project.]

#### C. The core amended

[Left out of this copy: a passage written for the owner of the project.]

1. *The forms* (3.15, 4.1): `Preset` gets `look_law`, `speckle_pairs`, `looks_rule` and
   `tail_by_calibre_um`, `Noise` gets `scale_per_um`; `LOOK_LAWS`, `LOOKS_RULES`; the records check
   them (a word that is none of the list, a `speckle_pairs` outside 1 to 3, a number below 0); the
   record of a preset also refuses a `scatter_inset_um` below 0, which only `build_scene` refused.
   Values: the tables of 3.7, 3.8 and 3.9. `EVIDENCE` gets its six places per preset in the words of
   4.6 and 4.7; `SPECIFIED` of the tests its rows.
2. *The law of a look* (3.7): `looks_gain(speckle_cv, looks, law="lognormal", pairs=1)` with the
   Weibull quantile functions and their tables; `largest_look(normals, looks, speckle_cv, law, pairs)`;
   `project` and `acquire` pass the preset's. Inside the package no call of `looks_gain` or
   `largest_look` leaves the law or the pairs to their defaults (a test reads the sources; the
   continuity check asked that the pairs be no silent default), so that a preset of another law cannot
   be rendered with a unit of the log-normal one.
3. *The unit V with a correlation along depth* (3.7): `plateau_gain` as specified; the stream `plateau`
   (7009) in `randomise.STREAMS`.
4. *The count of looks* (3.2): `raster.occupancy(..., looks_rule="plus_one")`; `build_scene` passes the
   preset's.
5. *The network of capillary specification 3* (2.1, D24): the two roles that the instrument writes are
   found in the format's tables (`scene.legacy_network`, the phantoms of `vnv/octa_measures.py`,
   `tests/octa_helpers.py`), no name and no number of a role is in a source; `check_network` takes the
   range of `role` from `meta["roles"]` where a network brings it; a note for `flow["solved"]` false;
   the count `segments_over_15um`.
6. *The record* (3.12): `record["forms"]`.
7. *No pronoun for an author, a rater or a grader* (the coordinator's notes of 02:20 and 02:45 UTC).
   The summary of `in_situ_summary` held the widening by the rule of Mo et al. (2016), weighted to the
   lumens of that study, under a key with a gendered pronoun for the author; nobody has stated that
   author's pronouns, and a name does not tell them. The coordinator has renamed it on the branch: the
   key is `as_mo_2016_with_mo_lumens` (commit 7315828 on top of f929a9f: the function, its docstring and
   the test that reads it). What is left for this package: to look through the code, the tests and the
   documents of the built core for any other pronoun for an author, a rater or a grader and to write
   "they" or the name in its place. A search of the sources and tests of the instrument and of the lines
   that the branch adds to the documents found none when this was written; the search is to be made
   again on the whole documents. This text follows the same rule.
8. *The list of forbidden words leaves the repository* (the last check's finding 2, as the coordinator
   decided it; its finding 1 falls with it). `tests/test_octa_package.py` holds the rule "no source and
   no document says how the work was organised" by a list (`NOT_SAID`, `NOT_SAID_IN_A_SOURCE`) that
   spells out, each with one letter in brackets, what it forbids, and by two test sentences cut into
   pieces: a reader reads them all. The list, the two sentences and the test that reads them are
   removed. What stays in that file is what holds a rule without naming what is forbidden: type hints
   on every function, every file that is no source and no document named with what it holds, the public
   names (`PUBLIC`). The rule itself is held by review.
9. *The other small findings of the last check*: one test for the refusal of a second name in
   `presets.preset` (a mutant without the refusal passed all 936 tests of the instrument: `preset(
   "angiovue_3mm", name="triton_3mm")` gave the Triton preset without a word), and that `preset(name=
   "triton_3mm", ...)` still works; in the test of a preset that cannot be laid out a second case with a
   `scatter_inset_um` of -1.0 um, which fails at once where the case of -1e6 um hangs without the
   refusal; in `docs/model.md` the cost of a scene and a scan in its first subsection as its last table
   has it (3.14 of this text has the numbers), and "which other jobs move less than the clock" for
   processor time; in `CLAUDE.md` and `docs/validation.md` the place of the MD5 sums of the cached
   networks (`tests/octa_helpers.py`, `CACHED`); in the docstring of `legacy_network` and in the model
   document that the outer retina with which the adapter completes an old layer file is that of the
   files it was written for and no longer that of the layer model (2.3).
10. *Tests*: T-P6, T-P7, T-R5, T-C9, T-A20, T-A21 (9.3) and those of point 9. T-A20's digests are taken
    at the tip of the branch **before** anything else of this package is written.
11. *Documents of the branch*: the sections of `docs/model.md` and `docs/validation.md` on the
    instrument and `CLAUDE.md` say the forms, the roles and what 4.7 forbids.

**Which pictures change: none.** Every array of a shot of every preset is the array of f929a9f (T-A20);
the stand-in networks keep the roles that they have (role 9 for their capillaries and 0 for their drawn
vessels under the thirteen roles of the base). What does change: a shot's record has one key more and a
scene's counts one count more; `EVIDENCE` has six entries more per preset; and a preset that somebody has given a `speckle_depth_um` above 0 (no preset
of the package has one) gets another unit V, because the built core divides such a picture by the gain
without the correlation, so that its wide vessels read below one V: that picture changes, and it was not
in units of V before.

**For whoever merges** (the last check's finding 8; no fault of the branch). A trial merge of f929a9f
into the development branch at 3cbe420 conflicts in seven files: `CHANGELOG.rst`, `CLAUDE.md`,
`README.rst`, `docs/model.md`, `docs/validation.md`, `retina/hemo.py` and `tests/test_retina_layers.py`.
In the two code files the development side is the one to take (its `hemo.relative_viscosity` and its
layer test with the corrected outer retina). Both branches call their new section of `docs/model.md`
section 12: the instrument's section and every reference to it are numbered again. With that the
instrument works on the base of the development branch: of the 2,307 tests of the merged tree all pass
but the test of the word list, which point 8 removes. No source and no test of the branch cites a
section number of a document, and no code of the instrument reads a default of the layer model (2.2),
so no picture moves by the merge.

[Left out of this copy: a passage written for the owner of the project.]

- *OCTAGON*: 36 entries of `triton_3mm` and 35 of `triton_6mm` name it. Fitted on its pictures:
  `speckle_corr`, `removal_residue`, `smooth_px`, the fourteen numbers of the two noise zones,
  `motion.bright_strength`, `motion.raise_share`, `motion.raise_mean`, `display.white_grey`,
  `display.jpeg_quality`. Start values of experiments that were chosen against its statistics:
  `overlap_b` (T3), `speckle_cv`, `slabs.deep.gain`, `motion.event_rate`, `motion.bright_share`,
  `motion.dark_share`, `display.white_percentile`. Decided by its pictures: the cuts of the three slabs
  (D16). And of the randomiser `motion_shape` (fitted on its 6 mm pictures), with `background_sd` and
  `black_shift_sd` assumed against it. This project has no other exports of a Triton: the two presets
  would leave the package until such exports are found and every number of the list is fitted on them,
  and `motion_shape` would be fitted on AROMA or the Edmond controls.
- [Left out of this copy: a passage written for the owner of the project.]
- Nothing of `angiovue_6mm_hd`, `plex_3mm` and `plex_6mm` names either set.

#### 6. Reflectance, static noise, tails, composition, removal

- *Sections*: 5.2 (reflectance), 3.8 (tails; lines and blinks of a volume are 7b's), 3.9 (zones,
  static noise with `scale_per_um`, composition, removal, the masks), 3.12 (the keys `reflectance_log10`,
  `replica`, `replica_left`, `removed_flow`), T-A22.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a4_compose.py` (the whole
  composition as it produced the tables of 3.9; its `cells_of`, its noise fields and its rule of removal)
  on `chain2.py`; for the reflectance the export prototype (`design/export/proto`), whose floaters,
  tilt and vignette are those of 5.2.
- *Public functions* (`compose.py`; all arrays on the A-scan grid of the picture unless said):

      def reflectance(shape: tuple[int, int], acquisition: Acquisition, seed: int) -> np.ndarray
          # Lr of 5.2: log10 of the reflectance at every A-scan; floaters from the stream "floaters"
      def flow_factor(log10_reflectance: np.ndarray, signal: float, flow_coupling: float) -> np.ndarray
          # clip((Lr + 1) / 0.5, 0, 1) x 10^(flow_coupling x (Lr - signal))
      def noise_gain(log10_reflectance: np.ndarray) -> np.ndarray          # g = max(0.55, 1 + 2.164 Lr)
      def zone_fields(scene: Scene, seed: int) -> tuple[np.ndarray, np.ndarray]
          # u_Z of the two zones, from the stream "noise" with the number of the zone as its index
      def static_noise(scene: Scene, fields: Sequence[np.ndarray], slab: str, unit: float,
                       gain: np.ndarray, background: float) -> np.ndarray   # N_S of 3.9, with scale_per_um
      def tail_weights(scene: Scene, slab: str,
                       shifts: tuple[np.ndarray, np.ndarray] | None = None) -> np.ndarray | float
          # the weight of the tail of a slab at every A-scan: tail_weight, or by calibre (3.8) where
          # tail_by_calibre_um > 0, from the calibre map of the lumen above the top of the slab, which
          # the scene keeps (Scene.kept) and which is read through the displacement of the volume
      class Composition(NamedTuple): linear; raw; replica; replica_left; removed_flow
      def composed(flow: np.ndarray, tail: np.ndarray | None, noise: np.ndarray, rule: SlabRule,
                   residue: float, unit: float) -> Composition              # the three cases of 3.9

- *In `acquire.py`*: the tail of a volume is a second projection of the cells above a slab,
  `project(scene, sampled, seed, volume, speckle_cv, slabs, stream="tail", above=True)` (the argument
  `above` is this package's; with it a slab takes the cells above its top that are seen, and nothing for
  a slab from the ILM); `flow` and `tail` of every volume are multiplied by `flow_factor` before the
  merge; the line `composed = preset.slabs[name].gain * flow` becomes the call of `compose.composed`;
  `Shot.raw` is the display of `raw`; the entries `signal`, `background`, `tilt`, `vignette`, `floaters`
  and `tails` leave `_WITHOUT_A_STEP`, and the tests that hold them refused become tests that they act.
- *Tests*: T-A11, T-A12, T-A16, T-A19, T-A22, the clauses on tails and background of T-A4 and T-A10;
  the bench B6 and B7 once, reported in 8.2 (B7 is known not to be met).
- *Needs*: C. The files of 10.1 (c) for T-A19, which is skipped without them.
- *Hands on*: to 7b an `acquire` whose only refused settings are `motion` and `blinks`; to 8 the noise
  level of a place for theta_S of 6.4 (`static_noise` and `noise_gain` are what `labels` calls; it makes
  no noise of its own) and the masks of the removal; to 9 every number of step 5 and 6 of the fit.

#### 7. Motion

- *Sections*: 3.5 with its paragraph on the reach of a displacement, 3.6 with offsets, the lines and
  blinks of 3.8, 3.10, 3.12 (the keys `volumes`, `strips`, `rise`, `line_gain`, `blink`,
  `displacement_um`, `doubling_um`, `limited`), T-A23.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a6_motion_strip.py` (`plan`,
  `strips`, `sampled` with offsets, as it produced the numbers of 3.5); the thin volume
  (`design/physics`) for the events, the export prototype for the kinds of lines and the texture.
- *7a, public functions* (`motion.py`; a plan is plain arrays, so that the labels can read it from the
  record of a shot):

      @dataclass(frozen=True)
      class Plan:                      # one volume
          offset_um: np.ndarray        # (lines, 2): displacement of every B-scan, x and y
          bright: np.ndarray           # (lines,): strength of the bright line of each B-scan, 0 for none
          gain: np.ndarray             # (lines,): gain of its dark line, 1 for none
          rise: np.ndarray             # (lines,): the small raise of each B-scan
          blink: np.ndarray            # (lines,) bool
          events: tuple[dict[str, Any], ...]      # what was drawn, event by event, for the record
      def reach_px(preset: Preset, beam_fwhm_um: float) -> int             # 3.5
      def plan(preset: Preset, seed: int, volume: int, motion: float, blinks: int) -> Plan
      def strips(preset: Preset, seed: int, motion: float) -> tuple[np.ndarray, np.ndarray]
          # displacement of every row and of every column of the merged picture, um
      def shifts(grid: Grid, volume: int, plan: Plan, strips: tuple[np.ndarray, np.ndarray],
                 reach: int) -> tuple[np.ndarray, np.ndarray]
          # whole fine pixels by which each A-scan of the volume reads its cells, limited to the
          # reach; and where the limit acted
      def texture(shape: tuple[int, int], seed: int, volume: int) -> np.ndarray     # 3.10
      def rise(plans: Sequence[Plan], textures: Sequence[np.ndarray]) -> np.ndarray  # 3.10, on the picture grid

  Tests on arrays, without a picture: the order and the count of the draws (a plan at `motion` 0.5 is
  the plan at 1 with smaller offsets and the same lines), the rates over 200 seeds, T-A23.
- *7b, in `acquire.py`*: `cells_at_a_scans(scene, beam_fwhm_um, volume, shifts=None)` reads displaced
  (the reference algorithm of 3.6: the three maps on the fine grid, then sampled; the kept cells of the
  undisplaced scan are used where a line is not displaced, and a test requires the same arrays);
  `flow` and `tail` of a line times the gain of its dark line, 0 in a blink band; the bright lines of
  3.10 after the smoothing; the record; `motion` and `blinks` leave `_WITHOUT_A_STEP`, and
  `test_the_nominal_scan_is_not_taken_yet` becomes the test that `acquire(scene, seed)` gives the
  nominal picture.
- *Tests*: T-A13, T-A15, T-A3 as worded (in a process of its own), the sentence on motion of T-A2, the
  seam "every scan that the randomiser draws is taken".
- *Needs*: C for 7a; 6 merged for 7b.
- *Hands on*: to 8b the offsets of every B-scan and the strips, from the record; to 9 the numbers of
  step 7; to 10 the nominal scan and every drawn scan.

#### 8. Labels

- *Sections*: 6.1 to 6.6 (and 6.7 for what `policy_large` holds), 1.2 (b), 2.3 (no policy label for a
  legacy network), 3.12.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a5_visible.py` for 6.4 (its `theta`
  and its rule, there on the picture grid); the export prototype's label module for the geometry of
  6.1 and for the exact labels; `round2/judging/sets/code/large2_rule.py` (`label_of`) for the stroke
  of the large-vessel label.
- *Public*: `LABELS`, `Policy`, `POLICIES`, `POLICY_EVIDENCE`, and

      def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
                 policies: Mapping[str, Policy] | bool = True) -> dict[str, np.ndarray]

- *8a* (after C; side by side with 6 and 7a): every label of 6.2 and 6.3, `visible` and its two
  companions for a slab without static noise and without tails (theta_S is then its floor of one grey
  level; the calls of `compose.static_noise` and of the removal clause are written against the
  signatures above and switched on when 6 is merged), the policies as data, the stand-ins of 10.1 (d).
  Tests: T-L2, T-L5, T-L6, T-L8, T-L9, T-L11 to T-L13, T-C3 and T-C8 for `labels`.
- *8b* (after 7b): 6.1 through displaced B-scans and strips, 6.6, and with 6 merged the noise level and
  the removal in 6.4. Tests: T-L1, T-L3, T-L4, T-L7, the label clauses of T-A14 and T-A17; T-L3 again on
  `plex_3mm` (R11).
- *Needs*: C; networks with names (10.1 (d)); the cached networks for T-L3.
- *Hands on*: to 10 the dictionary `LABELS` and the policy records with their tags; to 9 the rules whose
  numbers it sets.

#### 10. Data set command

- *Sections*: 7; `retina/dataset.py` for the rules of 7.4.
- *Reference*: `retina/dataset.py` (`prepared_directory`, `check_dictionary`, the README built from
  the run and tested as written); the export prototype's command for the tree.
- *Public*: `FORMAT_VERSION`, `TABLES`, `PICTURES`, `DATASET_STREAMS`, `FIXATION_SD_MM`, `other_files`,
  `check_dictionary`, `write_dataset`, `finish_dataset` (1.1), the command `octa_dataset`.
- *Now*: on networks given with `--networks` (written by a test from the stand-ins of 10.1 with
  `interchange.save` where they pass the format, else through `--legacy-networks`), with the scans that
  the chain takes at the time (before 6 and 7b: `--amount 0` with background, tails and motion off is
  the only scan, and the command says so instead of failing in the middle of a run). The tree, the
  rows, the closing step, the harness folders, README and dictionary can all be built and tested so.
- *Tests*: T-DS1 to T-DS7.
- *Needs*: 8a for the labels and their dictionary; 3 (built) for the settings of a scan; nothing of 6
  and 7 to be built, everything of them to be complete. Its run without `--networks` needs the capillary
  model in the package.
- *Hands on*: to the harness, outside the package, folders that it reads as they are (7.3); to package
  9 the command by which its fit eyes and calibration eyes are rendered; to package 11 the data sets of
  its report.

#### 9. Fit of the presets, calibration of the labels: what it waits for

It waits for three things, all of them: **(i)** networks of the capillary specification as the port
writes them, with the solve of flow (the port's work package K) and the drawn table (M), which is its
fourth wave, for the fit eyes 9000 to 9007 and the calibration eyes 9000 to 9023; **(ii)** packages 6,
7b and 8b merged, because steps 3 to 7 of the fit and the labels need the whole chain; **(iii)** the
real sets in the cache directory (ROSE-1 on request from its authors; the others public).

What of it does not wait and can be built now, by a builder who touches no file of the others:

- `vnv/octa_fit.py` with its lists of files (the parts of 4.3, the check parts among them), its
  refusals (T-F1), step 0 (reading real pictures of the fit parts with the built measures: it needs no
  network), and the joint fit of step 2 as code, on planted truths (T-F2);
- the real layouts of step 2 (`octa/forms/code/layouts.py`, `forms.py` as the reference): they are
  networks made from real pictures and need the built core only. The joint fit on real layouts could
  be run on the fit parts as soon as C is merged; what it may **enter** still waits for its rule 8 (c),
  the guard on networks of the port, and nothing is entered before;
- `vnv/octa_graders.py`: the port of the measuring instruments and of the calibration (6.7, 6.8), with
  T-G1.

Its results, when it runs: the fitted presets with `EVIDENCE` and fit reports, first A3, T3, P3, then
the 6 mm presets; the numbers of 6.5 on the training parts and the calibration of 6.7; the real numbers
of A3 measured again on the fit part (step 0); the tables of 3.7, 3.9 and 8.3 written again. Tests:
T-F1, T-F2, T-G1, T-L10.

#### 11. Report and validation: what it waits for

It waits for 9 and 10, for the capillary model in the package (the port's fifth wave, with eight report
eyes and thirty for V1 that are no fit eyes), and for the harness, which lives outside the package.
`vnv/octa_continuity.py` with T-K1 does not wait. With 11, `scene.legacy_network` and the stand-ins of
10.1 (b) and (c) leave the package, T-A18 (b), T-A19 and T-L3 are measured again on networks of the
port and their windows set again, and the documents of the package are written for the whole
instrument.

**What the packages depend on from outside**: 9 on the real sets being in the cache directory; 9 and 11
on networks of the port; 11 on the harness; 6, 8b and the first check on the files of 10.1 (b) and (c)
for four tests, which are skipped without them.

Fallbacks, decided now so that a failing step does not stop the build:

- If the noise by zones (3.9) cannot be fitted to the core of the zone and to the slope inside it
  together (step 5), K gets the saturating form with a third number per zone; then `scale_per_um`; if
  that fails too, the export prototype's form is taken (one field per slab of the software, with its
  fitted numbers and a profile in zone radii), at the price of slabs that do not share their noise.
- If the white per picture or the local background fail on more real pictures, the display falls back to
  the export prototype's per-device white and black.
- **If no candidate of the joint fit passes its three conditions** (4.3), the preset stays as it is,
  the misses of the best candidate are written into `EVIDENCE`, and the README of a data set says so.
  The build does not wait for a new mechanism (version 2 said the same of ridges, beading and grain of
  a one-volume device).
- If T-L10 finds the thin label more than 0.6 on the thick one, the thin rule is changed in work
  package 9 with a new tag (6.5).
- If the port's first networks do not pass `check_network`, or carry roles that the two lookups of 2.1
  do not find, that is a fault of one of the two specifications and is settled between them before a
  picture of such a network is used; the instrument is not bent to read it.
