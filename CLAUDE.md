# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Vivarium (4.x) simulation of the development of the human retinal vasculature. A capillary plexus spreads from the optic nerve head over a planar mesh of tissue sites and is remodelled by flow into one arteriole tree and one venule tree; a geometry module then gives the vessels their calibers and smooth courses. One seed is one eye. A validation harness draws a simulated eye the way an expert labels a fundus photograph and compares it with the 15 healthy eyes of the HRF dataset.

Read `docs/model.md` (the model stage by stage, parameters, what is not modelled) and `docs/validation.md` (how realism is tested and where the model stands) before changing behaviour. The particle model that the package held before is in the git history (last complete at commit 091564c); `docs/comprehensive_review.md` says why it was replaced.

## Development Commands

### Testing
```bash
pytest                                # all tests (447), about 5 minutes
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
vnv_blind_panel tiles | score    # tiles and answer key for a blind panel; scoring of ratings
```
Each is also `python -m vivarium_eye_vessels.vnv.<report|contact_sheet|animate|panel>`. Pass `--output-dir` or `-o` to write somewhere other than `docs/vnv/`.

### Artifact Generation
This sim does not use artifacts.

## Architecture

All paths below are under `src/vivarium_eye_vessels/`.

### `retina/`: the model, without Vivarium

- **plexus.py**: the growth engine. Owns the anatomy of an eye, the tissue mesh, the spread of the plexus, the two trees and their remodelling, and the interaction of arteries and veins. `PARAMS` holds its 87 parameters (mm, days, flow in mm^2 of tissue supplied).
- **geometry.py**: turns a growth state into drawable vessels: which channels are vessels, calibers from flow (`diameter_um`), where side branches leave their trunks, elastic-rod paths, artery-vein couples. `GEOMETRY_PARAMS` holds its 29 parameters. It reads the state through the interface below only, draws no random numbers and does not change the state.
- **network.py**: works on the node table: `generate(seed, params, geometry_params)`, `segments`, `summary`, `to_volume`, `save_network` / `load_network`, `save_volume` / `load_volume`, `provenance`.

Engine interface: `plexus.init_state(seed, params) -> state`, `plexus.step(state) -> bool` (False once development is complete), `plexus.run(seed, params) -> state`, `geometry.vessel_nodes(state, params) -> node table`. The state is a dict; code outside the engine relies only on `state["pts"]` ((n, 2) site positions, mm), `state["trees"][ARTERY | VEIN]` (arrays over sites: `par`, `flow`, `attached`; site index `root`), `state["anat"]` (`disc`, `disc_radius`, `fovea`), `state["params"]`, `state["step"]`, `state["time_days"]`, `state["done"]`. `ARTERY, VEIN = 1, 2` (`retina/__init__.py`, which documents the interface).

### `components/`: the Vivarium simulation

- **vasculature.py**: `RetinalVasculature` holds the engine state, advances it one engine step per time step and owns every column of the state table. `VesselNetworkObserver` writes the node table (and optionally the voxel volume and snapshots) to the results directory.
- **vessel_visualizer.py**: `VesselVisualizer`, a pygame window on the developing retina. It only reads; without a display it switches itself off.

### `vnv/`: validation

- **simulation.py**: builds the model headless (`InteractiveContext`): `build_vasculature_simulation`, `run_development`, `get_vessel_nodes`.
- **observation.py**: the model of camera, labeller and artery/vein labeller: `render(nodes, frame, seed)` returns the masks an expert would have drawn in the frame of one HRF photograph. Its `PARAMS` are measurements, each with its evidence in a comment; the image scale is `UM_PER_NATIVE_PX` = 5.2.
- **anatomy.py**: the anatomy scorecard (49 quantities with target, tolerance and source): `anatomy_card`, `scorecard`, `targets`; `measure_hrf_labels` makes the same measurements on the real labels.
- **structure.py**: 31 image statistics (`STATISTICS`, `image_statistics`), the reference of the 15 real eyes (`reference`, `derive_reference`), and the negative controls (`CONTROLS`).
- **report.py**, **panel.py**, **contact_sheet.py**, **animate.py**: the four commands.
- **reference_data.py**: downloads and caches the HRF masks and labels (`~/.cache/vivarium_eye_vessels`, or `VEV_DATA_DIR`).
- **data/**: `hrf_frames.json`, `hrf_anatomy_reference.json`, `hrf_structure_reference.json`: measurements of the real eyes, packaged so that scoring needs no download.

### Key Vivarium Patterns (vivarium 4.x)

1. **Component Architecture**: components inherit from `vivarium.Component` and use `setup()`, `on_post_setup()`, `on_time_step_prepare()`, `on_time_step()`, `on_collect_metrics()` and `on_simulation_end()`, with `CONFIGURATION_DEFAULTS` per class. The defaults of `RetinalVasculature` are generated from `plexus.PARAMS` and `geometry.GEOMETRY_PARAMS`; a configured name that the engine does not have raises at setup (the engine itself ignores unknown names, so `network.generate` does not catch a misspelt parameter).
2. **Simulants are vessel elements**, two per tissue site (element `site` is the arterial, `n_sites + site` the venous one). Their number follows from the seed, so `population.population_size` must be 0 and `RetinalVasculature` creates them itself on the first `time_step__prepare` with `builder.population.get_simulant_creator()`.
3. **Private Columns**: `RetinalVasculature` registers all columns with `builder.population.register_initializer(..., columns=...)`, fills them with `population_view.initialize(...)` and writes the ones that changed with one `population_view.update(...)` per step. No other component writes state.
4. **Reading the model**: other components get the component with `builder.components.get_components_by_type(RetinalVasculature)` and read `vessel_nodes()`, `elements()`, `state` (read only), `development_complete` and `developmental_day`.
5. **Order within a step**: `RetinalVasculature` has `time_step_prepare_priority` and `time_step_priority` 0, so every other listener sees the state at the event time. The observer and the viewer act on `collect_metrics` and `simulation_end` (the viewer last, priority 9).
6. **Time**: one time step is one engine step. The front advance per step is `plexus.front_speed_mm_per_day` times `time.step_size`; the engine is calibrated for 0.2 mm (8/9 day at the default speed) and is not invariant to the step.
7. **Randomness**: the engine has its own NumPy generator, seeded with `randomness.random_seed`. Vivarium's randomness streams and value pipelines are not used. `simulate run` and `network.generate(seed)` give the same eye, and tests require that.

### Data Structure

- **Element columns** (state table): `x`, `y`, `z` (mm; z is 0), `vessel_type` (1 artery, 2 vein), `parent_id` (-1 for a root or an element not perfused yet), `perfused`, `flow` (mm^2 of tissue), `pressure` (model units), `radius` (mm; NaN below vessel level; as of the last geometry computation), `arrival_day`.
- **Node table** (the output; a DataFrame indexed by node id): `x`, `y`, `z` (mm; fovea at the origin, disc at positive x, +y superior), `parent` (-1 for a root), `radius` (mm, of the segment from the parent to the node), `vtype` (1 artery, 2 vein; arteries first), `layer` (0), `link` (-1), `flow`, `site` (-1 for nodes inserted by the geometry). `attrs["anat"]`, `attrs["stats"]` and `attrs["metadata"]` carry landmarks, geometry statistics and provenance.
- **Invariants that tests hold**: each system is one tree with one root; no vessel crosses a vessel of its own type; no vessel is wider than its parent; the radius is a function of flow and type alone.

### Configuration Management

`model_specifications/model_spec.yaml` is the one shipped model. Sections: `randomness.random_seed` (the eye), `time` (step 8/9 day; the end is well after development completes), `retinal_vasculature` (`geometry_interval`, `plexus`, `geometry`), `vessel_network_observer` (`output_directory`, `snapshot_interval`, `write_volume`, `volume_shape`, `volume_extent`) and `vessel_visualizer` (`open_window`, `window_size`, `draw_interval`, `hold_at_end`, `show`). The vessel geometry is computed every `geometry_interval` steps while the eye develops because it is costly; the finished network is always current.

### Validation Rules

- There is no composite realism score and none should be added: scorecard numbers are diagnostics, and a model tuned to them has been fitted to them (`docs/validation.md`, section 5). Realism is judged by a blind panel.
- A target measured on the real labels must be measured on the network by the same definition (`tests/test_vnv_anatomy.py` requires both sides to agree on synthetic trees).
- Statistics must reject the negative controls and accept a held-out real eye (`tests/test_vnv_structure.py`).
- The observation model never adds, moves or bends a vessel, and a network must not break or dot its own vessels to look like a mask.

### Packaging

Versions come from git tags (setuptools_scm). `python_versions.json` drives `python_requires`, the CI matrix and the version line of `README.rst` (`update_readme.py`, which rewrites `python=X.Y` and the line `Supported Python versions: ...`). Non-Python files that the package reads must be in `PACKAGE_DATA` (`setup.py`) and `MANIFEST.in`; `tests/test_packaging.py` checks that, and that every import is a declared requirement. CI (`.github/workflows/build.yml`) runs lint and tests on every supported Python and a `simulate run` of the shipped specification from a built wheel.

### Code Style

- Python 3.11, 3.12 and 3.13 support
- Type hints required for all functions and methods
- Black formatting (94 character line length)
- Sparse comments only for complex operations
- Descriptive variable and function names to minimize comment needs
