# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code), and to whoever else works in this repository. It is read whole at the start of every session, so it stays below 35,000 bytes, which a test holds. It says what is where, what a change must not break and what is not to be done, and names the section that has the rest: `docs/model.md` describes the model and the instrument, `docs/validation.md` the real data, the measurements, the blind readings and how each is repeated, and the docstring of a module says what the module gives and what it refuses. Read the section named before you change what it describes, and change it with the code.

## What the package is

A Vivarium (4.x) simulation of the development of the human retinal vasculature, with what is built on its eyes and what is pictured of them. One seed is one healthy eye.

1. **The eye** (`docs/model.md`, 1 to 8). A capillary plexus spreads from the vessels of the optic nerve head over a planar mesh of tissue sites and is remodelled by flow into one arteriole tree and one venule tree; a geometry module gives the vessels their calibers and courses. The result is the *node table*.
2. **A field with its capillary beds** (`docs/model.md`, 12). On a finished eye a square field is built in depth: the drawn arterioles and venules, each at its depth, and four beds between them (0 nerve fibre layer, 1 superficial, 2 intermediate, 3 deep), as a *network* of straight pieces in an exchange format. With `side_trees` 0, the default of their parameters, the beds 1 to 3 are grown by a rule that was built and measured outside the package, with a generator that the tests call the *prototype*. With `side_trees` 1 the drawn vessels branch on down to capillaries and these beds are laid in lines (12.15); `octa_dataset` and the shipped model specification ask for that. The bed 0 is a first rule with known faults (12.10).
3. **A model of an OCT angiography (OCTA) instrument** (`docs/model.md`, 13). It takes a network and gives the en face pictures that a device makes of it, by one of seven presets; the labels of a picture, drawn from the network and never detected in the picture; and the truth in depth of a scene. `octa_dataset` writes data sets of all that.
4. **The validation** (`docs/validation.md`): scorecards and blind panels for the eyes, measurements row by row for the beds, one code that measures real and rendered OCTA pictures alike.

How real it looks: every reader was an AI vision model, none an ophthalmologist or trained grader. Drawn as an expert labels a fundus photograph, the eyes were rated 5.7 of 10 in the last of four blind panels, masks of real eyes 7.7 (`docs/validation.md`, 4). The numbers of the side trees, the lines and `plex_3mm_matched` were chosen against published pictures of 3 mm at the fovea, five of the superficial and four of the deep slab; side by side readers still see two kinds: in the last tests (eyes picked for the size of their dark middle) they called 24 of 36 simulated superficial pictures real and 7 of 24 published ones, and 56 of 60 calls of the deep slab were right (`docs/validation.md`, 7.9). No reader has judged another field. The instrument is not validated: no preset is fitted on a set of scans of its device and held against others, and no rule of a label is calibrated (`docs/validation.md`, 7.7). What is not modelled and what differs from real eyes and pictures: `docs/model.md`, 9, 10, 12.14, 12.15 and 13.10.

The model that the package held before is in the git history (last complete at 091564c); `docs/comprehensive_review.md` says why it was replaced.

## Commands

### Tests
```bash
pip install -e ".[dev]"  # the package in place, with pytest, black and isort
pytest  # all tests (5783): about an hour on four cores that other jobs share
pytest tests/test_retina_engine.py  # one file
pytest tests/test_octa_*.py tests/test_vnv_octa_*.py  # the OCTA instrument and its measures (2204): half an hour
```
- As one process the suite holds up to 2.8 GB. Where a process may take 2 GB, run it as three: the last command above, `pytest tests/test_vnv_*.py --deselect tests/test_vnv_octa_continuity.py --deselect tests/test_vnv_octa_measures.py` (449 tests) and `pytest tests --ignore-glob='tests/test_octa_*' --ignore-glob='tests/test_vnv_*'` (3130 tests). `tests/test_documents.py` collects the three as they stand here.
- After a change run the file of the module (`tests/test_<package>_<module>.py`), the seams (`tests/test_retina_bed_modules.py`, `tests/test_octa_package.py`) and `tests/test_documents.py`; before it is handed on, all.
- No test downloads anything, opens a window or writes into the data directory (`~/.cache/vivarium_eye_vessels`, or `VEV_DATA_DIR`). About 140 tests need data that is not distributed (the HRF masks, the networks of `octa_gate/` and `capillary_networks/`, the reference of the beds in `capillary_reference/`) and are skipped without it, each with its reason; those that run the prototype also need `networkx`, which the package does not require. The build runs the suite with an empty data directory.
- Vivarium sets numpy to raise for the whole process when it is imported, underflow included, and pytest imports every test file first. Code that means 0 or NaN there wraps that arithmetic in `np.errstate`. The test files of the instrument, the side trees, the crowns and the lines set numpy to raise for themselves (`numpy_raises`); another file that passes alone can fail in a run of all.
- No test may fail for want of AVX-512 or for another numpy. A pin holds what does not hang on the numerical environment, counts with a tolerance, or asks for bytes only where numbers are computed as where it was made (`docs/model.md`, 12.13).
- What test files share lies in `tests/conftest.py` (the grown eyes of the seeds 11 and 12 and the fields of 12, for the session), `tests/octa_helpers.py`, `tests/octa_presets_noncommercial.py` and `tests/reference/`. No test file of the instrument imports another. A test of memory runs its subject in a process of its own (`conftest.PEAK_OF_A_PROCESS`). Of two tests of one name in a file pytest runs the second only.

### Format, run, write, measure
```bash
black . && isort .                    # line length 94; the versions are pinned in setup.py, the build checks both
simulate run src/vivarium_eye_vessels/model_specifications/model_spec.yaml -o OUT   # one eye, 12 s

vessel_dataset OUT --seeds 2001-2012  # eyes as graphs and as masks in four fields of view
octa_dataset OUT --eyes 0-9           # grows the eyes, with side trees; scans of 3 mm at the fovea, plex_3mm_matched
octa_dataset OUT --eyes 0-99 --presets plex_3mm,plex_6mm --fields fovea,disc --networks DIR   # networks that are given
octa_dataset OUT --finish             # the closing step alone

vnv_report [MODEL_SPEC]               # scorecard and image statistics of eight seeds -> vnv_report/
vnv_contact_sheet [MODEL_SPEC]        # and vnv_growth_gif: the figures of docs/vnv/, which they overwrite
vnv_blind_panel tiles --seeds S,S --av-seeds S,S     # then: vnv_blind_panel score RATINGS --key KEY
vnv_capillary_report                  # the beds of eight eyes, without side trees, row by row; 75 minutes
```
- `simulate run` opens a window where there is a display and waits until it is closed; `SDL_VIDEODRIVER=dummy` or `vessel_visualizer.open_window: false` lets it run through. It writes `vessel_network_seed<seed>.parquet` and `.json`, and four files for every field that `vessel_network_observer.capillary_fields` lists; the shipped specification lists none.
- `octa_dataset` takes parameters from a YAML file (`--params`; its sections are `plexus`, `geometry`, `layers`, `capillaries`, `presets`, `randomise` and `labels`): `capillaries: {side_trees: 0}` gives the older bed. `OUT` does not exist yet, is empty, or holds a data set with the same settings, which is taken up again; several commands with eyes of their own may fill one `OUT`, each with `--no-finish` (`docs/model.md`, 13.8).
- What the commands write is data and stays out of the repository (`.gitignore` names the default directories). An eye takes 7 s, a field of 3 mm 10 to 15 s without side trees and one to two minutes with them; it holds 0.4 to 0.7 GB (`docs/model.md`, 11, 12.11 and 13.11).

## Where things are

Paths are under `src/vivarium_eye_vessels/`. The docstrings of `retina/__init__.py`, `octa/__init__.py` and `vnv/__init__.py` say more of every module, and `README.rst` has the lines of Python from a seed to a network and on to a picture with its labels.

**`retina/`, the model**, imports no Vivarium and nothing of `octa/`, `vnv/` or `components/`. Four modules make the eye and import none of the beds:

- `plexus.py`: the growth engine: anatomy and traits of an eye, the nerve head, the tissue mesh, the spread of the plexus, the two trees and their remodelling (`init_state`, `step`, `run`).
- `geometry.py`: a growth state becomes a node table: calibers, courses, forks, artery-vein couples (`vessel_nodes`).
- `network.py`: works on the node table: `generate(seed)`, files, voxel volume, provenance.
- `dataset.py`: `vessel_dataset`: tables and masks of finished eyes.

Fifteen build the beds of a field. They stand on each other in this order, and none imports one below it (`tests/test_retina_bed_modules.py` reads the imports):

- `doors.py`: what the numbers of a rule may be.
- `tissue.py`: random numbers that are fixed in the tissue of an eye: hashes, jittered lattices, smooth noise, and `STREAMS`, a number for every use.
- `layers.py`: the layers of the retina of one eye, its avascular zone, where each bed lies and how much of it is asked for, the depth of a drawn vessel.
- `hemo.py`: viscosity, Poiseuille's law, the pressures of a network.
- `interchange.py`: the exchange format of a network: `save`, `load`, `validate`; its roles, columns and keys are constants.
- `bed_params.py`: the parameters of the beds, `PARAMS`.
- `beds.py`: the growth of one bed in a plane.
- `side_trees.py`: the branches by which drawn vessels go on down to capillaries, grown once for an eye.
- `crowns.py`: small venule trees at the feet of the collecting venules, by which a deep bed in lines drains.
- `lines.py`: a bed laid in lines, fine vessels at an even distance.
- `wiring.py`: the plan of an eye: what a network draws of the node table, by one of three rules, and which beds the end of a vessel feeds or drains.
- `fields.py`: what the beds read of an eye in one box.
- `nerve_fibre.py`: the bed of the nerve fibre layer, behind an interface through which it can be exchanged.
- `places.py`: where the vessels of the plan meet the beds, and the removal of dead branches.
- `capillaries.py`: one field: `network(state, nodes, centre, side, params)`. It alone imports `side_trees`, `crowns` and `lines`. It reads their parameters, `wiring.py` those of the drawn vessels, `fields.py` and `places.py` none.

**`octa/`, the instrument**, imports no Vivarium, and of `retina/` the exchange format alone, but for `dataset.py`:

- `presets.py`: the seven devices as numbers, each number with its evidence; `presets_noncommercial.py`: the three of them that carry a notice.
- `surfaces.py`: the surfaces between the layers, and the cut of a slab; `raster.py`: pieces drawn on a grid, with numpy alone.
- `scene.py`: all of a picture that no single scan changes; `randomise.py`: the settings of a scan, their random draws, and the streams of the whole instrument.
- `motion.py`, `compose.py`, `acquire.py`: one scan: what the eye moved, what lies beside the flow of a slab, and the chain from the depth cells to the exported picture.
- `labels.py`: the labels of a shot; `tubes.py` and `truth.py`: the truth in depth of a scene.
- `dataset.py`: `octa_dataset`. It alone loads the growth engine and the beds, by their names, where it grows eyes.

**`vnv/`, the validation**: `simulation.py` (a specification run without a window), `observation.py` (an eye drawn as an expert labels a photograph), `anatomy.py` and `structure.py` (the two scorecards), `report.py`, `panel.py`, `contact_sheet.py`, `animate.py` (their commands), `reference_data.py` (downloads and caches HRF), `capillary_anatomy.py` and `capillary_report.py` (the beds), `octa_measures.py` and `octa_continuity.py` (an OCTA picture; they take arrays, open no file and read nothing of `octa/`). `data/` holds measurements of the 15 real eyes. The instrument loads nothing of `vnv/`.

**`components/`** is the simulation: `vasculature.py` (`RetinalVasculature`, `VesselNetworkObserver`) and `vessel_visualizer.py`, which only reads. `model_specifications/model_spec.yaml` is the one shipped model.

**`tests/reference/`** holds the grown beds to their prototype; `docs/model.md`, 12.13, says what is held, and its `__init__.py` how the reference is made again.

## Interfaces and conventions

- **Frame and units.** Places are mm in the frame of the node table: the fovea is the origin, the disc lies at positive x, +y is superior. A depth is counted downward from the inner limiting membrane of the layer model at that place. Lengths are mm in `retina/` and um in `octa/` unless a name or a docstring says otherwise (`_mm`, `_um`, `_px`; the parameters of the layers are um where anatomy is). A box is x0, x1, y0, y1. Row 0 of a picture is superior and column 0 has the smallest x. `ARTERY, VEIN = 1, 2`; a capillary has the kind 3.
- **Seeds** are whole numbers from 0 up, of any size, for an eye as for a scan; anything else is refused.
- **Parameters** stand in one dictionary for each model: `plexus.PARAMS`, `geometry.GEOMETRY_PARAMS`, `layers.LAYER_PARAMS`, `bed_params.PARAMS`, the sections `plexus`, `geometry`, `layers` and `capillaries` of a specification. `parameters(params)` merges overrides and refuses an unknown name and a list of another length; for the layers and the beds, and in every section of a specification, a value of another kind than its default as well. No number is kept twice.
- **The growth state** is a dict. Code outside the engine reads the entries that the docstring of `retina/__init__.py` lists, and no other, and changes none.
- **The node table** has a row for every node; `parent` and the row are the two ends of a segment, `radius` is its lumen radius in mm, `vtype` its kind, `site` its tissue site or -1. Within a tree the rows stand in no order: about one in four stands before its parent. `z` and `layer` are 0: depth is in a network (`docs/model.md`, 8).
- **A network** is `PREFIX_nodes.parquet`, `_segments.parquet`, `_layers.npz` and `.json` (`docs/model.md`, 12.4). Kind and bed follow from the role of a piece, never from its lumen. A role is found through the tables of the format (`ROLES`, `TREE_ROLES`, `RING_ROLE`), never written as a number. `tree_node` names a row of the node table; with side trees that node does not stand where the row does (`EyePlan.x`, `.y`, `.radius` say what is drawn of it, but for corners).
- **Format versions**: `retina.dataset`, `retina.interchange` and `octa.dataset` have a `FORMAT_VERSION` each, all 1. Names of files, columns, keys, units, codes and rules belong to a format, and a change of one is a new version: of the exchange format from the first release that writes networks, of the OCTA data set from the first that is passed on.
- **Vivarium.** `RetinalVasculature` makes its simulants itself, two for every tissue site (`population_size` stays 0), owns every column of the state table and writes it once a step; other components find it with `get_components_by_type` and read. One time step is one engine step, calibrated for 0.2 mm of front advance (one day); `plexus.dt` follows from it and cannot be set. The randomness streams and value pipelines of Vivarium are not used: the engine has a generator of its own (`docs/model.md`, 7).
- **Doors.** What comes from outside is checked where it comes in, with a `ValueError` that names the entry, before anything is computed for long, written or left half done. A function behind a door trusts its caller; it checks only what would otherwise give a wrong result without a word, or take memory or time without bound. A new function that takes something from outside the package is a door.
- **Words.** A *kept segment* is one that a network draws of the node table, a *stem* the short end that stands for the thinner vessels beyond it; a *terminal* is the end of a drawn vessel and a *pathway* the vessels that tie it to the beds; a *strand* runs between two junctions; the *field proper* has a *margin* that is saved and a *halo* that is only built. A *scene* is the geometry of a network for a preset, an *acquisition* the settings of a scan, a *shot* the scan with its record; *V* is the brightness at which a picture shows its wide vessels; a *form* is a rule of the chain that a preset has or has not; a *policy* imitates the graders of a label set. A *stand-in* is a network that a test builds, not an eye of the model.

## What a change must not break

**What is held as it is.** A change that is not meant to alter one of these leaves its pin alone. One that is meant to says so in the changelog, measures the pin again, and says what else became another.

| Held | Pin, in `tests/` |
|---|---|
| the eye of a seed | `THE_EYE_OF_THE_SEED`, `THE_DEFAULT_EYE_OF_THE_SEED` (`test_retina_engine.py`) |
| the hashes and the layers of a seed | `THE_HASHES_OF_A_SEED` (`test_retina_tissue.py`), `THE_LAYERS_OF_THE_SEED` (`test_retina_layers.py`) |
| the plan, the fields and the places of a seed | `THE_PLAN_OF_THE_SEED` (`test_retina_wiring.py`), `THE_FIELDS_OF_THE_SEED` (`test_retina_fields.py`), `THE_PLACES_OF_THE_SEED` (`test_retina_places.py`) |
| grown beds | `THE_BEDS_OF_THE_TISSUE`, `THE_BED_OF_THE_FIELD`, `THE_BEDS_OF_AN_EYE` (`test_retina_beds.py`), `THE_BED_OF_THE_SEED` (`test_retina_nerve_fibre.py`) |
| side trees, crowns and lines | `THE_FOREST_OF_THE_TESTS` (`test_retina_side_trees.py`), `THE_CROWNS_OF_THE_TESTS` (`test_retina_crowns.py`), `THE_BED_OF_THE_TISSUE` (`test_retina_lines.py`) |
| a field without and with side trees | `THE_SMALL_FIELD` (`test_retina_capillaries.py`), `THE_SMALL_FIELD_WITH_SIDE_TREES` (`test_retina_capillaries_side_trees.py`) |
| the numbers of the presets | `DIGESTS` (`test_octa_presets_noncommercial.py`), `SPECIFIED`, `MATCHED` (`test_octa_presets.py`) |
| the scan of a seed | `THE_SCAN_OF_THE_SEED` (`test_octa_randomise.py`), `THE_PLAN_OF_THE_SEED` (`test_octa_motion.py`) |
| pictures and labels | `SHOTS_BEFORE_THE_FORMS` (`test_octa_acquire.py`), `LABELS_BEFORE_THE_SCAN` (`test_octa_labels.py`) |
| the truth in depth | `DIGESTS` (`test_octa_tubes.py`), `DIGEST` (`test_octa_truth.py`) |
| the measures of a picture | `REFERENCE_NUMBERS` (`test_vnv_octa_measures.py`, `test_vnv_octa_continuity.py`) |

**The eye.** The same seed and parameters give the same eye through `simulate run` and through `network.generate`. Each system is one tree with one root; no vessel crosses one of its own type; none is wider than its parent; within an eye a radius follows from flow and type alone. The shipped specification writes the same two result files whatever is done to the beds.

**The beds** (`docs/model.md`, 12).

- *No random generator.* Every choice is a hash of the key of the eye, of a stream of `tissue.STREAMS` and of whole numbers that name something in the tissue: a lattice cell at absolute coordinates, a site, a 1 um cell, never a row of a table. A new use takes a new name and a new number; no number is changed or given out a second time, and the places of a lattice are the draws 1 and 2 of its stream. Nothing of the beds advances the generator of the engine.
- *The same tissue from every box.* A field is built with a margin that is saved and a halo that is not, so that two fields of an eye hold the same pieces where they overlap, from every process. How far the rules read is measured, not proven, but for the seeds of a grown bed. Whoever adds a rule, lowers `halo` or raises `greatest_gap` reads 12.11 first.
- *A whole network.* A field is a network that `interchange.validate` takes. In the field proper no vessel but a drawn one ends blind, and none lies on no way from a drawn artery to a drawn vein: tests hold that on the fields of one eye, and no rule promises it of every field (12.9, 12.11).
- *The pattern of the grown beds is the prototype's*, and the reference test is its judge (12.13).
- *Arithmetic is part of a pattern.* Growth turns a last digit into another course of a few capillaries. Where a number is saved or enters growth its operations keep their order, which tests hold bit for bit. The bed of a seed is the same on one machine with one set of libraries, and no document promises more; elsewhere a field with side trees can differ in whole branches.
- *Side trees* (12.15). `side_trees` stays 0 in `bed_params.PARAMS`. With 1 a field needs `stems` 1, takes the layer model of `layers.SIDE_TREE_LAYERS` unless layers are given, and keeps the forest of the eye with its plan. A number of the intermediate bed without a `middle_line_*` is the `deep_line_*`, and one of the deep bed without that the `line_*`. The halo holds what a crown, a corner and a line's lumen read (`check_parameters`), and a field is told the feet beyond it (12.11). A map of the tissue moves its drawn vessels off the node table (`wiring.Meander`), and branches draw corners into them: devices, no findings. One eye is one retina: a data set holds all networks of an eye with side trees or all without.
- *The flow is a diagnostic of a build, not the blood of an eye* (12.12). No vessel, lumen or label follows from it, and no picture is made with its speeds: whatever builds networks for pictures leaves `flow` False.
- *Which numbers were read on which beds.* The measurements of the beds (`docs/validation.md`, 3.9), the first measurement of rendered pictures (7.8) and the counts of the truth in depth (`docs/model.md`, 13.7) are of fields without side trees; the choice of the side trees and of `plex_3mm_matched` (7.9) is of fields with them. No document gives a number of the one for the other.

**The instrument** (`docs/model.md`, 13).

- *Every number has its evidence* (13.3): `presets.EVIDENCE`, `presets.RANDOMISER_EVIDENCE`, `randomise.EVIDENCE`, `labels.POLICY_EVIDENCE`. An entry begins with its kind (P published, D derived, F read or fitted on real pictures, E a start value from an experiment, A assumed) and names the set, the part and the statistic. No number of a preset changes without a fit that returned it together with the numbers that it depends on, and no form is switched alone. The forms stand in one table, `presets.FORMS`. The numbers of `plex_3mm_matched` belong to the vessels with side trees with which they were found. A preset is code: it reads no file, and importing `octa` opens none.
- *A seed is one scan* (13.6). Streams are numbered once, in `randomise.STREAMS` and `dataset.DATASET_STREAMS`. `randomise.draw` makes every draw first, in a fixed order; a new draw goes to its end. A seed is the same scan, only weaker, at every `amount` and `motion`. No global generator is read.
- *One convention for a displacement* (13.5). `motion.shifts` is the one place where a shift is computed: an A-scan with the shift (sx, sy) reads sx fine columns to the right of its place and sy fine rows above it, and the picture, the labels and what a scan could show take that array. A shot of another scene is refused (`acquire.check_shot`).
- *A scene is never changed*, and no result depends on what it keeps for later scans or when it lets go of it (13.4). Each slab has two bounds of its own, and its noise zone the same: tissue can lie between two, or in both, as in `plex_3mm_matched`.
- *Nothing takes memory or time without bound.* A value with which the instrument would is refused by its name before an array is made. A data set takes at most 512 A-scans a side and pictures of 1,024 pixels, the bounds at which two tests hold a whole scene under 2 GB (13.11).
- *Labels* (13.7) are drawn from the network and the record of the shot. `visible_<slab>` is the most that a scan can show and is never called what a grader draws, and is of the picture before its display; the labels that imitate graders are the policies, records that no function names.
- *The truth in depth* (13.12) is the rule of the tubes applied to the network, whatever the preset; what the depth cells hold (`cells/`) and what a scan could show (`shown/`) are the instrument's and never called truth. Faults of depth are counted, not mended.
- What pictures, labels and truth are known not to show is listed with its size in 13.7 and 13.10 and in `dataset.KNOWN_MISSES`; a limit that is found is added there. Whatever hands pictures of a preset on says that, and what `presets.NOT_CLAIMED` has for the preset.

**Data sets** (`docs/model.md`, 8 and 13.8).

- A mask and a truth volume are one rule applied to the network and nothing else; no line or polygon routine of a graphics library draws them. Every eye of a data set is a finished eye.
- `TABLES`, `IMAGES`, `PICTURES`, `LABELS`, `VOLUMES` and their like are the one source of the data dictionary, and `check_dictionary` refuses a data set that they do not describe.
- Every number of a README is computed from the run or from constants of the modules. It names the version without its local part and holds no path of the machine, no address of a repository and no commit. Its formulas and lines of code are run by tests, as those of `README.rst` are. It says what the data are not. What was found on a stand-in, or on networks of another kind, is not said of the eyes of the run as a fact.
- The README of an OCTA data set gives sentences and numbers of `docs/`, and `tests/test_octa_dataset.py` holds the two against each other: whoever moves a heading or rewords a sentence that it quotes changes the constants at the head of `octa/dataset.py` with it.
- An eye that is written as a left eye has its pictures, labels and volumes flipped; the files of a network and the places of a row never are. `truth.flipped` turns shifts back.
- The same settings give the same bytes, but for the seconds in `times/`, on one machine with one set of libraries.

**What goes with a change.**

- *A module*: its paragraph in the `__init__.py` of its package, its line in this file, and its place in `ORDER` and `IMPORTS` (`tests/test_retina_bed_modules.py`), or in `OF_A_PICTURE` and its like and in `PUBLIC` (`tests/test_octa_package.py`), where what one module of the instrument hands another gets its test.
- *A parameter* of the beds or the layers: a rule that reads it, a comment that says what its default rests on, its line in the tables of `tests/test_retina_bed_params.py` and `docs/model.md`, 12.5, the pinned parameters in `tests/reference/` with the value that gives the prototype's bed (a default that is set anew is not changed there), and the counts in `README.rst`.
- *A number of a preset*: its entry of evidence, its second copy in the tests, its digest, and the table of 13.3.
- *A test*: the counts of tests in this file, in `README.rst` and in `docs/`, which `tests/test_documents.py` holds against the suite.
- *A file* that is no Python source and no document: `FILES_OF_THE_REPOSITORY` (`tests/test_vnv_octa_measures.py`), with what it holds and where it is from; in the package also `PACKAGE_DATA` (`setup.py`) and `MANIFEST.in`.
- *What the package does*: `CHANGELOG.rst`, in its unreleased part, and the section of `docs/` that describes it.

## How it is validated, and what is not to be done

What is validated how (`docs/validation.md`, 3, 3.9, 4, 7.3, 7.5, 7.8 and 7.9): the eyes by two scorecards, of anatomy and of the statistics of their drawings (`vnv_report`), and by blind panels, which are the arbiter; the beds without side trees by quantities read on networks, each with its source or marked as without one (`vnv_capillary_report`), and by the reference test; the instrument by a bench of straight vessels against published numbers and by tests of every module and of what one hands another; pictures of the beds by two readings by scripts outside the package, against the scans of a public set and against published pictures.

- **No composite score**, no sum of rows and no count of rows that are met, for eyes, beds or pictures. Numbers are diagnostics: a model tuned to them has been fitted to them, which happened twice (`docs/validation.md`, 5). Realism is judged by blind readers, and who they were is said each time.
- A target is measured on the model by the definition by which it was measured on real data. The measures of an OCTA picture are never told whether a picture is real or rendered, and their constants are definitions: whoever changes one, or a library that moves `REFERENCE_NUMBERS`, measures the real pictures again. A statistic has to reject the negative controls and accept a real eye that was left out.
- The observation model neither adds nor bends a vessel, and no network breaks, hides or dots its own vessels to look like a picture.
- A blind panel takes seeds that nobody has looked at. The seeds 9000 to 9023 are kept for the fit and the calibration of the instrument: no report, panel or check of the beds uses them (`docs/validation.md`, 3.9).
- Likeness to pictures against which numbers were chosen proves nothing about others, and is not reported as a test.
- The engine is the one that the fourth panel judged but for two things, the spread of the calibers between eyes and the closing step of development (`docs/validation.md`, 4.8). Neither has been judged, and no document says that it was.

## Data Use Rules

`docs/validation.md`, section 1, has every real data set behind a number, its terms and what was taken from it.

**ROSE and ROSE-O** (en face OCT angiograms with expert labels; Ma et al. 2021, Hao et al. 2022; doi:10.5281/zenodo.12775880) are released by their authors on request, "for academic research use only". They serve as a calibration target for simulated vascular data and as a test of methods that were trained on simulated images, and for nothing else. These rules have no exception:

- No ROSE image or label enters the repository, the package, a data set that the package makes, or anything public, as a file or as part of a figure. `.gitignore` names the archives; that is a safety net, not the rule.
- Numbers measured on ROSE may be published, with a citation of the data set beside each (tests require it).
- Network weights trained or fine-tuned on ROSE are not distributed.
- Commercial use, by anyone, needs the permission of the authors.
- The package never downloads ROSE. Whoever needs it asks its authors; it is read from the data directory, and tests that need it are skipped where it is absent.

**Test parts of label sets shape no number**: not the test folder of ROSE-1, not the regions 31 to 55 of Giarratano et al. 2020, and of OCTA-500 no eye but 10301 to 10440, and those for the rules of the labels alone. Older start values break this and say so in their evidence: those that rest on all 39 scans of ROSE-1 (`presets.rests_on_all_scans(name)`, and `speckle_sd` of the randomiser) and four numbers of the label policies (`expected_level` of `policy_all`, `level` of `policy_thin`, `level` and `ring_um` of `policy_deep`). Until they are measured again on the training parts alone nobody rounds, tunes or confirms them on anything else, no result on those test parts is reported as one on unseen data for a method that was trained on such pictures or labels, and whatever hands such pictures on says so.

**No picture and no label of a real OCTA data set is in the repository**, in a file of any kind, as numbers in a source, or in a figure. Three tests of `tests/test_vnv_octa_measures.py` are safety nets, not the rule: no file is a copy of a file of the data directory; every file that is no source and no document is named with what it holds; no source of the instrument holds an array of more than 64 numbers or an encoded text. Of the published pictures behind `plex_3mm_matched` (five articles, each under CC BY 4.0) the package has numbers, with the citations, and no picture.

**Three presets carry a notice of their own**: `angiovue_3mm`, `triton_3mm` and `triton_6mm`, whose numbers rest in part on OCTAGON and on UT-FSOCTA, two sets with terms for non-commercial use. The owner of the project decided on 4 December 2026 how they are distributed.

- The notice stands in two places and nowhere else: the constant `NOTICE` at the head of `octa/presets_noncommercial.py`, and `octa/presets_noncommercial_notice.txt` beside it, which is shipped. Its wording is the owner's. A document says that the presets carry a notice and where it stands, and does not repeat it.
- What rests on the two sets lives in that module alone. No other file under `src/` or `tests/` names one of them, but for the text of the notice, two lines without a number in `octa/dataset.py` and the two files of the tests of the notice (`tests/test_octa_presets_noncommercial.py`, `tests/octa_presets_noncommercial.py`).
- No number of the three presets is written into any other source, test or document, however it is written or rounded. A test takes such a number from `tests/octa_presets_noncommercial.py` or reads the preset; a document shows only their scan patterns. The tests find a number beside the name of its field or preset; what they cannot find is listed at the test and held by review.
- A preset carries the notice exactly if its evidence names one of the two sets (`presets.NONCOMMERCIAL`, `presets.terms(name)`), and a data set in which one of them rendered a scan holds it.
- `LICENSE`, `__license__` and the classifiers of `setup.py` are not touched for this, and no document reads a licence or gives advice on one.

## Packaging and style

- Python 3.11, 3.12 and 3.13 (`python_versions.json` drives `python_requires`, the build matrix and the line of `README.rst`). Versions come from git tags; `network.runs_as_installed()` says whether the recorded version is that of the code that runs. The sim uses no artifacts.
- `tests/test_packaging.py` holds that every import is a declared requirement, that every data file is packaged and that every command of `CONSOLE_SCRIPTS` starts and is named here and in `README.rst`. The build (`.github/workflows/build.yml`) runs lint and all tests as one process on every supported Python, within 120 minutes, and the shipped specification from a wheel.
- Type hints on every function. Black, 94 characters. Names that say what a thing is, and comments only where the code cannot say it.
- A test is named by the rule that it holds, states the rule a second time in code or numbers of its own, and fails when the rule is taken out.
- Documents, docstrings and changelog: plain short sentences; what is so and what is not; a number only with what it is of, how often it was measured and on what. Nothing on how the work was organised or with what tools (held by review).
