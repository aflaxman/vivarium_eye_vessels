# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Vivarium (4.x) simulation of the development of the human retinal vasculature. A capillary plexus spreads from the vessels of the optic nerve head over a planar mesh of tissue sites and is remodelled by flow into one arteriole tree and one venule tree; a geometry module then gives the vessels their calibers and smooth courses. One seed is one eye, with landmarks, a nerve-head plan and traits of its own (how wide its vessels are, the size of its avascular zone, the demand of its macula). A validation harness draws a simulated eye the way an expert labels a fundus photograph and compares it with the 15 healthy eyes of the HRF dataset. A dataset command writes eyes as graphs and as masks drawn from them, for testing image-analysis algorithms.

Read `docs/model.md` (the model stage by stage, parameters, what is not modelled) and `docs/validation.md` (how realism is tested and where the model stands) before changing behaviour. The particle model that the package held before is in the git history (last complete at commit 091564c); `docs/comprehensive_review.md` says why it was replaced.

## Development Commands

### Testing
```bash
pytest                                # all tests (681), about 8 minutes
pytest tests/test_retina_engine.py    # one file
pytest tests/test_vnv_anatomy.py -k crossing
```
`tests/conftest.py` forces `SDL_VIDEODRIVER=dummy` and `MPLBACKEND=Agg`, so no test opens a window. Tests that need the HRF data are skipped when it is not cached; nothing is downloaded by the tests.

### Code Formatting and Linting
```bash
black .                   # Format code (line length: 94)
isort .                   # Sort imports (black profile)
black --check .           # Check formatting without changes
isort --check .           # Check import sorting without changes
```
The versions of black and isort are pinned in `setup.py` (`LINT_REQUIREMENTS`); CI checks both.

### Running Simulations
```bash
simulate run src/vivarium_eye_vessels/model_specifications/model_spec.yaml -o OUT
```
With a display this opens a window that stays open after the last step until it is closed. In a session without a display it runs through by itself. On a machine that has a display, `SDL_VIDEODRIVER=dummy` makes the viewer draw to memory and `vessel_visualizer.open_window: false` switches it off; either way the run ends by itself. Results: `OUT/model_spec/<time>/results/vessel_network_seed<seed>.parquet` and `.json`.

### Validation
```bash
vnv_report [MODEL_SPEC]          # anatomy scorecard and image statistics, eight seeds -> vnv_report/
vnv_contact_sheet [MODEL_SPEC]   # simulated eyes above real masks -> docs/vnv/ (overwrites)
vnv_growth_gif [MODEL_SPEC]      # animation of development -> docs/vnv/growth.gif (overwrites)
vnv_blind_panel tiles --seeds S,S --av-seeds S,S   # tiles and answer key of a blind panel; seeds nobody has seen
vnv_blind_panel score RATINGS --key KEY            # scoring of the ratings
```
Each is also `python -m vivarium_eye_vessels.vnv.<report|contact_sheet|animate|panel>`. Pass `--output-dir` or `-o` to write somewhere other than `docs/vnv/`.

### Datasets
```bash
vessel_dataset OUT                                  # seeds 2001-2012, four fields of view -> OUT/
vessel_dataset OUT --seeds 1-40,77 --fields macula_3x3mm,macula_6x6mm --no-previews
```
Also `python -m vivarium_eye_vessels.retina.dataset`. `OUT` must not exist yet or be empty, and it has to take files. `--seeds` takes numbers and ranges, `--fields` names of `dataset.FIELDS`; what is wrong with any of them is a usage error before an eye is grown.

### Artifact Generation
This sim does not use artifacts.

## Architecture

All paths below are under `src/vivarium_eye_vessels/`.

### `retina/`: the model, without Vivarium

- **plexus.py**: the growth engine. Owns the anatomy and the traits of an eye (`anatomy`), the cup and the plan of the vessels on its nerve head, the tissue mesh with its graded demand and its template of directions, the spread of the plexus, the two trees and their remodelling, and the interaction of arteries and veins. `PARAMS` holds its 124 parameters (mm, days, flow in mm^2 of tissue supplied); `parameters(params)` merges overrides and refuses unknown names.
- **geometry.py**: turns a growth state into drawable vessels: which channels are vessels, calibers from flow and from the two caliber traits of the eye (`diameter_um`), where side branches leave their trunks, elastic-rod paths, the opening of forks, artery-vein couples whose gap varies along their course, the nerve head. `GEOMETRY_PARAMS` holds its 42 parameters; `parameters(params)` and `landmarks(anat)` are public. It reads the state through the interface below only and does not change it. The same state always gives the same table: the one pseudo-random ingredient, the noise of the couples, is seeded from the landmarks and the first tissue sites of the eye.
- **network.py**: works on the node table: `generate(seed, params, geometry_params)`, `segments`, `summary`, `to_volume`, `save_network` / `load_network`, `save_volume` / `load_volume`, `provenance`. `package_version()` is the version that the installation records (`NO_VERSION` without one); `runs_as_installed()` says whether that is the version of the code that is running, which it is not for an installation in place or a run from the source.
- **dataset.py**: writes finished eyes as a dataset (`vessel_dataset`, `write_dataset(output_directory, seeds, fields, previews, params, geometry_params)`): per eye `nodes.csv`, `segments.csv`, the outline of the planned avascular zone and the node table as `network` writes it; per field of view (`FIELDS`: 3 and 6 mm about the fovea, 4.5 mm about the disc, 12 mm of the posterior pole) eight images (`IMAGES`); `eyes.csv`, `windows.csv`, a README and a data dictionary. `rasterise` computes the masks by one rule and uses no graphics library: a pixel is vessel when at least half of its 4 x 4 sub-pixel centres lie in a lumen (all that lies within the radius of a segment of its axis) or when it is a centreline pixel (the pixels that hold the nodes and, between two nodes, the pixel in which the segment crosses the middle of each column, or of each row if it runs more along y); row 0 is superior and column 0 has the smallest x; arteries and veins are drawn separately, and the diameter image holds the widest lumen that touches a pixel, in tenths of a micrometre. `TABLES`, `IMAGES` and `other_files` are the one source of the data dictionary; `check_dictionary` refuses a dataset in which a table has a column or a directory a file that the dictionary does not describe, or the reverse, and `write_dataset` then leaves it without a README. That holds for the files that the run wrote: a file that something else puts into the directory in the meantime is named in a note. `prepared_directory` makes the directory and puts a file into it before an eye is grown; `unfinished(state)` says why a state is no finished eye, and an eye whose development `max_steps` ended is refused with a `DatasetError`. It imports no Vivarium.

Engine interface: `plexus.init_state(seed, params) -> state`, `plexus.step(state) -> bool` (False once development is complete), `plexus.run(seed, params) -> state`, `geometry.vessel_nodes(state, params) -> node table`, `plexus.avascular_zone_radius(state["anat"], theta) -> radius` (mm; the outline of the planned foveal avascular zone in the directions `theta`, radians about the fovea from +x towards +y). A seed is a whole number from 0 up; a negative seed, a parameter name that `PARAMS` or `GEOMETRY_PARAMS` does not have and a list parameter of another length than its default (all but `carry_levels`, which may be empty, and `couple_waves`, which takes one value or more) raise `ValueError`, in these functions and in `network.generate`. The state is a dict; code outside the engine relies only on `state["pts"]` ((n, 2) site positions, mm), `state["trees"][ARTERY | VEIN]` (arrays over sites: `par`, `flow`, `attached`; site index `root`), `state["anat"]` (`disc`, `disc_radius`, `fovea`, `cup_radius`, `cup_center`, and under `eye` the traits of the individual eye as plain floats; the cup is a circle about `cup_center`, temporal of the centre of the disc, and reaches a little beyond the rim of the disc in about three eyes of a hundred), `state["params"]`, `state["step"]`, `state["time_days"]`, `state["done"]` and, once development is complete, `state["shared_edges_left"]` (the number of plexus edges in which a venous vessel still lies with an arterial vessel when development has closed: 0 in nearly every eye, 1 or 2 in about one eye of a hundred; nothing is cut out of a tree). Of the traits the geometry applies `caliber` (a factor on every lumen diameter) and `vein_to_artery` (a further factor on veins); `faz_radius`, `faz_oval`, `h_macula`, `couple_reach`, `cup_rel`, `vessel_origin_nasal_rel` and `rim_vessels_planned` record what the growth engine drew. The vessels of the nerve head are attached and carry flow from step 0, so the node table of step 0 is not empty. `ARTERY, VEIN = 1, 2` (`retina/__init__.py`, which documents the interface).

### `components/`: the Vivarium simulation

- **vasculature.py**: `RetinalVasculature` holds the engine state, advances it one engine step per time step and owns every column of the state table. It computes the vessel geometry at setup, then every `geometry_interval` steps (0: not on the way) and when development is complete; `vessel_nodes()` returns the table of the present step, `vessel_nodes(latest=True)` the one computed last. `VesselNetworkObserver` writes the node table (and optionally the voxel volume and snapshots) to the results directory. Both refuse at setup what they cannot use, with a message that names the entry: a name that their section does not have, a value of another kind than its default (a switch or a word for a number, a fraction for a count), a list of the wrong length. A seed is taken exactly when it is written in digits, up to the 4,300 digits that Python converts between text and numbers unless it is set otherwise: from 2^53 on a seed with a point or an exponent (`1e30`) is refused, because the floating-point number it becomes does not say which whole number was meant, and the observer refuses a seed whose result files would have names of more than 255 characters (229 digits; 220 with snapshots).
- **vessel_visualizer.py**: `VesselVisualizer`, a pygame window on the developing retina. It only reads; without a display it switches itself off.

### `vnv/`: validation

- **simulation.py**: builds the model headless (`InteractiveContext`): `build_vasculature_simulation`, `run_development`, `get_vessel_nodes`; `grow_eye(spec, seed)` grows one finished eye for a batch, without the vessel geometry of the way.
- **observation.py**: the model of camera, labeller and artery/vein labeller: `render(nodes, frame, seed)` returns the masks an expert would have drawn in the frame of one HRF photograph, as the labeller of that photograph drew (visibility threshold, brushes and raggedness per frame: `frame_info(frame)`; `pooled_labeller_params(frame)` gives the labeller pooled over the masks instead). It loses vessels in the cup of the nerve head, around the roots of the two trees, and lets them go before the rim of the field (`field_circle`); it reads the cup radius from `nodes.attrs["anat"]`. The field of view is the analytic one of the packaged frames (`DEFAULT_FIELD`), the same on every machine; the dataset's own masks are used only where `field="real"` asks for them. Its `PARAMS` are measurements, each with its evidence in a comment; the image scale is `UM_PER_NATIVE_PX` = 5.2. Because drawings differ from frame to frame, a statistic of a model is taken over several frames.
- **anatomy.py**: the anatomy scorecard (49 quantities with target, tolerance and source): `anatomy_card`, `scorecard`, `targets`; `measure_hrf_labels` makes the same measurements on the real labels, where the width of a stroke is its area over its length, a run of a curve that lies on several vessels is as wide as the widest of them, runs on one vessel that a pixel or two of background split are one crossing (`curve_crossings`, `SPLIT_RUN_PX`) and a vessel that the artery/vein label leaves unassigned belongs to the tree whose colour it joins, or counts as half an artery and half a vein where the label does not say (`tree_crossings`).
- **structure.py**: 31 image statistics (`STATISTICS`, `image_statistics`), the reference of the 15 real eyes (`reference`, `derive_reference`), and the negative controls (`CONTROLS`).
- **report.py**, **panel.py**, **contact_sheet.py**, **animate.py**: the four commands.
- **reference_data.py**: downloads and caches the HRF masks and labels (`~/.cache/vivarium_eye_vessels`, or `VEV_DATA_DIR`).
- **data/**: `hrf_frames.json`, `hrf_anatomy_reference.json`, `hrf_structure_reference.json`: measurements of the real eyes, packaged so that scoring needs no download.

### Key Vivarium Patterns (vivarium 4.x)

1. **Component Architecture**: components inherit from `vivarium.Component` and use `setup()`, `on_post_setup()`, `on_time_step_prepare()`, `on_time_step()`, `on_collect_metrics()` and `on_simulation_end()`, with `CONFIGURATION_DEFAULTS` per class. The defaults of `RetinalVasculature` are generated from `plexus.PARAMS` and `geometry.GEOMETRY_PARAMS`; a configured name that the engine does not have raises at setup, as it does in the engine itself. `plexus.dt` cannot be configured: it follows from the step size.
2. **Simulants are vessel elements**, two per tissue site (element `site` is the arterial, `n_sites + site` the venous one). Their number follows from the seed, so `population.population_size` must be 0 and `RetinalVasculature` creates them itself on the first `time_step__prepare` with `builder.population.get_simulant_creator()`.
3. **Private Columns**: `RetinalVasculature` registers all columns with `builder.population.register_initializer(..., columns=...)`, fills them with `population_view.initialize(...)` and writes the ones that changed with one `population_view.update(...)` per step. No other component writes state.
4. **Reading the model**: other components get the component with `builder.components.get_components_by_type(RetinalVasculature)` and read `vessel_nodes()`, `elements()`, `state` (read only), `development_complete` and `developmental_day`.
5. **Order within a step**: `RetinalVasculature` has `time_step_prepare_priority` and `time_step_priority` 0, so every other listener sees the state at the event time. The observer and the viewer act on `collect_metrics` and `simulation_end` (the viewer last, priority 9).
6. **Time**: one time step is one engine step. The front advance per step is `plexus.front_speed_mm_per_day` times `time.step_size`; the engine is calibrated for 0.2 mm (one day at the default speed of 0.2 mm per day) and is not invariant to the step. The component warns when the step is longer than that and when development is ended by `plexus.max_steps`.
7. **Randomness**: the engine has its own NumPy generator, seeded with `randomness.random_seed`. Vivarium's randomness streams and value pipelines are not used. `simulate run` and `network.generate(seed)` give the same eye, and tests require that.

### Data Structure

- **Element columns** (state table): `x`, `y`, `z` (mm; z is 0), `vessel_type` (1 artery, 2 vein), `parent_id` (-1 for a root or an element not perfused yet), `perfused`, `flow` (mm^2 of tissue), `pressure` (model units), `radius` (mm; NaN below vessel level and for a root that no vessel leaves; as of the last geometry computation), `arrival_day` (0 for the vessels of the nerve head).
- **Node table** (the output; a DataFrame indexed by node id): `x`, `y`, `z` (mm; fovea at the origin, disc at positive x, +y superior), `parent` (-1 for a root), `radius` (mm, of the segment from the parent to the node), `vtype` (1 artery, 2 vein; arteries first), `layer` (0), `link` (-1), `flow`, `site` (-1 for nodes inserted by the geometry). The root of each system is a row at every step. `attrs["anat"]` carries the landmarks (`disc`, `disc_radius`, `fovea`, `cup_radius`) and the traits (`eye`), `attrs["stats"]` what the geometry did and `attrs["metadata"]` the provenance; `save_network` writes them to the description file (`anatomy`, `geometry_stats`) and `load_network` restores them.
- **Invariants that tests hold**: each system is one tree with one root; no vessel crosses a vessel of its own type; no vessel is wider than its parent; within an eye the radius is a function of flow and type alone; the same seed and parameters give the same eye through `simulate run` and through `network.generate`. One seed is held as it is (`THE_EYE_OF_THE_SEED` and `THE_DEFAULT_EYE_OF_THE_SEED` in `tests/test_retina_engine.py`: seed 11 on the coarse plexus, with its outline, landmarks, trees and counts, and with the defaults, with its counts): a change that is not meant to alter the eyes must leave them, and one that is meant to measures them again. What development leaves (tissue sites, trees, flows) was the same to the last bit with every set of instructions tried (AVX-512, AVX2, SSE4.2; twelve eyes). A node table is not the same on every processor: the numerical library computes some functions of the geometry with other instructions, so its coordinates differ in their last digits and a path may be given a node more or less (one node in one of the twelve eyes). A test that compares a node table with a stored one does so on one machine, or with a tolerance.

### Configuration Management

`model_specifications/model_spec.yaml` is the one shipped model. Sections: `randomness.random_seed` (the eye), `time` (step 1 day; the end, day 320, is well after development completes: about day 230, day 193 to 266 in 220 eyes), `retinal_vasculature` (`geometry_interval`, `plexus`, `geometry`), `vessel_network_observer` (`output_directory`, `snapshot_interval`, `write_volume`, `volume_shape`, `volume_extent`) and `vessel_visualizer` (`open_window`, `window_size`, `draw_interval`, `hold_at_end`, `show`). The vessel geometry is computed at setup and every `geometry_interval` steps (30) while the eye develops because it is costly; the finished network is always current.

### Validation Rules

- There is no composite realism score and none should be added: scorecard numbers are diagnostics, and a model tuned to them has been fitted to them (`docs/validation.md`, section 5). Realism is judged by a blind panel; the judges of the four panels so far were AI vision models, not ophthalmologists or trained graders.
- A target measured on the real labels must be measured on the network by the same definition (`tests/test_vnv_anatomy.py` requires both sides to agree on synthetic trees). The two reference files were derived under the analytic field of view and say so (`field_of_view`); deriving them again gives the packaged values on any machine.
- Statistics must reject the negative controls and accept a held-out real eye (`tests/test_vnv_structure.py`).
- The observation model never adds or bends a vessel (the stroke of a wide vessel wanders about it by a pixel or so, as hand-drawn strokes do), and a network must not break, hide or dot its own vessels to look like a mask.
- The engine in the package is the one that the fourth blind panel judged, with two things changed after the panel. One default: `plexus.eye_caliber_sd`, the spread of the caliber trait between eyes, is 0.055 where the eyes of the panel had 0.07. It was calibrated on drawings so that their vessel area differs as it does between the real masks (`docs/validation.md`, section 3.7); the trees do not depend on it, and with 0.07 a seed is exactly the eye that the panel saw. The calibrated spread has not been judged by a panel. And the closing step of development: a venous vessel that cannot leave the plexus edge of an arterial vessel stays where it is (`shared_edges_left`), where it was cut off with everything it drains, which cost about one eye in a hundred a part of its venous tree (`docs/model.md`, section 4.7). No eye of the panel had such a vessel, and an eye without one has the vessels that it had before, to the last digit; where a vein left such an edge in that step, the venous pressure of the state is now the one of the rules of development (seed 103 is such an eye). The observation model is the one of that panel but for the image scale (5.2 um per pixel where the panel had 5.3), parameters since rounded to pixels, the field of view, which is the analytic one, and the rule of the rim, which no longer keeps vessels out of the orientation tab of the field (`docs/validation.md`, sections 2.3 and 6.3). An equivalence with the judged engine or camera model holds only where these changes do not act. `docs/validation.md`, section 4.8, lists what gave the eyes away, and `docs/model.md`, section 10, the known differences from real eyes.

### Dataset Rules

- The layout of a dataset is format version 1 (`dataset.FORMAT_VERSION`): file names, columns, units, pixel values and the rule of the masks. A change to any of them is a new version, and the data dictionary in `retina/dataset.py` changes with it.
- A mask is the rule applied to the graph and nothing else: `tests/test_retina_dataset.py` compares what is drawn with the rule evaluated pixel by pixel, on random vessels and on the files of a dataset. Nothing is drawn with the line or polygon routines of a graphics library: their lines cut coordinates off to whole pixels and are narrower or wider than asked according to their direction.
- The images are computed from the node table at full precision, in a field about its centre at full precision. The tables are rounded (`TABLE_DECIMALS`, `DIAMETER_DECIMALS`), the centre of a field in `windows.csv` among them, so a test that looks for the pixel of a node takes the centre from the description of the eye (`native/vessel_network.json`), not from `windows.csv`.
- Every number in the README of a dataset is computed from the run or from the constants of the module. It names the version of the package without its local part (which holds a commit in a build between releases), says so where the version is not that of the code that ran, and carries no address of a repository and no commit.
- What a recipient computes with is tested as it is written: the formulas and the lines of code of the README are run, and the codes, units and divisors of the data dictionary are read from its sentences and held against the files. A change to one of these texts that the data do not bear fails a test.
- The masks are geometry, not images of a device, and hold one layer of arterioles and venules without capillaries; the README of every dataset says so, and what else the data are not. Every eye of a dataset is a finished eye.

### Data Use Rules

The ROSE and ROSE-O datasets (en face OCT angiograms of the macula with expert labels of vessels, avascular zone and junctions: Ma et al. 2021, Hao et al. 2022; doi:10.5281/zenodo.12775880) are released by their authors on request, "for academic research use only". Access was asked for as a calibration target for simulated vascular data that train machine-learning methods. They are used for that and for nothing else: measurement, calibration, and tests of methods that were trained on simulated images. These rules have no exception:

- No ROSE image or label enters the repository, the package, a dataset that the package makes, or anything public, as a file or as part of a figure. `.gitignore` names the archives and their directories; that is a safety net, not the rule.
- Numbers measured on ROSE (statistics, calibrated parameters, the scores of a test) may be published, with a citation of the dataset.
- Network weights trained or fine-tuned on ROSE are not distributed.
- Commercial use, by anyone, needs the permission of the dataset's authors.
- The package never downloads ROSE: whoever needs it asks its authors for it, and it is read from the cache directory (`~/.cache/vivarium_eye_vessels`, or `VEV_DATA_DIR`). Tests that need it are skipped where it is absent.

`docs/validation.md`, section 1, gives the sources of these terms.

### Packaging

Versions come from git tags (setuptools_scm). `python_versions.json` drives `python_requires`, the CI matrix and the version line of `README.rst` (`update_readme.py`, which rewrites `python=X.Y` and the line `Supported Python versions: ...`). Non-Python files that the package reads must be in `PACKAGE_DATA` (`setup.py`) and `MANIFEST.in`; `tests/test_packaging.py` checks that, that every import is a declared requirement and that every console script of `CONSOLE_SCRIPTS` starts. CI (`.github/workflows/build.yml`) runs lint and tests on every supported Python and a `simulate run` of the shipped specification from a built wheel.

### Code Style

- Python 3.11, 3.12 and 3.13 support
- Type hints required for all functions and methods
- Black formatting (94 character line length)
- Sparse comments only for complex operations
- Descriptive variable and function names to minimize comment needs
