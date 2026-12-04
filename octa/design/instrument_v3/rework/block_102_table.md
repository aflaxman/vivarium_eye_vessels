State, and an order that can be built. "After" names what has to be merged first; packages without a
common "after" can be built side by side, and the table of files below says who writes which file. No
two builders of one stage write one file of their own; **four files are shared by all of them** and have
a row and a rule of their own.

**Built** (branch `wip/octa-instrument`, f929a9f; 9.2): 0 measures, 1 presets and surfaces, 2 raster, 3
randomiser, 4 scene, 5 the core of the acquisition, with the first check (T-A18) met and the bench run
(8.2). What 10.2 of version 2 asked of them and they do not have is named with the package that brings
it: the nominal scan (6 and 7), T-A3 as worded (7).

| # | Package | Files it writes | After | Can start |
|---|---|---|---|---|
| C | The core amended | `octa/presets.py`, `octa/raster.py`, `octa/scene.py`, `octa/acquire.py`, `octa/randomise.py` (one line), `vnv/octa_measures.py` (the roles of its phantoms), `tests/octa_helpers.py`, the tests of those | - | now, on the branch as it stands |
| 6 | Reflectance, static noise, tails, composition, removal | `octa/compose.py` (new), `tests/test_octa_compose.py` (new); and it is the one package that edits `octa/acquire.py` and `tests/test_octa_acquire.py` in its stage | C | now, on the stand-ins |
| 7a | Motion: the plan and its arrays | `octa/motion.py` (new), `tests/test_octa_motion.py` (new) | C | now, beside 6 |
| 7b | Motion: into the chain | `octa/acquire.py`, `tests/test_octa_acquire.py` | 6, 7a | when 6 is merged |
| 8a | Labels without motion | `octa/labels.py` (new), `tests/test_octa_labels.py` (new), `tests/octa_helpers.py` (the named network and the tree: two functions added at its end) | C | now, beside 6 and 7a |
| 8b | Labels through displaced B-scans | `octa/labels.py`, `tests/test_octa_labels.py` | 7b, 8a | after 7b |
| 10 | Data set command | `octa/dataset.py` (new), `tests/test_octa_dataset.py` (new), `tests/test_packaging.py`, `tests/octa_helpers.py` (`as_format`: one function added at its end, after 8a's) | 8a (it runs with the scans that the chain takes; the full tree needs 6, 7b, 8b) | with 8a |
| 11a | The measures at equal length of line | `vnv/octa_continuity.py` (new), `tests/test_vnv_octa_continuity.py` (new) | - (it reads pictures and nothing of `octa/`) | now |
| 9 | Fit of the presets, calibration of the labels | `vnv/octa_fit.py`, `vnv/octa_graders.py`, their tests | 6, 7b, 8b, 10 (`scene_of`), 11a (its guards); **networks of the port with its solve and its drawn table** | its code and planted tests now, on 11a; its runs only after the capillary port |
| 11b | Report and validation | `vnv/octa_report.py`, its tests; the documents written anew for the whole instrument: `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | 9, 10; **the capillary model in the package** | only after the capillary port |
| every package | **the four shared files**, on the package's own branch | `octa/__init__.py` (its paragraph for the module that it adds, and the sentence on what the chain has), `vnv/__init__.py` (a line for every `vnv/octa_*.py` that it adds), `tests/test_octa_package.py` (its names in `PUBLIC`, its seam tests, the tests of that file that its package makes false), `setup.py` (its entry point: 10, 9, 11b) | - | resolved at its merge |
| every package | **the documents of the branch** | the sentences of `CLAUDE.md`, `README.rst`, `docs/model.md`, `docs/validation.md` and of the docstring of `octa/__init__.py` that its merge makes false, and its lines in `CHANGELOG.rst` | - | resolved at its merge |

[Left out of this copy: a passage written for the owner of the project.]

**The four shared files and the documents.** A built test asks a paragraph in the docstring of
`octa/__init__.py` for every module of `octa/` and a line in `vnv/__init__.py` for every
`vnv/octa_*.py` (`test_the_package_says_what_each_of_its_modules_holds`): the branch of every package
that adds a module is red without that edit. `PUBLIC` and the seam tests stand in
`tests/test_octa_package.py`, an entry point in `setup.py`, and `CLAUDE.md`, `README.rst`, `docs/model.md`
(its sections on the instrument), `docs/validation.md` and the docstring of `octa/__init__.py` say today
that `acquire` refuses the nominal scan and that the chain has no static noise, no tails, no
reflectance and no motion, which is false once 6 and 7b are merged, long before 11b. So: every builder
makes these edits on the branch of the package, small and at the place where they belong (a paragraph,
a name, a test, a sentence), and whoever merges resolves the one conflict that each file then has, one
package at a time, in the order of the table. Nobody rewrites one of these files as a whole before
11b, which writes the documents anew for the whole instrument. Two tests of
`tests/test_octa_package.py` are changed by name: package 6 changes
`test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it` (its scan has `background` 0, on
which `signal` -0.1 changes no picture once package 6 lets it act: the flow factor of 5.2 is 1 and
there is no noise; the scan gets a background above 0 and the changed background another value, so
that `signal` acts through the noise), and package C removes the list of forbidden words (point 8
below).
