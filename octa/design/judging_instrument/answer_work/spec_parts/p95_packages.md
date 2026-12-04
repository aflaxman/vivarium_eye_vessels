## 10. Work packages

### 10.1 The networks to build and check on, until the capillary model is in the package

Three things, in the order of how much they can be relied on. All paths are under
`scratchpad/octa/design/`, a scratch directory that a restart or a clean-up can clear: **before work
package 5 starts, the files of (b) and (c) are copied into the cache directory**
(`~/.cache/vivarium_eye_vessels/octa_gate/`, or `VEV_DATA_DIR`), and the tests look for them there
(risk R19).

**(a) The synthetic network of the first checkpoint**, which a test builds; it needs no file. Lengths in
mm, angles in degrees from +x towards +y. The reference is `gate_network()` in
`judging_instrument/answer_work/scripts/a7_gate.py`.

- Capillaries (radius 0.00325, depth 0.030, kind 3, bed 0, role 9): two families of parallel straight
  lines, at 20 and at 110 degrees, 0.120 apart, the lines of a family at the signed distances (m + 0.5) x
  0.120 from the origin along the normal (-sin, cos) of its direction, m = -24 ... 23. Nodes along a line
  every 0.010 from -2.8 to +2.8, counted from the foot of the perpendicular from the origin. A piece
  between two consecutive nodes is kept when both nodes lie in the square |x|, |y| <= 1.9 and its middle
  lies at least 0.30 from the origin.
- Wide vessels (radius 0.030, depth 0.040, role 0, bed 1; kinds 1, 2, 1): three straight lines, through
  (0, 0.95) at 8 degrees, through (0, -0.85) at -6 degrees and through (-1.0, 0) at 96 degrees; nodes
  every 0.010 from -2.8 to +2.8 along each, counted from the named point; a piece is kept when both nodes
  lie in the square.
- `speed` NaN, `strand` and `tree_segment` -1; meta: `format_version` 1, `field` centre (0, 0), side 3.0,
  margin 0.4, `anat` with `fovea` (0, 0), `avascular_zone` with a circle of radius 0.30 as `outline_mm`;
  flat surfaces at the depths of 2.3. 24,722 pieces.

**(b) Three networks of the designs as the measuring judge cached them** (`judging_instrument/work/nets/`;
bed-coded depths; three files each, no layer file; read through `legacy_network`, 2.3). MD5 of nodes,
segments and JSON:

| Network | `_nodes.parquet` | `_segments.parquet` | `.json` |
|---|---|---|---|
| `mesh_2001_3` | 520ab22e607ce6aeeb6bb0f3a88aa129 | 4ea9fc2ade4453fa9e54472edd079ad0 | 072e2d223043118e5d4994668c0c3f91 |
| `units_2001_3` | cb2e96ab07df798ad74ffce1809522ed | 7cfc93f9ee5e2a0dc23e86ed2979f22a | e44cc774b792dd32ffdc3093065b6f89 |
| `growth_2001_3` | e43b912e21d9102c686d26c1ab23ec73 | ce3d335d656be60798d868e9da9ee2d0 | e6954524dd3c86adcfaf9d4af1cda4a9 |

**(c) Networks of the units design with their own depths and a layer file** (`units/networks/`; four files
each; the layer file is of before version 2 of the capillary specification; read through
`legacy_network(..., layer_grid=...)`, 2.3): `2001_fovea6mm` for the 6 mm check (T-A19; layers
df4e7523caaee8520751a3aa658259c5, nodes 2250d727a7929e38448651f93db6c0c4, segments
b88fdca02e168d0b4c730ae20864955e, JSON 65fc53738c9b018348a2dcd0aa5c048e), and `2001_fovea3mm` and
`57_fovea3mm`, on which the tables of 3.7 and 3.9 were made.

None of the three is a network of the capillary specification. Work packages 9 and 11 need those.

### 10.2 The packages

In an order that can be built. "After" names what has to exist; packages without a common "after" can be
built at the same time.

| # | Package | Files | Input | Output | Tests | After |
|---|---|---|---|---|---|---|
| 0 | Measures | `vnv/octa_measures.py`, `tests/test_vnv_octa_measures.py` | the judge's `measures.py`, `measure_run.py`, `insitu.py`, `bench.py`, `test_measures.py`, the engineering judge's `label_measures.py` and the piece reader of `answer_work/scripts/pieces_lib.py` (copied, same definitions); 8.1 | the functions of 8.1, the tolerance rule, phantoms | T-M1 to T-M4 | - |
| 1 | Presets and surfaces | `octa/presets.py`, `octa/surfaces.py`, tests | the tables of sections 3 and 4; 2.2 | six presets with `EVIDENCE`; `overlap_b`, `looks_gain`, `plateau_gain`; `Surfaces`, `slab_bounds` | T-P1 to T-P5, T-S1, T-S2 | - |
| 2 | Raster | `octa/raster.py`, tests | 3.2, 6.3; `answer_work/scripts/chain2.py` (`occupancy_looks` with `cap=True`) as the reference, `a10_ramp.py` for T-R1 | occupancy and looks by cell, vectorised over segments; coverage by kind and bed; lines, strokes | T-R1 to T-R4 | - |
| 3 | Randomiser | `octa/randomise.py`, tests | 5.1, 5.3 | `Acquisition`, `QUIET`, `draw` | T-D1 to T-D4 | 1 |
| 4 | Scene | `octa/scene.py`, tests | 2.1, 2.3, 3.1, 3.3 | `check_network`, `legacy_network`, `build_scene`, counts, notes, the two caches | T-C1 to T-C8 | 1, 2 |
| 5 | Core of the acquisition | `octa/acquire.py`, tests | 3.4, 3.6 without offsets, 3.7, merging and smoothing of 3.8, 3.11, 3.12; `chain2.py` (`signals_looks`, `seen_looks`, `project_looks`) as the reference | `acquire`, `Shot`; the first checkpoint; the bench B1 to B5 once, reported | T-A1 to T-A10, T-A14, T-A17, T-A18 | 4 |
| 6 | Noise, tails, removal, reflectance | `octa/acquire.py` | 3.8, 3.9, 5.2; `a4_compose.py` as the reference | the full composition; `shot.raw`; closes with the 6 mm check | T-A11, T-A12, T-A16, T-A19 | 5 |
| 7 | Motion | `octa/acquire.py` | 3.5, 3.6 with offsets, 3.10; `a6_motion_strip.py` as the reference for strips | events, strips, displaced sampling, lines, blinks | T-A13, T-A15, T-A3 | 5 |
| 8 | Labels | `octa/labels.py`, tests | section 6; `a5_visible.py` as the reference for 6.4 | `labels`, `LABELS`; policy rules with start values | T-L1 to T-L9 | 5; T-L1 and T-L7 need 7 |
| 9 | Fit of the presets and of the label rules | `vnv/octa_fit.py`, command `vnv_octa_fit`, test | 4.3; real sets in the cache, development parts only; fit eyes | fitted presets with `EVIDENCE`, fit reports; first A3, T3, P3, then the 6 mm presets; the numbers of 6.5 on the training parts; the real numbers of A3 measured again on the development parts | T-F1, T-L10; the tables of 3.7, 3.9 and 8.3 as the result | 0, 6, 7, 8, the capillary model |
| 10 | Data set command | `octa/dataset.py`, `setup.py`, tests | section 7; `retina/dataset.py` for the rules of 7.4 | `octa_dataset`, the tree, the closing step, the harness folders, README and dictionary | T-DS1 to T-DS6 | 3, 8 |
| 11 | Report and validation | `vnv/octa_report.py`, command `vnv_octa_report`, `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | section 8; eight eyes of the capillary model (thirty for V1); real sets | the tables of section 8 real against rendered on eight eyes; the spread V1; a blind panel; the harness in its development mode on the three sets | - | 9, 10 |

At once: 0, 1, 2. Then 3 and 4. Then 5, the checkpoint: if T-A18 (a) is not met, nothing after it is
started; (b) is run as soon as the networks are in the cache. Then 6, 7 and 8 side by side (6 and 7 both
edit `acquire.py`: one person, or two with the composition of 3.9 and the plan of 3.5 as separate
functions). 10 can start with 8. 9 and 11 wait for the capillary model.

What the packages depend on from outside: package 9 on the real sets being in the cache directory (ROSE-1
on request from its authors, the others public); packages 9 and 11 on networks of the capillary
specification with the layer file of its version 2; package 11 on the harness, which lives outside the
package; packages 5, 6 and 8 on the files of 10.1 (b) and (c) for three of their tests, which are skipped
without them.

Fallbacks, decided now so that a failing step does not stop the build:

- If the noise by zones (3.9) cannot be fitted to the core of the zone and to the ring together (step 5),
  K gets the saturating form with a third number per zone; if that fails too, the export prototype's form
  is taken (one field per slab of the software, with its fitted numbers and a profile in zone radii), at
  the price of slabs that do not share their noise.
- If the white per picture or the local background fail on more real pictures, the display falls back to
  the export prototype's per-device white and black.
- If fit step 2 cannot bring ridges, beading and grain of a one-volume device within tolerance together
  (it is not expected to: 3.7), the preset is frozen at the least sum of squared misses, the three misses
  are written into `EVIDENCE`, and the data set's README says so. The build does not wait for a new
  mechanism.
- If T-L10 finds the thin label more than 0.6 inside the thick one, the thin rule is changed in work
  package 9 with a new tag (6.5).
